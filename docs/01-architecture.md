# 1. Architecture

```mermaid
flowchart LR
  P[Person] -- pastes posting, answers questions, approves --> A[AI assistant session]
  A -- reads --> K[Knowledge pack<br/>rules, claims ledger, canonical resume]
  A -- writes drafts, DOCX, application.json --> F[Application folder]
  F -- commit and push --> G[(Private Git repository<br/>self-hosted)]
  A -- dry run, then apply after a yes --> C[(CRM<br/>self-hosted)]
  B[Job-board poller] -- new postings --> C
  L[Contacts export] -- import --> C
```

| Part | Role | Holds personal data |
| --- | --- | --- |
| Knowledge pack (`pack/`) | The only source for tailoring: workflow, screens, compensation rules, resume spec, letter rules, AI-tell catalog, ATS rules, claims ledger, canonical resume | Yes (private in real use) |
| Application folder (`applications/<company>/<role>/`) | The posting as pasted, the drafts, the skills list, the canonical comparison, the built Word files, and `application.json` for the CRM | Yes |
| Project instructions (`CLAUDE.md`) | Read by the assistant at the start of every session: layout, steps, rules, commands | No |
| Session memory | Short notes the assistant keeps between sessions: preferences and corrections the person gave | Some |
| Build (`build/`) | Turns approved Markdown into Word files and checks them | No |
| CRM sync (`tools/crm_sync.py`) | Plans and writes the company, the posting, notes and attachments; dry run by default | No (reads the folder) |
| Version control | Every draft revision and every pack change is a commit, so "what changed and why" is always answerable | Yes |
| CRM | Status of every application, the documents as notes, the files as attachments, contacts and outreach | Yes |

Two repositories keep the boundary clear: a private one with the pack and the applications, and a public one
(this) with the pattern only. The private repository's instructions forbid copying its contents anywhere else.
