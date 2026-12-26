# What a role or a minimum withholds is withheld in a proposal, in a measure and across models

- **Status:** draft
- **Issue:** https://github.com/IntentFile/intent-specification/issues/381
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9787 and
  https://github.com/eclipse-dirigible/dirigible/pull/9789
- **Builds on:** [0244 - tools](0244-tools.md), [0249 - an aggregate among the tools](0249-tools-aggregate.md),
  [0250 - tools that propose a change](0250-tools-propose.md),
  [0240 - a to-one relation is printed by the text the screens show it by](0240-print-relation-label.md)

## The problem

Three rules of the format say what an application does not hand out: a `visibleTo` field is read and
written only by the listed roles, an aggregate tool does not answer a group smaller than its minimum,
and a printed document never labels a relation by a restricted field. Four cases are not decided by
their text.

- A support desk lets an assistant propose a new priority and an internal rating for a ticket. The
  rating is `visibleTo: [Supervisor]`. An agent who is not a supervisor confirms the proposal. A
  write by hand leaves a role-scoped value out and writes the rest, while a proposal is confirmed
  "with exactly the values it was stored with". The agent read a review that showed the rating.
- A tool sums the margin of sales by region with a minimum of five. A region has five sales, and
  one of them has a margin. The group is large enough, and its sum is computed from one record.
- A payment prints the bank it is paid through, an entity of another model. The text says only that
  such a target "is labelled by the model that owns it".
- The same printed payment reaches, through the bank, records of entities its own file never names.
  The text does not say whose `visibleTo` rules hold for them.

## The proposed shape

No new key. The constructs are the ones an author already writes:

```yaml
entities:
  - name: Ticket
    fields:
      - { name: id,       type: integer, primaryKey: true, generated: true }
      - { name: subject,  type: string, required: true }
      - { name: priority, type: integer }
      - { name: rating,   type: integer, visibleTo: [Supervisor] }

tools:
  - name: change_ticket
    description: Proposes another priority or rating for a ticket.
    update: Ticket
    fields: [priority, rating]
  - name: sales_by_region
    description: Counts sales and sums their margin by region.
    aggregate: Sale
    dimensions: [region]
    measures: ["sum(margin)"]
    minGroup: 5
```

## Expected behaviour

- **A proposal is written in full or not at all.** The confirmation of a `create` or an `update`
  proposal that carries a value for a `visibleTo` field is refused as a whole when the person
  confirming holds none of the field's roles. The refusal names the field by its label, nothing of
  the proposal is written, and the proposal keeps waiting. The same person's proposal that leaves the
  field out is confirmed, and a person holding one of the roles confirms the whole proposal.
- **The minimum of an aggregate also holds for the values a measure is computed from.** In an
  answered group, a `sum` or an `avg` that fewer records than the minimum have a value for is not
  answered: it is absent, as where no record has a value, and such a group is ordered last when the
  groups are ordered by that measure. The group and its count are still answered. The total without
  a dimension follows the same rule.
- **A target of another model has a print label of its own rule.** On a printed document and in the
  lookup of a prompt it is labelled, in this order, by the owner's `label:` expression or `name`
  field; else by its `function: DocumentTitle` field; else by its first `string` field that is
  neither `sensitive` nor limited by `visibleTo`. A target with none of these has no print label:
  the relation is left out of the generated print template and the generation reports it, naming the
  owning model. The relation's `show:` is not consulted for this label.
- **A record of another model is answered as its own entity allows.** A printed document that reads
  records of another model, and a create-from whose target is of another model, answer the caller
  without the fields those records' own entities withhold from that caller, for the records reached
  through the other model's own relations as well.

## Edge rules

- A value a proposal leaves out is not a write: only a value the proposal carries is judged.
- A person who may not write the entity at all is refused as before, by the entity's own permission,
  before the field is looked at.
- The write by hand is unchanged: a create still ignores a role-scoped value its caller may not set,
  and an update keeps the stored one, without a refusal.
- With a minimum of 1 every measure is answered as before.
- The print label of a target of another model is the one its owner declares when the consuming
  file is generated; a field the owner marks `sensitive` later is followed at the consumer's next
  generation. What a record withholds by `visibleTo` is decided by its own entity at the request.
- What the screens label a target of another model by is unchanged.
- A print template that is already written is never regenerated over: a relation column whose target
  now resolves no label prints empty until the template is edited.

## Prior art / workarounds

Keeping a `visibleTo` field out of every proposing tool's `fields`; declaring only measures over
required fields; giving every entity another model prints a `name`; scoping a print action to the
roles that may read everything it reaches.

## Specification text

**Anchor:** Scoped surfaces & roles > *create, update, action — tools that propose* (0250, 0275).

After the paragraph that begins "Only the person's confirmation writes":

A proposal is written in full or not at all. Where it carries a value for a `visibleTo` field and
the person confirming holds none of that field's roles, the confirmation is refused, naming the
field, and nothing of it is written - the person reviewed a change the application would not make
as shown. A proposal that leaves the field out is confirmed.

At the end of the normative paragraph that begins "A confirmed proposal MUST be written as the same
change made by the person by hand":

> The one difference from the change made by hand is a member the person may not write: where a
> proposal carries a value for a member that `visibleTo` withholds from the person confirming it,
> the confirmation MUST be refused as a whole, MUST name that member by its label, MUST write
> nothing, and MUST leave the proposal waiting; a generator MUST NOT write the rest and report the
> proposal confirmed. A proposal that carries no value for such a member MUST NOT be refused for it.

**Anchor:** Scoped surfaces & roles > *aggregate — grouped numbers* (0249).

After the paragraph that ends "`minGroup` sets the minimum for one tool.":

The minimum also holds for the values a measure is computed from. In an answered group, a `sum` or
an `avg` that fewer records than the minimum have a value for is not answered: it is absent, as
where no record has a value, and is ordered last when groups are ordered by it. The group and its
count are still answered. The total without a dimension follows the same rule.

At the end of the normative paragraph that begins "A group of fewer records than the minimum":

> A measure of an answered group, and of the single group of a call that names no dimension, MUST
> NOT be answered when fewer records of that group than the minimum hold a value for the measure's
> field; it MUST then be absent exactly as where no record holds a value, the group and the number
> of its records MUST still be answered, and a group without the measure MUST come after the groups
> that have it when the answer is ordered by that measure.

**Anchor:** Views, print and calendars > *What a relation is printed by* (0240).

After the paragraph that ends "because a printed document is read by people it is withheld from.":

A target of another model is labelled by what its owner declares, in this order: its `label:`
expression or its `name` field; else its `function: DocumentTitle` field; else its first `string`
field that is neither `sensitive` nor limited by `visibleTo`. The relation's `show:` is not
consulted. A target with none of these has no print label, and its relation is left out and
reported as for a target of the same model. The lookup a prompt offers for a to-one input labels a
target of another model by the same text.

In the normative paragraph, in place of the sentence "A relation to a target of another model is
labelled by the model that owns it.":

> A target of another model MUST be labelled in a printed document, and in the lookup a prompt
> offers, by the `label:` expression or the `name` field its owner declares, else by its
> `function: DocumentTitle` field, else by its first `string` field that is neither `sensitive` nor
> restricted by `visibleTo`; the relation's `show:` MUST NOT be consulted for it. Where none of
> these exists the target has no label: the relation MUST be left out of the generated print
> template and the generation MUST report it, naming the owning model.

**Anchor:** Entities & fields > *Role-scoped field visibility — `visibleTo`*.

At the end of the normative paragraph, after "not from a role list evaluated in the client.":

> A printed document that reads records of another model, and a create-from whose target another
> model owns, MUST answer a caller without the properties those records' own entities withhold from
> that caller, for a record reached through the owning model's own relations as well. What is
> withheld MUST be decided by the record's own entity when the request is answered, not from what
> the owning model declared when the consuming file was generated.

In the same paragraph, the sentence "the rest of the write is legitimate and MUST NOT be refused
for carrying a field that is not the caller's to set" gains the exception "(a proposal of a tool is
the exception: see *create, update, action — tools that propose*)".

## DSL index

No new row.
