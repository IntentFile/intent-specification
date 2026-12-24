# A date in a seed row is imported as written

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9559
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9793

## The problem

YAML gives an unquoted `2026-11-02` a type of its own, a date, and most parsers hand it over as a moment
in time instead of the text the author wrote. An implementation that turned that moment back into text
wrote it in a display format and in the time zone of the machine that generated the seed. The import
then refused the whole seed, or, in another zone, would have stored the day before. The same value in
quotes worked, and nothing in the specification says that the quotes matter.

A value that is no date at all was found only when the seed was imported, after the application was
published.

## The proposed shape

No new key. `rows:` keeps its meaning.

```yaml
rows:
  - { id: 1, openedOn: 2026-11-02, closedAt: 2026-11-03 23:30:00 }
  - { id: 2, openedOn: "2026-11-02", closedAt: "2026-11-03T23:30:00Z" }
```

## Expected behaviour

- A `date` or a `timestamp` value of a seed row means the same quoted and unquoted.
- The day of a `date` is the day written, whatever the time zone of the machine that generates or
  imports the seed.
- A value that is not a valid date or timestamp for its field is an authoring error, reported with the
  seed and the field.

## Edge rules

- A day the calendar does not have (`2026-02-30`) is not a valid date.
- A `timestamp` needs a time: a bare date is an authoring error on a `timestamp` field.
- An unquoted date in a text field is the text written.
- The rows of a `file:` seed are the author's own CSV and are not checked.

## Prior art / workarounds

Quoting every date in a seed row. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9793.

## Specification text

**Anchor:** Data, seeds & naming > seeds, after the normative paragraph "Row keys must match a field
name, ...":

> **Normative.** A `date` field takes `yyyy-MM-dd`; a `timestamp` field takes `yyyy-MM-dd HH:mm:ss`, or
> an ISO 8601 date and time with an offset (`2026-11-02T10:30:00Z`) for one moment everywhere. A value
> means the same quoted and unquoted, and the day of a `date` MUST NOT depend on the time zone of the
> machine that generates or imports the seed. A value that is not a valid date or timestamp for its
> field - a day the calendar does not have, or a date without a time on a `timestamp` - is an authoring
> error, reported with the seed and the field. A `file:` seed's CSV is not checked.

## DSL index

No new row: the existing `seeds` row covers it.
