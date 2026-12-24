# A schedule that runs a delegate - `schedules[].delegate`, and a cron read from configuration

- **Status:** released in [1.22](../versions/1.22.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9253
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9259

## The problem

A schedule does one of two things per matching row: `notify` or `generate`. Work that has to run on a
clock but is neither - a sweep that reads another system and writes what it found, a poll - is a
scheduled job written by hand. Its cron is in code or in a setting, not in the model: the reader of the
intent, and the documentation generated from it, do not know the job exists, and the row selection
the schedule already offers (`where`, relative moments) is rewritten by hand inside it.

How often such a job runs also differs per deployment - every five minutes in production, hourly on a
test system - and a cron written into the model fixes one value for all of them.

## The proposed shape

```yaml
schedules:
  - name: reviewStateSweep
    cron: "@config:REVIEW_SWEEP_CRON"            # read from the deployment's configuration
    entity: PurchaseRequest
    where:
      - { field: status, op: eq, value: WAITING }
    delegate: custom.requests.ReviewStateSweep   # called once per matching row

  - name: exchangeRatePoll
    cron: "0 0 6 * * ?"
    delegate: custom.rates.ExchangeRatePoll      # no entity: called once per firing
```

## Expected behaviour

- `delegate:` names a hand-written handler by its fully qualified name - the same kind of handler a
  service task's `delegate:` names.
- With `entity:` the schedule selects its rows exactly as a `notify` / `generate` schedule does
  (`where`, relative moments, a cross-model source through `model:`), and hands every selected row to
  the handler, one call per row.
- Without `entity:` the handler is called once per firing, with nothing selected.
- A row the handler fails on is logged with the row's key and counted; the rows after it are still
  handed over, and the tick reports how many were handled and how many failed.
- The handler owns its writes: the tick opens no unit of work around a call.
- `cron:` may be `@config:KEY` on every schedule - `notify`, `generate` or `delegate` - naming the
  configuration key the expression is read from when the job is registered.
- A model without `delegate:` and without `@config:` crons generates exactly as before.

## Edge rules

- A `delegate` that is not a qualified name is an authoring error.
- `delegate` is the schedule's whole action: combined with `notify`, `generate` or `escalate` it is an
  authoring error - the other action takes a schedule of its own.
- `where:` without `entity:` is an authoring error: there are no rows for the conditions to select.
- `@config:` with an empty key is an authoring error.
- A configured cron is the deployment's: it is neither translated nor validated at generation. An
  unset key leaves the job unscheduled, and that MUST be reported naming the key.

## Prior art / workarounds

- A scheduled job written by hand, its cron in code, its row query rewritten in code.
- A `generate` schedule whose target's create-time logic does the work - a record written only to
  trigger code.

Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9259.

## Specification text

**Anchor:** Declarative glue > schedules - a new subsection following *Relative moments - a `where`
value offset from now*

#### delegate - a clock for hand-written code

Some work on a clock is neither a message nor a record: a sweep that reads another system and writes
what it found, a poll. The schedule still declares the clock - and, when the work is per record, which
records - and hands the work to a hand-written handler named by `delegate`, the same kind of handler a
[service task's `delegate`](#service-tasks) names:

```yaml
schedules:
  - name: reviewStateSweep
    cron: "0 */5 * * * ?"
    entity: PurchaseRequest
    where:
      - { field: status, op: eq, value: WAITING }
    delegate: custom.requests.ReviewStateSweep     # called once per matching row

  - name: exchangeRatePoll
    cron: "0 0 6 * * ?"
    delegate: custom.rates.ExchangeRatePoll        # no entity: called once per firing
```

With an `entity` the handler is called once for every row the schedule selects - by the same `where`
conditions and moments, and through the same `model:` alias for a cross-model source, as a `notify` or
`generate` schedule. Without an `entity` it is called once per firing.

The cron of any schedule may name the configuration key it is read from instead, as a notify
recipient may:

```yaml
schedules:
  - name: reviewStateSweep
    cron: "@config:REVIEW_SWEEP_CRON"
    entity: PurchaseRequest
    delegate: custom.requests.ReviewStateSweep
```

> **Normative.** A `delegate` MUST be a qualified name, and it MUST be the schedule's only action: a
> conforming generator MUST reject it combined with `notify`, `generate` or `escalate`, and MUST reject
> `where` on a schedule without `entity`. With an `entity`, the generated job MUST hand each selected
> row to the handler in its own attempt: a row the handler fails on MUST be logged with the row's key
> and counted, and MUST NOT stop the rows after it; the tick MUST report the rows handled and the rows
> that failed. Without an `entity`, the handler MUST be called exactly once per firing. The job MUST
> NOT open a unit of work around a call - the handler decides what commits together. A generator that
> scaffolds a missing handler MUST write it at most once and never overwrite it.
>
> A `cron` beginning with `@config:` names a configuration key, which MUST be read when the job is
> registered, and MUST be used as the deployment wrote it - neither translated nor validated at
> generation. An empty key MUST be rejected at generation; a key that is unset when the job is
> registered MUST leave the job unscheduled and MUST be reported naming the key.

## DSL index

| Construct | What it does |
| --- | --- |
| [`schedules[].delegate`](#delegate--a-clock-for-hand-written-code) | hand the work of a tick to a hand-written handler named by its qualified name - once per row the schedule selects, or once per firing when it names no `entity`; the schedule's only action |
| [`schedules[].cron: "@config:KEY"`](#delegate--a-clock-for-hand-written-code) | read a schedule's cron from the deployment's configuration when the job is registered; an unset key leaves the job unscheduled and is reported |
