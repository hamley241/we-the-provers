#!/usr/bin/env python3
"""Compare the official list of changed text with our supersession map.

Reads  data/official_changes.json   (passages that official prints mark as changed by an amendment)
       data/supersession.json       (our map: strike / repeal / modified)
       data/supersession_proposed.json (proposed additions; checked, not applied)
       data/witnesses/gpo_hman117.json (if there: the brackets of the GPO print, read from the XML)
Prints which official items the map has, which it does not have, and which map entries have no official support.

Exit status 1 if an official item or a proposed entry does not find its exact words in data/provisions.json.
A difference between the official list and the map is a finding, not a failure.
Usage: python3 -I tools/official.py        Python 3 standard library only.
"""
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check", ROOT / "tools" / "check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)            # the engine: span(), build(), EditError


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def letters(s):
    return re.sub(r"[^0-9a-z]", "", s.lower())


def relation(a, b):
    """a, b: (start, end) byte spans in one provision."""
    if a == b:
        return "same words"
    if a[1] <= b[0] or b[1] <= a[0]:
        return None
    if b[0] <= a[0] and a[1] <= b[1]:
        return "map has fewer words"
    if a[0] <= b[0] and b[1] <= a[1]:
        return "map has more words"
    return "overlap"


def trim(t, sp):
    """The span without the punctuation and white space at its two ends."""
    i, j = sp
    while i < j and t[i:i + 1] in b" \n,;.:":
        i += 1
    while j > i and t[j - 1:j] in b" \n,;.:":
        j -= 1
    return i, j


def main():
    prov = load("provisions.json")["provisions"]
    text = {p["name"]: p["text"].encode() for p in prov}
    amend_day = {int(p["name"][2:]): p["day"] for p in prov if p["name"].startswith("am")}
    smap = load("supersession.json")
    off = load("official_changes.json")
    failed = False

    # spans of the map entries, in the text as ratified
    entries = []
    for k, e in enumerate(smap["entries"]):
        if e["kind"] not in ("strike", "repeal", "modified"):
            continue
        if e["kind"] == "repeal":
            sp = (0, len(text[e["in"]]))
        else:
            sp = trim(text[e["in"]], check.span(text[e["in"]], e["from"].encode(), e["through"].encode(), f"map entry {k}"))
        entries.append({"k": k, "e": e, "span": sp, "support": []})

    print(f"1. OFFICIAL ITEMS: {len(off['items'])} from {len(off['sources'])} sources; each must find its exact words")
    items = []
    for it in off["items"]:
        t = text.get(it["provision"])
        try:
            if t is None:
                raise check.EditError(f"{it['id']}: no provision {it['provision']}")
            sp = check.span(t, it["words_start"].encode(), it["words_end"].encode(), it["id"])
            sp = (0, len(t)) if it.get("whole_provision") else trim(t, sp)
        except check.EditError as err:
            failed = True
            print(f"   FAIL {err}")
            continue
        items.append(dict(it, span=sp))
    print(f"   {len(items)} of {len(off['items'])} located")

    # the GPO items must agree with the brackets that tools/collate.py read from the XML
    g = ROOT / "data" / "witnesses" / "gpo_hman117.json"
    if g.exists():
        br = json.loads(g.read_text(encoding="utf-8")).get("bracketed_passages", [])
        ok = 0
        for it in items:
            if it["source"] != "gpo":
                continue
            hit = any(b["provision"] == it["provision"] and letters(b["start"]).startswith(letters(it["words_start"])[:25])
                      for b in br)
            ok += hit
            if not hit:
                failed = True
                print(f"   FAIL {it['id']}: the XML has no bracket that starts with these words in {it['provision']}")
        used = {(b["provision"], letters(b["start"])[:25]) for b in br}
        listed = {(it["provision"], letters(it["words_start"])[:25]) for it in items if it["source"] == "gpo"}
        extra = [b for b in br if (b["provision"], letters(b["start"])[:25]) not in listed]
        print(f"   GPO: {ok} items agree with the {len(br)} long brackets in the XML; brackets not in the list: {len(extra)}")
        for b in extra:
            failed = True
            print(f"   FAIL bracket not in the list: {b['provision']} {b['start']!r}")

    print("\n2. EACH OFFICIAL ITEM against the map")
    print(f"   {'id':4} {'source':8} {'in':6} {'by':>3}  {'status':42} words (punctuation at the ends is not compared)")
    summary = {"has": 0, "has, other extent": 0, "missed": 0, "no amendment": 0}
    rows = []
    for it in items:
        same = [x for x in entries if x["e"]["in"] == it["provision"]]
        rel = [(x, relation(x["span"], it["span"])) for x in same]
        rel = [(x, r) for x, r in rel if r]
        by = it["changed_by"]
        if by is None:
            status, key = "no amendment (ends by its own words)", "no amendment"
        else:
            hit = [(x, r) for x, r in rel if x["e"]["by"] == by]
            if hit:
                x, r = hit[0]
                for x2, _ in hit:
                    x2["support"].append(it["id"])
                status = f"map has it: {x['e']['kind']}, {r}"
                key = "has" if r == "same words" else "has, other extent"
            else:
                status, key = "NOT in the map", "missed"
        summary[key] += 1
        rows.append((it, status, key))
        words = it["words_start"] if it["words_start"] == it["words_end"] else it["words_start"][:28] + " ... " + it["words_end"][-24:]
        print(f"   {it['id']:4} {it['source']:8} {it['provision']:6} {str(by or '-'):>3}  {status:42} {words}")

    print("\n3. BY PASSAGE (provision + amendment): which sources mark it, and the map")
    groups = {}
    for it, status, key in rows:
        groups.setdefault((it["provision"], it["changed_by"]), []).append((it, key))
    n_has = n_miss = n_none = 0
    order = [p["name"] for p in prov]
    for (pv, by), lst in sorted(groups.items(), key=lambda kv: (order.index(kv[0][0]), kv[0][1] or 0)):
        srcs = ",".join(sorted({it["source"] for it, _ in lst}))
        keys = {k for _, k in lst}
        if "no amendment" in keys:
            n_none += 1
            st = "outside the map (no amendment)"
        elif keys & {"has", "has, other extent"}:
            n_has += 1
            st = "in the map" + ("" if "has" in keys else " (other extent)")
        else:
            n_miss += 1
            st = "NOT in the map"
        print(f"   {pv:6} by {str(by or '-'):>2}  {srcs:22} {st}")
    print(f"   passages: {len(groups)}; in the map {n_has}; not in the map {n_miss}; no amendment {n_none}")

    print("\n4. MAP ENTRIES and their official support")
    unsupported = 0
    for x in entries:
        e = x["e"]
        words = "(full provision)" if e["kind"] == "repeal" else e["from"].strip()[:44]
        sup = ",".join(x["support"]) or "NO OFFICIAL SUPPORT"
        unsupported += not x["support"]
        print(f"   {e['kind']:8} {e['in']:6} by {e['by']:2}  {sup:26} {words}")
    print(f"   entries: {len(entries)}; with official support {len(entries) - unsupported}; without {unsupported}")

    print("\n5. PROPOSED ADDITIONS (data/supersession_proposed.json): the span rule of tools/check.py")
    f = ROOT / "data" / "supersession_proposed.json"
    n_prop = 0
    if f.exists():
        prop = json.loads(f.read_text(encoding="utf-8"))
        n_prop = len(prop["entries"])
        both = dict(smap, entries=smap["entries"] + [{k: e[k] for k in ("kind", "in", "by", "sec", "from", "through", "why") if k in e}
                                                   for e in prop["entries"]])
        try:
            P = check.build(prov, both, amend_day)
            bad = [n for n, s in P.items() if check.run_edits(s["edits"]) != s["now"]]
            if bad:
                raise check.EditError(f"replay fails for {bad}")
            for e in prop["entries"]:
                print(f"   OK   {e['kind']} {e['in']} by {e['by']}: {e['from'][:50]!r} ... {e['through'][-30:]!r}")
        except check.EditError as err:
            failed = True
            print(f"   FAIL {err}")
        for e in prop.get("not_expressible", []):
            try:
                check.span(text[e["in"]], e["from"].encode(), e["through"].encode(), "not_expressible " + e["in"])
                print(f"   note {e['in']}: words found, but the map has no kind for them ({', '.join(e['official'])})")
            except check.EditError as err:
                failed = True
                print(f"   FAIL {err}")

    print(f"\nSUMMARY: official items {len(items)}: map has {summary['has']} with the same words, "
          f"{summary['has, other extent']} with another extent, {summary['missed']} not in the map, "
          f"{summary['no amendment']} with no amendment. Passages {len(groups)}: {n_has} in the map, {n_miss} missed, "
          f"{n_none} no amendment. Map entries {len(entries)}: {unsupported} with no official support. "
          f"Proposed additions: {n_prop}.")
    print("\nRESULT: " + ("FAIL" if failed else "all checks passed"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
