# A key of a multilingual entity is compared in its stored values, whatever the writer reads in

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9596
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9607

## The problem

A read of a `multilingual: true` entity is served in the reader's language. An implementation that
checked `unique: { ignoreCase: true }` and `checks: duplicate` with such a read compared the value
being written - a stored, untranslated value - with the other records' translations. The writer's
language then decided the answer: in one language a value differing from a stored one only in case
was accepted, the duplicate the rule exists to prevent, and a value stored nowhere was refused
because it equals another record's translation.

## The proposed shape

No new key.

## Expected behaviour

- `unique: { ignoreCase: true }` and both forms of `checks: duplicate` (the warning and the refusal
  at a status gate) compare the value written with the other records' stored values.
- The same write gets the same answer whatever language its writer reads in.

## Edge rules

- What a duplicate warning shows about the other record is not changed by this proposal.

## Prior art / workarounds

`translatable: false` on the field keeps it out of the translations, at the cost of translating it.
Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9607.

## Specification text

**Anchor:** Entities & fields > unique: ignoreCase — a key in any letter case, at the end of its
normative block:

> On a `multilingual: true` entity the comparison MUST be made with the other records' stored
> values, never with their translations, so the answer does not depend on the language the writer
> reads in. The same holds for `checks: duplicate`, in its warning and in its refusal at a status
> gate.

## DSL index

No new row.
