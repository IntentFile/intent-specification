# One e-mail layout that notify blocks share - `mailLayouts`

- **Status:** released in [1.22](../versions/1.22.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9251
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9258

## The problem

A notify block's `html` is the whole message. An application's e-mails usually share one look - a
header, a card around the content, a footer saying why the recipient gets the mail, the fallback link
under a button - so that markup is repeated in every `notifications[]` entry, every
`transitions[].notify`, every `schedules[].notify` and every process step that notifies. A change of
the footer is a change of every block, and the blocks drift apart: the look of an application's mail
is one decision, written as many times as there are messages.

## The proposed shape

```yaml
mailLayout: standard                 # the default every notify block takes
mailLayouts:
  - name: standard
    html: |
      <table><tr><td class="header">Acme</td></tr>
      <tr><td>{content}</td></tr>
      <tr><td class="footer">You get this e-mail because you placed a request.</td></tr></table>
    body: |
      {content}

      -- Acme

notifications:
  - name: requestDecided
    event: { onUpdate: PurchaseRequest }
    to: requester.email
    subject: "Your request was decided"
    body: "Request {number} was decided."
    html: "<p>Request <strong>{number}</strong> was decided.</p>"

transitions:
  - name: Cancel
    forEntity: PurchaseRequest
    from: [1]
    setStatus: 9
    notify:
      layout: none                   # this one goes out as written
      to: requester.email
      subject: "Request cancelled"
      body: "Request {number} was cancelled."
```

## Expected behaviour

- `mailLayouts` declares named layouts. A layout has an `html` and/or a `body`, each carrying the
  slot `{content}` exactly once.
- A notify block picks a layout with `layout: <name>`. Without the key it takes the model's
  `mailLayout` default, when one is declared. `layout: none` keeps the block out of the default.
- The block's own `html` takes the place of `{content}` in the layout's `html`, and its `body` in the
  layout's `body`. The result is the message: the same recipient, subject, attachments and delivery
  rules as before.
- Placeholders written in the layout resolve exactly as the block's own do - against the record the
  message is about (the row, inside a `forEach`), with every interpolated value escaped in `html`.
- A part the block does not write stays absent: a layout never gives a plain-text block an `html`
  alternative. A part the layout does not carry is sent as the block wrote it. `subject` is never
  wrapped.
- The layout applies at all four places a notify block is written.
- A model without `mailLayouts` generates exactly as before.

## Edge rules

- A `layout` or `mailLayout` naming no declared layout is an authoring error.
- A layout whose `html` or `body` carries `{content}` other than exactly once is an authoring error;
  so is a layout with neither `html` nor `body`, a blank one, a duplicate name, a key other than
  `name`, `html` and `body`, and a layout named `none`.
- The wrapped text is the message's text for every purpose the block's text served: placeholder
  checks, the references that must be loaded to resolve them, and translation of the message.

## Prior art / workarounds

- Copying the markup into every block, and editing every block when it changes.
- A hand-written sender for each message that needs the shared look.

Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9258.

## Specification text

**Anchor:** Declarative glue > The notify block - and `attach: print`, sending the document itself
(a new subsection following *The message's marked-up form: `html`*)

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

**Anchor:** Appendix A: DSL index (after the `notify.html` row)

| [`mailLayouts` / `notify.layout`](#one-look-for-every-message-maillayouts) | a named mail layout declared once, with a `{content}` slot for each block's `html` and `body`; `mailLayout` names the default, `layout: none` opts a block out |

## DSL index

| Construct | What it does |
| --- | --- |
| `mailLayouts` / `notify.layout` | a named mail layout declared once, with a `{content}` slot for each block's `html` and `body`; `mailLayout` names the default, `layout: none` opts a block out |
