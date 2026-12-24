# Where generated keys start - `generated: { from }` on a primary key

- **Status:** released in [1.24](../versions/1.24/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9275
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9281

## The problem

Reference data is often keyed by a stable code from outside the application: a municipality by its
country's numeric code and its national code (`ISO-numeric x 10^9 + national code`), a bank by its
national identifier. Seeding such rows with those keys keeps every reference to them stable across
installations and releases.

A seed writes its own keys, and the counter that generates keys for the records users create is then
moved past the highest seeded key. The next record a user creates gets that key plus one - inside the
seeded range. A municipality added to the seed in a later release can carry exactly that key: the
seed then skips its row, or a user's record reads as someone else's town. Nothing in the format can
say "the keys this application generates start here".

## The proposed shape

```yaml
entities:
  - name: Municipality
    fields:
      - { name: id,   type: long,   primaryKey: true, generated: { from: 1000000000000 } }
      - { name: name, type: string, required: true }
seeds:
  - name: municipalities
    entity: Municipality
    rows:
      - { id: 100068134, name: Sofia }
      - { id: 100056784, name: Plovdiv }
```

## Expected behaviour

- The first record created gets the key `1000000000000`, the next one `1000000000001`, and so on.
- A seed import never moves the key counter below the floor: after the seed above is imported - or
  imported again with more rows, all below the floor - the next record created still gets a key at or
  above `1000000000000`, and never one a record already holds.
- A floor added to an entity whose table already exists applies from the next application of the
  file: the next record created gets the floor, or the next free key above it.
- `generated: true` keeps its meaning: generated keys start where the platform starts them.

## Edge rules

- `generated` is `true`, or a mapping whose only key is `from`.
- `from` is a positive whole number. It is refused on a field that is not the primary key, and above
  2147483647 on an `integer` / `int` key - such a floor needs `type: long`.
- The floor is a lower bound for GENERATED keys only. A seed row, or anything else that writes the key
  itself, may use any key, below the floor or above it.

## Prior art / workarounds

The seed's keys renumbered into a range after the generated ones (losing the outside code as the key),
or the key counter moved by hand after every seed import. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9281.

## Specification text

**Anchor:** Entities & fields > fields - the `generated` row of the field-key table changes as below,
and a new subsection *generated: { from } — where generated keys start* follows the table's closing
paragraph (the one on trimmed text), before *normalize — the stored form*.

The `generated` row:

| `generated` | auto-increment (integer PKs only); `{ from: N }` sets the first generated value, the floor a seed import never moves the counter below (see [generated: { from }](#generated--from---where-generated-keys-start)) |

#### generated: { from } — where generated keys start

A primary key whose seed rows take their keys from an outside code range - a municipality keyed by
`ISO-numeric x 10^9 + national code` - declares where the keys the application generates start, so
a record a user creates never takes a key the seed may still need.

```yaml
fields:
  - { name: id, type: long, primaryKey: true, generated: { from: 1000000000000 } }
```

The first record created gets the floor. Importing a seed whose keys lie below it, once or again with
more rows, leaves the next generated key at or above the floor; the seed's own rows keep their keys.

> **Normative.**
> `generated` MUST be `true` or a mapping whose only key is `from`. `from` MUST be a positive whole
> number, MUST be declared only on the primary key, and MUST NOT exceed 2147483647 on an `integer` /
> `int` key. The first key a conforming generator's application generates for the entity MUST be
> `from`, and no generated key may be below it. Writing rows with explicit keys - a seed import -
> MUST leave the next generated key at the larger of `from` and one above the highest key stored. A
> floor added to an entity whose storage already exists MUST apply from the next application of the
> file, under the same rule.

## DSL index

| Construct | What it does |
| --- | --- |
| [`fields[].generated.from`](#generated--from---where-generated-keys-start) | the first value a generated primary key takes, and the floor a seed import never moves the key counter below, so generated keys stay out of a seeded key range |
