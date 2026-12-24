# An edit of a translated value is refused, and a deleted record takes its translations with it

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9597
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9606

## The problem

The translations of a multilingual entity come from its translation seeds; the generated
application reads them, but does not write them. 1.19 says how a read is served in the reader's
language and that a save in a translated language keeps the base value, but not what happens to a
save that changes a translated value. An implementation kept the base value and answered the save
as a success: a reader who changed the translated text was told it was saved, and the next read
showed the old text.

Nothing removed a record's translations when the record was deleted either, so they outlived it.

## The proposed shape

No new key. Translated reference data that a user must not change is declared `systemWritten:
true`, as today.

## Expected behaviour

- A save of a multilingual record in a language the record is translated into, that sends a
  translated value unchanged, keeps the base value as today.
- A save that changes a translated value in that language is refused, naming the property, and
  nothing of the record is written.
- A save in the default language, or of a record without a translation in the writer's language,
  writes the base values as sent.
- Deleting a record removes its translations.

## Edge rules

- The refusal is a refusal a person reads, translated like the generated application's other
  refusals.

## Prior art / workarounds

`systemWritten: true` on the entity removes every way to edit it in the application. Reference
implementation: https://github.com/eclipse-dirigible/dirigible/pull/9606.

## Specification text

**Anchor:** Data, seeds & naming > Multilingual data > Data, after the normative block on reporting
untranslated data:

> **Normative.** The generated application MUST NOT store a translation. A write of a
> `multilingual: true` record, in a language the record has a translation in, that changes a
> translated value MUST be refused naming the property - never answered as a success with the change
> lost; a write that sends the translated value unchanged MUST keep the stored base value. Deleting a
> record MUST remove its translations.

## DSL index

No new row.
