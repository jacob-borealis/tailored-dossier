// Builds the three DOCX files for one application from its approved Markdown drafts,
// following pack/10-document-build.md. The candidate's name and file prefix come from pack/candidate.json.
//
//   node build/build_docx.js applications/<company>/<role>
//
// Reads Resume_Draft_<Name>.md and, if present, Cover_Letter_Draft_<Name>.md in that folder and writes
// <Prefix>_Resume_<Name>.docx, <Prefix>_Cover_Letter_<Name>.docx and
// <Prefix>_Resume_Cover_<Name>.docx beside them. Check them with build/check_docx.py.

const fs = require("fs");
const path = require("path");
const {
  AlignmentType, BorderStyle, Document, Footer, LevelFormat, Packer,
  PageNumber, Paragraph, TabStopType, TextRun,
} = require("docx");

const CANDIDATE = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "pack", "candidate.json"), "utf8"));
const PREFIX = CANDIDATE.filePrefix;
const FONT = "Calibri";
const ACCENT = "1B3A6B";
const BODY = "333333";
const SIZE = 22;          // 11 pt, in half-points
const MARGIN = 1080;      // 0.75 in, in DXA
const PAGE = { width: 12240, height: 15840 };  // US Letter
const RIGHT_TAB = PAGE.width - 2 * MARGIN;

// "**bold** plain *italic*" to runs.
function runs(text, base = {}) {
  const out = [];
  const re = /\*\*([^*]+)\*\*|\*([^*]+)\*/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    if (m[1] !== undefined) out.push(new TextRun({ text: m[1], bold: true, ...base }));
    else out.push(new TextRun({ text: m[2], italics: true, ...base }));
    last = re.lastIndex;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}

function blocks(md) {
  return md.replace(/\r\n/g, "\n").split(/\n\s*\n/).map((b) => b.trim()).filter(Boolean)
    .map((b) => b.replace(/\s*\n\s*/g, " "));
}

const BOLD_ONLY = /^\*\*([^*]+)\*\*$/;
const JOB = /^\*\*([^*]+)\*\*\s{2,}\*([^*]+)\*$/;

function nameAndContact(bs) {
  const name = bs[0].match(BOLD_ONLY)[1];
  const contact = bs[1].split(/\s{3,}/).join("  |  ");
  return [
    new Paragraph({
      alignment: AlignmentType.CENTER, spacing: { after: 40 },
      children: [new TextRun({ text: name, bold: true, size: 40, color: ACCENT })],
    }),
    new Paragraph({
      alignment: AlignmentType.CENTER, spacing: { after: 100 },
      children: [new TextRun({ text: contact, size: 20 })],
    }),
  ];
}

function header(text) {
  return new Paragraph({
    keepNext: true, spacing: { before: 140, after: 60 },
    border: { top: { style: BorderStyle.SINGLE, size: 6, color: ACCENT, space: 4 } },
    children: [new TextRun({ text, bold: true, size: 24, color: ACCENT })],
  });
}

function resume(md) {
  const bs = blocks(md);
  const out = nameAndContact(bs);
  for (const b of bs.slice(2)) {
    let m;
    if ((m = b.match(JOB))) {
      out.push(new Paragraph({
        keepNext: true, spacing: { before: 100, after: 20 },
        tabStops: [{ type: TabStopType.RIGHT, position: RIGHT_TAB }],
        children: [new TextRun({ text: m[1], bold: true }), new TextRun({ text: "\t" + m[2], italics: true })],
      }));
    } else if ((m = b.match(BOLD_ONLY))) {
      out.push(header(m[1]));
    } else if (b.startsWith("- ")) {
      out.push(new Paragraph({
        numbering: { reference: "resume-bullets", level: 0 }, keepLines: true,
        spacing: { after: 30 }, children: runs(b.slice(2)),
      }));
    } else {
      out.push(new Paragraph({ spacing: { after: 60 }, children: runs(b) }));
    }
  }
  return out;
}

function letter(md) {
  const bs = blocks(md);
  const out = nameAndContact(bs);
  for (const b of bs.slice(2)) {
    if (b.startsWith("▸")) {
      out.push(new Paragraph({
        numbering: { reference: "letter-bullets", level: 0 }, keepLines: true,
        spacing: { after: 100 }, children: runs(b.replace(/^▸\s*/, "")),
      }));
    } else {
      out.push(new Paragraph({ spacing: { after: 160 }, children: runs(b) }));
    }
  }
  return out;
}

function bullet(reference, char) {
  return {
    reference,
    levels: [{
      level: 0, format: LevelFormat.BULLET, text: char, alignment: AlignmentType.LEFT,
      style: {
        run: { font: FONT },
        paragraph: { indent: { left: 360, hanging: 360 } },
      },
    }],
  };
}

function section(children) {
  return {
    properties: {
      page: {
        size: PAGE, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN },
      },
    },
    footers: {
      default: new Footer({
        children: [new Paragraph({
          alignment: AlignmentType.CENTER,
          children: [new TextRun({ size: 18, children: [
            "Page ", PageNumber.CURRENT, " of ", PageNumber.TOTAL_PAGES,
          ] })],
        })],
      }),
    },
    children,
  };
}

function doc(sections) {
  return new Document({
    creator: CANDIDATE.name,
    styles: { default: { document: { run: { font: FONT, size: SIZE, color: BODY } } } },
    numbering: { config: [bullet("resume-bullets", "•"), bullet("letter-bullets", "▸")] },
    sections,
  });
}

async function main() {
  const dir = process.argv[2];
  if (!dir) throw new Error("usage: node build/build_docx.js applications/<company>/<role>");
  const files = fs.readdirSync(dir);
  const draft = files.find((f) => /^Resume_Draft_.+\.md$/.test(f));
  if (!draft) throw new Error(`no Resume_Draft_*.md in ${dir}`);
  const name = draft.replace(/^Resume_Draft_/, "").replace(/\.md$/, "");
  const letterFile = `Cover_Letter_Draft_${name}.md`;
  const resumeMd = fs.readFileSync(path.join(dir, draft), "utf8");
  const outputs = { [`${PREFIX}_Resume_${name}.docx`]: doc([section(resume(resumeMd))]) };
  // A role with no cover letter (e.g. a recruiter submission): then only the resume is built.
  if (files.includes(letterFile)) {
    const letterMd = fs.readFileSync(path.join(dir, letterFile), "utf8");
    outputs[`${PREFIX}_Cover_Letter_${name}.docx`] = doc([section(letter(letterMd))]);
    // The combined file needs its own paragraph objects: build both again.
    outputs[`${PREFIX}_Resume_Cover_${name}.docx`] = doc([section(resume(resumeMd)), section(letter(letterMd))]);
  } else {
    console.error(`no ${letterFile}: building the resume only (recruiter role)`);
  }
  for (const [file, d] of Object.entries(outputs)) {
    fs.writeFileSync(path.join(dir, file), await Packer.toBuffer(d));
    console.log(path.join(dir, file));
  }
}

main().catch((e) => { console.error(e.message); process.exit(1); });
