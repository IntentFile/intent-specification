# The Intent File Specification 1.26 — Reports

[Table of contents](README.md) · previous: [Forms and actions](forms-and-actions.md) · next: [Widgets, views and printable documents](views-and-print.md)

## Presentation

Beyond the CRUD screen every entity gets, the intent declares richer read surfaces: aggregating reports, dashboard tiles, time-based views, conversation-threaded documents, and printable documents.

### reports

```yaml
reports:
  - name: OrdersByCustomer
    source: Order
    dimensions: [customer]                  # a bare to-one shows the target's label, not the FK id
    measures: ["count(*)", "sum(total)"]
  - name: BigOrderItems
    source: OrderItem
    dimensions: [order.orderDate, quantity] # a relation.field path adds a join
    filter: "quantity > 1"                   # becomes the WHERE
```

Generates one report per `reports[]` entry, rooted at `source`, with a fully materialised query:

- a plain field resolves to a source column;
- a `relation.field` path (`order.orderDate`) joins the related entity and adds a column on it;
- a **bare to-one relation** (`customer`) joins and shows the target's label field, not the raw FK id — use `customer.id` for the id. An aggregating report groups such a dimension by the target's **key**, so two targets sharing a label stay two rows; the key is not a column of the report. A cross-model relation joins the owning model's table, so a report can group by an entity another module owns;
- a time bucket `month(field)` (a sortable `YYYYMM` integer) or `year(field)`;
- a measure `count(*)` / `sum(...)` / `avg` / `min` / `max` becomes an aggregate, and the dimensions become the grouping.

`filter` becomes the `WHERE`, with field names rewritten to qualified physical columns. Report names, descriptions and column labels are emitted into the translation catalogue, so they localise alongside the rest of the UI.

#### orderBy — the order of a report's rows

`orderBy:` names the report's dimensions or measures as authored, in the forms an entity's
`orderBy` takes:

```yaml
reports:
  - name: DebitByAccount
    source: JournalLine
    dimensions: [account]
    measures: ["sum(debit)"]
    orderBy: [{ field: "sum(debit)", dir: desc }]    # or the shorthand orderBy: "sum(debit)"
  - name: RevenueByMonth
    source: Invoice
    dimensions: ["month(date)"]                      # no orderBy: ordered by the month, ascending
    measures: ["sum(total)"]
```

The order holds on every read of the report, filtered and searched reads included, so a dashboard
[list tile](#dashboard-kpi-widgets) of `limit: 5` shows the first five rows of that order. A report
without `orderBy` that has a `month()` or `year()` dimension is ordered by it ascending; an ageing
bucket has no such default, because its labels sort as text.

> **Normative.**
> Each `orderBy` term MUST name a dimension or a measure of the report exactly as authored; an
> unknown term, a repeated term and a direction other than `asc` or `desc` MUST be reported as
> authoring errors, as MUST `orderBy` on a report of `kind: statement`. The order MUST be applied by
> the query that reads the report, so that a filtered, searched or limited read is a prefix or a
> slice of the one ordered sequence. A report without `orderBy` that declares a `month()` or
> `year()` dimension MUST be ordered by that dimension ascending.

#### Relative moments in a report's filter

A report's `filter` may name a moment relative to the read - the moment vocabulary of a
[schedule's `where`](schedules.md#relative-moments--a-where-value-offset-from-now), extended by the starts of
the current period:

```yaml
reports:
  - name: DebitThisYear
    source: JournalLine
    dimensions: [account]
    measures: ["sum(debit)"]
    filter: "date >= START_OF_YEAR"          # or START_OF_QUARTER, START_OF_MONTH, CURRENT_DATE
  - name: DebitLastYear
    source: JournalLine
    dimensions: [account]
    measures: ["sum(debit)"]
    filter: "date >= START_OF_YEAR-P1Y AND date < START_OF_YEAR"
```

`CURRENT_DATE`, `START_OF_YEAR`, `START_OF_QUARTER` and `START_OF_MONTH` are dates; each may carry
one signed ISO-8601 date period (`CURRENT_DATE-P30D` is thirty days before today). A moment inside
a quoted literal is text.

> **Normative.**
> A moment in a report's `filter` MUST resolve at each read of the report, never be baked into the
> generated artefact. A `START_OF_` token the vocabulary does not name, and a period that is not a
> date period (`PT1H`), MUST be reported as authoring errors. A moment inside a quoted literal MUST
> be left as written.

#### A row opens the records it counts

A report row links to the source's list, filtered by the row's dimension values, so the twelve
tickets a row counts are one click away. A report carries the link when it is a plain aggregation -
no `kind:`, no ageing buckets, measures declared - with no `filter`, no lifecycle scope in force and
no `parameters` other than one date window (see below); when its source is an entity of the same
model with its own browse page, not a composition child; and when every dimension is a column of the
source's [list](fields.md#control-order) that is a bare same-model to-one relation, matched by its label, or
an `integer`, `decimal` or `boolean` field, matched by its value. A row whose dimension is empty is
plain text.

The list opened this way applies the filter before its first read. A label is matched exactly
against the target's labels: a label one target carries selects it, a label two targets share
selects both - so the link may open more records than a row grouped by key counted - and a label
no target carries shows no results, with the filter in view.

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

> **Normative.**
> A report meeting every condition above MUST link each row whose dimension values are all present
> to the source's list, filtered by those values, and the list MUST apply that filter before it
> first reads. A relation filter MUST select every target carrying the label, and a label no target
> carries MUST select no rows rather than be ignored. Apart from the date window below, a filter on
> another field type, and one naming a property the list does not know, MUST be ignored. A report
> failing any condition MUST generate exactly as before.
> A report whose `parameters` are one date window, and which meets every other condition above,
> MUST link its rows as a report without parameters does, and the link MUST carry the window the
> row was counted in: each bound the reader set, or else the bound's `initial`, and nothing for a
> bound at its neutral value. The list MUST apply the window as an inclusive range of whole days on
> that field before it first reads, together with the dimension filters, and MUST ignore a bound
> that is not a date. A report with any other parameter, or whose window is over a field that is
> not a column of the source's list, MUST NOT link its rows.

#### Lifecycle scope

An aggregation over an entity that carries a lifecycle (`function: EntityStatus`) is **wrong by default**: drafts nobody has issued, cancelled documents and voided ones all land in the sum. `scope` states which lifecycle rows the report counts, in terms of the [stages](data-and-naming.md#stage--what-a-status-means-to-the-lifecycle) the nomenclature declares — not a predicate over positional ids:

```yaml
reports:
  - name: RevenueByMonth
    source: Invoice
    # no scope: an aggregation over a stage-classified lifecycle counts the live rows
    dimensions: ["month(date)"]
    measures: ["sum(total)"]

  - name: InvoicesByStatus
    source: Invoice
    scope: all                  # the explicit opt-out: this report is ABOUT the lifecycle
    dimensions: [Status]
    measures: ["count(*)"]

  - name: VoidedInvoices
    source: Invoice
    scope: void                 # a stage name selects the statuses classified with it
    measures: ["count(*)", "sum(total)"]
```

> **Normative.**
> `scope` is `all` or a single stage name, and is only meaningful over a source declaring a `function: EntityStatus` relation. A stage scope restricts the query to the statuses that stage classifies; `all` adds no restriction.
>
> With no `scope`, a report counts every row **except** when all of the following hold, in which case it counts the `live` rows: it aggregates (declares measures, or is a balance report); its source's nomenclature is stage-classified; and neither its dimensions nor its `filter` reference the status. The last condition keeps a breakdown **by** status complete and leaves an authored predicate authoritative — a generator MUST NOT combine an implicit scope with either.
>
> A report that aggregates over a lifecycle-carrying source while declaring no `scope`, filtering on no status, and resolving no stage classification is the case this construct exists to eliminate: a generator MUST report it as a diagnostic naming the report and its status relation. Emitting the unrestricted aggregation silently is non-conforming.

#### parameters — user-set inputs

A report read for a period, a threshold or a name the reader chooses declares those inputs:

```yaml
reports:
  - name: Revenue
    source: Invoice
    dimensions: [date, customer.name]
    measures: ["sum(total)"]
    parameters:
      - { name: fromDate, target: date, op: ge }
      - { name: toDate, target: date, op: le }
      - { name: minTotal, target: total, op: ge, initial: "0" }
      - { name: customer, target: customer.name, op: like }
```

Each entry is one input, offered wherever the report is read, whose value narrows the report.
`target` is the field it filters - a field of the source, or a one-hop `relation.field` path, which
joins the related entity exactly as a dimension does, so a report may be filtered by a field it does
not display. `op` is `ge`, `le`, `eq` or `like`. `type` is optional (`date`, `timestamp`, `number`,
`string`); the target field already types the parameter, so a declared `type` is checked against it.
`initial` is the value used when the reader leaves the input empty, and is therefore what the report
shows before anyone touches it.

> **Normative.**
> A declared parameter MUST narrow the report on every read, using the reader's value when one was
> given and `initial` otherwise; a report MUST NOT vary the shape of its query according to which
> inputs the reader has touched.
> An untouched set of parameters MUST NOT change which rows the report contains, including rows
> holding no value in a target column.
> `initial` MUST be declared unless the comparison has a neutral value that admits every row - a
> date `ge`/`le` bound and a `like` search; `op: eq` and a numeric bound MUST be rejected without it.
> `op: like` MUST match the value anywhere within it, and MUST be rejected against a target that is
> not textual.
> A `timestamp` target MUST be compared by date, so that a `le` bound includes the whole of the day
> given.
> `target` MUST resolve to a field of the source or of the entity one to-one relation hop away; a
> relation itself, and a target whose type a parameter cannot bind, MUST be rejected.
> A declared `type` that disagrees with the target's type MUST be rejected.
> A duplicate parameter name within one report MUST be rejected, as MUST a name that is not usable
> as an identifier or that the implementation reserves.
> A balance report MAY declare further parameters, but MUST NOT redeclare the window bounds it owns.

> **Normative.** A value a reader gives a report parameter or a column filter that does not read as
> its type MUST be refused before the report runs, in the language of the request, naming the
> parameter or the column by its label - never by its identifier or its storage type. A whole-number
> input SHOULD accept whole numbers only.

A `target` may reach its field through a **cross-model** relation. The field is then declared by
the owner model, and it keeps the type it has there: a parameter over another model's date is a date
input compared as a date, with a relative `initial` resolved at each read. The same is true of a
dimension or a measure that names such a field.

> **Normative.**
> A report field named through a cross-model relation MUST take the type its owner model declares
> for it; an implementation MUST NOT substitute another type when it cannot determine it.
> A path that names a field the owner model does not declare MUST be rejected when the model is
> generated, as MUST a parameter whose target type cannot be determined from the owner model.
> Every rule of this section that depends on the target's type MUST hold for a cross-model target
> as for a target of the report's own model. A conforming generator MAY make these rejections when
> the model is generated rather than when it is parsed.

#### aging — open documents by days past due

An aged receivables or payables report puts the age of each open document in **columns**: what is
not yet due, and what is overdue by each band of days, as of a date the reader chooses. `aging`
declares those columns over the report's own grouping:

```yaml
reports:
  - name: AgedReceivables
    source: SalesInvoice
    dimensions: [Customer.name]
    aging:
      due: due                  # when the document fell due
      date: issuedOn            # optional: a document dated after the as-of date is not yet open
      amount: "total - paid"    # the open amount: a numeric field, or numeric fields joined by + / -
      buckets: [30, 60, 90]     # the band thresholds in days
      # asOf: reportDate        # the as-of parameter's name, default asOf
```

After the dimensions and any measures, the report gains one column for documents not yet due, one
per band - *Overdue 1-30*, *Overdue 31-60*, *Overdue 61-90* for the thresholds above - one beyond
the last threshold (*Overdue 90+*), and *Open Amount*. Each is the sum of the open amount over the
documents it holds. A document due on or after the as-of date, or with no due date, is not yet due:
on the day it falls due a document is not late. The first band starts the day after - a document
due the day before the as-of date is 1 day past due - and a document exactly on a threshold belongs
to the band that threshold closes. `buckets` ascend and are positive; a leading `0` is accepted and
ignored.

The as-of date is a date [parameter](#parameters--user-set-inputs) the report declares on its own
behalf, named `asOf` unless `asOf:` names it otherwise, whose value when the reader leaves it empty
is the current date at each read. Only open documents count: a document whose open amount is zero
is left out, while a negative open amount - an overpaid credit balance - stays in. With `date:`, a
document dated after the as-of date is left out as well. An aging report aggregates, so its
[lifecycle scope](#lifecycle-scope) is that of any aggregating report: without `scope` it counts the
`live` rows.

The open amount is the document's **current** one: a past as-of date re-buckets today's open amounts
and does not replay the payments made up to that date. An aging over several document kinds,
and one that replays the payments made up to the as-of date, is a [union](#union--several-entities-one-report).

> **Normative.**
> The bands MUST partition the rows: every row the report counts falls into exactly one of the
> not-yet-due column and the band columns, so that their sum equals *Open Amount* in every row of
> the report. A document due on or after the as-of date, and one with no due date, MUST be not yet
> due; a document due the day before the as-of date MUST be 1 day past due and MUST fall into the
> first band. Days past due MUST be counted in calendar days between dates. The as-of parameter MUST
> default to the current date at each read, never to a date fixed at generation. A row whose open
> amount is zero MUST NOT be counted; with `date:` declared, a row dated after the as-of date MUST
> NOT be counted.
> Each of the following MUST be rejected as an authoring error: a `due` or `date` that is not a
> temporal field of the source; an `amount` that is not a field, or fields joined by `+` and `-`, or
> that names a field that is not numeric; `buckets` that do not ascend or hold a threshold that is
> not positive, other than a leading `0`; an as-of name that is not usable as an identifier, that
> the implementation reserves, or that an authored parameter of the report already uses; and `aging`
> on a report that declares a ledger `kind`.

#### union — several entities, one report

Some figures are not the rows of one entity. The receivable balance is made of invoices, credit
notes and opening items; revenue is invoices less credit notes. `union` takes the place of `source`
and lists the entities whose rows the report reads, each one mapped onto the same columns:

```yaml
reports:
  - name: AgedReceivables
    union:
      - { source: SalesInvoice, counterparty: Customer, date: date, due: due, amount: "payable - paid" }
      - { source: CreditNote,   counterparty: Customer, date: date, due: date, amount: "allocated - total" }
      - { source: OpeningBalance, counterparty: Customer, date: documentDate, due: dueDate,
          amount: "debit - credit", filter: "Customer IS NOT NULL" }
    dimensions: [counterparty]
    aging: { buckets: [30, 60, 90] }

  - name: Revenue
    union:
      - { source: Invoice,    date: issuedOn, amount: total }
      - { source: CreditNote, date: issuedOn, amount: "-total" }
    dimensions: [source]
    measures: ["sum(amount)"]
```

Each entry is a **member**:

| Key | Meaning |
| --- | --- |
| `source` | the member entity (required) |
| `model` | the `uses:` alias of the model owning the entity, when it is not this model's |
| `amount` | the member's signed amount (required, except in the [ledger form](#an-opening-balance-register)): a numeric field, or numeric fields joined by `+` and `-`, with an optional leading sign |
| `debit` / `credit` | in the [ledger form](#an-opening-balance-register) only, in place of `amount`: each a numeric field, or numeric fields joined by `+` and `-` |
| `opening` | in the ledger form only: `true` marks an [opening register member](#an-opening-register-member) |
| `counterparty` | a to-one relation of the member, read by the report as `counterparty` |
| `date` | the member's document date - a `date` or `timestamp` field |
| `due` | the member's due date - a `date` or `timestamp` field |
| `columns` | further to-one relations the member passes through, as `{ <name>: <to-one relation> }`; the report reads each under its name. An entry may also name a field - a [scalar column](#an-opening-balance-register) |
| `filter` | a predicate over the member's own fields, in the form of a report's `filter`, narrowing the rows the member contributes |

The report then reads the columns `source`, `amount`, and - where the members map them -
`counterparty`, `date`, `due` and the `columns` names, as if they were the fields and to-one
relations of one source. `source` is the member's entity name, so `dimensions: [source]` splits a
figure by document type. `counterparty` and a `columns` name are to-one relations: a bare
`counterparty` shows the target's label, `counterparty.name` a field of it. `dimensions`,
`measures`, `parameters` and the report's `filter` name these columns; nothing else of a member is
visible to the report.

`amount` is signed, which is how a member subtracts: a credit note writes `allocated - total` or
`-total`. A term with no value counts as zero. `date` and `due` are read as dates, so a member
mapping a `timestamp` field and a member mapping a `date` field share the column.

A member keeps what belongs to it. Its `filter` applies to its own rows only, and so does its
[lifecycle scope](#lifecycle-scope): a member whose entity carries a lifecycle contributes the rows
a report over that entity alone would count - the `live` rows of an aggregating report, so a draft
invoice is not a receivable - unless its `filter` names its status, which then decides. A report's
declared `scope` is applied to each such member in the same way.

`date`, `due` and each term of `amount` name a field of the member entity or of the entity one
to-one relation away. `counterparty` and a `columns` value name a to-one relation of the member
entity, or a to-one relation of the entity one of its same-model to-one relations points at:

```yaml
uses:
  - { model: payments }
reports:
  - name: AgedReceivables
    union:
      - { source: SalesInvoice, counterparty: Customer, columns: { currency: Currency },
          date: date, due: due, amount: payable }
      - { source: SalesInvoiceCustomerPayment, counterparty: SalesInvoice.Customer,
          columns: { currency: SalesInvoice.Currency }, date: CustomerPayment.date,
          due: SalesInvoice.due, amount: "-amount", filter: "SalesInvoice.payable > 0" }
    dimensions: [counterparty.name, currency.code]
    aging: { buckets: [30, 60, 90] }
```

Here the allocation row of a payment is a member: its customer and currency are its invoice's, its
date is the date of the payment - a record another model owns - and its amount is negative.

With [`aging`](#aging--open-documents-by-days-past-due) the members supply the due date, the open
amount and the document date, so the block carries only `buckets` and, optionally, `asOf`. Because
the union's `date` leaves out every row dated after the as-of date, the report above is an aging
**as of** that date: a payment dated later does not reduce what was open on it, and the invoice it
settled is still listed. Every row of a member is tested by itself for a zero amount, so a
counterparty whose rows net to zero is still a row of the report, with zeros.

A member whose entity another model owns names that model's `uses:` alias in `model`. It maps its
own fields and its own to-one relations only, and its `filter` reads its own fields only. The
target of `counterparty`, and of each `columns` name, is taken from a member of this model; a
union whose members mapping it all belong to other models needs this model to declare the entity
they point at.

A row of a union report counts rows of several entities, so it does not
[open the records it counts](#a-row-opens-the-records-it-counts).

> **Normative.** A report MUST declare `source` or a non-empty `union`, never both; under
> `kind: balance`, `statement` or `ledger` a union is the
> [ledger form](#an-opening-balance-register), whose members map `debit` and `credit` in place of
> `amount`, and a member of any other union MUST NOT map `debit` or `credit`. The rows of a union
> report MUST be the rows of all its members, a row contributed once per member that keeps it, and
> the report's dimensions, measures, parameters and `filter` MUST be resolved against the columns
> `source`, `amount`, `counterparty`, `date`, `due` and the `columns` names - the last four only
> where the members map them - `counterparty` and a `columns` name as to-one relations to the entity
> the members point at, the others - a scalar column among them - as fields. `source` MUST read as
> the member's entity name. `amount` MUST be the member's signed sum, a term without a value counted
> as zero. `date` and `due` MUST be compared as dates, whatever temporal type a member maps.
>
> A member MUST contribute only the rows its `filter` keeps and, where its entity declares a
> `function: EntityStatus` relation, only the rows the [lifecycle scope](#lifecycle-scope) rules
> select for a report over that entity alone, with the member's `filter` in the place of the
> report's; a member whose `filter` references its status MUST NOT be scoped further. A member's
> `filter` and scope MUST NOT restrict another member's rows.
>
> With `aging`, a generator MUST age the union's `due` and `amount`, and MUST apply the union's
> `date`, where the members map it, as the aging block's `date`. A generator MUST NOT link the rows
> of a union report to a list of records.
>
> Each of the following MUST be reported as an authoring error: a member without `source` or,
> outside the ledger form, without `amount`; an `amount` that is not a field, or fields joined by
> `+` and `-` with at most one leading sign, or that names a field that is not numeric; a `date` or
> `due` that is not a `date` or `timestamp` field of the member entity or of the entity one to-one
> relation away, a `startOfYear(<field>)` date of the ledger form excepted; a `counterparty`,
> `date`, `due` or `columns` name mapped by some members and not by all, a scalar column excepted; a
> `counterparty` or `columns` value that is neither a to-one relation of the member entity nor a
> to-one relation of the entity a same-model to-one relation of it points at, nor, for `columns`, a
> field of either; two members mapping the same such column onto different entities; a `columns`
> name that is not usable as an identifier, or that is `source`, `counterparty`, `date`, `due` or
> `amount` in any letter case; a malformed [relative moment](#relative-moments-in-a-reports-filter)
> in a member's `filter`; a member `source` that is not an entity of this model when the member
> declares no `model`; a `model` that is not a `uses:` alias of this model; a member of another
> model mapping anything but its own fields and to-one relations; `aging` over a union that declares
> `due`, `amount` or `date` itself; and `aging` over a union whose members do not map `due`.
>
> What a member of another model names MUST be checked against that model's definition when the
> report is generated: a field or relation that model does not declare, and a `counterparty` or
> `columns` value pointing at an entity other than the union's, MUST fail the generation, as MUST a
> `counterparty` or `columns` name that no member of this model maps while this model does not
> declare the entity the other members point at.

#### Chart

`chart:` renders the report page as a chart instead of a table (the page keeps a table / chart toggle, so filters, export and print still work). A chart wants exactly one dimension and one or more measures — the dimension labels the axis and each measure becomes a series:

```yaml
reports:
  - name: MonthlyRevenue
    source: Order
    dimensions: ["month(orderDate)"]
    measures: ["sum(net)", "sum(vat)", "sum(total)"]
    chart: bar          # bar | line | pie | doughnut | polarArea | radar
```

#### balance reports

`kind: balance` produces an opening / period / closing debit + credit report per dimension, with runtime From/To date pickers:

```yaml
reports:
  - name: TrialBalance
    kind: balance
    source: JournalEntryItem
    date: journalEntry.entryDate        # the date the runtime pickers apply to
    debit: debit
    credit: credit
    dimensions: [account.code, account.name]
    filter: "journalEntry.status == 2"
```

A balance report has one row for each combination of its dimensions that has at least one line dated up to
the end of the window. The history before the window is read for the opening totals; a line dated after it
counts in no total and lists no row, so an account first used later is not listed.

> **Normative.**
> A `kind: balance` report MUST list a dimension row when at least one line its `filter`, `scope` and
> `parameters` admit is dated on or before the To date, and MUST NOT list a row for lines dated only after
> it. A line without a date MUST NOT count in any total and MUST NOT list a row. When the From date is after
> the To date, the From date takes the place of the To date in this rule. The row count of the report, and
> every reading of its rows, MUST follow the same rule.

A trial balance says how much moved on an account; the general ledger says **against which
accounts**. The corresponding account is not on the line - it sits on a sibling line of the same
journal entry, on the opposite side - so no dimension path can reach it. `correspondence` names the
path that buckets those sibling lines:

```yaml
reports:
  - name: GeneralLedger
    kind: balance
    source: JournalEntryItem
    date: journalEntry.entryDate           # its first hop is the document the lines share
    debit: debit
    credit: credit
    dimensions: [account.code, account.name]
    correspondence: account.code           # bucket the counter-side lines of the same entry by this
    filter: "journalEntry.status == 2"
```

`correspondence` takes the shapes a dimension takes - a field of the source, a one-hop
`relation.field` path, a bare to-one relation - resolved against the counter-side line rather than
the line itself, and adds one grouping column after the declared dimensions, labelled from the path
(*Correspondent Account Code*). The document the lines share is the entity the first hop of `date`
reaches, which is why a correspondence report takes its date over the relation to its journal entry
or voucher.

A line's counter side is the opposite-side lines of its document: a debit line corresponds with the
credit lines, a credit line with the debit lines, never with itself or a same-side sibling. Its
amount is allocated over the counter-side buckets in proportion to their amounts - a debit line's
share of a bucket is the bucket's credit over the document's total credit, and the mirror for a
credit line - so a simple entry attributes the full amount to its one counter-account, a compound
entry splits each line by the counter-side amounts, and a line whose document has nothing on the
counter side keeps its full amount in one empty bucket. Each account's totals across its buckets
therefore equal the plain balance report's figures for the same window; that reconciliation is the
property to check when in doubt.

> **Normative.**
> `correspondence` is a path of the same shapes a dimension admits, resolved against the
> counter-side line of the same document, and adds exactly one grouping column to a `kind: balance`
> report; the six windowed totals, the From/To window, `filter`, `scope` and `parameters` are
> otherwise those of a balance report.
> The document is the entity the first hop of `date` reaches. With `correspondence` declared, `date`
> MUST be a `<relation>.<field>` path over a to-one relation of the source; a line-local `date` MUST
> be rejected. The source MUST declare a primary key, by which a line is excluded from its own
> bucket.
> A line's counter side is the opposite-side lines of its document; a same-side sibling MUST NOT
> form a bucket. A line's amount MUST be allocated over its counter-side buckets in proportion to
> the counter-side amounts, and a line with no counter side MUST keep its full amount in one empty
> bucket rather than be dropped - so that, for every account and every window, the totals summed
> across the correspondence buckets equal the totals a balance report without `correspondence`
> shows over the same source, `filter` and `scope`, on both sides. A generator whose general ledger
> does not reconcile with its trial balance is non-conforming.
> `filter` and `scope` select the reported lines; the counter side of a document is every
> opposite-side line of that document.
> Each of the following MUST be rejected as an authoring error naming the report: an empty
> `correspondence`; a path that does not start with a to-one relation of the source, that names a
> field the related entity does not have, or that is neither a field nor a to-one relation of the
> source; a path onto a subset relation; `correspondence` on a `kind: statement` report; and
> `correspondence` on a report that declares no ledger `kind`. On a `kind: ledger` report
> `correspondence` is admitted, with the listing meaning given under
> [ledger reports](#ledger-reports--one-accounts-lines).

#### An opening-balance register

A `union:` under `kind: balance` or `kind: statement` reads the posted lines and the register as one
ledger. Each member maps `date:` (required on every member), `debit:` and `credit:` - each a numeric
field, or numeric fields joined by `+` and `-` - instead of `amount:`, and passes the report's
dimensions through as `columns:` entries. The report's own `date`, `debit` and `credit` are the
union's columns and are left out. A member's `date:` may be `startOfYear(<field>)`, where the field
is an integer: the row is dated the first day of that year. The opening columns then hold the
register's rows dated before the window's From date, and opening + period = closing holds for every
row. `correspondence:` and `cashAccounts:` are not combinable with a union, except `correspondence:`
on an account card, below.

```yaml
reports:
  - name: TrialBalance
    kind: balance
    union:
      - { source: JournalEntryItem, date: journalEntry.entryDate, debit: debit, credit: credit,
          columns: { account: account } }
      - { source: OpeningBalance, date: "startOfYear(year)", debit: debit, credit: credit,
          columns: { account: account } }
    dimensions: [account.code]
```

> **Normative.**
> A `kind: balance` or `kind: statement` report MAY declare `union:` in place of `source:`. Each
> member MUST map `date`, `debit` and `credit`, and MUST NOT map `amount`. A member's `date` MAY be
> `startOfYear(<field>)` over an integer field, read as the first day of that year. The report's
> opening columns MUST include every member's rows dated before the window's From date. A generator
> MUST refuse a `correspondence` or `cashAccounts` over a union.

An account card (`kind: ledger`) may read the same union. `account:` names a to-one column every member
passes through. A member marked `opening: true`, dated `startOfYear(<field>)`, is the opening register: its
rows are in the opening row of a window that starts on or after their date. The card is ordered by date, then
the register's rows, then the other members in the order they are declared, then each member's document and
primary key, and its running balance is continuous across the members.

```yaml
reports:
  - name: AccountCard
    kind: ledger
    union:
      - { source: JournalEntryItem, date: journalEntry.entryDate, debit: debit, credit: credit,
          columns: { account: account } }
      - { source: OpeningBalance, date: "startOfYear(year)", opening: true, debit: debit, credit: credit,
          columns: { account: account } }
    account: account
    columns: [source]
```

> **Normative.** A `kind: ledger` report MAY declare `union:` in place of `source:`. Every member
> MUST have a primary key and map `date`, `debit` and `credit`; `account` MUST name a column every
> member passes through. A member with `opening: true` (see
> [an opening register member](#an-opening-register-member)) is accepted here and its rows MUST be
> counted in the opening row of a window whose From date is on or after their date. A generator MUST
> order the rows by date, then rows of an opening register, then members in declaration order, then
> the member's document and key, and MUST compute the running balance in that order. A generator
> MUST refuse `cashAccounts` over a union; `correspondence` is accepted as stated below.

A member's `columns:` entry may also name a field, its own or one to-one hop away: a scalar column. A member
that does not map it reads it as empty, so the register's row shows no entry number beside the posted lines'
own. Under `kind: ledger`, `correspondence:` lists the accounts on the other side of each line's entry; the
entry is the first hop of the member's `date:`, and exactly one member may have one.

> **Normative.**
> A union member's `columns:` entry MAY name a field of the member, or a field of the entity one
> to-one relation of it points at. A column that no member maps to a to-one relation is a scalar
> column. A member that does not map a scalar column MUST read it as null, typed as the column.
> Every member mapping a scalar column MUST map a field of the same type. A `kind: ledger` report
> over a union MAY declare `correspondence:` when exactly one member's `date:` is a path over a
> to-one relation of that member; a generator MUST list, for each row of that member, the
> correspondence path of the rows of the same entry on the opposite side, and MUST leave it null for
> the rows of every other member. A generator MUST refuse `correspondence:` over a union under any
> other `kind:`.

#### An opening register member

A member of an opening-balance register (a union member whose `date:` is `startOfYear(<field>)`) may
declare `opening: true`. The member's rows are then dated the first day of their year and open that
year's books: a window whose From date is that day reads them in its **opening** columns, not as
period turnover, so the year-to-date window an accountant runs from 1 January shows the year's opening
balances where they belong. Every other window is unchanged - a window of the previous year never
reaches the rows, and a window that starts earlier and spans the date counts them once, as period.
Opening + period = closing holds for every row. Without the flag a row dated on the From date is a
period row.

```yaml
reports:
  - name: TrialBalance
    kind: balance
    union:
      - { source: JournalEntryItem, date: journalEntry.entryDate, debit: debit, credit: credit,
          columns: { account: account } }
      - { source: OpeningBalance, date: "startOfYear(year)", opening: true, debit: debit, credit: credit,
          columns: { account: account } }
    dimensions: [account.code]
```

> **Normative.**
> A member of a `union:` under `kind: balance`, `kind: statement` or `kind: ledger` MAY declare
> `opening: true`, and MUST then have a `date:` of the form `startOfYear(<field>)`. A generator MUST
> count the rows of such a member that are dated on the window's From date in the opening columns
> and not in the period columns; it MUST count every other row as it would without the flag. A
> generator MUST refuse `opening: true` on any other member.

#### statement reports — account-to-line mappings

A statutory statement — a balance sheet, an income statement — is a **fixed line structure**: every
line is a formula over the chart of accounts, some lines are arithmetic over other lines, and the
structure is prescribed rather than derived from the data. `kind: statement` declares that structure
over the same signed ledger a balance report reads:

```yaml
reports:
  - name: BalanceSheet
    kind: statement
    source: JournalEntryItem            # the ledger line items - as for kind: balance
    date: journalEntry.entryDate        # the date the runtime From/To pickers apply to
    debit: debit
    credit: credit
    account: account.code               # the account CODE the lines select on
    filter: "journalEntry.status == 2"  # only posted entries count
    lines:
      - { code: A.I,  label: Fixed assets, accounts: "20*,21*", measure: closingNetDebit }
      - { code: A.II, label: Receivables,  accounts: "41*",     measure: closingNetDebit }
      - { code: A,    label: Total assets, sum: [A.I, A.II] }
      - { code: B.I,  label: Payables,     accounts: "40-49",   measure: closingNetCredit }
      - { code: B,    label: Net assets,   sum: [A], less: [B.I] }
```

A statement declares the same ledger inputs as a balance report, plus **`account`** — the field
holding the account code the lines select on — and **`lines`**, the statement's structure. A line is
either a **leaf**, which reads the ledger (`accounts` selects, `measure` says which balance to take),
or **computed**, which is arithmetic over other lines of the same statement referenced by their
`code` (`sum` adds, `less` subtracts) — never both.

`accounts` is a comma-separated selector over the account code: `20*` selects every account whose
code starts with `20`, `4110` exactly that account, and `60-69` every account whose code starts
inside the range, the bounds being equally long prefixes. `measure` is one of twelve: `opening` /
`period` / `closing`, each in a `Debit`, `Credit`, `NetDebit` and `NetCredit` form.

The report's rows are the declared lines, in the **authored order** (statutory line codes do not
sort lexicographically into their own structure), with three columns — the line's code, its label
and its amount — and the same runtime From/To date parameters a balance report declares, with the
same window semantics. A line whose accounts hold nothing renders as **zero**, not as a missing
row: the structure is the statement, and an empty line is information. The statement's numbers are
the format's contribution; the legally mandated print layout is not — it stays a hand-authored
[print template](views-and-print.md#printable-documents) over the result.

> **Normative.**
> The `Net` measures net an account's two sides **per account**, before the line sums it, keeping
> only what remains on the named side — so the same account may appear in a `closingNetDebit` line
> and a `closingNetCredit` line and contributes to whichever one its actual balance puts it in,
> never to both. The four plain measures sum the raw side and therefore report gross turnover.
> A computed line's amount is exactly the signed sum of the lines it names, evaluated on the same
> window as its leaves; computed lines compose.
> `filter` and any lifecycle `scope` restrict which ledger rows count, exactly as for a balance
> report, and apply before the per-account reduction.
> Each of the following MUST be rejected as an authoring error: `dimensions` or `measures` on a
> statement; a line that is both a leaf and computed, or neither; a duplicate line `code`; a
> `sum`/`less` reference to a code the statement does not declare, and a cycle in the references;
> an unknown `measure`; a malformed selector term (a range whose bounds are of different length, a
> range that ends before it starts, an empty term); an `account` that does not resolve to a string
> field, and `date` / `debit` / `credit` failing the rules a balance report already applies to
> them; `account` or `lines` without `kind: statement`, and `kind: statement` without `lines`.
> A selector's account codes are drawn from a closed character set — letters, digits, dot and
> underscore, with the hyphen reserved as the range separator and a trailing asterisk as the prefix
> marker; a code outside it MUST be rejected rather than passed through to the query.

#### The cash basis — `cashAccounts`

The direct-method cash-flow statement classifies cash by where it came from and where it went - the
**counter side** of the entries that move cash. `cashAccounts` names the cash accounts, in the
`accounts` selector grammar, and switches a statement to the **cash basis**; the line vocabulary is
unchanged:

```yaml
reports:
  - name: CashFlow
    kind: statement
    source: JournalEntryItem
    date: journalEntry.entryDate         # its first hop is the entry the lines share
    debit: debit
    credit: credit
    account: account.code
    cashAccounts: "50*"
    filter: "journalEntry.status == 2"
    lines:
      - { code: A.1, label: Receipts from customers, accounts: "41*", measure: periodCredit }
      - { code: A.2, label: Payments to suppliers,   accounts: "40*", measure: periodDebit }
      - { code: A,   label: Operating activities,    sum: [A.1], less: [A.2] }
```

On the cash basis only the entries that touch a cash account count, and a leaf line's `accounts`
are **counter-accounts**: `periodCredit` is the cash received from them, `periodDebit` the cash paid
to them. A line of such an entry is attributed its proportional share of the entry's cash movement,
taken over the whole counter side - cash received is the entry's cash debit, spread over its credit
lines by amount, and cash paid is its cash credit, spread over its debit lines by amount. Over a
balanced entry the shares of the non-cash lines add up to exactly the entry's net cash movement, so
the sections of a complete statement equal the change in the cash accounts' balance over the window;
that reconciliation is the property to check when in doubt. A transfer from one cash account to
another is the cash lines' own share, and drops out, because the cash accounts are not read by the
leaf lines. The entry is the entity the first hop of `date` reaches, as for a
[correspondence](#balance-reports).

> **Normative.**
> `cashAccounts` is a selector in the `accounts` grammar, and is admitted only on a
> `kind: statement`. With it declared, only the entries that hold a line on a cash account count; a
> line of such an entry MUST be attributed the entry's cash debit times its credit amount over the
> entry's credit total, and the entry's cash credit times its debit amount over the entry's debit
> total; and the cash accounts' own lines MUST NOT be read by a leaf line. `periodCredit` MUST be the
> cash received from the selected accounts and `periodDebit` the cash paid to them. For a balanced
> entry the attributed amounts of its non-cash lines MUST sum to its cash debit less its cash credit,
> so that a statement whose lines cover every non-cash account equals the change in the cash
> accounts' balance over the window. A generator whose cash-flow statement does not reconcile with
> the change in cash is non-conforming.
> An entry's cash totals are a fact about the entry: `filter` and `scope` select the reported rows
> but MUST NOT change how an entry's cash is attributed.
> Each of the following MUST be rejected as an authoring error: a malformed `cashAccounts`
> selector, by the rules that apply to `accounts`; a `date` that is not a `<relation>.<field>` path
> over a to-one relation of the source; a `measure` that is not one of the four `period` forms; and
> `cashAccounts` on a report that is not a `kind: statement`. A statement without `cashAccounts` is
> read on the accrual basis, as before.

#### ledger reports — one account's lines

A balance report says how much moved on each account; the account card shows **how**: one
account's lines in date order, between its opening and its closing balance, each line carrying the
running balance it leaves. `kind: ledger` declares it over the same signed ledger a balance report
reads:

```yaml
reports:
  - name: AccountAnalysis
    kind: ledger
    source: JournalEntryItem
    date: JournalEntry.date
    debit: debit
    credit: credit
    account: Account                  # the to-one relation to the account - the card's subject
    columns: [JournalEntry.number, JournalEntry.Reason, Customer, Supplier, note]
    correspondence: Account.number    # optional
    filter: "JournalEntry.Status == POSTED"
```

A ledger declares the ledger inputs of a balance report, plus **`account`** - the to-one relation
to the account whose card it is - and **`columns`**, what each line shows beside its date, debit
and credit. The report declares three parameters on its own behalf: the `fromDate` / `toDate`
window of a balance report, with the same window semantics, and `account`, the key of the account
to show. With no account chosen the card is empty.

The rows are an **opening balance** row, holding everything before the window; the window's lines,
in date, entry and line order, each with its own debit and credit and a **running balance** - the
opening balance plus the signed sum of the lines up to and including it; and a **closing balance**
row carrying the window's turnover. Opening plus debit less credit is the closing balance, which is
the figure a balance report shows for the same account and window. When the account entity
declares [`hierarchy`](lifecycle.md#hierarchy--leafonly--tree-entities), a group account's card lists the lines
of every account in its subtree.

`correspondence` takes the paths a [balance report's](#balance-reports) does, resolved against the
opposite-side lines of the same entry; on a ledger it lists, per line, the **distinct** accounts on
the counter side, rather than allocating the line's amount over them.

A ledger may read a `union:` in place of `source:` - the posted lines and an opening-balance
register as one card; see [an opening-balance register](#an-opening-balance-register).

> **Normative.**
> A ledger's running balance MUST be the opening balance plus the signed sum of the window's lines
> up to and including the line, in date, entry and line order; its opening, turnover and closing
> figures MUST be computed over the windows a balance report uses, so that, for every account and
> every window, the closing balance equals the opening balance plus the window's debit less its
> credit, and equals the closing figure a balance report over the same source, `filter` and `scope`
> shows for that account. A ledger that does not reconcile with its trial balance is
> non-conforming.
> The result MAY be read in pages; every page MUST carry the running balance of the whole window.
> When the account entity declares a hierarchy, a group account MUST list the lines of its whole
> subtree, and the walk MUST be bounded in depth so that a cyclic hierarchy terminates.
> Each of the following MUST be rejected as an authoring error: `dimensions`, `measures`, `lines`,
> `cashAccounts`, `widget` or `chart` on a `kind: ledger`; an `account` that is neither a to-one
> relation of the source nor, over a union, a column every member passes through; a ledger source
> or union member that declares no primary key; an authored parameter named
> `account` on a ledger; and `columns` on a report that is not a `kind: ledger`.

#### Dashboard KPI widgets

A report may declare a `widget` block that turns it into a KPI tile on the generated home dashboard — a meaningful business number instead of a raw record count:

```yaml
reports:
  - name: OverdueInvoices
    source: Invoice
    dimensions: [number, customer.name, due, total]
    filter: "due <= CURRENT_DATE AND balance > 0"
    widget: { kind: count, label: Overdue Invoices, icon: alert-triangle, section: Sales }

  - name: RevenueByMonth
    source: Invoice
    dimensions: ["month(date)"]
    measures: ["sum(total)"]
    widget:
      value: "sum(total)"          # names a declared measure => kind: value
      at: { "month(date)": now }   # pin dimensions: the `now` token, or a literal
      label: Revenue (this month)
      icon: banknote
      section: Sales

  - name: SalesByProduct
    source: SalesInvoiceItem
    dimensions: [Product]
    measures: ["sum(quantity)", "sum(total)"]
    widget: { kind: list, limit: 5, label: Sales by Product, section: Sales }
```

- `kind: count` (default) — the number of records the report yields. Over a report that declares
  no `measures` this is the number of rows, because one row is one record. Over a report that
  declares measures — where one row is one group — it is the report's `count(*)` measure **summed
  over the report's rows**, under the same `filter`, lifecycle `scope`, `parameters` and widget
  pins (`at`) the report itself applies. The tile never shows the number of groups.
- `kind: value` — one aggregate cell: `value` names a measure; `at` pins dimension columns. The `now` token resolves at view time, type-aware (current `YYYYMM` on a `month(x)` dimension, current year on `year(x)`, today on a date column).
- `kind: list` — the report's first `limit` rows (default 5) as a compact table tile. Each row of the tile
  opens the source's list as the report's own rows do, under the same conditions (see
  [A row opens the records it counts](#a-row-opens-the-records-it-counts)).
- `kind: chart` — the report's declared `chart`, drawn in a tile. The report must declare `chart:`.

A report whose rows are its unit of account by construction — a balance report (one row per
account) or a statement (one row per declared line) — declares no measure and counts its rows.
`count(*)` and `count()` are the same measure; `count(<field>)` is not: it counts the rows where
that field has a value, a different number an author may want beside the total.

> **Normative.** A `kind: count` widget over a report that declares measures MUST show the sum of
> the report's `count(*)` measure over the rows the report yields, after the report's filter,
> scope, parameters and the widget's pins have been applied. An aggregating report that carries a
> `kind: count` widget and declares no `count(*)` (or `count()`) measure MUST be rejected at
> generation, naming the report and the fix — declare `count(*)`, or use `kind: value` for a measure
> the report already has. A `count(<field>)` measure does not satisfy the requirement. A report that
> declares measures and no `widget`, and a widget of kind `value` or `list`, are unaffected.

A report that reads through an **optional** to-one relation — in its dimensions, measures, filter
or parameters — keeps the source records that do not have it: the related dimension renders empty
for them, and they are counted. Only a relation declared `required`, or the composition parent,
may be joined so that a record without it drops out, because such a record cannot exist. A filter
over the optional relation's fields still means what it says: a comparison such as
`store.name <> 'X'` does not hold for a record with no store, so that record is not in the filtered
result.

> **Normative.** A conforming generator MUST NOT drop a source record from a report's rows because
> an optional to-one relation the report reads through is unset. It MAY drop such a record only
> where the relation is `required` or is the composition parent.

Only a widget puts a report on the dashboard, and only inside its `section` (see
[Dashboard sections](views-and-print.md#dashboard-sections--section-order-size)).
