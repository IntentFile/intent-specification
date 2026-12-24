# A field that is a link - `format: url`

- **Status:** released in [1.22](../versions/1.22.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9249
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9256

## The problem

A record often points at something outside the application: a pull request, a ticket, a document in
another system, a page of another service. Today such an address is a plain `string` field:

```yaml
- { name: requestUrl, type: string, length: 2000 }
```

A form, a record's page and a list show it as text, and a person copies it into the address bar. In a
task's form - "review this, then decide" - the thing to review is not one click away, which is the one
reason a read-only task form ends up as a hand-written page. Nothing checks the value either: a bare
host, a relative path or a `javascript:` value is stored as readily as an address.

## The proposed shape

```yaml
- name: ChangeRequest
  fields:
    - { name: id,         type: integer, primaryKey: true, generated: true }
    - { name: title,      type: string, length: 200, required: true }
    - { name: requestUrl, type: string, length: 2000, format: url }
```

## Expected behaviour

- `format: url` is a third named input format beside `format: email` and `format: iban`, on a
  `string` field.
- A value is accepted when it is an absolute `http` or `https` address with a host and no
  whitespace. Any other value is refused on a create and on an update. The refusal names the field,
  is translated like the other refusals of one field's value
  ([0145](0145-field-refusals-name-their-field.md)) and says what is expected rather than quoting a
  regular expression.
- A blank value of an optional field is not checked, as for `pattern`.
- An input for the field is a URL input, and it carries the shape, so a value off it is reported
  before the record is submitted.
- Wherever the value is shown rather than edited - a form showing a record, a record's page, a list
  cell, the rows of a panel or register, a task form's read-only field - it is a link to the address
  that opens in a new browsing context without access to the opener and without a referrer.
- Only a value that is an absolute `http(s)` address becomes a link. A stored value of any other shape
  (one written before the field declared the format, or imported) is shown as text, so a
  `javascript:` value never becomes a link.
- Following the link from a list row does not also open the row's record.
- In an e-mail body (`notify` with `html:`) the field's placeholder is the escaped value, as for every
  other field.
- A model without `format: url` generates exactly as before.

## Edge rules

- `format` and `pattern` on the same field are an authoring error, as for `format: email`.
- `format: url` on a field that is not a `string` is an authoring error.
- Only `http` and `https` are accepted; another scheme (`ftp:`, `mailto:`, `file:`) is refused.

## Prior art / workarounds

- A `pattern:` can check the shape, but the value is still shown as text.
- A hand-written page renders the link, and has to be kept in step with the model by hand.

Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9256.

## Specification text

**Anchor:** Data model > fields > field attributes: the `format` row.

Table row (replaces the `format` row):

| `format` | a **named input format** over `pattern`: `email` (the canonical address shape and an e-mail input), `iban` (the IBAN shape and its ISO 7064 MOD 97-10 check digits) or `url` (an absolute `http(s)` address, shown as a link); enforced server-side and refused like an authored `pattern`; mutually exclusive with `pattern` |

> **Normative.**
> A conforming generator MUST refuse, on a create and on an update, a non-blank value of a field
> declaring `format: url` unless it is an absolute address whose scheme is `http` or `https`,
> followed by `://`, a non-empty host and no whitespace. The refusal MUST name the field and MUST be
> resolved for the reader's language. Every generated surface that shows the field's value rather
> than editing it MUST render a value of that shape as a link to it that opens in a new browsing
> context with `noopener` and `noreferrer`, and MUST render any other stored value as text. Following
> such a link from a row MUST NOT also open the row. `format: url` on a field that is not a `string`,
> or beside `pattern`, is an authoring error reported at parse time. A model declaring no
> `format: url` MUST generate as before.

## DSL index

| Construct | What it does |
| --- | --- |
| [`format`](#fields) | a named input format over `pattern`: `email`, `iban` (shape and check digits), or `url` (an http(s) address, shown as a link) |
