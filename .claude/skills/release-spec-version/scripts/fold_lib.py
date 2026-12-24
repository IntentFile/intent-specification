"""Helpers for a fold script: load versions/<prev>/, place each proposal's text, write versions/<next>/.

The fold edits ONE working document (see spec_files.py): the area files joined, every link a plain
`](#anchor)`, a `<!--@file name.md: Title-->` line where each file starts. `write()` splits it back.

Import from a throwaway fold script kept in the session scratchpad (never in the repo):

    import sys; sys.path.insert(0, "<skill>/scripts")
    from fold_lib import Fold
    f = Fold(".", "1.21", "1.22")
    s = f.spec("0251")                                     # the proposal's Specification text
    f.before("#### Chart\n", f.between(s, "#### union") + "\n\n", "0251")
    f.add_row_after("| [`reports.aging`]", f.dsl_rows("0251"), "A 0251")
    f.write()

Every edit asserts that its anchor occurs exactly once, so a wrong or ambiguous anchor fails
loudly instead of landing in the wrong place. Re-running the script regenerates <next>/ from
<prev>/, so fix the script and run it again instead of patching the output by hand.
"""
import pathlib, re, sys, textwrap

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import spec_files


class Fold:
    def __init__(self, root, prev, nxt):
        self.root = pathlib.Path(root)
        self.prev, self.next = prev, nxt
        self.doc = spec_files.load(self.root, prev)

    # ---- reading proposals
    def pfile(self, num):
        return next((self.root / "proposals").glob(f"{num}-*.md"))

    def spec(self, num):
        """The `## Specification text` section, without its DSL index."""
        t = self.pfile(num).read_text().split("## Specification text", 1)[1]
        return t.split("\n## DSL index", 1)[0]

    def dsl_rows(self, num):
        """The linked table rows of the proposal's `## DSL index` section."""
        t = self.pfile(num).read_text().split("\n## DSL index", 1)
        return [l for l in t[1].splitlines() if l.startswith("| [")] if len(t) > 1 else []

    @staticmethod
    def between(s, start, end=None):
        """s from `start` up to `end` (exclusive), or to the end when `end` is None or absent.
        Careful: end="\\n" stops at the first line break - a wrapped sentence gets cut. Use
        "\\n\\n" for a paragraph."""
        i = s.index(start)
        j = s.find(end, i + len(start)) if end else -1
        return s[i:(len(s) if j < 0 else j)].strip("\n")

    # ---- editing the document
    def replace(self, old, new, label):
        n = self.doc.count(old)
        assert n == 1, f"{label}: anchor found {n} times: {old[:90]!r}"
        self.doc = self.doc.replace(old, new)

    def after(self, anchor, text, label):
        self.replace(anchor, anchor + text, label)

    def before(self, anchor, text, label):
        self.replace(anchor, text + anchor, label)

    def _appendix_lines(self):
        a = self.doc.index("## Appendix A")
        return self.doc[:a], self.doc[a:].split("\n")

    def _row_index(self, lines, prefix, label):
        idx = [k for k, l in enumerate(lines) if l.startswith(prefix)]
        assert len(idx) == 1, f"{label}: {len(idx)} Appendix rows start with {prefix!r}"
        return idx[0]

    def add_row_after(self, prefix, rows, label):
        head, lines = self._appendix_lines()
        k = self._row_index(lines, prefix, label)
        lines[k + 1:k + 1] = rows
        self.doc = head + "\n".join(lines)

    def add_row_before(self, prefix, rows, label):
        head, lines = self._appendix_lines()
        k = self._row_index(lines, prefix, label)
        lines[k:k] = rows
        self.doc = head + "\n".join(lines)

    def replace_row(self, prefix, row, label):
        head, lines = self._appendix_lines()
        lines[self._row_index(lines, prefix, label)] = row
        self.doc = head + "\n".join(lines)

    def set_header(self, header):
        """Replace everything from `#### Version <prev>` up to the BCP 14 key-words paragraph."""
        hs = self.doc.index(f"#### Version {self.prev}")
        he = self.doc.index('The key words "MUST"')
        self.doc = self.doc[:hs] + header.rstrip("\n") + "\n\n" + self.doc[he:]

    # ---- quoted normative blocks
    @staticmethod
    def strip_normative_header(block):
        lines = block.splitlines()
        return "\n".join(lines[1:] if lines and lines[0].strip() == "> **Normative.**" else lines)

    @staticmethod
    def unquote(block):
        """Join a `> `-quoted block into one line of prose."""
        return " ".join(l[2:] if l.startswith("> ") else l.lstrip(">") for l in block.splitlines()).strip()

    @staticmethod
    def quote_wrap(text, width=100):
        """Wrap prose as a `> `-quoted block, ~100 columns like the rest of the document. An inline
        code span and a link are never split across lines."""
        text = re.sub(r"`[^`\n]*`|\[[^\]\n]*\]\([^)\n]*\)", lambda m: m.group(0).replace(" ", "\x00"), text)
        return "\n".join("> " + l for l in textwrap.wrap(
            text, width - 2, break_long_words=False, break_on_hyphens=False)).replace("\x00", " ")

    def write(self):
        out, files = spec_files.write(self.root, self.next, self.doc)
        print("wrote", out, len(files), "files,", len(self.doc.splitlines()), "lines")
