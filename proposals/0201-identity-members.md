# One record per member of the tenant - `members:` on the identity entity

- **Status:** released in [1.21](../versions/1.21.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9180
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9181

## The problem

The personal surfaces, the `owner:` Mine filter and a personal task assignee all resolve the
signed-in person through the record of an entity that declares `identity:`. Nothing in the format
makes that record. A tenant's members are known to the runtime: they are invited, they sign in, they
are removed, they ask to be forgotten. None of those facts reach the model, so every member signs in
to empty personal pages until someone with access types a record by hand whose identity field
equals the member's login, and nothing tells anybody to. Erasing a person leaves their name and
contact data on that record, because the model cannot take part in the erasure.

## The proposed shape

```yaml
entities:
  - name: Employee
    identity: username
    fields:
      - { name: id,       type: integer, primaryKey: true, generated: true }
      - { name: username, type: string, unique: true }
      - { name: name,     type: string, required: true }
      - { name: email,    type: string }
      - { name: active,   type: boolean, defaultValue: true }
    members:
      create: [signIn, snapshot]
      set:
        email: "{email}"
        name: "{name|email}"
      removed: { set: { active: false } }
      forget:  { set: { username: "{erased}", name: "{erased}", email: null } }
```

## Expected behaviour

- `create:` names the signals that make a member's record: `signIn`, a member signing in to the
  tenant; `snapshot`, the tenant's member list reporting the member as present. On either named
  signal, when no record's identity field equals the member's identity, a record is made with the
  identity field set to it and the `set:` values; the entity's defaults and checks apply as on any
  create.
- A record that exists - one made by an earlier signal or typed by a person - is **adopted**:
  nothing of it is written by `create`.
- `removed:` writes its `set:` values on the record of a member the member list reports removed.
  The record is never deleted.
- `forget:` writes its `set:` values on the record of a person being erased, as part of the erasure.
  The row stays, so documents that reference it stay intact.
- A value is a literal of the field's type, `null`, a member fact in braces - `{email}`, `{name}`,
  or `{name|email}` for the first fact with a value - or `{erased}`.

## Edge rules

- `members:` requires `identity:` on the same entity. With `create:` the identity field must be
  `unique: true`: two first sign-ins of the same member at once make one record, the insert that
  loses on the unique key adopting the one that won.
- The identity is the member's login identity normalised as `identity:` stores it, trimmed and
  lower-cased.
- `set:` (for a new record) is only meaningful with a non-empty `create:`. `removed:` and `forget:`
  must each name at least one field and write only the fields they name.
- A `set:` names writable scalar fields of the entity: not the primary key, not a relation (a new
  record takes a relation's `init:`), and not the identity field outside `forget:`.
- A member fact is read only by `create`, into a text field. `{name}` is known only on a sign-in, so
  `{name|email}` is the usual way to fill a required name.
- `{erased}` is written only by `forget:`, on a text field, and is a value unique to the record so
  that a unique field stays unique. `forget:` must write the identity field, so that a later
  sign-in of the same login does not adopt the erased record.
- `null` is refused on a required field.
- Where the runtime does not manage the tenant's members, nothing is made, written or erased: an
  instance with plain logins behaves as without the key.

## Prior art / workarounds

A hand-written listener next to the generated code of every application, or records typed by an
administrator for each new member. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9181.

## Specification text

**Anchor:** Scoped surfaces & roles > Personal and partner surfaces: a new subsection *members — one
record per member of the tenant* follows *owner — a Mine filter on the regular list*, before the
paragraph on `assignee: personal`.

#### members — one record per member of the tenant

The entity that declares `identity` MAY declare `members:`, so that the record a member's personal
surfaces resolve to exists without anyone typing it, and an erased person's data leaves it:

```yaml
- name: Employee
  identity: username
  members:
    create: [signIn, snapshot]            # the signals that make a record
    set: { email: "{email}", name: "{name|email}" }
    removed: { set: { active: false } }   # never a delete
    forget:  { set: { username: "{erased}", name: "{erased}", email: null } }
```

`create` makes a member's record on a sign-in, on the member list reporting them, or on both; a
record with the member's identity is adopted and never overwritten. `removed` writes on the record
of a member the member list reports removed, and `forget` blanks the record of a person being
erased; neither deletes it. A value is a literal, `null`, a member fact (`{email}`, `{name}`,
`{name|email}`) or `{erased}`.

> **Normative.**
> `members` MUST be accepted only on an entity that declares `identity`; `create` MUST list only
> `signIn` and `snapshot`, each at most once, and when it lists any the identity field MUST be
> `unique: true`. A `set` MUST name only writable scalar fields of the entity, never its primary key
> or a relation, and never the identity field except in `forget`, which MUST write it. A member fact
> MUST be read only by `create` and only into a text field; `{erased}` MUST be written only by
> `forget` and only on a text field; `null` MUST NOT be written to a required field; a literal MUST
> be of the field's type; `removed` and `forget` MUST each name at least one field. A violation MUST
> be reported as an authoring error. On a signal `create` lists, a conforming runtime MUST make a
> record whose identity field is the member's identity, normalised as `identity` is matched, with the
> `set` values and the entity's defaults and checks applied as on a create, unless a record with that
> identity exists, which MUST then be left unwritten; it MUST NOT leave two records for one member,
> including when two signals of the same member are handled at once. `removed` and `forget` MUST
> write only the fields they name and MUST NOT delete the record. `forget` MUST complete before the
> erasure reports success, and its failure MUST fail the erasure. A failure to make or write a record
> on `signIn` or `snapshot` MUST NOT fail the sign-in or the member-list update. A runtime that does
> not manage the tenant's members MUST NOT act on the key, and an entity without `members` MUST
> generate byte-identical output. A diagnostic MUST NOT carry the member's personal data.

## DSL index

| Construct | What it does |
| --- | --- |
| [`entities[].members`](#members--one-record-per-member-of-the-tenant) | keeps one record of the identity entity per member of the tenant - made on sign-in and/or when the member list reports them, adopted when it exists, written (never deleted) when the member is removed, and blanked when the person is erased |
