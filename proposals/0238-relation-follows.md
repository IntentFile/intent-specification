# A to-one that follows a lookup by a typed value, until the user picks one

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9326
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9343

## The problem

A chart of accounts numbers its accounts by prefix: account `5081` belongs under `508`, which belongs
under `50`; the first digit names the category; an account takes its parent's settlement class
unless told otherwise. The person entering a new account types the number and expects the parent,
the category and the class to be there, selected and editable, before the save - a value the system
will fill should be visible, and changeable, in the form, never set behind the user's back. Nothing
says that today:

- `dependsOn` with `valueFrom` copies a value from a record the user has ALREADY picked; it cannot
  pick a record by what was typed. On a relation, `dependsOn` is the filter cascade: the option list
  narrows to the parent's class, so the user can no longer pick another class.
- `follows:` on a date computes a date from other values; it knows no relations.
- A calculated action on create fills the relation once, on the server: the form shows it empty
  until the record is reopened.

## The proposed shape

One key on a to-one relation, `follows:`, in one of three shapes:

```yaml
entities:
  - name: Account
    fields:
      - { name: number, type: string }
    relations:
      - { name: Parent,          kind: manyToOne, to: Account,         follows: "longestPrefix(number)" }
      - { name: Category,        kind: manyToOne, to: Category,        follows: "lookup(id, substring(number, 1, 1))" }
      - { name: SettlementClass, kind: manyToOne, to: SettlementClass, follows: "Parent.SettlementClass" }
```

- `longestPrefix(<text field>[, <target field>])` - the record of the relation's target whose
  `<target field>` holds the longest proper prefix of the text. The target field is the one named
  like the text field unless a second operand names it.
- `lookup(<target field>, <text field>)` or `lookup(<target field>, substring(<text field>, <from>,
  <length>))` - the one record of the target whose field equals the text, or the part of it that
  starts at the 1-based position `<from>` and is `<length>` characters long.
- `<to-one>.<to-one>` - the record another to-one relation of the entity points at, through a to-one
  of that record: the target's own value of the same relation.

## Expected behaviour

- **The form shows the record before the save.** In a form that edits the entity, changing the text
  (or, for the third shape, the relation it goes through) selects the record in the relation's
  picker.
- **A record the user picks stays.** The relation is recomputed only while it is empty or still
  holds the record the form computed; once it holds another, a change of an input no longer moves it.
  Emptying it makes it follow again from the next change.
- **A stored record is told apart by what it holds.** A form opened on a stored record treats a
  relation equal to the computed record as followed, and any other as the user's own.
- **A write fills the relation only when it arrives empty.** A create that leaves it out stores the
  found record; one that sends a record stores that record. An update that leaves it out keeps the
  stored one. A following relation therefore cannot be cleared: it follows again.
- **No match leaves it empty.** A text with no proper prefix, no record carrying it, or - for
  `lookup` - several records carrying it (the write picks none of several), leaves the relation as it
  is. A record never follows itself: only a PROPER prefix matches.
- **Chained relations follow the record just found.** Within one write the lookups by text are
  evaluated first, so a `<to-one>.<to-one>` relation reads the parent the lookup selected.

## Edge rules

- `follows:` on a relation is valid on a same-model `manyToOne` / `oneToOne` only, and only in the
  shapes above; any other expression is an authoring error.
- The text field is a string field of the entity. The compared target field is a string field for
  `longestPrefix` and a string or an integer field for `lookup`. In `substring`, `<from>` counts
  from 1 and `<length>` is at least 1.
- In `<to-one>.<to-one>` the first relation is another same-model to-one of the entity, and the second
  a same-model to-one of its target, ending at the entity the relation itself points at.
- A following relation is one the user may pick, so `follows:` is an authoring error beside a
  cross-model target, `function: EntityStatus`, `composition`, `readOnly`, `personal`, `partner`,
  `owner`, a calculated action, `dependsOn`, `fixedAfterCreate`, `fixedWhenReferenced`, `init` and on
  a `subset`.
- A system write of selected columns does not apply the lookup.
- A form that does not preview the relation is still correct: the write fills an empty one.

## Prior art / workarounds

A calculated action on create, hand-written per entity, with the consequences listed above. Extending
`dependsOn` was considered: it reacts to a record the user picked, so a lookup by a typed value is a
different trigger, and on a relation it already means the filter cascade.

## Specification text

**Anchor:** Relations & multi-model > relations - a new subsection after *Which target rows a picker
offers - `pickable`*, before *Many-to-many*; and a row in the *Relation attributes* examples.

The example row:

```yaml
- { name: Parent, kind: manyToOne, to: Account, follows: "longestPrefix(number)" }   # follows until the user picks one
```

The subsection:

#### follows - a to-one that follows a lookup

A value the system will fill should be visible, and changeable, before the save. `follows:` on a
to-one relation states how the record is found from what the user types, in one of three shapes:

```yaml
- { name: Parent,          kind: manyToOne, to: Account,         follows: "longestPrefix(number)" }
- { name: Category,        kind: manyToOne, to: Category,        follows: "lookup(id, substring(number, 1, 1))" }
- { name: SettlementClass, kind: manyToOne, to: SettlementClass, follows: "Parent.SettlementClass" }
```

The parent of account `5081` is the account numbered `508` if there is one, else `50`, else `5`; its
category is the one whose key is the first digit; its class is the one its parent carries.

**Normative.** `follows:` is valid on a same-model `manyToOne` / `oneToOne` that is not
`function: EntityStatus`, a composition, `readOnly`, `personal`, `partner`, `owner`, calculated, `dependsOn`,
`fixedAfterCreate`, `fixedWhenReferenced`, `init`-ed or a subset, as `longestPrefix(<text field>[, <target field>])`,
`lookup(<target field>, <text field>)`, `lookup(<target field>, substring(<text field>, <from>, <length>))`
or `<to-one>.<to-one>`; any other expression, an operand of another type, and a path that does not
end at the relation's own target are authoring errors. A write MUST store the found record when the
relation arrives empty, MUST NOT replace a record the caller sent, MUST keep the stored record on an
update that leaves the relation out, MUST leave the relation as it is when no record, or several
records, match, and MUST evaluate the lookups by text before the `<to-one>.<to-one>` relations. A
`longestPrefix` MUST consider proper prefixes only. A generated form that edits the relation MUST
recompute it when an input changes while it is empty or holds the record the form last computed, and
MUST NOT change it once it holds another.
