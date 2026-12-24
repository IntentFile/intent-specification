# A source that derives no posting item is not posted

- **Status:** released in [1.22](../versions/1.22.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9071
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9238
- **Amends:** [0032 - an amended source rewrites its posting](0032-amended-source-rewrites-its-posting.md), [0075 - an `onCreate` posting follows its source](0075-on-create-posting-follows-its-source.md), [0113 - the post is the live one](0113-posting-live-entry-after-reject-or-reverse.md)

## The problem

A posting's item rows may each carry a `when`. Nothing says what a posting does for a source no row
qualifies for, and the derive-and-compare rule reads "no post: create it" - so the created document
is written with a header and no lines.

A fixed asset is depreciated on two plans, an accounting one and a tax one. Once the accounting plan
is used up the monthly depreciation document carries an accounting amount of 0.00 and a tax amount;
only the accounting amount is posted:

```yaml
postings:
  - name: depreciationPosting
    event: { onCreate: Depreciation, model: fixed-assets, when: "ReversedEntries == 0" }
    creates: JournalEntry
    backReference: Depreciation
    items:
      - { Account: ExpenseAccount,     debit: "Amount",  when: "Amount != 0" }
      - { Account: AccumulatedAccount, credit: "Amount", when: "Amount != 0" }
```

Every such month drafts an empty journal entry: a number drawn from the journal's series, a posting
task in the accountant's inbox, nothing to post. Rejecting it - the natural reaction - marks the
source cancelled wherever the journal's state is rolled up onto it. The event's own `when` cannot
exclude the case: it is one equality term.

## The proposed shape

No new key. It is the behaviour `postings` already declares, for a source whose derived item set is
empty.

## Expected behaviour

- A source that qualifies for no item row and has no live created document is not posted: no
  created document, so no number is drawn from its series, no audit-trail record is written for it,
  and no process starts on it.
- The decision is made before the created document is written. A document written and taken back
  is not the same thing: the number it drew and the trail of its create remain.
- A source that has a live created document is compared and rewritten as before
  ([0032](0032-amended-source-rewrites-its-posting.md)): a draft whose source is amended down to no
  item loses its lines and keeps its header, and a document that has left its create status is
  reported and left alone.
- A source that was not posted is posted when it becomes due. For an `onCreate` posting the source's
  update is that occasion: an update of a source with no live created document creates one from the
  current figures.

## Edge rules

- Only a posting whose every item row is guarded can derive an empty set; a posting with an
  unguarded row always posts.
- A reversal bound to the source's delete mirrors the original's stored lines; an original that
  stores none is not reversed by an empty document.
- An update still creates nothing where the posting is not due: the event's `when` fails, the
  determination rule is missing, or the item set is still empty.
- A create and an update committed in one unit of work still produce one created document.
- `posts` is unaffected: it writes rows, not a header with lines.

## Prior art / workarounds

A second event `when` term is not available. The empty draft is rejected by hand, month after month,
with the side effect on the source described above. Reference implementation: https://github.com/eclipse-dirigible/dirigible/pull/9238.

## Specification text

**Anchor:** Declarative glue > postings - source document to ledger > An amended source rewrites its
posting. Three changes. (1) The paragraph and Normative block below follow the first Normative block
of the section (the one that begins "On every occurrence of a posting's moment"). (2) In the
Normative block on `onCreate` postings, "MUST NOT create a post from an update where none exists,
and MUST treat a create and an update committed in one unit of work as one occurrence" reads "MUST
create the post from an update where the source has no live created document and derives at least
one item, and MUST treat a create and an update committed in one unit of work as one occurrence:
they produce one created document". (3) The paragraph that begins "This qualifies the two rules
above" reads as given below.

Paragraph and Normative block, after the first Normative block:

A posting whose every item row is guarded can meet a source that qualifies for none of them - a
depreciation whose amount is 0.00, an invoice with nothing taxable. Such a source has nothing to
post, and a created document of no lines is not a post: it is a draft somebody has to reject. So
"no post: create it" holds only where there is something to write. The source is left unposted, and
it is posted on the occasion that next makes it due.

> **Normative.** Where the derived item set is empty and the `backReference` finds no live created
> document, a conforming generator MUST NOT create one. It MUST decide so before the created
> document is written: no number is drawn from a series the created document declares, no
> audit-trail record is written and no process is started for it. Where a live created document
> exists the rule above applies unchanged - it is rewritten to the derived set, empty included,
> while it still holds its create status, and reported once it has left it. A reversal that mirrors
> an original's stored lines MUST NOT create a reversal of an original that stores none.

Replacement for the paragraph that begins "This qualifies the two rules above":

This qualifies the rule that a created document which has left its create status is reported and
left alone: a source whose every created document is retired has none that represents it, and its
next occurrence - an `onCreate` posting's source update included - creates one. A source with no
created document at all is in the same position: it was not due when it was created, and its update
posts it once it is.

## DSL index

No new row. The `postings` row gains "a source that derives no item is not posted":

| Construct | What it does |
| --- | --- |
| [`postings`](#postings--source-document-to-ledger) | declarative source-document to balanced-document posting (an amended source rewrites the post it already made; a source that derives no item is not posted); item `when` row guards: string, ordering and ANDed terms |
