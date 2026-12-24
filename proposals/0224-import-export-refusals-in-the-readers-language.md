# An import's and an export's refusals are in the reader's language, and a failed export run is a conflict

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9276
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9278
- **Amends:** [0079 - imports](0079-imports-file-into-rows.md), [0080 - exports](0080-exports-file-over-a-query.md)

## The problem

0079 refuses a file it cannot read (400) or a duplicate (409), and 0080 fails an export run whose
data its format cannot carry. Neither says in which language the person who uploaded the file or
asked for the export reads why. In practice the refusal's sentence was fixed in the default
language, whatever the request's language was. It could also carry a failure's own technical text.

0080 also answers a failed run as unprocessable (422). The refused person, though, can fix the
data and run the export again: a business rule refuses this run in the data's current state. That
is what a conflict is, and a client that quotes a refusal's sentence only for an invalid value or a
refused move did not quote a 422 at all.

## The proposed shape

No new key. The examples of 0079 and 0080 hold as they are.

## Expected behaviour

- Every refusal of an import and of an export is a sentence in the language of the request that
  was refused. This covers a file that cannot be read, a record or value of it that cannot be read,
  a duplicate, a missing or unreadable export parameter and a failed export run. A request with no
  language reads the default language.
- A refused import says first that nothing of the file was stored, then why, so the person can
  fix the file and upload it again.
- The reason names what the person can fix, in their words, not the format's: the record or
  statement line by its position, a column or field by its name, the value as the file or the data
  holds it, and what is expected instead. A duplicate names the key's fields by their labels in that
  language.
- A failure's own technical text (a database's, an XML parser's) never reaches the sentence; a file
  that is not well-formed XML is refused as such, and the parser's account goes to the log.
- **A failed export run is a conflict** (409 where the surface is HTTP), no longer unprocessable
  (422). It is still recorded on the ledger as FAILED with its reason.
- The ledger records the reason as the request that ran the export read it.

## Edge rules

- A refusal of the import's or export's own declaration (a column position, a separator, a field's
  width, an encoding) is an authoring error that the parser already rejects. An implementation MAY
  word it in the default language only.
- A value's own text is inserted as it is, never translated.

## Prior art / workarounds

None in the model. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9278.

## Specification text

**Anchor:** Declarative glue > exports - a file in an exacting format over a query. In the normative
block, the sentence that ends "answered as unprocessable (422)" is replaced as follows:

> Nothing is written approximately. A value wider than its field that does not declare `truncate`,
> a character the declared encoding cannot represent, and a character XML does not allow MUST each
> fail the run; a failed run MUST be recorded on the ledger as FAILED and answered as a conflict
> (409). A missing or unreadable parameter MUST be answered as a bad request (400) and
> MUST record nothing.

**Anchor:** Declarative glue > exports, after its normative block - a rule shared by imports and
exports:

> **Normative.** Every refusal of an import and of an export MUST be a sentence in the language of
> the request it refuses, or in the default language when the request names none. A refused import
> MUST say that nothing of the file was stored before it says why. A refusal MUST name the record by
> its position in the file and a field by its name or, for a duplicate key, by its label in that
> language, and it MUST NOT carry a failure's own technical text. A value's own text MUST be
> inserted unchanged. The ledger MUST record the reason of a failed run as that request read it.
