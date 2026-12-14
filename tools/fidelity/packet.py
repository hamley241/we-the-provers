#!/usr/bin/env python3
"""Write blind fidelity packets: one clause text and its Lean code, with no comments and neutral names.

    python3 -I tools/fidelity/packet.py tools/fidelity/pilot.json OUTDIR

For each unit: the sentences of the provision text (data/provisions.json, as ratified) that contain each anchor, and
the source of each named Lean declaration up to the next blank line, with every comment blanked (tools/leansrc.py)
and each name of the rename map replaced. No doc comment, theorem, plan or reading note reaches the packet.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from leansrc import blank_comments

def sentence(text, anchor):
    i = text.find(anchor)
    if i < 0:
        sys.exit(f"anchor not found: {anchor!r}")
    a = max(text.rfind(".", 0, i), text.rfind(":", 0, i)) + 1
    b = text.find(".", i + len(anchor))
    return " ".join(text[a:b + 1 if b >= 0 else len(text)].split())

def decl(path, head):
    src = blank_comments((ROOT / path).read_text(encoding="utf-8"))
    m = re.search(r"^" + re.escape(head) + r"\b", src, re.M)
    if not m:
        sys.exit(f"declaration not found: {head} in {path}")
    end = src.find("\n\n", m.start())
    body = src[m.start(): end if end >= 0 else len(src)]
    lines = [l.rstrip() for l in body.splitlines()]
    return "\n".join(l for l in lines if l.strip() and not l.strip().startswith("deriving"))

def main():
    spec, out = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    prov = {p["name"]: p for p in json.loads((ROOT / "data/provisions.json").read_text())["provisions"]}
    for u in spec["units"]:
        clauses = list(dict.fromkeys(sentence(prov[pid]["text"], anc) for pid, anc in u["clauses"]))
        code = "\n\n".join(decl(p, h) for p, h in u["lean"])
        for old, new in sorted(u["rename"].items(), key=lambda kv: -len(kv[0])):
            code = re.sub(r"(?<![\w.])" + re.escape(old) + r"(?!\w)", new, code)
            code = re.sub(r"(?<=\.)" + re.escape(old) + r"(?!\w)", new, code)
        leak = [w for w in u["rename"] if re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", code)]
        if leak:
            sys.exit(f"{u['id']}: names still in the code: {leak}")
        (out / f"{u['id']}.clause.txt").write_text("\n\n".join(clauses) + "\n")
        (out / f"{u['id']}.code.lean").write_text(code + "\n")
        print(u["id"], len(clauses), "clause(s)", len(code.splitlines()), "code lines")

main()
