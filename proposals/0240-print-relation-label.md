# A to-one relation is printed by the text the screens show it by

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/IntentFile/intent-specification/issues/334
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9431

## The problem

A loan document lists the books lent, one line per book. A book has no `name`: it is known by its
`title`. The line list on screen shows each line's book by that title, but the printed loan has no
lines table at all - a relation the application shows as text was left out of the printed document
because the print used a narrower rule than the screens to decide what a target is called, and a line
made only of such relations vanished with it, without a message.

## The proposed shape

No new key. The model is the one an author already writes:

```yaml
entities:
  - name: Book
    fields:
      - { name: id,    type: integer, primaryKey: true, generated: true }
      - { name: blurb, type: text }
      - { name: title, type: string }
  - name: Loan
    function: Document
    fields:
      - { name: id,     type: integer, primaryKey: true, generated: true }
      - { name: number, type: string, function: DocumentTitle }
  - name: LoanItem
    function: DocumentItem
    fields:
      - { name: id, type: integer, primaryKey: true, generated: true }
    relations:
      - { name: Loan, kind: manyToOne, to: Loan, composition: true, required: true }
      - { name: Book, kind: manyToOne, to: Book, required: true }
```

## Expected behaviour

- A to-one relation's target is labelled by one rule, in this order: its `label:` expression (the
  stored name it produces); else its `name` field; else its `function: DocumentTitle` field; else its
  first string field that is not a `text` field. Where the target has neither a `label:` nor a `name`
  field, the first entry of the relation's `show:` that is a field of the target comes before the
  last two steps.
- The screens (a picker, a list column, a filter, a held value) and the printed document use that
  rule alike: the relations of a document's header and the relation columns of its lines. In the
  example the printed loan has a `Book` column with each line's title, the `blurb` paragraph passed
  over.
- A target the rule gives no label (only a key and numbers) is not printed by a made-up text: the
  relation is left out of the printed document, and the generation reports it, naming the document,
  the relation and what would label it - a `name` field, a `label:`, a `function: DocumentTitle`
  field or a string field.
- Where nothing resolves, the screens still fall back to the target's key, as before; what they show
  does not change.
- A field that is `sensitive` or limited by `visibleTo` is never the fallback label (the fourth step,
  or a `show:` entry) of a printed document or of the lookup of a prompt, which are read by people the
  field is withheld from; a target whose only string field is such a field is treated as having no
  label. The screens keep labelling by it, as they always have.
- The text a prompt's to-one lookup offers follows the same chain (including the relation's `show:`),
  so it no longer falls back to the key for a target with a plain string field. A task's subject is
  not widened: it names a record only by its `label:`, `name` or `function: DocumentTitle` field.

## Edge rules

> **Normative.** A generator MUST label a to-one relation's target in a printed document by the same
> property it labels it by on screen, and MUST NOT print the target's key in its place.

- A relation to a target of another model keeps the convention of the model that owns it.
- A relation left out of a printed document because its target has no label MUST be reported by the
  generation.
- A template that is already written is never regenerated over (see the printable documents section): a project generated earlier gets the column only by deleting or editing its print template.

## Prior art / workarounds

Hand-editing the printed template to name a field of the related record
(`{{document.Book.title}}`), which works for the header but not for a line made only of relations.
Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9431.

## Specification text

**Anchor:** Presentation > Printable documents, after the placeholder list (`{{document.<Relation>}}`
a to-one relation's display label) and before *Alternative operands in a placeholder*.

#### What a relation is printed by

`{{document.<Relation>}}` and a relation column in a table bound to the items print the target of a
to-one relation by its **label**: the one text the application shows that target by wherever a
relation is displayed. It is, in this order: the target's `label:` expression; else its `name` field;
else its `function: DocumentTitle` field; else its first string field that is not a `text` field.
Where the target has neither a `label:` nor a `name` field, the first entry of the relation's `show:`
that is a field of the target comes before the last two steps. A field that is `sensitive` or limited
by `visibleTo` is not used for the last two steps, because a printed document is read by people it is
withheld from.

> **Normative.**
> A generator MUST label a to-one relation's target in a printed document by the same property it
> labels it by on screen, except that a `sensitive` or role-restricted field MUST NOT be the fallback label, and MUST NOT print the target's key in its place. A relation whose target
> resolves no label MUST be left out of the generated print template, and the generation MUST report
> it, naming the document, the relation and what would label the target. A relation to a target of
> another model is labelled by the model that owns it.

## DSL index

| Construct | What it does |
| --- | --- |
| [a to-one relation's label in a print](#what-a-relation-is-printed-by) | the relation is printed by the text the screens show it by - `label:`, `name`, `DocumentTitle`, first string field, with `show:` before the last two where the target has no name; none resolves (or only a restricted string does): left out and reported |
