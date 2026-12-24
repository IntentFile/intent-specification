# Values a duplicate check leaves out

- **Status:** released in [1.21](../versions/1.21.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9195
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9220

## The problem

A `duplicate` check compares every non-empty value of its fields. Some fields legitimately carry one
stand-in value on many records: a VAT number is free text, and the customers who have none are all
entered with the same placeholder, because the register they are reported in needs a number on
every row. "A customer with this VAT number already exists" must never be asked for the placeholder,
and the only way to have the question at all is to have it for the placeholder too.

`duplicate` takes `fields`, and `status` / `among` for its refusing form. `when` is a key of other
check kinds, and nothing says what it means on a `duplicate`: a file that carries one reads as a
conditional check, and is not one.

## The proposed shape

`except` on a `duplicate`: the values that repeat nothing.

```yaml
entities:
  - name: Customer
    checks:
      - { kind: duplicate, fields: [vatNumber], except: ['999999999999999'],
          message: "A customer with this VAT number already exists: {match}" }
```

## Expected behaviour

- A record whose value is one of `except` raises no warning, however many other records carry the
  same value - exactly as a record whose value is absent.
- Every other value is compared as before: a second record with the same VAT number is asked about.
- A value is recognised as excepted the way the check compares values: ignoring letter case and
  surrounding spaces.
- The refusing form (`status` + `among`, [0168](0168-duplicate-refused-at-a-status-gate.md)) leaves
  the same values out: a record carrying one is never refused the move.
- The rule for an update is unchanged: asked only when the update changes a compared field.

## Edge rules

- `except` is taken by a `duplicate` over exactly one field, and that field is a text field. Over
  several fields the list would not say whose values it holds.
- Each entry is quoted text. A bare number is rejected: `999999999999999` unquoted is a number, and
  no longer the text a person types into the field.
- An empty list and a blank entry are rejected - an absent value already repeats nothing.
- `except` on any other check kind is rejected.
- `when` on a `duplicate` is rejected, naming `except`.

## Prior art / workarounds

None that keeps the question: dropping the check loses it for real numbers; keeping it asks about
every placeholder record.

A condition (`when: "vatNumber != '999999999999999'"`) was considered and not taken. The condition
grammar of `requiredWhen` / `forbidWhen` compares a value exactly, while a `duplicate` compares text
ignoring case and surrounding spaces, so the placeholder typed with a trailing space would be
asked about again; and a condition over other fields ("only for companies") is a different
feature, with its own question of whose condition holds - the record written, or the one it
collides with.

## Specification text

**Anchor:** Checks > Warn and confirm (`severity: warn`, `duplicate`, `itemsCompare`), a new
paragraph, example and normative block appended after the normative block on the gated `duplicate`.

A `duplicate` over one text field may list the values that repeat nothing - a placeholder many
records legitimately share:

```yaml
- { kind: duplicate, fields: [vatNumber], except: ['999999999999999'],
    message: "A customer with this VAT number already exists: {match}" }
```

> **Normative.**
> `except` MUST be accepted on a `duplicate` whose `fields` names exactly one field of a text type,
> as a non-empty list of quoted text values, and MUST be rejected on a `duplicate` over several
> fields or over a field that is not text, when empty, when an entry is blank or is not text, and on
> every other check kind. A record whose value of that field equals an entry of `except` - compared
> ignoring letter case and surrounding white space - MUST be treated as a record whose value is
> absent: it MUST NOT raise the warning, and MUST NOT be refused by a `duplicate` that declares
> `status:`. Every other value MUST be compared as without `except`. `when` MUST be rejected on a
> `duplicate`.

## DSL index

| Key | Where | Meaning |
| --- | --- | --- |
| [`except`](#warn-and-confirm--severity-warn-duplicate-itemscompare) | `entities[].checks[]` (`kind: duplicate`) | the values of the check's one text field that repeat nothing: a record carrying one is neither asked about nor refused |
