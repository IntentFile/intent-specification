# An endpoint tool names the roles that may call it

- **Status:** draft
- **Issue:** https://github.com/IntentFile/intent-specification/issues/383
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/issues/9805
- **Builds on:** [0244 - tools](0244-tools.md)

## The problem

A tool is governed by the permission of what it reads: a person who may read the entity or the
report is offered the tool. A tool answered by an `endpoint` reads nothing the file declares, so the
file cannot say who may call it. Its hand-written code decides that alone, and the code a generator
creates for a new endpoint tool restricts nobody: a freshly declared endpoint tool is offered to, and
answers, every person who can reach the application, and nothing in the file or in the result of the
generation says so.

`top_customers`, hand-written because it ranks across several entities, is meant for the sales
staff. Until someone writes that into the code by hand, the assistant of a warehouse clerk is offered
it and answered by it.

## The proposed shape

```yaml
permissions:
  - { role: Sales, can: [Customer:read] }

tools:
  - name: top_customers
    description: The customers worth a call this week.
    endpoint: custom.tools.TopCustomers
    roles: [Sales]
```

## Expected behaviour

- `roles` on an endpoint tool lists the roles one of which a caller holds.
- The code a generator creates for the tool admits exactly those roles: a person holding one is
  offered the tool and answered by it, anybody else is neither offered it nor answered by it.
- The code is never rewritten once it exists. The generation reports a tool whose code admits other
  roles than the file declares, or none, as it reports a differing name or description.
- The generation reports an endpoint tool that no role restricts - none in the file, none in its
  code - and still generates.

## Edge rules

- Each role is one the file declares in `permissions`; an undeclared, blank or repeated role is
  rejected.
- An empty `roles` is rejected: a list of nobody is not a way to say "everybody".
- `roles` on a tool of any other kind is rejected: those are governed by the permission of what they
  read or write.
- An endpoint tool without `roles` whose code restricts it on its own is not reported: the file
  declares nothing the code could differ from.
- Roles the code does not state as plain values cannot be compared and are not reported.
- Without `roles`, the code a generator creates is what it was before this proposal.

## Prior art / workarounds

The author of the hand-written code restricts it there, by hand, after the first generation. The
file does not show it, and nothing reports a tool that was left open.

## Specification text

**Anchor:** Scoped surfaces & roles > *tools — what an application offers to assistants*.

1. In the example, the `top_customers` tool gains a last line:

```yaml
  - name: top_customers
    description: The customers worth a call this week.
    endpoint: custom.tools.TopCustomers
    roles: [Sales]
```

2. In the table of keys, after the row of `fields`:

| Key | Meaning |
| --- | --- |
| `roles` | on an `endpoint` - the roles one of which a caller holds, each declared in `permissions`; absent, the hand-written code alone decides who may call the tool |

3. After the paragraph that begins "A tool answered by an `endpoint` is offered as its hand-written
code declares it.":

An endpoint tool reads nothing the file declares, so it takes no permission from what it reads: it
names its own with `roles`, the roles one of which a caller holds. The code a generator creates
admits exactly those roles. Like the name and the description, who the code admits is the code's
from then on: when it admits other roles than the file declares, or none, the generation reports it
and leaves the code as it is. An endpoint tool that no role restricts, in the file or in its code,
is offered to every person who can reach the application, and the generation reports that too.

4. At the end of the first normative paragraph, after "Each of these violations MUST be rejected at
parse time.", as a paragraph of its own:

> `roles` MUST appear only on a tool answered by an `endpoint`, MUST list at least one role, and
> each entry MUST name, once, a role the file declares in `permissions`; each violation MUST be
> rejected at parse time. The code a generator creates for an endpoint tool that declares `roles`
> MUST offer the tool to, and answer, only a person holding one of them. For code that exists, a
> generator MUST report a tool whose code admits other roles than its `roles`, or none, and MUST
> NOT change the code. A generator MUST report an endpoint tool that declares no `roles` and whose
> code restricts it to no role, and MUST still generate the application.

## DSL index

| Construct | What it does |
| --- | --- |
| [`tools[].roles`](roles-and-tools.md#tools--what-an-application-offers-to-assistants) | on a tool answered by an `endpoint` - the roles one of which a caller holds; the generated code admits exactly those, and a generation reports code that admits others and a tool no role restricts |
