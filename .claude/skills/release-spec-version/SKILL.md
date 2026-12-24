---
name: release-spec-version
description: Cut a new version of the Intent File specification from the proposals merged since the last release - copy versions/<current>/ to versions/<next>/ (one file per area, one version for all of them), fold each proposal's Specification text in at its anchor, update Appendix A, write the version header, flip the proposal statuses, update the README, check it, and open the release PR. Use this whenever someone in the intent-specification repo asks to "create a new spec from the merged proposals", "cut 1.NN", "release the spec", "consolidate the proposals into a version", "fold the proposals", or asks what is waiting to be released - even if they don't say "release".
---

# Releasing a version of the Intent File specification

A release is one pull request. It adds `versions/<next>/` and changes nothing else in
`versions/`. It carries every merged, unreleased proposal, and it reads as one coherent document,
not as a stack of patches. `CONTRIBUTING.md` ("Releasing a version") is the policy. This skill is
the working recipe and the traps behind it.

Bundled scripts (in `scripts/`, run from the repo root):

| Script | What it does |
| --- | --- |
| `unreleased.py [REF]` | the current version, plus every proposal on `REF` (default `origin/main`) whose status is not `released in`, with its implementation link |
| `spec_files.py` | a version directory as ONE working document and back: `load()` joins the area files, `write()` splits them, rewrites cross-file links and regenerates the table of contents |
| `fold_lib.py` | a `Fold` class for your fold script: proposal-text extraction, anchor edits that assert exactly one match, Appendix row edits, header replacement, quoted-block rewrapping |
| `check_version.py NEW [PREV [REF]]` | unresolved `#anchor` links, duplicate heading slugs, en dashes, proposal numbers, vendor names, and whether PREV is still identical to REF |

## 1. Take stock

```bash
git fetch origin
python3 .claude/skills/release-spec-version/scripts/unreleased.py
gh pr list --state open --search "spec: version in:title"
```

- **An open release PR already exists?** Extend it: merge `origin/main` into its branch and add a
  commit. Don't open a second version on top of it, and don't rebase a pushed release branch,
  because force-pushes are refused.
- **Merged proposals keep their `draft` status** (sometimes `proposed`). Only the release flips
  it. "Unreleased" therefore means any status that doesn't read `released in`.
- **Check each implementation.** For every linked `eclipse-dirigible/dirigible` PR, run
  `gh pr view <n> -R eclipse-dirigible/dirigible --json state,mergedAt`. "Already implemented"
  in the Implementation line counts as merged. If an implementation is open or was closed
  unmerged, it is the maintainers' call whether to fold that proposal now. Fold it only after
  saying so prominently in the PR (see the 1.19 PR, #288, for the "Read this first" table). By
  default, hold it back and tell the user.
- **Check whether the current version was amended after it was cut**
  (`git log origin/main -- versions/<current>`). Copying from `origin/main` carries those
  amendments forward, which is what you want.

## 2. Work in a worktree

The primary checkout is shared and usually sits on a stale branch. Never edit it or switch its
branch.

```bash
git worktree add ../wt-spec-v<NNN> -b spec/v<NNN>-release origin/main
```

`NNN` is the version without its dot (1.21 becomes `v121`).

## 3. Read every proposal's Specification text, then find each anchor

Read the `## Specification text` and `## DSL index` sections of each proposal in full before you
write anything. The `**Anchor:**` paragraph says where the text goes, and it often does more than
insert:

- **"replaced by" / "becomes" / "is removed"** means the proposal rewrites existing text. Find
  the old wording in the current version and confirm it occurs exactly once. Wrapped lines and
  `> ` quote prefixes are the usual reason a literal search misses.
- **Several places.** Some proposals have numbered anchors. Fold every one.
- **The anchor names a neighbour another proposal in this wave (or the last one) already put
  there.** Choose the order that reads best. Usually the text goes directly after the block it is
  about. Record the choice as a deviation.
- **Two proposals edit the same sentence** (1.21: 0249 and 0250 both rewrote the tools'
  "exactly one of" list). Apply both edits together, so the result contains every addition.
- **The anchor names a heading, table or Appendix row the document doesn't have.** Use the
  nearest real one and record it.

Locate the anchors with `grep -n '^#\{2,5\} ' versions/<current>/*.md` and targeted greps for the
quoted sentences.

## 4. Write the fold as a script, never by hand

Keep a throwaway `fold.py` in the session scratchpad (not in the repo). It imports `fold_lib`,
loads `versions/<current>/`, applies every edit, and writes `versions/<next>/`. It is
re-runnable: when something is wrong, fix the script and run it again, so the output is always
"previous version + these edits".

Take the text from the proposal files with `Fold.spec()` / `between()` rather than retyping it.
Retyping drifts. Two traps:

- `between(s, start, "\n")` stops at the first line break, so a wrapped sentence comes out cut in
  half (the 1.20 fold lost half a sentence this way). Use `"\n\n"` for a paragraph, or `None` for
  "to the end of the section".
- A proposal's normative text often comes with its own `> **Normative.**` line, while the
  document's block already has one. Use `strip_normative_header`, then `unquote` + `quote_wrap`
  when you merge sentences into an existing block, so the result is reflowed to ~100 columns
  rather than left as one long line.

### One version, many files, one working document

A version is a directory: `README.md` (title, version header, table of contents) and one file per
area. **One version number covers all of them.** A release copies every area file, changed or not,
and no file is versioned on its own.

The fold never edits those files one by one. `Fold` loads the directory as one working document
(`spec_files.load`), and `Fold.write()` splits it back:

- **Links stay plain.** In the working document, and in a proposal's text, a link is
  `](#anchor)`. `write()` adds the file name where the target lives in another file. Never type
  `reports.md#...` into a fold.
- **A line `<!--@file reports.md: Reports-->` starts each area file.** Anchors and edits work
  across those lines as if they were not there. Text placed before a marker line lands at the end
  of the previous file, so anchor an insertion on the heading or sentence it belongs with.
- **A new area file** is a new marker line inserted before the heading that opens it. Do this only
  when an area has outgrown its file (about 8,000 words), and say so in the PR.
- **Generated, never hand-edited:** each file's title and navigation line, and the README's table
  of contents. `check_version.py` fails when a file on disk is not what `write()` produces.
- **A link to another version** is written `](1.22.md)`; `write()` resolves it to the file or the
  directory.

### What the document needs that the proposals don't say

- **Contradictions with older normative text.** A proposal that allows something new can leave
  an older sentence still forbidding it. 1.20's 0188 allowed `severity: warn` with a create-from's
  status gate, but Warn and confirm still said a warning "MUST be rejected" with any status gate.
  For every construct a proposal enables or changes, grep the document for the opposite rule and
  amend it.
- **Examples that break under a tightened rule.** 1.20's 0194 hid every dashboard widget without
  a `section`, so the KPI widget example elsewhere would have shown nothing. Add the missing key
  to such examples.
- **Appendix A.** Add the proposal's DSL index rows next to their nearest relatives in the single
  table, and change any row whose meaning the proposal changed. A proposal saying "no new row" is
  not a reason to leave a row stale. Keep chapter and row in step.
- **Headings.** Version documents use an em dash in headings (`X — Y`). A proposal that writes
  `X - Y` must be converted, or its `--` anchors won't resolve.
- **No proposal numbers in the version document.** Reword "this amends 0167" and similar.
- **No vendor or product names.** The spec is vendor-neutral.

## 5. Write the version header

Replace `#### Version <current>` through the paragraph before the BCP 14 key-words paragraph
(`Fold.set_header`). Copy the structure of the current header:

1. `This version, released <YYYY-MM-DD>, adds to [<current>](<current>.md):`, then one bullet
   per new construct, each linked to its section: **[name](#anchor)** — one sentence.
2. `It states precisely:`, then one bullet per rule that tightens or pins down existing
   behaviour.
3. The compatibility paragraph: `Version [<current>](<current>.md) and its predecessors remain
   unchanged. The constructs in the first list are opt-in, and a file written for <current> that
   uses none of them reads and generates as it did, with these exceptions: ...`

The exceptions are the honest part. Go through every proposal and ask whether a file written for
the current version, using none of the new keys, now generates or behaves differently. Each yes
belongs in the list:

- a tightened rule (a refusal that didn't happen before);
- a changed default;
- a changed status code;
- a key that was rejected and now means something;
- presentation that now appears or disappears.

A release with any exception cannot be called "opt-in" as a whole.

## 6. Flip statuses and update the README

- Each folded proposal: `- **Status:** released in [<next>](../versions/<next>/README.md)`.
- `README.md`:
  1. The previous row's `current -` becomes `superseded -`.
  2. Add a row for `<next>`, `current -`, in the same "adds ... ; states precisely: ..." form, with
     a `([proposal](proposals/<file>))` link after each item.
  3. `(currently versions/<current>/)` moves to `<next>`.
  4. Afterwards, confirm that every `proposals/...` link in the README exists.

## 7. Check

```bash
python3 .claude/skills/release-spec-version/scripts/check_version.py versions/<next> versions/<current>
git diff --stat origin/main
```

Every check must pass:

- 0 unresolved links
- no duplicate slugs
- no en dashes, proposal numbers or vendor names
- every file as generated (titles, navigation lines, cross-file links, table of contents)
- the previous version identical to `origin/main`

The diff should show only:

- the new version directory
- `README.md`
- the folded proposals, with only their status lines changed

Then read the new header, and the diff of each fold site, against the proposal text.

## 8. Commit, push, open the PR

Commit with a plain `git commit`, using the identity the machine's git config already has. Don't
pass `-c user.email` or set author variables. Title and message follow the existing releases:

```
spec: version <next> - consolidate the merged proposal wave into a new version
```

Push the branch and open the PR against `main`. Model the body on #344 (1.20) and #368 (1.21):

- **Version <next>.** What was copied, how many proposals, that the previous file is
  byte-identical, that the statuses and README moved, and whether anything is left unreleased.
- **Implementations.** A table of proposal, construct and implementation PR with its state.
- **Folded.** A table of proposal and "where in <next>", precise enough for a reviewer to find
  each site. Then the Appendix A rows added and amended, with the count. Count them from the diff
  (`grep -c '^| \['` on both files) rather than from memory.
- **Header.** Which constructs are opt-in and which exceptions the header names.
- **Deviations from proposals, on purpose.** Every place the fold differs from what a proposal
  literally says, and why. Reviewers read the fold against each proposal (CONTRIBUTING requires
  it), so an unexplained difference looks like a mistake.
- **Checks.** The output of `check_version.py`.
- **Follow-up.** The website (intentfile.github.io) carries the version in two places: line 8 of
  `docs/spec/index.md`, and the nav badge in `docs/.vitepress/config.mjs`.

Report the PR URL and stop. Maintainers merge release PRs. After the merge, remove the worktree
(`git worktree remove ../wt-spec-v<NNN>`) and delete the branch.
