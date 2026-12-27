# A list's order ends with the primary key

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9890
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9924

## The problem

An entity without `orderBy:` is listed in no stated order, and an `orderBy:` over a property with equal
values leaves the order among those rows open. A database may answer such rows in another order on each
read; some move a row when it is edited.

An integration copies seven parties, three to a page. It reads `1, 2, 3`; somebody edits party 3; the
next page is `5, 6, 7`. Party 4 is on neither page, and nothing reports it.

## The proposed shape

No new key. The meaning of `orderBy:`, and of its absence, is completed.

## Expected behaviour

- A list of an entity without `orderBy:` is ordered by the primary key, ascending.
- A list of an entity with `orderBy:` is ordered by the declared terms and then by the primary key,
  ascending.
- The same holds for a filtered list, the lines of a master and a list scoped to its reader.

## Edge rules

- An `orderBy:` that names the primary key keeps its place and direction; the key is not added again.
- A sort the reader chooses is followed by the primary key too.
- The options of a picker over a target without `orderBy:` keep the order they have today.

## Prior art / workarounds

Declaring `orderBy: [id]` on every entity, or ending every `orderBy:` with the key by hand.

## Specification text

**Anchor:** Control order, the paragraphs on `orderBy:`.

1. After the paragraph that begins "A term is a field or a to-one relation of the entity":

Rows with equal values follow the primary key, ascending, and so does every row of an entity that
declares no `orderBy:`. A page therefore means the same rows whichever of them were edited, and a client
that reads a long list page by page gets every record once.

2. In the normative paragraph, the last sentence, "An entity without `orderBy:` MUST generate as it did
before.", is replaced by:

> The primary key, ascending, MUST be the last criterion of the order unless a term names it already,
> and MUST be the whole order of an entity without `orderBy:`; this holds for every paged read of the
> entity's rows, one sorted by the reader included.
