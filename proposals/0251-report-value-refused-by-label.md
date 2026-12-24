# A report value that does not read as its type is refused in the reader's language, naming the input by its label

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9542
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9586
- **Amends:** [0175 - every refusal from the catalog](0175-every-refusal-from-the-catalog.md)

## The problem

A report's parameters and the per-column filters of its page carry values the reader types. A value
that does not read as the input's type - a fraction in a whole-number column or parameter, a number
beyond what the column holds, a date that is none - was refused with a sentence in English that named
the column by its identifier (`QUANTITY`) and the type by its SQL name, whatever the reader's
language. The page sent such values: its number inputs accepted a fraction for every number column,
whole ones included.

## The proposed shape

No new key. The examples of `reports` / `parameters` hold as they are.

## Expected behaviour

- A value given to a report parameter or to a column filter that does not read as the input's type
  is refused before the report runs, in the language of the request, naming the parameter or the
  column by the label the report shows for it and quoting the value.
- The refusal carries its key, as every refusal does (0175), so a client can render it again.
- The report page lets a whole-number column or parameter take whole numbers only, so the reader is
  told before a fraction is sent.
- A request naming a column or an operator the report does not have is not a value the reader
  typed: it stays outside this rule.

## Edge rules

- A parameter whose label the report does not translate is named by its name made readable, as the
  report shows it.
- An export over the report refuses the same value the same way, and records no run.

## Prior art / workarounds

None in the model. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9586.

## Specification text

**Anchor:** Presentation > reports > parameters - user-set inputs. After the normative paragraph on
binding a parameter on every read:

> **Normative.** A value a reader gives a report parameter or a column filter that does not read as
> its type MUST be refused before the report runs, in the language of the request, naming the
> parameter or the column by its label - never by its identifier or its storage type. A whole-number
> input SHOULD accept whole numbers only.

## DSL index

No new key; the DSL index is unchanged.
