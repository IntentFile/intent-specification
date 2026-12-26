# A read or a search tool always answers the record's key

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9557
- **Implementation:** the pull request that closes the issue
- **Builds on:** [0244 - what an application offers to assistants](0244-tools.md)

## The problem

A `read` or a `search` that lists its `fields` answers those members "and no other member". A list
without the key therefore answers records an assistant can name but not act on: it finds a ticket
and cannot hand it to the tool that reads one ticket, or to the one that proposes a change to it. A
tool without `fields` answers the key, so the same question gets a usable answer or not depending on
whether its author remembered to list it. The key cannot be kept out of tools either, so leaving it
out protects nothing.

## The proposed shape

No new key. `fields` chooses what a record is answered with **beside** its key.

```yaml
tools:
  - name: find_tickets
    description: Finds tickets by a word of their subject.
    search: Ticket
    text: [subject]
    fields: [subject, priority]      # each ticket is answered with its key, subject and priority
```

## Expected behaviour

- A `read` and a `search` answer the key of every record, whether `fields` names it or not, and the
  description of the result given to the assistant contains it.
- A key named in `fields` is answered once, where it is listed.
- A tool without `fields` answers what it answered before.

## Edge rules

- The members a `create` and an `update` may carry a value for are unchanged: the key is still
  refused there.
- An `aggregate` and a `report` answer no record, and are unchanged.
- An entity whose key the generator supplies, because the file declares none, answers that key.

## Prior art / workarounds

Listing the key in `fields` of every tool, which an author who forgets it learns from an assistant
that cannot go on.

## Specification text

**Anchor:** Scoped surfaces & roles > *tools - what an application offers to assistants* (0244): the
`fields` row of the key table, and in the normative paragraph the clause "Both MUST answer the
members `fields` lists, or every field and to-one relation not declared `tools: false` when it is
absent, and no other member".

The replaced row, its part on a `read` and a `search`:

| Key | Meaning |
| --- | --- |
| `fields` | on a `read` or a `search` - the fields and to-one relations a record is answered with beside its key; absent, every one not kept out of tools |

The replaced clause:

> Both MUST answer the primary key of each record, whether `fields` names it or not, and the members
> `fields` lists, or every field and to-one relation not declared `tools: false` when it is absent,
> and no other member

## DSL index

No new row.
