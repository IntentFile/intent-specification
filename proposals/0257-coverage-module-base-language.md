# Untranslated data is judged by the module's base language and by complete translations

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9599
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9609

## The problem

1.19 asks an implementation that reports untranslated data to count, per supported language
"other than the default one", the records with no translation in it. The language a record's own
values are written in is not the deployment's default: it is the language of the module that seeds
the entity, the first entry of its `languages:`. A deployment whose first language differs was told
its records lacked a translation into the language they are written in, and never told about the one
they lack. The rule also counted a translation that leaves some translatable values empty, which a
reader then sees in the base language, as complete.

## The proposed shape

No new key. The first entry of `languages:` gains a meaning it already had in practice: the language
the module's records are written in.

## Expected behaviour

- Each multilingual entity is judged against every supported language except its module's base
  language - the first of its `languages:`; a module without `languages:` keeps the deployment's
  first language as the base.
- A record is translated into a language only when its translation in that language holds a value
  for every translatable property.
- A supported language written with a region (`bg-BG`) is the same language as its primary subtag
  (`bg`) for this count.

## Edge rules

- An entity whose base data another module seeds follows the base language of the module that
  declares the entity.

## Prior art / workarounds

Ordering the deployment's languages to match the module's. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9609.

## Specification text

**Anchor:** Data, seeds & naming > Multilingual data > Data, the normative block on reporting
untranslated data. Replace "per supported language other than the default one" with "per supported
language other than the module's base language - the first entry of its `languages:`, else the
default one" and add, after its first sentence:

> A record is untranslated in a language unless its translation in that language holds a value for
> every translatable property. A supported language written with a region is counted as its primary
> subtag.

## DSL index

No new row.
