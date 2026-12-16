"""Checks the DOCX files build_docx.js wrote against pack/10-document-build.md.

Limits, phrases and the file prefix come from pack/candidate.json.

    python3 build/check_docx.py applications/<company>/<role> [PDF_DIR]

Without PDF_DIR the page counts are skipped. To get them, convert the three files with
LibreOffice into PDF_DIR first (see build/README.md). Exits 1 if any check fails.
"""
import html
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

CANDIDATE = json.loads((Path(__file__).resolve().parent.parent / "pack" / "candidate.json").read_text())
BANNED = CANDIDATE["bannedPhrases"]
REVIEW = CANDIDATE["reviewPhrases"]
CLOSE = CANDIDATE["letterClose"]
WORDS = CANDIDATE.get("resumeWordRange", [800, 1400])
KEYWORDS = CANDIDATE.get("experienceKeywords", [])


def part(docx, name):
    with zipfile.ZipFile(docx) as z:
        return z.read(name).decode("utf-8") if name in z.namelist() else None


def paragraphs(xml):
    out = []
    for p in re.findall(r"<w:p[ >].*?</w:p>", xml, flags=re.S):
        text = html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)))
        out.append((p, text))
    return out


def md_text(md):
    """The draft's words, without Markdown marks, one string per block."""
    blocks = [re.sub(r"\s*\n\s*", " ", b.strip()) for b in re.split(r"\n\s*\n", md) if b.strip()]
    out = []
    for b in blocks:
        b = re.sub(r"^- |^▸\s*", "", b)
        b = b.replace("**", "").replace("*", "")
        b = re.sub(r"\s{3,}", " ", b)
        out.append(b)
    return out


def norm(s):
    return re.sub(r"\s+", " ", s.replace("|", " ").replace("\t", " ")).strip()


def pages(pdf):
    out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
    m = re.search(r"^Pages:\s+(\d+)", out, flags=re.M)
    return int(m.group(1)) if m else None


class Report:
    def __init__(self):
        self.failed = 0

    def check(self, ok, label, detail=""):
        print(f"  {'ok  ' if ok else 'FAIL'}  {label}{(': ' + detail) if detail else ''}")
        if not ok:
            self.failed += 1

    def note(self, label):
        print(f"  note  {label}")


def common(r, docx, paras, draft):
    xml = part(docx, "word/document.xml")
    r.check("<w:hyperlink" not in xml, "no hyperlinks")
    with zipfile.ZipFile(docx) as z:
        names = z.namelist()
    r.check(not any(n.startswith("word/header") for n in names), "no header part")
    r.check("footerReference" in xml and "<w:sectPr" in xml, "sectPr with footerReference")
    footer = "".join(part(docx, n) for n in names if n.startswith("word/footer"))
    r.check("PAGE" in footer and ("SECTIONPAGES" in footer or "NUMPAGES" in footer), "Page X of Y footer")
    r.check(bool(re.search(CANDIDATE["contactPattern"], " ".join(t for _, t in paras[:3]))), "contact in body")
    built = norm(" ".join(t for _, t in paras))
    missing = [b for b in md_text(draft) if norm(b) not in built]
    r.check(not missing, "text matches the approved draft",
            "; ".join(m[:60] for m in missing))
    low = built.lower()
    hits = [w for w in BANNED if w in low]
    r.check(not hits, "no banned AI-tell words or phrases", ", ".join(hits))
    for w in REVIEW:
        if w in low:
            r.note(f'review "{w}" (allowed only where the canonical has it)')
    return xml, built


def check_resume(r, docx, draft):
    xml = part(docx, "word/document.xml")
    paras = paragraphs(xml)
    xml, text = common(r, docx, paras, draft)
    bullets = [(p, t) for p, t in paras if "<w:numId" in p]
    r.check(len(bullets) > 0, "numbered (numId) bullets", f"{len(bullets)}")
    words = len(text.split())
    r.check(WORDS[0] <= words <= WORDS[1], f"{WORDS[0]} to {WORDS[1]} words", str(words))
    firsts = [t.split()[0].lower() for _, t in bullets if t.split()]
    dupes = sorted({w for w in firsts if firsts.count(w) > 1})
    r.check(not dupes, "no duplicate opening verbs", ", ".join(dupes))
    r.check(text.count("—") <= 4, "em-dashes <= 4", str(text.count("—")))
    bold = len(re.findall(r"<w:r>(?:(?!</w:r>).)*<w:b/>", xml, flags=re.S))
    r.check(bold <= 25, "bold runs <= 25", str(bold))
    exp = text.split("Professional Experience", 1)[-1].split("Education", 1)[0]
    r.check(all(k in exp for k in KEYWORDS), "required keywords in experience", ", ".join(KEYWORDS))
    for s in ("Professional Summary", "Professional Experience", "Education", "Technical Skills"):
        r.check(s in text, f'section "{s}"')
    r.check("<w:top " in xml, "section headers have top borders")
    r.check("<w:keepNext/>" in xml and "<w:keepLines/>" in xml, "keepNext and keepLines")


def check_letter(r, docx, draft, company):
    xml = part(docx, "word/document.xml")
    paras = paragraphs(xml)
    xml, text = common(r, docx, paras, draft)
    r.check("—" not in text, "zero em-dashes")
    r.check(bool(re.search(r"(January|February|March|April|May|June|July|August|September|October|"
                           r"November|December) \d{1,2}, \d{4}", text)), "dated")
    r.check(f"{company} Hiring Team" in text, f'addressed to "{company} Hiring Team"')
    bullets = [t for p, t in paras if "<w:numId" in p]
    r.check(len(bullets) == 4, "four bullets", str(len(bullets)))
    numbering = part(docx, "word/numbering.xml") or ""
    r.check("▸" in numbering, "bullets use ▸")
    last = [t for _, t in paras if t.strip()][-1].strip()
    r.check(last == CLOSE, "ends exactly with the closing line", last[-60:])


def main():
    folder = Path(sys.argv[1])
    pdf_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    draft = next(folder.glob("Resume_Draft_*.md"))
    name = draft.stem.removeprefix("Resume_Draft_")
    resume_md = draft.read_text()
    letter_path = folder / f"Cover_Letter_Draft_{name}.md"
    letter_md = letter_path.read_text() if letter_path.exists() else None
    m = re.search(r"^(.+) Hiring Team$", letter_md or "", flags=re.M)
    company = m.group(1) if m else "?"
    r = Report()
    # A role with no cover letter: then only the resume is checked.
    for kind in ("Resume", "Cover_Letter", "Resume_Cover") if letter_md else ("Resume",):
        f = folder / f"{CANDIDATE['filePrefix']}_{kind}_{name}.docx"
        print(f.name)
        if not f.exists():
            r.check(False, "file exists")
            continue
        if kind == "Resume":
            check_resume(r, f, resume_md)
        elif kind == "Cover_Letter":
            check_letter(r, f, letter_md, company)
        else:
            paras = paragraphs(part(f, "word/document.xml"))
            common(r, f, paras, resume_md + "\n\n" + letter_md)
            r.check(part(f, "word/document.xml").count("<w:sectPr") == 2,
                    "two sections, the letter on a new page")
        if pdf_dir:
            pdf = pdf_dir / f"{f.stem}.pdf"
            n = pages(pdf) if pdf.exists() else None
            limit = {"Resume": 2, "Cover_Letter": 1, "Resume_Cover": 3}[kind]
            r.check(n is not None and n <= limit, f"<= {limit} page(s) in LibreOffice", str(n))
            if kind == "Resume" and n == 2:
                r.note("a full second page in LibreOffice is at risk in Word: look at the image")
    print(f"{r.failed} check(s) failed")
    sys.exit(1 if r.failed else 0)


if __name__ == "__main__":
    main()
