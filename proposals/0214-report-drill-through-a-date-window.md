# A report narrowed to a date window still opens the records its rows count

- **Status:** released in [1.22](../versions/1.22.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9080
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9233

## The problem

A report row links to the source's list, filtered by the row's dimension values (proposal 0099),
only while the report declares no `parameters`. The rule is there because the list cannot repeat a
narrowing it does not know, and a link must never open more records than the row counts.

It is too wide for the most common parameter there is. "Orders by status" shows the count of every
status and each row opens its orders. The same report is then given a period - a lower and an upper
bound on the order date - and every link is gone, although nothing in
the model asked for that and a list of dated records can be narrowed to a period as well as the
report can. The reader is back to re-finding the twelve orders a row counts by hand, now with a date
range to retype too.

## The proposed shape

No new key. The parameters decide:

```yaml
entities:
  - name: Order
    list: [number, customer, status, orderedOn]      # orderedOn is a column of the list
    fields:
      - { name: id,        type: integer, primaryKey: true, generated: true }
      - { name: number,    type: string }
      - { name: orderedOn, type: date }
    relations:
      - { name: customer, kind: manyToOne, to: Customer }
      - { name: status,   kind: manyToOne, to: OrderStatus, function: EntityStatus }

reports:
  - name: OrdersByStatus
    source: Order
    scope: all
    dimensions: [status]
    measures: ["count(*)"]
    parameters:                                       # one date window, nothing else
      - { name: fromDate, target: orderedOn, op: ge }
      - { name: toDate,   target: orderedOn, op: le }
    widget: { kind: list, limit: 5 }
```

## Expected behaviour

- The parameters of a report are **one date window** when every one of them is a `ge` or an `le`
  bound, at most one of each, over the same `date` or `timestamp` field of the source, and that
  field is a column of the source's list. One bound alone is a window open on the other side.
- A report whose parameters are one date window, and which meets every other condition of
  proposal 0099, links its rows as a report without parameters does. The link carries the window
  beside the row's dimension values, and the list it opens shows the row's records of that window
  only, with the date range in view as one more filter the reader can change or remove.
- The window the link carries is the one the row was counted in: where the report is read with
  values the reader chose, those values; where it is read untouched - a dashboard tile - each
  bound's `initial`. A bound left at its neutral "all time" value adds nothing to the link.
- Both bounds are whole days and both are inclusive, on a `timestamp` field too, as the parameters
  themselves compare.
- A report with any other parameter keeps rendering its rows as plain text.

## Edge rules

- A parameter that is not a date bound (`eq`, `like`, a numeric `ge`/`le`), a bound over a
  `relation.field` path, bounds over two different date fields, and two bounds on the same side are
  each a narrowing the list cannot repeat: no link, as before.
- A window over a date field that is not a column of the source's list gives no link. Listing the
  field is what restores it: the list can only show a filter on a column it has.
- A record holding no value in the date field is outside any window with a bound set, in the report
  and in the list alike.
- A shorthand that an implementation expands into such a pair of bounds is such a pair.

## Prior art / workarounds

Removing the period from the report to keep its links, or keeping the period and re-entering the
row's values and the dates in the list's own filters. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9233.

## Specification text

**Anchor:** Reports > *A row opens the records it counts*. Two edits to that section.

In its first paragraph, "with no `filter`, no `parameters` and no lifecycle scope in force" becomes
"with no `filter`, no lifecycle scope in force and no `parameters` other than one date window (see
below)".

The following is added after the section's second paragraph, before its Normative block, and the
sentences after it are appended to that block:

A report read for a period keeps its links. Its parameters are **one date window** when every one
of them is a `ge` or an `le` bound, at most one of each, over the same `date` or `timestamp` field of
the source, and that field is a column of the source's list:

```yaml
reports:
  - name: OrdersByStatus
    source: Order
    dimensions: [status]
    measures: ["count(*)"]
    parameters:
      - { name: fromDate, target: orderedOn, op: ge }
      - { name: toDate,   target: orderedOn, op: le }
```

The link of such a report carries the window beside the row's dimension values, and the list shows
the row's records of that window only, the date range in view as a filter of its own. The window is
the one the row was counted in: the values the reader chose, or each bound's `initial` where the
report is read untouched, as on a dashboard tile. A bound left at "all time" adds nothing. Any other
parameter, a bound over a `relation.field` path, and a window over a date the list does not show
leave the rows as plain text.

> A report whose `parameters` are one date window, and which meets every other condition above,
> MUST link its rows as a report without parameters does, and the link MUST carry the window the
> row was counted in: each bound the reader set, or else the bound's `initial`, and nothing for a
> bound at its neutral value. The list MUST apply the window as an inclusive range of whole days on
> that field before it first reads, together with the dimension filters, and MUST ignore a bound
> that is not a date. A report with any other parameter, or whose window is over a field that is
> not a column of the source's list, MUST NOT link its rows.
