# A user task for more than one role - `assignee` as a list of candidate groups

- **Status:** released in [1.22](../versions/1.22.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9250
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9254

## The problem

A user task's `assignee` is one role, `personal`, or a relation walk with one `fallback` group. "An
approver decides, and so may an administrator of the module" cannot be said: the narrow role exists
so that a person can hold it and nothing else, and the wide role should not need the narrow one
added to every holder by hand. Today the author either invents a third role and gives it to both
groups' people, or splits one decision into two parallel tasks - and then both must be decided.

## The proposed shape

```yaml
- name: review
  kind: userTask
  args:
    assignee: [approver, moduleAdmin]
    form: ReviewRequest
- name: confirm
  kind: userTask
  args:
    assignee: { path: employee.manager, fallback: [approver, moduleAdmin] }
```

## Expected behaviour

- Each name of the list is a candidate group of the task, resolved to its declared role exactly as a
  single name is. A user holding any of the roles finds the task among the tasks offered to their
  groups and may claim and complete it; a user holding none of them is not offered it.
- The roles a deployment adds to every task's candidates come after the authored names, as for a
  single name.
- A walk's `fallback` takes the same list: when the walk resolves to nobody, every group of the list
  may claim the task.
- The generation-time report of a role-literal `assignee` that no `permissions` entry declares
  covers each name of the list.

## Edge rules

- An empty `assignee` list is an authoring error: nobody could claim the task. An empty `fallback`
  list is a missing fallback, which is already an error.
- Every entry is a role name. `personal` and a relation walk each route the task to one person, so
  neither is one of several candidate groups: either inside a list is an authoring error.
- A single name keeps its meaning; the list is the same rule for several.

## Prior art / workarounds

A third role granted to the people of both roles, or two parallel user tasks. Reference
implementation: https://github.com/eclipse-dirigible/dirigible/pull/9254.

## Specification text

**Anchor:** Processes > Task assignment: the paragraph and Normative block below follow the
paragraph that closes with "a resolver path can never mint a task nobody can see.", before "Who may
take a task is one half of assignment".

A task that more than one role may decide names them as a list: each name is a candidate group of
the task, so a user holding any of the roles may claim it, and nobody needs a third role made for
both groups' people. A walk's `fallback` takes the same list.

```yaml
- { name: review, kind: userTask, args: { assignee: [approver, moduleAdmin], form: ReviewRequest } }
```

> **Normative.**
> An `assignee` - or a walk's `fallback` - MAY be a list of role names. Each name MUST become a
> candidate group of the task, resolved as a single name is, and a user holding any of the roles
> MUST be able to claim and complete the task as a user holding a single-name assignee's role can.
> An empty `assignee` list, and a list entry that is not a role name - `personal`, a relation walk,
> or a blank - MUST be reported as authoring errors. The report of a role-literal `assignee` that
> no `permissions` entry declares MUST cover each name of the list.

## DSL index

| Construct | What it does |
| --- | --- |
| [`assignee: [a, b]`](#task-assignment) | on a user task: several roles may decide it - each name is a candidate group of the task; a walk's `fallback` takes the same list |
