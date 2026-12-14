#!/usr/bin/env python3
"""Runnable support for the Lean models and cases (USC/Model/*.lean, USC/Cases/*.lean).

Lean is not compiled in this workspace. So each Lean fact has a check here:

  1. each `cite` in the Lean files: the engine (tools/check.py) finds the words
     in the operative text on the stated day; data/model_cites.json lists the
     same quotations for the integrator
  2. each `X.speaks DAY "..." = true/false` in the Lean files: the engine agrees
  3. each ribbon `X.speaks d "..." = lit [...] d`: the engine agrees on day 0,
     on each edit day, on the day before and after, and on sample days
  4. each arithmetic theorem: a brute-force check with the name of the theorem
  5. coverage: each `theorem` in the Lean files has a check; a theorem with no
     check is a failure

Usage: python3 tools/cases.py            run the checks
       python3 tools/cases.py --write    write data/model_cites.json from the Lean files, then run
       python3 tools/cases.py --table    also print the table: Lean theorem -> check
       python3 tools/cases.py --write-manifest    write data/model_checks.json (what each check tests), then run
"""
import itertools, json, re, sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
from leansrc import unread_theorems

ROOT = check.ROOT
END = check.END
FILES = ["USC/Model.lean", "USC/Model/Ribbon.lean", "USC/Model/Entrenchment.lean", "USC/Model/Sunsets.lean", "USC/Model/Elections.lean",
         "USC/Model/Succession.lean", "USC/Model/Apportionment.lean", "USC/Model/Presentment.lean", "USC/Model/Compensation.lean",
         "USC/Cases/TenYears.lean",
         "USC/Cases/TwoHundredYears.lean", "USC/Cases/ElectorsTie.lean", "USC/Cases/ThirtyThousand.lean", "USC/Cases/OneShort.lean"]

prov = json.loads((ROOT / "data" / "provisions.json").read_text())["provisions"]
smap = json.loads((ROOT / "data" / "supersession.json").read_text())
amend_day = {int(p["name"][2:]): p["day"] for p in prov if p["name"].startswith("am")}
P = check.build(prov, smap, amend_day)
HIST = ROOT / "data" / "history"


def on(name, day):
    return check.run_edits(P[name]["edits"], day)


def speaks(name, day, words):
    t = on(name, day)
    return t is not None and words.encode() in t


def lit(ends, d):
    """`lit` of USC/Model/Ribbon.lean."""
    b = False
    for p in reversed(ends):
        b = (p <= d) ^ b
    return b


def unlean(s):
    return s.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")


STR = r'"((?:[^"\\]|\\.)*)"'
src = {f: (ROOT / f).read_text() for f in FILES}
short = lambda f: Path(f).stem

results = []      # (key, kind, ok, note)
done = set()


def record(key, kind, ok, note=""):
    results.append((key, kind, bool(ok), note))
    done.add(key)


# ---------- the rules (twins of the Lean definitions) ----------

majority = lambda yes, n: n < 2 * yes
two_thirds = lambda yes, n: 2 * n <= 3 * yes
three_fourths = lambda yes, n: 3 * n <= 4 * yes
max_elections = lambda served, year: 1 if 2 * year < served else 2
tenure = lambda served, year: served + max_elections(served, year) * (4 * year)
electors = lambda representatives, senators, district: representatives + senators + district
MIN_AGE = {"representative": 25, "senator": 30, "president": 35}


def nth(v, i):
    return v[i] if i < len(v) else 0


def count12(votes, n):
    m = [i for i in range(len(votes)) if n < 2 * nth(votes, i)]
    return ("elected", m[0]) if len(m) == 1 else ("house",)


def leaders(votes):
    top = max(votes, default=0)
    return [i for i in range(len(votes)) if votes[i] == top]


def count_old(votes, n):
    top = max(votes, default=0)
    if n < 2 * top:
        l = leaders(votes)
        return ("elected", l[0]) if len(l) == 1 else ("houseTie",)
    return ("house",)


def top(votes):
    return max(votes, default=0)


def above(votes, i):
    return [j for j in range(len(votes)) if nth(votes, i) < nth(votes, j)]


def house_list(votes):
    """`houseList` of USC/Model/Elections.lean."""
    return [i for i in range(len(votes)) if 0 < nth(votes, i) and len(above(votes, i)) < 3]


LISTS = [list(v) for k in range(6) for v in itertools.product(range(6), repeat=k)]   # length 0 to 5, values 0 to 5


house_chooses = lambda states, present, v: 2 * states <= 3 * present and states < 2 * v
senate_chooses = house_chooses


def at_noon(president, vp):
    return "president" if president else ("vicePresidentElectActs" if vp else "asCongressProvides")


# Succession
def president_leaves(o):
    return (o[1], False)


confirmed = lambda hy, hn, sy, sn: hn < 2 * hy and sn < 2 * sy


def fill_vacancy(o, hy, hn, sy, sn):
    return (True, True) if o[0] and not o[1] and confirmed(hy, hn, sy, sn) else o


def after_vote(hy, hn, sy, sn):
    return ("declaredByOthers",) if 2 * hn <= 3 * hy and 2 * sn <= 3 * sy else ("normal",)


def step(p, e):
    k = p[0]
    if k == "normal" and e == ("presidentUnable",): return ("ownDeclaration",)
    if k == "normal" and e == ("othersDeclare",): return ("declaredByOthers",)
    if k == "ownDeclaration" and e == ("presidentAble",): return ("normal",)
    if k == "ownDeclaration" and e == ("othersDeclare",): return ("declaredByOthers",)
    if k == "declaredByOthers" and e == ("presidentAble",): return ("fourDays", 0)
    if k == "fourDays" and e == ("othersDeclare",): return ("congress", 0)
    if k == "fourDays" and e == ("dayPasses",): return ("fourDays", p[1] + 1) if p[1] < 4 else ("normal",)
    if k == "congress" and e[0] == "vote": return after_vote(*e[1:])
    if k == "congress" and e == ("dayPasses",): return ("congress", p[1] + 1) if p[1] < 21 else ("normal",)
    return p


def run(p, es):
    for e in es:
        p = step(p, e)
    return p


acting = lambda p: p[0] != "normal"
DAY, OTH, ABLE, UNABLE = ("dayPasses",), ("othersDeclare",), ("presidentAble",), ("presidentUnable",)
clock_legal = lambda p: p[1] <= 4 if p[0] == "fourDays" else p[1] <= 21 if p[0] == "congress" else True
LEGAL = [("normal",), ("ownDeclaration",), ("declaredByOthers",)] + [("fourDays", d) for d in range(5)] + [("congress", d) for d in range(22)]
KINDS = [UNABLE, ABLE, OTH, DAY, ("vote", 290, 435, 67, 100), ("vote", 0, 435, 0, 100)]     # each kind of event; a vote that passes, one that fails
CONTEST = [OTH, ABLE, OTH, ("vote", 0, 435, 0, 100)]
runs_to = lambda k: (list(es) for n in range(k + 1) for es in itertools.product(KINDS, repeat=n))

# Apportionment
allowed = lambda pop, states, house: 30000 * house <= pop and states <= house
state_allowed = lambda pop, reps: 1 <= reps and (reps == 1 or 30000 * reps <= pop)


def STATE_ALLOCS(total):
    """Splits of `total` into States of 30,000 or more, each with its largest and its smallest allowed members."""
    out = []
    for k in range(1, 6):
        if 30000 * k > total:
            break
        for tilt in range(0, 30000, 7001):
            pops = [30000 + tilt] * (k - 1)
            pops.append(total - sum(pops))
            if min(pops) < 30000:
                continue
            for pick in (lambda p: p // 30000, lambda p: 1):
                st = [(p, pick(p)) for p in pops]
                assert all(state_allowed(s[0], s[1]) for s in st)
                out.append(st)
    return out
FIRST = [3, 8, 1, 5, 6, 4, 8, 1, 6, 10, 5, 5, 3]
POP2020 = 331108434  # 2020 apportionment population (Census Table 1)
needed = lambda n: (3 * n + 3) // 4

# Sunsets
seven_years_after = lambda p: p + 70000
in_time = lambda p, q: q <= seven_years_after(p)
october_after = lambda r: r // 10000 * 10000 + 1015 if r % 10000 < 1015 else (r // 10000 + 1) * 10000 + 1015


# Entrenchment: the general argument, by search over each small constitution
def reach_all(F, limit, D):
    """All constitutions that a sequence of lawful amendments reaches from `whole`."""
    n = len(F)
    whole = tuple([True] * n)
    def lawful(c, c2):
        if not c[limit]:
            return True
        return all(c2[f] for f in range(n) if D[f] and c[f])
    seen, todo = {whole}, [whole]
    while todo:
        c = todo.pop()
        for c2 in itertools.product([False, True], repeat=n):
            if c2 not in seen and lawful(c, c2):
                seen.add(c2)
                todo.append(c2)
    return seen


def stands(F, limit, D):
    return all(c[f] for c in reach_all(F, limit, D) for f in range(len(F)) if D[f])


FEAT = ["provisos", "importation", "capitation", "equalSuffrage", "other"]
PROV = 0
words1788 = [f in ("importation", "capitation", "equalSuffrage") for f in FEAT]
words1808 = [f == "equalSuffrage" for f in FEAT]
implied = [f in ("equalSuffrage", "provisos") for f in FEAT]


def general_two_step():
    """stands_iff, two_step, stands_of_protects_limit for each doctrine on 1 to 4 features."""
    ok = True
    for n in range(1, 5):
        F = list(range(n))
        for limit in F:
            for D in itertools.product([False, True], repeat=n):
                R = reach_all(F, limit, D)
                ruin = tuple([False] * n)
                st = all(c[f] for c in R for f in F if D[f])
                if D[limit] and not st: ok = False                       # stands_of_protects_limit
                if not D[limit] and ruin not in R: ok = False            # two_step
                if any(D) and st != D[limit]: ok = False                 # stands_iff
    return ok


# Sunsets: the person of the 22nd Amendment
PROPOSED22, OPERATIVE22 = 19470321, 19510227
holds = lambda t, d: t[0] <= d < t[1]
exempt = lambda t: holds(t, PROPOSED22)
remainder_applies = lambda t: exempt(t) and holds(t, OPERATIVE22)
GRID = sorted({x + k for x in (19450412, PROPOSED22, OPERATIVE22, 19530120) for k in (-1, 0, 1)} | {0, 19000101, 20000101})
TENURES = [(a, b) for a in GRID for b in GRID]


# Presentment: Article I, Section 7. A vote is (chamber, yes, denominator); the records of the vote are left out.
WEEKDAYS = ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
CHAMBERS = ["house", "senate"]
BOOLS = [False, True]
MEASURE_KINDS = ["order", "resolution", "vote"]
PRESENTMENT_TALLIES = [(y, d) for y in range(5) for d in range(5)] + [(66, 100), (67, 100), (68, 100), (289, 435), (290, 435), (291, 435)]
PRESENTMENT_VOTES = [(c,) + t for c in CHAMBERS for t in PRESENTMENT_TALLIES]   # no tuple target: ast.unparse differs on 3.9
TEN_DAY_DEADLINE = {"sunday": 11, "monday": 11, "tuesday": 11, "wednesday": 12, "thursday": 12, "friday": 12, "saturday": 12}
other_chamber = lambda c: "senate" if c == "house" else "house"
counted_days_after = lambda w, n: sum(1 for i in range(1, n + 1) if (WEEKDAYS.index(w) + i) % 7 != 0)
passes_two_thirds = lambda v: 0 < v[2] and v[1] <= v[2] and 2 * v[2] <= 3 * v[1]
override_approved = lambda o, f, s: f[0] == o and s[0] == other_chamber(o) and passes_two_thirds(f) and passes_two_thirds(s)
override_spelled_out = lambda o, f, s: (f[0] == o and s[0] == other_chamber(o) and 0 < f[2] and f[1] <= f[2] and two_thirds(f[1], f[2])
                                        and 0 < s[2] and s[1] <= s[2] and two_thirds(s[1], s[2]))
revenue_origin_ok = lambda r, o: not r or o == "house"
bill_requires_presentment = lambda h, s: h and s
other_requires_presentment = lambda k, c, q: k in MEASURE_KINDS and c and not q
# An action is (kind, elapsed calendar days); "none" is no action. An attempt is (first vote, second vote).
PRESENTMENT_ACTIONS = [("none", 0)] + [(k, n) for k in ("signed", "returned") for n in range(15)]
PRESENTMENT_ATTEMPTS = [(("house", 290, 435), ("senate", 67, 100)), (("house", 289, 435), ("senate", 67, 100)),
                        (("house", 290, 435), ("senate", 66, 100)), (("senate", 67, 100), ("house", 290, 435)),
                        (("senate", 66, 100), ("house", 290, 435)), (("senate", 67, 100), ("house", 289, 435)),
                        (("senate", 67, 100), ("senate", 67, 100)), (("house", 290, 435), ("house", 290, 435))]
PRESENTMENT_CASES = [(w, a, p, o, t) for w in WEEKDAYS for a in PRESENTMENT_ACTIONS for p in BOOLS for o in CHAMBERS for t in PRESENTMENT_ATTEMPTS]
BILL_OUTCOMES = ["lawBySignature", "lawByOverride", "lawByLapse", "notLawReturned", "notLawPreventedReturn"]
LAW_OUTCOMES = ["lawBySignature", "lawByOverride", "lawByLapse"]
by_deadline = lambda w, a: a[1] <= TEN_DAY_DEADLINE[w]
signature_path = lambda w, a: a[0] == "signed" and by_deadline(w, a)
timely_return = lambda w, a: a[0] == "returned" and by_deadline(w, a)
other_clears = lambda k, c, q, ap, dis, o, f, s: not other_requires_presentment(k, c, q) or ap or (dis and override_approved(o, f, s))
override_path = lambda w, a, o, t: timely_return(w, a) and override_approved(o, t[0], t[1])
lapse_path = lambda w, a, p: not signature_path(w, a) and not timely_return(w, a) and not p
law_by_paths = lambda c: signature_path(c[0], c[1]) or override_path(c[0], c[1], c[3], c[4]) or lapse_path(c[0], c[1], c[2])


def bill_outcome(c):
    """The outcome of a presented bill, from the action and the deadline; it does not use the three path predicates."""
    w, (kind, n), prevents, origin, (first, second) = c
    if kind == "signed" and n <= TEN_DAY_DEADLINE[w]:
        return "lawBySignature"
    if kind == "returned" and n <= TEN_DAY_DEADLINE[w]:
        return "lawByOverride" if override_approved(origin, first, second) else "notLawReturned"
    return "notLawPreventedReturn" if prevents else "lawByLapse"


def outcome_witnesses():
    """Each of the five outcomes and each of the three law paths has a witness in PRESENTMENT_CASES, and the named
    cases give the expected outcome."""
    out = {bill_outcome(c) for c in PRESENTMENT_CASES}
    paths = ([c for c in PRESENTMENT_CASES if signature_path(c[0], c[1])], [c for c in PRESENTMENT_CASES if override_path(c[0], c[1], c[3], c[4])],
             [c for c in PRESENTMENT_CASES if lapse_path(c[0], c[1], c[2])])
    ok, short1, short2 = PRESENTMENT_ATTEMPTS[0], PRESENTMENT_ATTEMPTS[1], PRESENTMENT_ATTEMPTS[2]
    named = [(("wednesday", ("returned", 13), False, "house", ok), "lawByLapse"),               # late return
             (("wednesday", ("returned", 13), True, "house", ok), "notLawPreventedReturn"),
             (("wednesday", ("returned", 12), False, "house", ok), "lawByOverride"),
             (("monday", ("signed", 12), False, "house", ok), "lawByLapse"),                     # late signature
             (("monday", ("signed", 12), True, "house", ok), "notLawPreventedReturn"),
             (("monday", ("signed", 11), True, "house", ok), "lawBySignature"),
             (("friday", ("returned", 3), False, "house", short1), "notLawReturned"),            # first vote fails
             (("friday", ("returned", 3), False, "house", short2), "notLawReturned"),            # second vote fails
             (("friday", ("returned", 3), False, "senate", ok), "notLawReturned"),               # wrong order
             (("sunday", ("none", 0), False, "house", ok), "lawByLapse"),                        # no action
             (("sunday", ("none", 0), True, "house", ok), "notLawPreventedReturn")]
    return (out == set(BILL_OUTCOMES) and all(paths) and all(bill_outcome(c) == o for c, o in named)
            and all(law_by_paths(c) == (o in LAW_OUTCOMES) for c, o in named))


def deadline_is_tenth_counted_day(w):
    """deadline - 1 has nine counted days, the deadline ten, deadline + 1 ten or eleven; no earlier day has ten."""
    d = TEN_DAY_DEADLINE[w]
    return (counted_days_after(w, d - 1) == 9 and counted_days_after(w, d) == 10 and counted_days_after(w, d + 1) in (10, 11)
            and all(counted_days_after(w, n) < 10 for n in range(d)))


# Compensation: the 27th Amendment. Checkpoints are order only; the caller supplies the qualifying elections.
COMPENSATION_TIMES = range(9)
COMPENSATION_ELECTION_LISTS = [[], [0], [1], [2], [3], [4], [5], [6], [7], [8], [1, 2], [2, 1], [1, 1], [0, 4], [2, 4, 6], [6, 4, 2]]
comp_intervenes = lambda a, b, e: a < e and e <= b
comp_has_election = lambda a, b, l: any(comp_intervenes(a, b, e) for e in l)
comp_clears = lambda v, a, b, l: not v or comp_has_election(a, b, l)
COMPENSATION_CASES = [(a, b, l) for a in COMPENSATION_TIMES for b in COMPENSATION_TIMES for l in COMPENSATION_ELECTION_LISTS]
COMPENSATION_ENACTMENT_LISTS = [[a] for a in COMPENSATION_TIMES] + [[a, b] for a in COMPENSATION_TIMES for b in COMPENSATION_TIMES] + [[a, b, c] for a in COMPENSATION_TIMES for b in COMPENSATION_TIMES for c in COMPENSATION_TIMES]


def ymd(n):
    return date(n // 10000, n // 100 % 100, n % 100)


def history():
    E = {e["year"]: e for e in json.loads((HIST / "elections.json").read_text())["elections"]}
    R = json.loads((HIST / "ratifications.json").read_text())
    A = {a["amendment"]: a for a in R["amendments"]}
    PR = json.loads((HIST / "presidents.json").read_text())["presidents"]
    return E, A, R, PR


E, A, RAT, PR = history()
num = lambda iso: int(iso.replace("-", ""))
votes_of = lambda y: sorted(E[y]["president_votes"].values(), reverse=True)

WORDS = {"one": 1, "three": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "ten": 10}


def first_numbers_from_text():
    """Read the thirteen numbers from the words of Article I, Section 2."""
    t = on("a1_s2", 17880621).decode()
    s = t[t.index("the State of New Hampshire shall be entitled to chuse"):t.index("and Georgia three") + len("and Georgia three")]
    return [WORDS[w] for w in re.findall(r"\b(one|three|four|five|six|eight|ten)\b", s)]


N = range(0, 130)

ARITH = {
 # ---- Model ----
 "Model.ratify_50": lambda: all(three_fourths(y, 50) == (38 <= y) for y in range(1000)),
 "Model.ratify_13": lambda: all(three_fourths(y, 13) == (10 <= y) for y in range(1000)),
 "Model.blocking": lambda: all(not three_fourths(y, n) for n in range(200) for y in range(n + 1) if n < 4 * (n - y)),
 "Model.thirteen_block": lambda: not three_fourths(50 - 13, 50) and three_fourths(50 - 12, 50),
 "Model.propose_house": lambda: all(two_thirds(y, 435) == (290 <= y) for y in range(1000)),
 "Model.propose_senate": lambda: all(two_thirds(y, 100) == (67 <= y) for y in range(1000)),
 "Model.convention_50": lambda: all(two_thirds(y, 50) == (34 <= y) for y in range(1000)),
 "Model.one_third_blocks": lambda: all(not two_thirds(y, y + no) for y in range(200) for no in range(200) if y + no < 3 * no),
 "Model.electors_now": lambda: electors(435, 100, 3) == 538,
 "Model.electors_majority": lambda: all(majority(v, 538) == (270 <= v) for v in range(1000)),
 "Model.electors_tie": lambda: 269 + 269 == 538 and not majority(269, 538),
 "Model.one_winner": lambda: all(not (majority(a, n) and majority(b, n)) for n in N for a in range(n + 1) for b in range(n + 1 - a)),
 "Model.house_choice": lambda: all(majority(v, 50) == (26 <= v) for v in range(1000)),
 "Model.house_tie": lambda: 25 + 25 == 50 and not majority(25, 50),
 "Model.house_quorum": lambda: all(two_thirds(q, 50) == (34 <= q) for q in range(1000)),
 "Model.senate_choice": lambda: all(majority(v, 100) == (51 <= v) for v in range(1000)),
 "Model.tenure_le_ten_years": lambda: all(tenure(s, y) <= 10 * y for y in range(200) for s in range(4 * y + 1)),
 "Model.ten_years_possible": lambda: all(tenure(2 * y, y) == 10 * y for y in range(2000)),
 "Model.president_age_is_enough": lambda: all(MIN_AGE[o] <= age for o in MIN_AGE for age in range(150) if MIN_AGE["president"] <= age),
 # ---- Ribbon ----
 "Ribbon.lit_congr": lambda: all(lit(e, d) == lit(e, x) for e in ([], [5], [3, 9], [2, 6, 11]) for d in range(14) for x in range(14)
                                   if all((p <= d) == (p <= x) for p in e)),
 "Ribbon.lit_two": lambda: all(lit([p, q], d) == (p <= d < q) for p in range(12) for q in range(p, 12) for d in range(14)),
 "Ribbon.lit_one": lambda: all(lit([p], d) == (p <= d) for p in range(12) for d in range(14)),
 # ---- Entrenchment ----
 "Entrenchment.stands_of_protects_limit": general_two_step,
 "Entrenchment.two_step": general_two_step,
 "Entrenchment.stands_iff": general_two_step,
 # the Lean proof is a copy of the reference proof; this check models `decide (g != limit)` as the first-step constitution
 "Entrenchment.first_step_looks_harmless": lambda: all(({g: g != l for g in range(n)})[f] is True for n in range(1, 6) for l in range(n) for f in range(n) if f != l),
 "Entrenchment.article_v_never_amended": lambda: len(P["a5"]["edits"]) == 1,
 "Entrenchment.words_alone_fall": lambda: not stands(FEAT, PROV, words1808),
 "Entrenchment.words_alone_fell_before_1808": lambda: not stands(FEAT, PROV, words1788),
 "Entrenchment.words1788_falls_in_two_steps": lambda: words1788[PROV] is False and tuple([False] * len(FEAT)) in reach_all(FEAT, PROV, words1788),
 "Entrenchment.implied_stands": lambda: stands(FEAT, PROV, implied),
 "Entrenchment.first_step_keeps_suffrage": lambda: FEAT.index("equalSuffrage") != PROV,
 "Entrenchment.readings_differ_only_on_the_limit": lambda: all(words1808[i] == implied[i] for i in range(5) if i != PROV) and words1808[PROV] != implied[PROV],
 "Entrenchment.consent_opens_it": lambda: (words1808[3] and not (True and True)) is False,
 "Entrenchment.no_consent_keeps_it": lambda: all((words1808[i] and not (False and FEAT[i] == "equalSuffrage")) == words1808[i] for i in range(5)),
 # ---- Sunsets ----
 "Sunsets.lit_none": lambda: all(not lit([], d) for d in (0, 17880621, END)),
 "Sunsets.limit_1808": lambda: all((y < 1808) == (y <= 1807) for y in range(3000)),
 "Sunsets.twenty_years": lambda: 1788 < 1808 and 1807 < 1808 and not 1808 < 1808 and 1808 - 1788 == 20 and len([y for y in range(1788, 3000) if y < 1808]) == 20,
 "Sunsets.all_four_in_time": lambda: all(in_time(num(A[n]["proposed"]), num(A[n]["completed"])) for n in (18, 20, 21, 22))
     and [(num(A[n]["proposed"]), num(A[n]["completed"])) for n in (18, 20, 21, 22)] == [(19171218, 19190116), (19320302, 19330123), (19330220, 19331205), (19470321, 19510227)]
     and all(ymd(num(A[n]["completed"])) <= ymd(num(A[n]["proposed"])).replace(year=ymd(num(A[n]["proposed"])).year + 7) for n in (18, 20, 21, 22)),
 "Sunsets.nearest_22": lambda: 19510227 - 19470321 == 39906 < 70000 and max((18, 20, 21, 22), key=lambda n: num(A[n]["completed"]) - num(A[n]["proposed"])) == 22,
 "Sunsets.sections_1_2_start": lambda: october_after(19330123) == 19331015,
 "Sunsets.october_is_after": lambda: all(r < october_after(r) for r in list(range(0, 200000)) + [y * 10000 + m * 100 + d for y in range(1788, 2101) for m in range(1, 13) for d in range(1, 32)]),
 "Sunsets.october_within_a_year": lambda: all(october_after(r) <= r + 10000 for r in list(range(0, 200000)) + [y * 10000 + m * 100 + d for y in range(1788, 2101) for m in range(1, 13) for d in range(1, 32)]),
 "Sunsets.days_to_wait": lambda: (31 - 23) + 28 + 31 + 30 + 31 + 30 + 31 + 31 + 30 + 15 == 265 == (date(1933, 10, 15) - date(1933, 1, 23)).days,
 "Sunsets.one_person_both_clauses": lambda: 19450412 <= 19470321 <= 19510227 < 19530120
     and [(num(p["took_office"]), num(p["left_office"])) for p in PR if p["name"] == "Harry S. Truman"] == [(19450412, 19530120)],
 "Sunsets.exempt_unique": lambda: all(not (exempt(t) and exempt(u)) for t in TENURES for u in TENURES if t[1] <= u[0]),
 "Sunsets.exempt_of_holds_both": lambda: all(holds(t, e) for t in TENURES if exempt(t) for d in GRID if holds(t, d) for e in GRID if PROPOSED22 <= e <= d),
 "Sunsets.remainder_needs_both_dates": lambda: all(remainder_applies(t) == (t[0] <= PROPOSED22 and OPERATIVE22 < t[1]) for t in TENURES),
 "Sunsets.truman_exempt": lambda: remainder_applies((19450412, 19530120))
     and [(num(p["took_office"]), num(p["left_office"])) for p in PR if p["name"] == "Harry S. Truman"] == [(19450412, 19530120)]
     and [p["name"] for p in PR if p["left_office"] and remainder_applies((num(p["took_office"]), num(p["left_office"])))] == ["Harry S. Truman"],
 # ---- Elections ----
 "Elections.at_most_one_winner": lambda: all(not (majority(a, n) and majority(b, n)) for n in N for a in range(n + 1) for b in range(n + 1 - a)),
 "Elections.count12_elected_has_majority": lambda: all(majority(nth(list(v), count12(list(v), n)[1]), n)
     for k in range(5) for v in itertools.product(range(8), repeat=k) for n in range(10) if count12(list(v), n)[0] == "elected"),
 "Elections.second_never_wins": lambda: all(not majority(b, n) for n in N for a in range(n + 1) for b in range(min(a, n - a) + 1)),
 "Elections.three_way_no_majority": lambda: all(not majority((n + 2) // 3, n) for n in range(2, 5000)) and majority((1 + 2) // 3, 1),
 "Elections.tie_538": lambda: count12([269, 269], 538) == ("house",) and 269 + 269 == 538,
 "Elections.tie_iff_even": lambda: all(any(a + a == n for a in range(n + 1)) == (n % 2 == 0) for n in range(600)),
 "Elections.examples_majority": lambda: count12([270, 268], 538) == ("elected", 0) and count12([271, 266], 538) == ("elected", 0) and count12([184, 185], 369) == ("elected", 1)
     and votes_of("2000") == [271, 266] and votes_of("1876") == [185, 184] and E["1876"]["electors_appointed"] == 369,
 "Elections.election_1824": lambda: count12([99, 84, 41, 37], 261) == ("house",) and sum([99, 84, 41, 37]) == 261 and not majority(99, 261) and majority(131, 261)
     and not majority(130, 261) and votes_of("1824") == [99, 84, 41, 37] and E["1824"]["electors_appointed"] == 261 and E["1824"]["how"] == "house",
 "Elections.fourth_is_out": lambda: [99, 84, 41, 37][:3] == [99, 84, 41] and 37 < 41 and E["1824"]["president_votes"]["Henry Clay"] == 37,
 "Elections.mem_houseList": lambda: all((i in house_list(v)) == (i < len(v) and 0 < nth(v, i) and len(above(v, i)) < 3) for v in LISTS for i in range(7)),
 "Elections.nth_mem": lambda: all(nth(v, i) in v for v in LISTS for i in range(len(v))),
 "Elections.nth_le_top": lambda: all(nth(v, i) <= top(v) for v in LISTS for i in range(7)),
 "Elections.exists_top": lambda: all(any(nth(v, i) == top(v) for i in range(len(v))) for v in LISTS if v),
 "Elections.top_pos": lambda: all(0 < top(v) for v in LISTS if 0 < sum(v)),
 "Elections.nth_inj": lambda: all(i == j for v in LISTS if len(set(v)) == len(v) for i in range(len(v)) for j in range(len(v)) if nth(v, i) == nth(v, j)),
 "Elections.above_le": lambda: all(len(above(v, j)) <= len(above(v, i)) for v in LISTS for i in range(7) for j in range(7) if nth(v, i) <= nth(v, j)),
 "Elections.above_lt": lambda: all(len(above(v, j)) < len(above(v, i)) for v in LISTS for i in range(7) for j in range(len(v)) if nth(v, i) < nth(v, j)),
 "Elections.houseList_le_three_of_nodup": lambda: all(len(house_list(v)) <= 3 for v in LISTS if len(set(v)) == len(v)),
 "Elections.houseList_up_closed": lambda: all(j in house_list(v) for v in LISTS for i in house_list(v) for j in range(len(v)) if nth(v, i) <= nth(v, j)),
 "Elections.leaders_in_houseList": lambda: all(i in house_list(v) for v in LISTS for i in leaders(v) if 0 < nth(v, i)),
 "Elections.houseList_from_house": lambda: all(house_list(v) for v in LISTS for n in range(13) if count12(v, n) == ("house",) and sum(v) <= n and 0 < sum(v))
     and house_list([0, 0]) == [] and count12([0, 0], 1) == ("house",),
 "Elections.houseList_1824": lambda: house_list([99, 84, 41, 37]) == [0, 1, 2] and votes_of("1824") == [99, 84, 41, 37] and E["1824"]["president_votes"]["Henry Clay"] == 37,
 "Elections.houseList_tie": lambda: house_list([10, 9, 8, 8]) == [0, 1, 2, 3],
 "Elections.two_majorities_possible": lambda: majority(73, 138) and 73 + 73 <= 2 * 138 and majority(6, 10) and 6 + 6 + 6 <= 2 * 10,
 "Elections.four_majorities_impossible": lambda: all(not (majority(a, n) and majority(b, n) and majority(c, n) and majority(e, n))
     for n in range(0, 9) for a in range(2 * n + 1) for b in range(2 * n + 1 - a) for c in range(2 * n + 1 - a - b) for e in range(2 * n + 1 - a - b - c)),
 "Elections.election_1800": lambda: count_old([73, 73, 65, 64, 1], 138) == ("houseTie",) and sum([73, 73, 65, 64, 1]) == 2 * 138 and leaders([73, 73, 65, 64, 1]) == [0, 1]
     and votes_of("1800") == [73, 73, 65, 64, 1] and E["1800"]["electors_appointed"] == 138 and E["1800"]["how"] == "house",
 "Elections.one_vote_less": lambda: count_old([73, 72, 65, 64, 2], 138) == ("elected", 0),
 "Elections.election_1796": lambda: count_old([71, 68, 59, 30, 15, 11, 7, 5, 3, 2, 2, 2, 1], 138) == ("elected", 0) and sum([71, 68, 59, 30, 15, 11, 7, 5, 3, 2, 2, 2, 1]) == 276
     and votes_of("1796") == [71, 68, 59, 30, 15, 11, 7, 5, 3, 2, 2, 2, 1] and E["1796"]["president"] == "John Adams",
 "Elections.no_such_tie_after_1804": lambda: not (73 + 73 <= 138),
 "Elections.house_reads_model": lambda: all(house_chooses(s, p, v) == (two_thirds(p, s) and majority(v, s)) for s in range(60) for p in range(60) for v in range(60)),
 "Elections.house_one_choice": lambda: all(not (house_chooses(s, p, x) and house_chooses(s, p, y)) for s in range(56) for p in range(s + 1) for x in range(p + 1) for y in range(p + 1 - x)),
 "Elections.house_50": lambda: all(house_chooses(50, p, v) == (34 <= p and 26 <= v) for p in range(120) for v in range(120)),
 "Elections.absent_states_do_not_lower_it": lambda: house_chooses(50, 34, 26) and not house_chooses(50, 34, 25),
 "Elections.house_can_deadlock": lambda: not house_chooses(50, 50, 25) and not house_chooses(50, 50, 24) and not house_chooses(50, 50, 20) and 20 + 20 + 10 == 50,
 "Elections.seventeen_states_stop_it": lambda: all(not house_chooses(50, 33, v) for v in range(500)) and 50 - 17 == 33,
 "Elections.house_1801": lambda: not house_chooses(16, 16, 8) and house_chooses(16, 16, 10) and 8 + 6 + 2 == 16 and 10 + 4 + 2 == 16
     and sum(1 for a in RAT["admissions"] if a["date"] <= "1801-02-17") == 16,
 "Elections.house_1825": lambda: house_chooses(24, 24, 13) and not house_chooses(24, 24, 12) and 13 + 7 + 4 == 24
     and sum(1 for a in RAT["admissions"] if a["date"] <= "1825-02-09") == 24,
 "Elections.deadlock_has_an_answer": lambda: all(at_noon(False, vp) != "president" for vp in (False, True)),
 "Elections.vice_president_acts": lambda: at_noon(False, True) == "vicePresidentElectActs",
 "Elections.text_names_no_person": lambda: at_noon(False, False) == "asCongressProvides",
 "Elections.senate_100": lambda: all(senate_chooses(100, p, v) == (67 <= p and 51 <= v) for p in range(200) for v in range(200)),
 "Elections.senate_1837": lambda: senate_chooses(52, 49, 33) and not senate_chooses(52, 49, 16) and not majority(147, 294) and majority(148, 294)
     and E["1836"]["vice_president_votes"]["Richard M. Johnson"] == 147 and E["1836"]["electors_appointed"] == 294
     and 2 * sum(1 for a in RAT["admissions"] if a["date"] <= "1837-02-08") == 52,
 # ---- Succession ----
 "Succession.section_1_leaves_a_vacancy": lambda: all(president_leaves((p, v))[1] is False for p in (False, True) for v in (False, True)),
 "Succession.section_1_gives_a_president": lambda: president_leaves((True, True))[0] is True,
 "Succession.two_vacancies": lambda: president_leaves((True, False)) == (False, False),
 "Succession.no_president_no_nomination": lambda: all(fill_vacancy((False, v), a, b, c, e) == (False, v) for v in (False, True) for a in range(6) for b in range(6) for c in range(6) for e in range(6)),
 "Succession.both_houses_confirm": lambda: confirmed(218, 435, 51, 100) and not confirmed(217, 435, 100, 100) and not confirmed(435, 435, 50, 100),
 "Succession.confirmed_reads_model": lambda: all(confirmed(a, b, c, e) == (majority(a, b) and majority(c, e)) for a in range(9) for b in range(9) for c in range(9) for e in range(9)),
 "Succession.the_two_times": lambda: confirmed(387, 387 + 35, 92, 92 + 3) and confirmed(287, 287 + 128, 90, 90 + 7),
 "Succession.neither_elected": lambda: fill_vacancy(president_leaves(fill_vacancy((True, False), 387, 422, 92, 95)), 287, 415, 90, 97) == (True, True),
 "Succession.fillVacancy_preserves_no_orphan": lambda: all(not fill_vacancy(o, hy, hn, sy, sn)[1] or fill_vacancy(o, hy, hn, sy, sn)[0]
     for o in ((False, False), (True, False), (True, True)) for hy in range(8) for hn in range(8) for sy in range(8) for sn in range(8)),
 "Succession.without_two_thirds_president_resumes": lambda: all(step(("congress", d), ("vote", hy, hn, sy, sn)) == ("normal",)
     for d in (0, 7, 21) for hy in range(12) for hn in range(12) for sy in range(12) for sn in range(12) if not (two_thirds(hy, hn) and two_thirds(sy, sn))),
 "Succession.with_two_thirds_vice_president_continues": lambda: all(step(("congress", d), ("vote", hy, hn, sy, sn)) == ("declaredByOthers",)
     for d in (0, 7, 21) for hy in range(12) for hn in range(12) for sy in range(12) for sn in range(12) if two_thirds(hy, hn) and two_thirds(sy, sn)),
 "Succession.one_house_is_enough": lambda: after_vote(289, 435, 100, 100) == ("normal",) and after_vote(435, 435, 66, 100) == ("normal",) and after_vote(290, 435, 67, 100) == ("declaredByOthers",),
 "Succession.section_3_ends_at_once": lambda: run(("normal",), [UNABLE, ABLE]) == ("normal",),
 "Succession.section_4_does_not_end_at_once": lambda: run(("normal",), [OTH, ABLE]) == ("fourDays", 0),
 "Succession.four_days_no_answer": lambda: run(("fourDays", 0), [DAY] * 4) == ("fourDays", 4) and run(("fourDays", 0), [DAY] * 5) == ("normal",) and step(("fourDays", 4), OTH) == ("congress", 0),
 "Succession.twenty_one_days_no_decision": lambda: run(("congress", 0), [DAY] * 21) == ("congress", 21) and run(("congress", 0), [DAY] * 22) == ("normal",)
     and step(("congress", 21), ("vote", 290, 435, 67, 100)) == ("declaredByOthers",),
 "Succession.longest_without_a_vote": lambda: acting(run(("fourDays", 0), [DAY] * 4 + [OTH] + [DAY] * 21)) and run(("fourDays", 0), [DAY] * 4 + [OTH] + [DAY] * 22) == ("normal",)
     and max(len([1 for i in range(len(seq) + 1) if acting(run(("fourDays", 0), seq[:i]))]) for seq in [[DAY] * a + [OTH] + [DAY] * 40 for a in range(5)] + [[DAY] * 40]) == 1 + 4 + 1 + 21,
 "Succession.run_append": lambda: all(run(p, xs + ys) == run(run(p, xs), ys) for p in LEGAL for xs in runs_to(2) for ys in runs_to(2)),
 "Succession.run_days_normal": lambda: all(run(("normal",), [DAY] * n) == ("normal",) for n in range(80)),
 "Succession.run_days_fourDays": lambda: all(run(("fourDays", d), [DAY] * n) == (("fourDays", d + n) if d + n <= 4 else ("normal",)) for d in range(5) for n in range(80)),
 "Succession.run_days_congress": lambda: all(run(("congress", d), [DAY] * n) == (("congress", d + n) if d + n <= 21 else ("normal",)) for d in range(22) for n in range(80)),
 "Succession.longest_without_a_vote_general": lambda: all(acting(run(("fourDays", 0), [DAY] * four + [OTH] + [DAY] * congress)) == (congress <= 21)
     for four in range(5) for congress in range(80)),
 "Succession.longest_without_a_vote_bound": lambda: all(four + congress <= 25 for four in range(5) for congress in range(80)
     if acting(run(("fourDays", 0), [DAY] * four + [OTH] + [DAY] * congress)))
     and acting(run(("fourDays", 0), [DAY] * 4 + [OTH] + [DAY] * 21)),
 "Succession.step_keeps_clock": lambda: all(clock_legal(step(p, e)) for p in LEGAL for e in KINDS),
 "Succession.run_keeps_clock": lambda: all(clock_legal(run(p, es)) for p in LEGAL for es in runs_to(3)),
 "Succession.run_clock_bounds": lambda: all(clock_legal(step(p, e)) for p in LEGAL for e in KINDS) and all(clock_legal(run(("normal",), es)) for es in runs_to(6)),
 "Succession.can_repeat": lambda: run(("normal",), [OTH, ABLE, OTH, ("vote", 0, 435, 0, 100), OTH]) == ("declaredByOthers",),
 "Succession.contests_return_to_normal": lambda: all(run(("normal",), CONTEST * n) == ("normal",) for n in range(250)),
 "Succession.can_repeat_without_limit": lambda: all(run(("normal",), CONTEST * n + [OTH]) == ("declaredByOthers",) for n in range(250)),
 "Succession.president_can_ask_again": lambda: run(("congress", 3), [("vote", 290, 435, 67, 100), ABLE]) == ("fourDays", 0),
 # ---- Apportionment ----
 "Apportionment.ceiling_never_amended": lambda: all(speaks("a1_s2", d, "shall not exceed one for every thirty Thousand, but each State shall have at Least one Representative")
     for d in [17880621] + [e["day"] for e in P["a1_s2"]["edits"]] + [e["day"] - 1 for e in P["a1_s2"]["edits"][1:]] + [20261211, END]),
 "Apportionment.ceiling": lambda: all((30000 * h <= p) == (h <= p // 30000) for h in range(40) for p in range(0, 1200000, 997)),
 "Apportionment.bounds": lambda: all(allowed(p, s, h) == (s <= h <= p // 30000) for s in range(8) for h in range(30) for p in range(0, 900000, 4999)),
 "Apportionment.every_size_between": lambda: all(allowed(p, s, h) for s in range(8) for p in range(0, 900000, 4999) for h in range(s, p // 30000 + 1)),
 "Apportionment.state_allowed_iff_bounds": lambda: all(state_allowed(p, r) == (1 <= r <= p // 30000) for p in range(30000, 400000, 2999) for r in range(0, 16)),
 "Apportionment.sum_state_ceilings_le_national": lambda: all(sum(x // 30000 for x in ps) <= sum(ps) // 30000
     for ps in [[], [0], [29999, 29999], [59999, 1], [30000] * 5, [45000, 45000, 45000], [i * 7919 % 200000 for i in range(30)]])
     and sum(x // 30000 for x in [45000, 45000]) < sum([45000, 45000]) // 30000,
 "Apportionment.state_total_le_national": lambda: all(sum(s[1] for s in st) <= sum(s[0] for s in st) // 30000
     for total in (30000, 95000, 400000, 1000000) for st in STATE_ALLOCS(total))
     and not (sum(s[1] for s in [(0, 1), (60000, 2)]) <= 60000 // 30000),
 "Apportionment.possible_iff": lambda: all(any(allowed(p, s, h) for h in range(60)) == (30000 * s <= p) for s in range(12) for p in range(0, 500000, 2503)),
 "Apportionment.growth_keeps_it": lambda: all(allowed(p2, s, h) for s in range(5) for h in range(12) for p in range(0, 400000, 9973) for p2 in range(p, 400000, 9973) if allowed(p, s, h)),
 "Apportionment.first_house": lambda: len(FIRST) == 13 and sum(FIRST) == 65 and first_numbers_from_text() == FIRST,
 "Apportionment.first_floor": lambda: all(1 <= r for r in FIRST) and FIRST.count(1) == 2,
 "Apportionment.first_electors": lambda: 2 * len(FIRST) == 26 and sum(FIRST) + 2 * len(FIRST) == 91,
 "Apportionment.first_ceiling": lambda: all(allowed(p, 13, 65) == (1950000 <= p) for p in range(1900000, 2000001, 1)),
 "Apportionment.first_majority": lambda: 65 < 2 * 33 and not 65 < 2 * 32 and 10 + 8 + 8 == 26 and sorted(FIRST)[-3:] == [8, 8, 10],
 "Apportionment.one_is_always_allowed": lambda: all(state_allowed(p, 1) for p in range(0, 200000, 7)),
 "Apportionment.small_state": lambda: all(state_allowed(p, r) == (r == 1) for p in range(0, 60000, 13) for r in range(6)) and state_allowed(60000, 2),
 "Apportionment.state_most": lambda: all(r <= p // 30000 or r == 1 for p in range(0, 400000, 1009) for r in range(20) if state_allowed(p, r)),
 # ---- TenYears ----
 "TenYears.acting_counts": lambda: max_elections(365 + 366, 365) == 1 and max_elections(365 + 0, 365) == 2 and max_elections(0 + 366, 365) == 2,
 "TenYears.two_years_exactly": lambda: all(max_elections(2 * y, y) == 2 and max_elections(2 * y + 1, y) == 1 for y in range(0, 800)),
 "TenYears.ten_years_is_the_most": lambda: all(tenure(h + a, y) <= 10 * y for y in (1, 2, 7, 365, 366) for h in range(4 * y + 1) for a in range(4 * y + 1 - h))
     and max(tenure(s, 365) for s in range(4 * 365 + 1)) == 3650,
 "TenYears.one_day_more_costs_four_years": lambda: all(tenure(2 * y + 1, y) == 6 * y + 1 for y in range(0, 800)),
 "TenYears.johnson_and_ford": lambda: max_elections(425, 365) == 2 and max_elections(425, 366) == 2 and max_elections(895, 365) == 1 and max_elections(895, 366) == 1
     and (date(1965, 1, 20) - date(1963, 11, 22)).days == 425 and (date(1977, 1, 20) - date(1974, 8, 9)).days == 895
     and [p["took_office"] for p in PR if p["name"] in ("Lyndon B. Johnson", "Gerald Ford")] == ["1963-11-22", "1974-08-09"],
 "TenYears.no_limit_before_1951": lambda: on("am22", 19510226) is None and on("am22", 19510227) is not None,
 # ---- TwoHundredYears ----
 "TwoHundredYears.no_clock_in_27": lambda: all(not speaks("am27", 19920507, w) for w in ("year", "month", "day", "inoperative", "within")),
 "TwoHundredYears.no_clock_in_article_v": lambda: all(not speaks("a5", 19920507, w) for w in ("within", "years", "inoperative")) and speaks("a5", 19920507, "prior to the Year One thousand eight hundred and eight"),
 "TwoHundredYears.only_three_today": lambda: [P[f"am{n}"]["id"] for n in range(1, 28) if speaks(f"am{n}", 20261211, "within seven years")] == ["Amendment XX", "Amendment XXI", "Amendment XXII"],
 "TwoHundredYears.two_hundred_and_two": lambda: (19920507 - 17890925) // 10000 == 202 and (num(A[27]["proposed"]), num(A[27]["completed"])) == (17890925, 19920507)
     and date(1789 + 202, 9, 25) <= date(1992, 5, 7) < date(1789 + 203, 9, 25),
 "TwoHundredYears.would_have_failed": lambda: not in_time(17890925, 19920507) and seven_years_after(17890925) == 17960925,
 "TwoHundredYears.in_force_from": lambda: on("am27", 19920506) is None and speaks("am27", 19920507, "until an election of Representatives shall have intervened"),
 "TwoHundredYears.thirty_eight": lambda: three_fourths(38, 50) and not three_fourths(37, 50) and A[27]["needed"] == 38,
 "TwoHundredYears.the_bar_moved": lambda: three_fourths(9, 11) and not three_fourths(8, 11) and three_fourths(11, 14) and not three_fourths(10, 14) and not three_fourths(6, 14)
     and sum(1 for a in RAT["admissions"] if a["date"] <= "1789-09-25") == 11 and sum(1 for a in RAT["admissions"] if a["date"] <= "1791-12-15") == 14,
 # ---- ElectorsTie ----
 "ElectorsTie.tie": lambda: 435 + 100 + 3 == 538 and 269 + 269 == 538 and not majority(269, 538) and majority(270, 538) and E["2024"]["electors_appointed"] == 538,
 "ElectorsTie.tie_goes_to_the_house": lambda: count12([269, 269], 538) == ("house",),
 "ElectorsTie.even_since_1964": lambda: 538 % 2 == 0 and 537 % 2 == 1 and not any(a + a == 537 for a in range(538)) and E["1960"]["electors_appointed"] == 537
     and all(E[str(y)]["electors_appointed"] == 538 for y in range(1964, 2025, 4)),
 "ElectorsTie.one_elector": lambda: count12([269, 268, 1], 538) == ("house",) and 269 + 268 + 1 == 538,
 "ElectorsTie.appointed_not_voting": lambda: majority(269, 537) and not majority(269, 538) and count12([269, 268], 538) == ("house",)
     and (E["2000"]["electors_appointed"], E["2000"]["electors_voting"]) == (538, 537),
 "ElectorsTie.twenty_six": lambda: all(26 <= v for p in range(80) for v in range(80) if house_chooses(50, p, v)) and house_chooses(50, 50, 26),
 "ElectorsTie.house_tie": lambda: 25 + 25 == 50 and not house_chooses(50, 50, 25) and 25 + 24 + 1 == 50 and not house_chooses(50, 50, 24),
 "ElectorsTie.margin_of_two": lambda: all(y + 2 <= x for x in range(51) for y in range(51 - x) if house_chooses(50, 50, x)),
 "ElectorsTie.then_the_vice_president_elect": lambda: at_noon(False, True) == "vicePresidentElectActs" and senate_chooses(100, 100, 51) and not senate_chooses(100, 100, 50),
 "ElectorsTie.then_a_law": lambda: at_noon(False, False) == "asCongressProvides",
 "ElectorsTie.three_numbers": lambda: majority(270, 538) and majority(26, 50) and majority(51, 100) and not majority(269, 538) and not majority(25, 50) and not majority(50, 100),
 # ---- ThirtyThousand ----
 "ThirtyThousand.eleven_thousand": lambda: POP2020 // 30000 == 11036 and 11000 < POP2020 // 30000,
 "ThirtyThousand.what_the_words_allow": lambda: all(allowed(POP2020, 50, h) == (50 <= h <= 11036) for h in range(0, 12000)),
 "ThirtyThousand.sizes": lambda: allowed(POP2020, 50, 435) and allowed(POP2020, 50, 50) and allowed(POP2020, 50, 11036) and not allowed(POP2020, 50, 11037) and not allowed(POP2020, 50, 49),
 "ThirtyThousand.one_for_each": lambda: POP2020 // 435 == 761168 and 25 * 30000 < POP2020 // 435,
 "ThirtyThousand.how_far": lambda: 11036 == 25 * 435 + 161,
 "ThirtyThousand.per_state_at_most": lambda: all(sum(s[1] for s in st) <= 11036 for st in STATE_ALLOCS(POP2020))
     and sum(s[1] for s in [(0, 1), (POP2020, 11036)]) == 11037,
 "ThirtyThousand.first_house_needed": lambda: allowed(1950000, 13, 65) and not allowed(1949999, 13, 65),
 # ---- OneShort ----
 "OneShort.needed_is_least": lambda: all(three_fourths(needed(n), n) and not three_fourths(needed(n) - 1, n) for n in range(1, 3000))
     and all(needed(n) == min(y for y in range(n + 1) if three_fourths(y, n)) for n in range(1, 300)),
 "OneShort.needed_table": lambda: [needed(n) for n in (13, 14, 15, 17, 18, 36, 37, 48, 50)] == [10, 11, 12, 13, 14, 27, 28, 36, 38]
     and all(a["needed"] == needed(a["states_in_union"]) for a in A.values()),
 "OneShort.new_state_never_helps": lambda: all(three_fourths(y, n) for n in range(120) for y in range(125) if three_fourths(y, n + 1)),
 "OneShort.kentucky": lambda: not three_fourths(10, 14) and three_fourths(11, 14) and not three_fourths(11, 15) and three_fourths(12, 15)
     and [(t["ratified"], t["states_in_union"]) for t in RAT["unratified"][0]["thresholds"]] == [(10, 14), (11, 15)],
 "OneShort.still_pending": lambda: needed(50) == 38 and not three_fourths(11, 50) and 38 - 11 == 27,
 "OneShort.titles_of_nobility": lambda: not three_fourths(12, 17) and three_fourths(13, 17) and not three_fourths(12, 18) and not three_fourths(13, 18) and three_fourths(14, 18)
     and RAT["unratified"][1]["ratified"] == 12,
 "OneShort.fourteenth": lambda: three_fourths(28, 37) and not three_fourths(27, 37) and not three_fourths(26, 37)
     and (A[14]["counts"]["with_rescinded_states"], A[14]["counts"]["without_rescinded_states"], A[14]["states_in_union"]) == (28, 26, 37),
 "OneShort.twelve_days": lambda: three_fourths(26 + 2, 37) and (date(1868, 7, 21) - date(1868, 7, 9)).days == 12,
 "OneShort.fifteenth": lambda: three_fourths(28, 37) and not three_fourths(27, 37) and A[15]["counts"]["without_rescinded_states"] == 27,
 "OneShort.no_word_on_rescission": lambda: all(not speaks("a5", 18680709, w) for w in ("rescind", "withdraw", "revoke", "reconsider")),
 "Entrenchment.provisos_do_not_name_article_v": lambda: not speaks("a5", 17880621, "this Article") and not speaks("a5", 17880621, "fifth Article") and speaks("a5", 17880621, "the first Article"),
 # ---- Presentment ----
 "Presentment.ten_day_deadline_boundary": lambda: len(WEEKDAYS) == 7 and all(deadline_is_tenth_counted_day(w) for w in WEEKDAYS),
 "Presentment.maximum_calendar_deadline": lambda: TEN_DAY_DEADLINE["wednesday"] == 12 and all(TEN_DAY_DEADLINE[w] <= 12 for w in WEEKDAYS)
     and sorted({TEN_DAY_DEADLINE[w] for w in WEEKDAYS}) == [11, 12]
     and [counted_days_after("wednesday", n) for n in (11, 12, 13)] == [9, 10, 11],
 "Presentment.not_always_ten_calendar_days": lambda: [w for w in WEEKDAYS if TEN_DAY_DEADLINE[w] != 10] == WEEKDAYS
     and TEN_DAY_DEADLINE["wednesday"] == 12 and [counted_days_after("wednesday", n) for n in (9, 10, 11)] == [8, 9, 9],
 "Presentment.override_approved_iff": lambda: len(PRESENTMENT_VOTES) == 2 * len(PRESENTMENT_TALLIES) and all(override_approved(o, f, s) == override_spelled_out(o, f, s)
                                                  for o in CHAMBERS for f in PRESENTMENT_VOTES for s in PRESENTMENT_VOTES)
     and override_approved("house", ("house", 290, 435), ("senate", 67, 100)) and override_approved("senate", ("senate", 67, 100), ("house", 290, 435))
     and override_approved("house", ("house", 2, 3), ("senate", 2, 3))
     and not override_approved("house", ("house", 289, 435), ("senate", 67, 100)) and not override_approved("senate", ("senate", 67, 100), ("house", 289, 435))
     and not override_approved("house", ("house", 290, 435), ("senate", 66, 100)) and not override_approved("house", ("house", 1, 3), ("senate", 2, 3))
     and not override_approved("house", ("senate", 67, 100), ("house", 290, 435)) and not override_approved("senate", ("house", 290, 435), ("senate", 67, 100))
     and not override_approved("house", ("house", 0, 0), ("senate", 67, 100)) and not override_approved("house", ("house", 290, 435), ("senate", 0, 0))
     and two_thirds(4, 3) and not override_approved("house", ("house", 4, 3), ("senate", 67, 100))
     and not override_approved("senate", ("senate", 67, 100), ("house", 4, 3)),
 "Presentment.revenue_origin_iff": lambda: all(revenue_origin_ok(True, o) == (o == "house") for o in CHAMBERS)
     and revenue_origin_ok(True, "house") and not revenue_origin_ok(True, "senate"),
 "Presentment.bill_presentment_iff": lambda: all(bill_requires_presentment(h, s) == (h is True and s is True) for h in BOOLS for s in BOOLS),
 "Presentment.other_measure_presentment_iff": lambda: all(other_requires_presentment(k, c, q) == (c is True and q is False)
                                                          for k in MEASURE_KINDS for c in BOOLS for q in BOOLS),
 "Presentment.repassage_needs_disapproval": lambda: all(not other_clears(k, True, False, False, False, o, f, s)
     for k in MEASURE_KINDS for o in CHAMBERS for f in PRESENTMENT_VOTES for s in PRESENTMENT_VOTES)
     and other_clears("resolution", True, False, False, True, "house", ("house", 2, 3), ("senate", 67, 100))
     and not other_clears("resolution", True, False, False, False, "house", ("house", 2, 3), ("senate", 67, 100)),
 "Presentment.outcomes_exhaustive": lambda: all(bill_outcome(c) in BILL_OUTCOMES for c in PRESENTMENT_CASES) and outcome_witnesses(),
 "Presentment.outcomes_exclusive": lambda: len(set(BILL_OUTCOMES)) == len(BILL_OUTCOMES) == 5 and outcome_witnesses(),
 "Presentment.law_iff_three_paths": lambda: len(PRESENTMENT_CASES) == 7 * 31 * 2 * 2 * 8
     and all((bill_outcome(c) in LAW_OUTCOMES) == law_by_paths(c) for c in PRESENTMENT_CASES) and outcome_witnesses(),
 # ---- Compensation ----
 "Compensation.varying_law_clears_iff": lambda: len(COMPENSATION_CASES) == 9 * 9 * 16
     and all(comp_clears(True, *c) == any(c[0] < e <= c[1] for e in c[2]) for c in COMPENSATION_CASES)
     and any(comp_clears(True, *c) for c in COMPENSATION_CASES) and not all(comp_clears(True, *c) for c in COMPENSATION_CASES)
     and comp_clears(True, 1, 4, [2]) and comp_clears(True, 1, 4, [4]) and comp_clears(True, 1, 4, [6, 4, 2])
     and not comp_clears(True, 1, 4, [1]) and not comp_clears(True, 1, 4, [0]) and not comp_clears(True, 1, 4, [5]) and not comp_clears(True, 1, 4, []),
 "Compensation.nonvarying_clause_no_bar": lambda: all(comp_clears(False, *c) for c in COMPENSATION_CASES)
     and comp_clears(False, 0, 0, []) and not comp_clears(True, 0, 0, []) and comp_clears(False, 5, 2, []) and not comp_clears(True, 5, 2, [3]),
 "Compensation.election_before_or_at_law_does_not_count": lambda: sum(1 for a in COMPENSATION_TIMES for b in COMPENSATION_TIMES for e in COMPENSATION_TIMES if e <= a) == 405
     and all(not comp_clears(True, a, b, [e]) for a in COMPENSATION_TIMES for b in COMPENSATION_TIMES for e in COMPENSATION_TIMES if e <= a)
     and all(not comp_clears(True, *c) for c in COMPENSATION_CASES if all(e <= c[0] for e in c[2]))
     and all(comp_clears(True, a, b, [a + 1]) for a in COMPENSATION_TIMES for b in COMPENSATION_TIMES if a + 1 <= b)
     and not comp_clears(True, 3, 5, [2]) and not comp_clears(True, 3, 5, [3]) and comp_clears(True, 3, 5, [4]),
 "Compensation.no_immediate_effect": lambda: all(not comp_clears(True, a, a, l) for a in COMPENSATION_TIMES for l in COMPENSATION_ELECTION_LISTS)
     and all(comp_clears(True, a, a + 1, [a + 1]) for a in range(8)) and comp_clears(True, 0, 4, [0, 4]) and not comp_clears(True, 4, 4, [0, 4])
     and comp_clears(False, 3, 3, []),
 "Compensation.later_effect_preserves": lambda: all(not comp_clears(v, *c) or comp_clears(v, c[0], t, c[2])
         for v in BOOLS for c in COMPENSATION_CASES for t in COMPENSATION_TIMES if c[1] <= t)
     and comp_clears(True, 1, 4, [4]) and comp_clears(True, 1, 8, [4]) and not comp_clears(True, 1, 3, [4])
     and comp_clears(False, 5, 2, []) and comp_clears(False, 5, 8, []) and not comp_clears(True, 5, 8, []),
 "Compensation.one_election_clears_all_earlier_laws": lambda: len(COMPENSATION_ENACTMENT_LISTS) == 9 + 9 ** 2 + 9 ** 3
     and all(all(comp_clears(True, x, b, [e]) for x in l) for l in COMPENSATION_ENACTMENT_LISTS for e in COMPENSATION_TIMES
             for b in COMPENSATION_TIMES if all(x < e for x in l) and e <= b)
     and all(comp_clears(True, x, 5, [4]) for x in [1, 2]) and all(comp_clears(True, x, 4, [4]) for x in [0, 2, 3])
     and all(comp_clears(True, x, 8, [6]) for x in [5, 1, 3]) and not all(comp_clears(True, x, 5, [4]) for x in [1, 4])
     and not all(comp_clears(True, x, 3, [4]) for x in [1, 2, 3]),
 "Compensation.election_at_effect_time_counts": lambda: all(comp_clears(True, a, e, [e]) for a in COMPENSATION_TIMES for e in COMPENSATION_TIMES if a < e)
     and comp_clears(True, 0, 1, [1]) and not comp_clears(True, 1, 1, [1]) and not comp_clears(True, 0, 1, [2]),
 "Compensation.not_must_wait_beyond_election": lambda: comp_clears(True, 0, 1, [1])
     and not all(not comp_clears(True, a, e, [e]) for a in COMPENSATION_TIMES for e in COMPENSATION_TIMES if a < e),
}


# ---------- the manifest: what each check tests (data/model_checks.json) ----------

MANIFEST = ROOT / "data" / "model_checks.json"
KINDS_OF_CHECK = ("historical", "engine", "exhaustive", "fixed")      # a mixed check takes the first kind that applies
HISTORY_NAMES = {"E", "A", "RAT", "PR", "votes_of"}
ENGINE_NAMES = {"speaks", "on", "P", "first_numbers_from_text"}
DOMAIN_NAMES = ["N", "LISTS", "LEGAL", "KINDS", "CONTEST", "runs_to", "GRID", "TENURES", "FIRST", "POP2020", "FEAT",
                "words1788", "words1808", "implied", "PROPOSED22", "OPERATIVE22", "DAY", "OTH", "ABLE", "UNABLE", "MIN_AGE", "PROV",
                "WEEKDAYS", "CHAMBERS", "BOOLS", "MEASURE_KINDS", "PRESENTMENT_TALLIES", "PRESENTMENT_VOTES", "TEN_DAY_DEADLINE",
                "PRESENTMENT_ACTIONS", "PRESENTMENT_ATTEMPTS", "PRESENTMENT_CASES", "BILL_OUTCOMES", "LAW_OUTCOMES",
                "COMPENSATION_TIMES", "COMPENSATION_ELECTION_LISTS", "COMPENSATION_CASES",
                "COMPENSATION_ENACTMENT_LISTS"]
ENGINE = {}       # theorem -> the exact engine tests, filled by main()


def python_bounds():
    """The source of each ARITH predicate (normalized by ast.unparse), and of each named domain."""
    import ast
    tree = ast.parse(Path(__file__).read_text())
    defs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    stmts = {}
    for n in tree.body:
        if isinstance(n, ast.Assign):
            for t in n.targets:
                for nm in ast.walk(t):
                    if isinstance(nm, ast.Name):
                        stmts[nm.id] = n
    d = stmts["ARITH"].value
    preds = {}
    for k, v in zip(d.keys, d.values):
        if isinstance(v, ast.Lambda):
            preds[k.value] = v.body
        else:
            preds[k.value] = defs[v.id]

    def assign_src(n):
        # ast.unparse puts a tuple target in parentheses on Python 3.9 but not on 3.11; write the targets here
        side = lambda t: ", ".join(ast.unparse(e) for e in t.elts) if isinstance(t, ast.Tuple) else ast.unparse(t)
        return " = ".join([side(t) for t in n.targets] + [ast.unparse(n.value)])
    hist = {"E": f"E: data/history/elections.json, elections by year, {len(E)} rows",
            "A": f"A: data/history/ratifications.json, amendments by number, {len(A)} rows",
            "RAT": f"RAT: data/history/ratifications.json, {len(RAT['amendments'])} amendments and {len(RAT['unratified'])} unratified proposals",
            "PR": f"PR: data/history/presidents.json, presidents, {len(PR)} rows",
            "votes_of": assign_src(stmts["votes_of"]) + f" (reads E: data/history/elections.json, {len(E)} rows)"}
    return preds, {**{n: assign_src(stmts[n]) for n in DOMAIN_NAMES}, **hist, "END": f"END = check.END = {END}"}


def named_domains():
    """The names that a predicate can use as a domain: the keys that python_bounds() gives a source for (DOMAIN_NAMES,
    callables such as runs_to included, the history datasets and END). The engine (ENGINE_NAMES) is recorded in
    `bounds.engine` instead."""
    return set(python_bounds()[1]) - ENGINE_NAMES


def kind_of(node, engine):
    import ast
    names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)} if node is not None else set()
    if names & HISTORY_NAMES:
        return "historical"
    if engine or names & ENGINE_NAMES:
        return "engine"
    if node is not None and any(isinstance(n, (ast.GeneratorExp, ast.ListComp, ast.SetComp, ast.DictComp, ast.For)) or
                                (isinstance(n, ast.Call) and isinstance(n.func, (ast.Name, ast.Attribute))
                                 and getattr(n.func, "id", getattr(n.func, "attr", "")) in ("all", "any", "range", "product"))
                                for n in ast.walk(node)):
        return "exhaustive"
    return "fixed"


# The definition registry of data/model_checks.json. `tools/model_correspondence.py` scans the model sources for the
# `def`, `abbrev` and `Prop`-valued `inductive` declarations (at any indentation, by full name) and fails unless this list classifies each one.
# status: differential = the Lean oracle and the Python mirror are compared on the grid `grid`; output: decide = a
# `Prop` decided to a `Bool`, value = a data value.
def _defs(file, ns, grid, decide, value):
    return [{"name": f"{ns}.{n}", "lean_file": file, "status": "differential", "grid": grid,
             "output": "decide" if n in decide else "value"} for n in (decide + value)]

NOT_COMPUTABLE = "not_directly_computable"
DEFINITIONS = (
    _defs("USC/Model.lean", "Vidhan.US", "thresholds", ["twoThirds", "threeFourths", "majority"], [])
    + _defs("USC/Model.lean", "Vidhan.US", "core", [], ["electors", "maxElections", "tenure", "minAge"])
    + _defs("USC/Model/Ribbon.lean", "Vidhan", "ribbon", [], ["lit", "Article.follows"])
    + _defs("USC/Model/Sunsets.lean", "Vidhan.US.Sunsets", "sunsets", ["before1808", "inTime", "holds", "exempt", "remainderApplies"],
            ["sevenYearsAfter", "octoberAfter", "proposed22", "operative22", "truman"])
    + _defs("USC/Model/Apportionment.lean", "Vidhan.US.Apportionment", "apportionment", ["Allowed", "StateAllowed"],
            ["firstNumbers", "total"])
    + _defs("USC/Model/Elections.lean", "Vidhan.US.Elections", "elections", ["houseChooses", "senateChooses"],
            ["nth", "top", "majorities", "leaders", "count12", "countOld", "above", "houseList", "atNoon"])
    + _defs("USC/Model/Succession.lean", "Vidhan.US.Succession", "succession", ["confirmed", "clockLegal"],
            ["presidentLeaves", "fillVacancy", "afterVote", "fourDaysTick", "congressTick", "step", "run", "acting"])
    + _defs("USC/Model/Entrenchment.lean", "Vidhan.US.Entrenchment", "entrenchment", [],
            ["whole", "ruin", "words1788", "words1808", "implied", "nothing", "withConsent"])
    + _defs("USC/Model/Presentment.lean", "Vidhan.US.Presentment", "presentment", [],
            ["Chamber.other", "Weekday.next", "revenueOriginOK", "billRequiresPresentment", "otherMeasureRequiresPresentment",
             "validTally", "passesTwoThirds", "overrideApproved", "overrideProcedureComplies", "otherMeasureClearsArticleI7",
             "countedDaysAfter", "tenDayDeadline", "signaturePath", "timelyReturn", "overridePath", "lapsePath",
             "outcomeOfPresentedBill", "becomesLaw"])
    + _defs("USC/Model/Compensation.lean", "Vidhan.US.Compensation", "compensation", [],
            ["electionIntervenes", "hasInterveningElection", "clearsTwentySeventh"])
    + [{"name": "Vidhan.US.Entrenchment.Lawful", "lean_file": "USC/Model/Entrenchment.lean", "status": NOT_COMPUTABLE,
        "reason": "higher-order universal quantification over features; no executable Decidable instance as written"},
       {"name": "Vidhan.US.Entrenchment.Stands", "lean_file": "USC/Model/Entrenchment.lean", "status": NOT_COMPUTABLE,
        "reason": "quantifies over all constitutions and over Reach; no executable decision procedure as written"},
       {"name": "Vidhan.US.Entrenchment.Reach", "lean_file": "USC/Model/Entrenchment.lean", "status": "proof_relation",
        "reason": "an inductive proof relation, not a result-producing function; the finite Python search in tools/cases.py tests theorems about it"},
       {"name": "Vidhan.US.Entrenchment.Constitution", "lean_file": "USC/Model/Entrenchment.lean", "status": "type_abbreviation",
        "reason": "a type abbreviation (F -> Bool), not a result-producing definition"},
       {"name": "Vidhan.US.Entrenchment.Doctrine", "lean_file": "USC/Model/Entrenchment.lean", "status": "type_abbreviation",
        "reason": "a type abbreviation (F -> Bool), not a result-producing definition"}])


def manifest(theorems):
    import ast
    preds, domain_src = python_bounds()
    used = set()
    rows = []
    for f, _, k in theorems:
        bounds = {}
        node = preds.get(k)
        if node is not None:
            bounds["python"] = ast.unparse(node)
            used |= {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        if k in ENGINE:
            bounds["engine"] = ENGINE[k]
        rows.append({"theorem": k, "lean_file": f, "kind": kind_of(node, k in ENGINE), "bounds": bounds})
    return {"schema": 1,
            "note": "What each Python check of a Lean theorem tests. Written by `python3 tools/cases.py --write-manifest`; the ordinary run "
                    "fails if this file differs. Lean proves each theorem for all inputs; the Python check tests only the finite bounds here. "
                    "kind: exhaustive = every value in the finite domain of `bounds`; fixed = the listed cases; engine = operative text from "
                    "tools/check.py; historical = rows of data/history/*.json. `bounds.python` is the source of the predicate (ast.unparse); "
                    "`bounds.engine` lists the engine tests; `domains` gives the source of each named domain that a predicate uses. "
                    "`definitions` classifies each top-level definition of the model files for tools/model_correspondence.py.",
            "scope": ["USC/Model.lean", "USC/Model/*.lean", "USC/Cases/*.lean"],
            "domains": {n: s for n, s in domain_src.items() if n in used},
            "theorems": rows,
            "definitions": DEFINITIONS}


def manifest_problems(m, keys):
    """The structural faults of a manifest object `m`, for the Lean theorem names `keys`."""
    out = []
    domains = named_domains()
    rows = m.get("theorems", [])
    names = [r.get("theorem") for r in rows]
    for k in sorted(set(keys) - set(names)):
        out.append(f"the theorem {k} has no entry")
    for k in sorted({n for n in names if names.count(n) > 1}):
        out.append(f"the theorem {k} has two or more entries")
    for k in sorted(set(names) - set(keys), key=str):
        out.append(f"the entry {k} names no theorem in the Lean source")
    for r in rows:
        if r.get("kind") not in KINDS_OF_CHECK:
            out.append(f"the entry {r.get('theorem')} has an unknown kind {r.get('kind')!r}")
        b = r.get("bounds")
        if not isinstance(b, dict) or not b or not all(b.values()):
            out.append(f"the entry {r.get('theorem')} has empty bounds")
        elif "python" in b:
            import ast
            for nm in sorted({n.id for n in ast.walk(ast.parse(b["python"])) if isinstance(n, ast.Name)} & domains - set(m.get("domains", {}))):
                out.append(f"the entry {r.get('theorem')} uses the domain {nm}, which `domains` does not define")
    return out


def main():
    failed = False
    print("Models and cases: runnable support for the Lean files")

    # 1. cites
    print("\n1. CITATIONS in the Lean files (the engine finds the words on the stated day)")
    cites = []
    for f, s in src.items():
        for m in re.finditer(r"^cite (\w+) : (\w+) at (\d+) says " + STR + r"\s*$", s, re.M):
            cites.append({"name": m.group(1), "in": m.group(2), "day": int(m.group(3)), "says": unlean(m.group(4)), "file": f})
        n_lines = len(re.findall(r"^cite ", s, re.M))
        if n_lines != len([c for c in cites if c["file"] == f]):
            failed = True
            print(f"   FAIL {f}: a `cite` line was not read")
    bad = 0
    for c in cites:
        if not speaks(c["in"], c["day"], c["says"]):
            bad += 1
            print(f"   FAIL {c['file']} {c['name']}: {c['in']} on {c['day']} does not say {c['says']!r}")
        if "\n" in c["says"]:
            bad += 1
            print(f"   FAIL {c['name']}: a quotation must stay inside one paragraph")
    names = [(short(c["file"]), c["name"]) for c in cites]
    if len(set(names)) != len(names):
        bad += 1
        print("   FAIL two citations in one file have the same name")
    failed |= bad > 0
    print(f"   {len(cites) - bad} of {len(cites)} citations hold, in {len(set(c['file'] for c in cites))} files")
    mc = ROOT / "data" / "model_cites.json"
    payload = {"note": "The quotations that the Lean models and cases use (USC/Model/*.lean, USC/Cases/*.lean). Written by `python3 tools/cases.py --write` from the Lean files. "
               "Each must be in the operative text of the provision `in` on the day `day` (engine: tools/check.py run_edits). `file` is the Lean file; the Lean name is in the namespace of that file.",
               "cites": cites}
    if "--write" in sys.argv:
        mc.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
        print(f"   wrote {mc.relative_to(ROOT)}")
    if not mc.exists() or json.loads(mc.read_text())["cites"] != cites:
        failed = True
        print("   FAIL data/model_cites.json is not the same as the citations in the Lean files (run with --write)")
    else:
        print("   data/model_cites.json is the same as the Lean files")

    # theorem names
    theorems = []
    for f, s in src.items():
        for ln in unread_theorems(s):
            failed = True
            print(f"   FAIL {f}:{ln}: a theorem in a form that this scanner does not read (write `theorem <name>` at the start of a line)")
    for f in sorted(str(p.relative_to(ROOT)) for d in ("Model", "Cases") for p in (ROOT / "USC" / d).glob("*.lean")):
        if f not in src:
            failed = True
            print(f"   FAIL {f} is not in FILES of tools/cases.py")
    for f, s in src.items():
        for m in re.finditer(r"^theorem ([\w.]+)", s, re.M):
            nm = m.group(1).split(".")[-1]
            theorems.append((f, nm, f"{short(f)}.{nm}"))

    def owner(f, pos):
        """The theorem whose statement holds position `pos` of file `f`."""
        s = src[f]
        best = None
        for m in re.finditer(r"^theorem ([\w.]+)", s, re.M):
            if m.start() <= pos:
                best = m.group(1).split(".")[-1]
        return f"{short(f)}.{best}"

    # 2. speaks = true / false
    print("\n2. WORDS in force or not, as the Lean theorems state them")
    n2 = bad2 = 0
    per = {}
    for f, s in src.items():
        for m in re.finditer(r"(\w+)\.speaks (\d+) law!" + STR + r" = (true|false)", s):
            n2 += 1
            got = speaks(m.group(1), int(m.group(2)), unlean(m.group(3)))
            k = owner(f, m.start())
            ok = got == (m.group(4) == "true")
            per.setdefault(k, []).append(ok)
            ENGINE.setdefault(k, []).append(f"speaks({m.group(1)!r}, {m.group(2)}, {unlean(m.group(3))!r}) == {m.group(4) == 'true'}")
            if not ok:
                bad2 += 1
                print(f"   FAIL {k}: {m.group(1)} on {m.group(2)} {'says' if got else 'does not say'} {unlean(m.group(3))!r}")
    for k, oks in per.items():
        if k not in ARITH:
            record(k, "engine: words in force on a day", all(oks), f"{len(oks)} text tests")
    failed |= bad2 > 0
    print(f"   {n2 - bad2} of {n2} statements agree with the engine")

    # 3. ribbons
    print("\n3. RIBBONS: the words on every day, checked at each change of the text")
    n3 = bad3 = 0
    ribbon_keys = []
    for f, s in src.items():
        for m in re.finditer(r"theorem (\w+)\s*:\s*(\w+)\.speaks d law!" + STR + r" = lit \[([\d, ]*)\] d", s):
            name, art, words = m.group(1), m.group(2), unlean(m.group(3))
            ends = [int(x) for x in m.group(4).split(",") if x.strip()]
            edit_days = [e["day"] for e in P[art]["edits"]]
            days = {0, 1, 17880620, 17880621, 20261211, END}
            for x in edit_days + ends:
                days |= {x - 1, x, x + 1}
            days |= set(range(17880101, 20270101, 97))
            ribbon_keys.append(f"{short(f)}.{name}")
            ENGINE[f"{short(f)}.{name}"] = [f"speaks({art!r}, d, {words!r}) == lit({ends}, d) for d in {sorted(days - set(range(17880101, 20270101, 97)))} "
                                            f"+ list(range(17880101, 20270101, 97))", f"each of {ends} is an edit day of {art}"]
            ok = all(speaks(art, dd, words) == lit(ends, dd) for dd in days)
            ok &= all(p in edit_days for p in ends)          # the last test of `Article.follows`
            n3 += 1
            bad3 += not ok
            record(f"{short(f)}.{name}", f"engine: ribbon {ends} on {len(days)} days", ok)
            if not ok:
                print(f"   FAIL {name}: {art} {words!r} is not lit {ends}")
    failed |= bad3 > 0
    print(f"   {n3 - bad3} of {n3} ribbons agree with the engine")
    # follows_sound is the bridge that each ribbon uses
    record("Ribbon.follows_sound", f"engine: the {n3} ribbons hold on each sample day", bad3 == 0)
    ENGINE["Ribbon.follows_sound"] = [f"the engine tests of the {n3} ribbon theorems: " + ", ".join(ribbon_keys)]

    # 4. arithmetic
    print("\n4. THEOREMS: each checked by brute force or by the engine")
    for k, fn in ARITH.items():
        try:
            ok = bool(fn())
        except Exception as ex:     # a broken check is a failure
            ok = False
            print(f"   ERROR {k}: {type(ex).__name__}: {ex}")
        prior = [r for r in results if r[0] == k]
        if prior:
            ok = ok and all(r[2] for r in prior)
            results[:] = [r for r in results if r[0] != k]
        record(k, "brute force" if not prior else "brute force + engine", ok)
    nbad = sum(1 for r in results if not r[2])
    failed |= nbad > 0
    for r in results:
        if not r[2]:
            print(f"   FAIL {r[0]}")
    print(f"   {len(results) - nbad} of {len(results)} checks pass")

    # 5. coverage
    print("\n5. COVERAGE: each Lean theorem has a check")
    keys = {k for _, _, k in theorems}
    missing = sorted(keys - done)
    extra = sorted(done - keys)
    for k in missing:
        print(f"   FAIL no check for the theorem {k}")
    for k in extra:
        print(f"   FAIL a check names {k}, and there is no such theorem")
    failed |= bool(missing or extra)
    bad_words = [f for f, s in src.items() if re.search(r"\b(sorry|native_decide|axiom)\b", s)]
    for f in bad_words:
        print(f"   FAIL {f}: sorry, native_decide or axiom")
    failed |= bool(bad_words)
    imports = (ROOT / "USC" / "Models.lean").read_text()
    for f in FILES:
        mod = f[:-5].replace("/", ".")
        if f"import {mod}\n" not in imports:
            failed = True
            print(f"   FAIL USC/Models.lean does not import {mod}")
    print(f"   {len(theorems)} theorems in {len(FILES)} Lean files; {len(keys & done)} have a check; no sorry, native_decide or axiom")
    print(f"   {len(keys & done)} of {len(theorems)} theorems checked")

    # 6. manifest
    print("\n6. MANIFEST: data/model_checks.json records the kind and the exact bounds of each check")
    want = manifest(theorems)
    probs = manifest_problems(want, [k for _, _, k in theorems])
    if "--write-manifest" in sys.argv and not probs:
        MANIFEST.write_text(json.dumps(want, indent=1, ensure_ascii=False) + "\n")
        print(f"   wrote {MANIFEST.relative_to(ROOT)}")
    have = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    probs += manifest_problems(have, [k for _, _, k in theorems])
    if have != want:
        probs.append("data/model_checks.json is not the same as the checks in tools/cases.py (run with --write-manifest)")
    for p in probs:
        print(f"   FAIL {p}")
    failed |= bool(probs)
    if not probs:
        counts = {kd: sum(1 for r in want["theorems"] if r["kind"] == kd) for kd in KINDS_OF_CHECK}
        print(f"   {len(want['theorems'])} entries, the same as the checks: " + ", ".join(f"{n} {kd}" for kd, n in counts.items()))

    if "--table" in sys.argv:
        print("\nTABLE: Lean theorem -> check")
        kind = {r[0]: r for r in results}
        for f, nm, k in theorems:
            r = kind.get(k)
            print(f"   {f:32} {nm:42} {r[1] if r else 'NONE'}{' (' + r[3] + ')' if r and r[3] else ''}  {'ok' if r and r[2] else 'FAIL'}")

    print("\nRESULT: " + ("FAIL" if failed else "all checks passed"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
