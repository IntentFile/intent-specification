# The Intent File Specification 1.25 — Integrations, inbound, outbound, imports and exports

[Table of contents](README.md) · previous: [Schedules](schedules.md) · next: [Roll-ups, aggregates and settlements](totals.md)

### integrations — outbound HTTP

Tell another system on an event.

```yaml
integrations:
  - { name: pushNewOrder, event: { onCreate: Order }, method: POST, url: "@config:WAREHOUSE_URL" }
```

The `@config:KEY` sugar resolves to a configuration lookup, so endpoints and secrets stay out of the source.

#### payload — the declared envelope

Without a `payload`, the request body is the record as stored. That is only right when the receiver accepts the entity, and it has a cost even then: every column becomes part of a public contract, so adding a field silently changes what the outside world receives. A real integration contract is usually an *envelope* — a type, a version, an idempotency key, a timestamp, an identifier of the sender — which no arrangement of entity columns can produce.

`payload` declares that envelope, key by key:

```yaml
integrations:
  - name: requestUserAssignment
    event: { onCreate: UserInvitation }
    method: POST
    url: "@config:ASSIGNMENT_URL"
    payload:
      type: "user.assignment.requested"     # literal
      version: 1
      messageId: "{uuid}"                   # minted per message
      tenantId: "{tenant}"                  # execution context
      appId: "@config:APP_ID"               # configuration
      email: email                          # a field of the record
      role: role.name                       # one hop off a to-one relation
      requestedAt: "{now}"
```

The value forms are the ones [`notify`](notify.md#notifications) resolves, limited to a single hop, deliberately borrowed rather than invented: a **literal**, a **direct field**, or a **one-hop `relation.field`** of a to-one relation, which the generated sender reads from the related record it loads once. `@config:KEY` reads the configuration, as it does in `url`.

The **context tokens** are a closed set of four:

| token | value |
|---|---|
| `{uuid}` | a fresh identifier, minted per message — the idempotency key a receiver deduplicates on |
| `{now}` | the send time, as an ISO-8601 instant |
| `{tenant}` | the tenant the send runs for |
| `{user}` | the user behind the change that raised the event |

> **Normative.**
> A `payload` value MUST be one whole value in one of the declared forms. Interpolated text (`"Order {id} placed"`), a nested object and a list are NOT payload values and MUST be reported as authoring errors — a payload is a contract, not a template.
> A path MUST resolve at most one hop; `a.b.c` MUST be rejected.
> An unknown context token MUST be an authoring error, never an empty value in a sent message.
> A `payload` MUST be rejected on a method that carries no request body.
> Keys MUST be sent in the order they were declared.
> A bare word that names no field and no to-one relation of the record is a **literal** — the only way to carry a one-word constant. A value braced as `"{name}"` is a reference and MUST resolve.

Three value forms and four tokens is the cap, and the cap is the point: it expresses a frozen contract without the construct becoming a transformation language. A payload that needs more than this is an algorithm, and belongs in a hand-written handler — the honest hand-off named in [the scope boundary](overview.md#the-scope-boundary).

### inbound — arrivals from outside

Another system tells us — a JSON record shaped like the entity, ingested into it. What differs between the three forms is only **where the record arrives**; the action is the same `create`.

```yaml
inbound:
  # HTTP — an endpoint the other system posts to
  - { name: leadHook,  path: /webhooks/lead, create: Lead }
  # message — every record arriving on a queue (point-to-point) or a topic (broadcast)
  - { name: leadQueue, source: { queue: leads.inbound }, create: Lead }
  - { name: leadFeed,  source: { topic: crm.leads }, create: Lead }
  # file — every file dropped into a folder, polled on the cron
  - { name: leadDrop,  source: { folder: /data/inbox/leads, cron: "0 */5 * * * ?" }, create: Lead }
```

> **Normative.**
> An `inbound` entry declares **exactly one arrival**: a `path` (HTTP) or a `source` naming exactly one of `queue` / `topic` / `folder`; declaring both, neither, or two channels is an error. The ingested record MUST be saved through the entity's ordinary write path, so validations, translations and the create event behave exactly as for any other write — the arrival is a transport, not a second data path. A `folder` source is **polled**, not watched, so its `cron` is required (and is an error on the other sources); a file MUST hold either one record or an array of them, MUST NOT be read while it is still being written, and MUST leave the drop folder once read — successfully ingested and rejected files kept apart — so that no file is ever ingested twice and a rejected one stays inspectable. Conversation-shaped transports (acknowledgements, retries with backoff, certificates) are out of scope by design; see [the scope boundary](overview.md#the-scope-boundary).

On a deployment shared by tenants, a dropped file belongs to one of them, and the folder says which.

> **Normative.**
> Where a deployment serves several tenants, a `folder` source MUST be read once per tenant, and each
> tenant MUST read only its own folder: the deployment's default tenant the declared folder, every
> other tenant the folder `tenants/<tenant id>` under it. A file MUST be ingested into the tenant whose
> folder it was read from, and into no other. A tenant whose id cannot name a single folder MUST read
> nothing, and the implementation MUST report it.

#### Reading an arrival as an envelope — `accept` / `map`

An arrival may declare how its payload is **read**. Without these keys the payload is the record; with
them it is an envelope, which is what an integration contract normally is.

```yaml
inbound:
  - name: userAssignments
    source: { queue: "user-assignment-requests" }
    accept: { type: user.assignment.requested, version: 1 }
    create: TenantUserAssignment
    map:
      messageId: messageId
      seats:     seatCount
      tenant:    { lookup: Tenant, by: tenantId, from: tenantId }
```

`accept` gates the arrival on the envelope keys it names. `map` fills a property of `create` from an
envelope key, or — given `{ lookup, by, from }` — from the record of another entity that a **business
key** identifies: the envelope carries a name, the entity stores a reference.

> **Normative.**
> `accept` and `map` are independent, both optional, and both valid on every arrival — they describe
> the payload, not the transport. An arrival declaring neither behaves exactly as one specified before
> them.
>
> A message matching every key of `accept` is ingested. A message that does not match MUST be
> acknowledged and ignored, with a diagnostic; it MUST NOT be failed, since redelivery cannot change
> the outcome. `accept` values are scalars.
>
> Each key of `map` MUST name a field or a to-one relation of `create`, or — as a collection, below — a
> one-to-many relation of `create` whose target is a composition child of it; the entity's key MUST NOT be
> mapped, being assigned on creation. A value is an envelope key, or a lookup declaring exactly
> `lookup`, `by` and `from`, and optionally `onMissing`. A lookup MUST fill a to-one relation, `lookup` MUST name that relation's
> target, and `by` MUST name a field of the target that identifies at most one record — a field
> declared unique, or the target's key — and one that a business key can travel as, namely text or an
> integer. A generator MUST refuse a `by` that does not, rather than resolve a lookup that could match
> several records.
>
> `by` and `from` MAY instead be lists of the same length, at least two, paired by position: a
> **composite lookup**. Each element of `by` names a field of the target, or a one-hop
> `relation.field` - a to-one relation of the target, declared in the same model, and a field of
> that relation's target held to the rule above. The target properties the elements name - the
> field, or the relation of a `relation.field` - MUST be exactly the fields of one composite
> [`unique`](field-behaviour.md#unique--a-business-key-over-more-than-one-field) declared on the target, in any order;
> a generator MUST refuse any other combination. A list of one, lists of unequal length, a property
> named twice, a `from` element `"."` and a hop of more than one relation MUST be rejected.
>
> The lookup matches the one target record whose every part equals the envelope's value, a
> `relation.field` part through the record its value identifies. An absent envelope key, a part that
> identifies no record, and a combination no target record carries are each a lookup matching none,
> reported with every value of the combination. A composite lookup is valid wherever a lookup is, and
> everything said of a lookup's miss applies to it as a whole.
>
> A lookup matching exactly one record fills the relation. A lookup matching none MUST reject the
> arrival, reporting the unresolved value; it MUST NOT store the record with the relation unset. A key
> declared with no value at all — in either block — MUST be reported as an authoring error rather than
> read as an empty one.
>
> A lookup MAY declare `onMissing`, the disposal of a message whose lookup resolves nothing - the
> envelope lacks the key it reads, or no single record matches. With `drop`, the default, the
> rejected message MUST be acknowledged. With `deadLetter`, the delivery MUST be failed, so the
> channel's redelivery and dead-letter handling apply; a redelivery that resolves the lookup MUST
> ingest the message as any other. Either way nothing of the arrival is stored. `onMissing` is valid
> only on an arrival with a `queue` or `topic` source - a `path` arrival answers its caller, and a
> `folder` arrival already keeps a rejected file apart - and its value MUST be `drop` or
> `deadLetter`; elsewhere, or with another value, it MUST be rejected.
>
> A mapped record MUST be saved through the entity's ordinary write path, exactly as an unmapped one
> is: mapping changes what the record is built from, never how it is stored.

On an at-least-once channel a message arrives more than once. An arrival may name the field that
identifies it, so that a repeat is recognised as one rather than refused by the store:

```yaml
inbound:
  - name: orders
    source: { queue: "shop.orders" }
    accept: { type: order.placed, version: 1 }
    create: Order
    dedupe: orderId
    map:
      orderId: orderId
      customer: { lookup: Customer, by: code, from: customerCode }
```

> **Normative.**
> `dedupe` MUST name a field of `create` that `map` fills from an envelope key, and that field MUST
> be declared `unique: true` and `required: true`; a generator MUST reject a `dedupe` that does not.
>
> After the `accept` gate and before any lookup is resolved, an arrival declaring `dedupe` MUST
> determine whether a record of `create` already holds the envelope's value for that field, converted
> as `map` converts it. When one does, the message is a **repeat**: it MUST be acknowledged and
> ignored, with a diagnostic naming the arrival, the field and the value, exactly as a message that
> does not match `accept` is, and it MUST NOT be failed. Nothing of it is stored, no create event is
> raised and no lookup is resolved. A `path` arrival MUST answer a repeat as it answers an `accept`
> miss (202); a `folder` arrival MUST skip the repeated record and move the file as it moves any
> other read file.
>
> The check does not replace the field's unique constraint: two deliveries that both pass it are
> still refused by the store, as without `dedupe`. An arrival declaring no `dedupe` behaves exactly
> as one specified before it.

#### An envelope array as composition children — collections

An envelope often carries a set: an order with its lines, a request with the items it applies to. A
`map` key naming a one-to-many relation of `create` whose target is a composition child takes a
**collection**, and the array becomes the master's children — one child per element, stored with the
master as one unit.

```yaml
inbound:
  - name: orders
    source: { queue: orders }
    create: Order
    map:
      orderNumber: orderNumber
      lines:
        from: lines
        max: 100
        map:
          quantity: qty
          product:  { lookup: Product, by: sku, from: sku }
      tags: { from: tags, map: { label: "." } }
```

`from` names the envelope key holding the array, `map` fills one child from one element, and `"."` is
the element itself, for an array of plain values.

> **Normative.**
> A collection declares exactly `from` and `map`, and optionally `max`. Its key MUST name a one-to-many
> relation of `create` whose target is a composition child of `create`, declared in the same model; at
> most one collection of an arrival fills a given child entity. `from` names an envelope key and MUST
> NOT be `"."`. `max`, when declared, is a whole number from 1 to 10 000.
>
> Each key of the collection's `map` MUST name a field or a to-one relation of the child, and MUST NOT
> name the child's key or its back-reference to the master, which is filled from the master the arrival
> creates. A value is an element key, `"."` — the element itself — or a lookup as above, whose `from` is
> an element key or `"."`. A collection MUST NOT combine `"."` with element keys, and MUST NOT contain a
> collection.
>
> Every element MUST be resolved before anything of the arrival is stored. The arrival MUST be rejected,
> with a diagnostic naming the collection and the element's position, when the key holds anything but an
> array, when an element is null or not of the declared shape (an object for element keys, a plain value
> for `"."`), when the array holds more than `max` elements, when an element lacks the key a lookup
> reads, or when an element lookup matches no record. A rejected arrival stores nothing.
>
> An element lookup MAY declare `onMissing` under the same rules; an element whose lookup resolves
> nothing disposes of the whole arrival by that lookup's `onMissing`. The other rejections listed
> here are not governed by `onMissing`.
>
> An absent or empty array creates no children. Elements are kept as sent: the construct removes no
> duplicate and promises no order.
>
> The master and its children MUST be stored as one atomic unit, each through its entity's ordinary
> write path: either every one of them is stored or none is, and a reaction to the master's creation
> MUST observe all of its children. A child the store refuses fails the whole arrival.

### outbound — departures on a queue or topic

The mirror of [`inbound`](#inbound--arrivals-from-outside): a record **leaves** on a messaging
channel when an event fires — the announcement another system consumes, under a name both sides
agreed on, declared in the model instead of hidden in a hand-written publisher:

```yaml
outbound:
  # the record's own representation, on a queue - one consumer takes each message
  - name: publishOrder
    event: { onCreate: Order }
    to: { queue: "orders.outbound" }

  # a declared envelope, on a topic - every subscriber receives it
  - name: announceActivation
    event: { onStepCompleted: { process: OrderApproval, step: activate }, when: "channel != internal" }
    to: { topic: "order-activations" }
    payload:
      type: "order.activated"
      version: 1
      messageId: "{uuid}"
      tenantId: "{tenant}"
      reference: number
      customer: customer.name
```

The entry binds to [the event axis](glue-and-events.md#the-event-axis--lifecycle-events-and-process-step-events) every
reacting block uses — entity lifecycle events and process-step events — and takes the same `when:`
guard. With no `payload:` the body is the record's own representation, exactly what an HTTP
integration forwards; with one, it is the [declared envelope](#payload--the-declared-envelope),
resolved by the same rules.

> **Normative.**
> `to:` MUST name exactly one of `queue` / `topic` — two channels are two departures wearing one
> name, none is a promise with nowhere to land; both are authoring errors, mirroring the arrival
> rule. The departure is published **after** the write it reacts to is persisted and is **not**
> transactional with it: a delivery failure MUST be recorded and MUST NOT fail the write — the rule
> the [notify block](notify.md#the-notify-block--and-attach-print-sending-the-document-itself) already sets.
> Ordering, exactly-once delivery and an outbox are NOT promised, and a conforming implementation
> MUST say so in its documentation rather than leave an author to assume otherwise. A declared
> payload MUST NOT be widened with fields the author did not name, and an unresolvable payload value
> MUST fail the departure at generation — emitting the record instead would put a different contract
> on the wire under the same name.

Two departures on the same event have no defined relative order, and neither do two events on the
same record. A destination name in the model is a name the application owns; whether two separate
deployments sharing one broker can meet on it is a property of the implementation's isolation, not
of the format — an implementation that renames destinations per tenant MUST document how an author
declares a destination that is a **contract with someone else**, because without that a departure is
unreachable from outside the deployment and the construct silently means less than it reads.
Conversation-shaped transports — acknowledgement protocols, request-reply correlation, backoff
policy — stay beyond [the scope boundary](overview.md#the-scope-boundary), as they are today.

### imports — a file uploaded into rows

A bank statement, a supplier's price list, a counterparty's remittance file: someone hands the
application a **file**, and its records become rows of an entity. That is neither a [seed](data-and-naming.md#seeds),
which is reference data loaded at publish, nor an [arrival](#inbound--arrivals-from-outside), which
carries a JSON record; a file has an encoding, a locale, a header line, and an answer owed to the
person who uploaded it twice.

```yaml
imports:
  - name: bankStatement
    into: StatementLine
    format: mt940
    map:
      statementId: statementId
      lineNumber:  lineNumber
      valueDate:   valueDate
      amount:      amount
      reference:   reference
      fileName:    _file
    duplicateKey: [statementId, lineNumber]

  - name: priceList
    into: PriceListLine
    format: csv
    csv: { separator: ";", decimal: ",", grouping: ".", dateFormat: dd.MM.yyyy,
           header: true, skipLines: 0, encoding: windows-1251 }
    map: { sku: SKU, price: Price }
```

`imports` is a **top-level** collection. It is unrelated to the entity-level `imports:` key, which
injects import lines into the generated data-access layer; an entry names the entity it fills with
`into:`, and an entity's own `imports:` keeps its meaning.

`format` is `csv`, `mt940` or `camt053`. A `csv` import describes its file under `csv:` -
`separator`, `decimal`, `grouping`, `dateFormat`, `timestampFormat`, `header`, `skipLines` and
`encoding`. `map` fills a field of `into` from one source per key: a CSV column, a term of the
statement vocabulary the `mt940` and `camt053` readers share (`statementId`, `lineNumber`,
`valueDate`, `amount`, `reference`, ...), `_line` - the record's position in the file - or `_file`,
the uploaded file's name. `duplicateKey` lists mapped fields of `into` that identify a row across
uploads.

> **Normative.**
> A conforming generator MUST offer, for each import, an upload open to the roles allowed to write
> the `into` entity, and an entry point a scheduled job or hand-written code can call with a file
> name and its content.
>
> The file MUST be decoded strictly in its declared encoding: a byte sequence the encoding cannot
> represent refuses the file, and nothing is ever stored with a substituted character. Every value
> MUST be converted strictly under the declared locale - the separator, the decimal and grouping
> marks, the date and timestamp patterns. A camt.053 document declaring a document type MUST be
> refused.
>
> The rows of one file MUST be stored as **one unit**: either every row is stored or none is. A
> value that cannot be read MUST be answered as a bad request (400), and a row whose `duplicateKey`
> the target already holds as a conflict (409); in either case nothing of the file is stored.
>
> `duplicateKey` MUST be enforced by the data store, as a
> [`unique`](field-behaviour.md#unique--a-business-key-over-more-than-one-field) key is, so that two simultaneous
> uploads of one file cannot both commit; the one that does not commit MUST be answered as a
> conflict, exactly as a later upload of the same file would be. A key over the same fields as a
> declared `unique`, or as another import into the same entity, is one constraint, not two.
>
> Every run MUST be recorded on the target's import ledger with the file name, the outcome, the row
> count and the error, if any. Hand-written code MAY react to an import once it is committed, over
> the rows it stored; a refused file reaches no such reaction.
>
> `into` MUST name an entity of the model; each key of `map` MUST name a field of `into`; each
> element of `duplicateKey` MUST name a field `map` fills; `format` MUST be one of the three values.
> Each violation MUST be reported as an authoring error.

An import fills fields only: a relation of `into` is not resolved from a value in the file. Signed
submission, a ledger surface beyond its list, and validation against an XML schema are beyond this
construct. A model declaring no `imports` is unaffected.

An import's refusals are worded as [an export's](#exports--a-file-in-an-exacting-format-over-a-query) are: in the language of the
refused request, saying first that nothing of the file was stored.

### exports — a file in an exacting format over a query

A VAT ledger for the tax authority, a payroll declaration, a ledger feed a bank consumes: a file
whose every byte position, character and checksum the receiver checks, filled from a query over the
model. The file is declared record by record and field by field, and every run is kept.

```yaml
exports:
  - name: SupplierDeclaration
    source: PurchaseInvoice
    format: fixedWidth
    encoding: windows-1251
    parameters: [{ field: issuedOn, op: between }]
    orderBy: [issuedOn, number]
    fileName: "DECL_{from}_{to}.txt"
    ledger: ExportRun
    header:
      - { literal: "HDR", width: 3 }
      - { param: from, width: 8, pattern: yyyyMMdd }
    line:
      - { from: supplier.vatNumber, width: 15, align: left, pad: " " }
      - { from: total, width: 12, align: right, pad: "0", scale: 2, decimalSeparator: "." }
    trailer:
      - { from: "count()", width: 6 }
      - { from: "sum(total)", width: 14, scale: 2 }
```

`source` is an entity or a plain [report](reports.md#reports). `format` is `fixedWidth`, `delimited` or `xml`;
`encoding` names the character set the file is written in. `parameters` are the run's inputs - over
an entity, filters `{ field, op }` on its fields; over a report, the report's own parameters - and
`orderBy` orders the rows. `fileName` may carry `{param}` tokens.

The file is three kinds of record: `header`, one `line` per row, and `trailer`. Each is a list of
fields, and a field reads exactly one of:

- `from:` - a field of the source, a one-hop `relation.field`, a report dimension or measure, or an
  aggregate over the lines, `sum(<field>)` or `count()`;
- `literal:` - a constant;
- `param:` - a bound parameter.

Its layout is `width`, `align`, `pad` and `truncate`; a number takes `scale` and
`decimalSeparator`, a date or a timestamp `pattern`; in an `xml` file, `name` is the element and
`attribute` makes the value an attribute.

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

`ledger:` names an entity the author declares **with no fields**: the export supplies them - the
export's name, the format, the bound parameters, the outcome, the record count, a checksum of the
file and the error - together with the stored file and the audit columns.

> **Normative.**
> Every reference of an export - a field, a hop, a dimension, a measure, a parameter, a `fileName`
> token - MUST resolve when the model is generated; one that does not MUST be reported as an
> authoring error. A field declaring more than one of `from:`, `literal:` and `param:`, or none,
> MUST be rejected.
>
> A conforming generator MUST serve each export as a download and as an entry point that a scheduled
> job or hand-written code can call, open to the roles granted the export's `read` permission.
>
> Nothing is written approximately. A value wider than its field that does not declare `truncate`,
> a character the declared encoding cannot represent, and a character XML does not allow MUST each
> fail the run; a failed run MUST be recorded on the ledger as FAILED and answered as a conflict
> (409). A missing or unreadable parameter MUST be answered as a bad request (400) and
> MUST record nothing.
>
> Every other run MUST be recorded on the ledger with its parameters, outcome, record count,
> checksum and file. The ledger MUST be append-only and read-only to every user surface, and MUST
> serve the file of each run it records.
>
> `submit:` is reserved: a conforming generator MUST reject it until it is specified.

> **Normative.** Every refusal of an import and of an export MUST be a sentence in the language of
> the request it refuses, or in the default language when the request names none. A refused import
> MUST say that nothing of the file was stored before it says why. A refusal MUST name the record by
> its position in the file and a field by its name or, for a duplicate key, by its label in that
> language, and it MUST NOT carry a failure's own technical text. A value's own text MUST be
> inserted unchanged. The ledger MUST record the reason of a failed run as that request read it.

What a file for another system holds must not depend on who ran the export. `languages:` lists
the languages the file may be written in; a run picks one - the first when it names none - and
`fileName` may then carry `{language}`. Without it every run reads the base values.

> **Normative.** A conforming generator MUST read an export's rows, and every value an export reads
> through a relation, without a translation unless the export declares `languages:`, whoever or
> whatever runs it. Each element of `languages:` MUST be one of the model's `languages:`, and none
> may repeat. A run of an export declaring `languages:` MUST be written in the language it names, or
> in the first declared when it names none, and MUST NOT depend on the language of whoever runs it; a
> language outside the list MUST be refused before anything runs and MUST record nothing. The ledger
> MUST record each run's language. `fileName:` MAY carry `{language}` when `languages:` is
> declared; a parameter named `language` MUST then be reported as an authoring error. `languages:`
> on an export that writes nothing translated MUST be reported as an authoring error.

Hops across models, nested XML and validation against an XML schema are beyond this construct. A
model declaring no `exports` is unaffected.

#### Normalising a field's text

A regulator's format often accepts fewer characters than the master data holds, while the registered
value must stay as registered. A text field may therefore normalise what it writes, without touching
what is stored:

```yaml
line:
  - { from: supplier.name, width: 60,
      replace: { "ЕООД": "", "ООД": "" },   # applied first, any number of pairs
      case: upper,
      allowed: "А-Я0-9 -", onDisallowed: strip,
      collapseSpaces: true,
      onLoss: fail }
```

`allowed` lists the characters themselves: `A-Z` is an inclusive range, a `-` first or last stands
for itself, and a backslash escapes the next character; it is never read as a pattern language.
`onDisallowed` says what a character outside `allowed` becomes - `strip`, `space`, or `fail`, the
default. `onLoss: fail` refuses the run when the letters and digits of the result differ from those
of the value, case aside: a Latin name in a Cyrillic-only field writes nothing nobody typed.

> **Normative.**
> The normalisation MUST be applied in this order - `replace`, `case`, `allowed` with
> `onDisallowed`, `collapseSpaces`, `onLoss` - to the field's text before the encoding and XML
> checks. A disallowed character under `onDisallowed: fail`, or absent `onDisallowed`, and a
> loss under `onLoss: fail` MUST fail the run as above, the refusal naming the record and the field.
> `onLoss` compares letters and digits only; a `replace` that maps a letter therefore counts as a
> loss.
>
> The ledger of an export that normalises at least one field MUST carry one more read-only column,
> listing for a succeeded run every value the normalisation changed, the original beside what was
> written. An export that normalises nothing MUST have the same ledger as one that declares no
> normalisation key.
>
> Each of the following MUST be reported as an authoring error: a normalisation key on a number or a
> date field; a `case` other than `upper` / `lower`, an `onDisallowed` other than `strip` / `space` /
> `fail`, an `onLoss` other than `fail`; an `allowed` with a backwards range or an unfinished escape;
> `onDisallowed` without `allowed`; and `onLoss` without `replace` or `allowed`, since case and
> spaces never change a letter.
