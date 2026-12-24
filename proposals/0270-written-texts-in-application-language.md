# A text a posting or a create-from writes into a record is written in the application's language

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9697
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9704

## The problem

A posting's `map:` and a create-from's computed item lines take a text with `{sourceProperty}`
tokens:

```yaml
postings:
  - name: salesInvoicePosting
    creates: JournalEntry
    map:
      note: Sales invoice {number}
```

The text is written into every record the posting creates - "Sales invoice 0000123" - and stays there:
it is stored data, not a label rendered per reader. It is written as authored, so a Bulgarian
application books journal entries with English notes, and no catalog of the application can change
that. Every other text a person reads is a catalog message by now - labels, refusals, a mail's subject
and body ([0174](0174-notify-texts-in-the-delivery-language.md)) - and this one is not.

## The proposed shape

No new key. A `map:` value or an item-line cell that interpolates a token is a text, and a text is a
catalog message.

## Expected behaviour

- A conforming generator seeds the default-language catalog with every such text: a posting's under
  `postings.<posting>.<field>`, a create-from's computed item line cell under
  `generates.<generate>.lines.<line>.<field>`, the line counted from 1. The authored text is the
  default-language value, its tokens named parameters, so a translation may move them.
- The record gets the text in the **application's language** - the default language a message without
  a recipient uses - taken from the catalog of that language, else the authored text. Not in the
  language of the person whose write raised the posting or the create-from: a record's data is in one
  language, the application's.
- A token whose value is empty reads as nothing.
- A copy of a source property, a literal and an expression are not texts.
- Records written before keep the text they were written with.

## Edge rules

- A reversing posting writes the text of the posting it reverses, under that posting's key.

## Prior art / workarounds

Before this, an application that needed a note in its own language rewrote the `map:` text in that
language, and could then serve one language only. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/issues/9697.

## Specification text

**Anchor:** Declarative glue > postings - source document to ledger, after the paragraph on
`rule.match`; and Declarative glue > create-from, under computed item lines, one sentence referring to
it.

A `map:` value that interpolates `{sourceProperty}` tokens is a text the posting writes into a record,
and so is a computed item line's cell of a create-from. A text is a catalog message: its authored form
is the default-language value, under `postings.<posting>.<field>` (a create-from's under
`generates.<generate>.lines.<line>.<field>`), its tokens named parameters. The record gets it in the
application's language, else as authored - never in the language of the user whose write raised the
posting. A copy, a literal and an expression are not texts.

> **Normative.**
> A conforming generator MUST seed the default-language catalog with every text a posting's `map:` or
> a create-from's computed item line writes, keyed per posting and field (per create-from, line and
> field), and MUST write the record's value in the application's default language - the catalog's text
> of that language where it has one, the authored text otherwise - with the tokens resolved as named
> parameters after the translation is chosen. The language of the user or event whose action raised
> the write MUST NOT decide it.

## DSL index

| Construct | What it does |
| --- | --- |
| [`postings`](#postings--source-document-to-ledger) | a `{token}` text in `map:` is a catalog message, written in the application's language |
