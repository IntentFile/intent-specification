# A line that depends on the record - `{#if}` blocks in a notify text

- **Status:** released in [1.22](../versions/1.22.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9252
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9260

## The problem

A notify block's `subject`, `body` and `html` are fixed sentences with `{placeholder}` values. A
message that depends on what happened cannot be declared: "Reason: {declineReason}" is sent whether
or not there is a reason, and "It is on its way" cannot be said only when the request was approved.
Applications put the sentence together in hand-written code before the notify step, keep it in a
field of the record that exists only to carry it to the message, and print that field.

The same text has a second defect: the specification does not say what an empty value prints as,
and a reader of an e-mail should never see the word `null`.

## The proposed shape

No new key. A block inside any notify text:

```yaml
    notify:
      to: requestedBy
      subject: "Request {number}{#if urgent} (urgent){/if}"
      body: |
        Your request {number} was declined.
        {#if declineReason}Reason: {declineReason}{/if}
        {#if Status == APPROVED}It is on its way.{/if}
```

## Expected behaviour

- `{#if <condition>}...{/if}` is kept when its condition holds and left out when it does not, in
  `subject`, `body` and `html`.
- The condition is either a path a placeholder of the same block may read - a field, a to-one
  relation, a relation path, a `record.<field>` inside a `forEach`, an `escalation.<field>` of a
  schedule's ladder - which holds when its value is set, or one comparison
  `<Property> ==|!= <literal>` over the record's own property, the comparison an `event.when` guard
  takes.
- A block that stands alone on its line takes the line with it when it is left out, so the message
  has no empty line where the sentence was.
- A placeholder whose value is empty - a field without a value, a relation that is not set - prints
  as nothing.

## Edge rules

- Blocks do not nest, every block is closed, and `#if` is the only directive. Anything else is an
  authoring error.
- A condition path is checked like the placeholder of that path; a comparison is checked like an
  `event.when` term - the property is the record's own, the literal is a value of its type, and a
  seeded relation's row may be named, as a status is.
- A set value is one that is not empty: a text that is not blank, a boolean that is `true`, any other
  value that is present.
- The blocks are decided before the values are interpolated, so a value can never open or close a
  block.
- A translation of the text keeps each condition exactly as authored; it may move the block.

## Notes

Not part of this proposal: an `else` branch (write the negated condition in a second block), nested
blocks, and a condition combining several comparisons.

## Prior art / workarounds

Before this, the sentence was composed by a hand-written step before the notify step and stored in
a field of the record that existed only for the message. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/issues/9252.

## Specification text

**Anchor:** Declarative glue > The notify block - the subsection below placed after
*The message's marked-up form: `html`*.

#### A line that depends on the record: `{#if}`

A message often has a sentence that applies only sometimes - the reason of a decline, a note that
may be empty, a sentence for one status. A notify text says so with a block:

```yaml
    notify:
      to: requestedBy
      subject: "Request {number}{#if urgent} (urgent){/if}"
      body: |
        Your request {number} was declined.
        {#if declineReason}Reason: {declineReason}{/if}
        {#if Status == APPROVED}It is on its way.{/if}
```

The condition is a path a placeholder of the block may read, which holds when its value is set, or
the one comparison an `event.when` guard takes. A block alone on its line takes the line with it when
it is left out. There is no `else`: the other case is a second block with the negated condition.

> **Normative.** A `subject`, `body` or `html` MAY contain blocks `{#if <condition>}...{/if}`. A
> block MUST be closed, MUST NOT contain another block, and `#if` MUST be its only directive; a text
> breaking any of these MUST be rejected at parse time. The condition MUST be either a path that a
> `{placeholder}` of the same block may read - which holds when its value is set: not null, a text
> that is not blank, a boolean that is `true` - or one comparison `<Property> ==|!= <literal>` over a
> property of the record itself, validated and typed as an `event.when` term is, a seeded relation's
> row named by its `name` as a status is; a condition that does not resolve MUST be rejected at
> parse time.

> **Normative.** An implementation MUST keep a block's content when its condition holds and MUST
> leave it out otherwise; a block that is the only content of its line MUST take that line, line end
> included, with it when left out. The blocks MUST be decided before any value is interpolated, so
> that an interpolated value cannot open or close a block. A translation of the text MUST keep each
> condition as authored. A `{placeholder}` whose value is empty - no value, or a relation that is not
> set - MUST be interpolated as the empty string, in every part of the message.

## DSL index

| Construct | What it does |
| --- | --- |
| [`{#if}` in a notify text](#a-line-that-depends-on-the-record-if) | keeps or leaves out a sentence of a message on a value being set or on a comparison over the record |
