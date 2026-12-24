# A dashboard in sections - `section:`, `order:` and `size:` on a widget, and `kind: chart`

- **Status:** released in [1.20](../versions/1.20.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/8916
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9092

## The problem

The dashboard has no structure an author controls. Every widget lands on one page in the order the
generator happens to read it, a tile's width is whatever the generator decides, and the only lever
on a report is `dashboard: true | false`. A finance model with a dozen reports produces one long
wall of tiles; an application built from several models in one shared shell produces a longer one,
where the receivables figures of one model sit between the hours of another.

There is also no way to put a report's chart on the dashboard. A `widget` shows a number or the
first rows of a table; a report that exists to be looked at as a chart - revenue per month - has no
tile that shows it.

## The proposed shape

```yaml
reports:
  - name: OverdueInvoices
    source: Invoice
    dimensions: [number, customer.name, due, balance]
    filter: "due <= CURRENT_DATE AND balance > 0"
    widget: { kind: count, label: Overdue Invoices, section: Receivables, order: 10 }

  - name: AgedReceivables
    source: Invoice
    dimensions: [customer.name]
    measures: ["sum(balance)"]
    widget: { kind: list, limit: 5, section: Receivables, order: 11, size: full }

  - name: MonthlyRevenue
    source: Invoice
    dimensions: ["month(date)"]
    measures: ["sum(total)"]
    chart: bar
    widget: { kind: chart, section: Finance, order: 20, size: wide }

widgets:
  - { name: SystemHealth, kind: kpi, url: /custom/health.js, section: Operations, order: 90 }
```

## Expected behaviour

- The dashboard is divided into **sections**, one per distinct `section:` value, presented as tabs
  (or an equivalent switch between sections). A single section needs no tabs.
- Sections are ordered by the lowest `order` of their widgets; sections with equal or no `order`
  follow in the order they first appear in the document.
- Inside a section, the number tiles (`count`, `value`, a custom `kpi`) come first, then the content
  tiles (`list`, `chart`, a custom `page`), each group in `order`; widgets without `order` follow the
  ordered ones in the order they are written.
- `size:` overrides how wide a content tile is drawn: `narrow`, `wide`, or `full` - a row of its own.
  Without it the generator sizes the tile by what it shows.
- `kind: chart` shows the report's declared chart in a tile.
- **No section, no tile.** A widget without `section:` is not shown, and a report without a widget
  is not shown at all. The generator reports a widget without a section when it generates, as a
  warning, not an error.
- Where several models contribute to one shared shell, sections of the same name are one section:
  the shell's Receivables tab holds the Receivables widgets of every model.

## Edge rules

- `section` is a non-blank string, `order` an integer, `size` one of `narrow`, `wide`, `full`.
- `size` is rejected on a number tile (`kind: count`, `kind: value`, a custom `kind: kpi`): a number
  tile always takes its share of the row of number tiles.
- `kind: chart` is rejected when the report declares no `chart:`, and with `at:` (which pins a
  `value` widget only).
- The report key `dashboard:` is removed and rejected, naming its replacement (a `widget:` with a
  `section:`).
- A generator may advise when a section grows past what a screen holds (more than 8 number tiles or
  more than 6 content tiles, say) - advice, never a rejection.

## Prior art / workarounds

`dashboard: false` to hide a report; nothing to group, order or size tiles; a custom `page` widget
embedding a hand-written page to show a chart. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9092.

## Specification text

**Anchor:** Read surfaces > reports > *Dashboard KPI widgets*: add the `kind: chart` bullet after
the `kind: list` bullet, and replace the section's closing sentence ("Declaring any widget replaces
the automatic per-entity count tiles; `dashboard: false` hides both tiles for a report.") with the
sentence below. Then a new subsection *Dashboard sections — `section`, `order`, `size`* follows
*widgets — custom dashboard tiles*, before *view — calendar, range, slots*; the widgets example in
*widgets — custom dashboard tiles* gains `section: Operations` on both entries.

The new bullet:

- `kind: chart` — the report's declared `chart`, drawn in a tile. The report must declare `chart:`.

The replacement sentence:

Only a widget puts a report on the dashboard, and only inside its `section` (see
[Dashboard sections](#dashboard-sections--section-order-size)).

#### Dashboard sections — `section`, `order`, `size`

Every widget — a report's `widget` and a top-level `widgets` entry — names the dashboard section it
belongs to, and may say where in the section it goes and how wide it is:

```yaml
reports:
  - name: OverdueInvoices
    widget: { kind: count, label: Overdue Invoices, section: Receivables, order: 10 }
  - name: MonthlyRevenue
    chart: bar
    widget: { kind: chart, section: Finance, order: 20, size: wide }
widgets:
  - { name: SystemHealth, kind: kpi, url: /custom/health.js, section: Operations }
```

The dashboard shows one section at a time, ordered by the lowest `order` of their widgets and then
by first appearance. Inside a section the number tiles (`count`, `value`, `kpi`) come first, then the
content tiles (`list`, `chart`, `page`), each in `order`, the unordered ones after them as written.
`size` overrides a content tile's width: `narrow`, `wide`, or `full`, a row of its own. A widget
without a `section` is not shown, so a model can carry a widget no dashboard displays yet. In a
shared shell, same-named sections of different models are one section.

> **Normative.**
> `section`, when present, MUST be a non-blank string; `order` MUST be an integer; `size` MUST be one
> of `narrow`, `wide`, `full`. `size` on a widget of kind `count`, `value` or `kpi` MUST be rejected.
> A widget of kind `chart` MUST be rejected when its report declares no `chart`, and when it
> declares `at`. A report declaring `dashboard` MUST be rejected, the message naming `widget` with a
> `section` as the replacement.
> A generator MUST NOT show on a dashboard a report that declares no widget, nor a widget that
> declares no `section`, and SHOULD report such a widget at generation as a warning, not an error.
> It MUST present the widgets of one `section` together and apart from the others' (as tabs or an
> equivalent), order the sections by the lowest `order` among their widgets and then by first
> appearance in the document, and order a section's number tiles before its content tiles, each by
> `order` with unordered widgets after the ordered ones in document order. A content tile of `size:
> full` MUST occupy a row alone. Where several models contribute to one shell, sections of equal
> name MUST be presented as one.

## DSL index

| Construct | What it does |
| --- | --- |
| [`widget.section` / `widgets[].section`](#dashboard-sections--section-order-size) | the dashboard section (tab) a tile belongs to; without one the tile is not shown |
| [`widget.order` / `widgets[].order`](#dashboard-sections--section-order-size) | a tile's place in its section, and the section's place among the tabs |
| [`widget.size` / `widgets[].size`](#dashboard-sections--section-order-size) | a content tile's width: `narrow`, `wide`, or `full` (a row of its own) |
| [`widget.kind: chart`](#dashboard-kpi-widgets) | the report's chart as a dashboard tile |
