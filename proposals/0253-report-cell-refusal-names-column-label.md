# A report-driven create-from names a refused cell's column by the report's label

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9588
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9589
- **Amends:** [0137 - generates items from a report](0137-generates-items-from-report.md)

## The problem

A create-from that reads its rows from a balance report converts each report cell into a property of
what it writes, and refuses a value the property cannot hold exactly (0137): too large to be read
exactly, not a whole number for a whole-number property, or needing rounding. The refusal named the
cell's column by the alias the report's rows are keyed by (`Closing Debit`), in every language,
although the report page heads the column with a label its catalog translates.

## The proposed shape

No new key. The examples of 0137 hold as they are.

## Expected behaviour

- A refusal of a report cell names the column by the label the report shows for it, in the language
  of the request.
- A value derived from two columns (a closing balance) is named by the column it is computed from.

## Edge rules

- The sentences and their keys do not change; only the value naming the column does.

## Prior art / workarounds

None in the model. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9589.

## Specification text

**Anchor:** Declarative glue > generates > lines read from a report. In the normative block of 0137,
after "its amounts written as the exact decimal their properties hold, or the run refused":

> A refusal of a cell MUST name its column by the label the report shows for it, in the language of
> the refused request - never by the column's alias or identifier.

## DSL index

No new key; the DSL index is unchanged.
