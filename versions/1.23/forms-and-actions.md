# The Intent File Specification 1.23 — Forms and actions

[Table of contents](README.md) · previous: [Processes](processes.md) · next: [Reports](reports.md)

### forms

```yaml
forms:
  - name: ApproveOrder
    forEntity: Order
    fields: [orderDate, total, customer.name]   # fields or one-hop relation.field; the relation may be cross-model
    actions: [approve, reject]                  # complete the task
```

Generates one form per `forms[]` entry. Controls are typed by looking each field up against the bound entity (string to a text input, integer / decimal to a number input, boolean to a checkbox, date to a date picker, and so on). Actions become buttons, coloured by name (approve to positive; reject / decline / delete / cancel to negative; save / submit to emphasised).

A `relation.field` entry reads a field of a one-hop to-one relation, read-only — the related record
is loaded for the form rather than typed into it, and the control is typed by that record's
declaration of the field. The relation MAY be **cross-model**: a document's form can show a field of
the entity another model owns (an invoice's Send form showing the customer's address), which is the
same one-hop path a [`notify`](notify.md#notifications) recipient takes. A cross-model `relation.field` is a
projection of the owner's record — it cannot be listed in `editable:`, which takes a plain field or
a to-one relation of `forEntity` and never a dotted path.

> **Normative.** For a cross-model `relation.field`, the relation's `model:` MUST be declared in
> [`uses`](relations.md#reuse-dont-redefine--uses), and the referenced field is validated against the **owner's**
> model at generation time rather than against the local document. A conforming generator MUST
> refuse a field the owner model does not declare, naming the form, the path and the owner entity,
> instead of dropping the control silently: a control bound to a value nothing ever provides is
> indistinguishable from a record that has no value. The path stays **one hop** — a further segment
> is refused, since a cross-model relation reaches the owner's fields but not its relations — and a
> cross-model `relation.field` listed in `editable:` is refused, since the form cannot write a field
> its model does not own.

#### editable — the fields a task form writes back

A form used by a user task presents the record for a decision, so its fields are shown read-only.
`editable` lists the ones the person may fill in or change while deciding - the solution entered
before a ticket is resolved, the driver picked for a fine:

```yaml
forms:
  - name: ResolveTicket
    forEntity: Ticket
    fields: [subject, solution, assignee]
    editable: [solution, assignee]
    actions: [resolve]
```

An entry is a plain field of `forEntity` or one of its to-one relations, and is also listed in
`fields`. A plain field becomes an input typed as the field is declared; a relation becomes a picker
over the related entity's records. When the task is completed the values are written to the record
the process runs on - the process's `trigger` entity - as part of the completion itself: the edits
are first held to the entity's own rules, and a refusal leaves the task open and the record
untouched, with the rule's message shown to the person who submitted the form.

> **Normative.**
> `editable`, when present, is a list of names; omitted, it is empty. Each entry MUST be listed in
> the form's `fields` and MUST name a field `forEntity` declares or a to-one relation of
> `forEntity`; an entry that is a dotted `relation.field` path, an entry not in `fields`, and an
> entry that is neither MUST be reported as authoring errors naming the form and the entry. An
> entry naming a relation MUST also be reported when the relation is the `function: EntityStatus`
> relation, the composition parent or a cross-model relation, when no user task uses the form, and
> when `forEntity` is not the trigger entity of every process that uses the form as the form of a
> user task.
>
> On the form of a user task a conforming generator MUST render every plain field and to-one
> relation of `fields` read-only unless `editable` lists it. A listed field MUST be an input typed
> as the field is declared and a listed relation a picker over the records of the related entity
> whose value is the chosen record's key; each MUST be marked required when the field or relation
> is `required`. A form that is not the form of a user task MUST generate exactly as it does
> without `editable`.
>
> When the user task is completed, by any of the form's actions, the values the completion carries
> for the form's `editable` entries MUST be written to the record the process instance runs on, in
> the field's declared type. The write MUST touch only those fields, so that a change another
> writer made to any other field of the record is not reverted, and an entry the completion carries
> no value for MUST be left as stored. Before anything is written, the record with the edits
> applied MUST be held to the rules a user's save of the record holds its values to - a `required`
> value, a `length`, a `pattern`, and the entity's `checks` that apply to a user write. When one
> refuses, the completion MUST be refused with that rule's own message as a client error, the task
> MUST stay open, and the record MUST NOT be written. The write MUST take effect with the
> completion, before a `setRelationField` the same user task declares, before the step's
> `onStepCompleted` event and before the next step runs. On an `audit: true` entity the write MUST
> move `UpdatedAt` and `UpdatedBy`, the latter to the user who completed the task.
>
> A completion MUST NOT write anything else to the record or to the process: a value it carries
> for a name that is neither the action nor one of the form's `editable` entries MUST be ignored
> without refusing the completion, and MUST NOT become available to a later step; the record
> written MUST be the one the process instance runs on, whatever key the completion carries. A
> form used by several user tasks MUST be written back at each of them, each on its own completion.
> A form declaring no `editable` MUST generate exactly as before, and its completion writes nothing
> to the record.

#### items — the lines of the record

A task form may show the **lines** of the record it is about - the rows of a composition child of
`forEntity` that reference the record - as a read-only table under its fields:

```yaml
forms:
  - name: ApproveSalesInvoice
    forEntity: SalesInvoice
    fields: [number, Customer, total]
    items: { entity: SalesInvoiceItem, fields: [name, quantity, price, total] }
    actions: [approve, reject]
```

`items.entity` names the child, `items.fields` its own fields, one column each. The rows are read
when the form is opened, so the approver sees the lines as they stand, including those added after
the process started.

> **Normative.**
> A `forms` entry declaring `items:` MUST be refused unless it declares `forEntity`, `items.entity`
> is a composition child of `forEntity` declared in the same model through a `manyToOne`
> composition relation, `items.fields` lists at least one field and every entry is a field the
> child declares itself, and the form is the form of a user task in processes that are all
> triggered on `forEntity`. A conforming generator MUST render the lines read-only, one column per
> listed field in order, each value presented as the same field is presented on the form. The rows
> MUST be the child's rows referencing the task's record, read when the form is opened, and MUST be
> read with the access of the person opening it, through the same gate that governs reading the
> child's rows elsewhere: a person who may not read them MUST NOT be shown them, and the form MUST
> NOT widen that gate. A form declaring no `items:` MUST generate exactly as before.

#### actions — when an action is offered, what it is called

An entry of a form's `actions` is the action's name, or an object that says more about its button:

```yaml
forms:
  - name: SendSalesInvoice
    forEntity: SalesInvoice
    fields: [number, Customer, SentMethod]
    editable: [SentMethod]
    actions:
      - { name: send, label: Send by e-mail, when: "SentMethod == EMAIL", primary: true }
      - { name: markAsSent, label: Mark as sent, help: "The invoice was handed over another way; no e-mail goes out." }
```

`name` is the action, as the bare form is. `label` is the button's caption and `help` one line
shown with it; both are translatable texts of the form. `when` is a condition over the form's
record, in the `forbidWhen` grammar (a list is ANDed): while it does not hold, the action and its
help line are not shown, and it is evaluated again whenever a value on the form changes, so an
`editable` field decides the buttons as it is edited. `primary: true` names the form's primary
action, and the form's other completing actions step back.

The condition decides what the form **shows**. The task accepts every action its form declares, so
the decisions after the task route each action for every value of the record, and a rule that must
hold is a `checks` entry.

> **Normative.**
> A `forms[].actions` entry MUST be a name or an object declaring `name`; an object key other than
> `name`, `label`, `help`, `when` and `primary` MUST be refused. Each `when` term MUST be a
> `forbidWhen` term that resolves against `forEntity` - a field or a to-one relation, a presence
> test, or a one-hop `relation.field` that the form lists in `fields` - and a `when` on a form
> without `forEntity`, a `when` on `close`, and an action declared twice in one form MUST be
> refused. A conforming generator MUST show an action and its `help` only while its `when` holds
> against the values the form currently holds, re-evaluating when one changes, and MUST NOT take
> the condition for a rule: a task MUST accept every action its form declares. `label` and `help`
> MUST be translatable with the form's other texts. A form whose actions are all names MUST
> generate exactly as before.

### actions — custom buttons

Developer-defined buttons that open a custom page or call the application's own endpoint — the escape hatch when a workflow or a generated screen is not enough:

```yaml
actions:
  - name: OpenPortal
    forEntity: Order
    scope: entity            # per-record; 'page' = a whole-view toolbar button
    page: /custom/portal.html
```

#### call — a button for the application's own endpoint

An action MAY declare `call:` instead of `page:`. The button then sends one request to an endpoint
the application itself provides - the shape for a hand-written endpoint that owns a business rule,
guards its own state machine and explains its own refusals, which `generates` and `transitions`
cannot reach because they send their request to the endpoints the generator writes for them:

```yaml
actions:
  - name: EscalateTicket
    forEntity: Ticket
    label: Escalate
    fromStatus: [OPEN, ON_HOLD]          # offered only in these statuses
    can: Ticket:escalate                 # offered only to roles whose permissions list it
    prompt:
      - { name: level, type: integer, label: Level, required: true }
      - { name: note,  type: text,    label: Note }
    call:
      method: POST                       # POST (default) | PUT | DELETE
      path: /services/support/tickets/{id}/escalations
      body: { kind: MANUAL, level: "{level}", note: "{note}" }
    success: Escalation requested
  - name: RetryEscalation
    forEntity: Escalation
    label: Retry
    fromStatus: [FAILED]
    confirm: Run this escalation again?
    call: { path: /services/support/escalations/{id}/retry }
```

The action is unrelated to the `call` service-task shape of a process: that step runs inside a
process instance with nobody in front of it, while a `call:` action is a button a user presses on a
record.

- `method` is `POST`, `PUT` or `DELETE` (default `POST`); `path` is an absolute path under the
  application's service root, in which `{id}` - the only placeholder it may carry - is the clicked
  record's key.
- `body` is the request's JSON body. A string that is exactly `"{name}"` sends that prompt input
  typed by its control (a number, a boolean, `null` when left empty); `{name}` inside a longer
  string interpolates as text. Without `body` the request carries none.
- `prompt:` is a small form shown before the request, one entry per input
  (`{ name, type, label?, required?, default?, help? }`); `confirm:` is a question asked before it
  instead. `success:` is the confirmation shown after a 2xx answer.
- `fromStatus:` lists the statuses the record must stand in for the button to be offered, by seeded
  name or id as every [status reference](data-and-naming.md#status-references--name-not-number) is; `can:` names a
  [permission](roles-and-tools.md#permissions) token, and the button is offered only to callers holding a role whose
  `can` list carries it.

> **Normative.**
> A `call:` action MUST be exclusive with `page:`, and `call`, `prompt`, `confirm`, `fromStatus`,
> `can`, `success`, `description` and `submit` MUST be reported as authoring errors on an action
> that opens a page. `method` MUST be `POST`, `PUT` or `DELETE`; `path` MUST be absolute under the
> application's service root; `{id}` MUST be the only placeholder in the path and MUST be declared
> only on an action of `scope: entity`. Every `{name}` in `body` MUST name a declared prompt input;
> an input's `type` MUST come from the implementation's closed list of input types; `prompt` and
> `confirm` MUST NOT both be declared. `fromStatus` MUST be refused on an entity declaring no
> `function: EntityStatus` relation. A `can:` token that no role's `permissions` list carries MUST
> be reported, since the button would be offered to nobody.
>
> `fromStatus` and `can` decide only where the button is offered. A conforming generator MUST NOT
> add a server-side check for either: the endpoint the action calls is the enforcement, and its
> refusal - a 400 or a 409 - MUST be shown to the user with the endpoint's own message. A required
> prompt input MUST be enforced in the dialog before any request is sent. After a 2xx answer the
> user MUST be shown `success`, or "<label> completed" when none is declared. An action declaring
> none of these keys MUST generate exactly as before.

#### The dialog says what it acts on

A calling action's dialog MAY name the record it acts on, caption its run button, and offer, fill
and explain its inputs:

```yaml
actions:
  - name: InviteMember
    forEntity: Team
    description: "Invite a person to {name}. They get an email with a link to the team's workspace."
    submit: Invite
    prompt:
      - { name: email, type: email, label: Email, required: true, help: "name@company.com" }
      - name: roles
        type: multiselect
        label: Roles
        required: true                   # at least one
        default: [Member]
        options:
          - { value: Member, help: Uses the team's workspace }
          - { value: Lead,   help: Manages the team's members }
    call:
      path: /services/teams/teams/{id}/invitations
      body: { email: "{email}", roles: "{roles}" }
```

- `description:` is shown under the dialog's title, and `submit:` captions its run button (default
  "Run"). `description:` and `confirm:` may name properties of the clicked record as `{property}`:
  a field, a to-one relation, shown by its display text, or the stored display name a
  [`label:`](field-behaviour.md#label--a-stored-display-name) generates. A property the record holds no value in
  renders empty.
- `help:` is a line shown under an input's control.
- `type: multiselect` is one input offering several values. Its `options:` are
  `{ value, label?, help? }`, a bare string being its own value and label. It is sent as an array in
  options order, `[]` when nothing is ticked; a required multiselect needs at least one tick.
- `default:` opens an input with a value: a literal of the input's type, or a record `{property}`. A
  default fills only an input that is still empty when the dialog opens.

A dialog that changes a record's child rows opens with the rows the record already has. A
`default:`, `description:` or `confirm:` placeholder may name a collection path that the entity's
`list:` shows - `<collection>.<property>` or a bare `<collection>`:

```yaml
actions:
  - name: ChangeSkills
    forEntity: TeamMember                # list: [name, skills.skill]
    description: "Change the skills of {name}, now {skills.skill}."
    prompt:
      - { name: skills, type: multiselect, required: true, default: "{skills.skill}", options: [Java, SQL, Go] }
    call: { path: /services/teams/members/{id}/skills, body: { skills: "{skills}" } }
```

The multiselect then opens with the record's texts ticked, and in prose the texts are joined with
", ". The texts are matched against the option values, so the options are written as the texts the
collection holds.

> **Normative.**
> Every `{property}` in `description`, `confirm` or a record `default` MUST resolve to a field, a
> to-one relation or the stored display name of `forEntity`, or to a collection path its `list:`
> shows; an unknown name MUST be reported as an authoring error naming the action and the key, and
> any placeholder on an action of `scope: page` MUST be refused. `options` MUST be refused on an
> input that is not a multiselect, and a multiselect without them MUST be refused, as MUST a blank
> or a repeated option value. A literal default that does not fit its input's type, or that names
> no option of a multiselect, MUST be refused. A collection-path default MUST be refused on an input
> that is not a multiselect. A multiselect MUST be sent as an array of the ticked values in options
> order, and as `[]` when none is ticked; a required multiselect with no tick MUST be refused in the
> dialog before any request is sent. A default MUST NOT overwrite an input that already holds a
> value when the dialog opens. An action declaring none of `description`, `submit`, `help`,
> `default` or `options` MUST generate exactly as before.

Most records wait for one thing at a time: a draft claim for its submission, a failed delivery for
its retry. `primary: true` names that action, so the record offers it first:

```yaml
actions:
  - name: SubmitClaim
    forEntity: Claim
    label: Submit
    fromStatus: [DRAFT]
    primary: true
    call: { path: /services/claims/{id}/submissions }
```

While the action applies to the record it is the record's filled button - on the details sheet the
list opens and on the record page - and Edit steps aside, into the sheet's menu or to the page's
outlined button, as it does for a pending task. Where it does not apply, the record offers Edit
first as before.

> **Normative.**
> `primary: true` MAY be declared on an entity-scope action, on a `generates:` entry and on a
> `transitions:` entry, and MUST be reported as an authoring error on an action with `scope: page`.
> While a primary action applies to a record - its status guard holds and the caller holds its
> roles - a conforming generator MUST render it as the filled button of the record's details sheet
> and of its record page and MUST NOT also list it in the menu it fills; Edit, or Preview, MUST then
> be offered in the sheet's menu and as the page's outlined button. The filled slot MUST go to a
> pending process task first, then to a primary action that applies, then to Edit or Preview. Where
> several primary actions of an entity apply to one record, the first that applies MUST win. A model
> without `primary` MUST generate as it did before.

An action that destroys data should look like Delete, not like Export. `destructive: true` says so:

```yaml
actions:
  - name: PurgeArchive
    forEntity: Mailbox
    label: Purge archive
    fromStatus: [CLOSED]
    confirm: "Delete every archived message of {address}?"
    destructive: true
    call: { method: DELETE, path: /services/mailboxes/{id}/archive }
```

The action's dialog runs from a destructive button, and in every menu of the record the action sits
with Delete rather than with the other actions. It changes how the action is offered, never what it
does.

> **Normative.**
> `destructive: true` MAY be declared on an entity-scope action and on a `transitions:` entry; the
> default is `false`. For a destructive action a conforming generator MUST render the run button of
> its confirm or prompt dialog in the destructive variant, keeping its caption, and MUST place the
> action in every menu that offers it to a record - a list row, the details sheet, the record page,
> a composition panel row, a `related:` register row and a document page - in the destructive group:
> after a separator and directly above Delete, or, in a menu without Delete, as the last group after
> a separator. The group MUST be shown when it holds a destructive action or Delete, and a menu
> whose only offered action is destructive MUST still be rendered. The flag MUST NOT change the
> action's server-side behaviour. `destructive: true` together with `primary: true`, and on an action
> with `scope: page`, MUST be reported as authoring errors naming the action. A model without
> `destructive` MUST generate as it did before.
