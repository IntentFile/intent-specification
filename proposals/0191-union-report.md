# A report over several entities - `union:` on a report

- **Status:** released in [1.20](../versions/1.20.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/7946
- **Implementation:** Eclipse Dirigible - already implemented:
  https://github.com/eclipse-dirigible/dirigible/pull/8543 (the union), extended by
  https://github.com/eclipse-dirigible/dirigible/pull/8726 (one-hop counterparty and pass-through
  to-one columns, issue https://github.com/eclipse-dirigible/dirigible/issues/8619)
- **Depends on:** [0186](0186-optional-uses.md) names "a report's union member" among the list items
  left out with an absent optional model; this proposal defines that member.

## The problem

A report has exactly one `source`. An aged receivables report by customer must add up to the
receivable balance, and the open items behind that balance live in several entities: invoices,
credit notes, opening items migrated from a previous system. A revenue report must net the credit
notes against the invoices. Neither can be written over one entity, and the `aging` section says so
itself: "an aging over several document kinds is not expressed by this construct". The same limit
keeps an aging from being correct as of a past date - it reads each document's current open amount,
because the payments that reduced it are rows of another entity.

Version 1.19 already refers to the construct - the optional-`uses` section lists "a report's union
member" - but the `reports` chapter never defines it.

## The proposed shape

```yaml
reports:
  - name: AgedReceivables
    union:                                  # in place of source:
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

A member of another model, a counterparty one relation away, and a further to-one column:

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

## Expected behaviour

- The report's rows are the rows of every member, each member's rows mapped onto the same columns:
  `source` (the member's entity name), `amount`, and - where the members map them - `counterparty`,
  `date`, `due` and the names declared under `columns`.
- The report's `dimensions`, `measures`, `parameters` and `filter` name those columns exactly as
  they would name the fields and to-one relations of a single source: `counterparty` and a
  `columns` name behave as to-one relations (`counterparty` shows the target's label,
  `counterparty.name` a field of it), `source`, `date`, `due` and `amount` as fields.
- A member contributes only the rows its own `filter` keeps, and only the rows of its own lifecycle
  the report would count were that member its single source: in the first example a draft invoice
  is not a receivable, while a credit note, which has no lifecycle, contributes every row.
- `amount` is signed. A credit note subtracts by writing its fields the other way round
  (`allocated - total`) or negated (`-total`). A term with no value counts as zero.
- `date` and `due` are dates: a member mapping a `timestamp` field contributes its date.
- With `aging`, the members supply the due date, the amount and the document date; the block
  carries only `buckets` and `asOf`. In the second shape the payment allocations are dated negative
  members, so an invoice paid after the as-of date is still open on that date, and each
  customer-and-currency pair is its own row.
- A union report's rows do not link to a list of records: a row counts rows of several entities.

## Edge rules

- `union` replaces `source`; declaring both is an authoring error, as is `union` on a report of
  `kind: balance`, `statement` or `ledger`.
- Every member declares `source` and `amount`. `counterparty`, `date`, `due` and each `columns` name
  are mapped by every member or by none.
- The same entity may be a member more than once (its debit as one member, its negated credit as
  another).
- `date`, `due` and each `amount` term name a field of the member entity or of the entity one to-one
  relation away; `counterparty` and a `columns` value name a to-one relation of the member entity,
  or a to-one relation of the entity a same-model to-one relation of it points at.
- A member of another model (`model:` naming a `uses:` alias) names its own fields and its own
  to-one relations only.
- `aging` over a union declares none of `due`, `amount` and `date`, and needs the members to map
  `due`.
- Where the optional model a member names is absent, the member is left out
  ([0186](0186-optional-uses.md)).

## Prior art / workarounds

One report per document type, added up by the reader; a database view written by hand and read
through an entity declared over it; or an extra entity kept in step with every document type only
so that a report has one source. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/8543 and
https://github.com/eclipse-dirigible/dirigible/pull/8726.

## Specification text

**Anchor:** Presentation > reports: a new subsection *union — several entities, one report*
follows "#### aging — open documents by days past due", before "#### Chart". In the aging
subsection, the last sentence of the paragraph beginning "The open amount is the document's
**current** one" - "A report has one source; an aging over several document kinds is not expressed
by this construct." - is replaced by "An aging over several document kinds, and one that replays
the payments made up to the as-of date, is a [union](#union--several-entities-one-report)."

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
| `amount` | the member's signed amount (required): a numeric field, or numeric fields joined by `+` and `-`, with an optional leading sign |
| `counterparty` | a to-one relation of the member, read by the report as `counterparty` |
| `date` | the member's document date - a `date` or `timestamp` field |
| `due` | the member's due date - a `date` or `timestamp` field |
| `columns` | further to-one relations the member passes through, as `{ <name>: <to-one relation> }`; the report reads each under its name |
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

> **Normative.**
> A report MUST declare `source` or a non-empty `union`, never both; `union` on a report of
> `kind: balance`, `statement` or `ledger` MUST be reported as an authoring error. The rows of a
> union report MUST be the rows of all its members, a row contributed once per member that keeps
> it, and the report's dimensions, measures, parameters and `filter` MUST be resolved against the
> columns `source`, `amount`, `counterparty`, `date`, `due` and the `columns` names - the last four
> only where the members map them - `counterparty` and a `columns` name as to-one relations to the
> entity the members point at, the others as fields. `source` MUST read as the member's entity
> name. `amount` MUST be the member's signed sum, a term without a value counted as zero. `date`
> and `due` MUST be compared as dates, whatever temporal type a member maps.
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
> Each of the following MUST be reported as an authoring error: a member without `source` or
> without `amount`; an `amount` that is not a field, or fields joined by `+` and `-` with at most
> one leading sign, or that names a field that is not numeric; a `date` or `due` that is not a
> `date` or `timestamp` field of the member entity or of the entity one to-one relation away; a
> `counterparty`, `date`, `due` or `columns` name mapped by some members and not by all; a
> `counterparty` or `columns` value that is neither a to-one relation of the member entity nor a
> to-one relation of the entity a same-model to-one relation of it points at; two members mapping
> the same such column onto different entities; a `columns` name that is not usable as an
> identifier, or that is `source`, `counterparty`, `date`, `due` or `amount` in any letter case; a
> malformed [relative moment](#relative-moments-in-a-reports-filter) in a member's `filter`; a
> member `source` that is not an entity of this model when the member declares no `model`; a
> `model` that is not a `uses:` alias of this model; a member of another model mapping anything
> but its own fields and to-one relations; `aging` over a union that declares `due`, `amount` or
> `date` itself; and `aging` over a union whose members do not map `due`.
>
> What a member of another model names MUST be checked against that model's definition when the
> report is generated: a field or relation that model does not declare, and a `counterparty` or
> `columns` value pointing at an entity other than the union's, MUST fail the generation, as MUST a
> `counterparty` or `columns` name that no member of this model maps while this model does not
> declare the entity the other members point at.

## DSL index

| Construct | What it does |
| --- | --- |
| [`reports[].union`](#union--several-entities-one-report) | a report over several entities - each member maps its own fields onto the columns `source`, `counterparty`, `date`, `due` and a signed `amount`, plus further to-one `columns`, with its own `filter` and lifecycle scope; the base of an aging across document types and of one as of a past date |
