"""A version of the specification on disk, and as one working document.

From 1.23 a version is a directory, versions/<v>/: a README.md (title, version header, table of
contents) and one file per area. Every file of the directory carries the same version.

Tools do not edit those files one by one. `load()` joins them into ONE working document, in
which every in-document link is `](#anchor)` and a line

    <!--@file reports.md: Reports-->

starts each area file. `write()` splits the working document back: it writes each file with its
title and navigation line, turns a link whose target lives in another file into
`](file.md#anchor)`, and regenerates the README's table of contents from the headings. So a fold
script edits one document, as it always did, and never writes a file name into a link.

- To move a section to another file, move its text across a marker line.
- To start a new area file, insert a marker line before the heading that opens it.
- A link to another version is written `](1.22.md)` in the working document.

A version before 1.23 is a single file, versions/<v>.md; `load()` returns it as it is.
"""
import pathlib, re

FENCE = re.compile(r"(```.*?```)", re.S)
MARK = re.compile(r"^<!--@file ([\w-]+\.md): (.+?)-->\n", re.M)
TOC = "## Table of contents"
TOC_INTRO = ("One version number covers every file of this directory. Each file is one area of the\n"
             "specification, and a section keeps its heading and its anchor in whichever file holds it.\n")
ROW = re.compile(r"^\| [^|]*\| \[([\w-]+\.md)\]\(\1\) \|", re.M)
FILE_HEAD = re.compile(r"# .+? — (.+)\n\n.+\n\n")


def slug(h):
    """GitHub's heading anchor: lower case, punctuation dropped, spaces to hyphens."""
    return re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-")


def outside_code(text, fn):
    """Apply fn to the text outside fenced code blocks."""
    return "".join(p if i % 2 else fn(p) for i, p in enumerate(FENCE.split(text)))


def headings(text):
    """(level, title) of every heading outside code blocks, in order."""
    masked = FENCE.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    return [(len(m.group(1)), m.group(2)) for m in re.finditer(r"^(#{1,6}) (.+)$", masked, re.M)]


def load(root, version):
    base = pathlib.Path(root) / "versions"
    single = base / f"{version}.md"
    if single.exists():
        return single.read_text()
    d = base / version
    index = (d / "README.md").read_text()
    names = ROW.findall(index)

    def unlink(t):
        t = re.sub(r"\]\((?:%s)#" % "|".join(map(re.escape, names + ["README.md"])), "](#", t)
        return re.sub(r"\]\(\.\./(\d+\.\d+)(?:\.md|/README\.md)\)", r"](\1.md)", t)

    parts = []
    for n in names:
        t = (d / n).read_text()
        m = FILE_HEAD.match(t)
        assert m, f"{n}: no title and navigation line"
        parts.append(f"<!--@file {n}: {m.group(1)}-->\n" + outside_code(t[m.end():], unlink))
    return outside_code(index[:index.index(TOC)], unlink) + "\n".join(parts)


def render(root, doc):
    """The files of a version, as {name: text}, from its working document."""
    marks = list(MARK.finditer(doc))
    assert marks, "no <!--@file name.md: Title--> line: the working document names no area file"
    head = doc[:marks[0].start()]
    assert TOC not in doc, "remove the old table of contents: it is generated"
    version = re.search(r"^#### Version (\S+)$", head, re.M).group(1)
    parts = [(m.group(1), m.group(2),
              doc[m.end():marks[k + 1].start() if k + 1 < len(marks) else len(doc)].strip("\n") + "\n")
             for k, m in enumerate(marks)]
    assert len({p[0] for p in parts}) == len(parts), "a file name is used twice"

    owner = {slug(t): "README.md" for _, t in headings(head)}
    for name, _, body in parts:
        for _, t in headings(body):
            owner.setdefault(slug(t), name)

    def linker(here):
        def one(m):
            o = owner.get(m.group(1))
            return m.group(0) if o in (None, here) else f"]({o}#{m.group(1)})"

        def other_version(m):
            single = pathlib.Path(root) / "versions" / f"{m.group(1)}.md"
            return f"](../{m.group(1)}.md)" if single.exists() else f"](../{m.group(1)}/README.md)"

        return lambda t: re.sub(r"\]\((\d+\.\d+)\.md\)", other_version, re.sub(r"\]\(#([^)]+)\)", one, t))

    files, rows, chapter = {}, [], ""
    for k, (name, title, body) in enumerate(parts):
        nav = ["[Table of contents](README.md)"]
        if k:
            nav.append(f"previous: [{parts[k - 1][1]}]({parts[k - 1][0]})")
        if k + 1 < len(parts):
            nav.append(f"next: [{parts[k + 1][1]}]({parts[k + 1][0]})")
        files[name] = (f"# The Intent File Specification {version} — {title}\n\n" + " · ".join(nav) + "\n\n"
                       + outside_code(body, linker(name)))
        hs = headings(body)
        tops = [t for l, t in hs if l == 2]
        cell = chapter
        if tops:
            chapter = tops[0]
            cell = f"[{chapter}]({name}#{slug(chapter)})"
        sections = [t for l, t in hs if l == 3] or tops
        assert not any("|" in t for t in sections), f"{name}: a heading contains '|'"
        rows.append(f"| {cell} | [{name}]({name}) | "
                    + " · ".join(f"[{t}]({name}#{slug(t)})" for t in sections) + " |")
    files["README.md"] = (outside_code(head, linker("README.md")) + TOC + "\n\n" + TOC_INTRO
                          + "\n| Chapter | File | Sections |\n| --- | --- | --- |\n" + "\n".join(rows) + "\n")
    return files


def write(root, version, doc):
    d = pathlib.Path(root) / "versions" / version
    files = render(root, doc)
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("*.md"):
        if old.name not in files:
            old.unlink()
    for name, text in files.items():
        (d / name).write_text(text)
    return d, files
