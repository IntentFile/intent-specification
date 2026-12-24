# The Intent File Specification 1.25 — Widgets, views and printable documents

[Table of contents](README.md) · previous: [Reports](reports.md) · next: [Declarative glue and the event axis](glue-and-events.md)

### widgets — custom dashboard tiles

The dashboard's escape hatch, when the report machinery cannot express the content:

```yaml
widgets:
  - { name: SystemHealth, kind: kpi,  url: /custom/health.js,          icon: activity, section: Operations }  # a number from a REST endpoint
  - { name: SalesFunnel,  kind: page, url: /custom/funnel/index.html,                   section: Operations }  # an embedded HTML page
```

`kind: kpi` (default) renders a number tile whose value comes from the developer's REST endpoint; `kind: page` embeds the page in a tile. The `url` must be a same-origin path.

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

### view — calendar, range, slots

`view:` (with a `calendar:` / `slots:` descriptor) places an entity's records on a time surface:

```yaml
- name: DayAllocation
  view: calendar                          # a month / week calendar of records
  calendar: { start: day, title: note }   # start (date/timestamp) required; end/title/color optional
- name: VacationRequest
  view: range                             # from-to bars (a leave calendar)
  calendar: { start: fromDate, end: toDate }
- name: Appointment
  view: slots                             # a slot-picker booking page
  slots: { start: startTime }
```

`view: calendar` is also expressible as the role alias `function: Calendar`.

#### slots — the booking window, and what the server enforces

The slots descriptor names the start a booking is placed on and, optionally, the window it may be
placed in:

```yaml
- name: Appointment
  view: slots
  slots:
    start: at                       # required: the date / timestamp field a booking starts at
    open: "09:00"                   # the first slot of a day
    close: "18:00"                  # the end of the day's slots, exclusive
    step: 30                        # the slot length in minutes, counted from open
    disabledDays: [0, 6]            # weekdays without slots, Sunday = 0
    resource: Employee              # optional: a to-one relation a slot is booked per
    title: customer                 # optional: what a booked slot reads as
```

The window draws the slot picker, and it is also a rule on the records. A create or an update
whose start falls on a disabled weekday, outside `open`..`close`, or off the `step` grid counted
from `open` is refused, as is one whose start another row already holds. Booked means what the
picker shows: every row at that start, whatever its status - a cancelled booking keeps its slot
until it is deleted or moved. `resource:` narrows the booking to rows with the same value of that
relation, so one slot can be booked once per employee or per room; an empty value matches an empty
value. Without `resource:` a slot is booked once, whoever holds it.

An update is checked only for what it changes - the window when the start moved, the booking when
the start or the resource changed - so a booking left where it is never collides with itself, and a
row stored before the window was declared stays editable. The window is read in the time zone the
request names, and in the server's when it names none; the booked check compares instants. As with
ungated [checks](checks.md#checks--declarative-validations), a system write - a create-from, an import, a
schedule, a process step - is not held to the window.

> **Normative.**
> `open` and `close` MUST be `HH:MM` times and `step` a whole number of minutes of at least 1;
> `resource` MUST name a to-one relation of the entity; each violation MUST be reported as an
> authoring error. On a `timestamp` start, a conforming generator MUST refuse every user write -
> on every surface that writes the entity - whose start falls on a `disabledDays` weekday, before
> `open`, at or after `close`, or off the `step` grid counted from `open` with zero seconds, with a
> 400 and a translatable message under the entity's checks carrying `{open}`, `{close}` and
> `{step}`; and MUST refuse with a 409 a write whose start another row already holds - every row,
> whatever its status, or with `resource:` every row with the same value of that relation, an empty
> value matching an empty value. An update MUST be checked against the window only when its start
> changed, and against the booking only when its start or its resource changed. The window MUST be
> read in the time zone the request names, falling back to the server's; the booking MUST be
> compared by instant. A `date` start MUST NOT be checked. System writes are exempt.

> **Normative.** A write whose start another row already holds MUST be refused as a conflict (409
> where the surface is HTTP) in the language of the refused request, naming the start field as the
> refused one.

> **Normative.** A refusal of the slot window MUST name the entity, and the resource a slot is
> booked per, by their labels in the language of the refused request - never by an identifier.

A booked slot reads as its booking's `title`, as an event on a calendar reads as its
`calendar.title`: a field's value, or for a to-one relation the label of the record it refers to.
Where the title is empty or its label cannot be read, the slot reads as the entity and the record's
identity. Without `title:`, the entity's one required to-one relation other than `resource` is the
title; with none or several there is none.

> **Normative.**
> `slots.title`, when present, MUST name a declared field or a to-one relation of the entity, and
> a violation MUST be reported as an authoring error. A conforming generator MUST label a booked
> slot with the booking's title - for a to-one relation the referenced record's display label, never
> its key - and MUST fall back to a label naming the entity and the record's identity when the
> title is empty or cannot be resolved. When `title` is absent and the entity declares exactly one
> required to-one relation other than `resource`, a generator MUST use that relation as the title.
> `title` MUST NOT change which writes the window or the booking check refuse.

#### A view adds a page

`view: calendar`, `view: range` and `view: slots` **add** a page; they never take one away. The entity keeps the page family its structure already implies — a list, a master-detail, or a document editor — and the view joins it:

| Route | Page |
| --- | --- |
| `/<Entity>` | the calendar, or the slot picker |
| `/<Entity>/list` | the entity's own browse page (list / master / document list) |
| `/<Entity>/create`, `/<Entity>/<id>/edit` | the entity's own editor |

Both browse pages offer a switch to the other, and choosing a day, an event or a free slot opens the entity's own editor. So a document master may be browsed on a calendar — or booked from a slot picker — and still be edited as a document, with its line items, printing and workflow tasks intact: declaring a view never costs an entity its editing surface. A picker is how a record is *created*; the list or document page is how it is worked with afterwards, and an author needs both.

#### A document's line items on a calendar

When the entity declaring `view: calendar` is a document's **line-items** child, the document's items pane *is* the calendar instead of the row grid — the shape for a day-grained line, such as a booked day or an allocated hour:

```yaml
- name: Roster
  function: Document
- name: RosterItem
  function: DocumentItem
  view: calendar
  calendar: { start: day, title: Person }
  fields:
    - { name: day,   type: date, required: true }
    - { name: hours, type: decimal, precision: 18, scale: 2 }
```

The document keeps its header, totals and printing; only the items pane changes. Clicking an event edits that line, clicking an empty day adds one with that date filled in. A line-items child cannot be both a calendar and a chat thread (`documentItemsLayout: chat`) — the two claim the same pane, and declaring both is an error.

### documentItemsLayout: chat — conversation threads

A document master can render its line-items child as a chat thread (message bubbles + a composer) instead of an editable items table — support cases, tickets, comment threads. The header, status pill, workflow tasks and print stay as in a normal document:

```yaml
- name: Case
  function: Document
  documentItemsLayout: chat
- name: CaseMessage
  function: DocumentItem
  audit: true                                    # the bubble author + timestamp come from audit
  fields:
    - { name: body,     type: text,    messageBody: true }      # the bubble text (exactly one)
    - { name: internal, type: boolean, messageInternal: true }  # an internal memo (hidden from partners)
```

### Printable documents

Every document (header-items) master — one with an `*Item` composition child — gets a **printable document template** on *Generate*, written in a small layout language and rendered to a document on demand from the entity's own data.

```
doc/Templates/<Entity>/Print/en/standard.print
```

The template is a tree of layout tags (`page`, `header` / `footer`, `section` / `stack`, `row`, `field`, `text`, [`image`](#images--image-src), a `table` bound to the items, `total`, `line`, and `if`), with values as placeholders:

```text
{{document.<Property>}}            the document's own field
{{document.<Relation>}}            a to-one relation's display label
{{document.<Relation>.<Field>}}    a field of a related record
{{<Property>}}                     a line-item field (inside a table bound to the items)
```

> **Normative.**
> The print template is written **create-if-absent** and never regenerated over. A printed document is a formatted, audited artefact you adapt by hand, and a newly added model field must not silently appear on an already-designed document.

To add a language, add a file under a sibling language folder (`.../Print/bg/standard.print`); the print action asks which to use when several exist.

The chosen language selects the template **and** the language the document's data is read in, so a document rendered in one language is in that language throughout — see [a render reads in its own language](data-and-naming.md#a-render-reads-in-its-own-language). The same holds wherever a render's language is declared rather than chosen: the language a [versioned copy](field-behaviour.md#attachments-and-snapshots) is minted in, and the `language:` / `languageFrom:` of a [notify block that attaches one](notify.md#the-notify-block--and-attach-print-sending-the-document-itself).

#### What a relation is printed by

`{{document.<Relation>}}` and a relation column in a table bound to the items print the target of a
to-one relation by its **label**: the one text the application shows that target by wherever a
relation is displayed. It is, in this order: the target's `label:` expression; else its `name` field;
else its `function: DocumentTitle` field; else its first string field that is not a `text` field.
Where the target has neither a `label:` nor a `name` field, the first entry of the relation's `show:`
that is a field of the target comes before the last two steps. A field that is `sensitive` or limited
by `visibleTo` is not used for the last two steps, because a printed document is read by people it is
withheld from.

> **Normative.**
> A generator MUST label a to-one relation's target in a printed document by the same property it
> labels it by on screen, except that a `sensitive` or role-restricted field MUST NOT be the
> fallback label, and MUST NOT print the target's key in its place. A relation whose target resolves
> no label MUST be left out of the generated print template, and the generation MUST report it,
> naming the document, the relation and what would label the target. A relation to a target of
> another model is labelled by the model that owns it.

#### Alternative operands in a placeholder

A placeholder may list several paths separated by `|`; the first one resolving to a non-blank value
is rendered, left to right:

```text
<field label="Customer">{{document.Customer.NameLocal|document.Customer.Name}}</field>
```

This is the fallback an optional twin field needs. A record carrying a locally registered name beside
its canonical one has one filled or both, and a template that had to name a single field printed a
hole in the document for every record with the other one.

> **Normative.**
> Every operand MUST resolve by the same rules as a single path, including row-scope resolution
> inside a table or a row-expanding node.
> A value counts as blank when it is null, missing, or whitespace-only.
> The LAST operand MUST be rendered whatever it resolves to, so that a single path is the
> one-operand case of the rule and a placeholder whose operands are all blank renders empty - exactly
> as an unresolved single path does.
> Any number of operands is allowed. An operand is a path, optionally followed by a format pattern
> after its first colon (see [a format pattern on a placeholder operand](#a-format-pattern-on-a-placeholder-operand));
> it is never a literal or an expression.
> A template using this syntax rendered by an implementation that predates it MUST NOT fail to parse.

#### A format pattern on a placeholder operand

An operand may carry a format pattern after its first colon, saying how the value it resolves to is
written:

```text
<column width="*" align="right" label="PRICE">{{Price:#,##0.00}}</column>
<text align="right">Date: {{document.Date:dd.MM.yyyy}}</text>
<text>{{At:HH:mm}}</text>
<text>{{A:0.00|B:#,##0.00}}</text>
```

The renderer cannot know that a whole figure is money whose scale was lost on the way in, nor which
date convention a document's readers expect; the author knows, and says so per placeholder. A number
formats through a decimal pattern - grouping and fraction digits - and a temporal value, or the ISO
date or date-time text a feeder emits for one, through a date-time pattern. This is the pattern
language [`fileName`](#naming-the-rendered-file--filename)'s `{field:pattern}` token already uses for dates.

> **Normative.**
> The FIRST colon in an operand separates the path from the pattern; the path is everything before
> it, the pattern everything after it with surrounding whitespace trimmed. A path never contains a
> colon, so `{{At:HH:mm}}` is the path `At` with the pattern `HH:mm`. An empty pattern is no pattern.
> A pattern applies to the value the operand resolves to, after the ordinary path and row-scope
> resolution and after a related record has been reduced to its display label.
> A value that is a number - whole numbers included - MUST be written through the pattern as a
> decimal pattern. A value that is a date, a date-time or an offset date-time, or text in the ISO
> date / date-time form, MUST be written through the pattern as a date-time pattern.
> A value of any other shape, and a value that cannot satisfy the pattern it is given - a malformed
> pattern, a pattern of the wrong kind, a pattern asking for a field the value does not carry - MUST
> render exactly as it would with no pattern. A pattern MUST NOT make a render fail, and MUST NOT
> surface a raw placeholder or an error in the rendered document.
> An operand with no pattern MUST render exactly as before this construct; an existing template
> renders unchanged.
> The pattern is per operand and composes with alternative operands: each operand carries its own
> pattern or none, blankness is judged on the text the operand renders, and the last operand renders
> whatever it holds.
> The pattern fixes the positions of grouping and of the decimal mark; the SYMBOLS written for them,
> and the words a date-time pattern produces for month and day names, are an implementation constant
> that MUST be documented and MUST NOT vary between renders or with the render language. The
> reference form is locale-neutral: a space as the grouping separator, a dot as the decimal mark.
> A template using this syntax rendered by an implementation that predates it MUST NOT fail to parse.

#### Row filtering — `filter` / `match`

One collection often has to render into several purpose-grouped tables: a payslip prints earnings beside deductions from the same fiche lines, a journal entry its debit side next to its credit side, a VAT summary the same items grouped per rate. The line items carry the discriminator (a kind, a side, a rate group); `filter` / `match` let a table select on it:

```text
<row gap="16">
    <stack>
        <text style="subtitle">Earnings</text>
        <table source="items" filter="Kind" match="BASE | ENTRY">
            <column width="3*" label="Earning">{{Name}}</column>
            <column width="*" align="right" label="Amount">{{Amount}}</column>
        </table>
    </stack>
    <stack>
        <text style="subtitle">Deductions</text>
        <table source="items" filter="Kind" match="CONTRIBUTION | TAX">
            <column width="3*" label="Deduction">{{Name}}</column>
            <column width="*" align="right" label="Amount">{{Amount}}</column>
        </table>
    </stack>
</row>

<if source="status" match="POSTED | SENT">
    <text>Final document</text>
</if>
```

- **`filter="<path>"`** on a `table` (or a row-expanding `for`) names a path resolved **in each row's own scope**. Without `match`, a row is kept when the resolved value is truthy.
- **`match="A | B"`** lists accepted literal values, `|`-separated, surrounding whitespace trimmed. A row is kept when the resolved value's string form equals one of the literals.
- **`match` on an `if`** compares the node's resolved `source` against the listed literals instead of testing truthiness.

> **Normative.**
> A filtered `table` renders its column definitions unchanged and one row per kept element, in source order; elements failing the filter are skipped entirely. A filtered `for` expands its children only for the kept elements. An unresolved or null filter value never matches a `match` list, and is falsy without one. Comparison is by the value's plain string form (numbers by their canonical rendering, booleans as `true`/`false`) — no coercion beyond that, no operators, no expressions. `filter` absent renders every element; `match` without `filter` on a `table`/`for` has no effect; an empty `match` is treated as absent; `match` on an `if` without a `source` keeps the children hidden. A template using these attributes rendered by an implementation that predates them MUST degrade to rendering all rows — unknown attributes are ignored, never a parse failure.

#### Naming the rendered file — `fileName`

A document is rendered to a file in two places - the versioned copy a
[`function: Snapshot`](field-behaviour.md#attachments-and-snapshots) child mints, and the copy a
[notify block](notify.md#the-notify-block--and-attach-print-sending-the-document-itself) attaches. Both accept
a `fileName` pattern: literal text and `{token}` interpolations over the record being rendered.

```yaml
    fileName: "{number}_{date:yyyyMMdd}_{customer.shortName|customer.name}"
```

| Token | Renders |
| --- | --- |
| `{field}` | a field of the rendered record |
| `{relation.field}` | a field of a one-hop to-one relation of it |
| `{field:pattern}` | a date or timestamp field in the given date-format pattern |
| `{A\|B}` | the first non-blank of the listed operands, left to right |
| `{Version}` | the copy's version (a snapshot only) |

Paths use the authored field and relation names - the same vocabulary a notify `subject` interpolates.
A snapshot's pattern resolves against its **document master**; a notify block's against the record
that block renders - for a [report attachment](notify.md#the-notify-block--and-attach-print-sending-the-document-itself),
which renders no record, against the record the message is about, a one-hop `relation.field` included.

> **Normative.**
> An interpolated value MUST be sanitized before it enters the name: trimmed, internal whitespace
> collapsed to a single separator, and characters the storage or transport cannot carry removed.
> Non-ASCII characters MUST be preserved - whether a name is transliterated is an application's data
> convention, not the format's.
> Literal text between tokens MUST be emitted verbatim: the author owns the separators.
> A token whose value is blank renders empty. A token naming a field or relation the entity does not
> have MUST be rejected at authoring time, not rendered empty - a silently dropped token produces
> exactly the indistinguishable names this construct removes.
> A pattern that interpolates nothing, has unbalanced or nested braces, applies a date format to a
> field that is not a date or timestamp, carries a format the implementation's formatter rejects, or
> names a multi-hop path MUST be rejected.
> `{Version}` MUST be rejected where no version exists. A snapshot pattern that does not place it
> MUST have the version appended: two versions of one copy MUST NOT share a name.
> On a notify block `fileName` requires an `attach` - a message with no attachment has no file to
> name. Where the attached document is rendered once for a whole fan-out, only fields of that record
> are readable, a relation hop MUST be rejected.
> Absent a pattern, an implementation supplies a default, and the SAME default for both renders; a
> document's own number is used where it declares one. Absent a pattern, a report attachment MUST be
> named after the report and the identity of the record the message is about - a mailbox of statements
> is self-describing only when each one names its recipient; a document's own number does not exist
> for a report.

#### Images — `<image src>`

A template places a picture with `image`. Its `src` names a stored file, and the file is read and
embedded when the document is rendered - so the issuer's logo, a stamp or a signature reaches every
rendered copy of the document:

```text
<image src="Templates/Print/logo.png" width="120"/>
<image src="{{document.Signature.StoragePath}}" height="60" align="right"/>
```

The shape of `src` says what it is:

| `src` | resolution |
| --- | --- |
| a bare path | a file in the application's file store, relative to the store's root - on a shared deployment, the tenant's own store |
| a placeholder | resolved by the ordinary placeholder rules, then read as a `src` of the resulting shape - `{{document.<Relation>.StoragePath}}` renders the file of a [`function: Attachment`](field-behaviour.md#attachments-and-snapshots) row reached through a to-one relation |
| a `scheme:` URI | emitted as written and never read - a `data:` URI already carries the image inline |

`width` / `height` are resize hints; one alone scales the image proportionally, neither sizes it to
its content. `align` applies as on any block. A generated template carries one shared logo slot,
`Templates/Print/logo.png`, in its header - one path for the whole application, since a company has
one logo, not one per document - so branding a deployment is a single upload to the file store, or
a single `doc/Templates/Print/logo.png` shipped with the project. A logo is per-tenant branding, not
record data: the format has no key that names one.

> **Normative.**
> A conforming implementation MUST resolve `src` at render time, within the scope and authorization
> of the caller the render runs for, and MUST embed the file's bytes into the rendered document. The
> rendered document MUST be self-contained: no image in it may be fetched after the render, by any
> party. The three renders of a document - the interactive print, a [versioned copy](field-behaviour.md#attachments-and-snapshots)
> and the document a [notify block attaches](notify.md#the-notify-block--and-attach-print-sending-the-document-itself) -
> MUST embed the same image from the same template.
> `src` MUST be trimmed. A value beginning with a URI scheme (a letter followed by letters, digits,
> `+`, `-`, `.`, up to a colon) MUST be emitted unchanged and MUST NOT be read. Any other value is a
> path relative to the file store's root; a path with a `..` segment MUST be refused.
> Only a file whose media type is `image/<subtype>`, matched in full, may be embedded. An
> implementation MUST bound the size of an embedded file, checking the bound before reading and while
> reading.
> Every failure - an absent or blank `src`, an unresolved placeholder, a missing file, a refused path,
> a file that is not an image, a file over the bound, a store that cannot be read - MUST render
> nothing: no block, no space, no placeholder, and the render MUST succeed as if the tag were absent.
> The cause MAY be reported in the implementation's diagnostics, never on the document.
> Only an absolute measurement is a resize hint; a percentage or fraction weight on an `image` MUST be
> ignored.
> A placeholder in `src` MUST resolve by the same rules as a placeholder in text, including
> alternative operands and row scope.
> The generated scaffold MUST carry the shared logo slot unconditionally; a generator MUST NOT make
> its presence depend on the file existing at generation time.
> The format has no key that names a logo or an image on a model: `attachments.roles` and
> `kind: image` MUST be rejected as unknown.
> A template using `image` rendered by an implementation that predates it MUST NOT fail to parse.
