# A prompt's answer is held to its field's rules

- **Status:** released in [1.20](../versions/1.20.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/8978, https://github.com/eclipse-dirigible/dirigible/issues/9009
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9118

## The problem

A `prompt:` answer is typed into a dialog, but the endpoint behind the dialog takes it from any caller.
The text says what a missing required answer is refused with, and nothing about an answer that is
there but wrong.

- A `generates` prompt writes its answers onto a target created "through the target's ordinary write
  layer", so the target's validations apply - but an answer that is not of its field's type (`"abc"`
  for an amount, `true`, an object, a list) is not a value the write layer ever sees. An
  implementation that converts it without a guard answers a server error, not the input's refusal.
- A transition prompt (proposal 0182) writes its answers in the same write as the status, a write
  `immutableWhen` does not refuse - and the text does not say which rules it is held to. An
  implementation that applies none stores a reason longer than its `length`, a due date that is no
  date, and a to-one that names no record:

```yaml
transitions:
  - name: VoidSalesInvoice
    forEntity: SalesInvoice
    from: [ISSUED, SENT]
    setStatus: VOIDED
    prompt:
      - { field: voidReason, required: true }   # length: 500
      - { field: ReplacedBy }                   # a to-one - answered with an id no invoice has
```

The voided invoice is locked from then on, so a `ReplacedBy` pointing at nothing can never be
corrected through the application.

The refusal of a to-one that names no record is also the one refusal of a value the generated
application makes on its own that is not a catalog entry naming its field.

## The proposed shape

No new key.

## Expected behaviour

- **An answer is read as its field's type.** One that is not of it - text that is no number for a
  number, a fraction for a whole number or a to-one's key, a value that is no date for a date, an
  object or a list for any field - refuses the request naming that input, and nothing is written. This
  holds for a `generates` prompt and a transition prompt alike.
- **A transition's answers are held to the rules of the record they are written onto**, as an update
  of the record holds the values it writes: a value longer than its `length`, off its `pattern` or
  its format, the record's checks that are not gated on a status, and the to-one rule - an answer
  names a record that exists. A refused answer is a validation error naming the field; the status
  does not move and no number is drawn.
- **The to-one refusal is a catalog entry like the other field refusals**, naming the relation by its
  label and the id, and carrying the relation as its field - for every create and update, not only a
  prompt's.

## Edge rules

- `immutableWhen` still does not refuse a transition's answers (proposal 0182): it is a rule about
  user edits, and these rules are about the values.
- Only the references the answers change are asked, as for an update; a to-one the move does not
  answer keeps whatever it holds.
- An answer left empty is not read: a required one is refused as missing, an optional one keeps the
  stored value (proposal 0182).
- A value written in the form the field normalises to (`normalize:`) is held to the rules, and
  written, as normalised.

## Prior art / workarounds

None inside the file: a `requiredWhen` or `compare` gated on the target status can restate a
`length` or a range, but not a type, and not that a to-one names a record that exists.

## Specification text

**Anchor:** three places.

1. Declarative glue > transitions > `prompt — the transition asks for input`, appended to the
   normative block:

> An answer MUST be held to the rules of the field it is written to, as an update of the record is: an
> answer that is not of the field's type, is longer than its `length`, is off its `pattern` or its
> format, or names a to-one target with no row behind it MUST be refused with a validation error
> naming that field, and the record's checks that are not gated on a status MUST hold for the record
> carrying the answers - all before anything is written. Only the references the answers change are
> asked. `immutableWhen` does not refuse the answers.

2. Declarative glue > generates > `Prompted input — prompt:`, after the bullet "The create goes
   through the target's ordinary write layer":

> **Normative.** A prompt answer that is not of its field's type - text that is no number for a
> number field, a fraction for a whole number or a to-one's key, a value that is no ISO date for a
> date, an object or a list for any field - MUST be refused with a validation error naming that
> input, before anything is written.

3. Entities > relations, appended to the normative block "A to-one names a record that exists":

> The refusal is a catalog entry, `checks.fieldReferenceMissing`, naming the relation by its label
> and the id, and carries the relation as its field; a conforming generator MUST seed it into the
> default-language catalog with the other refusals it makes on its own.

And in Entities > checks, the list of "the refusals it makes on its own" a conforming generator
seeds gains "a to-one naming a record that does not exist".

## DSL index

No new row. The `transitions[].prompt` row reads: the transition asks for the record's own fields
before the move and writes the answers with the status; a required one left out, or one its field's
rules refuse, refuses the move.
