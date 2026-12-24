# A check still judges the value a request sends for a field a calculated action derives

- **Status:** released in [1.21](../versions/1.21.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9079
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9226

## The problem

The checks of a write are evaluated against the record with its calculated actions applied, so a
check over a derived field reads what the write will store. That is right for a request that leaves
the field out. It has a second effect where the action derives the field whatever the request
carries:

```yaml
entities:
  - name: ProjectTimesheet
    imports: |
      import example.timesheets.CustomerFromProject;
    relations:
      - { name: Project,  kind: manyToOne, to: Project, required: true }
      - { name: Customer, kind: manyToOne, to: Customer,
          calculatedActionOnCreate: CustomerFromProject, calculatedActionOnUpdate: CustomerFromProject }
    checks:
      - { kind: agree, relations: [Project, Customer], onProperty: Customer,
          message: "The customer must be the customer of the project" }
```

A create that sends project A with the customer of project B is stored with A's customer and
answered as a success. The check that exists to refuse exactly that request never reads the value
it sent: the action replaced it first. The same holds for a bound on a derived rate - a rate of
150 sent for a field an action reads off a tax rate is stored as the derived rate, and the
`compare` that caps it at 100 says nothing.

The stored record is consistent. What is lost is the refusal: an interface is not told that its
value was not taken, and a person sees the field they picked change after the save, without a
message.

## The proposed shape

No new key. A check is evaluated a second time when the request carries a value of its own for a
field a calculated action derives, against the record with that value in place.

## Expected behaviour

- **A value the request sends for an action-derived field, and that a check refuses, refuses the
  write**, with the check's own message, as it would for a field no action derives. Nothing is
  stored.
- **A request that leaves the field out is judged as before**: the checks read the derived value,
  and the record is stored with it.
- **A request that sends the value the action derives is judged once**: there is nothing else to
  judge.
- **An update that sends the stored value back is judged on the derived value alone.** A form
  sends the whole record, so the value of the previous save says nothing about what was asked for:
  moving the timesheet to project B while the payload still carries A's customer stores B's
  customer.
- **A value no check refuses is replaced by the derived one**, as before. The model that wants a
  refusal there declares the check.

## Edge rules

- A value is the request's own on a create when it is present and is not the derived value; on an
  update when it is present and is neither the derived value nor the stored one.
- Numbers are compared by amount: `20` and `20.00` are the same rate.
- A `readOnly` field is never the request's to send; its value in a payload is not judged.
- Only the checks that refuse are evaluated a second time. A check that asks for confirmation
  (`severity: warn`) reads the record as it will be stored, once.
- The second evaluation reads the record as it will be stored in every other field; a calculated
  expression that reads the action-derived field is not recomputed from the sent value.
- The calculated actions are not invoked again for the second evaluation.

## Prior art / workarounds

Writing the refusal into the action, which makes a computation refuse a write and puts the message
outside the model's catalog. Removing the check and accepting the silent replacement. Letting the
request's value win in the candidate record whenever it is present was the alternative considered:
it judges a stale value on every update a form makes after the field's source changed, and takes
back the rule that a check reads what the write will store.

## Specification text

**Anchor:** Fields > Calculated fields, after the normative block that follows "A calculated action
is part of the record a write would store".

An action that derives a field whatever the request carries does not hide the request's value from
the checks. A value the request sends for such a field is judged as well, in the record it was sent
for, so a check on the field refuses a wrong value instead of the action replacing it unseen.

> **Normative.**
> When a request carries a value of its own for a field a calculated action derives, a conforming
> generator MUST also evaluate the refusing checks of the entity against the record as it will be
> stored with that value in place, and MUST refuse the write when one of them fails. On a create a
> value is the request's own when it is present and differs from the derived value; on an update
> when it is present and differs from both the derived value and the stored one. Numeric values
> MUST be compared by amount. A `readOnly` field's value in a request is never the request's own.
> A value no check refuses MUST be replaced by the derived value, and the calculated actions MUST
> NOT be invoked again for this evaluation.

## DSL index

No new construct. The row of `calculatedActionOnCreate` / `calculatedActionOnUpdate` is unchanged.
