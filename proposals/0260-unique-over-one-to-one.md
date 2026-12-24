# A business key over one to-one relation: at most one row per target

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9306
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9672

## The problem

"At most one X per Y", where Y is a to-one relation, cannot be declared: one shop configuration
per company, one settings row per company, one profile per employee.

- A relation has no `unique` attribute.
- An entity-level `unique` key naming one name MUST be rejected today, "naming the field-level
  `unique` it duplicates". A relation has no field-level `unique` to point to, so the rule rejects
  the key and offers nothing in its place.

The rule is left unenforced, or written by hand as a read-then-write check, which two concurrent
writers both pass.

## The proposed shape

No new key. An entity-level `unique` key may name one to-one relation:

```yaml
entities:
  - name: Shop
    unique:
      - { fields: [Company], message: "This company already has a shop" }
    fields:
      - { name: id,   type: integer, primaryKey: true, generated: true }
      - { name: name, type: string }
    relations:
      - { name: Company, kind: manyToOne, to: Company, required: true }
```

## Expected behaviour

- The key constrains the relation's foreign-key column alone. A second `Shop` of the same company
  is reported as a conflict carrying the authored `message`; a `Shop` of another company is accepted.
- The key is enforced by the data store and reported like every other entity-level key.
- A to-one whose target belongs to another model qualifies like a same-model one: the column is on
  this entity either way.

## Edge rules

- A key naming one field is still rejected, naming the field-level `unique` it duplicates.
- A key naming one to-many relation is rejected, as in a key of several names: it has no column on
  this side to constrain.
- A to-one relation still takes no `unique` attribute of its own. One way to say the rule keeps the
  two from drifting apart.

## Prior art / workarounds

A hand-written check in application code, or a constraint added to the generated schema by hand,
which the next generation knows nothing about.

## Specification text

**Anchor:** Entities & fields > `unique — a business key over more than one field`.

1. After the paragraph that begins "`fields` names fields or to-one relations of the same entity":

> A key may name a single to-one relation. It says that at most one row references each target - one
> shop per company: `unique: [{ fields: [Company], message: "This company already has a shop" }]`.

2. In the normative block, the line "A key naming a single field MUST be rejected, naming the
   field-level `unique` it duplicates." reads:

> A key naming a single field MUST be rejected, naming the field-level `unique` it duplicates. A key
> naming a single to-one relation MUST be accepted, and constrains that relation's column alone.

## DSL index

No new row. The `entities.unique` row reads: a business key spanning more than one field or
to-one relation, or one to-one relation (at most one row per target).
