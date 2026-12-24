# The Intent File Specification 1.26 — Appendix A: DSL index

[Table of contents](README.md) · previous: [Data, seeds and naming](data-and-naming.md)

## Appendix A: DSL index

One line per construct, linking into the chapters above.

| Construct | What it gives you |
| --- | --- |
| [`entities`](fields.md#entities--fields) | tables + CRUD UI + a generated data layer & API |
| [field / relation attributes](fields.md#fields) | uniqueness, layout, read-only, dropdown filtering, cascades |
| [`entities.unique`](field-behaviour.md#unique--a-business-key-over-more-than-one-field) | a business key spanning more than one field or to-one relation, or one to-one relation (at most one row per target) |
| [`unique: { ignoreCase: true }`](field-behaviour.md#unique-ignorecase--a-key-in-any-letter-case) | a field key that refuses a value another record holds in any letter case, while the stored value keeps its case |
| [`single`](field-behaviour.md#single--at-most-one-row-holds-the-flag) | a boolean that at most one row holds, among every row or per a to-one scope; the previous holder is demoted (default) or the write refused with 409 |
| [`single`](field-behaviour.md#single--at-most-one-row-holds-the-flag) `required` | the flag never leaves its scope without a holder: the holder can be neither un-flagged nor deleted until another row takes it, or it is the last row of its scope |
| [`renamedFrom`](field-behaviour.md#renamedfrom--dropped--evolving-a-table-that-already-holds-data) | a field's former name: the stored column is renamed in place, so the values move with the new name |
| [`entities.dropped`](field-behaviour.md#renamedfrom--dropped--evolving-a-table-that-already-holds-data) | former field / to-one relation names whose columns are removed, data included - a field merely deleted from the file keeps its column |
| [`visibleTo`](field-behaviour.md#role-scoped-field-visibility--visibleto) | an allow-list of roles that may read one field, enforced on the wire |
| [`visibleWhen`](field-behaviour.md#status-gated-visibility--visiblewhen) | a field or a composition panel is rendered only while a condition over the record's status or properties holds; presentation only |
| [`banners`](field-behaviour.md#banners--the-record-page-says-what-needs-attention) | an alert on the record page while a condition over the record, or over its latest or any related row, holds - with the action that resolves it; presentation only |
| [`label` / `countryLabels` (field)](fields.md#label--countrylabels--a-fields-caption) | a field's display caption, and label variants resolved from the tenant's country rather than the reader's language |
| [`label` / `countryLabels` (relation)](fields.md#label--countrylabels--a-fields-caption) | a to-one's or a subset's caption, and its country-resolved variants, with a field's rules |
| [`labels` (field)](fields.md#labels--a-booleans-words) | the words a boolean field's two values read as, translated like a label |
| [`emptyText` (field)](fields.md#emptytext--what-an-empty-value-reads-as) | the text a field's empty value reads as wherever it is shown, and its input's placeholder |
| [`pattern`](fields.md#fields) | an input-format regular expression enforced in the UI and server-side |
| [`fields[].generated.from`](fields.md#generated--from---where-generated-keys-start) | the first value a generated primary key takes, and the floor a seed import never moves the key counter below, so generated keys stay out of a seeded key range |
| [`patternMessage`](fields.md#fields) | what a value off a field's `pattern` is refused with, translated |
| [`fields`](fields.md#fields) `roundTo` | a decimal rounded to its currency's minor units |
| [`follows`](field-behaviour.md#follows--a-date-that-follows-another-date) | a date that follows another date plus days until the user sets it: `addDays(<date field>, <days>)` |
| [`defaultValue`](field-behaviour.md#defaultvalue--field-defaults) | a field default: column default, satisfies `required`, and seeds a new row in the UI |
| [`defaultValue: now`](field-behaviour.md#defaultvalue--field-defaults) | a date / timestamp / month / week field defaults to the current moment in its own shape |
| [`fixedAfterCreate`](field-behaviour.md#fixedaftercreate--set-on-create-fixed-afterwards) | a field or plain to-one chosen on create and refused (409) to a user update that changes it; a composition child's master is fixed the same way without the key |
| [`fixedWhenReferenced`](field-behaviour.md#fixedwhenreferenced--fixed-while-the-row-is-referenced) | a field or plain to-one refused (409) to a user update that changes it while records of any model reference the row through a `whenTargetDeleted` rule; editable while unreferenced |
| [`dependsOn`](relations.md#relations) | link a dropdown to another (or to several - each one picked narrows it), copy a value from the referenced record, or default a line from the open document header |
| [`function`](field-behaviour.md#function--the-presentation-role) | an explicit presentation role (Document, Setting, ...) |
| [`label`](field-behaviour.md#label--a-stored-display-name) | a stored, read-only display name for lookups |
| [`list`](fields.md#control-order) | the generated list's own column set and order, independent of the form's `order:`; a one-hop collection path rendered as the children's labels, and the audit columns of an audited entity |
| [`orderBy`](fields.md#control-order) | the entity's default row order - applied by the query, so every page is a slice of one sequence - reaching the list, the tree and every picker that targets it |
| [`subtitle`](fields.md#the-line-under-the-title--subtitle) | the line under the record page's title: up to four of the entity's own fields and to-one relations, shown in the declared order while the record is viewed, each as the page shows it elsewhere, an empty value skipped |
| [`placement`](fields.md#placement-on-the-record-page) | where a field sits on the record page: `main` puts long read-only text in the main area, `details` the details area (the read-only default), `hidden` keeps a technical column off every generated page while the API still serves it |
| [`number`](field-behaviour.md#document-numbering) | a platform-numbered document field drawing from a named series |
| [`number: { per: [A, B] }`](field-behaviour.md#document-numbering) | a number series partitioned by several to-one relations - one sequence per combination of values; a partition new to the series continues from the next free number of its own rows |
| [`stampOn: { status }`](field-behaviour.md#stampon--status---when-a-record-entered-a-status) | a `timestamp` / `date` field stamped with the moment its record enters a status, on every path that moves the status; read-only |
| [`format`](fields.md#fields) | a named input format over `pattern`: `email`, `iban` (shape and check digits), or `url` (an http(s) address, shown as a link) |
| [`normalize`](fields.md#normalize--the-stored-form) | a `string` / `text` field's stored form - trim, strip characters, fold case, a blank stored as no value, a national phone number given its dial prefix - applied on every write before the length check, `pattern` and `checks` read the value |
| [`checks`](checks.md#checks--declarative-validations) | cross-field / cross-line validations |
| [`checks[].id`](checks.md#checks--declarative-validations) | a stable name that keys the check's message in the translation catalog, and the code `<Entity>_<id>` its warning is listed and confirmed under ([Warn and confirm](checks.md#warn-and-confirm--severity-warn-duplicate-itemscompare)) |
| [`checks: kind: compare`](checks.md#kind-compare--two-values-of-one-row) | a field of the record against another of its own fields or a typed literal (`ge` / `gt` / `le` / `lt` / `eq` / `ne`), refused with a message on every write or on the transition into a status |
| [`checks: compare` `than: "<relation>.<field> ..."`](checks.md#against-another-record--a-gated-than-formula) | a gated comparison against a formula over one related record, read at the move into the gate status |
| [`checks: kind: agree`](checks.md#kind-agree--two-relations-that-must-agree-on-a-shared-target) | two to-one relations of one row whose targets must agree on a property - a junction's invoice and payment on the customer; a side may be the record's own to-one |
| [`checks: kind: exists`](checks.md#kind-exists--a-write-that-needs-a-matching-row-of-another-entity) | a write refused unless a row of another entity - of this file or a `uses:` model - carries the values `match` reads off the record (own or one hop); a null value skips it; on every write or at a status |
| [`checks: kind: notExists`](checks.md#kind-notexists--a-status-move-refused-while-a-matching-row-of-another-entity-exists) | refuses the move into `status` while a row of another `entity` matches `match` and `where` - with `having`, while an aggregate of those rows (`count(*)`, `sum(<property>)`) satisfies every term; `{count}` in `message` is the number of such rows |
| [`checks: kind: requiredWhen`](checks.md#kind-requiredwhen--a-value-required-only-under-a-condition) | a field of the record, or a one-hop `Relation.field`, required only while a condition over the record's own properties holds — on every write, or on the transition into a status |
| [`requiredWhen: whenAnyItem`](checks.md#kind-requiredwhen--a-value-required-only-under-a-condition) | a header value required when any line of the document satisfies a comparison |
| [`checks: kind: forbidWhen`](checks.md#kind-forbidwhen--a-write-refused-while-a-condition-holds) | a create, update or delete refused while a condition over the record or one hop holds, optionally scoped to the writes `verbs` names; `== null` / `!= null` test presence |
| [`severity: warn`](checks.md#warn-and-confirm--severity-warn-duplicate-itemscompare) | an ungated row-level check that warns and asks for confirmation instead of refusing, enforced on every surface |
| [`checks: kind: duplicate`](checks.md#warn-and-confirm--severity-warn-duplicate-itemscompare) | warn before a second row with the same values; text compared ignoring case and surrounding spaces; `{match}` names the collision |
| [`checks: duplicate` + `except`](checks.md#warn-and-confirm--severity-warn-duplicate-itemscompare) | the values of the check's one text field that repeat nothing: a record carrying one is neither asked about nor refused |
| [`checks: duplicate` + `status` + `among`](checks.md#warn-and-confirm--severity-warn-duplicate-itemscompare) | refuses the move into a status while another row with the same values holds one of the listed statuses |
| [`severity: warn` + `status`](checks.md#warn-and-confirm--severity-warn-duplicate-itemscompare) | a warning gated on the `sourceStatus` of a create-from, asked of the person who invokes it before anything is created |
| [`checks: kind: itemsCompare`](checks.md#warn-and-confirm--severity-warn-duplicate-itemscompare) | warn about the document's lines that satisfy a comparison; `{count}` is their number |
| [`immutableWhen` / `immutable`](lifecycle.md#immutablewhen--immutable--user-write-immutability) | reject user writes in a status / append-only |
| [`immutableInPeriod` / `period`](lifecycle.md#immutableinperiod--period--period-locking) | freeze a record for when it falls: refuse user writes dated in a closed period of a declared register |
| [`lifecycle`](lifecycle.md#lifecycle--the-legal-status-graph) | the whole legal status graph, enforced on every status write |
| [`locksWithMaster`](lifecycle.md#lockswithmaster--a-child-collection-that-outlives-its-masters-lock) | a child collection that stays writable while its master is locked |
| [`history`](lifecycle.md#history--the-change-trail) | a shadow, append-only trail of every write: property, old and new value, who, when, user or system |
| [`phases`](lifecycle.md#phases--enrichment-moments-an-entity-announces) | the enrichment moments an entity announces, so a silent write has a channel |
| [`hierarchy` / `leafOnly`](lifecycle.md#hierarchy--leafonly--tree-entities) | tree entities, leaf-only references |
| [`tree`](lifecycle.md#hierarchy--leafonly--tree-entities) / `treeMessage` | a same-entity `manyToOne` that never closes a cycle, without the tree list of `hierarchy` |
| [`duplicable: { defaults, reset }`](fields.md#what-a-copy-does-not-carry-over) | says which fields a copy assigns and which it hands back to the entity's create-time rules |
| [`createItems`](fields.md#createitems--a-plain-create-copies-the-sources-lines) | on an entity: creating a record with the `via` relation set copies the lines of the document it names, as one unit with the record |
| [`share` (entity)](field-behaviour.md#share--an-issued-document-through-a-link) | lets a user hand a record's issued copy to a reader without an account through a random, revocable, optionally expiring link; opt-in per entity, refused on a personal entity |
| [`share.serves`](field-behaviour.md#share--an-issued-document-through-a-link) | which stored copy a share link serves - the one it was created with (`created`, the default) or the record's newest on every open (`latest`) |
| [`share.expiry`](field-behaviour.md#share--an-issued-document-through-a-link) | the life of a share link read from the record it is created on - the first `{ when, days }` entry the record meets, `expiresAfterDays` otherwise |
| [calculated fields](field-behaviour.md#calculated-fields) | server + UI-evaluated expressions, date helpers, call-outs |
| [`relations` / `composition`](relations.md#relations) | associations and master-detail compositions |
| [`relations` / `whenMasterDeleted`](relations.md#relation-attributes) | whether deleting a master deletes the composition children it owns, or is refused while they exist |
| [`relations` / `pickable`](relations.md#relation-attributes) | which target rows a to-one's picker offers: a failing row is listed disabled with a message (`mark`) or left out (`hide`); the picker only, the write-side rule is a `checks` entry |
| [`whenTargetDeleted`](relations.md#relation-attributes) | on a plain to-one: what deleting the referenced record does to the referencing rows - `restrict` (default), `nullify`, `cascade`, `keep`; same-model and cross-model |
| [`whenTargetDeleted: keep`](relations.md#relation-attributes) | a cross-model reference that outlives its target: the delete is not refused and the key stays, so a reversal bound to the source's delete can still find the entry it reverses |
| [`init: { flag }`](relations.md#relation-attributes) | a to-one relation defaults to the target row holding a `single` flag |
| [`init: { from, valueFrom }`](relations.md#relation-attributes) | a to-one relation defaults to the value a related record holds - a start status per payment kind |
| [`show` (on a to-one)](relations.md#relation-attributes) | extra read-only columns of the target; also the text the target is shown by when it has no `name` / `label:` |
| [`follows` (on a to-one)](relations.md#follows--a-to-one-that-follows-a-lookup) | a to-one found from what the user types - `longestPrefix(...)`, `lookup(...)` or `<to-one>.<to-one>` - shown in the form before the save, until the user picks another record |
| [`follows: { of, otherwise }`](relations.md#follows--a-to-one-that-follows-a-lookup) | the record a following to-one takes when there is nothing to follow; beside `readOnly: true` the relation is derived on every write |
| [`relations` / `inlineCreate`](relations.md#relation-attributes) | `false` removes the inline "New" from a to-one's pickers |
| [`kind: subset`](relations.md#subset--a-value-set-not-a-row-set) | a set-valued reference to a same-model lookup: the record stores the selected keys as one comma-separated, ascending, de-duplicated value; empty = absent |
| [`uses`](relations.md#multi-model-applications) | reuse entities owned by another intent model |
| [`uses[].optional`](relations.md#a-dependency-that-may-be-absent--optional) | a dependency the application may not ship - where its model is absent, the relations to it and the checks, list entries, form fields, roll-ups and reports naming them are left out of the generated model and reported, instead of the generation failing |
| [`related`](relations.md#related--list-the-records-that-reference-this-entity) | a read-only register of the records referencing this entity, on its own page, whose `show:` may name an audited source's audit columns |
| [`processes`](processes.md#processes) | workflows: user tasks, decisions (on the trigger's fields and its to-one relations, by key or seeded name), waits, boundary timers |
| [`retry` / `onError`](processes.md#retry--onerror--a-steps-failure-is-part-of-the-model) | a declared retry cycle and an error route for a calling step, with `{error}` recording the final attempt's message on the record |
| [`clearField`](processes.md#service-tasks) | a service task that erases a `string` / `text` field of the trigger record, or a member of a to-one relation's target, one hop away - the `setField` step's erasure twin; takes no `value`, one field per step |
| [`setField` ... `{now}`](processes.md#service-tasks) | a service task that records the current instant or date into a `timestamp` / `date` field of the trigger record |
| [`set`](processes.md#service-tasks) | a service task that writes several members of one record - fields, erasures, a status - in one write, judged once by the lifecycle and observed once |
| [task assignment](processes.md#task-assignment) | route a user task to a role, the record owner, or a relation walk |
| [`assignee: [a, b]`](processes.md#task-assignment) | on a user task: several roles may decide it - each name is a candidate group of the task; a walk's `fallback` takes the same list |
| [`extraRoles`](processes.md#task-assignment) | on a user task: `true` offers the task to the roles a deployment adds to every gate, which by default it is not |
| [`separateFrom`](processes.md#task-assignment) | on a user task: the steps whose completer may not claim or complete it - by default every other user task when its form offers `approve`; `[]` turns it off |
| [`onClaim`](processes.md#task-assignment) | on a user task: `{ setRelationField, value }` - the status the trigger record takes while the task is claimed |
| [`onUnclaim`](processes.md#task-assignment) | on a user task: `{ setRelationField, value }` - the status the record returns to when the task is unclaimed |
| [`stamp`](processes.md#task-assignment) | on a user task: `{ by, at }` - who completed the task (a login field or an identity relation) and when (a timestamp field), written on the trigger record |
| [`wait.after`](processes.md#wait--park-the-process-on-a-data-event) | a timed wait: park for a positive ISO-8601 duration, then continue at `next` - how a process polls, by a loop through a decision rather than by a retry; needs no `trigger:` |
| [`endOn`](processes.md#endon--end-a-waiting-user-task-on-a-data-event) | on a user task: the data events (`onCreate` / `onUpdate` / `onTransition`, `via`, `when`) that end it while it waits, each continuing the flow at its own `next` |
| [`abortOn`](processes.md#aborton--cancel-the-instance-on-a-terminal-status) | cancel the running instance when the document reaches a terminal status |
| [`whenDeleted`](processes.md#whendeleted--retire-the-instance-when-the-document-is-deleted) | cancel the running instance when the document is deleted (the default), or refuse the delete while it runs |
| [`function: Attachment` / `Snapshot`](field-behaviour.md#attachments-and-snapshots) | a Files panel / immutable versioned printed copies |
| [`forms`](forms-and-actions.md#forms) | task data-entry pages; a field may be a one-hop `relation.field`, read-only, cross-model included |
| [`forms[].editable`](forms-and-actions.md#editable--the-fields-a-task-form-writes-back) | the fields of a task form a person may fill in - a plain field as an input, a to-one relation as a record picker; written to the record when the task is completed, held to the entity's own rules first, a refusal leaving the task open |
| [`forms[].items`](forms-and-actions.md#items--the-lines-of-the-record) | a task form's read-only table of the lines of its record - a composition child of `forEntity` and the child's own fields |
| [`forms[].actions[]` object form](forms-and-actions.md#actions--when-an-action-is-offered-what-it-is-called) | `{ name, label, help, when, primary }` - a task action's caption, its explanation, the condition over the form's record under which it is offered, and the form's primary action |
| [`actions`](forms-and-actions.md#actions--custom-buttons) | developer-defined buttons opening custom pages or calling the application's own endpoint |
| [`actions[].call`](forms-and-actions.md#call--a-button-for-the-applications-own-endpoint) | a button that sends one request to the application's own endpoint, with a prompt or confirm dialog that names the record, advisory `fromStatus` / `can`, typed inputs including `multiselect`, defaults and help |
| [`actions[].primary`](forms-and-actions.md#actions--custom-buttons) | the action - or a `transitions:` / `generates:` entry - is the record's filled button while it applies; a pending task still comes first |
| [`actions[].destructive`](forms-and-actions.md#actions--custom-buttons) | the action - or a `transitions:` entry - runs from a destructive button and sits with Delete in every record menu; presentation only |
| [`view`](views-and-print.md#view--calendar-range-slots) | an additional calendar / range page, or a slot-booking page whose `slots:` window (`open` / `close` / `step` / `disabledDays`, booked per `resource`) is enforced on every write |
| [`slots.title`](views-and-print.md#slots--the-booking-window-and-what-the-server-enforces) | what a booked slot on the slot picker reads as - a field's value or a to-one's label, like `calendar.title`; defaults to the one required to-one besides `resource` |
| [`documentItemsLayout: chat`](views-and-print.md#documentitemslayout-chat--conversation-threads) | render a document's items as a chat thread |
| [a to-one relation's label in a print](views-and-print.md#what-a-relation-is-printed-by) | the relation is printed by the text the screens show it by - `label:`, `name`, `DocumentTitle`, first string field, with `show:` before the last two where the target has no name; none resolves (or only a restricted string does): left out and reported |
| [print `filter` / `match`](views-and-print.md#row-filtering--filter--match) | render one items collection into several purpose-grouped tables |
| [`{{a\|b}}`](views-and-print.md#alternative-operands-in-a-placeholder) | a print placeholder's alternative paths - first non-blank wins |
| [`{{a:pattern}}`](views-and-print.md#a-format-pattern-on-a-placeholder-operand) | a print placeholder operand's format pattern - decimal for numbers, date-time for temporals; inapplicable falls back |
| [`fileName`](views-and-print.md#naming-the-rendered-file--filename) | the name a snapshot's minted copies are stored under, and the name an attached render arrives under |
| [print `<image src>`](views-and-print.md#images--image-src) | embed a stored file - the tenant's logo, an Attachment row's file, an inline `data:` URI - into a rendered document; a missing image renders nothing |
| [`reports`](reports.md#reports) | aggregations, charts, dashboard KPI tiles, balance reports, ledger reports, rows that open the records they count - within the report's date window, where its parameters are one |
| [`reports[].orderBy`](reports.md#orderby--the-order-of-a-reports-rows) | the order of a report's rows, by its dimensions or measures; a `month()` / `year()` dimension orders ascending by default |
| [relative moments in `reports[].filter`](reports.md#relative-moments-in-a-reports-filter) | `CURRENT_DATE`, `START_OF_YEAR` / `_QUARTER` / `_MONTH` with an optional date period, resolved at each read |
| [`reports.parameters`](reports.md#parameters--user-set-inputs) | user-set inputs a report is read with - a period, a threshold, a name |
| [`reports.aging`](reports.md#aging--open-documents-by-days-past-due) | the aged receivables / payables columns - open amounts not yet due (a document due on the day included) and by bands of days past due from day 1, as of a reader-chosen date, summing to the open amount |
| [`reports[].union`](reports.md#union--several-entities-one-report) | a report over several entities - each member maps its own fields onto the columns `source`, `counterparty`, `date`, `due` and a signed `amount`, plus further to-one `columns`, with its own `filter` and lifecycle scope; the base of an aging across document types and of one as of a past date |
| [`reports[].union` under `kind: balance \| statement`](reports.md#an-opening-balance-register) | reads the posted lines and an opening-balance register as one ledger, so the opening columns carry the register's rows |
| [`reports[].union` under `kind: ledger`](reports.md#an-opening-balance-register) | an account card over the posted lines and an opening-balance register, ordered across the members |
| [`reports[].union[].columns` - a scalar column](reports.md#an-opening-balance-register) | a per-line field passed through a union, empty for a member that does not map it |
| [`reports[].union[].opening`](reports.md#an-opening-register-member) | marks a union member as an opening register, so a window starting on its date reads the rows as opening |
| [`correspondence`](reports.md#balance-reports) | the general ledger axis on a balance report - turnovers bucketed by the account on the opposite side of the same entry, allocated proportionally, reconciling with the plain balance |
| [`kind: statement`](reports.md#statement-reports--account-to-line-mappings) | a statutory statement - declared lines over the balance ledger: account selectors, net-by-side measures, line arithmetic |
| [`kind: statement` / `cashAccounts`](reports.md#the-cash-basis--cashaccounts) | the cash basis - the direct-method cash-flow statement: lines read the cash received from and paid to their counter-accounts, reconciling with the change in cash |
| [`kind: ledger`](reports.md#ledger-reports--one-accounts-lines) | the account card - one account's lines in date order between its opening and closing balance, each with its running balance, reconciling with the balance report |
| [`scope`](reports.md#lifecycle-scope) | which lifecycle rows an aggregating report counts |
| [`widgets`](views-and-print.md#widgets--custom-dashboard-tiles) | custom KPI / embedded-page dashboard tiles |
| [`widget.section` / `widgets[].section`](views-and-print.md#dashboard-sections--section-order-size) | the dashboard section (tab) a tile belongs to; without one the tile is not shown |
| [`widget.order` / `widgets[].order`](views-and-print.md#dashboard-sections--section-order-size) | a tile's place in its section, and the section's place among the tabs |
| [`widget.size` / `widgets[].size`](views-and-print.md#dashboard-sections--section-order-size) | a content tile's width: `narrow`, `wide`, or `full` (a row of its own) |
| [`widget.kind: chart`](reports.md#dashboard-kpi-widgets) | the report's chart as a dashboard tile |
| [the event axis](glue-and-events.md#the-event-axis--lifecycle-events-and-process-step-events) | what a reacting glue entry binds to: an entity lifecycle event, a process step reached / completed, a declared enrichment phase, or a failed delivery |
| [`event.when`](glue-and-events.md#the-event-axis--lifecycle-events-and-process-step-events) | the guard of an axis binding: one `field ==\|!= literal` comparison over the event record, or a list of them meaning their AND - a status by seeded name or id |
| [`event: { onPhase, phase }`](glue-and-events.md#enrichment-phases--onphase) | bind a consumer to a declared enrichment moment instead of the insert it would race |
| [`notifications`](notify.md#notifications) | email on an event of the axis |
| [`to: "@config:KEY"`](notify.md#notifications) | a notify recipient read from configuration at send time; an unset key is the no-recipient no-op, an empty key is refused |
| [`notify.cc` / `notify.bcc`](notify.md#notifications) | copy recipients at every notify call site, in the forms `to` takes, each a list or one address; the block sends when any of the three resolves; `bcc` is named in no delivered header |
| [notify relation path](notify.md#notifications) | a notify recipient or `{placeholder}` that walks a chain of to-one relations to a field of the last target (`{subscription.customer.name}`), each related record read once per message; validated hop by hop when the file is read |
| [the notify block / `attach: print`](notify.md#the-notify-block--and-attach-print-sending-the-document-itself) | send a message about a record - with the record's own document attached - from a process step, a transition or a schedule |
| [`attach: { report, bind }`](notify.md#the-notify-block--and-attach-print-sending-the-document-itself) | attach a declared report, run per message with its `parameters` bound from the record the message is about - the customer statement, the supplier activity list; every parameter with an `initial` must be bound |
| [`notify.forEach`](notify.md#one-message-per-related-row-foreach) | fan the block out over a related collection: one message per row, every bare path resolved against the row |
| [`notify.html`](notify.md#the-messages-marked-up-form-html) | the same message marked up - sent as the alternative form of `body`, values escaped, placeholders unchanged |
| [`mailLayouts` / `notify.layout`](notify.md#one-look-for-every-message-maillayouts) | a named mail layout declared once, with a `{content}` slot for each block's `html` and `body`; `mailLayout` names the default, `layout: none` opts a block out |
| [`{#if}` in a notify text](notify.md#a-line-that-depends-on-the-record-if) | keeps or leaves out a sentence of a message on a value being set or on a comparison over the record |
| [`notify.channel`](notify.md#the-delivery-channel--channel) | the delivery channel of a notify block: `email`, the default and the only defined value - any other value is rejected at parse |
| [`notify`](notify.md#the-notify-block--and-attach-print-sending-the-document-itself) | `language` / `languageFrom` - the language of the whole message: its texts, the values in them and its attachment |
| [`attach: recordPrint`](notify.md#one-document-many-recipients-attach-recordprint) | in a fan-out: attach the ANCHOR record's document, rendered once, to every recipient's message (`{record.<field>}` addresses that record) |
| [notify link placeholders](notify.md#links-back-to-the-application-recordurl-inboxurl-appurl) | `{recordUrl}` / `{inboxUrl}` / `{appUrl}` / `{shareUrl}` - a message that carries the way back into the application |
| [`{shareUrl}`](notify.md#a-share-link-in-the-message-shareurl) | a share link to the issued copy of the record, created when the message is sent - for the reader without an account |
| [`notify.outcome`](notify.md#recording-the-delivery--outcome) | stamp `sent` / `failed: <reason>` / `skipped` on the record the message is about, in a declared string field, on every attempt - fail-soft, targeted, never empty for a processed record |
| [`onNotifyFailed`](notify.md#recording-the-delivery--outcome) | the delivery axis: an event about the record whose notify attempt failed, published with the stamp; binds in `notifications`, `integrations`, `outbound` and a process `trigger` |
| [`schedules`](schedules.md#schedules) | cron: notify and/or generate records per matching row, or hand the work to a `delegate`; `where` values may be moments relative to the firing; a generation's `children` take a row rule (`where`, one relation hop) and may leave out a child the target refuses (`onRefused: skip`) |
| [`schedules[].batch`](schedules.md#bounding-a-tick--batch) | bound one tick to a number of rows, taken in key order and continued by following ticks until the pass is done |
| [`schedules[].generate.unique`](schedules.md#the-natural-key---generateunique) | the natural key of a generated record - the target properties, as they will be stored, that make a re-run of the tick a recorded skip instead of a duplicate, children included |
| [`schedules[].generate.unique[].run`](schedules.md#the-natural-key---generateunique) | key on the period of the run (`day` / `week` / `month` / `quarter` / `year`) as a range over the date the run writes, for a target with no period column; `of:` names the date when the block writes more than one |
| [`schedules.escalate`](schedules.md#escalate--a-level-chosen-by-days-past-a-date) | place a queried row on a ladder of levels by whole days past one of its dates; write the level onto the generated record, key on it, and read its fields as `{escalation.<field>}` in the message |
| [`schedules[].delegate`](schedules.md#delegate--a-clock-for-hand-written-code) | hand the work of a tick to a hand-written handler named by its qualified name - once per row the schedule selects, or once per firing when it names no `entity`; the schedule's only action |
| [`schedules[].cron: "@config:KEY"`](schedules.md#delegate--a-clock-for-hand-written-code) | read a schedule's cron from the deployment's configuration when the job is registered; an unset key leaves the job unscheduled and is reported |
| [`integrations`](integration.md#integrations--outbound-http) | outbound HTTP on a data change |
| [`inbound`](integration.md#inbound--arrivals-from-outside) | records arriving from outside: a webhook, a queue/topic message, a dropped file |
| [`inbound.accept` / `inbound.map`](integration.md#reading-an-arrival-as-an-envelope--accept--map) | read an arrival as an envelope: gate on its type and version, map its keys onto the record, resolve a business key, or a composite one declared `unique` on the target, to a relation |
| [`inbound.dedupe`](integration.md#reading-an-arrival-as-an-envelope--accept--map) | the unique, required field that identifies an arrival: a message whose value is already stored is acknowledged and skipped, before any lookup, instead of being refused by the store and dead-lettered |
| [`inbound.map` collections](integration.md#an-envelope-array-as-composition-children--collections) | an envelope array becomes the composition children of the created record, stored with it as one unit |
| [`inbound.map` lookup `onMissing`](integration.md#reading-an-arrival-as-an-envelope--accept--map) | what a queue or topic arrival does with a message whose lookup resolves nothing: `drop` acknowledges it (the default), `deadLetter` fails the delivery so the channel retries it and keeps it as undeliverable |
| [`outbound`](integration.md#outbound--departures-on-a-queue-or-topic) | a record leaves on a queue or topic on an event - the record itself, or a declared payload |
| [`imports`](integration.md#imports--a-file-uploaded-into-rows) | a top-level collection: an uploaded CSV / MT940 / camt.053 file read into rows of the `into` entity, strictly decoded, stored whole or not at all, every run on an import ledger (not the entity-level `imports:` key) |
| [`imports.duplicateKey`](integration.md#imports--a-file-uploaded-into-rows) | the mapped fields that identify a row across uploads, enforced by the data store: a repeated key refuses the whole file with a conflict, simultaneous uploads included |
| [`exports`](integration.md#exports--a-file-in-an-exacting-format-over-a-query) | a fixed-width, delimited or XML file over an entity or a plain report, declared record by record and field by field, served as a download and a callable run; nothing is written approximately |
| [`exports.ledger`](integration.md#exports--a-file-in-an-exacting-format-over-a-query) | the entity, declared with no fields, on which every run is recorded append-only with its parameters, outcome, count, checksum and file |
| [`exports[].languages`](integration.md#exports--a-file-in-an-exacting-format-over-a-query) | the languages an export's file may be written in; a run picks one, the first by default; without it the file holds the base values, whoever runs it |
| [`exports` field `quote` / `endOfFile`](integration.md#exports--a-file-in-an-exacting-format-over-a-query) | a delimited field quoted always or only when it must be, whatever the export's `quoting`; text written once after the last record, such as CTRL+Z |
| [`exports` field normalisation](integration.md#normalising-a-fields-text) | `replace` / `case` / `allowed` + `onDisallowed` / `collapseSpaces` / `onLoss`: a text field written in the characters the format accepts, refused rather than written with letters lost, every change kept on the ledger |
| [`payload`](integration.md#payload--the-declared-envelope) | the declared envelope an outward-facing message carries (integrations and outbound alike), instead of the record as stored |
| [`rollups`](totals.md#rollups--denormalised-parent-totals) | counts, sums, the newest child's value (`op: latest`), balance + status maintenance (a status set is also relinquished), onto a local or cross-model parent |
| [`rollups.model` / `rollups.parent`](totals.md#a-child-owned-by-another-model--model--parent) | a roll-up whose counted child another model owns: the total lands on a local parent, read and subscribed as the owner publishes it |
| [`rollups[].where`](totals.md#rollups--denormalised-parent-totals) | which child rows a roll-up reduces - `{ field, op, value }` terms, `eq` / `ne`, their AND; `value: null` tests for an empty property |
| [`rollups[].of` / `by` / `where`](totals.md#rollups--denormalised-parent-totals) | may also name the columns a file child or an `audit: true` child carries - its file metadata and its audit columns |
| [`rollups[].guardAt` / `message`](totals.md#rollups--denormalised-parent-totals) | the child status at which a capacity ceiling is checked, and the refusal's text |
| [`rollups[].enforce`](totals.md#rollups--denormalised-parent-totals) | `false` keeps the sum and the balance against the `capacity` without refusing a child that exceeds it |
| [`settlements`](totals.md#settlements--payment-allocation) | auto-allocation of payments across open invoices |
| [`settlements[].order`](totals.md#settlements--payment-allocation) | the fields open documents are settled in - a scalar or a list - made total by the primary key |
| [`settlements[].junction` / `invoice` / `payment` / `amount` / `total` / `paid` / `pot` / `match`](totals.md#the-entrys-keys) | the three entities of a settlement and their fields: the junction row's amount, the document's total and paid amount, the payment's pot, and the relations a document and a payment must agree on |
| [`settlements[].status` / `payableStatuses`](totals.md#a-payable-document--status-and-payablestatuses) | the document's status relation and the status identifiers in which it is payable - a document outside them is settled from neither side |
| [`<Name>OnInvoice`](totals.md#the-document-side--a-step-the-author-places) | the generated document-side step of a settlement, bound as a service task's `delegate:` where the document becomes payable: draws the payer's unallocated payments, oldest first, onto the document's open amount |
| [`expansions`](generates.md#expansions--child-rows-from-a-date-span) | generated child rows per day / week / month |
| [`generates`](generates.md#generates--create-from) | one-click document-from-document cloning, mirrored or computed lines |
| [`generates.fromStatus`](generates.md#generates--create-from) | the source statuses a create-from may run from — so an already-invoiced proforma stops offering, and stops accepting, a second invoice |
| [`generates[].when` / `whenMessage`](generates.md#generates--create-from) | a condition over the source record that must hold for the create-from to run, and the refusal an invocation receives when it does not |
| [`generates.items.where`](generates.md#which-source-rows-become-lines--itemswhere--itemsrefuse) | which source rows of a mirrored `items` block become target lines — every condition must hold; a rule that qualifies no row refuses the generation |
| [`generates.items.refuse`](generates.md#which-source-rows-become-lines--itemswhere--itemsrefuse) | an authored message under which an unqualified source row refuses the whole generation before the header is built, instead of being skipped |
| [`generates.items.fromReport`](generates.md#lines-read-from-a-report--itemsfromreport-and-undo) | a create-from whose lines are a balance report's result rows, read with parameters bound to the source, filtered by `where`, with an optional counter line; refused on a second run while its target is live |
| [`generates.fromReport` / `generates.backReference`](generates.md#one-record-per-report-row--fromreport-and-undo-delete) | one record per balance report row, each carrying the source in its `backReference`; refused on a second run while any of them exists |
| [`generates.undo`](generates.md#lines-read-from-a-report--itemsfromreport-and-undo) | an undo action on the source: `reverse` books the target's declared reversal (items mode), `delete` deletes exactly the records one run wrote (rows mode) |
| [`generates[].items.backLink`](generates.md#consumed-rows--itemsbacklink) | a to-one of the items `from` entity to the target: each row that becomes a line is set to the created target in the same unit of work, a row already set never becomes a line again, and deleting the line that carries a row applies the relation's delete rule to it |
| [`generates.prompt`](generates.md#prompted-input--prompt) | collect the input the source cannot derive before the create, on any target, local, standalone or another model's |
| [`generates.prompt[].default`](generates.md#prompted-input--prompt) | pre-fill a prompted input from a property of the source; an input left empty takes it at the endpoint too |
| [`generates[].description` / `submit`](generates.md#the-dialog-says-what-the-action-does) | one paragraph under the title of the create-from's prompt or confirm dialog, naming the record's properties as `{property}`, and the caption of its run button |
| [`generates.prompt[].help`](generates.md#the-dialog-says-what-the-action-does) | one line under a prompted input's control |
| [`generates.link`](generates.md#a-link-row--link) | write one composition child of the source between it and the created target, in the same unit of work and through its own write path - the allocation that ties a recorded payment to its invoice |
| [`generates.event`](generates.md#event-driven-creation--event) | mint the document on a source event instead of a click, at most once - a lifecycle event or a process step |
| [`generates.event.mode`](generates.md#event-driven-creation--event) | one target per source (`once`, default) or one per delivered event (`append`) |
| [`generates.sourceStatusOnRetire`](generates.md#a-declared-reopen--sourcestatusonretire) | the completion hook's inverse: retiring or deleting the generated target - of this model or of another - returns the source - on an event-driven rule, whose trigger re-fires, or on a button rule with a `sourceStatus` hook |
| [`transitions`](transitions-and-postings.md#transitions--guarded-status-flips) | guarded on-demand status flips (void / cancel / reopen) |
| [`transitions[].personal`](transitions-and-postings.md#personal--the-owner-runs-the-transition) | the record's owner runs the transition from the personal surface, on their own records only, with no write role |
| [`transitions[].stamp`](transitions-and-postings.md#stamp--the-transition-issues-the-document-number) | the transition draws the entity's `stampOn: issue` number in the same write as its status, after its gated checks pass |
| [`transitions[].prompt`](transitions-and-postings.md#prompt--the-transition-asks-for-input) | the transition asks for the record's own fields before the move and writes the answers with the status; a required one left out, or one its field's rules refuse, refuses the move |
| [`postings`](transitions-and-postings.md#postings--source-document-to-ledger) | declarative source-document to balanced-document posting (an amended source rewrites the post it already made; a source that derives no item is not posted); item `when` row guards: string, ordering and ANDed terms; a `{token}` text in `map:` is a catalog message, written in the application's language |
| [`postings` `event.onDelete`](transitions-and-postings.md#an-amended-source-rewrites-its-posting) | a `reverses` entry run on the delete of the sibling's source, mirroring the original's stored lines negated |
| [`reversals`](transitions-and-postings.md#reversals--a-posted-documents-negated-twin) | a Reverse button on a posted record: a create-from to the same entity that negates the named amounts, links twin and original both ways, and refuses under a lock while a `refuse` condition holds |
| [`aggregates`](totals.md#aggregates--keyed-cross-entity-totals) | keyed cross-entity totals materialised into their own entity |
| [`checks: kind: guard`](checks.md#kind-guard--a-precondition-over-an-aggregate) | a precondition over an aggregate: block, mark for a task, or reject |
| [`resolves`](transitions-and-postings.md#resolves--fill-a-relation-from-a-register-valid-on-a-date) | fill a to-one from the register row valid on the record's date |
| [`resolves[].where`](transitions-and-postings.md#resolves--fill-a-relation-from-a-register-valid-on-a-date) | constant conditions ANDed onto a register lookup, so a register's history does not make it ambiguous |
| [`resolves[].copy`](transitions-and-postings.md#resolves--fill-a-relation-from-a-register-valid-on-a-date) | scalars of the covering row written onto empty record fields on the record's own write, and shown by the form before the save |
| [`resolves[].between.asOf`](transitions-and-postings.md#resolves--fill-a-relation-from-a-register-valid-on-a-date) | look a dated series up as of the record's date: the newest row on or before it, a tie on that date being ambiguous |
| [`resolves[].match` / `between.value` path](transitions-and-postings.md#resolves--fill-a-relation-from-a-register-valid-on-a-date) | a lookup operand read through the record's to-one relations — the document header from a line |
| [`posts`](transitions-and-postings.md#posts--derived-rows-on-an-event) | derived ledger rows emitted idempotently on an event |
| [`personal` / `partner`](roles-and-tools.md#personal-and-partner-surfaces) | per-user and per-partner row-scoped surfaces; `personalReadOnly` closes a surface, or one composition child's inherited surface |
| [`owner`](roles-and-tools.md#owner--a-mine-filter-on-the-regular-list) | a to-one to an `identity` entity: the regular list offers All / Mine, narrowed to the caller's own rows; no surface is added |
| [`entities[].members`](roles-and-tools.md#members--one-record-per-member-of-the-tenant) | keeps one record of the identity entity per member of the tenant - made on sign-in and/or when the member list reports them, adopted when it exists, written (never deleted) when the member is removed, and blanked when the person is erased |
| [`seeds`](data-and-naming.md#seeds) | initial data, CSV-backed sets, translations |
| [`stage`](data-and-naming.md#stage--what-a-status-means-to-the-lifecycle) | classify a status: draft / live / cancelled / void - and so its badge colour: outlined / positive / negative / muted |
| [`variant`](data-and-naming.md#variant--the-badge-colour) | a status seed row's badge colour, overriding its stage's: success / info / warning / destructive / neutral / muted; metadata, never a column |
| [status names](data-and-naming.md#status-references--name-not-number) | reference a status by its seeded name, not its positional id |
| [`multilingual` / `languages`](data-and-naming.md#multilingual-data) | translation tables + read-time translation overlay, on entity reads, report columns and renders alike; untranslated data counted from the tables |
| [catalog message `<key>_<category>`](data-and-naming.md#ui-labels) | the plural form a `count` picks, falling back to `<key>` |
| [`{name, lowercase}`](data-and-naming.md#ui-labels) | a label lower-cased inside a sentence, acronyms kept |
| [`translatable: false`](data-and-naming.md#keys-not-labels--translatable-false) | keeps a key of a multilingual entity out of the translation table, so what a rule matches on cannot be translated out from under it |
| [`permissions`](roles-and-tools.md#permissions) | roles - the ones a person may be given |
| [`permissions[].exclusive`](roles-and-tools.md#permissions) | `true` keeps the roles a deployment adds to every gate off the resources the entry binds, for reads and writes |
| [`permissions[].additive`](roles-and-tools.md#permissions) | `true` adds the entry's role to the gates of the resources it binds and keeps the roles those gates already hold, the derived ones included |
| [`tools`](roles-and-tools.md#tools--what-an-application-offers-to-assistants) | the operations an application offers to an AI assistant acting for a person - a read of one record, a search, grouped numbers, a report's rows, a hand-written endpoint, or a proposed change - each with a description for the model that chooses it, offered only to who may read its source, or write it for a proposal |
| [`tools: false`](roles-and-tools.md#tools--what-an-application-offers-to-assistants) | on a field or a to-one relation - it never leaves the application through a tool |
| [`tools[].aggregate`](roles-and-tools.md#aggregate--grouped-numbers) | a tool that answers an entity's records counted, summed and averaged, grouped by the dimensions the call chooses - by period, by a related record or by a value - never answering a group of fewer records than a minimum |
| [`tools[].create`](roles-and-tools.md#create-update-action--tools-that-propose) | a tool that proposes one new record of an entity with values for the listed fields - stored for the assistant's person, who confirms it in the application before anything is written |
| [`tools[].update`](roles-and-tools.md#create-update-action--tools-that-propose) | a tool that proposes new values for the listed fields of one record - confirmed by the person in the application, written as a change made by hand |
| [`tools[].action`](roles-and-tools.md#create-update-action--tools-that-propose) | a tool that proposes a transition of one record with its prompt values - the person's confirmation runs it, with its guards and their permission at that moment |

### Planned — recognised but not yet implemented

The following are parsed (or reserved) but not yet materialised by a generator; a conforming tool rejects or ignores them with a clear message rather than failing obscurely:

- Reserved `function` values for upcoming presentations (`Board`, `Gantt`, `Timeline`).
- **`manyToMany`** — parsed but never materialised; the supported shape is the [explicit intermediate entity](relations.md#many-to-many).
- **Cross-model status names and stage scopes** — a nomenclature owned by another model is seeded there, so its stages and names cannot be resolved from the referencing file; such references are rejected with the numeric-id fallback named. A `notExists` check's `where` and the retired statuses of a create-from's target are resolved in the owner model and are not part of this limit.
- **Cross-model phases** — a [phase](lifecycle.md#phases--enrichment-moments-an-entity-announces) of an entity owned by another model is declared there, so an `onPhase` binding cannot resolve it from the consumer's model.
- **A cross-model period register** — [`immutableInPeriod`](lifecycle.md#immutableinperiod--period--period-locking) requires its register in the same model; a register owned by another model is rejected rather than guarded silently.
