# A schedule's tick can be bounded - `batch:` on a `schedules` entry

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9327
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/issues/9327

## The problem

A schedule that combines `generate` and `notify` (with `attach: print`) handles every row its `where`
selects in one tick: per row a natural-key lookup, the generation, a rendered document and a message,
on one scheduler thread, for every tenant. A weekly dunning run over two thousand overdue invoices in
each of five tenants is ten thousand renders and messages in one tick. It holds a scheduler thread and
the mail connection for the whole length, and a failure in the middle leaves the rest to the next
week. The format has no way to say how many rows one tick may take, so the length of a tick grows
with the data.

## The proposed shape

```yaml
schedules:
  - name: overdue-reminders
    cron: "0 0 8 ? * MON"
    entity: Invoice
    batch: 200
    where:
      - { field: dueDate, op: lt, value: CURRENT_DATE }
    generate:
      to: Reminder
      unique: [Invoice, Level]
      map: { Invoice: id }
    notify: { to: "{customer.email}", subject: "Reminder for invoice {number}", attach: print }
```

## Expected behaviour

- A tick handles at most `batch` rows, in ascending order of the source's key.
- A tick that handled a full batch is continued, about a minute later, in the same tenant, by a tick
  that selects after the last key handled; the pass ends when a tick selects fewer rows than `batch`.
- The cron tick always begins a new pass at the first key.
- A tick and its continuation never overlap in one tenant.

## Edge rules

- `batch` below 1 is refused when the intent is read; so is `batch` with a `delegate`.
- The position of a pass is kept durably, per schedule and tenant: a restart resumes the pass after
  the last key handled, and every instance continues the same pass. A tick interrupted inside a batch
  handles that batch again, and the `cron` tick starts a new pass at the first key - which is why
  `generate.unique:` is the natural companion: a row met again is a no-op.
- A schedule without `batch` generates exactly as before.

## Prior art / workarounds

A hand-written `delegate` that pages itself, which gives up the declared `notify`, `generate`,
`escalate` and print the schedule exists to carry. The alternative shape - handing each selected row to
its own asynchronous step - was not taken: it needs a queue the format does not otherwise have.

## Specification text

**Anchor:** Declarative glue > schedules. A new subsection after the first `schedules` example, before
"The natural key - `generate.unique`".

#### Bounding a tick - `batch`

A schedule's tick handles every row its `where` selects. When that selection grows with the data - a
dunning run, recurring documents, a reminder per open document - one tick grows with it, and holds
the scheduler for its whole length. `batch:` bounds the tick:

```yaml
schedules:
  - name: overdue-reminders
    cron: "0 0 8 ? * MON"
    entity: Invoice
    batch: 200                       # at most 200 rows a tick
    where:
      - { field: dueDate, op: lt, value: CURRENT_DATE }
    generate:
      to: Reminder
      unique: [Invoice, Level]       # a row met again is a no-op
      map: { Invoice: id }
    notify: { to: "{customer.email}", subject: "Reminder for invoice {number}", attach: print }
```

A tick handles at most `batch` rows of the selection, in ascending order of the source's key. A tick
that handled a full batch is followed, about a minute later and in the same tenant, by a tick that
handles the next batch after the last key the previous one handled, and so on until a tick selects
fewer rows than `batch`. The rows a pass has handled are still selected (an overdue invoice is still
overdue), which is why a following tick continues after a key rather than selecting the first batch
again. A tick started by the schedule's `cron` always begins a new pass at the first key, so a schedule
that declares `batch:` SHOULD declare a `generate.unique:` key, which makes a row met again a no-op.

> **Normative.**
> `batch` MUST be a positive integer and MUST be refused on a schedule with a `delegate`, which owns
> its own iteration. A conforming generator MUST handle at most `batch` rows in one tick, selected in
> ascending order of the source's key, and MUST continue an unfinished pass with following ticks that
> select after the last key handled, until a tick selects fewer than `batch` rows; a tick of one
> tenant MUST NOT overlap another tick of the same schedule in that tenant. It MUST keep the position
> of a pass durably, per schedule and tenant, so that a restart resumes the pass after the last key
> handled and every instance of the application continues the same pass; two instances MUST NOT
> handle the same batch of one pass. A schedule without `batch` MUST behave as before.

**DSL index:** `schedules[].batch` - bound one tick to a number of rows, continued by following ticks.
