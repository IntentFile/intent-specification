# The review of a proposed change reads names, not keys

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9728
- **Implementation:** the pull request that closes the issue
- **Builds on:** [0250 - tools that propose a change](0250-tools-propose.md)

## The problem

A person confirms a proposed change after reading it. A proposal that gives a ticket another customer
is read as "Customer: 1 -> 2", and nothing says which ticket it is about. The person confirms a
change they cannot check, or looks both keys up in the application first.

## The proposed shape

No new key.

## Expected behaviour

- The review of an `update` and of an `action` names the record it changes by its label.
- A to-one relation, in the `fields` of a `create` or an `update` or in the `prompt` of the
  transition an `action` names, is shown by the label of its target: the record it points at now and
  the one proposed.
- A target of another model is shown in the same way, and a label with translations in the language
  of the person.

## Edge rules

- A record without a label is named by its key.
- A target the person may not read, or whose label they may not see, is shown by its key.
- A proposed key that no record has is shown as it was proposed, and the rest of the review with it.
- A label declared `tools: false` is shown: the person reads the review, the assistant does not.

## Prior art / workarounds

The person opens the record and the picker of the relation to learn what the two keys stand for.

## Specification text

**Anchor:** Scoped surfaces & roles > *create, update, action — tools that propose* (0250).

After the paragraph that ends "and its `prompt` fields are what the call carries.":

The person reads names and not keys: the review names the record an `update` or an `action` changes,
and shows a relation by the label of the record it points at, now and as proposed. A label the person
may not read, and a key no record has, is shown as the key.

At the start of the third normative paragraph, before "A proposal MUST be shown only to its person":

> What the person is shown of a proposal MUST name the record an `update` or an `action` changes, by
> its label where it has one, and MUST show a to-one relation by the label of its target, for the
> value held now and for the one proposed, in the person's language where the label has translations;
> a label kept from tools with `tools: false` is shown there. Where the person may not read the
> target, and where no record has the proposed key, the key MUST be shown, and the proposal MUST
> still be shown.

## DSL index

No new row.
