# The Intent File Specification

#### Version 1.25

This version, released 2026-12-24, adds to [1.24](../1.24/README.md):

- **[`having` on `kind: notExists`](checks.md#kind-notexists--a-status-move-refused-while-a-matching-row-of-another-entity-exists)** — a status move refused only while an aggregate of the matching rows - a count or a sum - holds.
- **[`init: { from, valueFrom }`](relations.md#relation-attributes)** — a to-one relation, a start status included, defaulted to the value a related record holds.
- **[`between.asOf` on a lookup](transitions-and-postings.md#resolves--fill-a-relation-from-a-register-valid-on-a-date)** — a dated series looked up as of the record's date: the newest row on or before it.
- **[a scalar column and `correspondence:` on an account card over a union](reports.md#an-opening-balance-register)** — a per-line field passed through a union, and the accounts on the other side of each line's entry.
- **[`quote` on an export field and `endOfFile`](integration.md#exports--a-file-in-an-exacting-format-over-a-query)** — a delimited field quoted on its own, and text written once after the last record.
- **[`serves` under `share`](field-behaviour.md#share--an-issued-document-through-a-link)** — a link that follows its record to the newest stored copy.
- **[`normalize: phone`](fields.md#normalize--the-stored-form)** — a national phone number stored in its international form.
- **[a business key over one to-one relation](field-behaviour.md#unique--a-business-key-over-more-than-one-field)** — at most one row per target.

It states precisely:

- **[what is translated like a label](fields.md#fields)** — a calling action's dialog texts, a field's help line and the model's title and description.
- **[a check's name](checks.md#checks--declarative-validations)** — its translation key and its warning code stay with the check when the checks around it change.
- **[a to-one relation's column is indexed](relations.md#relations)** — without a declaration, on a new and on an already stored entity.
- **[refusals name things by their labels](generates.md#generates--create-from)** — a report value that does not read as its type, a record a create-from refuses, and a refused cell of a report-driven create-from, in the language of the request.
- **[multilingual data](data-and-naming.md#data)** — translation seeds per record and language, a refused edit of a translated value, keys compared in their stored values, coverage judged by the module's base language, a report parameter that searches what the column shows, and issued values that are never translated.
- **[a message's values are read in the language it is delivered in](notify.md#the-notify-block--and-attach-print-sending-the-document-itself)** — as its texts and its attachment are.
- **[a text a posting or a create-from writes into a record](transitions-and-postings.md#postings--source-document-to-ledger)** — is a catalog message, written in the application's language.

Version [1.24](../1.24/README.md) and its predecessors remain unchanged. The constructs in the first list are opt-in, and a file
written for 1.24 that uses none of them reads and generates as it did, with these exceptions: a check without an `id`
is now translated, and its warning confirmed, under a name derived from what it is about, no longer from its position;
the stored column of every to-one relation is now indexed, on entities stored by an earlier generation too; a calling
action's dialog texts, a field's help line and the model's title and description are now translatable; a report value
that does not read as its type and the refusals of a create-from now name parameters, columns and records by their
labels, in the language of the request; a write that changes a translated value of a multilingual record is now
refused instead of answered as a success, and a deleted record takes its translations with it; the translation seeds
of one entity no longer replace one another, and a record translated twice into one language, a translation of an
undeclared record and a translation seed that sets a `uuid` or a numbered field are now authoring errors; a key of a
multilingual entity is now compared in its stored values; untranslated data is now counted against the module's base
language and by complete translations; a report parameter on a translated column now searches the translation; a
message now reads the values it interpolates in the language it is delivered in; a text a posting or a create-from
writes into a record is now written in the application's language, not the acting user's; and a business key naming a
single to-one relation, rejected before, now has a meaning.

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT", "SHOULD", "SHOULD NOT",
"RECOMMENDED", "NOT RECOMMENDED", "MAY", and "OPTIONAL" in this document are to be interpreted as
described in [BCP 14](https://tools.ietf.org/html/bcp14) [RFC2119](https://tools.ietf.org/html/rfc2119)
[RFC8174](https://tools.ietf.org/html/rfc8174) when, and only when, they appear in all capitals, as
shown here. Rules highlighted as **Normative** bind every conforming file and generator; all other
text is informative.

This document is licensed under [The Apache License, Version 2.0](https://www.apache.org/licenses/LICENSE-2.0.html).

A rendered, navigable version of this specification is published at
[intentfile.org](https://intentfile.org/spec/). The files of this directory are the normative source.

## Table of contents

One version number covers every file of this directory. Each file is one area of the
specification, and a section keeps its heading and its anchor in whichever file holds it.

| Chapter | File | Sections |
| --- | --- | --- |
| [Overview](overview.md#overview) | [overview.md](overview.md) | [The three altitudes](overview.md#the-three-altitudes) · [The scope boundary](overview.md#the-scope-boundary) · [Editor-first, not a runtime artefact](overview.md#editor-first-not-a-runtime-artefact) · [The workflow](overview.md#the-workflow) · [Project layout](overview.md#project-layout) · [The file is YAML, not JSON](overview.md#the-file-is-yaml-not-json) · [A minimal complete file](overview.md#a-minimal-complete-file) · [Authoring rules](overview.md#authoring-rules) |
| [Entities & fields](fields.md#entities--fields) | [fields.md](fields.md) | [fields](fields.md#fields) |
| Entities & fields | [field-behaviour.md](field-behaviour.md) | [Role-scoped field visibility — `visibleTo`](field-behaviour.md#role-scoped-field-visibility--visibleto) · [Status-gated visibility — `visibleWhen`](field-behaviour.md#status-gated-visibility--visiblewhen) · [banners — the record page says what needs attention](field-behaviour.md#banners--the-record-page-says-what-needs-attention) · [defaultValue — field defaults](field-behaviour.md#defaultvalue--field-defaults) · [fixedAfterCreate — set on create, fixed afterwards](field-behaviour.md#fixedaftercreate--set-on-create-fixed-afterwards) · [fixedWhenReferenced — fixed while the row is referenced](field-behaviour.md#fixedwhenreferenced--fixed-while-the-row-is-referenced) · [Calculated fields](field-behaviour.md#calculated-fields) · [Document numbering](field-behaviour.md#document-numbering) · [label — a stored display name](field-behaviour.md#label--a-stored-display-name) · [function — the presentation role](field-behaviour.md#function--the-presentation-role) · [Attachments and snapshots](field-behaviour.md#attachments-and-snapshots) · [share — an issued document through a link](field-behaviour.md#share--an-issued-document-through-a-link) · [Setting entities](field-behaviour.md#setting-entities) |
| Entities & fields | [checks.md](checks.md) | [checks — declarative validations](checks.md#checks--declarative-validations) |
| Entities & fields | [lifecycle.md](lifecycle.md) | [immutableWhen / immutable — user-write immutability](lifecycle.md#immutablewhen--immutable--user-write-immutability) · [immutableInPeriod / period — period locking](lifecycle.md#immutableinperiod--period--period-locking) · [lifecycle — the legal status graph](lifecycle.md#lifecycle--the-legal-status-graph) · [locksWithMaster — a child collection that outlives its master's lock](lifecycle.md#lockswithmaster--a-child-collection-that-outlives-its-masters-lock) · [history — the change trail](lifecycle.md#history--the-change-trail) · [phases — enrichment moments an entity announces](lifecycle.md#phases--enrichment-moments-an-entity-announces) · [hierarchy / leafOnly — tree entities](lifecycle.md#hierarchy--leafonly--tree-entities) |
| [Relations & multi-model](relations.md#relations--multi-model) | [relations.md](relations.md) | [relations](relations.md#relations) · [Many-to-many](relations.md#many-to-many) · [Subset — a value set, not a row set](relations.md#subset--a-value-set-not-a-row-set) · [Multi-model applications](relations.md#multi-model-applications) · [related — list the records that reference this entity](relations.md#related--list-the-records-that-reference-this-entity) |
| [Processes & forms](processes.md#processes--forms) | [processes.md](processes.md) | [processes](processes.md#processes) |
| Processes & forms | [forms-and-actions.md](forms-and-actions.md) | [forms](forms-and-actions.md#forms) · [actions — custom buttons](forms-and-actions.md#actions--custom-buttons) |
| [Presentation](reports.md#presentation) | [reports.md](reports.md) | [reports](reports.md#reports) |
| Presentation | [views-and-print.md](views-and-print.md) | [widgets — custom dashboard tiles](views-and-print.md#widgets--custom-dashboard-tiles) · [view — calendar, range, slots](views-and-print.md#view--calendar-range-slots) · [documentItemsLayout: chat — conversation threads](views-and-print.md#documentitemslayout-chat--conversation-threads) · [Printable documents](views-and-print.md#printable-documents) |
| [Declarative glue](glue-and-events.md#declarative-glue) | [glue-and-events.md](glue-and-events.md) | [Glue is generated integration code](glue-and-events.md#glue-is-generated-integration-code) · [The event axis — lifecycle events and process-step events](glue-and-events.md#the-event-axis--lifecycle-events-and-process-step-events) |
| Declarative glue | [notify.md](notify.md) | [notifications](notify.md#notifications) · [The notify block — and `attach: print`, sending the document itself](notify.md#the-notify-block--and-attach-print-sending-the-document-itself) |
| Declarative glue | [schedules.md](schedules.md) | [schedules](schedules.md#schedules) |
| Declarative glue | [integration.md](integration.md) | [integrations — outbound HTTP](integration.md#integrations--outbound-http) · [inbound — arrivals from outside](integration.md#inbound--arrivals-from-outside) · [outbound — departures on a queue or topic](integration.md#outbound--departures-on-a-queue-or-topic) · [imports — a file uploaded into rows](integration.md#imports--a-file-uploaded-into-rows) · [exports — a file in an exacting format over a query](integration.md#exports--a-file-in-an-exacting-format-over-a-query) |
| Declarative glue | [totals.md](totals.md) | [rollups — denormalised parent totals](totals.md#rollups--denormalised-parent-totals) · [aggregates — keyed cross-entity totals](totals.md#aggregates--keyed-cross-entity-totals) · [settlements — payment allocation](totals.md#settlements--payment-allocation) |
| Declarative glue | [generates.md](generates.md) | [expansions — child rows from a date span](generates.md#expansions--child-rows-from-a-date-span) · [generates — create-from](generates.md#generates--create-from) |
| Declarative glue | [transitions-and-postings.md](transitions-and-postings.md) | [transitions — guarded status flips](transitions-and-postings.md#transitions--guarded-status-flips) · [postings — source document to ledger](transitions-and-postings.md#postings--source-document-to-ledger) · [reversals — a posted document's negated twin](transitions-and-postings.md#reversals--a-posted-documents-negated-twin) · [posts — derived rows on an event](transitions-and-postings.md#posts--derived-rows-on-an-event) · [resolves — fill a relation from a register valid on a date](transitions-and-postings.md#resolves--fill-a-relation-from-a-register-valid-on-a-date) · [Guardrails](transitions-and-postings.md#guardrails) |
| [Scoped surfaces & roles](roles-and-tools.md#scoped-surfaces--roles) | [roles-and-tools.md](roles-and-tools.md) | [Personal and partner surfaces](roles-and-tools.md#personal-and-partner-surfaces) · [permissions](roles-and-tools.md#permissions) · [tools — what an application offers to assistants](roles-and-tools.md#tools--what-an-application-offers-to-assistants) |
| [Data, seeds & naming](data-and-naming.md#data-seeds--naming) | [data-and-naming.md](data-and-naming.md) | [seeds](data-and-naming.md#seeds) · [Multilingual data](data-and-naming.md#multilingual-data) · [Naming and tables](data-and-naming.md#naming-and-tables) |
| [Appendix A: DSL index](dsl-index.md#appendix-a-dsl-index) | [dsl-index.md](dsl-index.md) | [Planned — recognised but not yet implemented](dsl-index.md#planned--recognised-but-not-yet-implemented) |
