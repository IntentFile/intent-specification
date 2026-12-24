# A balance report reads the lines up to the end of its window - an account used only later is not listed

- **Status:** released in [1.26](../versions/1.26/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9243
- **Implementation:** pending
- **Builds on:** `kind: balance` (1.0), proposal 0040 (`correspondence`)

## The problem

A `kind: balance` report applies its From/To window to its six totals only. The specification does not say
which rows it lists. An implementation that reads every line ever posted lists an account whose only entries
are after the window as a row of zeros, and its cost grows with lines no total can count. One that reads the
lines up to the window's end does not list that account. Both follow the text, and they differ in rows and
in the row count.

## The proposed shape

No new key. The rows of a balance report are defined by the lines dated up to the end of the window.

## Expected behaviour

- A trial balance for January lists the accounts with at least one line dated on or before 31 January.
- An account whose first entry is on 1 February is not listed, neither in the rows nor in their count.
- An account with entries only before the window is listed: its opening and closing totals show them.
- With no To date every dated line is read, so every account with one is listed.

## Edge rules

- The To date is inclusive, for the rows as for the totals.
- A line without a date counts in no total and lists no row.
- An account with a line up to the To date is listed even when its totals are zero.
- When From is after To, the end of the window is the From date: the opening totals still count every line
  before it.
- The same holds with `correspondence`, over a `union:`, and for everything read from the report: its count,
  an export, a print, a dashboard widget, a generation with `fromReport`.
- `kind: statement` is not affected: its rows are its declared lines. Nor is `kind: ledger`: its rows are
  the lines of the window between the opening and the closing row.

## Prior art / workarounds

A condition on the closing totals hides the rows of zeros, but it also hides an account that did move and
balances to zero.

## Specification text

**Anchor:** Presentation > reports > balance reports: directly after the `TrialBalance` example, before the
paragraph that introduces `correspondence`.

A balance report has one row for each combination of its dimensions that has at least one line dated up to
the end of the window. The history before the window is read for the opening totals; a line dated after it
counts in no total and lists no row, so an account first used later is not listed.

> **Normative.**
> A `kind: balance` report MUST list a dimension row when at least one line its `filter`, `scope` and
> `parameters` admit is dated on or before the To date, and MUST NOT list a row for lines dated only after
> it. A line without a date MUST NOT count in any total and MUST NOT list a row. When the From date is after
> the To date, the From date takes the place of the To date in this rule. The row count of the report, and
> every reading of its rows, MUST follow the same rule.

## DSL index

None: no construct is added.
