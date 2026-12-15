#!/usr/bin/env python3
"""Build site/index.html: ONE self-contained file (data, CSS and JavaScript inlined).

    python3 site/build.py          # writes site/index.html
    node tools/agree.mjs --page    # tests the engine and the data that are inside the file

Python 3, standard library only. Nothing is typed in by hand: each number on the page
comes from a data file at build time, or the page computes it from the inlined data with
site/engine.js. Run this again after each change of the data.

Inputs that must be there: data/provisions.json, data/supersession.json, data/charter.json,
data/tour.json, data/model_cites.json, site/engine.js, site/app.js, site/style.css.
Inputs that are read if they are there: data/bills/*.json, data/rules/*.json,
data/powers.json, data/expected.json, data/mutation.json, data/agree.json,
data/collation.json, data/text_patch.json, data/history/*.json, data/deviations.json, reports/*.md
(reports/lean-build.md decides what the page says about the Lean proofs).
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
sys.path.insert(0, str(ROOT / "tools"))
import check  # the Python engine (does not write anything on import)

LIMIT = 1_500_000
notes = []


def load(rel, need=False):
    """A JSON file, or None if it is missing or broken (other agents may still write it)."""
    p = ROOT / rel
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        if need:
            raise
        notes.append(f"not there: {rel}")
    except (ValueError, OSError) as e:
        if need:
            raise
        notes.append(f"not readable: {rel} ({e})")
    return None


def words(b):
    return 0 if b is None else len(b.split())


def text_findings(prov, smap):
    amend_day = {int(p["name"][2:]): p["day"] for p in prov if p["name"].startswith("am")}
    P = check.build(prov, smap, amend_day)
    edits = [e for s in P.values() for e in s["edits"]]
    change = sorted({e["day"] for e in edits})
    printed = sum(words(s["printed"]) for s in P.values())
    struck = sum(words(e["old"]) for e in edits if e["op"] == "splice")
    repealed = sum(words(s["printed"]) for s in P.values() if s["now"] is None)
    per_day = []
    for d in change:
        live = [check.run_edits(s["edits"], d) for s in P.values()]
        per_day.append({"day": d, "provisions": sum(t is not None for t in live), "words": sum(words(t) for t in live)})
    return {
        "provisions": len(prov), "amendments": len(amend_day),
        "words_printed": printed, "words_in_force": sum(words(s["now"]) for s in P.values()),
        "words_struck": struck, "words_repealed": repealed,
        "edits": {op: sum(e["op"] == op for e in edits) for op in ("create", "splice", "omit")},
        "modified": sum(len(s["notes"]) for s in P.values()),
        "entries": len(smap["entries"]),
        "not_in_force": [n for n, s in P.items() if s["now"] is None],
        "per_day": per_day,
        "not_ascii": [n for n, s in P.items() if any(c > 127 for c in s["printed"])],
    }


def expected_findings(x):
    if not x:
        return None
    try:
        kinds = {}
        for v in x["variants"]:
            if not v["outcome"]["accepted"]:
                k = v["outcome"]["error"]["kind"]
                kinds[k] = kinds.get(k, 0) + 1
        return {"bills": len(x["bills"]), "variants": len(x["variants"]),
                "refused": sum(kinds.values()), "accepted": len(x["variants"]) - sum(kinds.values()),
                "kinds": dict(sorted(kinds.items(), key=lambda kv: -kv[1]))}
    except (KeyError, TypeError) as e:
        notes.append(f"data/expected.json: unexpected form ({e})")
        return None


def mutation_findings(m):
    if not m:
        return None
    try:
        return {"mutants": m["mutants"], "survivors": m["survivors"], "survivors_in_force": m["survivors_in_force"],
                "edits": m.get("edits"), "by_mutation": m["by_mutation"],
                "list": [{k: s.get(k) for k in ("prov", "op", "mutation", "in_force", "why")} for s in m.get("list", [])]}
    except (KeyError, TypeError) as e:
        notes.append(f"data/mutation.json: unexpected form ({e})")
        return None


def count_unconfirmed(x):
    if isinstance(x, dict):
        return sum(1 for k, v in x.items() if (k == "confirmed" or k.endswith("_confirmed")) and v is False) + sum(count_unconfirmed(v) for v in x.values())
    if isinstance(x, list):
        return sum(count_unconfirmed(v) for v in x)
    return 0


def history_findings():
    """Short, generic summaries of data/history/*.json. Each field is read defensively."""
    d = ROOT / "data" / "history"
    if not d.is_dir():
        notes.append("not there: data/history")
        return None
    out = []
    for f in sorted(d.glob("*.json")):
        x = load(f"data/history/{f.name}")
        if not isinstance(x, dict):
            continue
        sec = {"file": f"data/history/{f.name}", "note": x.get("note", ""), "sources": [s for s in x.get("sources", []) if isinstance(s, str)],
               "counts": [], "items": [], "unconfirmed": count_unconfirmed(x)}
        for key, v in x.items():
            if isinstance(v, list) and v and all(isinstance(i, dict) for i in v):
                sec["counts"].append([key, len(v)])
                for i in v:
                    label = None
                    if "amendment" in i:
                        label = f"Amendment {i['amendment']}"
                    elif "year" in i:
                        label = f"Election {i['year']}"
                    elif "title" in i:
                        label = str(i["title"])
                    elif "name" in i:
                        label = str(i["name"])
                    if label is None:
                        continue
                    text = None
                    if i.get("explain"):
                        text = str(i["explain"])
                    elif i.get("below_minimum") is True:
                        text = (f"Seated as {i.get('office', '?')} for {i.get('state', '?')} on {i.get('seated', '?')} at "
                                f"{i.get('age_text', str(i.get('age_years', '?')) + ' years')}. The text says {i.get('min_age', '?')}.")
                    elif i.get("am22_exempt"):
                        text = str(i["am22_exempt"])
                    elif key == "unratified" and i.get("status"):
                        text = str(i["status"])
                    if text:
                        sec["items"].append({"label": label, "text": text})
        out.append(sec)
    return out or None


def collation_findings():
    c = load("data/collation.json")
    if not isinstance(c, dict):
        return None
    out = {"note": c.get("note", ""), "summary": c.get("summary") if isinstance(c.get("summary"), dict) else None,
           "witnesses": len(c.get("witnesses", {})) if isinstance(c.get("witnesses"), (dict, list)) else None,
           "families": len(c.get("families", {})) if isinstance(c.get("families"), (dict, list)) else None}
    t = load("data/text_patch.json")
    if isinstance(t, dict) and isinstance(t.get("patches"), list):
        conf = {}
        for p in t["patches"]:
            k = str(p.get("confidence", "?")) if isinstance(p, dict) else "?"
            conf[k] = conf.get(k, 0) + 1
        out["patch"] = {"patches": len(t["patches"]), "by_confidence": conf,
                        "not_proposed": len(t.get("not_proposed", [])) if isinstance(t.get("not_proposed"), list) else None,
                        "note": t.get("note", "")}
    return out


def reports_findings():
    out = []
    d = ROOT / "reports"
    if d.is_dir():
        for f in sorted(d.glob("*.md")):
            try:
                lines = f.read_text(encoding="utf-8").splitlines()
            except OSError:
                continue
            head = next((l.lstrip("# ").strip() for l in lines if l.strip()), "")
            out.append({"file": f"reports/{f.name}", "title": head, "lines": len(lines)})
    return out


def model_mutation_findings():
    """The mutation test of the Lean model: counts from the receipts in reports/model-mutation/."""
    first, run, planted = (load(f"reports/model-mutation/{n}.json") for n in ("first-run", "run", "planted"))
    if not isinstance(run, list):
        return None
    try:
        def uniq(rows):
            return list({r["id"]: r for r in rows}.values())
        by = {}
        for r in uniq(run):
            k = r["by"] if r["result"] == "killed" else "survived"
            by[k] = by.get(k, 0) + 1
        out = {"mutants": len(uniq(run)), "survivors": sum(1 for r in uniq(run) if r["result"] != "killed"), "by": by}
        if isinstance(first, list):
            f = uniq(first)
            out["first"] = {"mutants": len(f), "oracle_only": sum(1 for r in f if r.get("by") == "oracle only"),
                            "oracle_only_defs": sorted({r["def"] for r in f if r.get("by") == "oracle only"})}
        if isinstance(planted, list):
            out["planted"] = {"errors": len(planted), "killed": sum(1 for r in planted if r.get("result") == "killed")}
        return out
    except (KeyError, TypeError) as e:
        notes.append(f"reports/model-mutation: unexpected form ({e})")
        return None


def history_replay_findings():
    """The historical replay: the table of reports/history-replay.md, and the count of examples in USC/Tests/History.lean."""
    md, lean = ROOT / "reports" / "history-replay.md", ROOT / "USC" / "Tests" / "History.lean"
    if not md.exists() or not lean.exists():
        return None
    rows = []
    for line in md.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.startswith("|") else []
        if len(cells) == 3 and cells[0] not in ("Event",) and not set(cells[0]) <= set("-: "):
            rows.append({"event": cells[0], "model": cells[1].replace("`", ""), "result": cells[2]})
    examples = sum(1 for l in lean.read_text(encoding="utf-8").splitlines() if l.startswith("example"))
    return {"checks": examples, "entries": len(rows), "rows": rows}


def tour_quotes(tour, cites):
    """Each quote reference of data/tour.json, resolved through data/model_cites.json: its provision, day and words."""
    by = {}
    for c in cites:
        by.setdefault(f"{c['file']}#{c['name']}", []).append(c)
    out = {}
    for s in tour["stories"]:
        for q in s["quotes"]:
            key = f"{q['file']}#{q['name']}"
            if len(by.get(key, [])) != 1:
                sys.exit(f"data/tour.json: the quote {key} is not exactly one entry of data/model_cites.json")
            c = by[key][0]
            out[key] = {"prov": c["in"], "day": c["day"], "says": c["says"]}
    return out


def main():
    provisions = load("data/provisions.json", need=True)
    smap = load("data/supersession.json", need=True)
    charter = load("data/charter.json", need=True)
    tour = load("data/tour.json", need=True)
    cites = load("data/model_cites.json", need=True)["cites"]
    prov = provisions["provisions"]

    bills = []
    bdir = ROOT / "data" / "bills"
    if bdir.is_dir():
        for f in sorted(bdir.glob("*.json")):
            b = load(f"data/bills/{f.name}")
            if isinstance(b, dict):
                bills.append(b)
    bills.sort(key=lambda b: (b.get("order", 0), b.get("name", "")))

    rules = []
    for p in prov:
        if (ROOT / "data" / "rules" / f"{p['name']}.json").exists():
            r = load(f"data/rules/{p['name']}.json")
            if isinstance(r, dict) and isinstance(r.get("rules"), list):
                rules.append({"prov": p["name"], "rules": r["rules"], "doubts": r.get("doubts", [])})
    if len(rules) != len(prov):
        notes.append(f"rules: {len(rules)} of {len(prov)} provisions have a rule file")

    powers = load("data/powers.json")
    if isinstance(powers, dict) and isinstance(powers.get("days"), list):
        powers = {k: powers.get(k) for k in ("note", "counted_kinds", "days", "rules", "complete")}
    else:
        powers = None

    lean = None
    lb = ROOT / "reports" / "lean-build.md"
    if lb.exists():
        try:
            lean = lb.read_text(encoding="utf-8")[:20000]
        except OSError:
            lean = None

    agree = load("data/agree.json")
    data = {
        "provisions": {"source": provisions.get("source"), "provisions": prov},
        "supersession": {"note": smap.get("note", ""), "entries": smap["entries"]},
        "charter": charter,
        "tour": tour,
        "tour_quotes": tour_quotes(tour, cites),
        "bills": bills,
        "rules": rules,
        "powers": powers,
        "findings": {
            "text": text_findings(prov, smap),
            "expected": expected_findings(load("data/expected.json")),
            "mutation": mutation_findings(load("data/mutation.json")),
            "agree": {"days": len(agree["days"]), "provisions": len(agree["provisions"]), "change_days": len(agree["change_days"])} if isinstance(agree, dict) and "days" in agree else None,
            "history": history_findings(),
            "collation": collation_findings(),
            "reports": reports_findings(),
            "model_mutation": model_mutation_findings(),
            "history_replay": history_replay_findings(),
        },
        "lean": lean,
        "deviations": [{k: d[k] for k in ("id", "prov", "cites", "text_reading", "our_reading", "reason")}
                       | {"defs": d["lean"]["defs"], "file": d["lean"]["file"]}
                       for d in (load("data/deviations.json") or {}).get("deviations", [])],
    }

    engine = (SITE / "engine.js").read_text(encoding="utf-8")
    app = (SITE / "app.js").read_text(encoding="utf-8")
    css = (SITE / "style.css").read_text(encoding="utf-8")
    for name, src in (("engine.js", engine), ("app.js", app)):
        if "</script" in src.lower() or "<!--" in src:
            sys.exit(f"site/{name} has '</script' or '<!--': it cannot be inlined")
    if "/*ENGINE-BEGIN*/" in engine or "/*ENGINE-END*/" in engine:
        sys.exit("site/engine.js must not have the engine markers")
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="description" content="A five-story Guided tour of what Lean proves about the Constitution of the United States, the text on any day, who wrote each word, and a tester for amendment bills. Not official. Not legal advice.">
<title>US Constitution: the text on any day, and an amendment tester</title>
<meta property="og:type" content="website">
<meta property="og:site_name" content="We the Provers">
<meta property="og:title" content="The US Constitution on any day: an explorer, with Lean proofs">
<meta property="og:description" content="Read each provision as it stood on any day from the ninth ratification (21 June 1788), test a proposed amendment, and see what Lean proves about the text.">
<meta property="og:url" content="https://hamley241.github.io/we-the-provers/explorer/">
<meta property="og:image" content="https://hamley241.github.io/we-the-provers/og.png">
<meta name="twitter:card" content="summary_large_image">
<style>
{css}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to the content</a>
<header class="top">
 <div class="brand"><span class="brand-t">US Constitution</span> <span class="brand-s"><a href="https://hamley241.github.io/we-the-provers/">We the Provers</a> · an independent project, not an official text</span></div>
 <nav id="tabs" aria-label="Sections"></nav>
</header>
<main id="main" tabindex="-1">
 <noscript><p class="box">This page needs JavaScript: it runs the engine in your browser. Nothing is sent to a server.</p></noscript>
 <section id="v-tour" class="view" hidden></section>
 <section id="v-read" class="view" hidden></section>
 <section id="v-write" class="view" hidden></section>
 <section id="v-rules" class="view" hidden></section>
 <section id="v-findings" class="view" hidden></section>
 <section id="v-about" class="view" hidden></section>
</main>
<footer class="foot">Not official. Not legal advice. The page works offline: it makes no network request. Copyright © 2026 hamley241, for the original material; Apache License 2.0, given “as is” with no warranty (see LICENSE, and NOTICE for credits). The text of the Constitution is in the public domain.</footer>
<script type="application/json" id="us-data">{blob}</script>
<script type="module">
/*ENGINE-BEGIN*/
{engine}
/*ENGINE-END*/
{app}
</script>
</body>
</html>
"""
    out = SITE / "index.html"
    out.write_text(html, encoding="utf-8")
    size = len(html.encode("utf-8"))
    print(f"site/index.html: {size} bytes ({size / 1024:.0f} KiB). Data {len(blob.encode())} bytes, engine {len(engine.encode())}, app {len(app.encode())}, css {len(css.encode())}.")
    print(f"   {len(prov)} provisions, {len(smap['entries'])} supersession entries, {len(charter['tests'])} tests, {len(bills)} bills, "
          f"{sum(len(r['rules']) for r in rules)} rules, powers table: {'yes' if powers else 'no'}, Lean build report: {'yes' if lean else 'no'}")
    for n in notes:
        print("   note: " + n)
    ok = size <= LIMIT
    if not ok:
        print(f"   FAIL the file is larger than {LIMIT} bytes")
    print("\nRESULT: " + ("all checks passed" if ok else "FAIL"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
