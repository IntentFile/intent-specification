# What an application offers to assistants - `tools:`

- **Status:** released in [1.20](../versions/1.20.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9351
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9493

## The problem

An AI assistant that works on a person's behalf reaches an application through tools: named
operations, each with a description the assistant's model reads to decide when to call it. Nothing
in the format says which tools a generated application offers. The two answers available without it
are both wrong: offering nothing, so every application needs hand-written integration code before
an assistant can look a customer up, or offering the whole generated API, so the model is handed
dozens of record-shaped operations nobody designed for it and every field of every entity leaves the
application through them - a tax number as readily as a name.

What an application offers to an assistant is a design decision of the same kind as its forms and
its reports: a short list of things worth asking, each described for its reader, with the personal
data kept out.

## The proposed shape

```yaml
entities:
  - name: Customer
    fields:
      - { name: id,        type: integer, primaryKey: true, generated: true }
      - { name: name,      type: string, required: true }
      - { name: city,      type: string }
      - { name: taxNumber, type: string, tools: false }    # never leaves through a tool
    relations:
      - { name: country, kind: manyToOne, to: Country }

reports:
  - { name: CustomersByCity, source: Customer, dimensions: [city], measures: ["count(*)"] }

tools:
  - name: customer
    description: Reads one customer by its id.
    read: Customer
  - name: find_customers
    description: Finds customers by their city, their country or a part of their name.
    search: Customer
    by: [city, country]
    text: [name]
    fields: [name, city, country]
  - name: customers_by_city
    description: How many customers each city has.
    report: CustomersByCity
  - name: top_customers
    description: The customers worth a call this week.
    endpoint: custom.tools.TopCustomers
```

## Expected behaviour

- The application offers exactly the declared tools to an assistant, each under its `name` and with
  its `description`. A file without `tools:` offers none, and is generated as before.
- `read` answers one record of the entity, found by its key. `search` answers a page of the
  entity's records: every `by` member is an optional argument that keeps the records holding exactly
  that value, a `query` argument keeps the records one of whose `text` members contains it whatever
  its letter case, and the arguments given together all apply. `report` answers the rows of the
  report, its parameters as arguments. `endpoint` is answered by hand-written code the file names.
- A `read` or a `search` answers the members `fields` lists, or every field and to-one relation of
  the entity that is not kept out of tools when `fields` is absent. A to-one relation is answered as
  the key of the record it points at.
- A member declared `tools: false` is in no tool's result and in no description of a result an
  assistant is given. The application's own pages and its API answer it as before.
- A tool is offered to a person who may read what it reads - the entity's or the report's read
  permission - and to nobody else: such a person is neither shown the tool nor answered by it. The
  rules that keep a member from a role (`visibleTo`) hold inside a tool as they do everywhere else.
- A list a tool answers is bounded: a page of at most a fixed number of rows, with an argument for
  the next page.

## Edge rules

- `name` is lower snake case (`[a-z][a-z0-9]*(_[a-z][a-z0-9]*)*`), at most 64 characters, unique
  among the file's tools. `description` is required.
- A tool declares exactly one of `read`, `search`, `report`, `endpoint`.
- `by` and `text` belong to a `search`; `fields` to a `read` or a `search`. Each entry names a field
  or a to-one relation of the entity, once. A `text` entry is a `string` or `text` field. A subset
  relation may be listed in `fields` and not in `by`.
- `read` and `search` name an entity the file declares - not one of another model, and not an
  extension of one: the tool belongs in the file that owns the entity.
- A member with `tools: false` cannot be listed in `by`, `text` or `fields`, and a report that reads
  one - as a dimension, a measure, a filter or a parameter, or as the label a to-one dimension shows
  - cannot be offered as a tool. A primary key cannot be kept out. An entity whose every member is
  kept out cannot be read or searched by a tool.
- A tool only reads. `action: <name>` is refused, whether the name is a declared action, transition
  or create-from or not: an operation that changes data is not offered as a tool by this construct.
- `endpoint` names hand-written code of the application; one tool per endpoint. Who may call it is
  the endpoint's own rule.
- Hand-written code is its author's: a generator creates the endpoint when it is missing and never
  rewrites one that exists. What an assistant is shown is therefore the name and the description the
  code declares, and a generation that finds them different from the file's says so, naming the tool,
  the endpoint and both descriptions - a description changed only in the file would otherwise never
  reach an assistant.
- There is no permission token for a tool: its permission is the read permission of its source.

## Prior art / workarounds

A hand-written operation per tool, each repeating the generated read with fewer fields and the
permission check written again by hand - or the whole generated API offered as tools. Reference
implementation: https://github.com/eclipse-dirigible/dirigible/pull/9493.

## Specification text

**Anchor:** Scoped surfaces & roles: a new section *tools — what an application offers to
assistants* follows *permissions*, the last section of the chapter.

### tools — what an application offers to assistants

An AI assistant acting for a person reaches an application through **tools**: named operations, each
with a description the assistant's model reads to decide when to call it. `tools:` declares the ones
an application offers. Nothing is offered without it - a tool is a decision about one task, not a
switch that opens an entity.

```yaml
tools:
  - name: customer
    description: Reads one customer by its id.
    read: Customer
  - name: find_customers
    description: Finds customers by their city, their country or a part of their name.
    search: Customer
    by: [city, country]
    text: [name]
    fields: [name, city, country]
  - name: customers_by_city
    description: How many customers each city has.
    report: CustomersByCity
  - name: top_customers
    description: The customers worth a call this week.
    endpoint: custom.tools.TopCustomers
```

| Key | Meaning |
| --- | --- |
| `name` | required - the tool's name: lower snake case, at most 64 characters, unique among the file's tools |
| `description` | required - what the tool answers and when to use it, written for the model that chooses it |
| `read` | an entity of the file: the tool answers one of its records, found by its key |
| `search` | an entity of the file: the tool answers a page of its records |
| `report` | a report of the file: the tool answers its rows, the report's parameters as arguments |
| `endpoint` | hand-written code of the application that answers the tool |
| `by` | on a `search` - the fields and to-one relations a caller may narrow the records by, each an optional exact-match argument |
| `text` | on a `search` - the `string` / `text` fields a caller's `query` argument is looked for in, whatever its letter case |
| `fields` | on a `read` or a `search` - the fields and to-one relations a record is answered with; absent, every one not kept out of tools |

A tool is governed by the permission of what it reads: a person who may read the entity or the
report is offered the tool, and nobody else is shown it or answered by it. A `visibleTo` rule holds
inside a tool as it does on a page.

A field or a to-one relation that must never leave the application through an assistant - a tax
number, a birth date, a salary - is declared **`tools: false`**. It is then in no tool's result,
whatever the tool lists, and the application's own pages and API are unchanged by it.

```yaml
fields:
  - { name: taxNumber, type: string, tools: false }
```

A tool answered by an `endpoint` is offered as its hand-written code declares it. A generator creates
that code when it is missing, with the tool's `name` and `description`, and never rewrites it
afterwards: when the code declares another description than the file, or no tool of that name, the
generation reports it and leaves the code as it is.

A tool only reads. An operation that changes data is not offered by this construct.

> **Normative.**
> A conforming generator MUST offer to an assistant exactly the tools the file declares, each under
> its `name` and with its `description`, and MUST offer none for a file without `tools:`. A tool
> answered by an `endpoint` is the exception to the description: it is offered as its hand-written
> code declares it; a generator MUST NOT overwrite that code once it exists, and MUST report a tool
> whose `name` that code does not declare or whose `description` it declares differently. `name` MUST
> match `[a-z][a-z0-9]*(_[a-z][a-z0-9]*)*`, be at most 64 characters and be unique among the file's
> tools; `description` MUST be present. A tool MUST declare exactly one of `read`, `search`, `report`
> and `endpoint`; `by` and `text` MUST appear only on a `search`, and `fields` only on a `read` or a
> `search`. `read` and `search` MUST name an entity the file declares that is not an extension of
> another model's; `report` MUST name a report the file declares. Each entry of `by`, `text` and
> `fields` MUST name, once, a field or a to-one relation of the entity; a `text` entry MUST be a
> `string` or `text` field; a subset relation MUST NOT be listed in `by`. Each of these violations,
> and a tool declaring `action`, MUST be rejected at parse time.
>
> A `read` MUST answer one record found by its key, and a `search` a bounded page of records: those
> holding exactly the value given for each `by` argument and, when a `query` is given, containing it
> in at least one `text` member regardless of letter case. Both MUST answer the members `fields`
> lists, or every field and to-one relation not declared `tools: false` when it is absent, and no
> other member. A `report` tool MUST answer a bounded page of the report's rows.
>
> A member declared `tools: false` MUST NOT appear in the result of any tool nor in any description
> of a result given to an assistant; it MUST NOT be listed in `by`, `text` or `fields`; a report that
> reads it MUST NOT be offered as a tool; and a primary key MUST NOT be declared so. `tools: false`
> MUST NOT change what the application's own pages and API answer.
>
> A `read`, a `search` and a `report` tool MUST be offered only to a caller who may read its entity
> or report: any other caller MUST NOT be shown the tool and MUST be refused when calling it by name.
> A member withheld from a caller by `visibleTo` MUST be withheld from that caller in a tool's result
> as well. A generator MUST NOT offer as a tool an operation that changes data.

## DSL index

| Construct | What it does |
| --- | --- |
| [`tools`](#tools--what-an-application-offers-to-assistants) | the operations an application offers to an AI assistant acting for a person - a read of one record, a search, a report's rows or a hand-written endpoint - each with a description for the model that chooses it, offered only to who may read its source |
| [`tools: false`](#tools--what-an-application-offers-to-assistants) | on a field or a to-one relation - it never leaves the application through a tool |
