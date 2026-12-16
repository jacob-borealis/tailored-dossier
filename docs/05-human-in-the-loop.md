# 5. The person in the loop

The assistant does the work; the person makes the decisions. Each decision point is a question with clickable
options, the recommended one first and the alternatives in the same list:

| Gate | Typical options |
| --- | --- |
| After the screen | Proceed (Recommended) / Pass |
| A choice the facts cannot settle | e.g. how to count years of management: don't state / state three / state about five |
| After the drafts | Approve (Recommended) / Revise / Hold |
| A suggested canonical change | Approve / Keep pending / Decline |
| After the CRM dry run | Apply (Recommended) / Apply as Applied / Hold |
| After "submitted" | Apply (move to Applied) / Hold |

Rules that keep the gates honest:

- **The question carries what is being approved.** The dialog may hide the rest of the message, so a short
  piece of writing goes inside the question in full, and longer drafts are sent as files first.
- **A yes covers one plan.** Approval of a dry run applies to that plan only; a changed plan is shown again.
- **Recommendations come with reasons and gaps.** "Pass" is recommended when required items are missing, but the
  person may proceed anyway; that decision is recorded with the application.
- **Corrections become rules.** When the person corrects the assistant, the correction is saved where it will be
  read next time: the ledger, the AI-tell catalog, or session memory.
