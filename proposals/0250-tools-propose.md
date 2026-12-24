# Tools that change data propose - `create`, `update` and `action` tools

- **Status:** released in [1.21](../versions/1.21.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9353
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9549

## The problem

The tools an application offers to an assistant ([0244](0244-tools.md), [0249](0249-tools-aggregate.md))
only read, and 0244 refuses `action:` outright. An assistant that can find a customer and cannot
correct its address, or can list the open tickets and cannot close one, stops being useful at the
moment its person asks it to do something.

The obvious answer - a tool that writes - is the wrong one. The text an assistant's model reads is
not all written by the person it works for: a record, an e-mail or a document it was asked to
summarise may carry somebody else's instructions, and a model that follows them calls the tool as
readily as when its person asked. A tool call is therefore not evidence that the person wants the
change. Nothing an assistant sends may be what commits it.

What is needed is the middle: the assistant prepares the change, and the person makes it.

## The proposed shape

```yaml
entities:
  - name: Ticket
    fields:
      - { name: id,          type: integer, primaryKey: true, generated: true }
      - { name: subject,     type: string, required: true }
      - { name: note,        type: text }
      - { name: priority,    type: integer }
      - { name: closeReason, type: string, readOnly: true }
    relations:
      - { name: Status, kind: manyToOne, to: TicketStatus, function: EntityStatus, init: 1 }

transitions:
  - name: CloseTicket
    forEntity: Ticket
    from: [1]
    setStatus: 2
    prompt:
      - { field: closeReason, required: true }

tools:
  - name: open_ticket
    description: Proposes a new ticket with its subject, a note and a priority.
    create: Ticket
    fields: [subject, note, priority]
  - name: change_ticket
    description: Proposes another note or priority for a ticket.
    update: Ticket
    fields: [note, priority]
  - name: close_ticket
    description: Proposes to close a ticket, with the reason.
    action: CloseTicket
```

## Expected behaviour

- A call of a `create`, an `update` or an `action` tool changes nothing. The application stores it
  as a **proposal** - the tool and the values the call carried, for the person the assistant works
  for - and answers that a proposal waits, with a reference the person can open.
- The person reviews the proposal in the application: which tool, what it would write field by
  field, and for an `update` what the record holds now. They confirm it or dismiss it. Nobody else
  sees it or decides it.
- Only the confirmation writes, and it writes the way the same change made by hand does: the
  entity's validations and checks, its events, its history, a transition's guards and its `prompt`
  rules all apply, and the permission is the person's at that moment.
- A change made this way keeps its origin: where the application records who changed a record, it
  records the person, and that the change was proposed by an assistant.
- A proposal the person may no longer make is refused when they confirm it - the role was taken
  away, the record moved to another status, a check now fails - with the application's own refusal,
  and nothing is written.
- A proposal that is not confirmed within a period the generator fixes stops waiting and is removed.
- A `create` proposes one new record of the entity with values for the listed `fields`. An `update`
  proposes new values for some of the listed `fields` of one record, named by its key; a field the
  call does not carry keeps its value. An `action` proposes one transition of one record, named by
  its key, with values for the transition's `prompt` fields.
- A tool that proposes is offered to who may make the change by hand - the entity's write
  permission for a `create` and an `update`, the transition's for an `action` - and to nobody else.
- An assistant is told, with the tool's description, that the tool proposes and does not change.

## Edge rules

- `create`, `update` and `action` are three more kinds of tool: a tool declares exactly one of
  `read`, `search`, `aggregate`, `report`, `endpoint`, `create`, `update` and `action`.
- `create` and `update` name an entity the file declares - not one of another model, not an
  extension of one, not an entity whose records the application writes itself. `update` does not
  name an entity whose records never change.
- `fields` is required and not empty on a `create` and an `update`: a tool that proposes names
  every member it may carry a value for. Nothing outside the list is ever written by the tool, and a
  call that carries a value for another member is refused, not trimmed.
- A member listed in `fields` is one a person could enter on the record's form. Not the primary
  key; not a member the application computes, numbers, stamps or writes itself; not a read-only one;
  not the lifecycle status, which a transition moves; not a subset relation; not a member with
  `tools: false`. On an `update`, not a member that is fixed once the record is created.
- `action` names a transition the file declares. An action that opens a page or runs code of the
  application, and a create-from, are not offered as tools.
- One proposal is one record. There is no tool that deletes, none that writes a record together
  with its lines, and none that reads, changes, confirms or withdraws a proposal.
- A proposal is confirmed as it was stored or not at all: neither the assistant nor the person
  edits it. A value the person wants different is a new proposal, or a change made by hand.
- The number of proposals that may wait for one person is bounded, and so is the size of one.
- A warning the application asks a person to confirm before a write is asked of the person at the
  confirmation, as it is on the form.
- A proposal belongs to the assistant's access to the application: when that access ends - for the
  person, or altogether - what it left waiting is removed.

## Prior art / workarounds

A hand-written operation that writes, offered as a tool and trusted to be called only when the
person meant it - or no writing at all. A confirmation asked by the assistant itself ("shall I?") is
not one: the answer travels through the same model that may have been told to say yes. Reference
implementation: https://github.com/eclipse-dirigible/dirigible/pull/9549.

## Specification text

**Anchor:** Scoped surfaces & roles, section *tools — what an application offers to assistants*:
the rows below are added to its key table after `endpoint`, and the `fields` row gains "or, on a
`create` and an `update`, required: the members the tool may carry a value for". The subsection
follows *aggregate — grouped numbers*, and the normative text is appended to the section's normative
block. In the same section the sentences "A tool only reads. An operation that changes data is not
offered by this construct." are removed; "A tool MUST declare exactly one of `read`, `search`,
`aggregate`, `report` and `endpoint`" becomes "... exactly one of `read`, `search`, `aggregate`,
`report`, `endpoint`, `create`, `update` and `action`"; "and a tool declaring `action`, MUST be
rejected at parse time" loses the words "and a tool declaring `action`,"; "`fields` only on a
`read` or a `search`" becomes "`fields` only on a `read`, a `search`, a `create` or an `update`";
and "A generator MUST NOT offer as a tool an operation that changes data." becomes "A generator
MUST NOT offer a tool whose call changes data.".

| Key | Meaning |
| --- | --- |
| `create` | an entity of the file: the tool proposes one new record of it, with values for its `fields` |
| `update` | an entity of the file: the tool proposes new values for some of its `fields` on one record, named by its key |
| `action` | a transition of the file: the tool proposes that transition of one record, named by its key, with values for its `prompt` fields |

#### create, update, action — tools that propose

A tool never changes data. A **`create`**, an **`update`** and an **`action`** tool *propose* a
change: the call is stored as a proposal for the person the assistant works for, and that person
reviews it in the application and confirms or dismisses it there.

```yaml
tools:
  - name: open_ticket
    description: Proposes a new ticket with its subject, a note and a priority.
    create: Ticket
    fields: [subject, note, priority]
  - name: change_ticket
    description: Proposes another note or priority for a ticket.
    update: Ticket
    fields: [note, priority]
  - name: close_ticket
    description: Proposes to close a ticket, with the reason.
    action: CloseTicket
```

`fields` is required on a `create` and an `update` and lists every member the tool may carry a
value for - members a person could enter on the record's form, never the key, the status or a value
the application computes. An `update` changes the listed fields a call carries and leaves the others
as they are. An `action` names a transition, and its `prompt` fields are what the call carries.

Only the person's confirmation writes, and it writes as the same change made by hand: with the
entity's validations, events and history, a transition's guards, and the permission the person holds
at that moment. A proposal they may no longer make is refused then, and one that is not confirmed in
time is removed.

A text an assistant reads may carry instructions that are not its person's. That is why a call
commits nothing, and why the confirmation is the person's own action in the application and not an
answer given to the assistant.

> **Normative.**
> `create` and `update` MUST name an entity the file declares that is not an extension of another
> model's and whose records are not written by the application itself; `update` MUST NOT name an
> entity whose records are immutable. A `create` and an `update` MUST declare `fields`, not empty;
> each entry MUST name, once, a field or a to-one relation of the entity that is not the primary key,
> not computed, numbered, stamped or otherwise written by the application, not read-only, not the
> lifecycle status and not declared `tools: false`, and on an `update` not fixed once the record is
> created. `action` MUST name a transition the file declares; an action that is not a transition and
> a create-from MUST NOT be offered. Each of these violations MUST be rejected at parse time.
>
> A call of a `create`, an `update` or an `action` tool MUST NOT change any record. It MUST be
> stored as a proposal belonging to the person the caller acts for, and MUST be answered with the
> statement that a proposal waits and that nothing was changed. A call MUST be refused, and nothing
> stored, when that person may not make the change by hand at that moment, and when it carries a
> value for a member the tool does not list; a generator MUST NOT drop such a value and store the
> rest. The description an assistant is given of such a tool MUST state that it proposes and does
> not change.
>
> A proposal MUST be shown only to its person, and MUST be confirmed or dismissed only by its
> person, by an action in the application that the caller of the tool cannot make. A generator MUST
> NOT offer a tool that reads, changes, confirms or withdraws a proposal, and MUST NOT accept, as a
> confirmation, anything sent with the credentials an assistant was given to call tools. A proposal
> MUST be confirmed with exactly the values it was stored with, and MUST NOT be confirmed twice.
>
> A confirmed proposal MUST be written as the same change made by the person by hand: every
> validation, check, guard, event and history record of that change MUST apply, and the permission
> MUST be the person's at the confirmation, not at the call. A confirmation the application refuses
> MUST change nothing and MUST answer the application's own refusal. Where the application records
> who changed a record, a confirmed proposal MUST be recorded under its person and MUST be
> distinguishable from a change they entered themselves.
>
> A `create` MUST propose one new record, an `update` values for one record found by its key, an
> `action` one transition of one record found by its key; an `update` MUST leave unchanged every
> listed member the call does not carry. A proposal that is not confirmed within a period the
> generator fixes MUST stop waiting and MUST NOT be confirmable afterwards. The number of proposals
> waiting for one person, and the size of one, MUST be bounded.
>
> A `create` and an `update` tool MUST be offered only to a caller who may write the entity, an
> `action` tool only to one who may run the transition: any other caller MUST NOT be shown the tool
> and MUST be refused when calling it by name.

## DSL index

| Construct | What it does |
| --- | --- |
| [`tools[].create`](#create-update-action--tools-that-propose) | a tool that proposes one new record of an entity with values for the listed fields - stored for the assistant's person, who confirms it in the application before anything is written |
| [`tools[].update`](#create-update-action--tools-that-propose) | a tool that proposes new values for the listed fields of one record - confirmed by the person in the application, written as a change made by hand |
| [`tools[].action`](#create-update-action--tools-that-propose) | a tool that proposes a transition of one record with its prompt values - the person's confirmation runs it, with its guards and their permission at that moment |
