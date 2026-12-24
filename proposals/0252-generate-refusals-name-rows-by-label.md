# A create-from's refusals name a record by its label, not its key

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9548
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9587
- **Amends:** [0148 - a refused create-from is in the reader's language](0148-create-from-refusals-translated.md), [0137 - generates items from a report](0137-generates-items-from-report.md)

## The problem

Several refusals of a `generates` action name a record: the document a second run is refused over,
the document an undo refuses because it is already reversed - and the reversal that reversed it -,
the document whose status its reversal does not accept, the source line a generated line was refused
for, and the source record a report-driven run reads a value from. They named each by its primary
key: "Journal [4711] is already reversed by [4712]", while the person knows the journal as
`YJ0000042` - the key is not what a list, a record page or a printout shows.

## The proposed shape

No new key. The examples of 0137 and 0148 hold as they are.

## Expected behaviour

- A refusal of a create-from or of its undo that names a record names it by the record's label: the
  field a reference to the entity is labelled by - a `label:` expression's stored value, a `name`
  field, the `function: DocumentTitle` field (a document's number), else the first plain text field
  that is not `sensitive` and not limited by `visibleTo`.
- A record of an entity with no such field, or whose label field is empty, is named by its key, as
  before.
- The value the refusal carries for the record (its message parameter) is the same label.

## Edge rules

- The sentences and their keys do not change: only the value that names the record does, so a model's
  own translation of these sentences keeps working.
- A record of an entity owned by another model may still be named by its key.

## Prior art / workarounds

None in the model. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9587.

## Specification text

**Anchor:** Declarative glue > generates. After the normative paragraph of 0148 on a refused
create-from being in the reader's language:

> **Normative.** A refusal of a create-from or of its undo that names a record MUST name it by its
> label - the field references to its entity are labelled by, a document's number where the entity
> declares one - and MAY name it by its key only where the entity has no such field or the record
> holds no value in it.

## DSL index

No new key; the DSL index is unchanged.
