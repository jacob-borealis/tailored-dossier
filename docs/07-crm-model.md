# 7. The CRM model

| Record | One per | Key fields |
| --- | --- | --- |
| Company | employer | name, website |
| Job posting | application | title (exactly as posted), link, work setup, pay range, target base and OTE, status, found and applied dates |
| Note | document | title `<Kind>, <date>: <title> at <company>`; the job description, resume, cover letter, skills list, answers |
| Attachment | built file | the Word files actually sent |
| Person | contact | name, LinkedIn, title, company |
| Outreach (opportunity) | person contacted | stage, channel, date sent, follow-up due dates |

Statuses: `FOUND`, `APPLIED`, `SCREEN`, `INTERVIEWING`, `FINAL_ROUND`, `OFFER`, and the closed ones `DECLINED`,
`REJECTED`, `WITHDRAWN`. Status moves only forward; a closed status never reopens.

Notes are keyed by their title, which carries the date, so a revised draft on the same day replaces its note and
a later revision adds a new one. Attachments are compared by content, so an unchanged file is never uploaded twice.

`application.json` is the contract between the folder and the CRM; see
[the example](../applications/harbor-analytics/director-data-platform/application.json).
