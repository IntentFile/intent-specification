# A cross-model `agree`, a transition's `when:` and a taken slot are refused in the reader's language, naming the field and never the expression

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9359
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9372
- **Amends:** [0061 - checks: agree](0061-checks-agree.md), [0100 - slots enforced](0100-slots-enforced.md)

## The problem

Three refusals of a generated application did not read like the others.

- An `agree` check also refuses a write of either related record that changes the agreed property
  while a row still relies on it. Where that record is owned by another model, the refusal carried
  the check's `message` exactly as authored: in the default language whatever the reader's, and
  without saying which field was refused, so a form could not mark it.
- A transition whose `when:` guard the record does not meet was refused with a sentence that
  quoted the guard's expression (`... requires Paid == 0`). The expression is the author's
  notation, not a sentence for the person who clicked the button.
- A start another row already holds was refused in the reader's language, but without saying that
  the start field is the refused one, unlike every other refusal of a value.

## The proposed shape

No new key. The examples of 0061, 0100 and the transitions section hold as they are.

## Expected behaviour

- The refusal of a write of a related record owned by another model is the same as the one for a
  related record of the declaring model: the check's `message`, in the language of the refused
  request (a translation of the declaring model applies), and it names the agreed property as the
  refused field.
- A transition refused by its `when:` guard says which action cannot be taken on which record, in
  the reader's language. The guard's expression is not part of the sentence.
- A start another row already holds is refused as a conflict naming the start field, in the
  reader's language.

## Edge rules

- An implementation MAY record the guard's expression where an operator reads it (a log). It MUST
  NOT show it to the person refused.
- The message of the `agree` check is still the one authored; only the language and the field it
  is reported with change.

## Prior art / workarounds

None in the model. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9372.

## Specification text

**Anchor:** Entities & fields > checks > kind: agree. In the normative block, the sentence "It MUST
also refuse a write of either related record that changes the agreed property while a row of the
declaring entity still references it, with the same message." is replaced as follows:

> It MUST also refuse a write of either related record that changes the agreed property while a row
> of the declaring entity still references it, with the same message in the language of the refused
> request, naming the agreed property as the refused field - whether that record belongs to the
> declaring model or to another one.

**Anchor:** Declarative glue > transitions - guarded status flips. After the normative block:

> **Normative.** A transition refused by its `when:` guard MUST be reported with a sentence that
> names the transition and the record, in the language of the refused request. The sentence MUST
> NOT contain the guard's expression.

**Anchor:** Presentation > view - calendar, range, slots > slots. After the paragraph on what the
window refuses:

> **Normative.** A write whose start another row already holds MUST be refused as a conflict (409
> where the surface is HTTP) in the language of the refused request, naming the start field as the
> refused one.

## DSL index

No new key; the DSL index is unchanged.
