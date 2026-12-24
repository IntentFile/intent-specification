# A check keeps its translation and its warning code when the checks around it change

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9492
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9513

## The problem

A check's message is translated, and a warning confirmed by its code, under a name the generator
gives the check. Without an `id:` that name was the check's position among its entity's checks. A
check inserted, removed or moved changed the name of every check after it: a translation followed
the position, not the check, so a reader was refused for one field with the sentence written for
another, and a client confirming a known warning stopped confirming it. 1.19 asks for "a stable
code" but does not say what keeps it stable.

## The proposed shape

No new key. `id:` on a check keeps its meaning.

## Expected behaviour

- A check without an `id:` is named by what it is about - its kind and the field, relations or
  entity it names, as far as these single it out among the entity's checks.
- Adding, removing or reordering an entity's checks does not change the name of a check named that
  way, nor of one with an `id:`.
- Only a check that names nothing (a condition alone, an item count) or that is about the same
  thing as another check of the entity is named by its position; an `id:` makes such a check
  stable too.

## Edge rules

- An `id:` always wins, and a name an `id:` takes is not given to another check.
- An implementation that changes how it names checks SHOULD carry the translations written under
  the old names over to the new ones where it can tell which check they belong to, and report the
  ones it cannot.

## Prior art / workarounds

An `id:` on every translated check. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9513.

## Specification text

**Anchor:** Entities & fields > checks - declarative validations, after the normative block on a
check's `message`:

> **Normative.** A check's message MUST be translatable under a name that stays with the check when
> the entity's other checks are added, removed or reordered: its `id:` where it declares one, else a
> name derived from what it is about - its kind and the field, relations or entity it names -
> wherever that singles it out among the entity's checks. Only a check that names nothing, or that
> is about the same thing as another check of the entity, MAY be named by its position.

**Anchor:** Warn and confirm - `severity: warn`, `duplicate`, `itemsCompare`, in the normative
block, after "with the full list — a stable code and the authored message each":

> The code MUST be derived from the check's name as above, so it stays the same when the entity's
> other checks are added, removed or reordered.

## DSL index

No new key; the DSL index is unchanged.
