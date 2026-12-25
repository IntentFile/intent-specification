# The general ledger opens with the register - `correspondence:` on a `kind: balance` report over a `union:`

- **Status:** draft
- **Issue:** https://github.com/eclipse-dirigible/dirigible/issues/9567
- **Implementation:** pending
- **Builds on:** the opening-balance register under a union (`kind: balance`), proposal 0265 (`correspondence:` over a union under `kind: ledger`)

## The problem

A trial balance can read the posted lines and an opening-balance register through a `union:`, and since
proposal 0265 an account card over the same union lists each line's counter-accounts. The general ledger - the
trial balance split by counter-account, `kind: balance` with `correspondence:` - is still refused over a union.
Kept on the posted lines alone, its opening columns miss the register, so it does not agree with the trial
balance beside it.

## The proposed shape

```yaml
reports:
  - name: GeneralLedger
    kind: balance
    union:
      - { source: JournalEntryItem, date: JournalEntry.date, debit: debit, credit: credit,
          columns: { account: Account } }
      - { source: OpeningBalance, date: "startOfYear(year)", opening: true, debit: debit, credit: credit,
          columns: { account: Account } }
    dimensions: [account.number]
    correspondence: account.number
```

## Expected behaviour

- The posted lines are allocated over the counter side of their own entry, as over one source. The entry of a
  line is the first hop of its member's `date:`.
- A row of a member without an entry - the register - faced no account. Its amounts are in the row with an empty
  counter-account, whole, which is where a line whose entry has nothing on the counter side already is.
- The window is the balance report's over the same union: a register row marked `opening: true` and dated the
  From date is in the opening columns.
- Each account's rows add up to the balance report over the same union without `correspondence:`. An account
  only the register knows is listed, with an empty counter-account.
- With a register row of 1000 debit on account 411 and one entry, 411 debit 300 against 702 credit 200 and 4532
  credit 100, a window from 1 January gives:

| Account | Counter-account | Opening debit | Debit | Closing debit |
| --- | --- | --- | --- | --- |
| 411 | (empty) | 1000 | 0 | 1000 |
| 411 | 702 | 0 | 200 | 200 |
| 411 | 4532 | 0 | 100 | 100 |

## Edge rules

- Exactly ONE member, owned by the same model, has a `date:` that is a path over a to-one relation of it, and every member has a primary
  key - the rules of an account card over a union.
- The path of `correspondence:` reads the union's columns, so the account is passed through by every member.
- The counter side is read from the member's rows as the union selects them, after the member's own `filter`. The
  report's `filter` chooses the lines and hides no counter side.
- `cashAccounts` stays refused over every union, and `correspondence:` on a `kind: statement` report.
- A report that declares no `correspondence:`, or reads one `source:`, is unchanged.

## Alternatives

A counter-account column that says "opening balance" for the register's rows. It would tell a register row from a
one-sided entry, but it is a value no account has, and the register's rows are already empty on an account card.

## Prior art / workarounds

The general ledger stays on one source, without the opening register, and disagrees with the trial balance in its
opening columns.

## Specification text

**Anchor:** Presentation > reports > balance reports > An opening-balance register: after the paragraph on
`correspondence:` on an account card. In the same section, "`correspondence:` and `cashAccounts:` are not
combinable with a union, except `correspondence:` on an account card" becomes "`cashAccounts:` is not combinable
with a union", and the two sentences refusing `correspondence` over a union are removed.

A `kind: balance` report over a union may declare `correspondence:` too: the general ledger over the lines and the
register. Each posted line is split over the counter side of its entry, and a row without an entry - the
register's - is in the row with an empty counter-account.

> **Normative.**
> A `kind: balance` report over a union MAY declare `correspondence:` when exactly one member's `date:` is a path
> over a to-one relation of that member; every member MUST have a primary key. A generator MUST allocate the rows
> of that member over the counter side of their entry as for a report over one source, and MUST leave the rows of
> every other member whole, in the row with a null counter-account. For every window, the totals of each group of
> dimension values across its counter-accounts MUST equal those of the same report without `correspondence:`. A
> generator MUST refuse `cashAccounts` over a union, and `correspondence:` under `kind: statement`.

## DSL index

| Construct | What it does |
| --- | --- |
| [`correspondence` over a `union:`](#an-opening-balance-register) | the general ledger over the posted lines and an opening register - the register's rows have no counter-account |
