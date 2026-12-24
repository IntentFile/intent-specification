# The Intent File Specification 1.26 — Transitions, postings, reversals and lookups

[Table of contents](README.md) · previous: [Expansions and create-from](generates.md) · next: [Scoped surfaces, roles and tools](roles-and-tools.md)

### transitions — guarded status flips

A per-record button that flips an entity's `function: EntityStatus` relation on demand — void, cancel, close, reopen — guarded by allowed source statuses and an optional condition. A flip from any other status (or a failing guard) is rejected; a successful flip publishes a `-transitioned` event that `postings` and integrations can observe.

> **Normative.** A transition's `from:` and `when:` guards and the status write MUST be one unit: two
> concurrent invocations on one record MUST NOT both pass a guard that only one of them could pass
> alone, and a refused invocation MUST write nothing.

> **Normative.** A transition refused by its `when:` guard MUST be reported with a sentence that
> names the transition and the record, in the language of the refused request. The sentence MUST
> NOT contain the guard's expression.

```yaml
transitions:
  - name: VoidInvoice
    forEntity: Invoice            # must declare a function: EntityStatus relation
    from: [3, 4]                  # allowed source status ids
    setStatus: 8                  # the target status id (not one of `from`)
    when: "Paid == 0"             # optional guard: <Field> ==|!= <number>
    label: Void
    icon: ban
    notify:                       # optional: tell the counterparty once the flip has committed
      to: Customer.email
      subject: "Invoice {number} was voided"
      body: "The invoice has been cancelled."
```

When the entity declares a [`lifecycle`](lifecycle.md#lifecycle--the-legal-status-graph), a transition is presentation over its edges: its `from`/`setStatus` pair must be one, and the graph — not the button — is what every other writer is held to as well.

A transition MAY carry a [notify block](notify.md#the-notify-block--and-attach-print-sending-the-document-itself) — "on Void, tell the customer" — which is attempted after the flip has committed and can never fail it.

A transition MAY declare [`primary: true`](forms-and-actions.md#actions--custom-buttons), with the effect it has on an
action: while the transition applies to the record, it is the record's filled button. It MAY declare
[`destructive: true`](forms-and-actions.md#actions--custom-buttons), with the effect it has on an action - a void or a
discard that cannot be taken back sits beside Delete.

#### personal — the owner runs the transition

A transition MAY declare `personal: true`. The record's owner then runs it from the
[personal surface](roles-and-tools.md#personal-and-partner-surfaces) as well - the employee who withdraws their own
leave request - without a write role that would reach every other owner's records too:

```yaml
transitions:
  - { name: WithdrawVacationRequest, forEntity: VacationRequest, from: [SUBMITTED, APPROVED],
      setStatus: WITHDRAWN, label: Withdraw, personal: true }
```

The transition keeps its regular run, gated on the entity's write roles as before, and gains a
second one on the personal surface. The personal run resolves the caller's identity record as the
rest of that surface does and acts only on a record the caller owns: a record of another owner is
not found, exactly as a missing one, and that is decided before the `from` statuses and the `when`
guard are. The write itself is the regular run's - the flip and its `-transitioned` event - and the
answer is the record as the personal surface shows it. The personal pages offer the button on a
record whose status the transition accepts, and read the record again after it ran.

> **Normative.**
> `personal: true` MUST be refused on a transition whose entity declares no `personal: true`
> relation of its own, and on one whose personal relation is `personalReadOnly`. A conforming
> generator MUST give such a transition a run on the personal surface that answers 403 when the
> caller has no identity record, and 404 for a missing record and for a record whose personal
> relation is not the caller's - before the `from` and `when` guards, which answer 409 - so that a
> record the caller does not own cannot be told from one that does not exist. The personal run MUST
> make the same write as the regular run, including its `-transitioned` event, and MUST answer with
> the personal surface's view of the record, withholding `sensitive` and `visibleTo` fields as that
> surface does. The regular run, its role gate and the regular pages MUST be unchanged, and a
> transition without `personal: true` MUST generate exactly as before. `personal` concerns the
> personal surface only; the partner surface carries no record actions.

#### prompt — the transition asks for input

A transition MAY declare `prompt:` - the input a move must carry, asked when the button is pressed.
Each entry names a field or a to-one relation of the record being moved, with the
[`generates` prompt](generates.md#prompted-input--prompt) grammar: `field`, and `required`.

```yaml
transitions:
  - name: VoidSalesInvoice
    forEntity: SalesInvoice
    from: [ISSUED, SENT]
    setStatus: VOIDED
    prompt:
      - { field: voidReason, required: true }
      - { field: ReplacedBy }            # an optional to-one
```

The answers are written in the same write as the status, so an `immutableWhen` lock - a rule about
user edits - does not refuse them, and a [check](checks.md#checks--declarative-validations) gated on the target
status reads them. Declare a field only the move writes `readOnly: true`; a date stamped with the move
is a [`stampOn: { status }`](field-behaviour.md#stampon--status---when-a-record-entered-a-status) field, not a prompt.

> **Normative.**
> A prompt entry MUST name a field or a to-one relation of `forEntity`, at most once, and MUST NOT
> name its `function: EntityStatus` relation, its primary key, a `number:` field, a
> `stampOn: { status }` field or a `timestamp` field; a transition prompt entry MUST NOT declare
> `default:`. A conforming generator MUST present the inputs before the move, and its transition
> endpoint MUST refuse a request that leaves a `required` input empty with a validation error naming
> that field, after the `from` and `when` guards and before anything is written. The answers MUST be
> written in the same write as the target status - the write that publishes the `-transitioned`
> event - and the checks gated on the target status MUST
> be evaluated on the record carrying them. That write MUST NOT be refused by `immutableWhen`. An
> optional input left empty MUST leave the stored value unchanged. A transition without `prompt:`
> MUST generate exactly as before.
>
> An answer MUST be held to the rules of the field it is written to, as an update of the record is: an
> answer that is not of the field's type, is longer than its `length`, is off its `pattern` or its
> format, or names a to-one target with no row behind it MUST be refused with a validation error
> naming that field, and the record's checks that are not gated on a status MUST hold for the record
> carrying the answers - all before anything is written. Only the references the answers change are
> asked. `immutableWhen` does not refuse the answers.

#### stamp — the transition issues the document number

A transition MAY declare `stamp: number`. It is then the document's Issue: the entity's
[`number: { stampOn: issue }`](field-behaviour.md#document-numbering) is drawn and written together with the
status, so a draft holds no number and a draft deleted before it is issued leaves no gap.

```yaml
transitions:
  - { name: IssueProtocol, forEntity: VatProtocol, from: [DRAFT], setStatus: ISSUED, stamp: number }
```

> **Normative.**
> `stamp` MUST be refused with any value other than `number`, and on a transition whose entity
> declares no `stampOn: issue` number field. A conforming generator MUST check the move - its
> lifecycle edge and the checks gated on the target status - before it draws a number, MUST write
> the number and the status in one write, and MUST return a drawn number when that write is refused,
> so that a refused move spends no value of the series. A document whose number field already holds
> a number MUST keep it. Among transitions, only one that declares `stamp: number` draws the number; a process step wired to
> issue the document draws it as before.

### postings — source document to ledger

When a (usually cross-model) source document reaches a status, create one local document with computed multi-line content. Idempotent via the back-reference; a missing rule or account skips (an unposted worklist), never throws.

```yaml
postings:
  - name: salesInvoicePosting
    event: { onTransition: SalesInvoice, model: sales-invoices, when: "Status == 3" }
    creates: JournalEntry
    backReference: SalesInvoice
    map: { entryDate: date, reason: "Sales invoice {number}" }
    rule: { entity: PostingRule, match: { documentType: "Sales Invoice" } }
    items:
      - { Account: rule(receivableAccount), debit: "Net + Vat" }
      - { Account: rule(revenueAccount),    credit: "Net" }
      - { Account: rule(vatAccount),        credit: "Vat", when: "Vat != 0" }
```

`rule.match` is a single `column: literal` selector: the literal selects the rule row the posting
derives its accounts from. The literal must be present and non-blank. An empty one is not a match
on the empty value — that is indistinguishable from a rule table not yet filled in, and it would
silence the whole posting rather than one document — so it is an authoring error, reported when
the intent is read. The rule is about the authored literal only: a rule ROW whose match column is
empty remains an ordinary row of the rule table, matched by no non-blank literal. A rule row that
is absent at run time keeps its documented path — the source document is skipped to the unposted
worklist.

A `map:` value that interpolates `{sourceProperty}` tokens is a text the posting writes into a record,
and so is a computed item line's cell of a create-from. A text is a catalog message: its authored form
is the default-language value, under `postings.<posting>.<field>` (a create-from's under
`generates.<generate>.lines.<line>.<field>`), its tokens named parameters. The record gets it in the
application's language, else as authored - never in the language of the user whose write raised the
posting. A copy, a literal and an expression are not texts.

> **Normative.**
> A conforming generator MUST seed the default-language catalog with every text a posting's `map:` or
> a create-from's computed item line writes, keyed per posting and field (per create-from, line and
> field), and MUST write the record's value in the application's default language - the catalog's text
> of that language where it has one, the authored text otherwise - with the tokens resolved as named
> parameters after the translation is chosen. The language of the user or event whose action raised
> the write MUST NOT decide it.

A rule column is required only where the line that reads it books. A `rule(<column>)` read by a row
with no `when` is needed for every document of the type, so a rule row whose column is empty skips
the source document as a missing rule row does. A column read only by guarded rows is needed only for
the documents on which one of those guards holds: a rule row that predates an optional line keeps
posting every document the line does not apply to. Every skip says why.

> **Normative.** A conforming generator MUST require a rule column read by an unguarded item row
> before anything is written, and MUST require a rule column read only by guarded rows only for a
> source on which one of those rows' guards holds. The item rows MUST be derived before the created
> document is written, so a required column that is empty skips the source before its first write.
> Each skip - no matching rule row, an empty required column, an account that cannot be determined -
> MUST be reported, naming the rule entity, the match value and the source document.

> **Normative.** `match` MUST be a single `column: literal` selector whose literal is present and
> non-blank. An absent or blank literal MUST be reported as an authoring error when the intent is
> read; a conforming generator MUST NOT treat it as a lookup for the empty value.

An item row's optional `when` is the **row guard**: the line is booked only for a source on which it
holds. It is one term, several terms joined by `&&`, or a list of terms - a list is the same AND:

```yaml
    items:
      - { Account: rule(vatAccount),   credit: "Vat",  when: "Vat > 0 && VatTransactionCode != 'NOCR'" }
      - { Account: rule(promoAccount), debit: "Promo", when: ["Promo != 0", "Region == 'EU'"] }
```

A term compares a field of the source with a literal: `<field> ==|!= '<string>'`, the string in
single or double quotes, or `<field> ==|!=|<|<=|>|>= <number>`. A number term reads a null or
missing field as 0, as an item amount does; a string term is an equality of texts.

> **Normative.** A conforming generator MUST book an item row only for a source on which every term
> of its `when` holds. A guard that is not one or more terms of the grammar above MUST be reported as
> an authoring error when the intent is read, naming the posting and the position of the item; a
> conforming generator MUST NOT treat a guard it cannot read as absent. Where the source is an entity
> of the same model, a term on a field the source does not declare, and a string term on a field
> that is not a string, MUST be reported as authoring errors as well; a source owned by another model
> is checked for the grammar only.

The trigger is `onTransition` — a status write, with the `when` status guard mandatory — or **`onCreate`**, for a source document with **no status lifecycle at all**: a booked payment's only event is being created, and it is exactly the document an accountant expects posted. `when` stays optional there as a plain `<Property> == <number>` guard; an `onCreate` posting reacts to the source's create event.

```yaml
postings:
  - name: customerPaymentPosting
    event: { onCreate: CustomerPayment, model: customer-payments }   # no status, no guard
    creates: JournalEntry
    backReference: CustomerPayment
    map: { entryDate: date, reason: "Payment {number}" }
    rule: { entity: PostingRule, match: { documentType: "Customer Payment" } }
    items:
      - { Account: rule(bankAccount),       debit: "Amount" }
      - { Account: rule(receivableAccount), credit: "Amount" }
```

A second posting can **reverse** the first (a reversal / credit) when the source is voided — pair it with the `transitions` void that flips the source into its void status. The reversal inherits `creates` / `backReference` / `rule` / `map` / `items` from the sibling it names, negates every item amount on the **same** side, links back to the original through a `storno` self-relation, and is fail-soft:

```yaml
postings:
  - name: docPosting
    event: { onTransition: Doc, when: "Status == 2" }   # posted
    creates: Entry
    backReference: Doc
    items:
      - { debit: "Amount" }
      - { credit: "Amount" }
  - name: docStorno
    event: { onTransition: Doc, when: "Status == 3" }   # voided
    reverses: docPosting                                 # inherit + negate the sibling's items
    storno: Storno                                       # the self-link field on the created Entry
```

#### An amended source rewrites its posting

Idempotence through the `backReference` answers "have I already handled this source?". A source document does not reach its moment only once, though: the amend path is ordinary — an invoice is issued, the approver rejects it, the author adds a line, the document is issued again, same document, same number, new amounts. The moment fires a second time, the posting finds a post that already exists, and if it stopped there the entry would keep the amounts of the first issue while the document it references says something else — no second entry (right) and a ledger short by the difference (wrong), with nothing in the application saying so. The question the second occurrence asks is "does the post still say what the source says?".

No new key. This is the behaviour `postings` already declares, applied to the second occurrence of the moment: the generator derives the full content the source implies — the header assignments and every item row whose guard holds — and compares it with the post the `backReference` finds before deciding what to write. No post: create it. A post carrying exactly the derived content: do nothing, it is a redelivery. A post carrying anything else: rewrite **that** post — re-apply the header assignments and replace its items with the derived set — so one source has at most one post, before and after.

The rewrite is bounded by the created document's own lifecycle, which the posting itself established. The created document is rewritable while its `function: EntityStatus` relation still holds the `init:` value the posting's create wrote (or is still empty, where the relation declares no `init:`); a created document with no status lifecycle is always rewritable — there is no state anyone could have acted on. Once the created document has left that status — it was posted, approved, closed — it is **not** rewritten: overwriting a document somebody has acted on is worse than the divergence it would repair, and the correction belongs to a reversing entry (`reverses`).

> **Normative.** On every occurrence of a posting's moment a conforming generator MUST derive the
> full content the source implies and compare it with the post the `backReference` finds. It MUST
> create the post where none exists and at least one item is derived, MUST leave a post carrying
> exactly the derived content unchanged, and MUST rewrite a post carrying anything else — header
> assignments re-applied, items replaced by the derived set — while the created document still holds
> the status the posting's create gave it (its `init:` value, or empty where the relation declares
> no `init:`), or has no status lifecycle at all. Once the created document has left that status the
> generator MUST NOT rewrite it; it MUST report the divergence, naming both documents, and leave the
> correction to `reverses`. The comparison MUST be order-insensitive — the stored rows have no
> declared order — and MUST cover the union of the cells the item rows assign; a property no row
> assigns is absent on both sides and says nothing. Numbers MUST compare by value, so a stored
> amount handed back at a different scale (`1200` against `1200.00`) is not a change. A half-post —
> fewer stored items than the derived set, an item write having failed after the document was saved
> — is the same case: the content differs, so it is rewritten and thereby completed. The rewrite
> MUST go through the created document's ordinary write path, so its validations, checks and derived
> fields apply and its own update event is published — the post really did change. A reversal
> (`reverses`) is unaffected: each handler compares only the documents its `storno` link
> discriminates as its own.

A posting whose every item row is guarded can meet a source that qualifies for none of them - a
depreciation whose amount is 0.00, an invoice with nothing taxable. Such a source has nothing to
post, and a created document of no lines is not a post: it is a draft somebody has to reject. So
"no post: create it" holds only where there is something to write. The source is left unposted, and
it is posted on the occasion that next makes it due.

> **Normative.** Where the derived item set is empty and the `backReference` finds no live created
> document, a conforming generator MUST NOT create one. It MUST decide so before the created
> document is written: no number is drawn from a series the created document declares, no
> audit-trail record is written and no process is started for it. Where a live created document
> exists the rule above applies unchanged - it is rewritten to the derived set, empty included,
> while it still holds its create status, and reported once it has left it. A reversal that mirrors
> an original's stored lines MUST NOT create a reversal of an original that stores none.

A posting bound to `onCreate` has no second occurrence of its moment, so its source's **update** is
that occurrence: the content is re-derived and compared exactly as above. Its source's **delete** is
a reversal: where the posting declares `reverses`, the created document is reversed as it would be on
a reversing transition.

> **Normative.** For a posting whose event is `onCreate`, a conforming generator MUST apply the
> derive-and-compare rule above on every update of the source, MUST create the post from an update
> where the source has no live created document and derives at least one item, and MUST treat a
> create and an update committed in one unit of work as one occurrence: they produce one created
> document. On the delete of the source it MUST reverse the created document through `reverses`
> where one is declared and MUST report the divergence where none is.

The reversal of a deleted source is a `reverses` entry bound to the source's delete:

```yaml
postings:
  - name: paymentStorno
    event: { onDelete: Payment }      # the sibling's source
    reverses: paymentPosting
    storno: Storno
```

It reads the deleted row as it was stored and finds the original through the sibling's
`backReference`, which therefore declares
[`whenTargetDeleted: keep`](relations.md#relation-attributes) - every other rule loses the original before the
reversal can reach it. Unlike a reversal bound to a transition, it does not re-derive its lines from
the source: it mirrors the lines the original actually stores, so a source edited after its entry
was posted is still netted to zero.

> **Normative.** A `reverses` entry MAY bind `event: { onDelete: <Entity> }`, where `<Entity>` is the
> source of the sibling it reverses; a conforming generator MUST run it on the delete of that source,
> reading the deleted row as stored. It MUST create the reversal by mirroring the original's stored
> lines - every amount cell negated, every rule and dimension cell copied - and MUST NOT re-derive
> them from the source. The sibling's `backReference` MUST declare `whenTargetDeleted: keep`;
> `restrict`, declared or by default, `nullify` and `cascade` on it MUST be reported as authoring
> errors. `onDelete` on an entry without `reverses`, and an `onDelete` naming an entity other than
> the sibling's source, MUST be reported as authoring errors. A `reverses` entry bound to a
> transition is unaffected.

The post the comparison reads is the source's **live** one. A back-reference found on a rejected
entry, or on an entry reversed in the ledger, or on the reversing twin itself, does not represent the
source any more, and a source whose every entry is dead is simply not on the ledger.

> **Normative.** A created document whose status seed is classified `stage: cancelled` or `void`, or
> that is the twin of a [`reversals`](#reversals--a-posted-documents-negated-twin) action on the
> target, or whose own twin stands in the reversal's `when` status, is **retired**. On every
> occurrence of a posting's moment, an `onCreate` posting's source update included, a conforming
> generator MUST ignore retired documents when it looks for the post the `backReference` finds: a
> live document still in its create status MUST be rewritten in place, a live document that has left
> it MUST be left alone and the divergence reported, and when every document found is retired a new
> draft MUST be created from the current figures where they derive at least one item. A `reverses`
> sibling MUST reverse the live original and MUST count as its own only the reversals of that
> original. A target whose status seeds declare no `stage` cannot be told rejected from posted, and
> only the reversal half applies.

This qualifies the rule that a created document which has left its create status is reported and
left alone: a source whose every created document is retired has none that represents it, and its
next occurrence - an `onCreate` posting's source update included - creates one. A source with no
created document at all is in the same position: it was not due when it was created, and its update
posts it once it is.

The back-reference a posting finds its post by is the posting's to write. A user cannot point a
document of their own at a source, so a posting never adopts an entry it did not create; the same
holds for a `posts` entry's `idempotentBy`.

> **Normative.**
> A conforming generator MUST treat a posting's `backReference` and a `posts` entry's `idempotentBy`
> relation, on an entity of the generating model, as read-only to users whether or not the author
> declares it: a user create MUST drop a value sent for it, a user update MUST keep the stored value,
> and a generated form MUST render it read-only. The posting and the `posts` rule MUST still write
> it. An implementation is not required to apply this to a relation declared `required`, to a
> composition parent, a `function: EntityStatus` relation, an owner or partner relation, or a
> calculated relation, where read-only would contradict the declaration.

### reversals — a posted document's negated twin

`reverses` reverses what a posting created, when its source is voided. A document that was written
by hand and then posted - a manual journal entry - has no source to void. `reversals` declares the
correction the accountant performs on it directly: a Reverse button that creates the document's
negated twin and links the two both ways.

```yaml
reversals:
  - name: reverseEntry
    forEntity: JournalEntry
    when: "Status == POSTED"            # the statuses the original may stand in
    link: Storno                        # on the twin: the original
    backLink: ReversedBy                # on the original: the twin
    negate: [debit, credit, currencyAmount]
    defaults: { date: now }
    refuse:
      - { when: "ReversedBy != null", message: "This entry is already reversed" }
      - { when: "Storno != null",     message: "A reversal cannot be reversed - reverse the original entry" }
```

A reversal is a [create-from](generates.md#generates--create-from) from `forEntity` to itself, and everything a
create-from does it does the same way: it adds a button on the record, `when` is its
[`fromStatus`](generates.md#generates--create-from) guard (a status condition with its own `refuse` messages,
not a create-from's `when` / `whenMessage`), the twin is created in one unit of work through the
entity's own write path - so numbering, the initial status, a process trigger and the
[period lock](lifecycle.md#immutableinperiod--period--period-locking) apply to it - and `defaults` set values as
on a create-from. What it adds is the reversal's own half:

- every copyable header and line property is copied onto itself, and each decimal named in `negate`
  is copied negated; a line keeps its side, so the twin of a debit line is a debit line;
- `link` receives the original's key on the twin, and `backLink` the twin's key on the original;
- each `refuse` entry is a condition over the original, in the record-local vocabulary of
  [`forbidWhen`](checks.md#kind-forbidwhen--a-write-refused-while-a-condition-holds), with the message that
  refuses the reversal while it holds - "already reversed" and "a reversal cannot be reversed" are
  the two every ledger needs.

Once the twin is posted, the original and the twin net to zero. The original itself is never edited
beyond its `backLink`; a correction to a closed period is the twin, dated in an open one.

> **Normative.** A conforming generator MUST treat a `reversals` entry as a create-from from and to
> `forEntity`, with `when` as its `fromStatus` guard, and MUST create the twin, its lines and the
> original's `backLink` in one unit of work. It MUST copy every copyable header and line property
> onto itself, MUST copy each property named in `negate` negated, keeping a line on its side, and
> MUST write the original's key into `link` on the twin. It MUST NOT copy the primary key, a
> `unique` field, a `number:` field, a calculated or aggregate field, the status relation, a
> personal owner, `link`, `backLink`, a line's composition relation to its master, or a property
> named in `defaults`. After the lines it MUST write the twin's key into `backLink` on the original
> as a write of the application, which `immutableWhen` does not refuse.
> Each `refuse` condition MUST be decided over the original read under a lock that a concurrent
> reversal of the same original waits for, so two concurrent invocations cannot both pass; a
> refusal MUST be answered as a conflict carrying the authored message, and MUST leave nothing
> created and the original unchanged. A twin the period lock refuses MUST likewise leave no twin
> and no back-link. Status names in `when` and in `refuse` MUST resolve as
> [status references](data-and-naming.md#status-references--name-not-number) do.
> `negate`, `backLink`, `refuse` and a `link` naming a relation of the twin MUST be accepted on a
> `reversals` entry only; on a `generates` entry `negate`, `backLink` and `refuse` MUST each be
> reported as an unknown key, and `link` is the [link row](generates.md#a-link-row--link). A file declaring no `reversals`
> generates as it did before.

The Reverse button is offered on every record its `when` guard admits; a `refuse` condition does not
hide it, and an already reversed original answers the click with the condition's message.

### posts — derived rows on an event

Emit rows into a ledger or journal entity when a document reaches a status, mapped from the document and its line items:

```yaml
posts:
  - name: goodsReceiptLedger
    event: POSTED               # a status value of the source, or `create`
    forEach: items              # the composition child to iterate (omit for one row per record)
    into: StockMovement         # the target entity
    idempotentBy: GoodsReceipt  # the target's back-reference to the source
    set:
      Date:         Receipt.Date
      Store:        Receipt.Store
      Product:      item.Product
      Quantity:     item.Quantity
      Direction:    1
      GoodsReceipt: Receipt.Id
```

`event` is either a status value of the source entity - the rows are emitted when a record transitions into it - or `create`. A `set` value is a constant, `<Source>.<field>`, `item.<field>`, or an expression over those, so a sign flip (`-item.Quantity`) or a derived amount needs no hand-written code. Several entries under one event emit several rows per item: a stock transfer posts an outgoing and an incoming movement from one document.

**Normative.** `idempotentBy` MUST name a to-one relation on the target pointing back at the source. A conforming generator MUST both write that back-reference and use it to skip an event whose rows already exist, so a re-delivered event does not double-post. Rows MUST be written through the target's ordinary write path, so the target's own numbering, validations and derived fields apply to them.

A `posts` entry into a period-locked target is deferred as a posting is: a closed period holds the
event back, and reopening the period books it.

> **Normative.**
> Where the target of a `posts` entry declares `immutableInPeriod`, a conforming generator MUST, before
> writing, ask every row the event derives whether its date falls in a closed period. If any one does,
> it MUST write none of them, MUST report the deferral naming the source, and MUST NOT fail the event.
> When the period is reopened, by a transition or a plain edit of the register, every source the entry
> selects, dated inside the reopened window and not yet back-referenced through `idempotentBy`, MUST
> be posted again through the entry's own body, its period check included. An entry declaring no
> `idempotentBy` MUST be deferred and is not required to be re-posted. A register write that leaves
> the period closed MUST post nothing.

`posts` differs from [`generates`](generates.md#generates--create-from) in intent: `generates` creates ONE document from a user action, while `posts` emits N mapped rows automatically and idempotently on an event.

### resolves — fill a relation from a register valid on a date

Set a to-one from the row of a **register** whose validity period covers a date the record carries. The register says "X applied to Y from A to B" — a vehicle assignment, a price list, a contract in force, an org assignment — and the record carries, or can reach through its to-one relations, the match key(s) and the date:

```yaml
resolves:
  - name: identifyDriver
    event: { onCreate: Fine }               # onCreate or onUpdate, optional `when` guard
    set: driver                             # the to-one of Fine this fills
    from: VehicleAssignment                 # the register
    match: { vehicle: vehicle }             # register property <- record property or to-one path (one or more)
    where: { status: ACTIVE }               # optional: constant register filter (one or more, ANDed)
    between: { start: validFrom, end: validTo, value: violationAt }
    copy: { rate: rate }                    # optional: register field -> record field, on found only
    outcome: resolution                     # optional string field: found / notFound / ambiguous
    found:     { setStatus: IDENTIFIED }
    notFound:  { setStatus: NO_MATCH }
    ambiguous: { setStatus: MULTIPLE_MATCHES }
```

Nothing else in the format reaches this shape: [`dependsOn`](relations.md#relations) is an authoring-time copy matched by equality, a [`decision`](processes.md#processes) condition is a single comparison, and a `setField` step writes a constant. Without it every application hand-writes the same query-and-classify code.

> **Normative.** A lookup MUST declare exactly one of `onCreate` / `onUpdate` naming a declared entity; `onDelete` MUST be rejected, since there is no record left to fill. `set` MUST name a to-one relation of that entity, `from` a declared register entity, and `match` at least one pair whose left side is a property of the register and whose right side is a property of the record **or a to-one path off it** (below). `between.value` MUST name a date field of the record or a path that ends at one; `between.start` and `between.end` name date fields of the register and MAY each be omitted, in which case that side of the period is open. The end of a period is **inclusive**, and a bound expressed as a date (rather than an instant) covers its whole day.

A register can also be a **dated series** rather than a set of periods: one exchange rate per
currency per publication day, a price change, a tax-rate change. Each row takes effect on its date
and stands until a newer row replaces it. `between: { start, value, asOf: true }` looks such a
register up as of the record's date:

```yaml
    between: { start: date, value: issuedOn, asOf: true }
```

> **Normative.** `between.asOf` MUST be `true` or `false`; any other value MUST be rejected, and `false` MUST mean the same as its absence. With `asOf: true`, `between.start` MUST be given and `between.end` MUST be rejected. The candidate rows are those whose `start` is on or before `value`, compared as the period mode compares them; a row with no `start` is not a candidate. The row found is the candidate with the greatest `start`. When no row is a candidate the outcome MUST be `notFound`; when two or more candidates share the greatest `start` it MUST be `ambiguous`, and a conforming generator MUST NOT choose between them. A conforming generator SHOULD find the row without reading every candidate.

> **Normative.** When `set` points at an entity other than the register, the register MUST carry exactly one to-one relation to that entity; that relation is the value the lookup resolves. Zero or more than one MUST be rejected — a register offering a choice of columns to resolve is a modelling ambiguity, and guessing one would defeat the construct's purpose. When `set` points at the **register itself** — the shape of a value-bearing register, whose row carries the value and is therefore what the record links to — no such relation is required, and the resolved value is the covering row's own key.

**Normative.** All three outcomes are first-class and MUST be distinguished. Exactly one covering row fills the relation. No covering row (`notFound`) and more than one covering row (`ambiguous`) MUST both leave the relation unset: a conforming generator MUST NOT choose between candidate rows. Each outcome MAY carry a `setStatus` routing the record, which requires the record to declare a `function: EntityStatus` relation and accepts a [status name](data-and-naming.md#status-references--name-not-number) as well as an id.

**Normative.** The attempt MUST be observable. When `outcome` names a `string` field of the record, that field MUST be stamped with `found`, `notFound` or `ambiguous`, so unresolved records form a filterable worklist a person can finish and a process [`decision`](processes.md#processes) can branch on the result. A conforming generator SHOULD additionally log the keys and the date it checked.

A register keeps its history — a cancelled assignment stays beside the active one and keeps covering the same period — and a lookup that cannot tell them apart finds two rows and gives up as `ambiguous` for a register with exactly one right answer. `where:` narrows the register by constants the record does not carry:

```yaml
    where: { status: ACTIVE, kind: PRIMARY }
```

> **Normative.** Each `where` pair MUST name a property of the register and carry a scalar literal; a null, a list or a map MUST be rejected. Every pair is one more condition a candidate row MUST satisfy, ANDed with the match and the period; any number of pairs MAY be given. A pair naming the register's `function: EntityStatus` relation MAY give a [status name](data-and-naming.md#status-references--name-not-number), which MUST be resolved on the **register's** status nomenclature, never the record's. A `where` key that repeats a `match` key MUST be rejected: on a column already bound to the record a literal either repeats the match or contradicts it into matching nothing, and a conforming generator MUST NOT guess which. A conforming generator SHOULD name the filter in its record of what a `notFound` checked, so a filter that is too narrow reads as a filter and not as missing data.

The keys a lookup needs are often on the **document**, not on the record the event is about: a line's price list is its header's customer's, and the date in force is the header's. A `match` value or `between.value` MAY therefore be a **path** off the record through its to-one relations — `salesInvoice.customer.priceList`, `salesInvoice.issuedOn`:

```yaml
resolves:
  - name: priceFromList
    event: { onCreate: SalesInvoiceItem }
    set: priceListItem                                # the line points at the price-list ROW
    from: PriceListItem                               # PriceList x Product x validity x price
    match:
      product: product                                # the line's own column
      priceList: salesInvoice.customer.priceList      # a path off the line
    between: { start: validFrom, end: validTo, value: salesInvoice.issuedOn }
    where: { status: ACTIVE }
    copy: { price: price }                            # the scalar the found row NAMES
```

> **Normative.** An operand containing a `.` is a path. Every segment but the last MUST name a to-one relation of the entity reached so far; the last MUST name a field of it, or a to-one relation, whose foreign key is then the value compared. A blank operand, an empty segment, a middle segment that is not a to-one, a terminal the walked-to entity does not declare, and a `between.value` path whose terminal is not a `date` or `timestamp` field MUST each be rejected, naming the lookup, the operand and the failing segment. A cross-model relation MAY appear only as the **last** hop, since the record holds a projection of the foreign entity's own properties and not its relations; a segment after one MUST be rejected. A path MUST be resolved on every write path the event fires on, never only on an interactive one. A path that meets a missing link yields no value, and the lookup MUST then report `notFound` for that record rather than fail the write that raised the event. Two operands sharing a prefix SHOULD read the related record once. A bare property (no `.`) is not a path and MUST keep the meaning it had before this version.

`copy:` is for the values the found row **names**, as opposed to the relation it points at: `{ <register field>: <record field> }`, one or more pairs.

> **Normative.** A copy is written on `found` only — when exactly one row covers — field by field, and MUST NOT overwrite: a record field that already carries a value MUST be skipped while the remaining pairs apply, so a value a person typed survives. On `notFound` and `ambiguous` nothing is copied; a generator that cannot choose the row MUST NOT choose the value either. Both sides of a pair MUST be plain fields of the same declared type; a relation on either side MUST be rejected — the relation the row points at is what `set:` fills. A target that is the relation `set` fills, the `outcome` field or the record's primary key MUST be rejected, and so MUST two register fields copied onto one record field.

A copy is part of the record, not a correction made to it afterwards. It is made on the record's own
write, so a line's amount, a required-value check and a document total see it, whichever path wrote
the line; and a form asks for it before it shows the field, so the price a person sees is the price
the line is stored with.

> **Normative.**
> A copy MUST be made on the write the lookup's event names - the create for `onCreate`, the update
> for `onUpdate` - when the `when` guard holds, after the record's declared defaults and before its
> calculated fields and checks are evaluated, so that they and any total over the record read the
> copied value. It MUST NOT replace a value the record carries, including a field's declared
> default. A generated form that pre-fills a copied field from its `dependsOn` MUST instead show the
> value the lookup would copy for the record as the form holds it, falling back to the `dependsOn`
> value when the lookup reports `notFound` or `ambiguous`. A record MUST NOT be observable pointing at
> a covering row whose declared copies have not landed.

> **Normative.** A record that already carries the relation MUST be skipped in its entirety — relation, copies and outcome — so a manual correction is never overwritten and a re-delivered event is a no-op. The resolved relation and the outcome MUST be written as one targeted write of those columns only, leaving every other column of the record — and any concurrent write to it — untouched.

### Guardrails

- **Curated vocabulary, not a general DSL.** Real logic is a `script` step or a hand-written hook — the escape hatch is non-negotiable.
- **Every generated glue artefact has an override switch**, so a hand-written class can replace any single generated one.
- **Secrets and endpoints via `@config:`**, never inline.
- **Bindings validated at parse** — a dangling `customer.namez` fails fast, not at runtime.
- **The boundary is stated, not discovered.** What deliberately lives outside the format — protocol, algorithm, statutory form — and the hand-off each one takes is specified in [the scope boundary](overview.md#the-scope-boundary), and an authoring assistant is required to say when a requirement crosses it.
