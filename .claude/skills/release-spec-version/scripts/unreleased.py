#!/usr/bin/env python3
"""List the proposals on a ref that are not yet released, with their implementation links.

Usage: python3 unreleased.py [REF]        (default REF: origin/main; run from the repo root)

A proposal is unreleased when its `- **Status:**` line does not read `released in ...`.
Merged proposal PRs do not flip the status - the release does - so `draft` and `proposed`
both mean "merged, waiting for a version". Also prints the newest versions/*.md on REF.
"""
import re, subprocess, sys

ref = sys.argv[1] if len(sys.argv) > 1 else "origin/main"

def git(*a):
    return subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout

files = git("ls-tree", "--name-only", ref, "proposals/").split()
versions = git("ls-tree", "--name-only", ref, "versions/").split()
key = lambda p: [int(x) for x in re.findall(r"\d+", p)]
print("current version:", sorted(versions, key=key)[-1])

found = 0
for f in sorted(files):
    if not re.match(r"proposals/\d{4}-", f) or f.startswith("proposals/0000-"):
        continue
    text = git("show", f"{ref}:{f}")
    status = re.search(r"^- \*\*Status:\*\*\s*(.*)$", text, re.M)
    status = status.group(1).strip() if status else "(no status line)"
    if status.startswith("released in"):
        continue
    found += 1
    impl = re.search(r"^- \*\*Implementation:\*\*\s*(.*)$", text, re.M)
    impl = impl.group(1).strip() if impl else "(none)"
    has_spec = "## Specification text" in text
    print(f"{f}\n    status: {status}\n    implementation: {impl[:160]}"
          + ("" if has_spec else "\n    WARNING: no '## Specification text' section"))
print(f"{found} unreleased proposal(s)")
