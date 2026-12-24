# The language of an export's file is declared by the export and chosen per run

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9159
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9294
- **Amends:** [0080 - exports](0080-exports-file-over-a-query.md)

## The problem

An export writes a file in an exacting format for another system: a bank file, a tax authority's
XML, a feed into a third-party ledger. When its source is a `multilingual: true` entity, or it reads
a field through a relation of one, the rows are read the way the application reads them for a
person, in that person's language. The same export of the same rows therefore gives different files:

- run by a user working in Bulgarian, the Bulgarian names;
- run by a colleague working in English, the English ones;
- run by a scheduled job, with no person behind it, the base values.

A file for another system is a contract. What it holds must not depend on who clicked.

## The proposed shape

```yaml
languages: [en, bg]
exports:
  - name: CustomerFeed
    source: Customer           # multilingual: true
    format: delimited
    ledger: FeedRun
    languages: [bg, en]
    fileName: "customers-{language}.csv"
    records:
      - type: line
        fields: [{ from: code }, { from: name }]
```

## Expected behaviour

- **No `languages:`: the base values, always.** Every run of the export reads its rows untranslated,
  whoever runs it: a download, a scheduled job or hand-written code. An export that reads nothing
  translated is unaffected.
- **`languages:` lists the languages the file may be written in**, each one of the model's top-level
  `languages:`. A run picks one of them (the download's `language` query parameter, the `language`
  entry of the arguments a job or code passes), and the first when it names none. The rows, and
  every field read through a relation, are then read translated into that language, never into the
  language of whoever runs it.
- A language outside the list is refused before anything runs (a bad request where the surface is
  HTTP), in the language of the refused request, and records nothing.
- The run ledger records each run's language, and `fileName:` may carry a `{language}` token.
- `literal:` values and the layout are not translated: they are the format's constants.

## Edge rules

- `languages:` on an export that writes nothing translated is an authoring error: every language
  would write the same file. This covers an entity source that is not multilingual and reads no
  translated field through a relation, and a report source that reads no translated column.
- A language that is not one of the model's `languages:`, or one listed twice, is an authoring error.
- Once `languages:` is declared, `language` names the run's language, so a parameter of the export
  named `language` is an authoring error, and `{language}` in `fileName:` is the run's language.
  Without `languages:`, `{language}` is an error unless a parameter declares it.
- One run writes one file in one language. A file that carries several languages at once is not
  part of this proposal.

## Prior art / workarounds

None in the model; the export's language followed whoever ran it. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9294.

## Specification text

**Anchor:** Declarative glue > exports - a file in an exacting format over a query, after its
normative block:

> **Normative.** A conforming generator MUST read an export's rows, and every value an export reads
> through a relation, without a translation unless the export declares `languages:`, whoever or
> whatever runs it. Each element of `languages:` MUST be one of the model's `languages:`, and none
> may repeat. A run of an export declaring `languages:` MUST be written in the language it names, or
> in the first declared when it names none, and MUST NOT depend on the language of whoever runs it; a
> language outside the list MUST be refused before anything runs and MUST record nothing. The ledger
> MUST record each run's language. `fileName:` MAY carry `{language}` when `languages:` is
> declared; a parameter named `language` MUST then be reported as an authoring error. `languages:`
> on an export that writes nothing translated MUST be reported as an authoring error.

## DSL index

| Construct | What it does |
| --- | --- |
| `exports[].languages` | The languages an export's file may be written in; a run picks one, the first by default. Without it the file holds the base values |
