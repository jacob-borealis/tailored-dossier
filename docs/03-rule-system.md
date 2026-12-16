# 3. The rule system

## Where rules live

| Layer | Example | Changes when |
| --- | --- | --- |
| The person's latest words in the conversation | "Use 'about five years' for this one" | Every message |
| Project instructions (`CLAUDE.md`) | "Never write to the CRM without a yes to the dry run" | The person asks |
| Pack files, newer dated rules | "Dec 10: generate a skills list for every role" | The person approves a change |
| Pack files, older rules | The original resume spec | Superseded by the above |
| Session memory | "Put the full text of a draft inside the approval question" | The person corrects the assistant |

**Precedence:** the person's latest words, then the project instructions, then newer dated rules, then older
ones. Earlier drafts are never a source of anything. Conflicts between pack files are written down
(`pack/README.md`, "Conflicts") rather than silently resolved.

## The claims ledger

The heart of the system. Every statement in a resume, letter or answer must trace to one of:

- the claims ledger (`pack/08-claims-ledger.md`),
- the canonical resume,
- the person's own words in the current conversation.

The ledger has four kinds of entry:

- **Confirmed facts**, with the date and the application where each was confirmed.
- **Approved wording**: exact phrases the person accepted ("co-leads", never "leads").
- **Never claim**: things that sound plausible but are not true, written down so no draft ever drifts into them.
- **Unconfirmed**: things to ask about before use.

Anything else is an **inference**. It is flagged with a number and confirmed or removed before approval. When the
person confirms something new, it goes into the ledger so it is never asked twice.

## How the rules grow

- A correction ("that tool was never used there") becomes a never-claim entry the same day.
- A newly flagged AI tell becomes a pattern in the catalog, with an example, not just a fix in one document.
- A wording the person prefers in one application is proposed as a canonical change; approved changes update
  the canonical resume and are logged so a declined suggestion is never proposed again.
- A preference about how to work ("present decisions as clickable options") goes into session memory.
