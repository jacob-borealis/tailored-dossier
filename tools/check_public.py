#!/usr/bin/env python3
"""Refuse text that would identify the real person behind this template.

  DENY_PATTERNS="one regex per line" python3 tools/check_public.py [PATH ...]

Reads every file git tracks (or the PATHs given), including the text inside .docx files, and fails if any
pattern in DENY_PATTERNS matches, case-insensitively. The list itself is never in this repository: in CI it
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
    if hits:
        sys.exit(f"{hits} hit(s): identifying text must not reach this public repository.")
    print(f"Clean: {len(paths)} files checked against {len(patterns)} patterns.")


if __name__ == "__main__":
    main()
