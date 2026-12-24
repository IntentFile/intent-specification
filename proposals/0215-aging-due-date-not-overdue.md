# An aging report counts a document as overdue from the day after its due date

- **Status:** released in [1.22](../versions/1.22.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9108
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9234

## The problem

1.19 says of `aging` that a document due on the as-of date "is 0 days past due, so it falls into the
first band", and names that band *Overdue 0-30*. The as-of date defaults to the current date, so an
invoice or a bill is reported as overdue on the very day it falls due - a day on which the
counterparty is not late. Every other reading of the same data disagrees with the aged report on
exactly that day: an overdue list filtered by `due < CURRENT_DATE`, a dunning schedule, a reminder
that fires only once the due date has passed.

An author cannot move the boundary: `aging.due` names a field, not an expression, so the only way
around it is a second, shifted date column on every document.

## The proposed shape

No new key. The meaning of the columns an `aging` block yields changes:

```yaml
reports:
  - name: AgedReceivables
    source: SalesInvoice
    dimensions: [Customer.name]
    aging:
      due: due
      amount: "total - paid"
      buckets: [30, 60, 90]   # -> Not Yet Due, Overdue 1-30, Overdue 31-60, Overdue 61-90, Overdue 90+
```

## Expected behaviour

Days past due are the calendar days from the due date to the as-of date. For `buckets: [30, 60, 90]`:

| Days past due | Column |
| --- | --- |
| no due date | *Not Yet Due* |
| less than 0 (due after the as-of date) | *Not Yet Due* |
| 0 (due on the as-of date) | *Not Yet Due* |
| 1 to 30 | *Overdue 1-30* |
| 31 to 60 | *Overdue 31-60* |
| 61 to 90 | *Overdue 61-90* |
| 91 and more | *Overdue 90+* |

- A document due on the as-of date is not yet due. The first band starts the day after the due date
  and is named from day 1.
- Nothing else moves: a document exactly on a threshold still belongs to the band that threshold
  closes, the bands still partition the rows, and their sum is still *Open Amount*.

## Edge rules

- There is no option that restores the 1.19 boundary. A report read on a document's due date
  answers differently than under 1.19 for that document alone: its open amount moves from the first
  band to *Not Yet Due*.
- The first band's column is named *Overdue 1-30* rather than *Overdue 0-30*. An application that
  refers to the column by its name - a translation of the heading, a consumer of the report's rows -
  follows the new name when it is regenerated.
- A leading `0` in `buckets` is still accepted and ignored.
- The age-bucket **dimension** (`ageing(field, [...])`) is not changed: it measures how long ago any
  date fell, and a date that is today is 0 days old, in its first bucket.

## Prior art / workarounds

A stored copy of the due date shifted by one day, named as `aging.due`; or an overdue list beside
the aged report, with the two disagreeing on the due date.

## Specification text

**Anchor:** Presentation > reports > aging - open documents by days past due. The paragraph that
follows the example is replaced by:

After the dimensions and any measures, the report gains one column for documents not yet due, one
per band - *Overdue 1-30*, *Overdue 31-60*, *Overdue 61-90* for the thresholds above - one beyond
the last threshold (*Overdue 90+*), and *Open Amount*. Each is the sum of the open amount over the
documents it holds. A document due on or after the as-of date, or with no due date, is not yet due:
on the day it falls due a document is not late. The first band starts the day after - a document
due the day before the as-of date is 1 day past due - and a document exactly on a threshold belongs
to the band that threshold closes. `buckets` ascend and are positive; a leading `0` is accepted and
ignored.

**Anchor:** the same section's normative block. Its second and third sentences are replaced by:

> A document due on or after the as-of date, and one with no due date, MUST be not yet due; a
> document due the day before the as-of date MUST be 1 day past due and MUST fall into the first
> band. Days past due MUST be counted in calendar days between dates.
