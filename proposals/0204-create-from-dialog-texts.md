# A create-from's dialog says what the action does

- **Status:** released in [1.21](../versions/1.21.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9197
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9225

## The problem

A `generates` button opens a dialog before it runs: the input form of its `prompt:`, or a plain
confirmation. Either shows the action's label and, for a prompt, the inputs - nothing else. It
cannot say what the action does.

A **Record Callback** button on a support ticket writes one callback row with the outcome the agent
types. It sends nothing to the customer. An agent asks "what is created, and is the customer
notified, when I press this?" and the dialog has no place to answer.

A `call:` action's dialog has had the answer since the dialog was given `description:`, `submit:`
and a per-input `help:`; a `generates` action, whose dialog is the same one, has none of the three.

## The proposed shape

The same three keys, on a `generates` entry and on its prompt entries:

```yaml
generates:
  - name: record-callback
    from: Ticket
    to: Callback
    label: Record Callback
    description: "Records that {Customer} was called back about ticket {number}. No e-mail is sent."
    submit: Record
    map: { Ticket: id }
    prompt:
      - { field: outcome, required: true, help: "What the customer said, in a sentence." }
```

## Expected behaviour

- **`description:`** is one paragraph under the dialog's title - in the input form of a prompted
  create-from and in the confirmation of one without a prompt.
- **It names the record.** A `{property}` in the description is replaced by that property of the
  record the button was pressed on: a field as the record holds it, a to-one relation by its
  target's display text. A property the record does not carry renders empty.
- **`submit:`** is the caption of the dialog's run button, in both dialogs. Without it the button
  keeps its default caption.
- **`help:`** on a prompt entry is one line under that input's control.
- **The texts are translated as the label is.** Where an implementation translates an action's
  label, the three texts are translatable the same way, a placeholder staying in the translated
  sentence wherever the translation puts it.
- **Nothing else changes.** The inputs, the request and the create are those of the create-from
  without the keys.

## Edge rules

- A `{property}` names a field or a to-one relation of the entity whose view shows the button
  (`forEntity`, the source by default), the name its `label:` generates, or a collection path its
  `list:` shows - the placeholders of a `call:` action's description.
- A placeholder needs a record of this model: it is an authoring error on `scope: page`, and on a
  create-from whose source another model owns (`fromUses:`). A description without placeholders is
  allowed on both.
- `help:` takes no placeholders.
- The three keys belong to the button's dialog, so each is an authoring error on a create-from
  declaring `button: false`.
- `help:` is a `generates` prompt entry's key. A transition's prompt entry, which shares the
  grammar, does not take it.

## Prior art / workarounds

The label can be lengthened ("Record Callback (no e-mail)"), which names the button and every menu
item after a sentence. A `call:` action to a hand-written endpoint has the three keys, at the price
of writing the create by hand, outside the create-from's mapping, guards and events. Reusing the
`call:` prompt's richer input grammar (`type`, `options`, literal `default`) on a `generates` prompt
was considered and left out: a create-from's inputs are properties of its target, typed there.

## Specification text

**Anchor:** Declarative glue > generates — create-from, a new subsection after
"Prompted input — `prompt:`".

#### The dialog says what the action does

A create-from's dialog MAY say what the action does, caption its run button and explain its inputs,
with the keys a [calling action's dialog](#the-dialog-says-what-it-acts-on) has:

```yaml
generates:
  - name: record-callback
    from: Ticket
    to: Callback
    label: Record Callback
    description: "Records that {Customer} was called back about ticket {number}. No e-mail is sent."
    submit: Record
    map: { Ticket: id }
    prompt:
      - { field: outcome, required: true, help: "What the customer said, in a sentence." }
```

- `description:` is one paragraph under the dialog's title, in the input form of a prompted
  create-from and in the confirmation of one without a prompt. It MAY name properties of the record
  the button was pressed on as `{property}`: a field, a to-one relation (shown by its target's
  display text), the name a `label:` generates, or a collection path the entity's `list:` shows.
- `submit:` is the caption of the dialog's run button.
- `help:` on a prompt entry is one line under that input's control.

> **Normative.**
> A `{property}` in `description` MUST name a property of the entity whose view shows the button,
> and MUST be reported as an authoring error when it names none, when the action has
> `scope: page`, and when the source is owned by another model. `description`, `submit` and a
> prompt entry's `help` MUST be reported as authoring errors on a create-from declaring
> `button: false`, and `help` MUST be reported on a transition's prompt entry. A conforming
> generator MUST show the description in both dialogs with each placeholder replaced by the
> record's value - a to-one by its target's display text, a property the record does not carry by
> nothing - and MUST show `submit` as the run button's caption and `help` under its input. Where
> the generator makes an action's label translatable, the three texts MUST be translatable the same
> way. The keys MUST NOT change the request the dialog sends or what the create-from writes, and a
> create-from declaring none of them MUST generate exactly as before.

## DSL index

| Construct | What it does |
| --- | --- |
| [`generates[].description` / `submit`](#the-dialog-says-what-the-action-does) | one paragraph under the title of the create-from's prompt or confirm dialog, naming the record's properties as `{property}`, and the caption of its run button |
| [`generates.prompt[].help`](#the-dialog-says-what-the-action-does) | one line under a prompted input's control |
