# A separation refusal is a conflict that names what was attempted, in the user's language

- **Status:** released in [1.21](../versions/1.21.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/8734
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9168
- **Amends:** [0121 - an approval refuses its submitter](0121-approval-refuses-submitter.md), [0127 - `separateFrom`](0127-permissions-exclusive-extra-roles-separate-from.md)

## The problem

0121 makes a user task whose form offers `approve` refuse the user who submitted what it approves,
and 0127 lets `separateFrom` name the steps (or `personal`, the record's owner). 0121 states the
refusal as a 403 carrying a message that names what the task approves. In practice that falls short
three ways:

- **A 403 is read as "you lack the role".** The refused user holds the role; the rule refuses this
  one instance to them. Clients that quote a refusal's sentence only for an invalid value or a
  refused move do not quote a 403, so the user sees nothing when claiming and a generic failure
  when completing.
- **The message is fixed in the default language.** A message written into the process at
  generation time reaches a user working in another language unchanged, and names the entity, not
  its label in that language.
- **It says "approve" whatever was attempted.** The refusal applies to claiming the task and to
  completing it with any of its actions, and `separateFrom` may be authored on a step that is not
  an approval; a user who chose "Reject" is told they cannot approve.

## The proposed shape

No new key. The example of 0121 must hold as follows:

```yaml
processes:
  - name: leaveApproval
    trigger: { onCreate: LeaveRequest }
    steps:
      - { name: submit,  kind: userTask, args: { assignee: personal, form: SubmitLeave } }
      - { name: approve, kind: userTask, args: { assignee: approver, form: ApproveLeave } }
forms:
  - { name: ApproveLeave, forEntity: LeaveRequest, fields: [fromDate, toDate],
      actions: [approve, reject] }
```

The submitter claiming `approve` is refused with "You cannot take this task: it is about your own
leave request."; completing it with `reject` is refused with "You cannot reject your own leave
request." - each in the submitter's language, the document and the action named by their labels
in that language.

## Expected behaviour

- A separation refusal is a **conflict** (409 where the surface is HTTP), like any other move a
  business rule refuses to a user who holds the role.
- Its message names what the user attempted: taking the task, or the action they chose - the
  action's label as the task's form shows it - and the document the task is about, by its label.
- The message, the document's label and the action's label are all in the language of the request
  that was refused.
- A completion that names no action the task offers is refused in general terms.
- A task that must be claimed before it is completed ([0139](0139-user-task-claim-holds-record.md)) refuses an
  unclaimed completion as a conflict too, in the user's language.

## Edge rules

- The document's label is inserted as a name, not inflected: a translation must read correctly
  whatever the label's grammatical gender or number is.
- A process generated before this rule carries the fixed message; an implementation MAY keep
  refusing such a process with that message, as a conflict, until it is regenerated.
- A document owned by another model is named by its label in the default language when the
  generating model cannot name its translation.

## Prior art / workarounds

None in the model. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9168.

## Specification text

**Anchor:** Processes & forms > processes > Task assignment - replaces the second sentence of the
normative block 0121 appended there.

> **Normative.**
> The refusal MUST be a conflict (409 where the surface is HTTP), not an authorization failure. Its
> message MUST name what the user attempted - taking the task, or completing it with the action
> they chose, named by that action's label - and the document the task is about, by its label, and
> MUST be resolved in the language of the refused request, the labels included. A completion naming
> no action the task offers MAY be refused in general terms.

## DSL index

No new row; the `processes` and `forms` rows are unchanged.
