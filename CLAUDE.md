# tailored-dossier (example project instructions)

Tailored resumes, cover letters and application materials, one folder per application, recorded in a CRM. In real
use this repository is private: it holds the candidate's personal details, so nothing in it is copied into another
repository, a public page or an issue.

## Layout

- `pack/`: the knowledge pack, the only source for tailoring. `pack/README.md` gives the read order and precedence;
  `pack/01-workflow.md` is the workflow; `pack/09-canonical-resume.md` is the only starting point for a resume;
  `pack/08-claims-ledger.md` decides what may be claimed. Change `pack/` only when the person asks or approves, and
  say what changed.
- `applications/<company-slug>/<role-slug>/`: `posting.md` (verbatim, link first), the drafts, the skills list, the
  canonical comparison, the three Word files once built, and `application.json` for the CRM.
- `build/`: `build_docx.js` and `check_docx.py`. `tools/crm_sync.py`: writes an application to the CRM.

## A new application

1. The person pastes a posting or its link. Make the folder and save `posting.md`.
2. Work through `pack/01-workflow.md`: screen first, then the drafts, the compensation target, the skills list,
   the four editing passes, the flag list and the canonical comparison. Revise until the person approves.
3. Build the Word files, convert to PDF, run `build/check_docx.py`, look at page 2, send the files.
4. Write `application.json` (titles exactly as posted; pay and work setup only when the posting states them).
5. Dry run `python3 tools/crm_sync.py applications/<folder>/application.json` and show every line.
6. Only after the person's yes to that plan, run it with `--apply`.
7. Add a row to `pack/applications-index.csv`, commit the folder, and push.

A later stage changes `status` in `application.json`, then steps 5 to 7 again.

## Rules

- Never write to the CRM without the person's yes to the dry run in the same conversation.
- Present every decision (proceed, pass, approve, revise, apply, hold) as clickable options, the recommended one
  first. Put a short piece of writing in full inside the approval question.
- Never print, log or commit the CRM key. The script reads it from a file outside the repository.
- Never scrape sites whose terms forbid automation; the person pastes those postings.
- Every claim traces to the claims ledger, the canonical resume or the person's words. Never invent experience,
  dates, numbers or credentials; flag every inference for the person to confirm.
- Work on a long-lived development branch; the main branch changes only by pull request.
