# The delivery channel of a notify block - `channel:`

- **Status:** released in [1.20](../versions/1.20.md)
- **Issue:**
- **Implementation:** Eclipse Dirigible - already implemented: the key is read on every notify block
  and checked at parse.

## The problem

The notify block's own introduction names the key - "`to` / `subject` / `body` (+ `channel`) is one
reusable notify block" - and nothing else in the document does. A reader cannot tell what values it
takes, what it is when omitted, or what a generator does with a value it does not deliver on. An
author who writes `channel: sms` on a reminder, expecting a text message, has no rule to read: the
specification neither promises the message nor refuses the model. The rest of the notify block is
written in the vocabulary of one channel - an address, a subject, an attachment, a marked-up
alternative form - so the one key that would change all of it is the one left undefined.

## The proposed shape

```yaml
notifications:
  - name: welcomeMember
    event: { onCreate: Member }
    channel: email                       # the default, and the only defined value
    to: email
    subject: "Welcome to the library"
    body: "Hi, your membership is active."
```

## Expected behaviour

- `channel` names the delivery channel the message is handed to. `email` is the only defined
  value.
- A block that omits `channel` is delivered exactly as one that declares `channel: email`: in the
  example, removing the line changes nothing.
- Any other value is refused when the model is parsed. `channel: sms` on the block above is an
  authoring error naming the call site and the value; no message is generated for it, on email or
  otherwise.
- The key is part of the notify block, so it is authorable at every call site of the block: a
  `notifications[]` entry, a `schedules[].notify`, a `transitions[].notify` and a `serviceTask`'s
  `args.notify`.

## Edge rules

- Omitted or empty, `channel` is `email`.
- The value is compared exactly: `Email` and `EMAIL` are refused like any other unknown value.
- The value is a literal. It is not a field, a relation path, a `@config:` reference or a
  `{placeholder}`: the channel is fixed when the model is generated, not chosen per record.
- `channel: email` changes nothing about the rest of the block. Recipients, `attach`, `html`,
  `forEach`, `outcome`, the `onNotifyFailed` axis and every placeholder behave as they do on a block
  that omits the key.

## Prior art / workarounds

None is needed: the key has one value and it is the default, so authors omit it. A message on
another channel is sent through an [integration](../versions/1.19.md#integrations--outbound-http)
or an outbound departure, not through a notify block. The reference implementation accepts the key
on every notify block and refuses every value but `email` at parse.

## Specification text

**Anchor:** *The notify block — and `attach: print`, sending the document itself*: a new
subsection *The delivery channel — `channel`* follows the section's own text, before *Recording the delivery — `outcome:`*.

#### The delivery channel — `channel`

`channel` names the delivery channel a notify block's message is handed to. `email` is the only
value this specification defines, and it is the default, so the key is normally omitted: a block
that declares `channel: email` and one that declares no `channel` are the same block.

```yaml
    notify:
      channel: email                     # the default, and the only defined value
      to: Customer.email
      subject: "Invoice {number}"
      body: "Dear {Customer.name}, please find invoice {number} attached."
```

The value is a literal, fixed when the model is generated - not a field, a relation path, a
configuration reference or a placeholder. Everything else this specification says about a notify
block - its recipients, its attachment, its marked-up form, its fan-out, its recorded outcome -
describes the block delivered on `email`.

> **Normative.**
> `channel` MAY be declared on a notify block at every place the block is authored. Omitted or
> empty, it is `email`. A generator MUST support `email`, and MUST deliver a block that declares
> `channel: email` exactly as it delivers the same block without the key. A `channel` value other
> than `email` MUST be rejected at parse time, in an error naming the call site and the value; the
> comparison is exact, so a value differing only in letter case MUST be rejected too.

## DSL index

| Construct | What it does |
| --- | --- |
| [`notify.channel`](#the-delivery-channel--channel) | the delivery channel of a notify block: `email`, the default and the only defined value - any other value is rejected at parse |
