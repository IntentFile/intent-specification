# A message's values are read in the language it is delivered in

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9663
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9699

## The problem

[0174](0174-notify-texts-in-the-delivery-language.md) made a message's texts follow the language it
is delivered in, and left one thing open on purpose: "the translatable values a `{placeholder}`
interpolates are read as before". As before means in the language of whoever's work sends the message
- the user who moves the record, the writer whose change raised the event, the user a process step
acts for - or in none at all for a schedule.

So an employee working in English confirms the shipment of a Bulgarian customer's order, and the
customer reads a Bulgarian sentence with English values in it: "Поръчката ви е със статус
**Shipped** и ще бъде доставена в **Bulgaria**." The file already says the customer reads Bulgarian
(`languageFrom: Customer.language`); the texts obey it, the values do not. Without `languageFrom:` the
mismatch is the same: a sentence in the default language with the writer's values in it.

It is not only a relation's name (`{status.name}`, `{country.name}`). A field of the record itself
(`{name}`, `{description}` of a multilingual entity) is a value too, and a ladder level's wording
(`{escalation.wording}`) is the most visible case: a dunning mail whose whole body is that wording.

## The proposed shape

No new key. The language a block already declares - `language:` / `languageFrom:`, or the default
language - is the language of everything the message carries.

```yaml
transitions:
  - name: Ship
    forEntity: SalesOrder
    from: [CONFIRMED]
    setStatus: SHIPPED
    notify:
      to: Customer.email
      subject: "Order {number} shipped"
      body: "Your order is {Status.name} and goes to {Country.name}."
      languageFrom: Customer.language     # the texts AND the values: "... Изпратена ... България."
```

## Expected behaviour

- Every value a message interpolates is read in the language it is delivered in: the record's own
  fields, its relations' fields, a fan-out anchor's fields (`{record.<field>}`) and an escalation
  level's fields (`{escalation.<field>}`). A value with no translation in that language reads its
  default-language value, as on any page.
- The attachment's data is read in that language as well - its document or report - as
  [0029](0029-render-language-governs-its-data.md) already requires of every render, for every call
  site, a schedule included.
- The language of the person, event or step whose work sends the message plays no part, for the
  values as for the texts.
- What the message is about is decided before: who to mail, and a schedule's own work (what it
  selects, the record it generates), read as they were. A language code is not translated, so the
  language is known before any value is read in it.

## Edge rules

- A message about a record deleted between the event and the delivery is still sent, with the values
  the event carried.
- A fan-out decides the language per row; with `attach: recordPrint` the anchor's document decides
  it once, and every row's message - its texts and its values - is delivered in that language.

## Notes

This settles the question 0174 left open, in the direction 0174 already took for the texts: the
message is the recipient's.

## Prior art / workarounds

Before this, an author who wanted a translated value in a message had to leave it out of the text,
or write the mail by hand in custom code that bound the recipient's language itself. Reference
implementation: https://github.com/eclipse-dirigible/dirigible/issues/9663 and, for the schedule's
attachment, https://github.com/eclipse-dirigible/dirigible/issues/9662.

## Specification text

**Anchor:** Declarative glue > The notify block — and `attach: print`, the paragraph 0174 added
("A message is written in the language it is delivered in. ..."). Append after it, and replace, under
*A render reads in its own language*, the sentence "Whether the translatable values they interpolate
follow it is not settled here." with: "The translatable values they interpolate follow it too - see
[the notify block](#the-notify-block--and-attach-print-sending-the-document-itself)."

The values a message interpolates are read in the language it is delivered in, as its texts are: the
record's own fields, its relations', a fan-out anchor's and an escalation level's. A value without a
translation in that language reads its default-language value. Who to mail and a schedule's own work
are decided before and read as they were; a message about a record deleted since its event is still
sent, with the event's values. With `attach: recordPrint` every row's message is delivered in the
language of the anchor's document.

> **Normative.**
> A conforming generator MUST read every translatable value a message interpolates - of the record
> the message is about, its relations, a fan-out's anchor and an escalation level - and the data of
> its attachment in the language the message is delivered in, never in the language of the person,
> event or step whose action sends it. A message about a record that no longer exists when it is
> delivered MUST still be sent, with the values the triggering event carried.

## DSL index

| Construct | What it does |
| --- | --- |
| [`notify`](#the-notify-block--and-attach-print-sending-the-document-itself) | `language` / `languageFrom` - the language of the whole message: its texts, the values in them and its attachment |
