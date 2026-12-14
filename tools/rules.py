#!/usr/bin/env python3
"""Check the rules read from each provision (docs/reading-rules.md), then print findings.

  python3 tools/rules.py --text a1_s8     the provision as numbered paragraphs with byte positions
  python3 tools/rules.py a1_s8 a2_s1      check only these files
  python3 tools/rules.py --partial        check all; a provision without a file is "not read yet", not a failure
  python3 tools/rules.py                  check all; each of the 53 provisions must have a file

What is checked (a machine can check it):
  (a) each quotation `q` is in the provision as ratified, byte for byte, inside one paragraph
  (b) each paragraph of each provision has one or more rules whose quotation is in it
  (c) kinds and actors are from the lists
  (d) `what` is under 15 words; `num` is [number, unit]
What is NOT checked: that a rule is a fair reading of its quotation.

Findings: rules for each kind; for each rule, if its quoted words are in force today (the engine in
tools/check.py gives the operative text); and "powers over time": for the ratification day of the original
text and of each amendment, the number of rules of kind power/duty/ban/right for each actor whose quoted
words are in force on that day. The table goes to data/powers.json (written only when all files are checked).
"""
import json, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check

ROOT = check.ROOT
DIR = ROOT / "data" / "rules"
KINDS = "duty ban power right immunity definition creation qualification limit procedure effect override goal saving".split()
ACTORS = ["President", "Vice President", "Congress", "House of Representatives", "Senate", "Speaker", "President of the Senate",
          "Representatives", "Senators", "Members of Congress", "Supreme Court", "Chief Justice", "Judges", "Inferior courts",
          "All courts", "Juries", "Executive departments", "Officers of the United States", "Electors", "States",
          "State legislatures", "State executives", "State courts", "State conventions", "District of Columbia",
          "United States", "The People", "Citizens", "Persons", "The accused", "Voters", "Other"]
DOUBTS = ("contradiction overlap circular impossible gap double-definition undefined-term stale misaligned grammar "
          "wrong-word reading").split()
COUNTED = ["power", "duty", "ban", "right"]
MAX_WHAT = 14   # "under 15 words"
TODAY = check.END


def load():
    prov = json.loads((ROOT / "data" / "provisions.json").read_text(encoding="utf8"))["provisions"]
    smap = json.loads((ROOT / "data" / "supersession.json").read_text(encoding="utf8"))
    amend_day = {int(p["name"][2:]): p["day"] for p in prov if p["name"].startswith("am")}
    return prov, check.build(prov, smap, amend_day), amend_day


def paragraphs(b: bytes):
    """(start, end) in bytes of each paragraph that has words. A paragraph ends at a line break."""
    out, p = [], 0
    for line in b.split(b"\n"):
        if line.strip():
            out.append((p, p + len(line)))
        p += len(line) + 1
    return out


def find(printed: bytes, q: str):
    """(start, end, how many times) of the quotation in the printed text, or None. Exact bytes."""
    qb = q.encode("utf8")
    if not qb or b"\n" in qb:
        return None
    i = printed.find(qb)
    return None if i < 0 else (i, i + len(qb), printed.count(qb))


def alive(edits, day):
    """Which bytes of the text as ratified are in force at the end of `day`.
    Returns None if the provision is not in force, else a set of byte positions of the printed text.
    This replays the same edits as check.run_edits, on positions."""
    idx = None
    for e in edits:
        if e["day"] > day:
            continue
        if e["op"] == "create":
            idx = list(range(len(e["new"])))
        elif e["op"] == "omit":
            idx = None
        else:
            idx = idx[:e["pos"]] + idx[e["pos"] + len(e["old"]):]
    return None if idx is None else set(idx)


def status(s, span, day):
    """'in force', 'superseded', 'partly superseded', 'repealed' or 'not yet' for a byte span of provision s on a day."""
    if day < s["day"]:
        return "not yet"
    live = alive(s["edits"], day)
    if live is None:
        return "repealed"
    n = sum(1 for i in range(span[0], span[1]) if i in live)
    return "in force" if n == span[1] - span[0] else ("superseded" if n == 0 else "partly superseded")


def check_file(name, P):
    """Returns (list of faults, list of notes, data or None, list of spans for the rules)."""
    f = DIR / f"{name}.json"
    if not f.exists():
        return ["no file"], [], None, []
    try:
        d = json.loads(f.read_text(encoding="utf8"))
    except ValueError as e:
        return [f"not JSON: {e}"], [], None, []
    bad, notes, spans = [], [], []
    if not isinstance(d, dict) or not isinstance(d.get("rules"), list):
        return ["the file must be an object with a list `rules`"], [], None, []
    if d.get("prov") != name:
        bad.append(f"`prov` is {d.get('prov')!r}, the file name says {name!r}")
    printed = P[name]["printed"]
    paras = paragraphs(printed)
    if not d["rules"]:
        bad.append("no rules")
    for i, r in enumerate(d["rules"]):
        w = f"rule {i}"
        spans.append(None)
        if not isinstance(r, dict):
            bad.append(f"{w}: not an object")
            continue
        extra = set(r) - {"k", "who", "to", "what", "if", "unless", "when", "num", "q"}
        if extra:
            bad.append(f"{w}: unknown fields {sorted(extra)}")
        if r.get("k") not in KINDS:
            bad.append(f"{w}: kind {r.get('k')!r} is not on the list")
        if r.get("who") not in ACTORS:
            bad.append(f"{w}: who {r.get('who')!r} is not an actor on the list")
        if "to" in r and r["to"] not in ACTORS:
            bad.append(f"{w}: to {r['to']!r} is not an actor on the list")
        what = r.get("what")
        if not isinstance(what, str) or not what.strip():
            bad.append(f"{w}: `what` is missing")
        elif len(what.split()) > MAX_WHAT:
            bad.append(f"{w}: `what` has {len(what.split())} words (must be under 15)")
        for key in ("if", "unless"):
            if key in r and not (isinstance(r[key], list) and all(isinstance(x, str) and x for x in r[key])):
                bad.append(f"{w}: `{key}` must be a list of short texts")
        if "when" in r and not isinstance(r["when"], str):
            bad.append(f"{w}: `when` must be text")
        if "num" in r and not (isinstance(r["num"], list) and len(r["num"]) == 2 and isinstance(r["num"][0], (int, float))
                               and not isinstance(r["num"][0], bool) and isinstance(r["num"][1], str)):
            bad.append(f"{w}: `num` must be [number, unit]")
        q = r.get("q")
        if not isinstance(q, str) or not q:
            bad.append(f"{w}: `q` is missing")
            continue
        if "\n" in q:
            bad.append(f"{w}: the quotation goes across a paragraph break: {q[:60]!r}")
            continue
        p = find(printed, q)
        if not p:
            bad.append(f"{w}: the quotation is not in the provision: {q[:70]!r}")
            continue
        if q != q.strip():
            bad.append(f"{w}: the quotation starts or ends with a space")
        if p[2] > 1:
            notes.append(f"{w}: the quotation is in the text {p[2]} times; the first place is used: {q[:50]!r}")
        spans[-1] = (p[0], p[1])
    for k, (x, y) in enumerate(paras):
        if not any(sp and x <= sp[0] and sp[1] <= y for sp in spans):
            bad.append(f"paragraph {k} has no rule: {printed[x:y][:70].decode('utf8', 'replace')!r}")
    for i, u in enumerate(d.get("doubts", [])):
        w = f"doubt {i}"
        if not isinstance(u, dict) or u.get("kind") not in DOUBTS:
            bad.append(f"{w}: kind {u.get('kind') if isinstance(u, dict) else u!r} is not on the list")
            continue
        if not isinstance(u.get("why"), str) or not u["why"].strip():
            bad.append(f"{w}: `why` is missing")
        if not isinstance(u.get("q"), str) or not find(printed, u["q"]):
            bad.append(f"{w}: the quotation is not in the provision")
        o = u.get("other")
        if o is not None:
            op = o.get("prov") if isinstance(o, dict) else None
            if op not in P or not isinstance(o.get("q"), str) or not find(P[op]["printed"], o["q"]):
                bad.append(f"{w}: the other quotation is not in provision {op!r}")
    return bad, notes, d, spans


def self_test(P, names):
    """A changed quotation, a quotation across two paragraphs, a bad kind and a long `what` must each be rejected."""
    import copy, tempfile
    global DIR
    ok = [n for n in names if (DIR / f"{n}.json").exists() and not check_file(n, P)[0]]
    good = next((n for n in ok if len(paragraphs(P[n]["printed"])) > 1), ok[0] if ok else None)
    if good is None:
        return 0, 0
    base = json.loads((DIR / f"{good}.json").read_text(encoding="utf8"))
    printed = P[good]["printed"].decode("utf8")
    variants = []
    v = copy.deepcopy(base); q = v["rules"][0]["q"]; v["rules"][0]["q"] = q[:-1] + ("x" if q[-1] != "x" else "y"); variants.append(v)
    v = copy.deepcopy(base); v["rules"][0]["k"] = "wish"; variants.append(v)
    v = copy.deepcopy(base); v["rules"][0]["who"] = "King"; variants.append(v)
    v = copy.deepcopy(base); v["rules"][0]["what"] = " ".join(["word"] * 15); variants.append(v)
    v = copy.deepcopy(base); v["rules"] = v["rules"][:0]; variants.append(v)
    if "\n" in printed.strip("\n"):
        k = printed.index("\n")
        v = copy.deepcopy(base); v["rules"][0]["q"] = printed[k - 10:k + 10]; variants.append(v)
    v = copy.deepcopy(base); v["rules"][0]["q"] = v["rules"][0]["q"].lower() + "?"; variants.append(v)
    keep, caught = DIR, 0
    with tempfile.TemporaryDirectory() as tmp:
        DIR = Path(tmp)
        try:
            for v in variants:
                (DIR / f"{good}.json").write_text(json.dumps(v), encoding="utf8")
                caught += bool(check_file(good, P)[0])
        finally:
            DIR = keep
    return caught, len(variants)


def main(argv):
    prov, P, amend_day = load()
    names = [p["name"] for p in prov]
    out = lambda s="": print(s)
    if argv[:1] == ["--text"]:
        for a in argv[1:]:
            if a not in P:
                out(f"{a}: no such provision"); return 1
            out(f"=== {a} ({P[a]['id']})")
            for k, (x, y) in enumerate(paragraphs(P[a]["printed"])):
                out(f"[{k}] bytes {x}-{y}: {P[a]['printed'][x:y].decode('utf8')}")
        return 0
    partial = "--partial" in argv
    argv = [a for a in argv if a != "--partial"]
    unknown = [a for a in argv if a not in P]
    if unknown:
        out(f"no such provision: {', '.join(unknown)}\n\nRESULT: FAIL")
        return 1
    todo = argv or names
    whole = not argv
    failed = False

    out(f"1. RULE FILES: {len(todo)} provisions to check" + (" (--partial: a missing file is not a failure)" if partial else ""))
    read, missing, total_paras = {}, [], 0
    for a in todo:
        bad, notes, d, spans = check_file(a, P)
        if bad == ["no file"]:
            missing.append(a)
            continue
        np = len(paragraphs(P[a]["printed"]))
        if bad:
            failed = True
            out(f"   FAIL {a}: " + "\n        ".join(bad[:20]) + (f"\n        ... and {len(bad) - 20} more" if len(bad) > 20 else ""))
            continue
        total_paras += np
        read[a] = (d, spans)
        out(f"   OK   {a:12} {len(d['rules']):3} rules, {np:2} of {np:2} paragraphs covered, {len(d.get('doubts', []))} doubts")
        for n in notes:
            out(f"        note: {n}")
    if missing:
        out(f"   {'NOT READ YET' if partial else 'FAIL no file'}: {len(missing)} provisions: {', '.join(missing)}")
        failed |= not partial
    stray = sorted(f.stem for f in DIR.glob("*.json") if f.stem not in P)
    if stray:
        failed = True
        out(f"   FAIL files that are not provisions: {', '.join(stray)}")
    nrules = sum(len(d["rules"]) for d, _ in read.values())
    out(f"   {len(read)} of {len(todo)} provisions read and correct; {nrules} rules; {total_paras} paragraphs, all covered in those provisions")

    out("\n2. SELF TEST: broken rule files must fail")
    caught, total = self_test(P, todo)
    failed |= caught != total or total == 0
    out(f"   {caught} of {total} broken files rejected")

    out("\n3. RULES FOR EACH KIND")
    kinds = Counter(r["k"] for d, _ in read.values() for r in d["rules"])
    for k in KINDS:
        out(f"   {k:14} {kinds[k]:4}")
    who = Counter(r["who"] for d, _ in read.values() for r in d["rules"])
    out("   holders: " + ", ".join(f"{a} {n}" for a, n in who.most_common()))
    doubts = Counter(u["kind"] for d, _ in read.values() for u in d.get("doubts", []))
    out("   doubts: " + (", ".join(f"{k} {n}" for k, n in doubts.most_common()) or "none"))

    out("\n4. IN FORCE TODAY: is the quotation of each rule in the operative text?")
    rows, st = [], Counter()
    for a, (d, spans) in read.items():
        for r, sp in zip(d["rules"], spans):
            s = status(P[a], sp, TODAY)
            # second way: the quoted words must be in the operative text that the engine gives
            now = check.run_edits(P[a]["edits"], TODAY)
            if s == "in force" and (now is None or r["q"].encode("utf8") not in now):
                failed = True
                out(f"   FAIL {a}: the two ways to find 'in force' do not agree for {r['q'][:50]!r}")
            st[s] += 1
            rows.append({"prov": a, "k": r["k"], "who": r["who"], "what": r["what"], "pos": sp[0], "len": sp[1] - sp[0], "today": s})
    for s in ("in force", "superseded", "partly superseded", "repealed"):
        out(f"   {s:18} {st[s]:4}")
    for x in rows:
        if x["today"] != "in force":
            out(f"   {x['today']:18} {x['prov']:8} {x['k']:13} {x['who']}: {x['what']}")

    out("\n5. POWERS OVER TIME: rules of kind power/duty/ban/right whose quoted words are in force on the day")
    days = sorted({P[names[0]]["day"]} | set(amend_day.values()))
    label = {}
    for n, dday in sorted(amend_day.items()):
        label.setdefault(dday, []).append(n)
    table, actors_seen = {}, []
    for dday in days:
        cell = {}
        for a, (d, spans) in read.items():
            for r, sp in zip(d["rules"], spans):
                if r["k"] in COUNTED and status(P[a], sp, dday) == "in force":
                    cell.setdefault(r["who"], dict.fromkeys(COUNTED, 0))[r["k"]] += 1
                    if r["who"] not in actors_seen:
                        actors_seen.append(r["who"])
        table[dday] = cell
    actors = [a for a in ACTORS if a in actors_seen]
    tot = lambda dday, a: sum(table[dday].get(a, {}).values())
    top = sorted(actors, key=lambda a: -max(tot(d_, a) for d_ in days))[:9]
    out("   day       by             " + " ".join(f"{a[:11]:>11}" for a in top) + "       all")
    for dday in days:
        by = "original" if dday == P[names[0]]["day"] and dday not in label else "Am. " + ",".join(map(str, label[dday])) if len(label.get(dday, [])) < 3 else f"Am. {label[dday][0]}-{label[dday][-1]}"
        out(f"   {dday}  {by:13} " + " ".join(f"{tot(dday, a):>11}" for a in top) + f" {sum(tot(dday, a) for a in actors):>9}")
    first, last = days[0], days[-1]
    out("   change from the first day to the last day (power, duty, ban, right):")
    for a in actors:
        x, y = table[first].get(a, dict.fromkeys(COUNTED, 0)), table[last].get(a, dict.fromkeys(COUNTED, 0))
        if x != y:
            out(f"     {a:28} " + ", ".join(f"{k} {x[k]}->{y[k]}" for k in COUNTED if x[k] != y[k]))

    if whole:
        data = {
            "note": "Made by tools/rules.py from data/rules. A rule is counted on a day if all bytes of its quotation are in force on "
                    "that day (text as ratified, minus the words that data/supersession.json strikes). A count is a count of readings; "
                    "it is not a measure of how much power an actor has.",
            "complete": not missing and not failed,
            "not_read_yet": missing,
            "provisions_read": len(read), "rules": nrules, "kinds": {k: kinds[k] for k in KINDS},
            "today": dict(st),
            "counted_kinds": COUNTED,
            "days": [{"day": dday, "amendments": label.get(dday, []),
                      "actors": {a: table[dday][a] for a in ACTORS if a in table[dday]},
                      "total": {k: sum(c[k] for c in table[dday].values()) for k in COUNTED}} for dday in days],
            "not_in_force_today": [x for x in rows if x["today"] != "in force"],
        }
        (ROOT / "data" / "powers.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf8")
        out("\n6. wrote data/powers.json" + (" (partial: some provisions are not read yet)" if missing else ""))
    out("\nRESULT: " + ("FAIL" if failed else "all checks passed"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
