# A following to-one with a fallback, and a read-only following to-one

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9475
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9487
- **Builds on:** [0238 - a to-one that follows a lookup](0238-relation-follows.md)

## The problem

`follows:` on a to-one relation (proposal 0238) finds a record from what the user types and leaves
the relation to the user from then on. Two rules a chart of accounts needs do not fit it:

- **"The parent's settlement class, else None."** An account without a parent - a new two-digit
  group - has nothing to follow, and the relation stays empty. Other parts of the application refuse
  an empty class, so the fallback is load-bearing, and `init:` and a calculated action are authoring
  errors beside `follows:`.
- **"The category is the one the number's first digit names" - always.** A following relation is the
  user's to re-pick and is kept on an update, so after a renumbering the category is the old one,
  and nothing stops a caller from sending another. `follows:` beside `readOnly` is an authoring
  error.

Both are written today as hand-written server actions, which fill the relation on save: the form
shows nothing until the record is reopened.

## The proposed shape

Two additions to `follows:` on a to-one relation; the scalar form keeps its meaning.

```yaml
entities:
  - name: Account
    fields:
      - { name: number, type: string, required: true }
    relations:
      - { name: Parent, kind: manyToOne, to: Account, follows: "longestPrefix(number)" }
      # a fallback: the parent's class, else the seeded class None
      - name: SettlementClass
        kind: manyToOne
        to: SettlementClass
        required: true
        follows: { of: Parent.SettlementClass, otherwise: None }
      # read-only: derived from the number on every write, never picked
      - name: Category
        kind: manyToOne
        to: Category
        required: true
        readOnly: true
        follows: "lookup(id, substring(number, 1, 1))"
```

- **The object form** `follows: { of: <expression>, otherwise: <record> }`. `of` is any expression the
  scalar form takes; `otherwise` names one record of the relation's target, by its key or by the name
  of a row the model seeds, exactly as `init:` does. A mapping with `of` alone is the scalar form.
- **`readOnly: true` beside `follows:`** (either form) makes the relation *derived*: its value is what
  the expression gives, for as long as the record exists.

## Expected behaviour

### A fallback

- **Nothing to follow gives the fallback.** Wherever the scalar form leaves the relation empty - no
  record matches, several match a `lookup`, the text is empty, the relation a path goes through is
  empty or its record carries nothing - the relation takes the `otherwise` record.
- **Everything else is the scalar form's.** A record the caller sends is stored; an update that leaves
  the relation out keeps the stored one; the fallback is taken only by a relation that would
  otherwise be written empty.
- **The form shows it.** A form that previews the relation shows the fallback where it would show
  nothing, under the same rule as any followed record: it moves while the relation is empty or holds
  the record the form computed, and a record the user picks stays.
- **A following relation with a fallback may be `required`.** It is never written empty.

### A read-only following relation

- **The form shows it and never offers it.** The relation's picker is rendered disabled. A form that
  previews `follows:` recomputes it on every change of an input, shows nothing when nothing matches,
  and does not ask the user for it as a required input.
- **Every write derives it.** A create and an update store what the expression gives for the record
  as written - the fallback when it gives nothing and one is named - whatever the request carried for
  the relation. This holds for every writer of the record, not only the generated forms: an import,
  a document created from another, a posting, a scheduled generation, a workflow write. A change of
  the input therefore moves the relation; a stored value is never kept against it.
- **It may be `required`.** When the expression gives nothing, no fallback is named and the relation
  is required, the write is refused as a validation error (HTTP 400) about the input, in the
  reader's language: for a lookup by text, the typed field, quoting its value; for a
  `<to-one>.<to-one>` path, the relation it goes through. When the input itself is missing, the
  refusal is the ordinary one for a missing required value.
- **Optional and unmatched is empty.** A derived relation that is not required and finds nothing is
  stored empty - also when it held a record before.

## Edge rules

- `otherwise:` names a record of the relation's own target. A name is resolved against the rows the
  model seeds for the target; a name that is no seeded row is an authoring error, and so is a key the
  model's own seeds of the target do not hold. When the model does not seed the target, the key
  cannot be checked at authoring time: a write that falls back to a record that does not exist is
  refused like any reference to a missing record.
- `otherwise:` and `readOnly: true` combine: the relation is derived, takes the fallback when nothing
  matches, and never refuses for want of a match.
- A read-only following relation is not subject to the rules of a plain `readOnly` relation - "a
  value a create carries is dropped, an update keeps the stored one", "not `required` unless the
  entity is system-written" - since its value is neither kept nor a caller's: it is computed.
- The field a read-only relation follows MUST be one a caller sets: a `readOnly` field and a numbered
  (`number:`) field are authoring errors there, because the platform writes them after the relation
  is derived.
- `readOnly` remains an authoring error beside `function: EntityStatus`, `composition`, `personal`,
  `partner`, `owner`, a calculated action and the fixed keys; `follows:` remains one beside those
  and beside `dependsOn`, `init` and on a `subset`.
- A system write of selected columns derives nothing, as it applies no lookup (0238).
- A form that does not preview `follows:` shows a read-only following relation disabled and empty
  until the save; the write derives it.

## Prior art / workarounds

A calculated action per relation, on create for the fallback and on update for the derived relation:
correct on the server, invisible in the form until the record is saved, and one hand-written class
per relation for what is a lookup. Allowing `init:` beside `follows:` was considered for the
fallback: `init:` is the column's default, applied before anything follows, so the relation would
never be empty and would never follow. A separate key (`followsOtherwise:`) was considered: the
fallback belongs to the expression it completes, and a mapping keeps the two together.

## Specification text

**Anchor:** Relations & multi-model > relations > *follows - a to-one that follows a lookup* (0238) -
appended to that subsection, after its normative paragraph.

A following relation may name the record it takes when there is nothing to follow, and may be
read-only:

```yaml
- { name: SettlementClass, kind: manyToOne, to: SettlementClass, required: true,
    follows: { of: Parent.SettlementClass, otherwise: None } }       # the parent's class, else None
- { name: Category, kind: manyToOne, to: Category, required: true, readOnly: true,
    follows: "lookup(id, substring(number, 1, 1))" }                 # derived on every write
```

`follows: { of, otherwise }` is the scalar form plus a fallback: `otherwise` is a record of the
relation's target, by key or by the name of a seeded row. Beside `readOnly: true` the relation is
derived - shown, never picked, and computed again on every write.

**Normative.** `follows:` on a to-one relation is an expression or a mapping `{ of: <expression>,
otherwise: <key or seeded name> }`; any other key in the mapping, a mapping without `of`, a name that
is no seeded row of the target and a key the model's own seeds of the target do not hold are
authoring errors. A write that would store the relation empty MUST store the `otherwise` record
instead, and a following relation that names one MAY be `required`. `follows:` MAY stand beside
`readOnly: true`; such a relation MAY be `required`, and the field it follows MUST NOT be `readOnly`
or numbered. Every write of the record - a create and an update, by any writer - MUST store for a
read-only following relation what its expression gives for the record as written, or the `otherwise`
record when it gives nothing, and MUST NOT store a value the caller sent for it or keep the stored
one. When it gives nothing, no `otherwise` is named and the relation is `required`, the write MUST
be refused as a validation error naming the field or relation it follows, unless that input is
itself missing. A generated form MUST render a read-only following relation disabled, MUST NOT
require it of the user, and - where it previews `follows:` - MUST show the `otherwise` record where
the expression gives nothing and recompute a read-only relation on every change of its input.
