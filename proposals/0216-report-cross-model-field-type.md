# A report field of another model keeps its owner's type

- **Status:** released in [1.22](../versions/1.22.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9076
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9237

## The problem

A report reaches a field one to-one relation hop away, and the relation may be cross-model: the
allocations of a payment are read by the payment's date, and the payment is owned by the model the
allocation's model `uses:`. The field is then declared in no entity of the report's own model, and
the specification does not say where its type comes from. It says only that "the target field
already types the parameter".

An implementation that cannot see the field typed it as text. A parameter over another model's date
was then a text input compared with a date column, its relative `initial` was never resolved to a
day, and the report failed on every read - after a generation that reported no problem.

## The proposed shape

Nothing new is written. The existing shape gets a defined meaning:

```yaml
name: sales-invoices
uses:
  - { model: customer-payments }
entities:
  - name: Allocation
    fields:
      - { name: id,     type: integer, primaryKey: true, generated: true }
      - { name: amount, type: decimal }
    relations:
      - { name: CustomerPayment, kind: manyToOne, to: CustomerPayment, model: customer-payments }
reports:
  - name: PaymentAllocations
    source: Allocation
    dimensions: [CustomerPayment.reference]
    measures: ["sum(amount)"]
    parameters:
      - { name: fromDate, target: CustomerPayment.date, op: ge, initial: CURRENT_DATE-P29D }
      - { name: toDate,   target: CustomerPayment.date, op: le, initial: CURRENT_DATE }
```

## Expected behaviour

- A report field named through a cross-model relation has the type its owner model declares for
  it. `fromDate` and `toDate` above are date inputs, compared as dates, and their relative initials
  are resolved to a day at each read - exactly as for a date of the report's own model.
- The same holds wherever a report names such a field: a dimension is shown, and a `min` / `max`
  measure is typed, as the owner's field is.
- The rules a parameter's target type decides hold through the hop: `like` is refused against a
  field that is not textual, a relative `initial` against one that is no date, a bound with neither
  an `initial` nor a neutral value is refused, and a field whose type a parameter cannot bind is
  refused.

## Edge rules

- A field the owner model does not declare is refused when the model is generated, naming the
  report, the path and the owner model. It is not left to fail at read.
- A parameter whose target type cannot be learned from the owner model is refused the same way. An
  implementation never substitutes a type of its own choosing.
- These refusals may come later than the ones about the report's own model: they need the owner
  model, which is read when the model is generated.
- A shorthand that stands for a pair of date parameters over one target follows the same rules: its
  target through a cross-model relation is a date or timestamp of the owner model, or the report is
  refused.

## Prior art / workarounds

Windowing the report on a date of its own model - which is not the date the reader asked for.
Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9237.

## Specification text

**Anchor:** Reports > parameters — user-set inputs: the paragraph and the Normative block below
follow the section's existing Normative block, before *aging — open documents by days past due*.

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

## DSL index

No new construct: the `reports[].parameters[].target` row is unchanged.
