# A series partitioned by several relations - `per: [A, B]`

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9322
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/issues/9322

## The problem

A cash desk keeps two legal number ranges - receipt orders and payment orders - each sequential per
desk. Both are one entity typed by a relation, because the cash book reads both movements of a desk
from one source. `per:` takes one relation, so a range per desk AND kind cannot be declared, and
a hand-written draw would spend a number on a create a guard then refuses. When an application
that numbered per desk later wants the ranges split, the new partitions must not restart at the
series' initial counter and issue numbers the desk already holds.

## The proposed shape

```yaml
entities:
  - name: CashOrder
    fields:
      - { name: number, type: string, number: { series: Cash Order, per: [CashDesk, Kind], stampOn: create } }
    relations:
      - { name: CashDesk, kind: manyToOne, to: CashDesk, required: true }
      - { name: Kind, kind: manyToOne, to: Kind, required: true }
```

## Expected behaviour

- One sequence per combination of the listed relations' values; the number is drawn last, in the
  same unit as the insert, as for a single relation.
- The number's key is every listed relation followed by the number.
- A partition new to the series continues from the next free number of its own rows.
- The deployment's numbering settings label a partition by all of its relations' labels.

## Edge rules

- A name that is not a to-one relation of the entity, a status relation, or a relation listed twice is refused.
- A scalar `per` is the one-element list; behaviour for a single relation is unchanged.
- A partition holding no numbers starts from the series' initial counter.

## Prior art / workarounds

A hand-written calculated action drawing from a series named by the kind draws before the guards, so
a refused create spends a number.

## Specification text

- **`per`** (optional) — the name of a to-one relation of the entity whose value **partitions** the series, or a **list** of them (`per: [CashDesk, Kind]`): each distinct combination of values owns its sequence, prefix and width. The canonical use is `per: Company` — two legal entities in one deployment each owe their own sequential range and must never share a counter; `per: [CashDesk, Kind]` keeps one range per cash desk and kind of order. A single name is the one-element list. The values select which sequence to draw from; they never appear in the number. A status relation cannot partition a series, and a relation is listed once. The number is unique within its partition: the key is every listed relation followed by the number.

A series partitioned a different way until now keeps its numbers: **a partition new to the series continues from the next free number of its own rows** — the highest sequence already stored for that combination of values (the digits after the series prefix; a placeholder or a number of another prefix does not count) plus one — instead of starting from the series' initial counter. Re-partitioning `per: CashDesk` to `per: [CashDesk, Kind]` therefore leaves every issued number as it is, and a desk whose receipts hold 1 and 3 and whose one payment holds 2 numbers its next receipt 4 and its next payment 3. A partition that holds no numbers starts from the series' initial counter, as before.

A series partitioned by several relations declares one partition source per relation, in the order of `per:`, as a list: `"partitions": [{"table": "CASH_DESK", "key": "DESK_ID", "label": "DESK_NAME"}, {"table": "ORDER_KIND", "key": "KIND_ID", "label": "KIND_NAME"}]`. The settings surface labels a partition by the relations' labels joined with ` / ` ("Main desk / Cash receipt order").

**Anchor:** Entities > Document numbering (`number:`)

## DSL index

| Construct | What it does |
| --- | --- |
| `number: { per: [A, B] }` | partitions a number series by several to-one relations |
