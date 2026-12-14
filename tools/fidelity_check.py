#!/usr/bin/env python3
"""The fidelity register and its fixed cases.

    python3 tools/fidelity_check.py           check; write USC/Tests/Fidelity.lean from data/fidelity_cases.json
    python3 tools/fidelity_check.py --write   also write the `theorems` of each entry of data/deviations.json

data/deviations.json is the register of disclosed reading choices in which the model does not follow the plain
words. This tool fails if:
- an entry names a definition that is not in its Lean file, or a citation that no `cite` declares;
- the `doc_anchor` of an entry is not in the comments of its Lean file (the register and the comment must agree);
- a Lean comment says "narrower than the words" and no entry names the definition that follows it;
- the `theorems` of an entry are not the theorems that use one of its definitions (directly, or through another
  model definition), as this tool computes them (run with --write after a change, and say why in the commit);
- an entry names a court case (`X v. Y`) with no court point of data/court_points.json that was checked against
  that case (mark "confirmed"; both parties of the name must be in the case of that point);
- a case of data/fidelity_cases.json names a deviation that is not in the register, or has `follows` =
  "deviation" with no ID, or has a `follows` outside the closed list.

It writes USC/Tests/Fidelity.lean: one `example` for each case, so `lake build` fails if a later change of the
models alters any of these results. tools/verify.sh fails if this tool changes a Lean file that was committed.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from leansrc import blank_comments

REG = ROOT / "data/deviations.json"
CASES = ROOT / "data/fidelity_cases.json"
OUT = ROOT / "USC/Tests/Fidelity.lean"
FOLLOWS = {"deviation", "scope", "design", "text"}
MODEL_FILES = [ROOT / "USC/Model.lean"] + sorted((ROOT / "USC/Model").glob("*.lean"))
THEOREM_FILES = MODEL_FILES + sorted((ROOT / "USC/Cases").glob("*.lean"))
HEAD = re.compile(r"^(?:private |protected |noncomputable )*(def|abbrev|inductive|structure|theorem|instance)\s+([^\s(:{\[]+)", re.M)


def blocks(path):
    """(kind, name, code with comments blanked) of each top-level declaration of a file."""
    src = blank_comments(path.read_text(encoding="utf-8"))
    hs = list(HEAD.finditer(src))
    out = []
    for i, m in enumerate(hs):
        end = hs[i + 1].start() if i + 1 < len(hs) else len(src)
        out.append((m.group(1), m.group(2), src[m.end():end]))
    return out


def uses(code, name, stem=None):
    """`name` appears unqualified, or qualified by the namespace of its file (for example `Apportionment.Allowed`)."""
    if re.search(rf"(?<![\w.']){re.escape(name)}(?![\w'])", code):
        return True
    return stem is not None and re.search(rf"(?<![\w']){re.escape(stem)}\.{re.escape(name)}(?![\w'])", code) is not None


def comments(path):
    """The text of the comments of a Lean file (what blank_comments removes), with spaces normalized."""
    src = path.read_text(encoding="utf-8")
    code = blank_comments(src)
    return " ".join("".join(a if a != b else " " for a, b in zip(src, code)).split())


def dependent_theorems(path, defs):
    """Theorems that use one of `defs` of `path`, directly or through a model definition that uses one of them.
    A name is matched only where it can resolve: in its own file, from USC/Model.lean, or in a case file."""
    base = ROOT / "USC/Model.lean"
    allb = [(p, b) for p in THEOREM_FILES for b in blocks(p)]
    sees = lambda f, g: f == g or g == base or f.parent.name == "Cases"
    names = {(path, n) for n in defs}
    while True:
        more = {(p, n) for p, (k, n, code) in allb if k in ("def", "abbrev", "structure", "inductive") and p in MODEL_FILES
                and (p, n) not in names and any(sees(p, g) and uses(code, x, g.stem) for g, x in names)}
        if not more:
            break
        names |= more
    return sorted({f"{p.stem}.{n}" for p, (k, n, code) in allb if k == "theorem"
                   and any(sees(p, g) and uses(code, x, g.stem) for g, x in names)})


def lean_case(c):
    head = f"-- {c['id']}: {c['follows']}" + (f" {c['deviation']}" if c.get("deviation") else "") + "\n"
    opens = "open " + " ".join(c["opens"]) + " in\n"
    if c["form"] == "proof":
        return head + opens + f"example : {c['call']} := by\n  {c['proof']}\n"
    if c["expected"] in ("true", "false"):
        return head + opens + f"example : decide ({c['call']}) = {c['expected']} := by decide\n"
    return head + opens + f"example : ({c['call']}) = ({c['expected']}) := by decide\n"


def main():
    probs = []
    reg = json.loads(REG.read_text(encoding="utf-8"))
    cites = set()
    for p in (ROOT / "USC").rglob("*.lean"):
        cites |= set(re.findall(r"^cite\s+(\w+)\s*:", p.read_text(encoding="utf-8"), re.M))
    courts = {c["id"]: c for c in json.loads((ROOT / "data/court_points.json").read_text(encoding="utf-8"))["points"]}
    ids, named = set(), set()
    for d in reg["deviations"]:
        if d["id"] in ids:
            probs.append(f"{d['id']}: two entries with this ID")
        ids.add(d["id"])
        path = ROOT / d["lean"]["file"]
        if not path.exists():
            probs.append(f"{d['id']}: no file {d['lean']['file']}")
            continue
        have = {n for k, n, _ in blocks(path) if k in ("def", "abbrev", "inductive", "structure")}
        for n in d["lean"]["defs"]:
            named.add((d["lean"]["file"], n))
            if n not in have:
                probs.append(f"{d['id']}: no definition {n} in {d['lean']['file']}")
        for c in d["cites"]:
            if c not in cites:
                probs.append(f"{d['id']}: no citation {c}")
        if " ".join(d["doc_anchor"].split()) not in comments(path):
            probs.append(f"{d['id']}: the doc_anchor is not in the comments of {d['lean']['file']}")
        for k in ("prov", "text_reading", "our_reading", "reason"):
            if not d.get(k):
                probs.append(f"{d['id']}: no {k}")
        for cid in d.get("courts", []):
            if cid not in courts:
                probs.append(f"{d['id']}: no court point {cid} in data/court_points.json")
            elif courts[cid]["mark"] != "confirmed":
                probs.append(f"{d['id']}: court point {cid} is '{courts[cid]['mark']}', not 'confirmed'")
        text = " ".join(d[k] for k in ("text_reading", "our_reading", "reason"))
        for case in re.findall(r"[A-Z][\w.'-]*(?: [A-Z][\w.'-]*)* v\. [A-Z][\w.'-]*", text):
            a, b = case.split(" v. ")[0].split()[-1], case.split(" v. ")[1].split()[0].rstrip(".,")
            if not any(a in (courts[c].get("case") or "") and b in (courts[c].get("case") or "")
                       and courts[c]["mark"] == "confirmed" for c in d.get("courts", []) if c in courts):
                probs.append(f"{d['id']}: names the case '{case}' with no checked court point for it")
        want = dependent_theorems(path, d["lean"]["defs"])
        if "--write" in sys.argv:
            d["theorems"] = want
        elif d.get("theorems") != want:
            probs.append(f"{d['id']}: the theorems are not current (run with --write): {want}")
    # each "narrower than the words" comment has an entry for the definition that follows it
    for p in MODEL_FILES:
        src = p.read_text(encoding="utf-8")
        rel = str(p.relative_to(ROOT))
        for m in re.finditer(r"narrower than the words", src):
            nxt = HEAD.search(src, m.end())
            if nxt and (rel, nxt.group(2)) not in named:
                probs.append(f"{rel}: '{nxt.group(2)}' is 'narrower than the words' and has no entry in data/deviations.json")
    cases = json.loads(CASES.read_text(encoding="utf-8"))["cases"]
    seen = set()
    for c in cases:
        if c["id"] in seen:
            probs.append(f"{c['id']}: two cases with this ID")
        seen.add(c["id"])
        if c["follows"] not in FOLLOWS:
            probs.append(f"{c['id']}: follows must be one of {sorted(FOLLOWS)}")
        if c["follows"] == "deviation" and c.get("deviation") not in ids:
            probs.append(f"{c['id']}: follows a deviation, but '{c.get('deviation')}' is not in data/deviations.json")
        if c["follows"] != "deviation" and c.get("deviation"):
            probs.append(f"{c['id']}: a deviation ID with follows = {c['follows']}")
        if not c.get("text_gives"):
            probs.append(f"{c['id']}: no text_gives")
    used = {c.get("deviation") for c in cases}
    imports = sorted({m for c in cases for m in c["imports"]})
    lean = ("".join(f"import {m}\n" for m in imports) + "\n"
            + "/-! Generated by `python3 tools/fidelity_check.py` from `data/fidelity_cases.json`: do not edit.\n"
            "Each example is one run of a counterexample of the blind fidelity pass (`reports/fidelity-full.md`; E49 runs\n"
            "twice, without and with a disapproval), fixed: the result\n"
            "that the code gives today. A change of a model that alters a result fails `lake build`. The cases that follow a\n"
            "disclosed choice name it (`data/deviations.json`). -/\n"
            + "\nnamespace Vidhan.US.Fidelity\n\n"
            + "\n".join(lean_case(c) for c in cases) + "\nend Vidhan.US.Fidelity\n")
    OUT.write_text(lean, encoding="utf-8")
    if "--write" in sys.argv:
        REG.write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(reg['deviations'])} deviations, {len(cases)} fixed cases "
          f"({sum(c['follows'] == 'deviation' for c in cases)} follow a deviation; "
          f"{len(ids - used)} deviations with no case)")
    for x in probs:
        print("   FAIL", x)
    print("RESULT: FAIL" if probs else "RESULT: all checks passed")
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()
