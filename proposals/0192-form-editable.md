# The fields a task form writes back - `editable:` on a form

- **Status:** released in [1.20](../versions/1.20.md)
- **Issue:**
- **Implementation:** Eclipse Dirigible - already implemented. The write-back held to the entity's
  rules inside the completion: https://github.com/eclipse-dirigible/dirigible/issues/7552
  (https://github.com/eclipse-dirigible/dirigible/pull/7582); a completion writing only its own
  record and its form's editable fields: https://github.com/eclipse-dirigible/dirigible/issues/8094
  (https://github.com/eclipse-dirigible/dirigible/pull/8247).

## The problem

The specification uses `editable:` and never defines it. The forms section of 1.19 says a
cross-model `relation.field` "cannot be listed in `editable:`, which takes a plain field or a to-one
relation of `forEntity` and never a dotted path", and its Normative block refuses such an entry -
but no passage says what `editable:` is, what a form does with the fields it lists, when their
values reach the record or what happens when the record refuses them, and Appendix A has no row for
it. The entities section already speaks of "a task form's write-back" without a definition to point
at.

The need is ordinary. An approver reads a ticket and has to enter the solution before resolving it;
a clerk reviewing a fine has to pick the driver it belongs to. Without `editable:` a task form only
shows the record, and the value has to be entered on the record's own page before the task is
completed - two actions where the process describes one.

## The proposed shape

```yaml
processes:
  - name: TicketResolution
    trigger: { onCreate: Ticket }
    steps:
      - { name: resolve, kind: userTask, args: { assignee: agent, form: ResolveTicket } }
      - { name: done,    kind: end }

forms:
  - name: ResolveTicket
    forEntity: Ticket
    fields: [subject, solution, assignee]
    editable: [solution, assignee]        # a plain field and a to-one relation of Ticket
    actions: [resolve]
```

## Expected behaviour

- A form used by a user task shows its fields read-only. A field listed in `editable` is an input
  instead - typed as the field is declared, marked required when the field is `required`.
- An `editable` entry naming a to-one relation is a picker over the related entity's records,
  marked required when the relation is `required`; the chosen record's key is what is written.
- When the task is completed - by whichever of the form's actions - the values entered in the
  editable fields are written to the record the process runs on, in one write that touches only
  those fields. A field the completion carries no value for is left as stored.
- The edits are held to the entity's own rules before anything is written: with the edits applied,
  the record must satisfy what a user's save of it must - a required value, a length, a pattern, the
  entity's checks. A refusal refuses the completion: the person is answered with the rule's own
  message, the task stays where it was, and nothing is written.
- The write happens as part of the completion, before the task's own `setRelationField`, before the
  step's `onStepCompleted` event and before the next step runs.
- A completion writes nothing else. A value submitted for a field the task's form does not list in
  `editable` is dropped, and the record written is always the task's own, whatever key the
  submission carries.

## Edge rules

- `editable` is a list of names; omitted, it is empty and the task form is read-only throughout.
- Every entry must also be in the form's `fields`: only a displayed field can be edited.
- An entry is a plain field of `forEntity` or one of its to-one relations. A dotted `relation.field`
  is refused, same-model or cross-model.
- A relation is refused when it is the `function: EntityStatus` relation, the composition parent, or
  a cross-model relation, and when the form is not a task form whose `forEntity` is the trigger
  entity of every process that uses it.
- A form used by several user tasks writes back at each of them, each on its own completion.
- On a form no user task uses, plain fields in `editable` change nothing: the form generates as it
  does without the key.
- `items:` is unaffected: the lines of a task form stay read-only.

## Prior art / workarounds

The value entered on the record's own page before the task is opened, with a check gating the
status the task moves the record to; or, for a related record, an ordinary form plus a guarded
`transitions:` button outside the process. The reference implementation has generated the task
form's write-back for a long time; this proposal writes down what it does.

## Specification text

**Anchor:** Processes & forms > forms: a new subsection *editable — the fields a task form writes
back* follows the section's Normative block (the one beginning "For a cross-model `relation.field`"),
before *items — the lines of the record*.

#### editable — the fields a task form writes back

A form used by a user task presents the record for a decision, so its fields are shown read-only.
`editable` lists the ones the person may fill in or change while deciding - the solution entered
before a ticket is resolved, the driver picked for a fine:

```yaml
forms:
  - name: ResolveTicket
    forEntity: Ticket
    fields: [subject, solution, assignee]
    editable: [solution, assignee]
    actions: [resolve]
```

An entry is a plain field of `forEntity` or one of its to-one relations, and is also listed in
`fields`. A plain field becomes an input typed as the field is declared; a relation becomes a picker
over the related entity's records. When the task is completed the values are written to the record
the process runs on - the process's `trigger` entity - as part of the completion itself: the edits
are first held to the entity's own rules, and a refusal leaves the task open and the record
untouched, with the rule's message shown to the person who submitted the form.

> **Normative.**
> `editable`, when present, is a list of names; omitted, it is empty. Each entry MUST be listed in
> the form's `fields` and MUST name a field `forEntity` declares or a to-one relation of
> `forEntity`; an entry that is a dotted `relation.field` path, an entry not in `fields`, and an
> entry that is neither MUST be reported as authoring errors naming the form and the entry. An
> entry naming a relation MUST also be reported when the relation is the `function: EntityStatus`
> relation, the composition parent or a cross-model relation, when no user task uses the form, and
> when `forEntity` is not the trigger entity of every process that uses the form as the form of a
> user task.
>
> On the form of a user task a conforming generator MUST render every plain field and to-one
> relation of `fields` read-only unless `editable` lists it. A listed field MUST be an input typed
> as the field is declared and a listed relation a picker over the records of the related entity
> whose value is the chosen record's key; each MUST be marked required when the field or relation
> is `required`. A form that is not the form of a user task MUST generate exactly as it does
> without `editable`.
>
> When the user task is completed, by any of the form's actions, the values the completion carries
> for the form's `editable` entries MUST be written to the record the process instance runs on, in
> the field's declared type. The write MUST touch only those fields, so that a change another
> writer made to any other field of the record is not reverted, and an entry the completion carries
> no value for MUST be left as stored. Before anything is written, the record with the edits
> applied MUST be held to the rules a user's save of the record holds its values to - a `required`
> value, a `length`, a `pattern`, and the entity's `checks` that apply to a user write. When one
> refuses, the completion MUST be refused with that rule's own message as a client error, the task
> MUST stay open, and the record MUST NOT be written. The write MUST take effect with the
> completion, before a `setRelationField` the same user task declares, before the step's
> `onStepCompleted` event and before the next step runs. On an `audit: true` entity the write MUST
> move `UpdatedAt` and `UpdatedBy`, the latter to the user who completed the task.
>
> A completion MUST NOT write anything else to the record or to the process: a value it carries
> for a name that is neither the action nor one of the form's `editable` entries MUST be ignored
> without refusing the completion, and MUST NOT become available to a later step; the record
> written MUST be the one the process instance runs on, whatever key the completion carries. A
> form used by several user tasks MUST be written back at each of them, each on its own completion.
> A form declaring no `editable` MUST generate exactly as before, and its completion writes nothing
> to the record.

## DSL index

| Construct | What it does |
| --- | --- |
| [`forms[].editable`](#editable--the-fields-a-task-form-writes-back) | the fields of a task form a person may fill in - a plain field as an input, a to-one relation as a record picker; written to the record when the task is completed, held to the entity's own rules first, a refusal leaving the task open |
