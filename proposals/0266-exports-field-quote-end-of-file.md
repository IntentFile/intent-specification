# exports - a field quoted on its own, and a marker after the last record

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/7912
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9680

## The problem

A delimited export quotes **none**, **what needs it** or **every** value (`quoting: minimal | all`).
An authority's input file often needs a mix, and an explicit end-of-file byte. The rules for one
payroll declaration file read: windows-1251, comma-separated, **character data in double quotes,
number data not quoted**, every record ends CR LF, and the file ends with **CTRL+Z (0x1A)**.

`quoting: all` quotes the numbers too (`"7501010010","18","1500.00"` where the authority expects
`"7501010010",18,1500.00`). A trailer cannot write the marker either: under `quoting: all` it is
quoted, and every record gets a line ending after it.

## The proposed shape

```yaml
exports:
  - name: Declaration1
    source: DeclarationRows
    format: delimited
    encoding: windows-1251
    delimiter: ","
    quoting: all
    endOfFile: "\x1A"                    # CTRL+Z, a YAML escape in double quotes
    ledger: DeclarationExport
    records:
      - type: line
        fields:
          - { from: employee.nationalId }                   # quoted, as the export says
          - { from: insuredDays, quote: false }             # bare
          - { from: insurableIncome, scale: 2, quote: false }
```

The record is written `"7501010010",18,1500.00` followed by CR LF, and the file ends with the byte
0x1A. A model that declares neither key writes the same bytes as before.

## Expected behaviour

**A field's `quote: true | false`** overrides the export's `quoting:` for that field. `true` quotes
every present value of the field. `false` quotes a value only when it must be quoted, which is what
`quoting: minimal` does. A value holding the delimiter, the quote character, a carriage return or a
line feed is still quoted, so the file stays readable. A quote character inside a quoted value is
doubled (`"` becomes `""`). An absent value is written empty under `quote: true`, as it is under
`quoting: all`.

**The export's `endOfFile:`** is text written once, after the line ending of the last record (the
trailer when there is one). It is written as declared: it is not quoted and gets no line ending. It
is written in the export's `encoding:`, and the run's checksum covers it. An export that writes no
record writes the marker alone. The marker is not a record, so the run's record count does not
include it.

Line endings and the character encoding are unchanged: every record ends in `lineEnding:` (CR LF by
default), and the whole file, marker included, is in `encoding:`.

## Edge rules

- `quote:` on a field is accepted only in a `delimited` export. `quote: true` is an authoring error
  when the export's `quote:` is empty, because that export quotes nothing.
- `endOfFile:` is accepted in a `fixedWidth` or `delimited` export and is an authoring error in an
  `xml` one. It is also an authoring error when it is empty, or when the export's encoding cannot
  represent it.
- `quote: false` never writes a value that would break the file: a value that must be quoted is
  quoted.

## Prior art / workarounds

`quoting: all` with the numbers quoted, and the marker added by hand after the download. Reference
implementation: https://github.com/eclipse-dirigible/dirigible/pull/9680.

## Specification text

**Anchor:** Declarative glue > `exports - a file in an exacting format over a query`, after the
paragraph that lists a field's layout (`width`, `align`, ...), before the paragraph on `ledger:`.

A `delimited` export quotes what must be quoted, or every value under `quoting: all`. A field may
decide for itself with `quote: true` (every present value quoted) or `quote: false` (quoted only when
it must be), whatever the export declares. This allows text in quotes and numbers bare in one record,
as an authority's file often requires. A quote character inside a quoted value is doubled.

`endOfFile:` on a `fixedWidth` or `delimited` export is text written once after the last record's line
ending, for example the CTRL+Z an authority's file must end with (`endOfFile: "\x1A"`).

> **Normative.**
> A field's `quote:` MUST override the export's `quoting:` for that field. Under `quote: false`, a
> value holding the delimiter, the quote character, a carriage return or a line feed MUST still be
> quoted. A quote character inside a quoted value MUST be doubled. An absent value MUST be written
> empty, never as an empty quoted string.
>
> `endOfFile:` MUST be written exactly once, after the line ending of the last record, including when
> no record was written. It MUST NOT be quoted and MUST NOT be followed by a line ending. It MUST be
> encoded in the export's encoding, and the run's checksum MUST cover it. It MUST NOT be counted as a
> record.
>
> `quote:` outside a `delimited` export, `quote: true` where the export's `quote` is empty, and an
> `endOfFile:` that is empty, declared on an `xml` export, or not representable in the export's
> encoding MUST each be rejected as authoring errors.

## DSL index

| Construct | What it does |
| --- | --- |
| [`exports` field `quote` / `endOfFile`](#exports--a-file-in-an-exacting-format-over-a-query) | a delimited field quoted always or only when it must be, whatever the export's `quoting`; text written once after the last record, such as CTRL+Z |
