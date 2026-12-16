#!/usr/bin/env python3
"""Record one job application in a CRM: plan every write, show it, and write only with --apply.

    python3 tools/crm_sync.py applications/<company>/<role>/application.json [--apply] [--store crm.json]

Writes, from the application file:
- the Company, found by name or created;
- the Job Posting, found by its link or by company and title, or created; its status moves only forward;
- one Note per document (job description, resume, cover letter, skills, answers), titled
  "<Kind>, <date>: <title> at <company>"; a note with the same title and text is kept, a changed one updated;
- one Attachment per built file, compared by content, so an unchanged file is never uploaded twice.

It never deletes and never overwrites a field that already has a value, except the status (forward only) and the
text of a same-titled note. A second run with the same file plans nothing.

This demo stores the CRM in a local JSON file. A real deployment replaces JsonStore with a client for its CRM's
API, keeping the same five methods, and reads the API key from a file outside every repository.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
import uuid
from dataclasses import dataclass, field
from pathlib import Path

STATUSES = ["FOUND", "APPLIED", "SCREEN", "INTERVIEWING", "FINAL_ROUND", "OFFER"]
CLOSED = ["DECLINED", "REJECTED", "WITHDRAWN"]
DOCUMENTS = [("jobDescription", "Job Description"), ("resume", "Resume"), ("coverLetter", "Cover letter"),
             ("skills", "Skills"), ("answers", "Application answers")]


def moves_forward(old: str | None, new: str) -> bool:
    """Found -> Applied -> ... -> Offer; any open status may close; a closed status never changes."""
    if old is None:
        return True
    if old in CLOSED or old == new:
        return False
    if new in CLOSED:
        return True
    return STATUSES.index(new) > STATUSES.index(old)


class JsonStore:
    """The CRM as a JSON file: {"companies": [], "postings": [], "notes": [], "attachments": []}."""

    def __init__(self, path: Path):
        self.path = path
        self.data = json.loads(path.read_text()) if path.exists() else {}
        for k in ("companies", "postings", "notes", "attachments"):
            self.data.setdefault(k, [])

    def list(self, kind: str) -> list[dict]:
        return self.data[kind]

    def create(self, kind: str, record: dict) -> str:
        record = {"id": str(uuid.uuid4()), **record}
        self.data[kind].append(record)
        return record["id"]

    def update(self, kind: str, rid: str, fields: dict) -> None:
        next(r for r in self.data[kind] if r["id"] == rid).update(fields)

    def save(self) -> None:
        self.path.write_text(json.dumps(self.data, indent=2) + "\n")


@dataclass
class Step:
    verb: str           # CREATE, UPDATE, UPLOAD
    kind: str
    label: str
    apply: callable = field(repr=False)


def norm(s: str | None) -> str:
    return " ".join((s or "").lower().replace(",", " ").split())


def plan(app: dict, folder: Path, store: JsonStore) -> list[Step]:
    steps: list[Step] = []
    ids: dict[str, str] = {}
    c, p, docs = app["company"], app["posting"], app.get("documents", {})

    company = next((x for x in store.list("companies") if norm(x["name"]) == norm(c["name"])), None)
    if company:
        ids["company"] = company["id"]
    else:
        steps.append(Step("CREATE", "company", c["name"],
                          lambda: ids.__setitem__("company", store.create("companies", dict(c)))))

    posting = next((x for x in store.list("postings")
                    if x.get("url") == p.get("url")
                    or (company and x["companyId"] == company["id"] and norm(x["title"]) == norm(p["title"]))), None)
    if posting:
        ids["posting"] = posting["id"]
        if moves_forward(posting.get("status"), p["status"]):
            steps.append(Step("UPDATE", "posting", f"status {posting.get('status')} -> {p['status']}",
                              lambda: store.update("postings", posting["id"], {"status": p["status"]})))
        empty = {k: v for k, v in p.items() if k != "status" and posting.get(k) in (None, "")}
        if empty:
            steps.append(Step("UPDATE", "posting", "fill " + ", ".join(sorted(empty)),
                              lambda: store.update("postings", posting["id"], empty)))
    else:
        steps.append(Step("CREATE", "posting", f"'{p['title']}' at '{c['name']}', status {p['status']}",
                          lambda: ids.__setitem__("posting", store.create(
                              "postings", {**p, "companyId": ids["company"]}))))

    date = p.get("appliedOn") or p.get("foundOn") or dt.date.today().isoformat()
    for key, kind in DOCUMENTS:
        if key not in docs:
            continue
        text = (folder / docs[key]).read_text()
        title = (f"{kind}: {p['title']} at {c['name']}" if key == "jobDescription"
                 else f"{kind}, {date}: {p['title']} at {c['name']}")
        note = next((n for n in store.list("notes") if n["title"] == title
                     and posting and n["postingId"] == posting["id"]), None)
        if note is None:
            steps.append(Step("CREATE", "note", f"'{title}' ({len(text):,} characters)",
                              lambda t=title, x=text: store.create(
                                  "notes", {"title": t, "body": x, "postingId": ids["posting"]})))
        elif note["body"] != text:
            steps.append(Step("UPDATE", "note", f"'{title}': new text",
                              lambda n=note, x=text: store.update("notes", n["id"], {"body": x})))

    for name in docs.get("files", []):
        data = (folder / name).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        held = [a for a in store.list("attachments") if posting and a["postingId"] == posting["id"]
                and a["name"] == name]
        if not any(a["sha256"] == digest for a in held):
            steps.append(Step("UPLOAD", "file", f"'{name}' ({len(data) // 1024} KB)",
                              lambda n=name, d=digest: store.create(
                                  "attachments", {"name": n, "sha256": d, "postingId": ids["posting"]})))
    return steps


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("application", type=Path)
    ap.add_argument("--apply", action="store_true", help="write; without it, a dry run")
    ap.add_argument("--store", type=Path, default=Path("crm.json"), help="the demo CRM file")
    a = ap.parse_args(argv)
    app = json.loads(a.application.read_text())
    store = JsonStore(a.store)
    steps = plan(app, a.application.parent, store)
    print(f"{app['posting']['title']} at {app['company']['name']}"
          f" ({'applying' if a.apply else 'dry run: nothing is written'})")
    for s in steps:
        print(f"  {s.verb:<7} {s.kind}: {s.label}")
    print(f"{len(steps)} write(s) planned" if steps else "nothing to do")
    if a.apply and steps:
        for s in steps:
            s.apply()
        store.save()
        print("applied")
    elif steps:
        print("dry run: run again with --apply to write")
    return 0


if __name__ == "__main__":
    sys.exit(main())
