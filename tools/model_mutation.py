#!/usr/bin/env python3
"""Mutation test of the Lean model: does some check fail when one rule of a definition is changed?

    python3 tools/model_mutation.py --list                      list the mutants
    python3 tools/model_mutation.py --run COPY [COPY ...] OUT   run them in copies of the repository, write OUT

A mutant changes one token in the body of one `def` or `abbrev` of USC/Model.lean or USC/Model/*.lean (never in a
theorem, a proof, a comment or a signature):
  cmp     `<` and `≤` swapped, `>` and `≥` swapped, `==` and `!=` swapped
  conn    `∧` and `∨` swapped, `&&` and `||` swapped
  not     a `!` removed
  bool    `true` and `false` swapped
  num     a number literal made one larger and (if not 0) one smaller
Each mutant is built with `lake build --wfail` (all modules but the oracle). A mutant that the build rejects is
killed, and the first failing file says by what: a theorem in the model file, a case file (USC/Cases), the fixed
fidelity cases (USC/Tests/Fidelity.lean), the boundary and history tests (USC/Tests/Boundaries.lean,
USC/Tests/History.lean), or another file. A mutant that builds is then run through the oracle
(`model-oracle` and tools/model_correspondence.py): that check compares the Lean model with our own Python copy, so a
mutant that only the oracle kills is pinned by a second copy of the same reading, not by an independent statement.
A mutant that nothing kills is a survivor. A mutant whose errors are all in definitions or instances, and none in a
theorem or an example, did not compile: it tests nothing.
The run passes only if each mutant is killed and none by the oracle only. A mutant that does not change the meaning (an equivalent mutant) also
survives; each survivor is read by hand.

COPY is a git worktree of this repository with its own `.lake` (copy the build directory to save time); the tool
edits the copies and restores each file after each mutant. Copies run in parallel.
"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from leansrc import blank_comments

FILES = ["USC/Model.lean"] + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "USC/Model").glob("*.lean"))
SWAP = {"<": "≤", "≤": "<", ">": "≥", "≥": ">", "==": "!=", "!=": "==", "∧": "∨", "∨": "∧", "&&": "||", "||": "&&",
        "true": "false", "false": "true", "Nat.blt": "Nat.ble", "Nat.ble": "Nat.blt", "Nat.beq": "Nat.bne"}
KIND = {"<": "cmp", "≤": "cmp", ">": "cmp", "≥": "cmp", "==": "cmp", "!=": "cmp", "∧": "conn", "∨": "conn",
        "&&": "conn", "||": "conn", "true": "bool", "false": "bool", "Nat.blt": "cmp", "Nat.ble": "cmp", "Nat.beq": "cmp"}
TOKEN = re.compile(r"(?<![<>=!|&:\-])(Nat\.b(?:lt|le|eq)\b|==|!=|&&|\|\||≤|≥|∧|∨|<(?![;|>=\-])|>(?![=])|!(?=[\w(])|\b(?:true|false)\b|\b\d+\b)")


def blocks(path):
    """(start, end, name) of each def or abbrev body, after the first `:=` or the first match arm."""
    src = blank_comments((ROOT / path).read_text(encoding="utf-8"))
    out = []
    starts = [m.start() for m in re.finditer(r"^\S", src, re.M)]
    for m in re.finditer(r"^(?:private |protected )?(?:def|abbrev) ([\w.']+)", src, re.M):
        end = src.find("\n\n", m.start())
        end = len(src) if end < 0 else end
        later = [s for s in starts if s > m.start()]
        if later:
            end = min(end, later[0])
        body = src[m.start():end]
        cut = [i for i in (body.find(":="), body.find("\n  |")) if i >= 0]
        if not cut:
            continue
        out.append((m.start() + min(cut), end, m.group(1)))
    return src, out


def mutants():
    res = []
    for path in FILES:
        src, bl = blocks(path)
        lines = src[:0]
        for a, b, name in bl:
            for t in TOKEN.finditer(src, a, b):
                tok, i = t.group(0), t.start()
                line = src.count("\n", 0, i) + 1
                if tok == "!":
                    reps = [("not", "")]
                elif tok.isdigit():
                    n = int(tok)
                    if n > 10 ** 6:  # day stamps such as 19510227: a change of one is one day
                        reps = [("num", str(n + 1)), ("num", str(n - 1))]
                    else:
                        reps = [("num", str(n + 1))] + ([("num", str(n - 1))] if n > 0 else [])
                else:
                    reps = [(KIND[tok], SWAP[tok])]
                for kind, new in reps:
                    res.append({"id": f"{path}:{line}:{i}:{new}", "file": path, "def": name, "line": line, "pos": i,
                                "old": tok, "new": new, "kind": kind})
    return res


DECL = re.compile(r"^(?:@\[[^\]]*\]\s*)?(?:private |protected |noncomputable )*(theorem|lemma|example|def|abbrev|instance|inductive|structure)\b", re.M)
_kinds = {}


def decl_kind(f, line):
    """The kind of the top-level declaration that contains `line` of file `f` (the unchanged source)."""
    if f not in _kinds:
        p = ROOT / f
        src = blank_comments(p.read_text(encoding="utf-8")) if p.exists() else ""
        _kinds[f] = ([(src.count("\n", 0, m.start()) + 1, m.group(1)) for m in DECL.finditer(src)], src.split("\n"))
    decls, lines = _kinds[f]
    if 0 < line <= len(lines) and not lines[line - 1].strip():
        # Lean reports an error of a declaration at its doc comment, which is blank here: take the next declaration
        k = [kind for ln, kind in decls if ln >= line]
        return k[0] if k else "?"
    k = [kind for ln, kind in decls if ln <= line]
    return k[-1] if k else "?"


def classify(out, path):
    """By the first error in a theorem or an example: the definition changed, so only a failed statement tests it."""
    errs = [(f, int(n)) for f, n in re.findall(r"error: ([\w/.]+\.lean):(\d+):", out)]
    if errs and decl_kind(*errs[0]) in ("def", "abbrev", "inductive", "structure"):
        # the changed definition itself is rejected; later errors follow from it
        return "did not compile", f"{errs[0][0]}:{errs[0][1]}"
    if errs and decl_kind(*errs[0]) == "instance":
        # the change broke a `Decidable` instance; a later failed proof may come from the instance, not the meaning
        return "instance first: check by hand", f"{errs[0][0]}:{errs[0][1]}"
    for f, n in errs:
        if decl_kind(f, n) in ("theorem", "lemma", "example"):
            if f == path:
                return "theorem in the model file", f"{f}:{n}"
            if f.startswith("USC/Cases/"):
                return "case file", f"{f}:{n}"
            if f == "USC/Tests/Fidelity.lean":
                return "fixed fidelity case", f"{f}:{n}"
            if f in ("USC/Tests/Boundaries.lean", "USC/Tests/History.lean"):
                return "boundary or history test", f"{f}:{n}"
            return "other file", f"{f}:{n}"
    return "did not compile", (f"{errs[0][0]}:{errs[0][1]}" if errs else "?")


def run_one(copy, m):
    p = Path(copy) / m["file"]
    orig = p.read_text(encoding="utf-8")
    assert orig[m["pos"]:m["pos"] + len(m["old"])] == m["old"], m["id"]
    p.write_text(orig[:m["pos"]] + m["new"] + orig[m["pos"] + len(m["old"]):], encoding="utf-8")
    try:
        r = subprocess.run(["lake", "build", "--wfail"], cwd=copy, capture_output=True, text=True)
        out = r.stdout + r.stderr
        if r.returncode != 0:
            by, f = classify(out, m["file"])
            return {**m, "result": "killed", "by": by, "where": f, "log": "\n".join(l for l in out.splitlines() if "error" in l)[:400]}
        o = subprocess.run("lake build --wfail model-oracle >/dev/null 2>&1 && lake exe model-oracle .lake/mut-oracle.json"
                           " >/dev/null 2>&1 && python3 tools/model_correspondence.py .lake/mut-oracle.json",
                           shell=True, cwd=copy, capture_output=True, text=True)
        if o.returncode != 0:
            return {**m, "result": "killed", "by": "oracle only", "where": "ModelOracle.lean", "log": (o.stdout + o.stderr)[-300:]}
        return {**m, "result": "survived", "by": None, "where": None, "log": ""}
    finally:
        p.write_text(orig, encoding="utf-8")


def main():
    if sys.argv[1:2] == ["--list"]:
        ms = mutants()
        for m in ms:
            print(m["id"], m["def"], m["old"], "->", m["new"] or "(removed)")
        print(len(ms), "mutants")
        return
    copies, out = sys.argv[2:-1], Path(sys.argv[-1])
    ms = mutants()
    q = Queue()
    for c in copies:
        q.put(c)

    def go(m):
        c = q.get()
        try:
            r = run_one(c, m)
        finally:
            q.put(c)
        print(r["result"], r["by"] or "", r["id"], r["def"], r["old"], "->", r["new"], flush=True)
        return r

    with ThreadPoolExecutor(len(copies)) as ex:
        rows = list(ex.map(go, ms))
    out.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    k = sum(r["result"] == "killed" for r in rows)
    nc = sum(r["by"] == "did not compile" for r in rows)
    print(f"{len(rows)} mutants, {k} killed ({nc} did not compile), {len(rows) - k} survived")
    oracle = sum(r["by"] == "oracle only" for r in rows)
    print("RESULT: all checks passed" if k == len(rows) and oracle == 0 else
          f"RESULT: FAIL ({len(rows) - k} survived, {oracle} killed by the oracle only)")
    sys.exit(0 if k == len(rows) and oracle == 0 else 1)


if __name__ == "__main__":
    main()
