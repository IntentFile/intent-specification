# The Intent File Specification 1.26 — Notifications and the notify block

[Table of contents](README.md) · previous: [Declarative glue and the event axis](glue-and-events.md) · next: [Schedules](schedules.md)

### notifications

Email on an event of the axis above.

```yaml
notifications:
  - name: orderUpdated
    event: { onUpdate: Order }     # one event of the event axis
    to: ops@example.com            # a literal, a direct field, or a relation path
    subject: "Order {id} for {customer.name}, total {total}"
    body: "The order changed."
```

`to` resolves a **literal** address, a **direct field**, a **relation path**, or a **configuration reference** `@config:KEY` - the same reference an integration's `url:`
and a payload value take. Every `{placeholder}` resolves a literal, a direct field, or a relation path. `when:` is the guard of the event axis: one `field ==|!= literal` comparison over the
event record, or a list of them meaning their AND (see [the event axis](glue-and-events.md#the-event-axis--lifecycle-events-and-process-step-events)).
A status is named by its seeded name or its id.

A **relation path** is a chain of to-one relations ending at a field of the last target:
`customer.name`, `subscription.customer.name`. Every segment but the last names a to-one relation -
the first of the record the block is about, each further one of the previous target - and a
cross-model relation may only be the last relation of the chain, since its target is a projection
that carries properties but no relations. A null relation on the chain renders the value empty.

```yaml
notify:
  cc: subscription.customer.email
  subject: "Your {subscription.plan.name} renewal for {subscription.customer.name}"
```

> **Normative.** A conforming generator MUST validate every segment of a relation path of two or
> more relations when the file is read, and MUST reject a path that does not resolve, naming the
> block, the path and the failing segment; it MUST NOT send an unresolved placeholder as literal
> text. A to-many segment MUST be rejected: a walk never fans out. Each related record SHOULD be read
> at most once per message, however many paths share its prefix. Inside a `forEach` a relation path
> walks from the row. The reserved link placeholders and the `record.` and `escalation.` scopes are
> not relation paths and keep their own rules. A direct field and a one-hop path MUST behave as
> before.

```yaml
notify:
  to: "@config:OPS_EMAIL"          # the operations mailbox is the deployment's, not the record's
  subject: "Order {id} has not moved"
```

> **Normative.** A recipient beginning with `@config:` names a configuration key and MUST be read at
> **send time**, on every send, never resolved at generation. A key unset at send time is a recipient
> that resolves to no address, and the block is the no-op that rule already prescribes: skipped and
> recorded, never an error. An empty key (`@config:`) MUST be rejected at parse with a message naming
> the block. The prefix is the whole test: a literal that merely contains an `@` is an address, a
> dotted key is not a multi-hop path, and a configuration reference is never checked against the
> entity's fields or relations. The form is admitted at every notify call site.

A notify block may also name **`cc`** and **`bcc`** recipients, in the forms `to` takes, and any of
the three may be a comma-separated list:

```yaml
notify:
  to: approver.email                   # the approver's address
  cc: owner.email                      # a copy, in the forms `to` takes
  bcc: "@config:ARCHIVE_EMAIL"         # a blind copy, named in no delivered header
  subject: "Contract {number} needs your approval"
```

> **Normative.** `cc` and `bcc` are OPTIONAL at every notify call site and MUST accept exactly the
> forms `to` accepts, under the same rejections, including the fan-out rule that a recipient MUST
> NOT be record-scoped. A recipient value MAY be a comma-separated list, and every address in it
> MUST receive the message; a `bcc` address MUST NOT appear in any header of the delivered message.
> A block MUST send when at least one of `to`, `cc` and `bcc` resolves to an address, and MUST be
> the no-op prescribed for a recipient that resolves to no address when none does. Inside a
> `forEach` fan-out, `cc` and `bcc` MUST resolve per row. A block that declares neither `cc` nor
> `bcc` MUST behave as before.

Everything below about the shared notify block - `attach: print`, `forEach`, the failure semantics - applies to a `notifications[]` entry too.

### The notify block — and `attach: print`, sending the document itself

`to` / `subject` / `body` (+ `channel`) is one reusable **notify block**, not a shape peculiar to `notifications`. The same block is authored at every place an intent can act on a record:

| Where | The record it is about | It sends |
| --- | --- | --- |
| `notifications[]` | the event record | on create / update / delete |
| `schedules[].notify` | each matched row | on every cron tick, per row |
| `transitions[].notify` | the transitioned record | after the status flip commits |
| a `serviceTask`'s `args.notify` | the process's trigger record | when the flow reaches that step |

An optional **`attach: print`** makes the message carry the record's **own document**: the record is rendered through its [print template](views-and-print.md#printable-documents) and attached. This is the declarative form of the most common outbound action a business document has — the invoice to its customer, the payslip to its employee, a payment reminder carrying the invoice it is about.

```yaml
    notify:
      to: Customer.email                 # literal / direct field / relation path
      subject: "Invoice {number}"        # {field} and relation path interpolation
      body: "Dear {Customer.name}, please find invoice {number} attached."
      attach: print                      # render THIS record's print template and attach it
      language: bg                       # optional print-template language
```

`attach` takes one of three forms: `print` - the record the block is about; inside a fan-out,
[`recordPrint`](#one-document-many-recipients-attach-recordprint) - the anchor record; or a map
`{ report: <name>, bind: { <parameter>: <path> } }` - a declared **report**, run for this message
with its [`parameters`](reports.md#parameters--user-set-inputs) bound from the record the message is about.
The two scalar forms carry a record's own document and require a document. The map form carries a
**slice of rows** - a customer's statement for the period, a supplier's activity list - and requires a
report with parameters: `report` names a report declared in this model, and each `bind` entry sets one
of its parameters from a field of the record the message is about, or a one-hop `relation.field` of a
to-one relation of it - the same paths a `{placeholder}` resolves, against the same record (the row,
inside a `forEach`).

```yaml
    notify:
      to: email
      subject: "Your account statement"
      body: "Dear {name}, please find your account statement attached."
      attach:
        report: CustomerStatement                                     # a report of this model
        bind: { customer: name, fromDate: periodStart, toDate: periodEnd }
      languageFrom: language                                          # the render's language
      fileName: "Statement_{name}_{periodStart:yyyyMM}"               # the render's name
```

> **Normative.** A scalar `attach` other than `print` or `recordPrint`, a map `attach` naming no
> report or an undeclared one, and a map key other than `report` and `bind` MUST be rejected. The
> report MUST be run once per message with every bound parameter set to the value read off the record
> the message is about, and the rendered result attached; inside a fan-out the record is the ROW and a
> `bind` source in the `record.` scope MUST be rejected - a report attachment is always scoped by the
> record the message is about, and the format has no anchor-scoped report form. The record need not be
> a document. Each `bind` key MUST be a parameter of the named report (a balance report's own window
> bounds count as parameters); an unknown key MUST be rejected, not passed on as a filter the report
> ignores. Each `bind` source MUST resolve to a field of the record or to a one-hop `relation.field`
> of a to-one relation of it; a blank source, a longer path, or a path through a to-many relation MUST
> be rejected. Every parameter of the report that declares an `initial` MUST be bound - left unbound
> it would ride its `initial` and mail one fixed slice to every recipient - and a report attachment
> whose report declares no parameters MUST be rejected, since it would render the same result for
> every recipient; a parameter without an `initial` MAY be left unbound and then admits every row.
> A bound value that resolves empty binds nothing: the parameter takes its `initial` where declared
> and admits every row where not, and the message is still sent. The report's own `filter:` and
> `scope:` apply as on every read, so a statement mailed and one read on the report page with the
> same inputs MUST contain the same rows. A message whose report attachment cannot be produced MUST
> be dropped, not sent as text without it: the bindings are what make the rows the recipient's.
> `language` / `languageFrom` select the render's language as for a document attachment, `languageFrom`
> read off the record the message is about, and MUST NOT both be declared; the render's language
> governs the translatable values of the attached rows and never their selection (see
> [multilingual data](data-and-naming.md#multilingual-data)). The failure semantics of the call site apply unchanged.

The render is laid out by a print layout of the **report's** own, written create-if-absent, only for
reports some block attaches, and hand-owned afterwards - a statement sent to a counterparty is a
formatted artifact, and a later generation MUST NOT overwrite a designed one. The layout's header
carries the bound values, since a table of rows never states which slice it is.

> **Normative.** A block declaring `print` MUST be about an entity with a **line-items child** — the shape a print template is generated for; a generator MUST reject `attach: print` on any other entity rather than send a message without the document it promised. `language` names one of the document's print-template languages; when omitted, the default language is used. The attachment MUST be produced from the record's own data through the same path the interactive print takes, so a document mailed and a document printed are the same document.

A message is written in the language it is delivered in. The authored `subject`, `body` and `html`
are its default-language texts; the catalogs carry the others, as for a `label:`. `language:` and
`languageFrom:` name the language of the whole message - its texts and its attachment - and may be
declared on a block that attaches nothing.

> **Normative.**
> A conforming generator MUST seed the default-language catalog with every notify block's `subject`,
> `body` and `html`, keyed per block, and MUST deliver each message in one language: the language
> its attachment renders in where it has one, else the block's `language` / `languageFrom`, else the
> default language - never the language of the person or event whose action sends it. The texts MUST
> be the catalog's in that language where the catalog has an entry and the authored ones otherwise,
> with placeholders resolved after the translation is chosen. `language` / `languageFrom` on a block
> without `attach` MUST be accepted under the rules that hold with one.

The values a message interpolates are read in the language it is delivered in, as its texts are: the
record's own fields, its relations', a fan-out anchor's and an escalation level's. A value without a
translation in that language reads its default-language value. Who to mail and a schedule's own work
are decided before and read as they were; a message about a record deleted since its event is still
sent, with the event's values. With `attach: recordPrint` every row's message is delivered in the
language of the anchor's document.

> **Normative.**
> A conforming generator MUST read every translatable value a message interpolates - of the record
> the message is about, its relations, a fan-out's anchor and an escalation level - and the data of
> its attachment in the language the message is delivered in, never in the language of the person,
> event or step whose action sends it. A message about a record that no longer exists when it is
> delivered MUST still be sent, with the values the triggering event carried.

> **Normative.** A block whose recipient resolves to no address is a **no-op**: the send is skipped and,
> when the block declares an `outcome`, the record is stamped `skipped` - never an error, because a record
> with nobody to notify must not stall a flow. A `transitions[].notify` MUST NOT be able to fail its
> transition: the status flip is the transition's contract and is already applied when the message is
> attempted, so a delivery failure is stamped on the record (when an `outcome` is declared), reported to
> the acting person as a warning, and the transition still reports success. At the other call sites a
> delivery failure MAY fail the activity so the platform's own retry applies; a sending process step
> SHOULD, since the message is that step's whole purpose. Whether or not the activity fails, the outcome
> is stamped.

#### The delivery channel — `channel`

`channel` names the delivery channel a notify block's message is handed to. `email` is the only
value this specification defines, and it is the default, so the key is normally omitted: a block
that declares `channel: email` and one that declares no `channel` are the same block.

```yaml
    notify:
      channel: email                     # the default, and the only defined value
      to: Customer.email
      subject: "Invoice {number}"
      body: "Dear {Customer.name}, please find invoice {number} attached."
```

The value is a literal, fixed when the model is generated - not a field, a relation path, a
configuration reference or a placeholder. Everything else this specification says about a notify
block - its recipients, its attachment, its marked-up form, its fan-out, its recorded outcome -
describes the block delivered on `email`.

> **Normative.**
> `channel` MAY be declared on a notify block at every place the block is authored. Omitted or
> empty, it is `email`. A generator MUST support `email`, and MUST deliver a block that declares
> `channel: email` exactly as it delivers the same block without the key. A `channel` value other
> than `email` MUST be rejected at parse time, in an error naming the call site and the value; the
> comparison is exact, so a value differing only in letter case MUST be rejected too.

#### Recording the delivery — `outcome:`

A notify block is fail-soft everywhere. Until it names an outcome field it is also silent: the write
commits, the message never leaves, and the only trace is wherever the implementation logs. `outcome:`
gives the delivery a home on the record:

```yaml
    notify:
      to: Customer.email
      subject: "Invoice {number}"
      body: "Please find your invoice attached."
      attach: print
      outcome: sendOutcome          # a string field of the record the message is about, length >= 64
```

The field belongs to **the record the message is about** - the record every bare path of the block
resolves against; inside a [fan-out](#one-message-per-related-row-foreach), the row. Every attempt stamps
it with one of three values:

| stamp | means |
| --- | --- |
| `sent` | the message was handed to the delivery channel |
| `failed: <reason>` | it was not; the channel's own message follows the literal prefix `failed: ` |
| `skipped` | the recipient resolved to no address |

> **Normative.** `outcome` MUST name a `string` field of the record the message is about, and that field
> MUST NOT be the record's primary key. A field of another entity, a relation, a field of another type
> and the primary key MUST each be refused at authoring with a message naming the block, the field and
> the reason; the refusal of a relation SHOULD name `onNotifyFailed` as the way to route a status. A
> declared `length` MUST be at least 64; a shorter one MUST be refused naming the declared length and the
> minimum. A `schedules[].notify` over a cross-model source (`model:`) MUST refuse `outcome`: the stamp
> and its event belong to the model that owns the record.

> **Normative.** A processed record MUST never carry an empty outcome: exactly one of `sent`,
> `failed: <reason>` and `skipped` MUST be stamped per attempt, with exactly that spelling and prefix, so
> a list filter over the field means the same thing in every application. The attempt spans everything
> the block does for the record - resolving the recipient, loading the related record a path hops
> through, rendering an attached document or report, and the hand-over itself - and a failure anywhere
> in that span MUST stamp `failed: <reason>`. A reason longer than the field MUST be truncated by the
> generator, never by the store.

> **Normative.** The stamp is a **targeted write of the outcome column only**: it MUST NOT publish the
> record's update event, MUST NOT overwrite any other column, and MUST NOT be refused by a user-write
> immutability the record has meanwhile acquired (`immutableWhen`, a lifecycle lock) - the record records
> its own delivery whatever state it is in. The stamp MUST NOT fail the activity that made it: a stamp
> that cannot be written is reported and the send, or the rows still to send, go on. On a call site that
> reports to the acting person, `failed` MUST be reported as a warning naming the reason and `skipped` as
> its own state, distinct from both `sent` and `failed`.

> **Normative.** A `failed` stamp MUST publish an **`onNotifyFailed`** event about the record, in the
> same write as the stamp, so a reaction never observes a record whose outcome disagrees with the event
> it received. `sent` and `skipped` MUST NOT publish it: only the failure has a channel. The event's
> payload is the record as it stands after the stamp, and it binds wherever [the event axis](glue-and-events.md#the-event-axis--lifecycle-events-and-process-step-events)
> binds - a `notifications[]` or `integrations[]` entry, an `outbound[]` departure and a process
> [`trigger:`](processes.md#trigger) - with the same `when:` guard, the same one-moment rule and, on a trigger, the
> same back-reference and business-key rules as every other kind. Naming an entity no notify block
> stamps is accepted; the reaction never fires.

The format has no resend key. Route the failure to a status of its own with a process or a reaction on
`onNotifyFailed`, and declare the way back as an ordinary [`transitions[]`](transitions-and-postings.md#transitions--guarded-status-flips)
button carrying the same notify block: the retry inherits the guards, the audit trail and the stamp.

#### Links back to the application: `{recordUrl}`, `{inboxUrl}`, `{appUrl}`

A notification that cannot be acted on is a notification that gets ignored. "You have an approval
waiting" is only useful if it carries the way back to the record, so a message accepts four
reserved link placeholders alongside the field ones:

| Placeholder | Resolves to |
| --- | --- |
| `{recordUrl}` | the record the message is about, opened in the application |
| `{inboxUrl}` | the recipient's task inbox |
| `{appUrl}` | the application's external base URL - the origin only |
| `{shareUrl}` | a new share link to the issued copy of the record the message is about - see [share](field-behaviour.md#share--an-issued-document-through-a-link); `body` and `html` only |

```yaml
    notify:
      to: Approver.email
      subject: "Approval needed: invoice {number}"
      body: "Open it here: {recordUrl}\nEverything waiting on you: {inboxUrl}"
```

> **Normative.** The four names are RESERVED at every notify call site: an entity field of the same
> name MUST NOT shadow them. `{recordUrl}` and `{inboxUrl}` MUST be resolved by the implementation to
> a complete address; an intent MUST NOT be required to spell a route, and a conforming implementation
> MUST NOT require one. `{appUrl}` yields the origin alone - it is the escape hatch for addresses the
> other two cannot express, and everything appended to it is authored text.

Why the intent never writes the path: the routes belong to whatever renders the application, and an
intent that named one would encode a layout it does not own - correct only until that layout changes,
and silently wrong afterwards. `{recordUrl}` states the destination; the implementation states the
address.

> **Normative.** Inside a [`forEach`](#one-message-per-related-row-foreach) fan-out `{recordUrl}` links
> the ROW, like every other bare path in the block - the row is what that message is about. The anchor
> record is addressable for VALUES only.

##### A share link in the message: `{shareUrl}`

`{shareUrl}` is for the reader without an account: the customer a document is mailed to receives a
link that opens its issued copy, where `{recordUrl}` would ask them to sign in. The link is created
when the message is sent, under the rules of a link a user creates, and is listed on the record, as
created by the application, with the links users created. Bind the block to a step after the one
that mints the copy, or to a transition that follows it: before the copy exists no link can be made,
and the message is not sent. A message that is not sent leaves no live link behind: the link created
for it is revoked, so a retried block never accumulates links that nobody received.

> **Normative.** `{shareUrl}` MUST be refused at parse time on a notify block whose record's entity
> declares no `share:`, in a `subject`, inside a `forEach`, and on a `schedules[].notify` whose source
> is cross-model. When the message is sent, after its recipient is resolved, the implementation MUST
> create one share link to the record's issued copy under the rules a user's link is created under -
> the `when` state, a stored copy, a tenant's setting that disables sharing or shortens a link's life, the declared `expiresAfterDays` or the `expiry` entry the
> record meets -
> record the application as its creator with the sending block named, and put the link's absolute
> URL, built on the configured external address of the application, in its place. When no link can
> be created the message MUST NOT be sent, and the failure MUST follow the block's delivery
> contract - `outcome:` and `onNotifyFailed` as for a failed delivery. A message with nobody to
> send to MUST NOT create a link. When a link was created for a message that is then not sent - its
> delivery fails, or building the message after the link was created fails - the implementation
> MUST revoke that link, recording the application as revoking it with the sending block named. A
> link whose message was delivered MUST NOT be revoked for a failure after the delivery. An
> implementation MUST NOT log the URL.

#### The message's marked-up form: `html`

A notify block sends `body` as plain text. A message meant for someone outside the
organisation - a welcome, a confirmation, an invitation - is expected to look like the
organisation, so the block MAY also carry the same message marked up:

```yaml
    notify:
      to: requestedByEmail
      subject: "Your {Application.name} workspace is ready"
      body: "Your {Application.name} workspace for {Tenant.name} is ready. Sign in at {Application.baseUrl}"
      html: |
        <p>Your <strong>{Application.name}</strong> workspace for <strong>{Tenant.name}</strong> is ready.</p>
        <p><a href="{Application.baseUrl}">Open the workspace</a></p>
```

`html` is the marked-up form of `body`, not a second message: the same recipient, the same
subject, the same attachments, the same placeholders resolved against the same record.

> **Normative.** `html` is OPTIONAL and `body` remains REQUIRED: a message MUST always have a
> plain-text form, and a block declaring `html` without `body` MUST be rejected. `html` MUST be a
> non-blank string. Every `{placeholder}` in `html` resolves by the rules of `body` - the same
> paths, the same reserved link placeholders, the same row scoping inside a `forEach` - and an
> implementation MUST NOT introduce names or paths that `body` does not accept.

> **Normative.** An implementation MUST send the two forms as alternatives of ONE message, so a
> recipient's client renders the marked-up form when it can and the plain form otherwise. It MUST
> escape every interpolated VALUE in `html` as HTML text and MUST NOT alter the authored markup
> around it. A delivery channel that cannot carry markup MUST deliver `body` and ignore `html`.

Why the values are escaped and the markup is not: the markup is the author's design and the
values are somebody's data. A name containing `<` is a name, and a message that let it become an
element would let a record rewrite the message.

#### One look for every message: `mailLayouts`

The messages of one application usually share a look - a header, a card around the content, a
footer saying why the recipient gets the mail. That look is declared once, as a named layout with a
slot for the block's own content, and every notify block takes it:

```yaml
mailLayout: standard
mailLayouts:
  - name: standard
    html: |
      <table><tr><td class="header">Acme</td></tr>
      <tr><td>{content}</td></tr>
      <tr><td class="footer">You get this e-mail because you placed a request.</td></tr></table>
    body: |
      {content}

      -- Acme
```

`mailLayouts` is a top-level list. A notify block names one with `layout: <name>`; without the key it
takes the top-level `mailLayout` default, and `layout: none` keeps it out of that default.

> **Normative.** A layout has a `name` and at least one of `html` and `body`; each of them MUST be a
> non-blank string carrying `{content}` exactly once. A layout without either, a duplicate name, the
> name `none`, and a key other than `name`, `html` and `body` MUST be rejected, as MUST a `layout` or a
> `mailLayout` naming no declared layout.

> **Normative.** The message of a block that takes a layout is the layout's `html` with `{content}`
> replaced by the block's `html`, and the layout's `body` with `{content}` replaced by the block's
> `body`. A part the block does not declare MUST stay absent - a layout MUST NOT give a block an `html`
> form it did not write - and a part the layout does not declare is the block's as written. `subject`
> is never wrapped. The wrapped text is the message's text for every rule of the block: its
> placeholders, the layout's own included, resolve and are escaped exactly as the block's, and it is
> what is translated. A model declaring no `mailLayouts` MUST generate as before.

#### A line that depends on the record: `{#if}`

A message often has a sentence that applies only sometimes - the reason of a decline, a note that
may be empty, a sentence for one status. A notify text says so with a block:

```yaml
    notify:
      to: requestedBy
      subject: "Request {number}{#if urgent} (urgent){/if}"
      body: |
        Your request {number} was declined.
        {#if declineReason}Reason: {declineReason}{/if}
        {#if Status == APPROVED}It is on its way.{/if}
```

The condition is a path a placeholder of the block may read, which holds when its value is set, or
the one comparison an `event.when` guard takes. A block alone on its line takes the line with it when
it is left out. There is no `else`: the other case is a second block with the negated condition.

> **Normative.** A `subject`, `body` or `html` MAY contain blocks `{#if <condition>}...{/if}`. A
> block MUST be closed, MUST NOT contain another block, and `#if` MUST be its only directive; a text
> breaking any of these MUST be rejected at parse time. The condition MUST be either a path that a
> `{placeholder}` of the same block may read - which holds when its value is set: not null, a text
> that is not blank, a boolean that is `true` - or one comparison `<Property> ==|!= <literal>` over a
> property of the record itself, validated and typed as an `event.when` term is, a seeded relation's
> row named by its `name` as a status is; a condition that does not resolve MUST be rejected at
> parse time.

> **Normative.** An implementation MUST keep a block's content when its condition holds and MUST
> leave it out otherwise; a block that is the only content of its line MUST take that line, line end
> included, with it when left out. The blocks MUST be decided before any value is interpolated, so
> that an interpolated value cannot open or close a block. A translation of the text MUST keep each
> condition as authored. A `{placeholder}` whose value is empty - no value, or a relation that is not
> set - MUST be interpolated as the empty string, in every part of the message.

#### One message per related row: `forEach`

Some sends are per-row rather than per-record: a payroll run mails every payslip to its own employee,
an order confirmation goes to each listed contact. `forEach:` names a related entity and the block
sends one message per row of it; every path - the recipient, the placeholders, and `attach` - then
resolves against the **row**.

```yaml
    notify:
      forEach: Payslip                              # rows whose to-one FK points at this record
      to: Employee.email                            # the ROW's employee
      subject: "Payslip {PayrollRun.month}"         # one hop from the ROW
      body: "Dear {Employee.name}, net pay {net}."  # the ROW's own field
      attach: print                                 # the ROW's own document
```

> **Normative.** The named entity MUST have exactly ONE to-one relation back to the record the block is
> about: none means the rows are unrelated, several make the intended set ambiguous, and a conforming
> generator MUST reject both rather than send to a silently wrong set of recipients. `attach: print`
> then refers to the ROW's document, and the row MUST satisfy the document requirement above.

> **Normative.** `forEach` is authored on a `transitions[].notify` or a `serviceTask`'s `args.notify`.
> A `schedules[].notify` already runs once per matched row and a `notifications[]` entry is about the
> event record, so a `forEach` on either MUST be rejected rather than ignored - an accepted declaration
> that changes nothing sends a different message than the one that was written down.

#### One document, many recipients: `attach: recordPrint`

The mirror shape: the related rows are only the **recipient list** and the document belongs to the
record they hang off - a request for quotation mailed to each invited supplier, an agenda mailed to
each participant. `attach: print` cannot express it (it renders the row, which is nobody's document);
`attach: recordPrint` renders the fan-out's **anchor record** - the record the block is about - once,
for everybody.

```yaml
    notify:
      forEach: InvitedSupplier                      # the rows: the recipient list
      to: Supplier.email                            # the ROW's supplier - the rows ARE the recipients
      subject: "RFQ {record.number}"                # {record.<field>} = the ANCHOR RECORD's field
      body: "Dear {Supplier.name}, please quote by {record.deadline}."   # bare = the ROW
      attach: recordPrint                           # the RECORD's document, rendered once
```

> **Normative.** `attach: recordPrint` is only meaningful inside a fan-out and MUST be rejected without
> one - outside a fan-out `attach: print` already renders that very record. The **anchor record** MUST
> satisfy the document requirement; the row need not. `language` / `languageFrom` then select the
> anchor's render language, read off the anchor, because there is exactly one render: a conforming
> generator MUST render the document ONCE per fan-out and attach the same result to every message,
> never once per recipient.

> **Normative.** Inside a fan-out a **bare** path - the recipient, `{field}`, `{Relation.field}` -
> resolves against the **ROW**, and the reserved prefix **`record.`** is the only way to address the
> anchor record: `{record.<field>}` names ONE field of it, and a longer path MUST be rejected. The
> recipient MUST NOT be record-scoped: the rows are the recipients, so a record-scoped address would
> send the same message to the same address once per row. `record.` outside a fan-out MUST be rejected
> too, since there every bare path already resolves against the record. Which record a path reads is
> therefore always written down and never inferred - nothing in a rendered message reveals that the
> wrong one was read.

> **Normative.** A fan-out is **fail-soft per row at every call site**, including the ones that
> otherwise fail: a row with no recipient is skipped, a delivery failure is recorded, and the activity
> completes with a per-row summary. A fan-out MUST NOT fail its activity, because a retry would resend
> to every recipient already served - a partial fan-out cannot be made idempotent.

A sending `serviceTask` stands alone: `notify` MUST NOT be combined with another action (`setField`, `clearField`, `setRelationField`, `call`, `delegate`) on the same step — model the send as its own step and route to it.

```yaml
processes:
  - name: InvoiceIssue
    trigger: { onCreate: Invoice }
    steps:
      - { name: issue, kind: userTask, args: { assignee: issuer, setRelationField: Status, value: 3, next: mailIt } }
      - name: mailIt
        kind: serviceTask
        args:
          notify: { to: Customer.email, subject: "Invoice {number}", body: "Attached.", attach: print }
          next: end
      - { name: end, kind: end }
```
