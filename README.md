# tailored-dossier

**AI-assisted job applications: a working pattern.** One canonical history, tailored to each posting into a
dossier (resume, cover letter, answers), checked, built and recorded, with a person approving every step.

This repository shows how a job search can run as a disciplined, auditable workflow between one person and an
AI coding assistant (Claude Code). The assistant drafts tailored resumes, cover letters and application answers,
builds the Word files, and records each application in a self-hosted CRM. The person makes every decision.

Everything here is a template with a fictional candidate, **Sam Example**, and fictional employers. It contains
no real person's history, no real postings, and no hosts, addresses or credentials.

## What it demonstrates

| Idea | Where |
| --- | --- |
| A knowledge pack as the only source for tailoring, with an explicit precedence order | [pack/](pack/), [docs/03-rule-system.md](docs/03-rule-system.md) |
| A claims ledger: every sentence traces to a confirmed fact, and inferences are flagged, never written as fact | [pack/08-claims-ledger.md](pack/08-claims-ledger.md) |
| A screen before any writing, and one compensation number rather than a range | [docs/02-workflow.md](docs/02-workflow.md) |
| Four editing passes run separately and in order: claims, AI tells, voice, ATS | [docs/04-editing-passes.md](docs/04-editing-passes.md) |
| A canonical resume that every draft starts from, and a comparison after each draft that proposes changes back to it | [pack/12-canonical-comparison.md](pack/12-canonical-comparison.md) |
| Approval gates where the person picks from clickable options | [docs/05-human-in-the-loop.md](docs/05-human-in-the-loop.md) |
| A dry run before every write to the CRM, with a narrow-permission API key | [docs/06-safety-and-permissions.md](docs/06-safety-and-permissions.md), [tools/](tools/) |
| Word files built from approved Markdown and checked mechanically | [build/](build/) |
| One folder per application, committed to version control, so every revision is visible | [applications/](applications/) |

## Try it

The CRM sync runs against a local JSON file, so it needs nothing but Python 3.10+:

```
python3 tools/crm_sync.py applications/harbor-analytics/director-data-platform/application.json            # dry run
python3 tools/crm_sync.py applications/harbor-analytics/director-data-platform/application.json --apply    # writes crm.json
python3 tools/crm_sync.py applications/harbor-analytics/director-data-platform/application.json            # nothing to do
python3 -m unittest discover -s tools/tests
```

The Word build needs Node.js and the `docx` package; the page check needs LibreOffice and Poppler:

```
(cd build && npm install)
node build/build_docx.js applications/harbor-analytics/director-data-platform
soffice --headless --convert-to pdf --outdir /tmp/pdf applications/harbor-analytics/director-data-platform/*.docx
python3 build/check_docx.py applications/harbor-analytics/director-data-platform /tmp/pdf
```

## Checks

Every pull request runs `tools/check_public.py` (`.forgejo/workflows/leak-check.yml`, the version on `main`), which fails if any text (Word files included) matches a private
list of names, domains and employers kept outside the repository, or if any commit's author, committer or
message does, or if a commit carries an address other than the owner's public no-reply one; and the tests.
Nothing identifying the real person behind the template can be merged.

## Read in this order

1. [docs/01-architecture.md](docs/01-architecture.md): the parts and how they connect
2. [docs/02-workflow.md](docs/02-workflow.md): from a pasted posting to a recorded application
3. [docs/03-rule-system.md](docs/03-rule-system.md): where rules live, which one wins, how they grow
4. [docs/04-editing-passes.md](docs/04-editing-passes.md)
5. [docs/05-human-in-the-loop.md](docs/05-human-in-the-loop.md)
6. [docs/06-safety-and-permissions.md](docs/06-safety-and-permissions.md)
7. [docs/07-crm-model.md](docs/07-crm-model.md)
8. [CLAUDE.md](CLAUDE.md): the project instructions the assistant reads at the start of every session

## Adapting it

Replace `pack/candidate.json` and the pack files with your own facts, delete the example application, and point
`tools/crm_sync.py` at your CRM by writing a backend for its `Store` interface. Keep the private copy private:
the pack, the drafts and the postings belong in a private repository. This public one holds only the pattern.
