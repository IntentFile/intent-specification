# `normalize: phone` stores a national phone number in its international form

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/8920
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9682

## The problem

A phone field that stores one format declares it with `strip` and a `pattern`:

```yaml
- { name: phone, type: string, length: 50, normalize: [strip: " -.()"], pattern: '^\+[1-9][0-9]{6,14}$' }
```

`strip` removes the separators, but the number a person types most often is the national spelling:
`0898123456`, or `00359898123456`. The pattern refuses both. The user sees a refusal for a number
that is correct where they live. Relaxing the pattern instead gives up the single stored form that
search, duplicate detection and exports rely on.

## The proposed shape

```yaml
- { name: phone, type: string, length: 50,
    normalize: [strip: " -.()", { phone: { default: "+359" } }],
    pattern: '^\+[1-9][0-9]{6,14}$' }
```

## Expected behaviour

- `phone` is one more `normalize` transform. It runs after `strip` and before the case fold,
  wherever it is listed.
- A value that starts with `00` gets `+` in place of the `00`.
- A value that starts with a single `0` gets the declared `default` in place of the `0`.
- Any other value is left as it is: one that already starts with `+`, one with no leading `0`, an
  empty value. The `pattern` then judges it as usual.
- With `default: "+359"`, `0898 123-456`, `00359898123456` and `+359898123456` are all stored as
  `+359898123456`. `+49 30 1234567` is stored as `+49301234567`. `12345` is stored as typed, so the
  `pattern` refuses it with its `patternMessage`.
- Like every `normalize` transform, it is applied on every write and before the length check,
  `pattern` and `checks`, and a form applies it when the input loses focus.

## Edge rules

Refused when the intent is read:

- `phone` without an argument.
- A `phone` argument that has any key besides `default`.
- A `default` that is not a `+` followed by one to four digits, the first not `0`. In YAML the
  prefix must be quoted: a bare `+359` is read as the number 359.

A field without `phone` generates byte-identically.

## Prior art / workarounds

Without the transform, an author either relaxes the `pattern` and stores several forms of one
number, or writes code that runs before the record is saved. A phone-number library that validates
national numbering plans is a heavier alternative and is not proposed here.

A prefix read from the record itself (the dial code of a related country) is a possible later
extension. A literal `default` covers a single-country installation.

## Specification text

**Anchor:** Entities & fields > fields. Amends the `normalize` row of the attribute table and appends
to the subsection "normalize - the stored form", after the `emptyToNull` example.

The row becomes:

| `normalize` | the transforms that bring a `string` / `text` value to its stored form before the length check, `pattern` and `checks` read it - `trim`, `strip: "<characters>"`, `upper`, `lower`, `emptyToNull`, `phone: { default: "+<code>" }` (see [normalize](#normalize--the-stored-form)) |

Appended to the subsection:

`phone` stores a national phone number in its international form. After `strip`, a value that
starts with `00` gets `+` in its place, and a value that starts with a single `0` gets the declared
dial prefix in its place. Any other value is left for the `pattern` to judge:

```yaml
- { name: phone, type: string, length: 50, normalize: [strip: " -.()", { phone: { default: "+359" } }], pattern: '^\+[1-9][0-9]{6,14}$' }
```

Appended to the subsection's normative block:

> **Normative.**
> `phone` MUST run after `strip` and before the case fold, whatever position it is listed in. A
> value that starts with `00` MUST have those two characters replaced by `+`. Otherwise, a value
> that starts with `0` MUST have that character replaced by the `default`. Any other value MUST be
> left unchanged. A generator MUST reject `phone` without an argument, an argument with any key but
> `default`, and a `default` that is not `+` followed by one to four digits, the first not `0`.

## DSL index

The `normalize` row is amended:

| Construct | What it does |
| --- | --- |
| [`normalize`](#normalize--the-stored-form) | a `string` / `text` field's stored form - trim, strip characters, fold case, a blank stored as no value, a national phone number given its dial prefix - applied on every write before the length check, `pattern` and `checks` read the value |
