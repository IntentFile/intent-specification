#!/usr/bin/env python3
"""The website pull requests that belong to a set of proposals.

    website_prs.py [PROPOSAL ...]      proposal numbers or file prefixes (0261, 0226-number);
                                       default: every proposal the working tree marks `released in`
                                       the newest version

For each proposal it prints the pull request of IntentFile/intentfile.github.io that documents it
and that PR's state. A website PR is matched by the specification PR that added the proposal
(`intent-specification#N` or `/pull/N` in its body) and, failing that, by `proposal NNNN` in its
title or body. Proposal numbers repeat, so a match by number alone is marked `by number` - check it.
"""
import json, pathlib, re, subprocess, sys

SITE = "IntentFile/intentfile.github.io"
ROOT = pathlib.Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], check=True,
                                   capture_output=True, text=True).stdout.strip())


def run(*a):
    return subprocess.run(a, check=True, capture_output=True, text=True, cwd=ROOT).stdout


def newest_version():
    names = [p.name for p in (ROOT / "versions").iterdir()]
    return max((n[:-3] if n.endswith(".md") else n for n in names),
               key=lambda v: tuple(int(x) for x in v.split(".")))


def proposals(args):
    files = sorted((ROOT / "proposals").glob("[0-9]*.md"))
    if args:
        return [f for a in args for f in files if f.name.startswith(a)]
    mark = f"released in [{newest_version()}]"
    return [f for f in files if mark in f.read_text()]


def spec_pr(f):
    """The specification PR that added the proposal file, from the merge or squash subject."""
    log = run("git", "log", "--diff-filter=A", "--format=%H %s", "--", str(f.relative_to(ROOT)))
    for line in log.splitlines():
        m = re.search(r"\(#(\d+)\)\s*$", line)
        if m:
            return int(m.group(1))
        sha = line.split()[0]
        out = run("gh", "api", f"repos/IntentFile/intent-specification/commits/{sha}/pulls",
                  "--jq", ".[0].number")
        if out.strip():
            return int(out)
    return None


def main():
    prs = json.loads(run("gh", "pr", "list", "-R", SITE, "--state", "all", "--limit", "500",
                         "--json", "number,title,state,body,mergeable"))
    todo = 0
    for f in proposals(sys.argv[1:]):
        num, n = f.name[:4], spec_pr(f)
        by_pr = [p for p in prs if n and re.search(
            rf"intent-specification(?:/pull/|#){n}\b", p["body"] or "")]
        by_no = [p for p in prs if re.search(rf"proposal[s/ ]*{num}\b",
                                             p["title"] + " " + (p["body"] or ""), re.I)]
        hits, how = (by_pr, "") if by_pr else (by_no, " (by number)")
        if not hits:
            print(f"{f.name}: NO WEBSITE PR - the website does not document it yet")
            todo += 1
        for p in hits:
            if p["state"] != "MERGED":
                todo += 1
            print(f"{f.name}: #{p['number']} {p['state']}{how} - {p['title'][:70]}")
    print(f"{todo} to do")
    return 1 if todo else 0


if __name__ == "__main__":
    sys.exit(main())
