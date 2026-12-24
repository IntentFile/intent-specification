# A register lookup as of a date: the newest row on or before it

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/7916
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9676

## The problem

`resolves` fills a to-one from the register row whose **validity period** covers a date of the
record. A very common register has no period. It is a **dated series**: one exchange rate per
currency per publication day, a price change, a tax-rate change. Each row takes effect on its date
and stands until a newer row replaces it.

Such a register cannot be looked up today:

- Declared with `start` alone, every older row is open-ended too, so all of them cover the record's
  date and every lookup is `ambiguous`.
- Declared with `start` and `end`, the author keeps an end date on every row by hand. A record dated
  on a day with no row (a weekend, a holiday, a day nothing was published) is `notFound`.

The rule the business applies is simple: take the newest row whose date is on or before the
record's date. The format cannot say it.

## The proposed shape

One key on `between`:

```yaml
resolves:
  - name: invoiceRate
    event: { onCreate: SalesInvoice }
    set: currencyRate
    from: CurrencyRate
    match: { currency: currency }
    between: { start: date, value: issuedOn, asOf: true }   # the newest row with start <= value
    copy: { rate: rate }
    outcome: rateResolution
```

## Expected behaviour

- The row in force is the one with the greatest `start` on or before `value`. An invoice dated the
  10th takes the rate published on the 1st when the next one was published on the 15th; one dated
  the 15th takes the 15th's.
- `ambiguous` means two rows share that greatest `start`. Neither is chosen.
- `notFound` means no row has a `start` on or before `value`. A row with no `start` is never a
  candidate.
- Everything else is the lookup's: the outcomes, `copy`, `where`, paths and the never-overwrite rule
  are unchanged.

## Edge rules

- `asOf` takes `true` or `false`; any other value is rejected. `false` is the same as leaving it out.
- `asOf: true` requires `between.start`, the date each row takes effect on, and rejects
  `between.end`: a row of a series has no end of its own, it stands until a newer one replaces it.
- `start` and `value` are compared on one time axis, as in the period mode: a date-only value is
  taken at the start of its day.

## Prior art / workarounds

A hand-kept `end` on every row, rewritten whenever a newer row is added, or a hand-written query.

## Specification text

**Anchor:** Declarative glue > `resolves — fill a relation from a register valid on a date`, after
the normative block that begins "A lookup MUST declare exactly one of `onCreate` / `onUpdate`".

A register can also be a **dated series** rather than a set of periods: one exchange rate per
currency per publication day, a price change, a tax-rate change. Each row takes effect on its date
and stands until a newer row replaces it. `between: { start, value, asOf: true }` looks such a
register up as of the record's date:

```yaml
    between: { start: date, value: issuedOn, asOf: true }
```

> **Normative.** `between.asOf` MUST be `true` or `false`; any other value MUST be rejected, and
> `false` MUST mean the same as its absence. With `asOf: true`, `between.start` MUST be given and
> `between.end` MUST be rejected. The candidate rows are those whose `start` is on or before
> `value`, compared as the period mode compares them; a row with no `start` is not a candidate. The
> row found is the candidate with the greatest `start`. When no row is a candidate the outcome MUST
> be `notFound`; when two or more candidates share the greatest `start` it MUST be `ambiguous`, and
> a conforming generator MUST NOT choose between them. A conforming generator SHOULD find the row
> without reading every candidate.

## DSL index

| Construct | What it does |
| --- | --- |
| [`resolves[].between.asOf`](#resolves--fill-a-relation-from-a-register-valid-on-a-date) | look a dated series up as of the record's date: the newest row on or before it, a tie on that date being ambiguous |
