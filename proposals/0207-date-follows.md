# A date that follows another date plus a number of days, until the user edits it

- **Status:** released in [1.21](../versions/1.21.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9210
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9228

## The problem

A draft invoice has a date, a customer and a due date, and the customer carries the number of days
it is given to pay. The person entering the invoice expects the due date to be the date plus those
days as soon as either is known, before the save - and expects to be able to overrule it, because a
particular invoice may be agreed on other terms. Nothing says that today:

- `dependsOn` with `valueFrom` copies a value from the picked record. It cannot add days to a date.
- A calculated expression yields a number, and a field calculated on update is read-only: the due
  date would follow the date, and nobody could set it.
- A calculated action on create fills the due date once, on the server. The form shows nothing
  before the save, and a later change of the date on the draft leaves the due date where it was.

The same shape recurs wherever a document carries a term: a proforma's validity, an order's
promised delivery, a reminder's next date.

## The proposed shape

One key on a `date` field, `follows:`, holding one function over two operands:

```yaml
entities:
  - name: Customer
    fields:
      - { name: dueDays, type: integer }
  - name: Invoice
    fields:
      - { name: date, type: date }
      - { name: due,  type: date, follows: "addDays(date, Customer.dueDays)" }
    relations:
      - { name: Customer, kind: manyToOne, to: Customer }
  - name: Reminder
    fields:
      - { name: sentOn,    type: date }
      - { name: graceDays, type: integer }
      - { name: nextOn,    type: date, follows: "addDays(sentOn, graceDays)" }
```

The first operand is a date field of the same entity. The second is the days: an integer field of
the entity, or `<to-one relation>.<integer field>` - an integer field of the record one of the
entity's to-one relations points at. Names are written as declared.

## Expected behaviour

- **The form shows the followed date before the save.** In a form that edits the record, changing
  the date, or picking another record in the relation the days are read through, recomputes the
  field.
- **A date the user sets stays.** The field is recomputed only while it is empty or still holds the
  date the form computed. Once it holds any other date, a change of an input no longer moves it.
  Emptying the field makes it follow again from the next change of an input.
- **A stored record is told apart by the date it holds.** A form opened on a stored record treats a
  date equal to the computed one as followed, and any other date as the user's own.
- **A write fills the field only when it arrives empty.** A create that leaves the field out stores
  the computed date; a create or an update that sends a date stores that date, whatever the
  expression gives.
- **An update that leaves the field out keeps the stored date.** A caller sends the fields it
  edits, so an absent date is not a request to recompute a date a person may have set; the computed
  date is stored only when the record holds none.
- **A missing input leaves the field as it is.** No date, no record in the relation, or no days on
  it: the form does not touch the field and a write stores what it was sent.

## Edge rules

- `follows:` is valid on a `date` field only, and only as `addDays(<date field>, <days>)`. Any other
  expression is an authoring error.
- The date operand must be another `date` field of the same entity. The days operand must be an
  integer field, of the entity or one to-one relation away; a longer path is an authoring error. A
  days field on a relation to another model is taken on trust where its type is not known.
- A following field is one the user may set, so `follows:` is an authoring error on the primary
  key, on a generated field, and beside `readOnly`, `aggregate`, a `calculated*` key, `dependsOn`,
  `defaultValue`, `stampOn` and `fixedAfterCreate`.
- Days may be negative. The result is a calendar date; no time zone takes part.
- A system write of selected columns does not apply the expression.
- A form that does not preview the field is still correct: the write fills an empty field.

## Prior art / workarounds

A calculated action on create, hand-written per entity, with the consequences listed above; or the
due date left to the user entirely. Extending calculated expressions to dates was considered: an
expression is evaluated on every write and owns its field, which is exactly what a term a person
may overrule must not be. Extending `dependsOn` was considered too: it reacts to one relation and
copies, while this field reacts to a date as well and computes.

## Specification text

**Anchor:** Entities & fields > Calculated fields - a new subsection after the section's last
normative block, before *Document numbering*; and a row in the *fields* attribute table after
`roundTo`.

The row:

| Attribute | Meaning |
| --- | --- |
| `follows` | a date that follows another date plus a number of days until the user sets it: `addDays(<date field>, <days>)` |

The subsection:

#### follows — a date that follows another date

A term is a default a person may overrule: an invoice is due the customer's days after its date
unless this invoice was agreed otherwise. `follows:` on a `date` field states the default as one
function, `addDays(<date field>, <days>)` - the date a field of the same entity, the days an integer
field of the entity or of the record one of its to-one relations points at:

```yaml
- { name: due, type: date, follows: "addDays(date, Customer.dueDays)" }
```

The form shows the followed date as soon as its inputs are known and keeps it in step with them; a
date the user enters is theirs and is left alone. A write completes a record that carries no date
and never replaces one.

> **Normative.**
> A conforming generator MUST accept `follows:` only on a `date` field, and only as
> `addDays(<date field>, <days>)`, where the first operand is another `date` field of the same
> entity and the second is an integer field of the entity or `<to-one relation>.<integer field>`.
> It MUST report as an authoring error any other expression, an operand of another type, and
> `follows:` on the primary key, on a generated field, or beside `readOnly`, `aggregate`, a
> calculated expression or action, `dependsOn`, `defaultValue`, `stampOn` or `fixedAfterCreate`.
> A write MUST store the first operand's date plus the days in the field when the field arrives
> empty and both inputs have a value, on a create and on an update of a record that holds no date
> for it; it MUST NOT replace a date the caller sent, and an update that leaves the field out MUST
> keep the stored date. When an input has no value the field MUST be left as it is. The checks of
> the write MUST read the completed record. A generated form that edits the field MUST recompute it
> when an input changes while the field is empty or holds the date the form last computed, and MUST
> NOT change it once it holds another date; opened on a stored record, it MUST treat a date equal to
> the computed one as followed. A model that declares no `follows` MUST generate as it did before.

## DSL index

| Construct | What it does |
| --- | --- |
| [`fields`](#fields) `follows` | a date that follows another date plus days until the user sets it |
