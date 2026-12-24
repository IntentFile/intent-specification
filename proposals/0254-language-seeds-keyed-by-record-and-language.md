# Two translation seeds of one entity are two sets of translations

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9595
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9600

## The problem

An entity translated into two languages has two translation seeds, one per language, and both fill
the one translation table of the entity. 1.19 says what a translation seed carries - the base row's
`id` and the translatable fields - but not what identifies one of its rows. An implementation that
identified a translation row by a number of its own, counted from 1 in every seed, took the first
row of one language's seed for the first row of the other's: the seed imported last replaced the
other language's translations, and any later import of one language erased the other. Nothing was
reported, and a reader of the lost language saw the base values as if no translation existed.

The same gap let two rows for one record and language through, and a translation of a record that
no seed creates.

## The proposed shape

No new key. `language:` and `rows:` keep their meaning.

## Expected behaviour

- A translation is identified by the record it translates and its language. Two translation seeds
  of one entity, in different languages, fill different rows, whatever order they are imported in.
- Importing a language's seed again updates that language's translations of the records it names
  and adds the ones it did not have, and does not touch another language's translations.
- A record translated twice into one language - in one seed, or in two seeds of the same entity
  and language - is an authoring error, reported with the seed's name.
- A translation of a record that the entity's inline seed rows do not declare is an authoring
  error, reported with the seed's name, where those rows are known: an entity whose base data comes
  from a file, or has a row without its `id`, is not checked.

## Edge rules

- Whether an import updates an existing translation follows the seed's re-import semantics, as for
  any seed: one that updates existing rows updates the translation of the same record and language;
  one that only adds missing rows leaves it as it is.
- Removing or reordering the rows of a translation seed changes nothing for the rows that remain.

## Prior art / workarounds

One translation seed per entity, or a hand-written import that numbers the rows of every language
apart. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9600.

## Specification text

**Anchor:** Data, seeds & naming > seeds, after the paragraph "A seed with `language: <code>` is a
**translation** seed: ...":

> **Normative.** A translation row is identified by the record it translates (its `id`) and the
> seed's language. An implementation MUST import the translation seeds of one entity so that a
> language's rows never replace another language's, in any import order, and so that importing a
> language's seed again updates that language's translations of the records it names (when the
> seed updates existing rows) and adds the missing ones. A record translated more than once into
> one language - within one seed or across the entity's translation seeds of that language - is an
> authoring error. A translation of a record the entity's inline seed rows do not declare is an
> authoring error where every base row is known; both are reported with the seed's name.

## DSL index

No new row: the existing `seeds` row ("initial data, CSV-backed sets, translations") covers it.
