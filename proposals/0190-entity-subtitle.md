# The line under the record page's title - `subtitle:` on an entity

- **Status:** released in [1.20](../versions/1.20.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/8370
- **Implementation:** Eclipse Dirigible - already implemented,
  https://github.com/eclipse-dirigible/dirigible/pull/8384

## The problem

A record page opens with a title, and under it a line that says what the record is about - the due
date and the customer of an order, the period and the employee of a payslip. The specification
names that line twice - the `emptyText` rule lists "a record's subtitle or summary line" among the
places a value is shown, and the optional-`uses` rule lists an entity's `subtitle` entries among
what is left out with an absent model - but no section defines the key, and the entity attribute
table and Appendix A have no row for it. An author cannot learn from the specification that the
line is declared, what an entry may name, or what is refused.

Left to the generator, the line is a guess: the first few list columns, which repeat the parts of
the record's display name beside the display name and cut a long text off. Only the author knows
which two or three values identify the record at a glance.

## The proposed shape

```yaml
entities:
  - name: Order
    label: "{customer.name} / {number}"
    subtitle: [dueDate, customer]
    fields:
      - { name: id,      type: integer, primaryKey: true, generated: true }
      - { name: number,  type: string, length: 20 }
      - { name: dueDate, type: date, label: Due Date }
      - { name: notes,   type: text }
    relations:
      - { name: customer, kind: manyToOne, to: Customer, label: Customer }
```

## Expected behaviour

- When the record is viewed, the record page shows one line under its title: the values of the
  named properties, in the declared order - here `2026-11-30 · Acme Ltd`.
- A value is printed as the record page prints that property elsewhere: a date in the application's
  date format, a to-one relation as its target's display text.
- Each value carries the label of its field or relation as its tooltip - `Due Date`, `Customer`.
- An empty value is skipped, unless its field declares `emptyText:`, in which case it reads as that
  text. A value the reader may not see is skipped. When nothing is left, there is no line.
- The line is shown while the record is viewed, not while it is created or edited.
- An entity without `subtitle:` has no line under its title.

## Edge rules

- `subtitle` is a list of names; each is matched case-insensitively against the entity's own fields
  and to-one relations (`manyToOne`, `oneToOne`).
- At most four entries - what fits one line.
- Refused at parse, each naming the entity and the entry: a blank entry; a name listed twice,
  compared case-insensitively; the primary key; a field declaring `visibleWhen:` (the line has no
  per-record condition); a to-many relation; a dotted path; a name that is neither a field nor a
  to-one relation of the entity; more than four entries.
- An empty or absent `subtitle` is the same thing: no line.
- An entry naming a relation to an absent optional `uses:` model is left out with the relation, as
  the optional-`uses` section already says.

## Prior art / workarounds

A line the generator chose - the first list columns - or no line. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/8384.

## Specification text

**Anchor:** Entities & fields > "#### Control order": a new subsection *The line under the title —
`subtitle`* follows the last Normative block of *Control order* (the `orderBy:` rule), before
"#### Placement on the record page". The "#### Entity-level attributes" table gains the row below
after `orderBy:`.

| Attribute | Effect |
| --- | --- |
| `subtitle:` | the values shown on one line under the record page's title (see [The line under the title](#the-line-under-the-title--subtitle)) |

#### The line under the title — `subtitle`

A record page opens with its title. `subtitle:` names the values shown on one line under it - what
tells the reader at a glance which record this is:

```yaml
- name: Order
  label: "{customer.name} / {number}"
  subtitle: [dueDate, customer]
```

The line shows the named properties' values in the declared order, separated by a middle dot -
`2026-11-30 · Acme Ltd` - each printed as the record page prints that property elsewhere, a to-one
relation by its target's display text, and each with its label as the tooltip. An empty value is
skipped, or reads as its field's [`emptyText:`](#emptytext--what-an-empty-value-reads-as). The line
is shown while the record is viewed, not while it is created or edited. Names match field and
relation names case-insensitively, as in `order:` and `list:`. Without `subtitle:` there is no line.

> **Normative.**
> When an entity declares `subtitle:`, a conforming generator MUST show, under the title of the
> entity's record page while the record is viewed, one line holding the values of exactly the named
> properties, in the declared order. Each value MUST be shown in the form the record page shows
> that property's value elsewhere - a to-one relation by its target's display text - and MUST carry
> the label of its field or relation. A value that is empty MUST be left out of the line, unless
> its field declares `emptyText:`; a value the reader may not see MUST be left out; a line with no
> value left MUST NOT be shown. The line MUST NOT be shown on the create form. `subtitle` MUST be a
> list of at most four names, each matched case-insensitively against the entity's own fields and
> to-one relations. A blank entry, a name listed twice, the primary key, a field declaring
> `visibleWhen:`, a to-many relation, a dotted path, a name that is neither a field nor a to-one
> relation of the entity, and more than four entries MUST be reported as authoring errors naming
> the entity and the entry. An entity without `subtitle:`, or with an empty one, MUST have no line
> under its record page's title.

## DSL index

| Construct | What it does |
| --- | --- |
| [`subtitle`](#the-line-under-the-title--subtitle) | the line under the record page's title: up to four of the entity's own fields and to-one relations, shown in the declared order while the record is viewed, each as the page shows it elsewhere, an empty value skipped |
