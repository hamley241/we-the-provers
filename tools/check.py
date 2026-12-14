#!/usr/bin/env python3
"""Second engine for the US Constitution prototype.

Reads data/provisions.json (the text) and data/supersession.json (the map), then
  1. builds each provision: a `create` on its ratification day, then dated strikes
  2. checks each supersession entry against the exact words of the text
  3. answers "which words were in force on this day?"
  4. checks each citation that the Lean model uses
  5. runs mutation tests (each broken edit must be rejected)
  6. checks the arithmetic of the model by brute force
  7. generates USC/Text.lean

Usage: python3 tools/check.py
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
END = 99999999


class EditError(Exception):
    pass


def span(text: bytes, frm: bytes, through: bytes, where: str):
    n = text.count(frm)
    if n != 1:
        raise EditError(f"{where}: the words {frm.decode()!r} are in the text {n} times (must be 1)")
    i = text.find(frm)
    j = text.find(through, i)
    if j < 0:
        raise EditError(f"{where}: the end words {through.decode()!r} are not after the start words")
    return i, j + len(through)


def run_edits(edits, day=END):
    """The same as `replay` in Leanvidhan/Kernel/History.lean, from no text."""
    t, last = None, 0
    for e in edits:
        if e["day"] > day:
            continue
        if e["day"] < last:
            raise EditError("edits are not in date order")
        last = e["day"]
        if e["op"] == "create":
            if t is not None:
                raise EditError("create: the provision is already there")
            t = e["new"]
        elif e["op"] == "omit":
            if t is None:
                raise EditError("omit: there is no provision")
            t = None
        else:
            if t is None or t[e["pos"]:e["pos"] + len(e["old"])] != e["old"]:
                raise EditError(f"Amendment {e['by']}: the old words are not at position {e['pos']}")
            t = t[:e["pos"]] + t[e["pos"] + len(e["old"]):]
    return t


def build(prov, smap, amend_day):
    P = {}
    for p in prov:
        b = p["text"].encode()
        by = int(p["name"][2:]) if p["name"].startswith("am") else 0
        P[p["name"]] = {"id": p["id"], "day": p["day"], "printed": b, "now": b, "notes": [],
                        "edits": [{"op": "create", "day": p["day"], "by": by, "sec": "", "new": b}]}
    def eff(e):
        """The day an entry takes effect: its own `day`, or the ratification day of its amendment."""
        return e.get("day") or amend_day[e["by"]]
    entries = sorted(smap["entries"], key=eff)
    for e in entries:
        e = dict(e, by=e.get("by", 0))
        where = f"{e['in']} by Amendment {e['by']}" if e["by"] else f"{e['in']} (expired)"
        s = P.get(e["in"])
        if s is None or s["now"] is None:
            raise EditError(f"{where}: there is no such provision on that day")
        day = eff(e)
        if day < s["day"]:
            raise EditError(f"{where}: the amendment is older than the provision")
        if e["kind"] == "repeal":
            s["edits"].append({"op": "omit", "day": day, "by": e["by"], "sec": e["sec"]})
            s["now"] = None
            continue
        i, j = span(s["now"], e["from"].encode(), e["through"].encode(), where)
        if e["kind"] in ("modified", "expired"):
            s["notes"].append({"kind": e["kind"], "by": e["by"], "day": day, "words": s["now"][i:j], "why": e["why"]})
            continue
        s["edits"].append({"op": "splice", "day": day, "by": e["by"], "sec": e["sec"], "pos": i, "old": s["now"][i:j]})
        s["now"] = s["now"][:i] + s["now"][j:]
    return P


def mutations(P):
    total = caught = 0
    for s in P.values():
        for i, e in enumerate(s["edits"]):
            variants = [s["edits"][:i] + s["edits"][i + 1:]]
            if e["op"] == "splice":
                variants.append(s["edits"][:i] + [dict(e, old=e["old"][:-1] + bytes([e["old"][-1] ^ 1]))] + s["edits"][i + 1:])
                variants.append(s["edits"][:i] + [dict(e, pos=e["pos"] + 1)] + s["edits"][i + 1:])
            if len(s["edits"]) == 1:
                variants = [[dict(e, new=e["new"][:-1])]]
            for v in variants:
                total += 1
                try:
                    ok = run_edits(v) == s["now"]
                except EditError:
                    ok = False
                caught += (not ok)
    return caught, total


def model_checks():
    """Brute-force versions of the theorems in USC/Model.lean."""
    two3 = lambda y, n: 2 * n <= 3 * y
    three4 = lambda y, n: 3 * n <= 4 * y
    maj = lambda y, n: n < 2 * y
    least = lambda f, n: min(y for y in range(n + 1) if f(y, n))
    out = [
        ("Article V: ratification needs 38 of 50 States", least(three4, 50) == 38),
        ("Article V: 13 States can stop an amendment", not three4(50 - 13, 50) and three4(50 - 12, 50)),
        ("Article V: 10 of the 13 original States", least(three4, 13) == 10),
        ("Article V: proposal needs 290 of 435 and 67 of 100", least(two3, 435) == 290 and least(two3, 100) == 67),
        ("Article V: 34 of 50 States can call a convention", least(two3, 50) == 34),
        ("Electors: 435 + 100 + 3 = 538, majority is 270", 435 + 100 + 3 == 538 and least(maj, 538) == 270),
        ("Electors: a 269-269 tie gives no majority", 269 + 269 == 538 and not maj(269, 538)),
        ("Electors: two persons cannot each have a majority",
         all(not (maj(a, n) and maj(b, n)) for n in range(0, 80) for a in range(n + 1) for b in range(n + 1 - a))),
        ("House contingent election: 26 of 50 States, quorum 34", least(maj, 50) == 26 and least(two3, 50) == 34),
        ("Senate choice of Vice President: 51 of 100", least(maj, 100) == 51),
    ]
    out += [
        ("Article V: more than one fourth against stops it (blocking)",
         all(not three4(y, n) for n in range(70) for y in range(n + 1) if n < 4 * (n - y))),
        ("Two thirds: more than one third against stops it (one_third_blocks)",
         all(not two3(y, y + no) for y in range(70) for no in range(70) if y + no < 3 * no)),
        ("Ages: 35 is enough for each office (president_age_is_enough)", all(a >= m for m in (25, 30, 35) for a in range(35, 120))),
        ("22nd Amendment: maximum time as President is 10 years, for each length of year (tenure_le_ten_years)",
         all(s + (1 if 2 * Y < s else 2) * 4 * Y <= 10 * Y for Y in range(0, 120) for s in range(4 * Y + 1))),
        ("22nd Amendment: exactly 10 years is possible (ten_years_possible)", all(2 * Y + 2 * 4 * Y == 10 * Y for Y in range(2000))),
    ]
    return out


# ---------- Lean generation ----------

def lstr(b: bytes) -> str:
    return '"' + b.decode().replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def gen_lean(P, smap, src):
    out = ["import Leanvidhan.Kernel.Search",
           "/-! Generated by tools/check.py from data/provisions.json and data/supersession.json.",
           "Do not edit: edit the data and run the tool again.",
           f"Text source: {src['repository']} (original text at commit {src['original']}).",
           "",
           "Each provision starts as no text. A `create` gives the words as ratified.",
           "A `splice` to the empty text removes words that a later amendment superseded.",
           "`today` is the operative text. `Article.ok` replays the edits and compares. -/",
           "namespace Vidhan", "namespace US", ""]
    for name, s in P.items():
        out += [f"/-- {s['id']} -/", f"def {name} : Article where", f"  id := {lstr(s['id'].encode())}",
                f"  title := {lstr(s['id'].encode())}", '  part := ""', "  adopted := none"]
        es = []
        for e in s["edits"]:
            source = f".amendment {e['by']}" if e["by"] else '.instrument "Constitution of 1787"'
            if e["op"] == "create":
                op = f".create law!{lstr(e['new'])}"
            elif e["op"] == "omit":
                op = ".omit"
            else:
                op = f".splice {e['pos']} law!{lstr(e['old'])} law!\"\""
            es.append(f"    ⟨{source}, {lstr(e['sec'].encode())}, {e['day']}, {op}⟩")
        out.append("  edits := [\n" + ",\n".join(es) + "]")
        out += ["  today := " + ("none" if s["now"] is None else "some law!" + lstr(s["now"])), ""]
    names = list(P)
    out += [f"def constitution : List Article := [{', '.join(names)}]", "",
            "/-- Each edit finds its exact words, and the replay gives the operative text. -/",
            "theorem constitution_ok : constitution.all Article.ok = true := by decide +kernel", "",
            "/-! ## Citations: these words are in force in the provision on that day -/"]
    for c in smap["cites"]:
        out.append(f"cite {c['name']} : {c['in']} at {c['day']} says {lstr(c['says'].encode())}")
    out += ["", "/-! ## Words that are in the print but not in force on that day -/"]
    for c in smap["absent"]:
        out.append(f"theorem {c['name']} : ({c['in']}.on {c['day']}).map (fun t => t.contains law!{lstr(c['says'].encode())}) = some false := by decide +kernel")
    out += ["", "/-! ## Provisions that are not in force on that day -/"]
    for c in smap["gone"]:
        out.append(f"theorem {c['name']} : {c['in']}.on {c['day']} = none := by decide +kernel")
    out += ["", "/-! ## Words that stay in force, but a later amendment changes their effect -/"]
    for name, s in P.items():
        for k, n in enumerate(s["notes"]):
            if n["kind"] == "expired":
                out.append(f"/-- Expired on {n['day']} by its own words; still in the text. {n['why']} -/")
                out.append(f"cite expired_{name}_{k} : {name} at {END} says {lstr(n['words'])}")
            else:
                out.append(f"/-- Modified by Amendment {n['by']}. {n['why']} -/")
                same = [m for m in s["notes"][:k] if m["kind"] == "modified" and m["by"] == n["by"]]
                suffix = f"_{len(same) + 1}" if same else ""
                out.append(f"cite modified_{name}_by_{n['by']}{suffix} : {name} at {END} says {lstr(n['words'])}")
    out += ["", "end US", "end Vidhan"]
    return "\n".join(out) + "\n"


def main():
    data = json.loads((ROOT / "data" / "provisions.json").read_text())
    smap = json.loads((ROOT / "data" / "supersession.json").read_text())
    prov = data["provisions"]
    amend_day = {int(p["name"][2:]): p["day"] for p in prov if p["name"].startswith("am")}
    failed = False
    words = sum(len(p["text"].split()) for p in prov)
    print(f"US Constitution: {len(prov)} provisions, {words} words, {len(amend_day)} amendments")

    print("\n1. SUPERSESSION MAP: each entry must find its exact words")
    try:
        P = build(prov, smap, amend_day)
    except EditError as e:
        print(f"   FAIL {e}")
        print("\nRESULT: FAIL")
        sys.exit(1)
    for name, s in P.items():
        for e in s["edits"][1:]:
            what = "repealed" if e["op"] == "omit" else f"{len(e['old'].split())} words struck"
            print(f"   OK   {s['id']:22} Amendment {e['by']:2} on {e['day']}: {what}")
        for n in s["notes"]:
            who = f"Amendment {n['by']:2}" if n["by"] else f"on {n['day']}  "
            print(f"   OK   {s['id']:22} {who}: {n['kind']}, words kept")
    for name, s in P.items():
        if run_edits(s["edits"]) != s["now"]:
            failed = True
            print(f"   FAIL replay of {name}")
    struck = sum(len(e["old"].split()) for s in P.values() for e in s["edits"] if e["op"] == "splice")
    repealed = sum(len(s["printed"].split()) for s in P.values() if s["now"] is None)
    print(f"   Words in the print: {words}. Not in force now: {struck + repealed} ({struck} struck, {repealed} repealed).")

    print("\n2. WORDS IN FORCE on a day")
    for day in (17880621, 18040615, 19130408, 19330101, 19340101, 20261211):
        live = {n: run_edits(s["edits"], day) for n, s in P.items()}
        n = sum(1 for t in live.values() if t is not None)
        w = sum(len(t.split()) for t in live.values() if t is not None)
        print(f"   {day}: {n} provisions, {w} words")

    print("\n3. CITATIONS used by the model")
    bad = 0
    for c in smap["cites"]:
        t = run_edits(P[c["in"]]["edits"], c["day"])
        if t is None or c["says"].encode() not in t:
            bad += 1
            print(f"   FAIL {c['name']}: {c['in']} on {c['day']} does not say {c['says']!r}")
    for c in smap["absent"]:
        t = run_edits(P[c["in"]]["edits"], c["day"])
        if t is None or c["says"].encode() in t:
            bad += 1
            print(f"   FAIL {c['name']}: {c['in']} on {c['day']} must not say {c['says']!r}")
    for c in smap["gone"]:
        if run_edits(P[c["in"]]["edits"], c["day"]) is not None:
            bad += 1
            print(f"   FAIL {c['name']}: {c['in']} is in force on {c['day']}")
    total = len(smap["cites"]) + len(smap["absent"]) + len(smap["gone"])
    failed |= bad > 0
    print(f"   {total - bad} of {total} hold ({len(smap['cites'])} words in force, {len(smap['absent'])} words not in force, {len(smap['gone'])} provisions not in force)")

    print("\n4. MUTATION TEST: broken histories must fail")
    caught, total = mutations(P)
    failed |= caught != total
    print(f"   {caught} of {total} broken edits rejected")

    print("\n5. MODEL: arithmetic checked by brute force")
    for label, ok in model_checks():
        failed |= not ok
        print(f"   {'OK  ' if ok else 'FAIL'} {label}")

    (ROOT / "USC" / "Text.lean").write_text(gen_lean(P, smap, data["source"]))
    print("\n6. LEAN: wrote USC/Text.lean")
    print("\nRESULT: " + ("FAIL" if failed else "all checks passed"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
