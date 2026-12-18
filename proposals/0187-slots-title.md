# What a booked slot reads as - `title:` on a `slots:` descriptor

- **Status:** released in [1.20](../versions/1.20.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/8936
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/8939

## The problem

A slot picker shows the booked slots of the days in view, but nothing in the `slots:` descriptor
says what a booked slot is called. A generator can only label it by the record's identity -
"Appointment #11" - so a receptionist looking at the week cannot tell whose appointment a slot is
without opening it, which is the one thing the overview is for. A calendar already has the answer:
`calendar: { title: ... }` names the field or relation an event reads as. The slots descriptor has
no equivalent.

## The proposed shape

```yaml
- name: Appointment
  view: slots
  slots:
    start: at
    title: customer          # a field, or a to-one relation (the referenced record's label)
  fields:
    - { name: id, type: integer, primaryKey: true, generated: true }
    - { name: at, type: timestamp, required: true }
  relations:
    - { name: customer, kind: manyToOne, to: Customer, required: true }
```

## Expected behaviour

- A booked slot reads as the booking's `title`: a field's value, or - for a to-one relation - the
  label the referenced record shows in a picker, not its key.
- A booking whose title is empty, or whose label cannot be read, reads as the entity and the
  record's identity, as before.
- Without `title:`, when the entity has exactly one required to-one relation other than the
  `resource`, that relation is the title (an appointment's customer). With none, or more than one,
  there is no default.
- Opening a booked slot, and which booking a shared slot shows, do not change.

## Edge rules

- `title` names a declared field or a to-one relation of the entity, matched as `calendar.title`
  is; anything else is an authoring error.
- `title` changes only what the picker shows; it is not part of the window or the booking check.

## Prior art / workarounds

`calendar.title` on the calendar view. Without the key, a module could only rename the entity.
Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/8939.

## Specification text

**Anchor:** Views > view — calendar, range, slots > slots — the booking window, and what the
server enforces: the `title:` line joins the descriptor example after `resource:`, and the
paragraph and Normative sentence below follow the section's Normative block, before *A view adds a
page*.

In the descriptor example:

```yaml
    resource: Employee              # optional: a to-one relation a slot is booked per
    title: customer                 # optional: what a booked slot reads as
```

A booked slot reads as its booking's `title`, as an event on a calendar reads as its
`calendar.title`: a field's value, or for a to-one relation the label of the record it refers to.
Where the title is empty or its label cannot be read, the slot reads as the entity and the record's
identity. Without `title:`, the entity's one required to-one relation other than `resource` is the
title; with none or several there is none.

> **Normative.**
> `slots.title`, when present, MUST name a declared field or a to-one relation of the entity, and
> a violation MUST be reported as an authoring error. A conforming generator MUST label a booked
> slot with the booking's title - for a to-one relation the referenced record's display label, never
> its key - and MUST fall back to a label naming the entity and the record's identity when the
> title is empty or cannot be resolved. When `title` is absent and the entity declares exactly one
> required to-one relation other than `resource`, a generator MUST use that relation as the title.
> `title` MUST NOT change which writes the window or the booking check refuse.

## DSL index

| Construct | What it does |
| --- | --- |
| [`slots.title`](#slots--the-booking-window-and-what-the-server-enforces) | what a booked slot on the slot picker reads as - a field's value or a to-one's label, like `calendar.title`; defaults to the one required to-one besides `resource` |
