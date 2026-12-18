# A warning a create-from asks before it runs

- **Status:** released in [1.20](../versions/1.20.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9050
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9070

## The problem

A rule about the moment a create-from runs can only refuse. "Generate invoice" on a project month
whose period has not ended is legitimate - the company decides when it invoices - but the person
should be told first and confirm. The only declaration available is a check gated on the status the
create-from moves its source to, and a gated check refuses:

```yaml
- { kind: compare, field: periodEnd, op: lt, value: CURRENT_DATE, status: INVOICED,
    message: "This month has not ended yet" }
```

`severity: warn` is rejected together with a `status:` gate, because a gated check is evaluated at a
status move, where in general nobody can answer a question. A create-from invoked from its button is
the exception: a person invokes it, and it is that invocation that moves the source into the status.
An ungated warning does not help either - it is asked when the source is saved, not when the
create-from runs.

## The proposed shape

No new key. `severity: warn` is accepted together with a `status:` gate when the gate is the status
a create-from writes on its source:

```yaml
entities:
  - name: ProjectMonth
    checks:
      - { kind: compare, field: periodEnd, op: lt, value: CURRENT_DATE, status: INVOICED, severity: warn,
          message: "This month has not ended yet - invoice it anyway?" }

generates:
  - name: generate-invoice
    from: ProjectMonth
    to: Invoice
    forEntity: ProjectMonth
    sourceStatus: INVOICED
    map: { Month: id }
```

## Expected behaviour

- An invocation of the create-from on a source that raises such a warning is answered with the list
  of warnings - a stable code and the authored message each - and creates nothing: no target, no
  status move of the source, no document number drawn.
- The same invocation confirming those warnings runs as an unwarned one does.
- The create-from's button puts the warnings to the person as a save does, and repeats the
  invocation on confirmation.
- A source that raises none is never asked.
- The refusals of the create-from (`fromStatus`, `when`, a required `prompt` input) are decided
  first: an invocation that would be refused is not asked.
- A gated check that does not declare `severity: warn` refuses the move as before, confirmed or not.

## Edge rules

- The kinds that may be gated warnings are `compare` (against a literal or another field of the same
  record), `requiredWhen` and `forbidWhen`. `exactlyOne` and `agree` take no gate; `duplicate` with a
  gate is a refusal ([0168](0168-duplicate-refused-at-a-status-gate.md)); `itemsCompare` takes no gate.
- A gated warning whose `status` is not the `sourceStatus` of a create-from of the same model, from
  the entity the check is declared on, that contributes a button, is an authoring error - nothing
  would ever ask it.
- The warning is asked on that invocation only. It is not asked when the source is saved (the rule
  is about the move, not the draft), and a transition, a process step or an event-driven create-from
  that writes the same status asks nobody and is not stopped.
- The warnings are evaluated on the source as it stands when the create-from runs, before the status
  move.
- An implementation MAY leave a create-from whose source is owned by another model unasked.

## Prior art / workarounds

A refusing gated check, which forbids what is legitimate; or an ungated warning on the source, which
asks at the wrong moment - on every save of the month, and not when the invoice is generated.

## Specification text

**Anchor:** Checks > Warn and confirm (`severity: warn`, `duplicate`, `itemsCompare`), a new
paragraph, example and normative block appended after the normative block on the gated `duplicate`.

A warning may be gated on the status a create-from moves its source to. It is then asked of the
person who invokes that create-from, before anything is created:

```yaml
entities:
  - name: ProjectMonth
    checks:
      - { kind: compare, field: periodEnd, op: lt, value: CURRENT_DATE, status: INVOICED, severity: warn,
          message: "This month has not ended yet - invoice it anyway?" }

generates:
  - name: generate-invoice
    from: ProjectMonth
    to: Invoice
    forEntity: ProjectMonth
    sourceStatus: INVOICED      # the gate of the warning above
    map: { Month: id }
```

> **Normative.**
> `severity: warn` MUST be accepted together with a `status:` gate on `compare`, `requiredWhen` and
> `forbidWhen` when the gate is the `sourceStatus` of a create-from of the same model whose `from` is
> the entity declaring the check and which contributes a button, and MUST be rejected with every
> other gate. A conforming generator MUST evaluate such warnings on the source record when that
> create-from is invoked by a user, after the invocation's refusals and before anything is created,
> MUST answer an invocation that raises one or more unconfirmed warnings with the full list - a
> stable code and the authored message each - creating nothing, moving no status and drawing no
> document number, and MUST run the same invocation when the caller confirms those warnings. A gated
> warning MUST NOT be asked on a save of the record, and MUST NOT stop a status move made by anything
> other than that invocation. A gated check that does not declare `severity: warn` remains a refusal.

## DSL index

| Key | Where | Meaning |
| --- | --- | --- |
| [`severity: warn` + `status`](#warn-and-confirm--severity-warn-duplicate-itemscompare) | `entities[].checks[]` | a warning asked of the person invoking the create-from whose `sourceStatus` is that status, before it creates anything |
