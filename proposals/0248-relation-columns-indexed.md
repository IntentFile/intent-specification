# A to-one relation's column is indexed

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9488
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9524

## The problem

A to-one relation is stored as a column on the entity that declares it, and the format asks a
generator for many reads by that column: the lines of a master in a master-detail page, the rows a
roll-up sums and the ones its capacity guard reads before every write, the count behind
`whenTargetDeleted`, the rows `related` lists, a schedule's `forEach: { entity, match }`. Nothing
says the column has to be indexed, and a generator that keeps referential integrity in the
application - with no foreign key constraint in the store - gets no index from a constraint either.

Each of those reads then scans the whole child table, so the cost of one child write grows with the
table. Measured on a scheduled `generate` with `children:` (one month per project, a timesheet per
assignment, a day line per working day under it, a capacity roll-up on the lines): 600 timesheets of
23 lines took 18 s, and 3 000 did not finish in three minutes. With an index on the two relation
columns the 3 000 case takes a few seconds.

An author cannot fix this from the file: the format has no key for an index, and should not need
one for a column whose access path the format itself defines.

## The proposed shape

No new key. The file that needs the index is any file with a to-one relation:

```yaml
entities:
  - name: Timesheet
    fields:
      - { name: id, type: integer, primaryKey: true, generated: true }

  - name: DayLine
    fields:
      - { name: id,    type: integer, primaryKey: true, generated: true }
      - { name: hours, type: decimal, precision: 10, scale: 2 }
    relations:
      - { name: Timesheet, kind: manyToOne, to: Timesheet }   # its column is indexed
```

## Expected behaviour

The stored column of every to-one relation (`manyToOne`, `oneToOne`) is indexed, so a read of the
rows that reference one record does not scan the entity's rows. The index is a plain, non-unique
one: it changes how fast a read is, never what a write may store.

It exists for an entity created by this generation and for one that was stored before the
generator made this default - an application generated earlier gets it when it is next deployed,
without a change to its file and without losing a row.

## Edge rules

- The index is over the relation's column alone. A relation whose column already leads another
  index - a `unique: true` relation, a composite `unique:` key that starts with the relation - needs
  no second one.
- An index is not a constraint. Whether the store also holds a foreign key constraint for the
  relation stays the generator's choice; the rule is the same either way.
- A generator MUST NOT remove an index it did not create. An operator's own index over a generated
  entity's columns survives every deployment, and so does the index of a relation the file no longer
  declares - the column's values are kept by the same deployment, and the index goes only with a
  deliberate act of the operator.
- A store without indexes of its own (a columnar or document store that organizes its data
  otherwise) has nothing to create; the requirement is the access path, not the statement.
- A cross-model relation is indexed like a local one: the column is on the declaring entity.
- The intermediate entity that models an n:m relationship holds two to-one relations, and both
  columns are indexed.

## Prior art / workarounds

An index created by hand in each deployed database, and created again in every new tenant and every
new environment - outside anything the next generation knows about, and lost on a store rebuilt
from the file.

## Specification text

**Anchor:** "Relations & multi-model > relations", after the paragraph on `composition: true` and
its normative rule.

A to-one relation is read by its column far more often than it is written: a master's lines, the
rows a roll-up aggregates, the references a delete counts. A generator therefore indexes the stored
column of every to-one relation. Nothing is declared for it.

> **Normative.**
> A generator MUST give the stored column of every to-one relation (`manyToOne`, `oneToOne`) an
> access path that does not scan the entity's rows - on a relational store, a non-unique index over
> the column - unless the column already leads another index or key of the entity. The index MUST exist for an entity created by the generation and
> MUST be added, without loss of rows and without a change to the file, to an entity stored by an
> earlier generation. It MUST NOT restrict what a write may store. A generator MUST NOT remove an
> index it finds on a generated entity and did not declare, and MUST NOT remove the index of a
> relation the file no longer declares.
