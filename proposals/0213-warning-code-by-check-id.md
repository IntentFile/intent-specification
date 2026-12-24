# A warning is confirmed by its check's `id`

- **Status:** released in [1.21](../versions/1.21.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9126
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9232

## The problem

A write that raises a warning is answered with the list of warnings, "a stable code and the
authored message each", and goes through when the caller repeats it naming the codes it confirms.
Nothing says what makes the code stable. Derived from the check's position in its entity's
`checks:` list, it is stable only while that list is: a check added, removed or moved changes the
code of every warning after it, and a caller that confirms a known warning by its code - an
integration, a test, a stored confirmation - stops confirming without anyone having touched that
check. A timesheet model declares "this month has not ended yet - invoice it anyway?" with
`id: runningMonth`; its message is already keyed by that id in the translation catalog, yet the
warning was confirmed by the fifth-check-of-the-entity code, and a sixth check written above it
would have changed it.

A check's `id` exists to be its stable name. The warning's code does not use it.

## The proposed shape

No new key. The `id` a check may already carry names its warning as well as its message:

```yaml
- name: ProjectTimesheet
  checks:
    - { id: runningMonth, kind: compare, field: periodEnd, op: lt, value: CURRENT_DATE,
        status: INVOICED, severity: warn,
        message: "This month has not ended yet - invoice it anyway?" }
```

## Expected behaviour

- The warning of a check that declares an `id` is listed, and confirmed, under the code
  `<Entity>_<id>` - `ProjectTimesheet_runningMonth` - which is also the last segment of the
  message's translation key.
- Adding, removing or reordering the entity's checks does not change that code.
- The warning of a check without an `id` keeps a code derived from the check's kind and position,
  which moves with the list.
- This holds for every check that warns: a `severity: warn` check, a `duplicate`, an
  `itemsCompare`, and a warning asked by an action.

## Edge rules

- A warning has one code. A check with an `id` is not also confirmed by the code its position
  would give it: a caller naming that code is answered the warning again, under `<Entity>_<id>`,
  and nothing is stored. An alias would name a different check after the next reorder.
- The two forms cannot collide: a positional code is not of the form `<Entity>_<id>`.
- Where a check without an `id` survives a model generated without an optional dependency
  (proposal 0186), it keeps the code it has when nothing is left out, as it keeps its translation
  key.
- An `id` is already unique within its entity and an identifier, so the code needs no escaping in
  a comma-separated list.

## Prior art / workarounds

None that survives an edit: a caller can only read the code out of the first answer and repeat it,
which is what a form does, and what an unattended caller - the one that has to know the code in
advance - cannot rely on.

## Specification text

**Anchor:** Checks > Warn and confirm (`severity: warn`, `duplicate`, `itemsCompare`), a new
paragraph and normative block after the section's first normative block.

A warning's code is the name the caller confirms it by. A check that declares an `id` gives its
warning that name, so the code survives any edit of the entity's `checks:` list; a check without
one is named by its kind and position, which an added, removed or moved check changes.

> **Normative.**
> The code of a warning whose check declares an `id` MUST be `<Entity>_<id>`, and MUST NOT depend
> on the position of the check among the entity's checks. The code of a warning whose check
> declares no `id` MUST be derived from the entity, the check's kind and its position, and MUST NOT
> be of the form `<Entity>_<id>`. A warning MUST be confirmed only by its own code: a conforming
> generator MUST NOT accept a positional code for a check that declares an `id`. A check without an
> `id` that stays in a model generated without an optional dependency MUST keep the code it has
> when nothing is left out.

## DSL index

| Key | Where | Meaning |
| --- | --- | --- |
| [`id`](#warn-and-confirm--severity-warn-duplicate-itemscompare) | `entities[].checks[]` | also the stable code its warning is listed and confirmed under, `<Entity>_<id>` |
