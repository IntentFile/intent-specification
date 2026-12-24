# A value the implementation issues is never translated

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9614
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9628

## The problem

1.19 says a `multilingual: true` entity's string-typed properties gain per-language values, unless
marked `translatable: false`. A numbered field (`number:`) is a `string` field whose value the
implementation issues; so, by that rule, it is translatable and a translation seed may set it. An
implementation also adds properties of its own to an entity - a stored display name for `label:`,
the reference to the process a record started - which it kept in the translation table too. Nobody
translates such a value, and a condition on it, read through the translation, could not use the
stored column's index: a lookup by a document number or a process reference scanned the table.

## The proposed shape

No new key. A `uuid` field is not `string`-typed and was never translatable; this proposal states it.

## Expected behaviour

- A value the implementation issues carries no translation, as if marked `translatable: false`: a
  `uuid` field, a field with `number:`, and every property the implementation adds to an entity on
  its own.
- A translation seed that sets a `uuid` or a numbered field is an authoring error.

## Edge rules

- An implementation upgrading a deployment keeps its stored values; it only stops reading them as
  translations.

## Prior art / workarounds

`translatable: false` on a numbered field. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9628.

## Specification text

**Anchor:** Data, seeds & naming > Multilingual data > Keys, not labels — `translatable: false`,
after its normative block:

> **Normative.** A value the implementation issues carries no per-language value, as if marked
> `translatable: false`: a `uuid` field, a field with `number:`, and every property the
> implementation adds to the entity on its own. A translation seed that sets a `uuid` or a numbered
> field is an authoring error.

## DSL index

No new row.
