# A link for a message that was not sent - `{shareUrl}` on a failed delivery

- **Status:** released in [1.20](../versions/1.20.md)
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9028
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/pull/9119
- **Amends:** [0184](0184-notify-share-url.md) (`{shareUrl}` in a notify body)

## The problem

[0184](0184-notify-share-url.md) creates the share link when the message is sent: after the
recipient is resolved and before the message goes out, because the URL has to be in it. It says what
happens when no link can be created - the message is not sent - but not what happens to a link that
WAS created for a message that then is not sent, because the mailbox is unreachable or an attachment
cannot be rendered. That link is live, nobody received its URL, and the URL can never be shown again.
A block that is retried creates another one on every attempt: a process step with `retry:` during a
mail outage leaves several live public links on each record that nobody holds, and nothing revokes
them when the step finally gives up.

## The proposed shape

No new key. The block of [0184](0184-notify-share-url.md), retried by its step:

```yaml
      - name: mail
        kind: serviceTask
        args:
          retry: { count: 3, every: PT5M }
          notify:
            to: Customer.email
            subject: "Invoice {number}"
            body: "Read it online: {shareUrl}"
            outcome: mailOutcome
          next: end
```

## Expected behaviour

- A link created for a message that is then not sent is revoked: whatever fails between the link's
  creation and the delivery - the delivery itself, or building the message (its body, an
  attachment) - the link stops answering, recorded as revoked by the application with the sending
  block named, as it was recorded as created.
- So every attempt of a block that is retried - a process step's `retry:`, an event delivered again -
  leaves at most one revoked link and no live one; the attempt whose message is sent leaves the only
  live link.
- A link whose message was delivered is kept, even when something fails after the delivery: its URL
  is in the recipient's hands.
- The failure itself is reported as before: `outcome:` records it, `onNotifyFailed` is announced,
  and a process step fails under its `retry:` / `onError:`.

## Edge rules

- A revoked link stays listed on the record with the links users created - the trace that a message
  was attempted and did not go out. It is never revived; the next attempt creates its own.
- One link per message: a message with `cc` or `bcc` recipients carries one link for all of them,
  and a failed send revokes that one.

## Prior art / workarounds

Before this, the links of a mail outage were revoked by hand from the record's link list, one at a
time - told apart from a delivered link only by when they were created. Reference implementation:
https://github.com/eclipse-dirigible/dirigible/pull/9119.

## Specification text

**Anchor:** Declarative glue > The notify block > Links back to the application > A share link in the
message: `{shareUrl}` - the section's Normative paragraph gains the sentences below after "A message
with nobody to send to MUST NOT create a link.", and its prose paragraph ends with the last sentence
below.

Normative sentences:

> When a link was created for a message that is then not sent - its delivery fails, or building the
> message after the link was created fails - the implementation MUST revoke that link, recording the
> application as revoking it with the sending block named. A link whose message was delivered MUST NOT
> be revoked for a failure after the delivery.

Prose sentence:

A message that is not sent leaves no live link behind: the link created for it is revoked, so a
retried block never accumulates links that nobody received.
