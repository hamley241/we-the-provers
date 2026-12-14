#!/usr/bin/env python3
"""Build the units of the full fidelity pass from docs/model-readings.md.

    python3 -I tools/fidelity/units.py > tools/fidelity/full.json

One unit for each entry (### heading) of docs/model-readings.md: the declarations that the heading names, every
model declaration that they use (followed to the end), and the clause sentences of each `cite` in the entry's
**Words** line. An entry with no cite (the ribbon `lit`, `Article.follows`) is listed in "skipped".
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from leansrc import blank_comments

FILES = ["USC/Model.lean"] + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "USC/Model").glob("*.lean"))
HEAD = re.compile(r"^(?:private |protected |noncomputable )*(def|abbrev|inductive|structure|class) +([\w.]+)", re.M)

def decls():
    out = {}
    for f in FILES:
        src = blank_comments((ROOT / f).read_text(encoding="utf-8"))
        for m in HEAD.finditer(src):
            out.setdefault(m.group(2), (f, m.group(1), m.group(0).strip()))
    return out

def body(f, head):
    src = blank_comments((ROOT / f).read_text(encoding="utf-8"))
    i = src.index(head)
    lines = src[i:].splitlines()
    keep = [lines[0]]
    for l in lines[1:]:
        if l.strip() and not l[0].isspace() and not l.startswith("|"):
            break
        keep.append(l)
    return "\n".join(l.rstrip() for l in keep if l.strip() and not l.strip().startswith("deriving"))

def cites():
    out = {}
    for f in (ROOT / "USC").rglob("*.lean"):
        for m in re.finditer(r'^cite (\w+) : (\w+) at \d+ says "((?:[^"\\]|\\.)*)"', f.read_text(encoding="utf-8"), re.M):
            out.setdefault(m.group(1), (m.group(2), m.group(3)))
    return out

def main():
    D, C = decls(), cites()
    short = {}
    for n in D:
        short.setdefault(n.split(".")[-1], set()).add(n)
    text = (ROOT / "docs/model-readings.md").read_text(encoding="utf-8")
    units, skipped = [], []
    for k, part in enumerate(re.split(r"^### ", text, flags=re.M)[1:]):
        head = part.splitlines()[0]
        if head.startswith("Summary"):
            continue
        names = [n for n in re.findall(r"`([^`]+)`", head) if n in D or n in short]
        names = [n if n in D else sorted(short[n])[0] for n in names]
        w = re.search(r"\*\*Words:\*\*(.*?)(?=\n- \*\*)", part, re.S)
        cs = [c for c in re.findall(r"`(\w+)`", w.group(1) if w else "") if c in C]
        if not names or not cs:
            skipped.append({"entry": head, "why": "no model declaration" if not names else "no cite in the Words line"})
            continue
        seen, todo = [], list(names)
        while todo:
            n = todo.pop(0)
            if n in seen:
                continue
            seen.append(n)
            b = body(D[n][0], D[n][2])
            for tok in set(re.findall(r"[A-Za-z_][\w.]*", b)):
                for cand in [tok] + sorted(short.get(tok.split(".")[-1], ())):
                    if (cand in D and cand not in seen and cand not in todo and cand != n
                            and D[cand][0] in (D[n][0], "USC/Model.lean")):
                        todo.append(cand)
                        break
        order = [n for n in sorted(seen, key=lambda n: (FILES.index(D[n][0]), (ROOT / D[n][0]).read_text().find(D[n][2])))]
        defs = [n for n in order if D[n][1] in ("def", "abbrev")]
        rename = {}
        mains = [n for n in names if D[n][1] in ("def", "abbrev")]
        for i, n in enumerate(mains):
            rename[n.split(".")[-1]] = "f" if len(mains) == 1 else f"f{i + 1}"
        for i, n in enumerate(n for n in defs if n not in mains):
            rename[n.split(".")[-1]] = f"g{i + 1}"
        units.append({"id": f"E{k + 1:02d}", "entry": head,
                      "clauses": [[C[c][0], C[c][1][:60]] for c in dict.fromkeys(cs)],
                      "lean": [[D[n][0], D[n][2]] for n in order], "rename": rename})
    json.dump({"note": "Built by tools/fidelity/units.py from docs/model-readings.md.", "units": units, "skipped": skipped},
              sys.stdout, indent=1, ensure_ascii=False)
    print()

main()
