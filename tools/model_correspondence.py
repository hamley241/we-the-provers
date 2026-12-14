#!/usr/bin/env python3
"""Compare the Lean model oracle with Python mirrors of the same definitions.

    lake exe model-oracle out.json
    python3 tools/model_correspondence.py out.json

The oracle (`ModelOracle.lean`) computes each directly computable definition of `USC/Model.lean` and
`USC/Model/*.lean` on the grid `model-correspondence-v1`. This tool
computes its own mirror of each definition on its own copy of the grid, and needs exact equality of the rows: no
row missing, no row extra, no duplicate, no different output. It reads no expected answer from the oracle output or
from `data/model_checks.json`. The ribbon theorems for `Article.follows` are found in the Lean sources, as
`tools/cases.py` finds them; their answers are computed from the edit lists of `tools/check.py`.

The `definitions` registry of `data/model_checks.json` must classify each `def`, `abbrev`, `opaque` and named
`instance`, and each `Prop`-valued `inductive`, `structure` and `class` of the model files, at any indentation, by its full name: each one is `differential` (with a mirror here and oracle rows), or is one of the fixed
exclusions in `EXCLUDED`. An unclassified, removed or newly excluded definition is a failure.
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
from leansrc import blank_comments, unread_decls

GRID = "model-correspondence-v1"


# --- the mirrors ---------------------------------------------------------------------------------

def two_thirds(yes, n): return 2 * n <= 3 * yes
def three_fourths(yes, n): return 3 * n <= 4 * yes
def majority(yes, n): return n < 2 * yes
def electors(r, s, d): return r + s + d
def max_elections(served, year): return 1 if 2 * year < served else 2
def tenure(served, year): return served + max_elections(served, year) * (4 * year)
MIN_AGE = {"representative": 25, "senator": 30, "president": 35}


def lit(ends, d):
    b = False
    for p in reversed(ends):
        b = (p <= d) ^ b
    return b


def before1808(y): return y < 1808
def seven_years_after(p): return p + 70000
def in_time(p, q): return q <= seven_years_after(p)
def holds(t, d): return t[0] <= d < t[1]
PROPOSED22, OPERATIVE22 = 19470321, 19510227
def exempt(t): return holds(t, PROPOSED22)
def remainder_applies(t): return exempt(t) and holds(t, OPERATIVE22)
def october_after(r): return (r // 10000 * 10000 + 1015) if r % 10000 < 1015 else ((r // 10000 + 1) * 10000 + 1015)
TRUMAN = {"start": 19450412, "finish": 19530120}
FIRST_NUMBERS = [3, 8, 1, 5, 6, 4, 8, 1, 6, 10, 5, 5, 3]
def allowed(pop, states, house): return 30000 * house <= pop and states <= house
def state_allowed(pop, reps): return 1 <= reps and (reps == 1 or 30000 * reps <= pop)
def total(l): return sum(l)


# Elections: Outcome and AtNoon by stable tags.
def nth(l, i): return l[i] if i < len(l) else 0
def top(l): return max(l, default=0)
def majorities(l, n): return [i for i in range(len(l)) if n < 2 * nth(l, i)]
def leaders(l): return [i for i in range(len(l)) if nth(l, i) == top(l)]
def count12(l, n):
    m = majorities(l, n)
    return {"tag": "elected", "place": m[0]} if len(m) == 1 else {"tag": "house"}
def count_old(l, n):
    if not n < 2 * top(l):
        return {"tag": "house"}
    m = leaders(l)
    return {"tag": "elected", "place": m[0]} if len(m) == 1 else {"tag": "houseTie"}
def above(l, i): return [j for j in range(len(l)) if nth(l, i) < nth(l, j)]
def house_list(l): return [i for i in range(len(l)) if 0 < nth(l, i) and len(above(l, i)) < 3]
def house_chooses(s, p, v): return 2 * s <= 3 * p and s < 2 * v
def senate_chooses(s, p, v): return 2 * s <= 3 * p and s < 2 * v
def at_noon(chosen, vp): return {"tag": "president" if chosen else "vicePresidentElectActs" if vp else "asCongressProvides"}


# Succession: Offices by fields; Phase and Event by stable tags.
def offices(p, v): return {"president": p, "vicePresident": v}
def president_leaves(o): return offices(o["vicePresident"], False)
def confirmed(hy, hn, sy, sn): return hn < 2 * hy and sn < 2 * sy
def fill_vacancy(o, hy, hn, sy, sn):
    return offices(True, True) if o["president"] and not o["vicePresident"] and confirmed(hy, hn, sy, sn) else o
def ph(t, day=None): return {"tag": t} if day is None else {"tag": t, "day": day}
def after_vote(hy, hn, sy, sn): return ph("declaredByOthers") if 2 * hn <= 3 * hy and 2 * sn <= 3 * sy else ph("normal")
def four_days_tick(d): return ph("fourDays", d + 1) if d < 4 else ph("normal")
def congress_tick(d): return ph("congress", d + 1) if d < 21 else ph("normal")
def step(p, e):
    t, et = p["tag"], e["tag"]
    if t == "normal" and et == "presidentUnable": return ph("ownDeclaration")
    if t == "normal" and et == "othersDeclare": return ph("declaredByOthers")
    if t == "ownDeclaration" and et == "presidentAble": return ph("normal")
    if t == "ownDeclaration" and et == "othersDeclare": return ph("declaredByOthers")
    if t == "declaredByOthers" and et == "presidentAble": return ph("fourDays", 0)
    if t == "fourDays" and et == "othersDeclare": return ph("congress", 0)
    if t == "fourDays" and et == "dayPasses": return four_days_tick(p["day"])
    if t == "congress" and et == "vote": return after_vote(e["houseYes"], e["houseN"], e["senateYes"], e["senateN"])
    if t == "congress" and et == "dayPasses": return congress_tick(p["day"])
    return p
def run(p, es):
    for e in es:
        p = step(p, e)
    return p
def acting(p): return p["tag"] != "normal"
def clock_legal(p): return {"fourDays": lambda: p["day"] <= 4, "congress": lambda: p["day"] <= 21}.get(p["tag"], lambda: True)()


# Entrenchment: Feature and the doctrines by constructor name.
FEATURES = ["provisos", "importation", "capitation", "equalSuffrage", "other"]
DOCTRINES = {"words1788": {"importation", "capitation", "equalSuffrage"}, "words1808": {"equalSuffrage"},
             "implied": {"equalSuffrage", "provisos"}, "nothing": set()}
def with_consent(b, d, f): return f in DOCTRINES[d] and not (b and f == "equalSuffrage")


# Presentment: Chamber, Weekday and OtherMeasureKind by stable tags; votes and attempts by fields.
def tg(t): return {"tag": t}
OTHER = {"house": "senate", "senate": "house"}
WEEK = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
def revenue_origin_ok(r, o): return not r or o["tag"] == "house"
def bill_requires_presentment(h, s): return h and s
def other_requires_presentment(k, c, q): return c and not q
def valid_tally(v): return 0 < v["denominator"] and v["yes"] <= v["denominator"]
def passes_two_thirds(v): return valid_tally(v) and 2 * v["denominator"] <= 3 * v["yes"]
def override_approved(o, a):
    return (a["first"]["chamber"]["tag"] == o["tag"] and a["second"]["chamber"]["tag"] == OTHER[o["tag"]]
            and passes_two_thirds(a["first"]) and passes_two_thirds(a["second"]))
def override_complies(o, a):
    return (override_approved(o, a) and a["objectionsEntered"] and a["sentWithObjections"]
            and all(a[h]["yeasAndNays"] and a[h]["namesEntered"] for h in ("first", "second")))
def other_clears(k, c, q, ap, dis, o, a): return not other_requires_presentment(k, c, q) or ap or (dis and override_approved(o, a))
def counted_days_after(w, n): return sum(1 for i in range(1, n + 1) if (WEEK.index(w) + i) % 7 != 0)
def ten_day_deadline(w): return next(n for n in range(30) if counted_days_after(w, n) == 10)
def signature_path(w, x): return x["tag"] == "signed" and x["elapsedCalendarDays"] <= ten_day_deadline(w)
def timely_return(w, x): return x["tag"] == "returnedWithObjections" and x["elapsedCalendarDays"] <= ten_day_deadline(w)
def override_path(w, x, o, a): return timely_return(w, x) and override_approved(o, a)
def lapse_path(w, x, p): return not signature_path(w, x) and not timely_return(w, x) and not p
def bill_outcome(w, x, p, o, a):
    if signature_path(w, x):
        return "lawBySignature"
    if timely_return(w, x):
        return "lawByOverride" if override_approved(o, a) else "notLawReturned"
    return "notLawPreventedReturn" if p else "lawByLapse"
LAW = {"lawBySignature", "lawByOverride", "lawByLapse"}


# Compensation: checkpoints are numbers; the elections are a list that the caller supplies.
COMPENSATION_TIMES = range(9)
COMPENSATION_ELECTION_LISTS = [
    [],
    [0], [1], [2], [3], [4], [5], [6], [7], [8],
    [1, 2], [2, 1], [1, 1], [0, 4],
    [2, 4, 6], [6, 4, 2],
]
def election_intervenes(a, b, e): return a < e <= b
def has_intervening_election(a, b, l): return any(election_intervenes(a, b, e) for e in l)
def clears_twenty_seventh(v, a, b, l): return not v or has_intervening_election(a, b, l)


def follows(edits, s, ends, P):
    """`Article.follows` of USC/Model/Ribbon.lean, on the edit list of `tools/check.py`."""
    on = lambda d: check.run_edits(edits, d)
    return (P(on(s)) == lit(ends, s)
            and all(e["day"] < s or P(on(e["day"])) == lit(ends, e["day"]) for e in edits)
            and all(p <= s or any(e["day"] == p for e in edits) for p in ends))


def ribbon_theorems():
    """(article, words, ends) of each `X.speaks d law!"..." = lit [...] d` theorem in the model sources."""
    STR = r'"((?:[^"\\]|\\.)*)"'
    unlean = lambda s: s.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")
    out = []
    for f in ["USC/Model/Sunsets.lean"]:
        s = (check.ROOT / f).read_text()
        for m in re.finditer(r"theorem (\w+)\s*:\s*(\w+)\.speaks d law!" + STR + r" = lit \[([\d, ]*)\] d", s):
            out.append((m.group(2), unlean(m.group(3)), [int(x) for x in m.group(4).split(",") if x.strip()]))
    return out


# --- the grid ------------------------------------------------------------------------------------

def expected():
    rows = []
    add = lambda d, i, o: rows.append((d, i, o))
    thr = list(range(0, 65)) + [99, 100, 101, 217, 218, 219, 269, 270, 289, 290, 434, 435, 436, 537, 538, 539]
    for name, fn in [("twoThirds", two_thirds), ("threeFourths", three_fourths), ("majority", majority)]:
        for a in thr:
            for b in thr:
                add("Vidhan.US." + name, [a, b], fn(a, b))
    triples = [(a, b, c) for a in range(9) for b in range(9) for c in range(9)] + [(435, 100, 3), (435, 100, 0)]  # (0, 0, 0) is in the cube
    for t in triples:
        add("Vidhan.US.electors", list(t), electors(*t))
    pairs = [(s, y) for s in range(41) for y in range(11)] + [(729, 365), (730, 365), (731, 365), (731, 366), (732, 366), (733, 366)]
    for p in pairs:
        add("Vidhan.US.maxElections", list(p), max_elections(*p))
    for p in pairs:
        add("Vidhan.US.tenure", list(p), tenure(*p))
    for o, v in MIN_AGE.items():
        add("Vidhan.US.minAge", [o], v)

    small = [[]] + [[a] for a in range(5)] + [[a, b] for a in range(5) for b in range(5)] \
        + [[a, b, c] for a in range(5) for b in range(5) for c in range(5)]
    for l in small:
        for d in range(7):
            add("Vidhan.lit", [l, d], lit(l, d))
    ribbons = ribbon_theorems()
    seen = []
    for _, _, ends in ribbons:
        if ends not in seen:
            seen.append(ends)
    for ends in seen:
        for p in ends:
            for d in (p - 1, p, p + 1):
                add("Vidhan.lit", [ends, d], lit(ends, d))
    prov = json.loads((check.ROOT / "data" / "provisions.json").read_text())["provisions"]
    smap = json.loads((check.ROOT / "data" / "supersession.json").read_text())
    amend_day = {int(p["name"][2:]): p["day"] for p in prov if p["name"].startswith("am")}
    P = check.build(prov, smap, amend_day)
    for art, words, ends in ribbons:
        q = words.encode()
        add("Vidhan.Article.follows", [art, words, 0, ends],
            follows(P[art]["edits"], 0, ends, lambda t: t is not None and q in t))

    dates = [0, 19000101, 20000101] + [x for p in (19450412, 19470321, 19510227, 19530120) for x in (p - 1, p, p + 1)]
    tenures = [[s, f] for s in dates for f in dates]
    for y in range(1775, 1811):
        add("Vidhan.US.Sunsets.before1808", [y], before1808(y))
    for p in dates:
        add("Vidhan.US.Sunsets.sevenYearsAfter", [p], seven_years_after(p))
    for p in dates:
        for q in dates:
            add("Vidhan.US.Sunsets.inTime", [p, q], in_time(p, q))
    for t in tenures:
        for d in dates:
            add("Vidhan.US.Sunsets.holds", [t, d], holds(t, d))
    for t in tenures:
        add("Vidhan.US.Sunsets.exempt", [t], exempt(t))
    for t in tenures:
        add("Vidhan.US.Sunsets.remainderApplies", [t], remainder_applies(t))
    for r in [0, 1014, 1015, 1016, 19330123, 19331014, 19331015, 19331016, 99999999]:
        add("Vidhan.US.Sunsets.octoberAfter", [r], october_after(r))
    add("Vidhan.US.Sunsets.proposed22", [], PROPOSED22)
    add("Vidhan.US.Sunsets.operative22", [], OPERATIVE22)
    add("Vidhan.US.Sunsets.truman", [], TRUMAN)

    pops = [0, 1, 29999, 30000, 30001, 59999, 60000, 60001, 1949999, 1950000, 1950001]
    sizes = list(range(16)) + [65]
    for p in pops:
        for s in sizes:
            for h in sizes:
                add("Vidhan.US.Apportionment.Allowed", [p, s, h], allowed(p, s, h))
    for p in pops:
        for r in sizes:
            add("Vidhan.US.Apportionment.StateAllowed", [p, r], state_allowed(p, r))
    add("Vidhan.US.Apportionment.firstNumbers", [], FIRST_NUMBERS)
    for l in small + [FIRST_NUMBERS]:
        add("Vidhan.US.Apportionment.total", [l], total(l))

    E = "Vidhan.US.Elections."
    votes = small + [[269, 269], [270, 268], [99, 84, 41, 37], [10, 9, 8, 8], [10, 10, 9, 8], [73, 73, 65, 64, 1],
                     [73, 72, 65, 64, 2]]
    for l in votes:
        add(E + "top", [l], top(l))
        add(E + "leaders", [l], leaders(l))
        add(E + "houseList", [l], house_list(l))
        for i in range(len(l) + 2):
            add(E + "nth", [l, i], nth(l, i))
            add(E + "above", [l, i], above(l, i))
        for n in list(range(13)) + [138, 261, 538]:
            add(E + "majorities", [l, n], majorities(l, n))
            add(E + "count12", [l, n], count12(l, n))
            add(E + "countOld", [l, n], count_old(l, n))
    for t in [(a, b, c) for a in range(13) for b in range(13) for c in range(13)] + [
            (50, 33, 25), (50, 34, 25), (50, 34, 26), (50, 50, 25), (100, 66, 50), (100, 67, 50), (100, 67, 51), (52, 49, 33)]:
        add(E + "houseChooses", list(t), house_chooses(*t))
        add(E + "senateChooses", list(t), senate_chooses(*t))
    for a in (False, True):
        for b in (False, True):
            add(E + "atNoon", [a, b], at_noon(a, b))

    S = "Vidhan.US.Succession."
    offs = [offices(p, v) for p in (False, True) for v in (False, True)]
    fixed = [(217, 435, 51, 100), (218, 435, 50, 100), (218, 435, 51, 100), (289, 435, 67, 100), (290, 435, 66, 100),
             (290, 435, 67, 100)]
    quads = lambda k: [(a, b, c, e) for a in range(k + 1) for b in range(k + 1) for c in range(k + 1) for e in range(k + 1)]
    phases = [ph("normal"), ph("ownDeclaration"), ph("declaredByOthers")] + [ph("fourDays", d) for d in range(6)] \
        + [ph("congress", d) for d in range(23)]
    vote = lambda a, b, c, e: {"tag": "vote", "houseYes": a, "houseN": b, "senateYes": c, "senateN": e}
    events = [{"tag": t} for t in ("presidentUnable", "presidentAble", "othersDeclare", "dayPasses")] \
        + [vote(0, 435, 0, 100), vote(289, 435, 67, 100), vote(290, 435, 66, 100), vote(290, 435, 67, 100)]
    lists = [[]] + [[a] for a in events] + [[a, b] for a in events for b in events] \
        + [[a, b, c] for a in events for b in events for c in events]
    for o in offs:
        add(S + "presidentLeaves", [o], president_leaves(o))
    for t in quads(5) + fixed:
        add(S + "confirmed", list(t), confirmed(*t))
    for o in offs:
        for t in quads(5) + fixed:
            add(S + "fillVacancy", [o] + list(t), fill_vacancy(o, *t))
    for t in quads(8) + fixed:
        add(S + "afterVote", list(t), after_vote(*t))
    for d in range(7):
        add(S + "fourDaysTick", [d], four_days_tick(d))
    for d in range(24):
        add(S + "congressTick", [d], congress_tick(d))
    for p in phases:
        add(S + "acting", [p], acting(p))
        add(S + "clockLegal", [p], clock_legal(p))
        for e in events:
            add(S + "step", [p, e], step(p, e))
        for es in lists:
            add(S + "run", [p, es], run(p, es))

    N = "Vidhan.US.Entrenchment."
    for f in FEATURES:
        add(N + "whole", [f], True)
        add(N + "ruin", [f], False)
        for d, protected in DOCTRINES.items():
            add(N + d, [f], f in protected)
    for b in (False, True):
        for d in DOCTRINES:
            for f in FEATURES:
                add(N + "withConsent", [b, d, f], with_consent(b, d, f))

    P = "Vidhan.US.Presentment."
    B = (False, True)
    chambers = [tg("house"), tg("senate")]
    kinds = [tg("order"), tg("resolution"), tg("vote")]
    def cv(c, y, d, yn=True, ne=True):
        return {"chamber": tg(c), "yes": y, "denominator": d, "yeasAndNays": yn, "namesEntered": ne}
    def att(f, s, oe=True, sw=True): return {"first": f, "second": s, "objectionsEntered": oe, "sentWithObjections": sw}
    tallies = [(y, d) for y in range(5) for d in range(5)] + [(66, 100), (67, 100), (68, 100), (289, 435), (290, 435), (291, 435)]
    def curated(o):
        x = OTHER[o]
        return [att(cv(o, 30, 45), cv(x, 66, 99)),
                att(cv(o, 30, 45, yn=False), cv(x, 66, 99)), att(cv(o, 30, 45, ne=False), cv(x, 66, 99)),
                att(cv(o, 30, 45), cv(x, 66, 99, yn=False)), att(cv(o, 30, 45), cv(x, 66, 99, ne=False)),
                att(cv(o, 30, 45), cv(x, 66, 99), oe=False), att(cv(o, 30, 45), cv(x, 66, 99), sw=False),
                att(cv(o, 29, 45), cv(x, 66, 99)), att(cv(o, 30, 45), cv(x, 65, 99)),
                att(cv(o, 0, 0), cv(x, 66, 99)), att(cv(o, 46, 45), cv(x, 66, 99)),
                att(cv(o, 30, 45), cv(x, 0, 0)), att(cv(o, 30, 45), cv(x, 100, 99)),
                att(cv(x, 30, 45), cv(o, 66, 99)), att(cv(o, 30, 45), cv(o, 66, 99)), att(cv(x, 30, 45), cv(x, 66, 99))]
    cur = [(tg(o), a) for o in ("house", "senate") for a in curated(o)]
    cross = [(o, att(cv(c1["tag"], y1, d1), cv(c2["tag"], y2, d2)))
             for o in chambers for c1 in chambers for c2 in chambers for y1, d1 in tallies for y2, d2 in tallies]
    for c in chambers:
        add(P + "Chamber.other", [c], tg(OTHER[c["tag"]]))
    for i, w in enumerate(WEEK):
        add(P + "Weekday.next", [tg(w)], tg(WEEK[(i + 1) % 7]))
    for r in B:
        for o in chambers:
            add(P + "revenueOriginOK", [r, o], revenue_origin_ok(r, o))
    for h in B:
        for s in B:
            add(P + "billRequiresPresentment", [h, s], bill_requires_presentment(h, s))
    for k in kinds:
        for c in B:
            for q in B:
                add(P + "otherMeasureRequiresPresentment", [k, c, q], other_requires_presentment(k, c, q))
    for y, d in tallies:
        add(P + "validTally", [cv("house", y, d)], valid_tally(cv("house", y, d)))
    for y, d in tallies:
        add(P + "passesTwoThirds", [cv("house", y, d)], passes_two_thirds(cv("house", y, d)))
    for o, a in cross + cur:
        add(P + "overrideApproved", [o, a], override_approved(o, a))
    for o, a in cur:
        add(P + "overrideProcedureComplies", [o, a], override_complies(o, a))
    for k in kinds:
        for c in B:
            for q in B:
                for ap in B:
                    for dis in B:
                        for o, a in cur:
                            add(P + "otherMeasureClearsArticleI7", [k, c, q, ap, dis, o, a], other_clears(k, c, q, ap, dis, o, a))
    paths = [(tg(o), curated(o)[i]) for o in ("house", "senate") for i in (0, 7, 8, 13, 14, 15)]
    actions = ([tg("noAction")] + [{"tag": "signed", "elapsedCalendarDays": n} for n in range(15)]
               + [{"tag": "returnedWithObjections", "elapsedCalendarDays": n} for n in range(15)])
    outcomes = ["lawBySignature", "lawByOverride", "lawByLapse", "notLawReturned", "notLawPreventedReturn"]
    for w in WEEK:
        add(P + "tenDayDeadline", [tg(w)], ten_day_deadline(w))
    for w in WEEK:
        for n in range(15):
            add(P + "countedDaysAfter", [tg(w), n], counted_days_after(w, n))
    for w in WEEK:
        for x in actions:
            add(P + "signaturePath", [tg(w), x], signature_path(w, x))
    for w in WEEK:
        for x in actions:
            add(P + "timelyReturn", [tg(w), x], timely_return(w, x))
    for w in WEEK:
        for x in actions:
            for o, a in paths:
                add(P + "overridePath", [tg(w), x, o, a], override_path(w, x, o, a))
    for w in WEEK:
        for x in actions:
            for p in B:
                add(P + "lapsePath", [tg(w), x, p], lapse_path(w, x, p))
    for w in WEEK:
        for x in actions:
            for p in B:
                for o, a in paths:
                    add(P + "outcomeOfPresentedBill", [tg(w), x, p, o, a], tg(bill_outcome(w, x, p, o, a)))
    for b in outcomes:
        add(P + "becomesLaw", [tg(b)], b in LAW)

    C = "Vidhan.US.Compensation."
    for a in COMPENSATION_TIMES:
        for b in COMPENSATION_TIMES:
            for e in COMPENSATION_TIMES:
                add(C + "electionIntervenes", [a, b, e], election_intervenes(a, b, e))
    for a in COMPENSATION_TIMES:
        for b in COMPENSATION_TIMES:
            for l in COMPENSATION_ELECTION_LISTS:
                add(C + "hasInterveningElection", [a, b, l], has_intervening_election(a, b, l))
    for v in B:
        for a in COMPENSATION_TIMES:
            for b in COMPENSATION_TIMES:
                for l in COMPENSATION_ELECTION_LISTS:
                    add(C + "clearsTwentySeventh", [v, a, b, l], clears_twenty_seventh(v, a, b, l))
    return rows


# --- the definition registry ---------------------------------------------------------------------

MODEL_FILES = ["USC/Model.lean"] + sorted(f"USC/Model/{p.name}" for p in (check.ROOT / "USC" / "Model").glob("*.lean"))
# The only definitions that may have a status other than `differential`, and their status. A move of any other
# definition to an excluded status is a failure.
EXCLUDED = {"Vidhan.US.Entrenchment.Lawful": "not_directly_computable",
            "Vidhan.US.Entrenchment.Stands": "not_directly_computable",
            "Vidhan.US.Entrenchment.Reach": "proof_relation",
            "Vidhan.US.Entrenchment.Constitution": "type_abbreviation",
            "Vidhan.US.Entrenchment.Doctrine": "type_abbreviation"}


DECL = re.compile(r"^[ \t]*(?:(?:noncomputable|private|protected|partial|unsafe|@\[[^\]]*\])\s+)*"
                  r"(def|abbrev|inductive|structure|class|instance|opaque)\s+([\w.']+)([^\n]*)$")
SCOPE = re.compile(r"^[ \t]*(namespace|section|mutual|end)\b[ \t]*([\w.']*)")


def scan_model_sources():
    """(file, full name) of each `def`, `abbrev`, `opaque` and named `instance`, and of each `inductive`, `structure`
    and `class` whose type ends in `Prop`, at any indentation, after comments and literals are removed. The full name comes from the open `namespace`s."""
    found = set()
    for f in MODEL_FILES:
        stack = []                                    # (kind, the namespace components it opened)
        for line in blank_comments((check.ROOT / f).read_text()).split("\n"):
            if m := SCOPE.match(line):
                kind, name = m.groups()
                if kind == "end":
                    if stack:
                        stack.pop()
                else:
                    stack.append(name.split(".") if kind == "namespace" and name else [])
                continue
            if m := DECL.match(line):
                kind, name, rest = m.groups()
                if kind in ("inductive", "structure", "class") and not re.search(r"(:|→)\s*Prop\s*(where)?\s*$", rest):
                    continue
                prefix = [] if name.startswith("_root_.") else [c for s in stack for c in s]
                found.add((f, ".".join(prefix + [name.removeprefix("_root_.")])))
    return found


def registry_problems(reg, mirrored, emitted):
    """The faults of the `definitions` registry against the model sources, the Python mirrors and the oracle rows."""
    out = []
    if not isinstance(reg, list) or not reg:
        return ["data/model_checks.json has no `definitions` registry"]
    names = [r.get("name") for r in reg if isinstance(r, dict)]
    for n in sorted({n for n in names if names.count(n) > 1}, key=str):
        out.append(f"the registry has two or more entries for {n}")
    classified = set()
    for r in reg:
        if not isinstance(r, dict) or not isinstance(r.get("name"), str) or not isinstance(r.get("lean_file"), str):
            out.append(f"malformed registry entry {norm(r)[:200]}")
            continue
        n, st = r["name"], r.get("status")
        classified.add((r["lean_file"], n))
        if st == "differential":
            if r.get("output") not in ("decide", "value") or not r.get("grid"):
                out.append(f"{n}: a differential entry needs a grid and an output (decide or value)")
            if n not in mirrored:
                out.append(f"{n} is marked differential but has no Python mirror")
            if n not in emitted:
                out.append(f"{n} is marked differential but the oracle emitted no row for it")
        elif EXCLUDED.get(n) != st:
            out.append(f"{n} has the status {st!r}; only {sorted(EXCLUDED)} may be excluded, each with its fixed status")
        elif not r.get("reason"):
            out.append(f"{n} is excluded with no reason")
    for n in sorted(mirrored - {n for _, n in classified}):
        out.append(f"the Python mirror {n} has no registry entry")
    found = scan_model_sources()
    for f, n in sorted(found - classified):
        out.append(f"{f}: the definition {n} is not classified in the `definitions` registry of data/model_checks.json")
    for f, n in sorted(classified - found):
        out.append(f"{n} ({f}) is in the registry but there is no such definition in the source")
    for f in MODEL_FILES:
        for ln in unread_decls((check.ROOT / f).read_text(), DECL):
            out.append(f"{f}:{ln}: a declaration in a form that this scanner does not read (put the keyword and the name on one line)")
    return out


def norm(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"))


def main():
    errors = []
    def fail(msg):
        errors.append(msg)

    if len(sys.argv) != 2:
        print("usage: model_correspondence.py <oracle.json>")
        print("RESULT: FAIL")
        return 1
    path = Path(sys.argv[1])
    try:
        raw = path.read_text()
    except OSError as e:
        print(f"cannot read {path}: {e}")
        print("RESULT: FAIL")
        return 1
    if not raw.strip():
        print(f"{path} is empty")
        print("RESULT: FAIL")
        return 1
    try:
        doc = json.loads(raw)
    except ValueError as e:
        print(f"{path} is not valid JSON: {e}")
        print("RESULT: FAIL")
        return 1
    # `type(...) is int`: Python counts `true == 1` and `1.0 == 1`
    if (not isinstance(doc, dict) or type(doc.get("schema")) is not int or doc["schema"] != 1
            or doc.get("grid") != GRID or not isinstance(doc.get("rows"), list)):
        print(f"wrong schema or grid: need schema 1 and grid {GRID!r} with a list of rows")
        print("RESULT: FAIL")
        return 1

    exp = {}
    for d, i, o in expected():
        k = norm([d, i])
        if k in exp:
            fail(f"the Python grid has a duplicate: {k}")
        exp[k] = (d, norm(o))
    known = {d for d, _ in exp.values()}

    got = {}
    if not doc["rows"]:
        fail("the oracle has zero rows")
    for n, r in enumerate(doc["rows"]):
        if not (isinstance(r, dict) and set(r) == {"definition", "input", "output"}
                and isinstance(r["definition"], str) and isinstance(r["input"], list)):
            fail(f"row {n} is malformed: {norm(r)[:200]}")
            continue
        if r["definition"] not in known:
            fail(f"row {n}: unknown definition {r['definition']}")
            continue
        k = norm([r["definition"], r["input"]])
        if k in got:
            fail(f"row {n}: duplicate row {k}")
            continue
        got[k] = norm(r["output"])
    for k, (d, o) in exp.items():
        if k not in got:
            fail(f"missing row {k}")
        elif got[k] != o:
            fail(f"different output for {k}: Lean {got[k]}, Python {o}")
    for k in got:
        if k not in exp:
            fail(f"extra row {k}")

    try:
        reg = json.loads((check.ROOT / "data" / "model_checks.json").read_text()).get("definitions")
    except (OSError, ValueError) as e:
        reg = None
        fail(f"cannot read data/model_checks.json: {e}")
    emitted = {json.loads(k)[0] for k in got}
    for p in registry_problems(reg, known, emitted):
        fail(p)
    reg = reg if isinstance(reg, list) else []
    diff = sum(1 for r in reg if isinstance(r, dict) and r.get("status") == "differential")
    defs = sum(1 for r in reg if isinstance(r, dict) and r.get("status") in ("differential", "not_directly_computable"))

    for e in errors[:20]:
        print("  " + e)
    if len(errors) > 20:
        print(f"  ... and {len(errors) - 20} more")
    print(f"{len(got)} oracle rows, {len(exp)} expected rows, {len(known)} definitions, {len(errors)} differences")
    print(f"registry: {diff} of {defs} model defs differentially checked; not directly executable: "
          + ", ".join(r["name"] for r in reg if isinstance(r, dict) and r.get("status") == "not_directly_computable")
          + "; also classified: " + ", ".join(f"{r['name']} ({r['status']})" for r in reg if isinstance(r, dict)
                                              and r.get("status") in ("proof_relation", "type_abbreviation")))
    if errors:
        print("RESULT: FAIL")
        return 1
    print("RESULT: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
