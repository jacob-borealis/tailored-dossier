# 2. Workflow: from a posting to a recorded application

```mermaid
sequenceDiagram
  participant P as Person
  participant A as Assistant
  participant R as Repository
  participant C as CRM
  P->>A: posting link or pasted text
  A->>R: save posting.md
  A->>P: screen (location, pay vs floor, employer type, schedule, hard requirements)
  P->>A: proceed / pass
  A->>R: drafts, skills list, canonical comparison
  A->>P: drafts as files, target pay, flags
  P->>A: approve / revise
  A->>R: build and check Word files
  A->>C: dry run (nothing written)
  A->>P: every planned write
  P->>A: apply / hold
  A->>C: apply
  A->>R: index row, commit, push
  P->>A: "submitted"
  A->>C: status Found to Applied (after another dry run and yes)
```

## Steps

1. **Get the posting.** Fetch it if the site allows automated reading; never automate sites whose terms forbid
   it, and ask the person to paste instead. Save it verbatim as `posting.md`, link first. A summary is marked
   provisional until the real text arrives.
2. **Screen first.** Lead with any shortfall: remote status (quoted), posted base against the floor, in-house
   or agency, schedule, and hard requirements. Recommend proceed or pass; the person decides, and a pass is
   recorded in the index too.
3. **Analyze the posting.** The framing (platform builder, analytics leader, governance lead...), the exact phrases
   to mirror, the success measures to echo.
4. **Gap list.** Each requirement is met by a confirmed claim, or it is a gap. Gaps are listed, never papered over.
5. **Draft the resume** from the canonical text only, never from an earlier tailored draft.
6. **Compensation target**: one base and one on-target-earnings number, with the reasoning.
7. **Draft the cover letter** following the resume's story, and any **application answers**.
8. **Skills list** for the form's skills field, ordered by importance to the posting.
9. **Four editing passes**, separately and in order (see [04](04-editing-passes.md)).
10. **Flag list**: every inference, numbered, for the person to confirm.
11. **Canonical comparison**: what in this draft should change the canonical resume.
12. **On approval**: build the Word files, check them, show them.
13. **Record**: `application.json`, dry run, the person's yes, apply, index row, commit.

Later stages (screen, interview, offer, rejection) change only the status, through the same dry run and yes.
