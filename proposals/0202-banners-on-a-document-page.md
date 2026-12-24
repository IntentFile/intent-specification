# Banners on a document's page - shown while it is edited too

- **Status:** released in [1.21](../versions/1.21.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9205
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9217

## The problem

`banners:` are specified for "the entity's record page while it previews the record". An entity
whose `function` is `Document` has a page of its own shape - a header, its line items, its totals -
and that page is where the document is worked on: a new document stays open for editing after it is
first saved, its lines are added there, and its actions and its pending task are offered there. A
draft protocol with the banner "For an approved purchase invoice use Create Protocol on the invoice"
is exactly the record a user has open for editing, and under the present rule a generator may show
the banner only on the read-only view the user is not on. The rule also names "the form", which a
document's page does not have, and a generator that follows it to the letter renders no banner on a
document at all.

## The proposed shape

No new key. The existing declaration, on a document:

```yaml
- name: Protocol
  function: Document
  banners:
    - text: "For an approved purchase invoice use Create Protocol on the invoice."
      when: "status == DRAFT"
```

## Expected behaviour

- A document's page shows the banners that hold for the saved document, in preview and while it is
  edited, between the pending-task strip and the document.
- The conditions and the placeholders read the document as it was last read from the endpoint - not
  the unsaved edits. Saving the header, changing a line or running an action reads it again, and the
  banners with it.
- A document that is being created and is not saved yet shows none.
- A page that is not a document's shows its banners in preview only, as before.

## Edge rules

- Everything else about a banner - `variant`, `related`, the placeholders, the `action`, the
  authoring errors - is unchanged, on a document as elsewhere.

## Prior art / workarounds

Opening the document in preview to read what its state needs. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9217.

## Specification text

**Anchor:** *banners — the record page says what needs attention*: the first sentence of the
section's first Normative block is replaced by the two sentences below; the paragraph is added
before that block.

On the page of an entity whose [`function`](#function--the-presentation-role) is `Document` the
banners are shown while the document is edited as well as in preview: that page is where a document
is worked on, and where its actions are offered.

> **Normative.**
> A conforming generator MUST render each banner whose condition holds on the entity's record page
> while it previews the record - and, on the page of an entity whose `function` is `Document`, also
> while it edits the saved record - as an alert of the banner's `variant` placed between the
> pending-task strip and the form or document. While a record is edited, the banners MUST be
> evaluated against the record as it was last read from the endpoint, not against unsaved edits,
> and MUST be evaluated again whenever the page reads the record again; a record that is not saved
> yet shows none.

## DSL index

No new row; the `banners` row is unchanged.
