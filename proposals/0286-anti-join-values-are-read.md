# A report reads the fields its anti-join compares

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9859
- **Implementation:** pending
- **Builds on:** proposal 0244, `tools: false`; `visibleTo` on a field

## The problem

A report that reads a member declared `tools: false` cannot be offered as a tool. The specification does not say
what "reads" covers. A report may keep only the rows that no row of another entity matches (`notExists` on the
report). The values it compares are not shown, but they decide which rows are listed, so an assistant that calls
the report learns something about them.

## The proposed shape

No new syntax.

```yaml
entities:
  - name: Account
    fields:
      - { name: number, type: string }
      - { name: iban,   type: string, tools: false }
reports:
  - name: AccountsWithoutStatement
    source: Account
    dimensions: [number]
    notExists: { entity: Statement, match: { account: iban } }
tools:
  - { name: accounts_without_statement, description: Lists accounts without a statement., report: AccountsWithoutStatement }
```

## Expected behaviour

The tool above is an authoring error that names the report and `iban`. The same report without the tool is
accepted. When the compared field is restricted with `visibleTo`, the author is told which report depends on it, as
for a restricted field the report shows or filters on.

## Edge rules

- The compared values are the source side of each `match` pair and the `value` of `between`, on the source or one
  to-one relation away.
- A to-one relation named alone is compared by its key. The label of its target is not read, so a label kept from
  tools does not refuse the report. The relation itself declared `tools: false` does.

## Alternatives

Leaving it to the author. The author who wrote `tools: false` on the field expects it to hold wherever a tool
answers, and nothing tells them that a report depends on it.

## Prior art / workarounds

None needed: leave the report out of `tools`, or compare another field.

## Specification text

**Anchor:** Roles and tools > tools > the normative block, after "a report that reads it MUST NOT be offered as a
tool".

> **Normative.**
> A report reads a member when it shows it, computes from it, filters on it, compares a parameter with it, or
> compares it to decide which of its rows are listed. A to-one relation compared by its key does not read the label
> of its target.
