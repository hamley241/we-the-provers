#!/usr/bin/env python3
"""Build launch/index.html, the "We the Provers" launch page: ONE self-contained file.

    python3 -I launch/build.py

Standard library only. Each number and each quotation on the page comes from a data file or a
report at build time; the build stops if a claim of docs/findings.md is no longer true of the data.
Source links and the words of the page are in launch/page.html.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import cases as C  # noqa: E402
import findings as F  # noqa: E402


def load(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def need(cond, why):
    if not cond:
        sys.exit(f"launch/build.py: {why}")


PROV = {p["name"]: p["text"] for p in load("data/provisions.json")["provisions"]}


def quote(name, start, end_mark="."):
    """The sentence of provision `name` that holds `start`, exactly as in data/provisions.json."""
    t = PROV[name]
    need(t.count(start) == 1, f"{start!r} is not in {name} exactly one time")
    i = t.find(start)
    a = max(t.rfind(".", 0, i), t.rfind(";", 0, i)) + 1
    b = t.find(end_mark, i + len(start))
    return t[a:b + 1].strip()


def ten_days():
    W = C.WEEKDAYS
    dl = [min(n for n in range(30) if C.counted_days_after(w, n) == 10) for w in W]
    need(dl == [C.TEN_DAY_DEADLINE[w] for w in W], "the deadline table is not the day the count reaches ten")
    # The plain answer line under the calendar: runs of weekdays with the same deadline, from the table above.
    runs = []
    for w, d in zip(W, dl):
        if runs and runs[-1][1] == d:
            runs[-1][0].append(w.capitalize())
        else:
            runs.append([[w.capitalize()], d])
    need(len(runs) == 2 and runs[0][1] < runs[1][1], f"the deadlines are not two runs of weekdays: {runs}")
    need(sum(len(r[0]) for r in runs) == 7 and min(dl) > 10, "the answer line needs every weekday, and no deadline of 10")
    need(sorted(set(dl)) == [11, 12], f"the deadlines changed: {sorted(set(dl))}")

    def names(ws):
        return f"{ws[0]} to {ws[-1]}" if len(ws) > 3 else ", ".join(ws[:-1]) + " or " + ws[-1]
    (a, x), (b, y) = runs
    answer = f"Presented on a {names(a)}: {x} calendar days. {names(b)}: {y}. Never exactly 10."
    return {"weekdays": [w.capitalize() for w in W], "deadlines": dl, "answer": answer,
            "quote": quote("a1_s7", "If any Bill shall not be returned")}


def cap(x):
    return x[:1].upper() + x[1:]


def bills():
    """The six bills of data/bills/, applied by tools/bills.py exactly as its own report does."""
    import bills as B
    P = B.load()
    charter = load("data/charter.json")
    docs = {t["name"]: t["doc"] for t in charter["tests"]}
    expected = {b["name"]: b["outcome"] for b in load("data/expected.json")["bills"]}
    names = {p["name"]: p["id"] for p in load("data/provisions.json")["provisions"]}
    bs = [load(f"data/bills/{f.name}") for f in sorted((ROOT / "data/bills").glob("*.json"))]
    bs.sort(key=lambda b: (b.get("order", 0), b["name"]))
    need([b["name"] for b in bs] == ["ERA", "ChildLabor", "Corwin", "DCVotingRights", "HypRepeal22", "HypPresidentAge30"],
         f"the bills changed: {[b['name'] for b in bs]}")
    out = []
    for b in bs:
        o, extra = B.outcome(P, charter, b)
        need(o["accepted"] and B.replay_ok(P, b, *extra), f"{b['name']}: the bill is not accepted")
        need(o == expected[b["name"]], f"{b['name']}: the outcome is not the one in data/expected.json")
        a = o["lint"]["article_v"]
        need((a["house"], a["senate"], a["states"]) == ([290, 435], [67, 100], [38, 50])
             and (B.HOUSE, B.SENATE, B.STATES) == (435, 100, 50), f"{b['name']}: the Article V counts changed")
        clauses = []
        for c in b["clauses"]:
            if "create" in c:
                clauses.append({"op": "create", "text": c["text"]})
            elif "repeal" in c:
                clauses.append({"op": "repeal", "prov": names[c["repeal"]],
                                "text": B.state_on(P, b["day"])[c["repeal"]].decode("utf-8")})
            else:
                clauses.append({"op": "strike", "prov": names[c["in"]], "words": c["strike"]})
        hyp = b["kind"] == "hypothetical"
        need(hyp == b["name"].startswith("Hyp") and (hyp or (b["confirmed"] and b.get("proposed"))),
             f"{b['name']}: kind, confirmation or day of proposal")
        out.append({"name": b["name"], "hyp": hyp,
                    "title": cap(re.sub(r"^HYPOTHETICAL: | \((proposed by Congress, \d{4}|made to show the tools)\)$", "", b["title"])),
                    "year": None if hyp else b["proposed"] // 10000, "status": b["status"], "clauses": clauses,
                    "fall": [{"name": n, "doc": docs[n]} for n in o["fall"]],
                    "refs": o["lint"]["refs"], "dangling": [dict(d, target=names[d["target"]]) for d in o["lint"]["dangling"] if d["new"]],
                    "senate_words": a["senate_words"], "equal_suffrage": a["equal_suffrage"],
                    "art5": [a["house"], a["senate"], a["states"]]})
    by = {b["name"]: b for b in out}
    need(all(by[n]["fall"] == [] for n in ("ERA", "ChildLabor", "Corwin")), "a real bill (ERA, Child Labor, Corwin) makes a test fall")
    need([f["name"] for f in by["DCVotingRights"]["fall"]] == ["district_has_electors"]
         and "23rd Amendment" in by["DCVotingRights"]["fall"][0]["doc"], "the DC bill does not give the 23rd-Amendment fall")
    need(len(by["HypRepeal22"]["fall"]) == 2 and len(by["HypPresidentAge30"]["fall"]) == 1, "the hypothetical bills' falls changed")
    need(all(d["repeals"] for b in out for d in b["dangling"]), "a new dangling reference that is not the words of a repeal")
    return {"tests": len(charter["tests"]), "bills": out}


def limits():
    """Numbers of the Limitations list, from the data and from reports/V1.md part 6."""
    v1 = (ROOT / "reports/V1.md").read_text(encoding="utf-8")
    m1 = re.search(r"^- Clear misreading .*?: (\d+) of (\d+)\.$", v1, re.M)
    m2 = re.search(r"^- Not exact, (\d+) of (\d+):$", v1, re.M)
    m3 = re.search(r"Not exact in holder, kind or split: (\d+)% \(95% interval about (\d+)% to (\d+)%\)", v1)
    need(m1 and m2 and m3 and m1.group(2) == m2.group(2), "reports/V1.md: the rules sample lines changed")
    n, bad, mis = int(m2.group(2)), int(m2.group(1)), int(m1.group(1))
    # Wilson 95% interval for bad of n: the report's "about 3% to 19%"
    z, ph = 1.96, bad / n
    c, h = (ph + z * z / (2 * n)) / (1 + z * z / n), z * ((ph * (1 - ph) / n + z * z / (4 * n * n)) ** .5) / (1 + z * z / n)
    need([round(100 * bad / n), round(100 * (c - h)), round(100 * (c + h))] == [int(g) for g in m3.groups()],
         "reports/V1.md: the sample percentages do not follow from the counts")
    smap = load("data/supersession.json")
    import bills as B
    return {"map": len(smap["entries"]), "read": n, "inexact": bad, "misread": mis, "pct": int(m3.group(1)),
            "lo": int(m3.group(2)), "hi": int(m3.group(3)), "house": B.HOUSE, "states": B.STATES}


def house_manual():
    """F1: the three words that the House Manual print leaves out, checked against the collation."""
    want = [("a2_s1", "transmit sealed to the Seat of", "the", "Government of the United States"),
            ("am12", "and", "of", "the number of votes for each"),
            ("am12", "The President of the Senate shall, in", "the", "presence of the Senate")]
    found = [(n, m) for n, m, r in F.word_variants() if r.get("gpo_hman117") == "" and m in ("the", "of")]
    need(sorted(found) == sorted((n, w) for n, _, w, _ in want), f"House Manual omissions changed: {found}")
    where = {"a2_s1": "Article II, Section 1", "am12": "Twelfth Amendment"}
    out = []
    for name, before, word, after in want:
        need(PROV[name].count(f"{before} {word} {after}") == 1, f"{before!r} not in {name}")
        out.append({"where": where[name], "before": before, "word": word, "after": after})
    return out


def copies():
    """F2: word differences between online copies (families, not single sites)."""
    fam = load("data/collation.json")["families"]
    who = {w: f for f, ws in fam.items() for w in ws}
    rows = []
    for name, maj, readings in F.word_variants():
        odd = {w: r for w, r in readings.items() if r != maj and w != "gpo_hman117"}
        if not odd or maj in (".", ", chosen by the Legislature thereof ,") and name != "a1_s3":
            continue
        rows.append((name, maj, odd, sorted({who[w] for w in odd})))
    pick = {"a2_s1": ("Article II, Section 1", "shall not {} an Inhabitant"),
            "a2_s3": ("Article II, Section 3", "Information {} the State of the Union"),
            "am21": ("Twenty-first Amendment, Section 3", "{} article shall be inoperative")}
    out = []
    for name, maj, odd, fams in rows:
        if name not in pick:
            continue
        where, frame = pick[name]
        alt = sorted(set(odd.values()))
        need(len(alt) == 1, f"{name}: more than one other reading")
        clean = lambda s: s.replace(". ", "").strip()
        out.append({"where": where, "most": frame.format(clean(maj)), "variant": frame.format(clean(alt[0])),
                    "copies": len(odd), "families": fams})
    need(len(out) == 3, f"expected 3 word variants for the page, found {len(out)}")
    return out


def proofs():
    lb = (ROOT / "reports/lean-build.md").read_text(encoding="utf-8")
    head = lb.split("##", 1)[0]
    grab = lambda pat: int(re.search(pat, head).group(1))
    src = sum(len(re.findall(r"^\s*(?:private |protected )?theorem ", p.read_text(encoding="utf-8"), re.M))
              for p in (ROOT / "USC").rglob("*.lean"))
    # The record gives no separate expected row count: the oracle compares every row it makes, and a
    # difference in any row is counted in "differences", which must be 0.
    need(grab(r"with (\d+) differences") == 0, "the oracle comparison reports differences")
    commit = re.search(r"State at `([0-9a-f]{7,}|v\d+\.\d+\.\d+)`", head).group(1)
    return {"commit": commit, "statements": grab(r"(\d+) statements"), "files": grab(r"in (\d+) files"),
            "model_checks": grab(r"(\d+) model checks"), "rows": grab(r"(\d+) oracle rows"),
            "definitions": grab(r"for (\d+) definitions"), "differences": grab(r"with (\d+) differences"), "constants": grab(r"\((\d+) theorems examined\)"),
            "source_theorems": src}


ERAS = [  # our grouping of ratification days into periods; a provision falls in the first whose last day is not before its day
    ("1787 text (ratified 1788)", 17880621), ("Bill of Rights, 1791", 17911215), ("1795–1804", 18040615),
    ("Reconstruction, 1865–70", 18700203), ("1913–20", 19200818), ("1933–71", 19710701), ("1992", 19920507)]


def cloth(ow):
    """The cloth: one thread per provision, cut into runs of words by the day each word stops operating.

    Words are counted as in tools/findings.py (operative_words). The engine (tools/check.py build) gives the
    edits; a word stops operating on the day of the splice that removes any byte of it, or of the omit of
    its provision. Notes (modified, expired) keep the words; they are marks, not cuts."""
    import check
    prov = load("data/provisions.json")["provisions"]
    need(all(a[1] < b[1] for a, b in zip(ERAS, ERAS[1:])), "the eras are not in order")
    amend_day = {int(p["name"][2:]): p["day"] for p in prov if p["name"].startswith("am")}
    P = check.build(prov, load("data/supersession.json"), amend_day)
    END = check.END
    tok = re.compile(rb"[A-Za-z0-9'\-]+")
    eras = [lab for lab, _ in ERAS]
    threads, events = [], {}
    for p in prov:
        n, s = p["name"], P[p["name"]]
        b = s["printed"]
        words = [(m.start(), m.end()) for m in tok.finditer(b)]
        dies = [END] * len(b)          # day each byte of the printed text stops operating
        alive = list(range(len(b)))    # printed positions of the bytes of the current text
        ed = s["edits"]
        for k, e in enumerate(ed[1:], 1):
            if e["op"] == "omit":
                gone = sum(1 for a, z in words if min(dies[a:z]) == END)
                for i in alive:
                    dies[i] = e["day"]
                alive = []
            else:
                cut = alive[e["pos"]:e["pos"] + len(e["old"])]
                need(bytes(b[i] for i in cut) == e["old"], f"{n}: the cut words are not the printed words")
                before = sum(1 for a, z in words if min(dies[a:z]) < END)
                for i in cut:
                    dies[i] = e["day"]
                gone = sum(1 for a, z in words if min(dies[a:z]) < END) - before
                alive = alive[:e["pos"]] + alive[e["pos"] + len(e["old"]):]
            need(k + 1 < len(ed) and ed[k + 1]["day"] == e["day"] or check.run_edits(ed, e["day"]) == (bytes(b[i] for i in alive) if alive else None),
                 f"{n}: the cloth does not replay to the engine's text on {e['day']}")
            events.setdefault(e["day"], []).append({"by": e["by"], "op": e["op"], "title": p["title"], "words": gone})
        runs = []
        for a, z in words:
            d = min(dies[a:z])
            if runs and runs[-1][1] == d:
                runs[-1][0] += 1
            else:
                runs.append([1, d])
        marks = []
        for nt in s["notes"]:
            i = b.find(nt["words"])
            need(i >= 0, f"{n}: a note's words are not in the printed text")
            w = [k for k, (a, z) in enumerate(words) if a < i + len(nt["words"]) and z > i]
            marks.append([w[0], len(w), nt["day"], nt["kind"]])
            events.setdefault(nt["day"], []).append({"by": nt["by"], "op": nt["kind"], "title": p["title"], "words": len(w)})
        era = next((k for k, (_, last) in enumerate(ERAS) if p["day"] <= last), None)
        need(era is not None, f"{n}: the day {p['day']} is after the last era")
        need(check.run_edits(s["edits"]) == s["now"], f"{n}: the replay to today is not the engine's text")
        threads.append({"t": p["title"], "d": p["day"], "e": era, "r": runs, "m": marks})
    need(all(any(t["e"] == k for t in threads) for k in range(len(ERAS))), "an era has no provision")
    # the cloth must give the numbers of F4
    W = lambda pred: sum(c for t in threads if pred(t) for c, d in t["r"] if d == END)
    need(W(lambda t: t["e"] == 0) == ow["words_1787_operative"], "cloth: the words of 1787 that operate differ from F4")
    need(sum(c for t in threads if t["e"] == 0 for c, _ in t["r"]) == ow["words_1787"], "cloth: the words of 1787 differ from F4")
    need(W(lambda t: True) == ow["words_operative_today"], "cloth: the operative words today differ from F4")
    a2 = next(t for t in threads if t["t"] == "Article II, Section 1")
    need(sum(c for c, d in a2["r"] if d < END) == dict(ow["largest_cuts"])["a2_s1"], "cloth: the cut of Article II, Section 1 differs")
    days = sorted({t["d"] for t in threads} | set(events))
    edit_days = sorted({t["d"] for t in threads} | {d for d, l in events.items() if any(x["op"] in ("splice", "omit") for x in l)})
    need(edit_days == load("data/agree.json")["change_days"], "cloth: the days of change are not those of data/agree.json")
    return {"eras": eras, "end": END, "threads": threads, "days": days,
            "events": [{"day": d, "list": events.get(d, [])} for d in days]}


def quote_data():
    """The quote checker: each provision as printed, and for each word the day it stops operating and the amendment
    that stops it (the same replay as cloth()). Words are the runs of [A-Za-z0-9'-]; launch/quote.js uses the same."""
    import check
    prov = load("data/provisions.json")["provisions"]
    amend_day = {int(p["name"][2:]): p["day"] for p in prov if p["name"].startswith("am")}
    P = check.build(prov, load("data/supersession.json"), amend_day)
    END = check.END
    tok = re.compile(rb"[A-Za-z0-9'\-]+")
    out = []
    for p in prov:
        n, st = p["name"], P[p["name"]]
        b = st["printed"]
        need(b.decode("utf-8") == p["text"], f"{n}: the printed text is not the text of the provision")
        words = [(m.start(), m.end()) for m in tok.finditer(b)]
        dies, by, op = [END] * len(b), [0] * len(b), [""] * len(b)
        alive = list(range(len(b)))
        for e in st["edits"][1:]:
            if e["op"] == "omit":
                cut = alive
                alive = []
            else:
                cut = alive[e["pos"]:e["pos"] + len(e["old"])]
                need(bytes(b[i] for i in cut) == e["old"], f"{n}: the cut words are not the printed words")
                alive = alive[:e["pos"]] + alive[e["pos"] + len(e["old"]):]
            for i in cut:
                if dies[i] == END:
                    dies[i], by[i], op[i] = e["day"], e["by"], e["op"]
        need(check.run_edits(st["edits"]) == (bytes(b[i] for i in alive) if alive else None), f"{n}: the replay differs")
        runs = []
        for a, z in words:
            k = min(range(a, z), key=lambda i: dies[i])
            r = [dies[k], by[k], op[k]] if dies[k] < END else [END, 0, ""]
            if runs and runs[-1][1:] == r:
                runs[-1][0] += 1
            else:
                runs.append([1] + r)
        notes = []
        for nt in st["notes"]:
            i = b.find(nt["words"])
            need(i >= 0, f"{n}: a note's words are not in the printed text")
            w = [k for k, (a, z) in enumerate(words) if a < i + len(nt["words"]) and z > i]
            notes.append([w[0], len(w), nt["day"], nt["kind"], nt["by"]])
        out.append({"n": n, "t": p["title"], "d": p["day"], "s": p["text"], "r": runs, "m": notes, "c": len(words)})
    return {"end": END, "today": load("data/charter.json")["today"], "p": out}


# Slides after the four findings: stories of the Guided tour (data/tour.json), with the index of the answer sentence
# that states the result. The tour gate (tools/tour.py) must pass, and the facts must equal its mirrors.
TOUR = [("thirteen-block", [2]), ("electors-tie", [0, 2]), ("two-step", [1, 2, 4]), ("many-laws", [4])]


def tour():
    import tour as T
    data, cites, checks = T.load()
    exp = T.expected()
    bad = T.problems(data, cites, checks, T.lean, exp)
    need(not bad, f"the Guided tour gate fails: {bad[:3]}")
    by = {s["id"]: s for s in data["stories"]}
    out = []
    for sid, pick in TOUR:
        s = by[sid]
        f = s["facts"]
        need(f == exp[sid], f"{sid}: the facts are not the values of the mirrors")
        r = lambda t: T.render(t, f)
        need(all(i < len(s["answer"]) for i in pick), f"{sid}: no answer sentence {pick}")
        story = {"id": sid, "title": r(s["title"]), "hook": r(s["hook"]), "result": [r(s["answer"][i]) for i in pick],
                 "answer": [r(a) for a in s["answer"]],
                 "scope": r(s["scope"]), "not": [r(t) for t in s["not_conclude"]],
                 "theorems": [{"name": t["name"], "file": t["file"], "says": r(t["says"])} for t in s["theorems"]],
                 "facts": f}
        need(not T.PH.search(json.dumps({k: v for k, v in story.items() if k != "facts"}, ensure_ascii=False)),
             f"{sid}: a placeholder is not filled")
        out.append(story)
    # the facts that the figures draw
    tb = by["thirteen-block"]["facts"]
    need(tb["states"] - tb["blockers"] == tb["ratify_short"] and tb["ratify_short"] + 1 == tb["ratify_min"], "thirteen-block: the figure does not add up")
    et = by["electors-tie"]["facts"]
    need(2 * et["each_side"] == et["appointed"] and et["majority"] == et["each_side"] + 1 and 2 * et["house_short"] == et["states"],
         "electors-tie: the figure does not add up")
    ts = by["two-step"]["facts"]
    need(ts["steps"] == 2 and ts["words_step1_suffrage"] and ts["words_step2_ruin"] and ts["implied_stands"] and not ts["words_alone_stands"],
         "two-step: the diagram does not match the facts")
    ml = by["many-laws"]["facts"]
    need(ml["enactments"] == list(range(ml["first_law"], ml["last_law"] + 1)) and len(ml["effect_points"]) == len(ml["clear_counts"]),
         "many-laws: the figure does not match the facts")
    return out


def main():
    ow = F.operative_words()
    total, kinds, powers, bans = F.rule_counts()
    days = dict((a, d) for d, a in F.ratification_days())
    rat = {x["amendment"]: x for x in load("data/history/ratifications.json")["amendments"]}
    ky = [n for n in rat[27]["notes"] if "Kentucky" in n]
    need(ky and "Alabama on 5 May 1992" in ky[0] and "two days before" in ky[0], "the Kentucky note of the 27th changed")
    m = load("data/mutation.json")
    v1 = (ROOT / "reports/V1.md").read_text(encoding="utf-8")
    need("Not exact, 4 of 50" in v1, "the rules sample result changed")
    data = {
        "ten": ten_days(), "q": quote_data(), "cloth": cloth(ow), "tour": tour(), "hman": house_manual(), "copies": copies(), "proofs": proofs(),
        "words": {k: ow[k] for k in ("words_1787", "words_1787_operative", "words_operative_today",
                                      "provisions_1787", "provisions_1787_every_word_kept")},
        "cut": {"where": "Article II, Section 1", "words": dict(ow["largest_cuts"])["a2_s1"]},
        "days": [{"n": a, "d": days[a]} for a in sorted(days)],
        "rules": {"total": total, "powers": kinds["power"], "congress": powers["Congress"],
                  "president": powers["President"], "bans": kinds["ban"], "states": bans["States"]},
        "mutants": {"total": m["mutants"], "rejected": m["mutants"] - m["survivors"],
                    "in_force": m["survivors_in_force"], "edits": sum(p["edits"] for p in m["by_provision"])},
        "sample": limits(), "bills": bills(),
        "charter": len(load("data/charter.json")["tests"]),
        "witnesses": len(load("data/collation.json")["witnesses"]),
        "brackets": len(load("data/witnesses/gpo_hman117.json")["bracketed_passages"]),
    }
    need(m["survivors"] == 1, "the mutation survivors changed")
    need(days[27] > 70000 and days[26] == min(days.values()), "the ratification extremes changed")
    page = (ROOT / "launch/page.html").read_text(encoding="utf-8")
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    need(page.count("/*DATA*/null") == 1, "page.html has no data slot")
    out = page.replace("/*DATA*/null", blob)
    qjs = (ROOT / "launch/quote.js").read_text(encoding="utf-8")
    need(out.count("/*QUOTE-JS*/") == 1 and "</script" not in qjs, "page.html has no slot for launch/quote.js")
    out = out.replace("/*QUOTE-JS*/", qjs)
    (ROOT / "launch/index.html").write_text(out, encoding="utf-8")
    print(f"wrote launch/index.html ({len(out):,} bytes)")


if __name__ == "__main__":
    main()
