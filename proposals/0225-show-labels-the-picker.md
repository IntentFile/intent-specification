# A to-one's `show:` labels its picker when the target has no name

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9320
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pulls?q=9320

## The problem

A fiscal year has no name; the integer `year` is how a person knows it. A relation to it that says
`show: [year]` still offers the picker by the row's key - `1`, `3` - because the text of a picker
is decided by the target alone, and `show:` only adds read-only columns to a detail table. An
accountant who created 2025 and 2026 saw "2" and "1" and concluded the years had been saved wrongly.

## The proposed shape

```yaml
entities:
  - name: FiscalYear
    fields:
      - { name: id,   type: integer, primaryKey: true, generated: true }
      - { name: year, type: integer, required: true }
  - name: OpeningBalance
    relations:
      - { name: Year, kind: manyToOne, to: FiscalYear, required: true, show: [year] }
```

## Expected behaviour

- The picker of `Year` offers each fiscal year by its `year`, and so does everything that shows the
  referenced row as text: the held value of a form, a list column, a filter.
- The text of a picker is, in this order: the target's `name` field or its `label:`; else the first
  `show:` entry of the relation that is a field of the target; else the target's `documentTitle`
  field; else its first text field; else its key.
- A target that has a name is labelled by it, as before; `show:` keeps adding read-only columns there.

## Edge rules

> **Normative.** A generator MUST NOT label a picker by the target's key while the relation's
> `show:` names a field of the target that can label it and the target has no name.

- A `show:` entry that is not a field of the target is not a label; the next step of the order applies.
- `show:` keeps meaning "extra read-only lookup columns" wherever the target has a name.

## DSL index

| Key | Meaning |
| --- | --- |
| `show:` (on a to-one) | extra read-only columns; also the picker's label when the target has no `name`/`label:` |
