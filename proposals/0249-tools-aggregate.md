# Grouped numbers for an assistant - an `aggregate` tool

- **Status:** released in [1.21](../versions/1.21.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9352
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9531

## The problem

The tools an application offers to an assistant ([0244](0244-tools.md)) answer records: one by its
key, a page of them, or the rows of a report somebody declared. An analytic question - "revenue by
month for the last year", "orders by customer" - fits none of them. A `search` hands the assistant a
page of records to add up itself, which is slow, bounded by the page and wrong as soon as there are
more records than the page holds. A `report` answers exactly the one grouping its author thought of,
so every new question is a new report and a new tool.

Counting and summing is also where one person's data leaks without anybody listing a record: a
"total salary by department" over a department of one is that person's salary. A construct that
offers grouped numbers has to say what happens to a small group.

## The proposed shape

```yaml
entities:
  - name: Invoice
    fields:
      - { name: id,       type: integer, primaryKey: true, generated: true }
      - { name: issuedOn, type: date, required: true }
      - { name: city,     type: string }
      - { name: total,    type: decimal }
    relations:
      - { name: customer, kind: manyToOne, to: Customer }

tools:
  - name: sales_analysis
    description: Counts invoices and sums their totals by month, customer or city.
    aggregate: Invoice
    dimensions: [issuedOn, customer, city]
    measures: ["sum(total)", "avg(total)"]
    date: issuedOn
    minGroup: 5
```

## Expected behaviour

- The tool answers groups of the entity's records, each with the number of its records and the
  declared measures, computed over every record that counts - not over a page of them.
- The call chooses what the records are grouped by among the declared `dimensions`: one of them, two
  of them, or none - which is one group of every record.
- A dimension that is a date or a timestamp groups by a period the call chooses: a day, a week, a
  month, a quarter or a year; a month when the call does not say. A dimension that is a to-one
  relation is a group per record it points at, named by that record's label. Any other dimension is
  a group per value.
- With `date`, the call may narrow the records to a window of days, both ends in it.
- A group of fewer records than the minimum is not answered, and the answer it is left out of
  carries no total or remainder that includes it; the answer says that groups were left out. The minimum is `minGroup`, or a value the
  generator fixes when the tool declares none.
- The number of groups an answer carries is bounded; the answer says when there are more.
- The tool is offered to who may read the entity, as a `search` is. A dimension or a measure over a
  member the caller's role may not see (`visibleTo`) is refused, not answered empty.
- On an entity with a lifecycle, the records that count are those of the `live` stage, as for a
  report that aggregates; `scope` changes that.

## Edge rules

- `aggregate` is one more kind of tool: a tool declares exactly one of `read`, `search`,
  `aggregate`, `report` and `endpoint`. `dimensions`, `measures`, `date`, `minGroup` and `scope`
  belong to an `aggregate` only; `by`, `text` and `fields` do not belong to one.
- `dimensions` is required and not empty. Each entry names, once, a member of the entity itself: a
  `date` or `timestamp` field; a to-one relation to an entity of the same file; or a `string`,
  `integer`, `long`, `boolean`, `uuid`, `month` or `week` field. Not the primary key, not a `decimal`
  or `text` field, not a subset or collection relation, not a `relation.field` path.
- `measures` entries are `sum(<field>)` or `avg(<field>)` over a numeric field of the entity that is
  not its key, each once. The number of records is always answered, so `count(*)` is not a measure.
- `date` names a `date` or `timestamp` field of the entity. Without it the tool has no window.
- `minGroup` is a whole number of at least 1.
- A member with `tools: false` cannot be a dimension, a measure's field or the `date`; neither can a
  to-one relation whose target is labelled by a member with `tools: false`.
- `scope` is `draft`, `live`, `cancelled`, `void` or `all`, with the meaning and the rules it has on
  a report: it needs a lifecycle status on the entity and a seed row of that stage. A call that
  groups by the lifecycle status itself counts the records of every status: that grouping is the
  breakdown the scope would hide.
- Two records a to-one dimension points at that share a label are two groups.
- A week is the ISO 8601 week: it starts on Monday and belongs to the year of its Thursday.
- The days of a window are the days a date is grouped by: a record counted in the group of a day is
  in every window that includes that day, and in no other. Which day a timestamp falls on is the
  generator's to define, once, for both.
- The minimum group size bounds one answer. It does not stop a caller from comparing two - two
  windows, or the single group of every record with its breakdown; which dimensions, which `date`
  and which `minGroup` a tool over data about people declares is the author's decision.

## Prior art / workarounds

A report per question, each offered as its own tool, with no minimum group size - or a hand-written
endpoint that repeats the grouping, the permission check and the lifecycle filter by hand. Reference
implementation: https://github.com/eclipse-dirigible/dirigible/pull/9531.

## Specification text

**Anchor:** Scoped surfaces & roles, section *tools — what an application offers to assistants*:
the row below is added to its key table after `search`, the rows for `dimensions`, `measures`,
`date`, `minGroup` and `scope` after `fields`, the subsection follows the paragraph on `tools: false`
and its example, and the normative text is appended to the section's normative block. In the same
section, "A tool MUST declare exactly one of `read`, `search`, `report` and `endpoint`" becomes
"... exactly one of `read`, `search`, `aggregate`, `report` and `endpoint`".

| Key | Meaning |
| --- | --- |
| `aggregate` | an entity of the file: the tool answers its records counted, summed and averaged, grouped by what the call chooses |
| `dimensions` | on an `aggregate` - required: the entity's members a call may group by |
| `measures` | on an `aggregate` - what is computed over a group besides the number of its records: `sum(<field>)`, `avg(<field>)` |
| `date` | on an `aggregate` - the date or timestamp field a call's window of days narrows the records by |
| `minGroup` | on an `aggregate` - the fewest records a group is answered with; a generator-defined minimum when absent |
| `scope` | on an `aggregate` over an entity with a lifecycle - the stage whose records count: `live` when absent, as on a report |

#### aggregate — grouped numbers

A question about many records at once - "revenue by month", "orders by customer" - is answered by an
**`aggregate`**: the application counts the records of an entity, sums and averages the declared
measures, and groups them by what the call chooses among the declared dimensions.

```yaml
tools:
  - name: sales_analysis
    description: Counts invoices and sums their totals by month, customer or city.
    aggregate: Invoice
    dimensions: [issuedOn, customer, city]
    measures: ["sum(total)", "avg(total)"]
    date: issuedOn
```

A call names one dimension, two, or none - one group of every record. A date or timestamp dimension
groups by a day, a week, a month, a quarter or a year, as the call asks; a to-one relation by the
record it points at, named by its label; any other dimension by its value. With `date`, a call may
narrow the records to a window of days.

A group of fewer records than the minimum is **not answered**, so that a number is never one
person's value: the answer says groups were left out, and carries no total or remainder that
includes them. `minGroup` sets the minimum for one tool.

On an entity with a lifecycle only the records of the `live` stage count, unless `scope` names
another stage or `all` - or the call groups by the status itself.

> **Normative.**
> An `aggregate` MUST name an entity the file declares that is not an extension of another model's.
> `dimensions` MUST be present and not empty; each entry MUST name, once, a member of that entity
> which is a `date` or `timestamp` field, a to-one relation to an entity of the same file, or a
> `string`, `integer`, `long`, `boolean`, `uuid`, `month` or `week` field that is not the primary
> key. Each entry of `measures` MUST be `sum(<field>)` or `avg(<field>)` over a numeric field of the
> entity that is not its primary key, and MUST appear once. `date` MUST name a `date` or `timestamp`
> field of the entity. `minGroup` MUST be a whole number of at least 1. `scope` MUST be one of
> `draft`, `live`, `cancelled`, `void` and `all`, and MUST obey the rules of a report's `scope`. A
> member declared `tools: false`, and a to-one relation whose target is labelled by such a member,
> MUST NOT be a dimension, a measure's field or the `date`. `dimensions`, `measures`, `date`,
> `minGroup` and `scope` MUST appear only on an `aggregate`, and `by`, `text` and `fields` MUST NOT
> appear on one. Each of these violations MUST be rejected at parse time.
>
> An `aggregate` MUST answer, for each group, the number of its records and the measures, computed
> over every record that counts and not over a bounded page of records. A call MUST be able to group
> by one or by two of the declared dimensions, and by none, which is a single group; it MUST NOT be
> able to group by anything the tool does not declare. A date or timestamp dimension MUST group by
> a day, a week, a month, a quarter or a year as the call asks, and by a month when it does not ask;
> a week MUST be the ISO 8601 week. A to-one dimension MUST group by the record pointed at, so that
> two records with the same label are two groups, and MUST name a group by that record's label. With
> `date`, a call MUST be able to bound the records by a first and a last day, both included; a record
> MUST be in the window exactly when the day it is grouped by is.
>
> A group of fewer records than the minimum - `minGroup`, or the generator's own when it is absent -
> MUST NOT be answered; the answer it is left out of MUST NOT carry a total or a remainder that
> includes it, and MUST state that groups were left out. A generator's own minimum MUST be greater than 1. The
> number of groups in one answer MUST be bounded, and the answer MUST state when there are more.
>
> An `aggregate` MUST be offered only to a caller who may read its entity. A call that groups by,
> bounds by, or asks for a measure over a member withheld from the caller by `visibleTo` MUST be
> refused; a measure the call did not ask for and the caller may not see MUST be left out of the
> answer. On an entity with a lifecycle status the records counted MUST be those of the `live` stage
> when `scope` is absent, those of the named stage otherwise, and every record for `all`; a call
> that groups by the lifecycle status MUST count the records of every status.

## DSL index

| Construct | What it does |
| --- | --- |
| [`tools[].aggregate`](#aggregate--grouped-numbers) | a tool that answers an entity's records counted, summed and averaged, grouped by the dimensions the call chooses - by period, by a related record or by a value - never answering a group of fewer records than a minimum |
