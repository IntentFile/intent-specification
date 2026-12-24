# A calling action's dialog, a field's help line and the application's title are translated like a label

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9495
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9512
- **Amends:** [0204 - create-from dialog texts](https://github.com/IntentFile/intent-specification/pull/310)

## The problem

A conforming generator translates an action's label and, since 0204, a create-from's dialog texts.
Other texts an author writes for the reader were shown as authored in every language:

- a calling action's dialog - its `confirm`, `description`, `submit` and `success`, each prompt
  input's caption and `help`, and its options' captions and help lines;
- a field's `description:`, shown as the help line under the field in the record's form;
- the model's own `title` and `description`, which the application shows as its name.

A translator had nowhere to put a translation of them, so a translated application still read them
in the default language. A help line was also taken as markup, so a text such as "price < 100"
broke the form.

## The proposed shape

No new key. The examples of the calling actions, of a field's `description:` and of the model's
`title` / `description` hold as they are.

## Expected behaviour

- Every text above is translatable the way an action's label is, in the language of the reader.
- A field's help line is shown as text.

## Edge rules

- `{property}` placeholders stay in the translated text and are filled afterwards, as in a
  create-from's dialog.
- A model without a `title` is named by whatever the implementation names it by; only an authored
  title or description is a text to translate.

## Prior art / workarounds

0204 made a create-from's dialog translatable. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9512.

## Specification text

**Anchor:** Declarative glue > generates - create-from > The dialog says what the action does
(0204). In the normative block, "Where the generator makes an action's label translatable, the
three texts MUST be translatable the same way." is replaced as follows:

> Where the generator makes an action's label translatable, the three texts MUST be translatable the
> same way, and so MUST a calling action's `confirm`, `description`, `submit` and `success`, each of
> its prompt inputs' caption and `help`, and its options' captions and help lines.

**Anchor:** Entities & fields > fields, after the list of a field's keys:

> **Normative.** A field's `description:` shown as a help line MUST be translatable the way the
> field's label is, and MUST be shown as text. The model's `title` and `description`, where the
> application shows them, MUST be translatable the same way.

## DSL index

No new key; the DSL index is unchanged.
