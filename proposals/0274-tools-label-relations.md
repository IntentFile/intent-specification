# A read or a search tool names what a relation points at

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9558
- **Implementation:** the pull request that closes the issue
- **Builds on:** [0244 - what an application offers to assistants](0244-tools.md)

## The problem

A `read` and a `search` answer a to-one relation as the key of the record it points at. An assistant
that reads a ticket learns that its customer is `1`. To say who that is it needs a second tool over
the customers and one more call for every relation of every record, and when the author offered no
such tool it can only repeat the number to the person. An `aggregate` already names its groups by the
label of the related record.

## The proposed shape

No new key. The label a relation is shown by in the application is answered beside its key.

```yaml
tools:
  - name: find_tickets
    description: Finds tickets by a word of their subject.
    search: Ticket
    text: [subject]
    fields: [subject, customer]      # each ticket: its subject, the customer's key and the customer's label
```

## Expected behaviour

- A to-one relation in the answer of a `read` or a `search` carries the key and the label of its
  target, and the description of the result given to the assistant contains both.
- The label is the one the application shows for that relation: the target's label expression, or the
  member the target or the relation names.
- A label with translations is answered in the caller's language.
- A target of another model is labelled in the same way.

## Edge rules

- A relation declared `tools: false` is answered neither by its key nor by its label.
- A target whose label is, or is built from, a member declared `tools: false` has no label in the
  result nor in its description. This holds for a target of another model too.
- A caller who may not read the target, or may not see the member it is labelled by, is answered the
  key and an empty label.
- An empty relation has an empty label. A `subset` relation has no label.
- No other member of the related record is answered.

## Prior art / workarounds

A second tool over the target, called once per record. An `aggregate` names its groups by the same
label.

## Specification text

**Anchor:** Scoped surfaces & roles > *tools - what an application offers to assistants* (0244): the
second normative paragraph, after the sentence that ends "and no other member".

> A to-one relation in the answer of a `read` or a `search` MUST be accompanied by the label of its
> target, the one the application shows for that relation, in the caller's language where the label
> has translations. The label MUST be left out of the result and of its description when it is, or is
> built from, a member declared `tools: false`, in this file or in the target's own; it MUST be
> answered empty to a caller who may not read the target or the member it is labelled by. A subset
> relation has no label.

## DSL index

No new row.
