# 6. Safety and permissions

## The CRM key is narrow

The assistant's API key belongs to a role that can **read and edit** only the objects the workflow needs
(companies, people, job postings, notes, and, for networking, outreach records). It cannot delete, cannot change
the data model, and cannot reach unrelated data in the same CRM. The key lives in a file outside every
repository (mode 600); the scripts read it, never print it, and send it only in the Authorization header.

## Every write is planned first

`tools/crm_sync.py` is a dry run unless given `--apply`. The plan lists every create, link, update and upload.
The person sees it and answers before anything is written. A second run with the same file plans nothing
(idempotent). It never deletes, never overwrites a field that already has a value, and moves an application's
status only forward (Found to Applied, never back, never away from Rejected or Withdrawn).

## The assistant's own session is fenced

- Commands run in a sandbox with a network allowlist; reaching anything new is a visible, reviewable step.
- Some commands are denied outright (privilege escalation, remote shells, raw downloads), and a denied action is
  never worked around with a different tool.
- The project's settings allow only the specific commands the workflow needs without a prompt.
- Publishing anything outside the private repository needs the person's explicit request.

## Data boundaries

- Postings from job sites whose terms forbid automation are pasted by the person, never scraped.
- Contact exports and outreach notes with other people's names stay out of every repository.
- Secrets, hostnames and internal addresses never appear in commits, logs or messages; remote URLs with tokens are
  redacted before any output is shown.
