#!/usr/bin/env python3
"""Mutation test over the history of the Constitution. The same definitions as
Leanvidhan/Tests/Mutation.lean in the reference; USC/Tests/Mutation.lean states the same numbers.

Each edit of each provision is spoiled, one at a time, in five ways:
  drop     leave the edit out
  shift    make the same cut one byte further on
  typoOld  change the first letter of the words it removes
  typoNew  change the first letter of the words it puts in
  twice    make the edit two times
A mutant is a provision with one spoiled edit. The checker (`Article.ok`: replay the edits
from no text, compare with the stored operative text) must reject it. A mutant that is
accepted is a survivor. Survivors are listed, not hidden.

Usage: python3 tools/mutation.py [--json]     (--json writes data/mutation.json)
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import bills

MUTATIONS = ["drop", "shift", "typoOld", "typoNew", "twice"]
FAIL = object()  # the outer `none` of `replay`: an edit does not fit


def run(op, t):
    """`Op.run` in Leanvidhan/Kernel/History.lean. t is bytes or None (no text)."""
    if op["op"] == "create":
        return op["new"] if t is None else FAIL
    if op["op"] == "splice":
        if t is None:
            return FAIL
        i, old, new = op["pos"], op["old"], op.get("new", b"")
        if i + len(old) <= len(t) and t[i:i + len(old)] == old:  # `Text.has`
            return t[:i] + new + t[i + len(old):]
        return FAIL
    if op["op"] == "omit":
        return FAIL if t is None else None
    raise ValueError(op["op"])


def replay(edits):
    """`replay edits 0 none`: each edit no earlier than the one before it."""
    t, d = None, 0
    for e in edits:
        if not d <= e["day"]:
            return FAIL
        t = run(e, t)
        if t is FAIL:
            return FAIL
        d = e["day"]
    return t


def ok(edits, today):
    """`Article.ok`."""
    t = replay(edits)
    return t is not FAIL and t == today


def spoil(t: bytes):
    """Change the first byte to 'x' (or to 'y' if it is 'x'). Nothing for an empty text."""
    if len(t) == 0:
        return None
    return bytes([121 if t[0] == 120 else 120]) + t[1:]


def mutate(m, e):
    """`Mutation.on`: the list of edits that takes the place of e, or None if m does not apply."""
    if m == "drop":
        return []
    if m == "twice":
        return [e, e]
    if e["op"] == "splice":
        if m == "shift":
            return [dict(e, pos=e["pos"] + 1)]
        if m == "typoOld":
            o = spoil(e["old"])
            return None if o is None else [dict(e, old=o)]
        if m == "typoNew":
            n = spoil(e.get("new", b""))
            return None if n is None else [dict(e, new=n)]
    if e["op"] == "create" and m == "typoNew":
        n = spoil(e["new"])
        return None if n is None else [dict(e, new=n)]
    return None


def mutants(edits):
    out = []
    for k, e in enumerate(edits):
        for m in MUTATIONS:
            es = mutate(m, e)
            if es is not None:
                out.append((k, m, edits[:k] + es + edits[k + 1:]))
    return out


def why(s, k, m):
    e = s["edits"][k]
    if s["now"] is None and e["op"] == "create" and m == "typoNew":
        return ("the provision is repealed. The stored operative text is 'no text', so the replay has nothing to compare the "
                "words of the create with. A wrong letter in the text as ratified stays unseen by this check.")
    if s["now"] is None:
        return "the provision is repealed: there is no text of today to compare with."
    return "NOT EXPLAINED: a mutant of a provision that is in force was accepted."


def main():
    failed = False
    P = bills.load()
    rows, total, survivors = [], 0, []
    per_m = {m: [0, 0] for m in MUTATIONS}
    per_op = {}
    n_edits = sum(len(s["edits"]) for s in P.values())
    for name, s in P.items():
        if not ok(s["edits"], s["now"]) or check.run_edits(s["edits"]) != s["now"]:
            failed = True
            print(f"   FAIL {name}: the history without mutation is not accepted")
        ms = mutants(s["edits"])
        sv = [(k, m) for k, m, es in ms if ok(es, s["now"])]
        total += len(ms)
        for k, m, es in ms:
            per_m[m][0] += 1
            per_op[s["edits"][k]["op"]] = per_op.get(s["edits"][k]["op"], 0) + 1
        for k, m in sv:
            per_m[m][1] += 1
            survivors.append({"prov": name, "edit": k, "op": s["edits"][k]["op"], "mutation": m,
                              "in_force": s["now"] is not None, "why": why(s, k, m)})
        rows.append({"prov": name, "edits": len(s["edits"]), "mutants": len(ms), "survivors": len(sv)})

    print(f"MUTATION TEST: {len(P)} provisions, {n_edits} edits "
          f"({', '.join(str(sum(1 for s in P.values() for e in s['edits'] if e['op'] == o)) + ' ' + o for o in ('create', 'splice', 'omit'))})")
    print(f"   mutants for each kind of edit: " + ", ".join(f"{o} {n}" for o, n in per_op.items()))
    print("   a create has 3 (drop, typoNew, twice); a splice that puts in no words has 4 (drop, shift, typoOld, twice); an omit has 2 (drop, twice)")
    for m in MUTATIONS:
        print(f"   {m:8} {per_m[m][0]:4} mutants, {per_m[m][0] - per_m[m][1]:4} rejected, {per_m[m][1]} survive")
    print(f"   TOTAL    {total:4} mutants, {total - len(survivors):4} rejected, {len(survivors)} survive")
    in_force = [x for x in survivors if x["in_force"]]
    print(f"\n   In a provision that is in force today: {len(in_force)} survivors")
    print(f"   Survivors ({len(survivors)}):")
    for x in survivors:
        print(f"      {x['prov']} edit {x['edit']} ({x['op']}) {x['mutation']}: {x['why']}")
    if in_force or any(x["why"].startswith("NOT EXPLAINED") for x in survivors):
        failed = True
        print("   FAIL a survivor has no explanation")

    # the mutant that survives is caught by a second check: the citations of the engine
    smap = json.loads((check.ROOT / "data" / "supersession.json").read_text(encoding="utf-8"))
    for x in survivors:
        s = P[x["prov"]]
        es = mutate(x["mutation"], s["edits"][x["edit"]])
        mutant = s["edits"][:x["edit"]] + es + s["edits"][x["edit"] + 1:]
        cites = [c for c in smap["cites"] if c["in"] == x["prov"]]
        caught = [c["name"] for c in cites if c["says"].encode() not in (check.run_edits(mutant, c["day"]) or b"")]
        print(f"      second check for {x['prov']}: {len(cites)} citation(s) of data/supersession.json on a day when it was in force; "
              f"{len(caught)} reject this mutant" + ("" if caught else " (the citation does not quote the first letter)"))

    result = {"provisions": len(P), "edits": n_edits, "mutants": total, "survivors": len(survivors),
              "survivors_in_force": len(in_force), "by_mutation": {m: {"mutants": a, "survivors": b} for m, (a, b) in per_m.items()},
              "by_op": per_op, "list": survivors, "by_provision": rows}
    path = check.ROOT / "data" / "mutation.json"
    if "--json" in sys.argv:
        path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        print(f"\n   wrote {path.relative_to(check.ROOT)}")
    elif path.exists() and json.loads(path.read_text(encoding="utf-8")) != result:
        failed = True
        print("\n   FAIL data/mutation.json is not the same as the numbers computed now. Run with --json")
    print("\nRESULT: " + ("FAIL" if failed else "all checks passed"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
