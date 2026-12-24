# A form's action says when it is offered, what it is called and what it does - the object form of `forms[].actions`

- **Status:** released in [1.21](../versions/1.21.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9196
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9224

## The problem

`forms[].actions` is a list of names. Every action is always a button, captioned with its name
made readable, and nothing on the form is about one action.

The Send step of an invoice has two completing actions, `send` and `markAsSent`, and an editable
sent method (e-mail, delivery, pick-up). The process mails the document only for `send` with the
method e-mail; in every other case both actions do the same thing. The person completing the task
sees two equal buttons whatever the method is, and cannot tell them apart. What they expect is one
button per case: with the method e-mail a primary **Send by e-mail** and a secondary **Mark as
sent** that says no e-mail goes out; with any other method only **Mark as sent** - and the buttons
following the method as it is changed on the form.

None of that can be written: an action has no condition over the record, no caption of its own, no
explanation, and no say in which action is the primary one.

## The proposed shape

An entry of `forms[].actions` may be an object; the bare name is unchanged and the two mix:

```yaml
forms:
  - name: SendSalesInvoice
    forEntity: SalesInvoice
    fields: [number, Customer, Customer.email, SentMethod]
    editable: [SentMethod]
    actions:
      - { name: send, label: Send by e-mail, when: "SentMethod == EMAIL", primary: true }
      - { name: markAsSent, label: Mark as sent, help: "The invoice was handed over another way; no e-mail goes out." }
```

| Key | Meaning |
| --- | --- |
| `name` | the action - the value the task is completed with, as the bare name is |
| `label` | the button's caption; default: the name made readable |
| `help` | one line shown with the action, saying what it does |
| `when` | the condition over the form's record under which the action is offered |
| `primary` | `true`: this is the form's primary action; `false`: it is not |

## Expected behaviour

- **`when` decides whether the action is shown.** It is a condition, or a list of conditions that
  must all hold, in the `forbidWhen` grammar over the form's record: a field or a to-one relation of
  `forEntity` compared with `==` / `!=` to a literal (a to-one by a seeded name or an id), `== null`
  / `!= null` for "is it set", or a one-hop `relation.field` the form lists in its `fields`. An
  action whose condition does not hold is not offered, and neither is its `help` line.
- **The condition follows the form.** It is evaluated against the values the form holds, an
  `editable` field included, and again whenever one of them changes - switching the method on the
  open form changes the buttons without reopening it.
- **The condition is presentation, not a rule.** A task still accepts every action its form
  declares; what each one does for each value of the record is decided by the process, and a rule
  that must hold is a `checks` entry. This is the stance `visibleWhen` takes.
- **`label` and `help` are translatable texts of the form**, beside its field labels: the help line
  is keyed with the caption it explains, so a language is added by translating, never by declaring
  a second action.
- **`primary: true` names the form's primary action.** Once a form names one, its other completing
  actions are presented as secondary, except those whose name already gives them a look of their own
  (the approving and the refusing ones). `primary: false` presents one action as secondary on its
  own.
- A form whose actions are all bare names generates exactly as before.

## Edge rules

- The object form requires `name`; any key other than the five above is refused, by name.
- `label` and `help` are non-blank texts; `primary` is a boolean; `when` is a string or a non-empty
  list of strings.
- Every `when` term MUST resolve against `forEntity`, with a literal of the compared type, as a
  `forbidWhen` term does; a form without `forEntity` cannot carry a `when`.
- A one-hop `relation.field` term MUST be one of the form's `fields`: the form holds only the hops
  it shows.
- `close`, the action that leaves the form without completing the task, takes no `when`.
- An action declared twice in one form is refused: an action is one button.

## Prior art / workarounds

A hand-written task form. Or one form per case behind a decision that reads the field before the
task - which cannot follow a field the same task edits. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9224. The condition grammar is `forbidWhen`'s;
the presentation-only stance is `visibleWhen`'s and `pickable`'s; `label` / `help` are the keys a
custom action's dialog inputs already use.

## Specification text

**Anchor:** Processes & forms > forms, after the section *items — the lines of the record*.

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

## DSL index

| Construct | What it does |
| --- | --- |
| [`forms[].actions[]` object form](#actions--when-an-action-is-offered-what-it-is-called) | `{ name, label, help, when, primary }` - a task action's caption, its explanation, the condition over the form's record under which it is offered, and the form's primary action |
