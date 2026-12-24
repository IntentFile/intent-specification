# The Intent File Specification

#### Version 1.24

This version, released 2026-12-24, adds to [1.23](../1.23/README.md):

- **[`generated: { from }`](fields.md#generated--from---where-generated-keys-start)** — the first value a generated primary key takes, and the floor a seed import never moves the counter below.
- **[`languages` on an export](integration.md#exports--a-file-in-an-exacting-format-over-a-query)** — the languages an export's file may be written in, one chosen per run.
- **[a ledger report over a union](reports.md#an-opening-balance-register)** — a balance, a statement or an account card that reads the posted lines and an opening-balance register as one ledger, with [`opening: true`](reports.md#an-opening-register-member) on the register's member.
- **[`per: [A, B]`](field-behaviour.md#document-numbering)** — a number series partitioned by several relations.
- **[`batch` on a schedule](schedules.md#bounding-a-tick--batch)** — at most so many rows a tick, continued by following ticks.
- **[`follows` on a to-one](relations.md#follows--a-to-one-that-follows-a-lookup)** — a relation found from what the user types and shown before the save, with an optional fallback record, and derived on every write when it is read-only.

It states precisely:

- **[an import's and an export's refusals](integration.md#exports--a-file-in-an-exacting-format-over-a-query)** — in the language of the refused request, and a failed export run is a conflict.
- **[an export reads the base values](integration.md#exports--a-file-in-an-exacting-format-over-a-query)** — whoever runs it, unless it declares `languages`.
- **[a to-one's `show:` labels its picker](relations.md#relation-attributes)** — where the target has no name.
- **[a relation is printed by the text the screens show it by](views-and-print.md#what-a-relation-is-printed-by)** — and one whose target has no label is left out and reported.
- **[a refusal names the field, not the expression](transitions-and-postings.md#transitions--guarded-status-flips)** — a cross-model `agree`, a transition's `when:` and a taken slot, in the reader's language.
- **[an overflowing total and a refused slot are named by their labels](totals.md#rollups--denormalised-parent-totals)** — in the reader's language, never by an identifier.

Version [1.23](../1.23/README.md) and its predecessors remain unchanged. The constructs in the first list are opt-in, and a file
written for 1.23 that uses none of them reads and generates as it did, with these exceptions: a failed export run is
now answered as a conflict (409), no longer as unprocessable (422), and the refusals of an import and of an export are
now in the language of the refused request; an export that declares no `languages:` now reads the base values whoever
runs it, no longer the language of the person running it; a to-one whose target has no name is now shown by the first
`show:` field instead of the key; a newly generated print template now prints a relation by the label the screens use,
and leaves out and reports one whose target has none; a transition refused by its `when:` guard no longer quotes the
guard's expression; the refusals of a cross-model `agree`, of a taken slot, of the slot window and of a total its
column cannot hold now name fields and entities by their labels, in the language of the refused request; a partition
new to a number series now continues from the next free number of its own rows; and `generated` as a mapping,
`follows` on a relation, `languages` on an export and a `union` under a ledger kind, rejected before, now have a
meaning.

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
