# A picker narrowed by several triggers - `dependsOn` as a list on a relation

- **Status:** released in [1.26](../versions/1.26/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9619
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9677

## The problem

`dependsOn` on a relation has exactly one trigger. A picker that should narrow by an optional
middle level when it is set, and by the outer level otherwise, cannot be declared:

```yaml
- { name: Country, kind: manyToOne, to: Country }
- { name: Region, kind: manyToOne, to: Region, dependsOn: { relation: Country, filterBy: Country } }
- { name: City, kind: manyToOne, to: City, dependsOn: { relation: Country, filterBy: Country } }
```

With the trigger `Country`, picking a Region does not narrow the City list. With the trigger
`Region`, the City list is not narrowed at all while the Region is empty - and the Region has to be
optional, because only some countries have regions and a city may have none. For a large lookup
(settlements whose names repeat inside one country) the region is the natural way to reach the
right row.

## The proposed shape

```yaml
- name: City
  kind: manyToOne
  to: City
  dependsOn:
    - { relation: Country, filterBy: Country }
    - { relation: Region, filterBy: Region }
```

## Expected behaviour

- Every trigger of the list that holds a value adds one condition - its target property `filterBy`
  equals the trigger record's `valueFrom` - and a trigger that is empty adds none. The conditions
  hold together (AND). With none, the picker offers the target's rows as with no `dependsOn`.
- The narrowed list is the same list a one-trigger picker shows: bounded, and searched past what
  it shows under the same conditions.
- A trigger given a value narrows the list again, and the picker's selection follows the rule of a
  one-trigger picker: a single remaining row is selected, otherwise the selection is cleared. A
  trigger that is cleared widens the list to the conditions of the others and keeps the selection.
- This holds in a record's form, a document's header and a document line.

## Edge rules

- The list form is for a to-one relation. A field copies one value, so a list on a field is an
  authoring error, and so is an empty list.
- Every entry is checked as the one-trigger form is: the same keys, the same defaults, the same
  errors. A trigger named twice is an authoring error.
- The one-trigger mapping keeps its meaning, and a model that uses only it generates as before.
- Like the one-trigger form, the narrowing is what the picker offers: a write is not refused for a
  value outside it.

## Prior art / workarounds

A second relation per level, or one trigger and a long list to scroll.

## Specification text

**Anchor:** Relations & multi-model > relations > Relation attributes, after the "Header-mediated
source" item.

- **Several triggers** (relation only): `dependsOn` may be a list of the mappings above. Each
  trigger that holds a value narrows the picker, an empty one does not, so a City picker can
  follow the Region when one is picked and the Country otherwise:

```yaml
- name: City
  kind: manyToOne
  to: City
  dependsOn:
    - { relation: Country, filterBy: Country }
    - { relation: Region, filterBy: Region }
```

> **Normative.**
> For a to-one relation whose `dependsOn` is a list, a conforming generator MUST offer in its picker
> the target rows that meet one condition per trigger holding a value - the target's `filterBy`
> equal to the trigger record's `valueFrom` - all of them together, and no condition for a trigger
> that is empty; with no trigger holding a value it MUST offer the rows it offers without
> `dependsOn`. A change of a trigger MUST narrow the offer again. Each entry MUST be validated as the
> one-trigger form is. A list on a field, an empty list and a trigger named twice are authoring
> errors. A model whose `dependsOn` mappings are all single MUST generate as before.

## DSL index

No new row; the `dependsOn` row reads: link a dropdown to another (or to several - each one picked
narrows it), copy a value from the referenced record, or default a line from the open document
header.
