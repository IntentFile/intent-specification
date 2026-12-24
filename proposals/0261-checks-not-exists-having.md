# A status move refused while an aggregate of the matching rows holds - `having:` on `checks: kind: notExists`

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9106
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9674
- **Amends:** [0170](0170-checks-not-exists.md)

## The problem

`checks: kind: notExists` (proposal 0170) refuses a status move while a matching row of another
entity exists. Some master-data moves depend on an AGGREGATE of those rows, not on whether any
exist:

1. A store that still holds stock must not be closed. Every store that ever received goods has
   stock movements, so "no movement exists" refuses every such store forever. The rule is "the
   signed sum of its movement quantities is not zero".
2. A cash desk with a non-zero balance must not be closed.

In both cases the dependent rows live in a model that uses the master's model, so the master's
model cannot use it back. A roll-up into the master needs a field on the master first, so it lands
across two releases and covers only the rows written after it exists.

## The proposed shape

An optional `having` on `notExists`:

```yaml
- name: Store
  checks:
    - { kind: notExists, model: inventory, entity: StockMovement, match: { Store: id },
        having: ["sum(quantity) != 0"], status: CLOSED,
        message: "The store still holds stock - move or adjust it out before closing" }
```

## Expected behaviour

- The rows `match` and `where` select are one group. The move into `status` is refused while at
  least one such row exists and every `having` term holds over them.
- With no matching row, the move is accepted, whatever the terms say.
- `{count}` in the message is still the number of matching rows. `status`, `when`, `model` and a
  model that is not deployed behave as in proposal 0170.
- Without `having`, a `notExists` check behaves exactly as before.

## Edge rules

- A term is `count(*)` or `sum(<property of entity>)`, compared with a number, with `op` one of
  `== != >= <= > <`. `having` is one term or a list of terms, all of which must hold.
- `sum` takes a number property. A sum over rows with no value is zero.
- `avg`, `min`, `max` and `count(<property>)` are not part of this proposal.

## Prior art / workarounds

A roll-up from the dependent rows into a field of the master plus a `forbidWhen` on the master, or a
hand-written action that reads the other model's table by name. Reports already filter groups with
`having` (an aggregate compared with a literal). Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9674.

## Specification text

**Anchor:** Entities & fields > checks - declarative validations > `#### kind: notExists — a
status move refused while a matching row of another entity exists` (proposal 0170).

1. In the key list, after `where`:

> - `having` — optional; a term or a list of terms over an aggregate of the matching rows:
>   `count(*) <op> <number>` or `sum(<property>) <op> <number>`, with `op` one of
>   `== != >= <= > <`. With `having`, the matching rows refuse the move only while every term
>   holds over them - a store with stock on hand:
>   `having: ["sum(quantity) != 0"]`.

2. At the end of the normative block:

> With `having`, the generator MUST refuse the move only when at least one row matches and every
> `having` term holds over all the matching rows, a `sum` of rows with no value being zero; it
> MUST compute the aggregate in the data store, not by reading the rows into the application.
> Each of the following MUST be reported as an authoring error: `having` on a check of another
> kind; an empty `having`; a term that is not `count(*)` or `sum(<property>)` compared with a
> number; and, for a target of the file's own model, a `sum` of a property that the target does
> not declare as a field or that is not a number.

## DSL index

The `checks: kind: notExists` row reads: refuses the move into `status` while a row of another
`entity` matches `match` and `where` - with `having`, while an aggregate of those rows (`count(*)`,
`sum(<property>)`) satisfies every term; `{count}` in `message` is the number of such rows.
