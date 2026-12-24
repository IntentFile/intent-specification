# A report parameter on a translated column searches what the column shows

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9610
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9613

## The problem

1.19 serves a report column bound to a translatable property in the reader's language and
evaluates "a report's `filter:`, its `scope` and any condition applied to it" against the stored,
untranslated values. The reason holds for what the author writes: a `filter:` or a `scope` is
written in the base language and must keep matching after the content is translated. It does not
hold for a report parameter, whose value the reader types while looking at the translated column: a
reader who saw `Плодове` and typed `Плод` got an empty report, and the base text found a row the
reader never saw.

## The proposed shape

No new key.

## Expected behaviour

- A report parameter whose target the report shows translated compares the value with the
  translation in the reader's language, falling back to the stored value where there is none - the
  value the column shows.
- `filter:`, `scope` and aggregates keep comparing the stored values.

## Edge rules

- A reader who requested no language compares with the stored values, as the column shows them.

## Prior art / workarounds

None within the format. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9613.

## Specification text

**Anchor:** Data, seeds & naming > Multilingual data > Data, the normative block on reads served in
the caller's language. Replace "a report's `filter:`, its `scope` and any condition applied to it are
evaluated against the stored, untranslated values" with "a report's `filter:` and its `scope` are
evaluated against the stored, untranslated values" and add, before its last sentence:

> A report parameter is the exception: its value is typed by the reader, so a parameter whose target
> is shown translated MUST be compared with the value the column shows - the translation in the
> caller's requested language, else the stored value.

## DSL index

No new row.
