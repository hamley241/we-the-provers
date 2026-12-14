#!/usr/bin/env python3
"""Shared reading of Lean source for the scanners of tools/cases.py, tools/statements.py and tools/model_correspondence.py.

The scanners read declarations with line patterns. A declaration in a form that the patterns do not read must not
pass unseen, so `unread_theorems` and `unread_decls` give each such form, and each scanner fails on it (fail closed).
"""
import re


def blank_comments(src):
    """`src` with each comment (`--`, nested `/- -/`) and each string or char literal replaced by spaces; the newlines stay."""
    out, i, n = list(src), 0, len(src)
    def blank(a, b):
        for k in range(a, b):
            if out[k] != "\n":
                out[k] = " "
    while i < n:
        if src.startswith("--", i):
            j = src.find("\n", i)
            j = n if j < 0 else j
        elif src.startswith("/-", i):
            j, depth = i + 2, 1
            while j < n and depth:
                if src.startswith("/-", j):
                    depth, j = depth + 1, j + 2
                elif src.startswith("-/", j):
                    depth, j = depth - 1, j + 2
                else:
                    j += 1
        elif src[i] == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            j += 1
        elif src[i] == "'" and (i == 0 or not (src[i - 1].isalnum() or src[i - 1] in "_'.")) \
                and (m := re.match(r"'(\\.[^']*|[^\\'])'", src[i:])):
            j = i + m.end()
        else:
            i += 1
            continue
        blank(i, min(j, n))
        i = j
    return "".join(out)


# The one theorem form that the theorem scanners read: `theorem` at the start of a line, and the name on the same line.
THEOREM = re.compile(r"^theorem [\w.]+(?=[\s:({\[⦃])", re.M)


def line_of(s, pos):
    return s.count("\n", 0, pos) + 1


def unread_theorems(src):
    """The line number of each `theorem` or `lemma` keyword that is not in the form THEOREM: with a modifier or an
    attribute before it, indented, or with the name on the next line."""
    s = blank_comments(src)
    good = {m.start() for m in THEOREM.finditer(s)}
    return [line_of(s, m.start()) for m in re.finditer(r"(?<![\w.'])(theorem|lemma)(?![\w'])", s) if m.start() not in good]


def unread_decls(src, decl):
    """The line number of each declaration keyword that the line pattern `decl` (as in tools/model_correspondence.py)
    does not read: each `def`, `abbrev`, `inductive`, `structure`, `class`, `opaque` and named `instance` must match
    `decl` as the keyword of its line with the name on the same line (and the name must not be a keyword, as in
    `class inductive`); an `inductive`, `structure` or `class` header must end on that line (in `where` or `Prop`). The
    one other form is an anonymous `instance` (Lean makes its name): `instance` at the start of a line, after modifiers
    only, then `:` or a binder on the same line; with `(priority := ...)` it is not read, because a name can follow."""
    s = blank_comments(src)
    lines = s.split("\n")
    out = []
    for m in re.finditer(r"(?<![\w.'])(def|abbrev|inductive|structure|class|instance|opaque)(?![\w'])", s):
        n = line_of(s, m.start())
        line = lines[n - 1]
        col = m.start() - (s.rfind("\n", 0, m.start()) + 1)
        d = decl.match(line)
        if d and d.start(1) == col:
            ok = d.group(2) not in KEYWORDS and \
                (m.group(1) not in ("inductive", "structure", "class") or re.search(r"(\bwhere|\bProp)\s*$", d.group(3)))
        elif m.group(1) == "instance":
            ok = re.match(r"^[ \t]*(?:(?:noncomputable|private|protected|partial|unsafe|@\[[^\]]*\])\s+)*$", line[:col]) \
                and re.match(r"\s*(?:[:\[{⦃]|\((?!\s*priority\b))", line[col + len("instance"):])
        else:
            ok = False
        if not ok:
            out.append(n)
    return out


KEYWORDS = {"def", "abbrev", "inductive", "structure", "class", "instance", "opaque", "theorem", "lemma", "where",
            "extends", "deriving", "mutual", "partial", "unsafe", "noncomputable", "private", "protected"}
