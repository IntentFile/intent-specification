# A total its column cannot hold and a slot the window refuses are named by their labels, in the reader's language

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9491
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9507
- **Amends:** [0116 - rollup overflow refused](0116-rollup-overflow-refused.md), [0100 - slots enforced](0100-slots-enforced.md)

## The problem

Two refusals of a generated application named things by their identifiers and fixed their numbers
into the sentence:

- A child whose parent total would not fit is refused naming the parent and the field (0116). The
  sentence named them by their identifiers (`SalesOrder.Net`), not by the labels the reader sees,
  and carried the column's largest value as part of its text. A translator had to copy the
  identifiers into every language, and widening the column changed the default sentence while
  every translation kept the old number.
- A booking the slot window refuses (0100) named the entity by a label written into the sentence
  when the model was generated, and the resource it is booked per by its relation's name, not its
  label: a relation `Employee` labelled `Physician` still read "for this Employee". Every entity
  with slots carried its own copy of the four sentences.

## The proposed shape

No new key. The examples of 0100 and 0116 hold as they are.

## Expected behaviour

- The refusal of a total its column cannot hold names the field by its label in the language of
  the refused request, and states the value the total would become and the largest value the
  column holds. It does not contain the entity's or the field's identifier.
- The refusals of the slot window name the entity, and the resource a slot is booked per, by
  their labels in the language of the refused request.
- These sentences do not depend on the model: an implementation may keep one sentence per kind of
  refusal, shared by every model, which a model's own translation may override.

## Edge rules

- The value and the largest value are values of the sentence, not part of its wording, so a
  translation does not change when a column is widened.
- A refusal still names the field it is about where 0116 and 0239 say so; only the words change.

## Prior art / workarounds

None in the model. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9507.

## Specification text

**Anchor:** Declarative glue > rollups - denormalised parent totals. In the normative block of 0116,
"naming the parent, the field and the value it would become" is replaced as follows:

> naming the field by its label in the language of the refused request, the value it would become
> and the largest value the column holds - not by the entity's or the field's identifier

**Anchor:** Presentation > view - calendar, range, slots > slots. After the normative paragraph on a
start another row already holds (0239):

> **Normative.** A refusal of the slot window MUST name the entity, and the resource a slot is
> booked per, by their labels in the language of the refused request - never by an identifier.

## DSL index

No new key; the DSL index is unchanged.
