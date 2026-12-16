#!/usr/bin/env python3
"""Refuse text that would identify the real person behind this template.

  DENY_PATTERNS="one regex per line" python3 tools/check_public.py [PATH ...]

Reads every file git tracks (or the PATHs given), including the text inside .docx files, and fails if any
pattern in DENY_PATTERNS matches, case-insensitively. Without PATHs it also reads every commit reachable from
HEAD: author and committer names, emails and messages must not match either, and both emails must be one of
PUBLIC_EMAILS, so a commit made under a private address cannot be published by a fast-forward merge. The list itself is never in this repository: in CI it
comes from a Forgejo Actions secret of the same name. Without the variable the check refuses to pass, so a
missing secret cannot look like a clean result. Prints the file and line of each hit, never the pattern list.
Needs only Python 3.
"""
import os
import re
import subprocess
import sys
import zipfile

SKIP_SUFFIXES = (".png", ".jpg", ".jpeg", ".gif", ".pdf", ".ico")

# The only addresses a commit here may carry, as author or committer: the owner's GitHub no-reply address.
# (Claude is credited by a Co-Authored-By trailer in the message, not as author.)
PUBLIC_EMAILS = {"334746918+jacob-borealis@users.noreply.github.com"}



def commits():
    """(short hash, [(field, text), ...]) for every commit reachable from HEAD."""
    out = subprocess.run(["git", "log", "--format=%h%x00%an%x00%ae%x00%cn%x00%ce%x00%B%x1e"],
                         capture_output=True, text=True, check=True).stdout
    for rec in out.split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        h, an, ae, cn, ce, msg = rec.split("\x00", 5)
        fields = [("message", msg)]
        for role, name, email in (("author", an, ae), ("committer", cn, ce)):
            # The owner's name is on the deny-list (it must not appear in files or messages), and it is the
            # name on every commit: next to the public address, an author's or committer's name is not matched.
            if email in PUBLIC_EMAILS:
                continue
            fields += [(f"{role} name", name), (f"{role} email", email)]
        yield h, fields


def check_commits(rx):
    """Print each problem in the history; return (problems, commits checked)."""
    hits = n = 0
    for h, fields in commits():
        n += 1
        for field, text in fields:
            if field.endswith("email") and text not in PUBLIC_EMAILS:
                print(f"commit {h}: {field} is not a public address")
                hits += 1
            for i, r in enumerate(rx, 1):
                if r.search(text):
                    print(f"commit {h}: {field} matches deny pattern #{i}")
                    hits += 1
    return hits, n


def texts(path):
    """(line number, text) pairs of a file; for a .docx, the text of its XML parts."""
    if path.endswith(".docx"):
        with zipfile.ZipFile(path) as z:
            for name in z.namelist():
                if name.endswith(".xml"):
                    raw = re.sub(r"<[^>]+>", " ", z.read(name).decode("utf-8", "replace"))
                    yield f"{name}", raw
        return
    with open(path, encoding="utf-8", errors="replace") as f:
        for n, line in enumerate(f, 1):
            yield n, line


def main():
    raw = os.environ.get("DENY_PATTERNS", "")
    patterns = [p.strip() for p in raw.splitlines() if p.strip() and not p.strip().startswith("#")]
    if not patterns:
        sys.exit("DENY_PATTERNS is empty or unset: refusing to pass without a list (set the Actions secret).")
    rx = [re.compile(p, re.IGNORECASE) for p in patterns]
    history = not sys.argv[1:]
    paths = sys.argv[1:] or subprocess.run(["git", "ls-files"], capture_output=True, text=True,
                                          check=True).stdout.split()
    hits = 0
    for path in paths:
        if path.lower().endswith(SKIP_SUFFIXES) or not os.path.isfile(path):
            continue
        for where, text in texts(path):
            for i, r in enumerate(rx, 1):
                if r.search(text):
                    print(f"{path}:{where}: matches deny pattern #{i}")
                    hits += 1
    n = 0
    if history:
        h, n = check_commits(rx)
        hits += h
    if hits:
        sys.exit(f"{hits} hit(s): identifying text must not reach this public repository.")
    print(f"Clean: {len(paths)} files and {n} commits checked against {len(patterns)} patterns.")


if __name__ == "__main__":
    main()
