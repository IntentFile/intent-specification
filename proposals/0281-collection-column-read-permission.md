# A list column over child rows is answered only to a caller who may read what it shows

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9825
- **Implementation:** the pull request that closes the issue
- **Builds on:** [0102 - list collections and audit](0102-list-collections-and-audit.md)

## The problem

A `list:` entry may name a path into a record's child rows, `skills.skill`, and the column shows each
child's value - for a to-one, the label of the record it points at. The values are part of the
answer of the entity's own list. So a caller who may read the candidates and not the skills learns
the skills' names from the list of candidates, although a page over the skills would refuse them. The
same holds for a member that `visibleTo` withholds from that caller.

## The proposed shape

No new key.

```yaml
- name: Candidate
  list: [name, skills.skill]      # answered to a caller who may read the child rows and the skills
  relations:
    - { name: skills, kind: oneToMany, to: CandidateSkill, composition: true, label: Skills }
```

## Expected behaviour

- A caller who may read the child entity and, for a to-one property, its target gets the column as
  before.
- Any other caller gets the same records without a value for the column. The records themselves, their
  number and their other columns do not change.
- No value is told apart from an empty one: a record without child rows answers an empty list, a column
  that is withheld answers nothing.

## Edge rules

- A caller who may read the target and not the child entity gets no value either: the column says
  which children the record has, and the child entity refuses that caller those rows.
- A caller outside the `visibleTo` roles of the child's property, or of the target's label, gets no
  value.
- A target of another model is governed by the permissions that model declares.
- Each column of the list is decided on its own.

## Prior art / workarounds

Leaving the path out of `list:`, which takes the column away from everybody.

## Specification text

**Anchor:** Entities & fields > Control order, the normative block on `<collection>.<property>` names
(0102), appended to it.

> The column MUST be answered only to a caller who may read the child entity and the property shown
> and, for a to-one property, its target and the target's label. For any other caller it MUST be
> withheld as a restricted field is - absent or null in the response, never an empty list, which means a
> record without children - and the rest of the record MUST be answered as usual.

## DSL index

No new row.
