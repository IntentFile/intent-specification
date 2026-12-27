# A parallel join is reached once per branch

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9882
- **Implementation:** pending
- **Builds on:** `kind: parallel` (branch chains, the `join` literal)

## The problem

A branch of a `parallel` step can reach its join along several ways: a decision that rejoins from both arms
(`else: join`, the form the specification itself shows), an `expire`, `endOn` or `onError` route, a nested
decision. Only one of those ways is ever taken, because the branch carries one token. A generator that connects
every way straight to the join gives the join more incoming flows than the fork has branches, and a join that waits
for all of its incoming flows waits for ever: every branch has finished and the fork's `next` never runs.

A `timeout` adds the opposite case. It leaves its task waiting, so its `then` chain is a second token in the branch.
If that chain counts as the branch's arrival, the join can pass before the task is done.

## The proposed shape

No new syntax. The example of the specification stays valid as written:

```yaml
  - { name: commercial, kind: parallel, args: { branches: [pricing, legal] } }
  - { name: pricing,    kind: decision, args: { if: "amount > 1000", then: escalate, else: join } }
  - { name: escalate,   kind: userTask, args: { assignee: manager, form: ReviewOrder } }
  - { name: legal,      kind: userTask, args: { assignee: legal,   form: ReviewOrder } }
```

## Expected behaviour

- Each branch arrives at its join exactly once, whichever of its ways the token takes. The join passes once every
  branch has arrived, and the fork's `next` runs.
- The `then` chain of a `timeout` inside a branch runs beside the task. Where it reaches the join it ends, without
  counting as the branch's arrival; the task's own completion is that arrival.

## Edge rules

- A nested fork arrives at its enclosing join once, as one branch of it.
- A timeout chain that routes back into a step its branch reaches anyway is invalid: that step would run twice, and
  the join would receive one arrival too many.
- A timeout chain that waits for a person keeps the process open until that task is done, even after the rest of the
  flow has ended.

## Alternatives

Refusing a decision with two ways into the join. It forbids the form the specification recommends for a decision
that rejoins from both arms.

## Prior art / workarounds

Routing both arms of the decision to one extra step that then joins. It works, but adds a step with no business
meaning only to satisfy the generator.

## Specification text

**Anchor:** Processes > steps > `parallel`, the paragraph on branch terminals and the `join` literal, and the rules
paragraph after it.

A branch arrives at its join once, whichever of its ways the token takes: a decision that rejoins from both arms, an
`expire`, `endOn` or `onError` route and a nested decision all count as that one arrival. The `then` chain of a
`timeout` inside a branch runs beside its task; where it reaches the join it ends, without counting as the branch's
arrival. Such a chain never routes back into a step its branch reaches anyway, which would run that step twice.

> **Normative.**
> A conforming generator MUST make a join pass exactly when every branch of its fork has arrived once, whichever of
> its routes each branch took. The `then` chain of a `timeout` inside a branch MUST NOT count as that branch's
> arrival. A file whose timeout chain inside a branch routes to a step reachable from the branch without the timeout
> MUST be rejected.

## DSL index

| Construct | Where | Since |
| --- | --- | --- |
| `parallel` - one arrival per branch | Processes > steps > `parallel` | proposal 0286 |
