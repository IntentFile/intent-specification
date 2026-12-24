#!/usr/bin/env python3
"""Check a new version document before committing it.

Usage: python3 check_version.py versions/<next> [versions/<prev> [REF]]   (from the repo root)

A version is a directory of area files (or, before 1.23, one .md file). A directory is checked as
the one working document spec_files.load() joins it into, and also:
- that the files on disk are exactly what spec_files.render() writes from that document, so every
  cross-file link, title, navigation line and the table of contents are the generated ones;

Reports, and exits 1 on any failure:
- in-document links (#anchor) that resolve to no heading, using GitHub's slug rules
  (lower case, punctuation dropped, spaces to hyphens - so "a — b" becomes "a--b");
- duplicate heading slugs (GitHub suffixes them -1, -2, which silently breaks links);
- en dashes (the document uses " - " in prose and " — " in headings);
- proposal numbers (four digits like 0199) and vendor/product names - a version document cites
  neither;
- that the previous version is byte-identical to REF (default origin/main): a release adds a
  version, it never edits one.
"""
import pathlib, re, subprocess, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import spec_files

VENDORS = re.compile(r"\b(dirigible|eclipse|codbex)\b", re.I)

slug = spec_files.slug

def main():
    path = sys.argv[1]
    prev = sys.argv[2] if len(sys.argv) > 2 else None
    ref = sys.argv[3] if len(sys.argv) > 3 else "origin/main"
    ok = True
    p = pathlib.Path(path)
    if p.is_dir():
        text = spec_files.load(".", p.name)
        want = spec_files.render(".", text)
        have = {f.name: f.read_text() for f in p.glob("*.md")}
        stale = sorted(n for n in set(want) | set(have) if want.get(n) != have.get(n))
        print(f"files: {len(have)}, not as generated: {len(stale)}", stale if stale else "")
        ok &= not stale
        text = spec_files.MARK.sub("", text)
    else:
        text = p.read_text()
    body = re.sub(r"```.*?```", "", text, flags=re.S)  # headings and links inside code don't count

    seen, anchors, dups = {}, set(), []
    for m in re.finditer(r"^#{1,6} (.+)$", body, re.M):
        s = slug(m.group(1))
        if s in seen:
            dups.append(s); seen[s] += 1; s = f"{s}-{seen[s]}"
        else:
            seen[s] = 0
        anchors.add(s)
    links = re.findall(r"\]\(#([^)]+)\)", body)
    bad = sorted({l for l in links if l not in anchors})
    print(f"links: {len(links)}, unresolved: {len(bad)}", bad if bad else "")
    print(f"duplicate heading slugs: {dups or 'none'}")
    ok &= not bad and not dups

    for name, rx in [("en dash", re.compile("\u2013")),
                     ("proposal number", re.compile(r"(?<![\w./-])0\d{3}(?![\w-])")),
                     ("vendor name", VENDORS)]:
        hits = [(i + 1, l.strip()[:100]) for i, l in enumerate(text.splitlines()) if rx.search(l)]
        print(f"{name}: {len(hits)}")
        for n, l in hits[:10]:
            print(f"    {n}: {l}")
        ok &= not hits

    if prev:
        same = subprocess.run(["git", "diff", "--quiet", ref, "--", prev]).returncode == 0
        print(f"{prev} identical to {ref}: {same}")
        ok &= same

    print("OK" if ok else "FAILED")
    sys.exit(0 if ok else 1)

main()
