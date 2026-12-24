# A share link that follows its document to the re-published copy - `serves:` under `share:`

- **Status:** released in [1.25](../versions/1.25/README.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9566
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9681
- **Depends on:** [0144](0144-share-link.md) (`share:` on an entity)

## The problem

`share:` ([0144](0144-share-link.md)) fixes the file a link serves when the link is created: the
record's newest stored copy at that moment. That is right for an invoice - what was issued is what the
link serves. It is wrong for a document that is revised in place and published again under the same
number: a knowledge-base article, a published procedure, a price list, terms of service. The
re-publish stores the next copy, but every link handed out before keeps serving the superseded one, and
the only way to reach its readers is to revoke the link and send a new address - which defeats a
permanent link.

## The proposed shape

```yaml
entities:
  - name: KnowledgeArticle
    function: Document
    share:
      when: "status != DRAFT"
      copy: KnowledgeArticleCopy
      serves: latest        # optional - created (the default) or latest
      roles: [SupportAgent]
```

## Expected behaviour

- `serves: created`, or no `serves`, keeps the behaviour of [0144](0144-share-link.md): a link serves
  the copy that was the record's newest when the link was created, for as long as it lives.
- `serves: latest`: on every open, a link serves the record's newest stored copy at that moment, so a
  re-publish that stores the next copy reaches every link already handed out - also one created before
  the entity declared `serves: latest`.
- Only a stored copy of the link's own record is ever served, never the live record: a revision that
  is not published yet has no stored copy, and the link keeps serving the last one.
- A record outside its `when` state, or deleted, answers the same not-found as under
  [0144](0144-share-link.md), newest copy or not, and the link stops answering for good. A record in
  its `when` state with no stored copy answers not-found, and the link answers again once a copy is
  stored.
- Revoking still ends a link; its life is still the one it was created with.

## Edge rules

- `serves`, when present, is `created` or `latest`; any other value is an authoring error.
- `serves` changes which stored copy of the record a link serves, never whether it may answer: the
  `when` of `share:`, the revocation and the expiry still decide that.
- A copy is whatever the model stores as one: an application that wants a link to serve published text
  only stores a copy when it publishes.

## Prior art / workarounds

Revoking every link on a re-publish and sending the readers a new address. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9681.

## Specification text

**Anchor:** Entities & fields > share — an issued document through a link
([0144](0144-share-link.md)): the example gains the `serves` line after `copy`, the key table a row
after `copy`, the *Which copy* paragraph below follows the table, and the Normative block's *Opening a
link* paragraph is replaced by the one below. The *Declaration* paragraph gains the sentence
"`serves`, when present, MUST be `created` or `latest`; omitted, it is `created`."

Example line, after `copy:` in the section's example:

```yaml
    serves: created               # optional - created (the default) or latest
```

Table row:

| `serves` | optional - which stored copy a link serves: `created`, the default, the copy that was the newest when the link was created; `latest`, the record's newest stored copy whenever the link is opened - see *Which copy* below |

Paragraph after the table:

**Which copy.** An invoice is issued once, and its link serves what was issued. A knowledge-base
article, a procedure or a price list is revised and published again under the same number, and its
readers hold a link they expect to read the current text through. `serves: latest` makes a link follow
its record: each open serves the newest copy the record has stored, so a re-publish reaches every link
already handed out. The link still serves a stored copy only, never the live record, so a revision in
progress is not readable until its copy is stored.

> **Normative.** *Opening a link.* A link is opened at an unauthenticated URL carrying the token.
> The file a link serves MUST be an immutable stored copy of the link's own record. Under
> `serves: created`, or without `serves`, it MUST be fixed when the link is created - the record's
> newest `copy` entry at that moment; a copy minted later is served only through a new link. Under
> `serves: latest` it MUST be the record's newest stored `copy` entry at the moment of each open, read
> only after the record was found in its `when` state; a record without one MUST receive the
> not-found answer. The answer MUST be that file and nothing else - never the live record, a new
> render, another record's file or a listing. A PDF SHOULD be displayed inline, and a stored file of
> any other type SHOULD be sent as a download. A token MUST resolve only within the tenant its link
> was created in. A token that is unknown, expired, revoked, presented in another tenant, or whose
> file no longer exists MUST receive one and the same not-found answer, indistinguishable between
> those cases. Opening a link MUST NOT read or create an authenticated session and MUST NOT change
> any record, process or task. The answer SHOULD forbid caching and indexing and SHOULD withhold the
> referrer.

## DSL index

| Construct | What it does |
| --- | --- |
| [`share.serves`](#share--an-issued-document-through-a-link) | which stored copy a share link serves - the one it was created with (`created`, the default) or the record's newest on every open (`latest`) |
