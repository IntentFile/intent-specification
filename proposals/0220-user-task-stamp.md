# stamp - who completed a user task, and when, on its record

- **Status:** released in [1.22](../versions/1.22.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9248
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9257

## The problem

Nearly every approval wants its decision's author and time on the record it decided: on the
record's page ("approved by, approved at"), in a list, in a report, in a notification body
(`Approved by {decidedBy}`), and for an audit. Who completed a user task is known to the
implementation - it records the completer at completion, which is what the separation of duties
reads - but nothing in 1.19 writes it on the record. Each application that shows it carries the
same hand-written step after the task, reading an implementation-internal value whose name is part
of no contract and writing two fields.

A setter step after the task does not close the gap: `setField: decidedAt, value: "{now}"` records
when the flow reached the setter, not when the task was completed, and no setter value names the
completer.

## The proposed shape

```yaml
- name: review
  kind: userTask
  args:
    assignee: approver
    form: ReviewRequest
    stamp: { by: decidedBy, at: decidedAt }
```

`by` names a string field of the process's trigger record, or a to-one relation of it to the entity
that declares `identity:`; `at` names a timestamp field of it.

```yaml
entities:
  - name: Request
    fields:
      - { name: decidedBy, type: string, length: 200, readOnly: true }
      - { name: decidedAt, type: timestamp, readOnly: true }
    relations:
      - { name: ApprovedBy, kind: manyToOne, to: Employee }   # Employee declares identity: email
```

## Expected behaviour

- **When the task is completed**, by whatever path, the trigger record's `by` member receives who
  completed it and its `at` field receives the moment of completion.
- **`by` as a string field** receives the completer's login. **`by` as a to-one relation** receives
  the record of the identity entity whose identity value is the completer's login; when no such
  record exists, the relation is left as it is and the rest of the stamp is still written.
- **Inside the completion.** Both are written as part of completing the task; a stamp that cannot
  be written fails the completion rather than going missing.
- **A system write.** The stamp is written by the implementation, not through a form, so the
  stamped fields can be read-only for people. It does not re-fire update reactions.
- A task completed again (a loop back to it) stamps again: the record carries the latest decision.

## Edge rules

- `stamp` is a user-task arg, a map with `by`, `at`, or both. An empty map, a value that is not a
  map, or any other key is an authoring error.
- The process MUST have a trigger entity; a `stamp` on a process without one is an authoring error.
- `by` MUST name a string field, or a to-one relation, of the trigger record itself (not one hop
  away). A field of another type is an authoring error. A relation whose target declares no
  `identity:` is an authoring error - checked when the file is read for a target of the same model,
  at generation for one of another model.
- `at` MUST name a timestamp field of the trigger record.
- `stamp` on any other step kind is an authoring error.
- A file written for 1.19 declares no `stamp` and regenerates unchanged.

## Prior art / workarounds

A hand-written step after the user task that reads the implementation's record of the completer
and writes two fields. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9257.

## Specification text

**Anchor:** Processes & forms > processes > Task assignment, after 0139's normative block
(`onClaim` / `onUnclaim`).

A user task may stamp its decision on the record it decided: `stamp` writes who completed the task
into a member of the trigger record, and when into a timestamp field of it.

```yaml
- { name: review, kind: userTask,
    args: { assignee: approver, form: ReviewRequest,
            stamp: { by: decidedBy, at: decidedAt } } }
```

`by` is a string field (the completer's login) or a to-one relation to the entity that declares
`identity:` (the completer's record); `at` is a timestamp field. Either may stand alone.

> **Normative.**
> A user task declaring `stamp` MUST, when it is completed by any path and as part of that
> completion, write the moment of completion into the `at` field and who completed the task into
> the `by` member of the process's trigger record: the completer's login into a string field, or,
> into a to-one relation, the record of the identity entity whose identity value is that login. A
> stamp that cannot be written MUST fail the completion. When no identity record maps to the
> completer, the relation MUST be left unchanged and the rest of the stamp written. The completer
> MUST be the one the implementation recorded at completion, never taken from the request's data.
> The stamp MUST NOT re-fire update reactions. A `stamp` that is not a map naming `by`, `at` or
> both, any other key, a process without a trigger entity, a `by` that is neither a string field nor
> a to-one relation of the trigger record, a relation whose target declares no `identity:`, an `at`
> that is not a timestamp field of the trigger record, and a `stamp` on a step that is not a user
> task MUST be reported as authoring errors.

## DSL index

| Construct | What it does |
| --- | --- |
| [`stamp`](#task-assignment) | on a user task: `{ by, at }` - who completed the task (a login field or an identity relation) and when (a timestamp field), written on the trigger record |
