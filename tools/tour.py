#!/usr/bin/env python3
"""The Guided tour gate. data/tour.json is the only copy of the tour prose; this tool connects each displayed fact
to repository data and model checks:
  - schema 1, exactly the seven story ids in order, every field, 3 to 6 answer sentences;
  - prose has no numerals and no number words (cardinal, ordinal, multiplicative or fractional): each number is a
    {fact} placeholder, every placeholder resolves, and every fact occurs in the prose (only the facts in
    INTERACTION_ONLY may instead occur only in interaction.uses);
  - each quote resolves through data/model_cites.json, and the engine (tools/check.py) finds the exact words in the
    provision on the recorded day;
  - each story lists exactly the (theorem, Lean file) pairs of THEOREMS, in order, with no addition or duplicate;
  - each theorem occurs exactly once in data/model_checks.json with the same Lean file, and the Lean file declares it;
  - each fact equals the value that the Python mirrors of tools/cases.py give;
  - the Truman dates agree with data/history/presidents.json, and the required cautions are present;
  - a count from zero to ten in the prose has a word form ({fact:word}, {fact:Word} or {fact:times}; eleven and
    twelve may have one), and the rendered prose has no unit in the plural after a count of one ("1 days") and no
    sentence that starts with a digit;
  - reader-facing prose has no backtick (no raw code marks).

With --page it checks the built site/index.html instead: the v-tour view, exactly this payload and its resolved
quotes in the inlined data, every story id and theorem name, the interaction placeholder, the earlier views, that
site/app.js has no second copy of the prose or a number of its own in the tour renderer, and (through
node tools/tour_controls.mjs --texts) the same English checks on the control outputs for the boundary inputs.

Usage: python3 tools/tour.py [--selftest | --page]
"""
import copy, json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases as C

ROOT = C.ROOT
IDS = ["ten-years", "electors-tie", "thirteen-block", "four-days", "two-step", "twelve-days", "many-laws"]
TITLES = ["The extra two years hiding in “more than”", "A perfect tie does not finish the election",
          "Thirteen States can stop 37", "Who has the powers during the four-day “unless”?",
          "The lock can be removed before the door", "Why “ten Days” can mean twelve calendar days",
          "An election can clear many pay laws"]
KINDS = ["tenure", "electors", "ratification", "succession", "entrenchment", "presentment", "compensation"]
FIELDS = ["id", "title", "hook", "answer", "quotes", "theorems", "scope", "not_conclude", "interaction", "facts"]
# Each story keeps these words in its not_conclude cautions.
CAUTIONS = {
    "ten-years": ["election path", "row {audit_row}", "remainderApplies", "narrower"],
    "electors-tie": ["parameters", "counted votes"],
    "thirteen-block": ["ratification", "rescission", "parameter"],
    "four-days": ["competing reading", "unconfirmed", "not in session"],
    "two-step": ["Lawful", "proposal and ratification", "legal validity"],
    "twelve-days": ["presentation day", "whole calendar days", "only Sundays", "maximum", "time of day",
                    "prevents the return", "pocket veto", "intra-session", "sine die", "court"],
    "many-laws": ["qualifies", "at the effect checkpoint", "ordered positions", "no remaining timing bar", "seated",
                  "varies the compensation is an input", "historical practice"],
}
# Each story lists exactly these (theorem, Lean file) pairs, in this order.
THEOREMS = {
    "ten-years": [("Model.tenure_le_ten_years", "USC/Model.lean"), ("Model.ten_years_possible", "USC/Model.lean"),
                  ("TenYears.two_years_exactly", "USC/Cases/TenYears.lean"),
                  ("TenYears.one_day_more_costs_four_years", "USC/Cases/TenYears.lean"),
                  ("TenYears.the_word_is_elected", "USC/Cases/TenYears.lean"), ("Sunsets.truman_exempt", "USC/Model/Sunsets.lean")],
    "electors-tie": [("ElectorsTie.tie", "USC/Cases/ElectorsTie.lean"), ("ElectorsTie.tie_goes_to_the_house", "USC/Cases/ElectorsTie.lean"),
                     ("ElectorsTie.twenty_six", "USC/Cases/ElectorsTie.lean"), ("ElectorsTie.house_tie", "USC/Cases/ElectorsTie.lean"),
                     ("ElectorsTie.then_the_vice_president_elect", "USC/Cases/ElectorsTie.lean")],
    "thirteen-block": [("Model.ratify_50", "USC/Model.lean"), ("Model.thirteen_block", "USC/Model.lean"),
                       ("Model.blocking", "USC/Model.lean")],
    "four-days": [("Succession.four_days_no_answer", "USC/Model/Succession.lean"),
                  ("Succession.run_days_fourDays", "USC/Model/Succession.lean"),
                  ("Succession.longest_without_a_vote_bound", "USC/Model/Succession.lean"),
                  ("Succession.run_clock_bounds", "USC/Model/Succession.lean")],
    "two-step": [("Entrenchment.provisos_do_not_name_article_v", "USC/Model/Entrenchment.lean"),
                 ("Entrenchment.two_step", "USC/Model/Entrenchment.lean"),
                 ("Entrenchment.first_step_keeps_suffrage", "USC/Model/Entrenchment.lean"),
                 ("Entrenchment.words_alone_fall", "USC/Model/Entrenchment.lean"),
                 ("Entrenchment.words1788_falls_in_two_steps", "USC/Model/Entrenchment.lean"),
                 ("Entrenchment.implied_stands", "USC/Model/Entrenchment.lean")],
    "twelve-days": [("Presentment.ten_day_deadline_boundary", "USC/Model/Presentment.lean"),
                    ("Presentment.maximum_calendar_deadline", "USC/Model/Presentment.lean"),
                    ("Presentment.not_always_ten_calendar_days", "USC/Model/Presentment.lean"),
                    ("Presentment.law_iff_three_paths", "USC/Model/Presentment.lean")],
    "many-laws": [("Compensation.varying_law_clears_iff", "USC/Model/Compensation.lean"),
                  ("Compensation.no_immediate_effect", "USC/Model/Compensation.lean"),
                  ("Compensation.one_election_clears_all_earlier_laws", "USC/Model/Compensation.lean"),
                  ("Compensation.election_at_effect_time_counts", "USC/Model/Compensation.lean"),
                  ("Compensation.not_must_wait_beyond_election", "USC/Model/Compensation.lean")],
}
# The only facts that the site may show through the interaction and not in the prose.
INTERACTION_ONLY = {"ten-years": {"slider_max_days"},
                    "two-step": {"words_alone_stands", "implied_stands", "words_step1_suffrage", "words_step2_ruin"},
                    "twelve-days": {"weekdays", "deadlines"}, "many-laws": {"enactments", "effect_points", "clear_counts"}}
_UNITS = "one|two|three|four|five|six|seven|eight|nine"
_ORD = "first|second|third|fourth|fifth|sixth|seventh|eighth|ninth"
NUMBER_WORDS = re.compile(
    rf"\b((?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)(?:[- ](?:{_UNITS}|{_ORD}))?"
    rf"|(?:twent|thirt|fort|fift|sixt|sevent|eight|ninet)ieth"
    rf"|zero|nought|none?th|{_UNITS}|ten|eleven|twelve|(?:thir|four|fif|six|seven|eigh|nine)teen(?:th)?"
    rf"|{_ORD}|tenth|eleventh|twelfth|hundred(?:th)?s?|thousand(?:th)?s?|millions?|billions?"
    rf"|once|twice|thrice|both|single|singly|double|doubled|triple|tripled|quadruple|pair|dozens?|score"
    rf"|halves|half|quarters?|thirds?|fourths?|fifths?|sixths?|unanimous(?:ly)?)\b", re.I)
PH = re.compile(r"\{([a-z0-9_]+)(?::(word|Word|times))?\}")
SMALL = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]
# A count may have a word form up to twelve; only a count up to ten must have one.
SPELLED = SMALL + ["eleven", "twelve"]
# A unit in the plural after a count of one, and a sentence that starts with a digit.
ONE_PLURAL = re.compile(r"\b(?:1|[Oo]ne)\s+(?:more\s+)?(?:years|days|times|votes|States|elections|Electors|features|ends)\b")
DIGIT_START = re.compile(r"(?:^|[.?!]\s+)\d")
WORD = {2: "two", 4: "four", 13: "Thirteen"}
DAY, OTH = C.DAY, C.OTH


def iso(n):
    return f"{n // 10000:04d}-{n // 100 % 100:02d}-{n % 100:02d}"


def small(v):
    return isinstance(v, int) and not isinstance(v, bool) and 0 <= v < len(SMALL)


def spelled(v):
    return small(v) or v in (11, 12) and not isinstance(v, bool)


def word(v, fmt):
    """The word form of a count up to twelve (mirrors numWord in site/app.js)."""
    if fmt == "times":
        return {1: "once", 2: "twice"}.get(v, f"{SPELLED[v]} times")
    return SPELLED[v].capitalize() if fmt == "Word" else SPELLED[v]


def render(text, facts):
    """The prose as the site shows it (mirrors fill in site/app.js)."""
    def one(m):
        k, fmt = m.group(1), m.group(2)
        if k not in facts:
            return m.group(0)
        return word(facts[k], fmt) if fmt and spelled(facts[k]) else str(facts[k])
    return PH.sub(one, text)


def wording(text):
    """The English problems of a rendered text: a plural unit after a count of one, a sentence that starts with a digit."""
    bad = [f"a plural unit after a count of one ({m.group(0)!r})" for m in ONE_PLURAL.finditer(text)]
    if DIGIT_START.search(text):
        bad.append(f"a sentence that starts with a digit ({text[DIGIT_START.search(text).end() - 1:][:30]!r})")
    return bad


def expected():
    """The value of each fact, from the Python mirrors in tools/cases.py and the history data."""
    Y = 365
    t = [p for p in C.PR if p["name"] == "Harry S. Truman"]
    truman = (C.num(t[0]["took_office"]), C.num(t[0]["left_office"])) if len(t) == 1 else (0, 0)
    assert C.remainder_applies(truman), "remainderApplies is false for the Truman row of data/history/presidents.json"
    rows = [l for l in (ROOT / "reports" / "faithfulness-v1.md").read_text().splitlines()
            if l.startswith("| 26 | `Sunsets.remainderApplies`")]
    assert len(rows) == 1, "faithfulness-v1.md has no row 26 about Sunsets.remainderApplies"
    assert C.tenure(2 * Y, Y) % Y == 0 and C.tenure(2 * Y + 1, Y) % Y == 1
    ten = {"amendment": "22nd Amendment", "year_days": Y, "served_years": 2, "years_word": WORD[2],
           "served_exact_days": 2 * Y, "served_more_days": 2 * Y + 1, "slider_max_days": 4 * Y, "term_years": 4,
           "elections_normal": C.max_elections(2 * Y, Y), "elections_after": C.max_elections(2 * Y + 1, Y),
           "naive_years": C.max_elections(0, Y) * 4, "max_years": C.tenure(2 * Y, Y) // Y,
           "short_years": C.tenure(2 * Y + 1, Y) // Y, "short_days": C.tenure(2 * Y + 1, Y) % Y,
           "truman_took_office": iso(truman[0]), "truman_left_office": iso(truman[1]),
           "operative_day": iso(C.OPERATIVE22), "audit_row": 26}

    appointed = C.electors(435, 100, 3)
    maj = min(y for y in range(appointed + 1) if C.majority(y, appointed))
    hmaj = min(v for v in range(51) if C.house_chooses(50, 50, v))
    smaj = min(v for v in range(101) if C.senate_chooses(100, 100, v))
    assert C.count12([appointed // 2] * 2, appointed) == ("house",)
    assert C.at_noon(False, True) == "vicePresidentElectActs" and C.at_noon(False, False) == "asCongressProvides"
    tie = {"representatives": 435, "senators": 100, "district": 3, "appointed": appointed, "each_side": appointed // 2,
           "majority": maj, "state_vote": 1, "states": 50, "house_majority": hmaj, "house_short": hmaj - 1,
           "house_short_less": hmaj - 2, "senate_majority": smaj, "senate_short": smaj - 1}

    rmin = min(y for y in range(51) if C.three_fourths(y, 50))
    blockers = min(k for k in range(51) if not C.three_fourths(50 - k, 50))
    assert all(C.three_fourths(y, 50) == (rmin <= y) for y in range(51))
    thirteen = {"fraction": "three fourths", "states": 50, "ratify_min": rmin, "ratify_short": rmin - 1,
                "blockers": blockers, "blockers_word": WORD[blockers], "not_blockers": blockers - 1}

    timely = max(n for n in range(10) if C.run(("fourDays", 0), [DAY] * n) == ("fourDays", n))
    lapse = min(n for n in range(10) if C.run(("fourDays", 0), [DAY] * n) == ("normal",))
    assert C.step(("fourDays", timely), OTH) == ("congress", 0)
    cdays = max(n for n in range(40) if C.run(("congress", 0), [DAY] * n) == ("congress", n))
    bound = max(f + c for f in range(timely + 1) for c in range(80)
                if C.acting(C.run(("fourDays", 0), [DAY] * f + [OTH] + [DAY] * c)))
    four = {"amendment": "25th Amendment", "days_word": WORD[timely], "days_timely": timely, "day_lapse": lapse,
            "congress_days": cdays, "bound": bound}

    F, P = C.FEAT, C.PROV
    S = F.index("equalSuffrage")
    whole, ruin = tuple([True] * len(F)), tuple([False] * len(F))
    first = tuple(i != P for i in range(len(F)))         # the proviso removed, all else stands
    reach = C.reach_all(F, P, C.words1808)
    lawful = lambda c, c2, D: not c[P] or all(c2[f] for f in range(len(F)) if D[f] and c[f])
    steps = 2 if (not lawful(whole, ruin, C.words1808) and lawful(whole, first, C.words1808)
                  and lawful(first, ruin, C.words1808)) else 0
    a5 = lambda w: C.speaks("a5", 17880621, w)
    assert not a5("this Article") and not a5("fifth Article") and a5("the first Article"), "the Article V words changed"
    two = {"features": len(F), "steps": steps, "self_words": "this Article", "self_ordinal": "fifth Article",
           "names_article_one": "the first Article", "words_alone_stands": C.stands(F, P, C.words1808),
           "implied_stands": C.stands(F, P, C.implied), "words_step1_suffrage": first in reach and first[S],
           "words_step2_ruin": ruin in reach and ruin in C.reach_all(F, P, C.words1788)}
    W = C.WEEKDAYS
    dl = [min(n for n in range(30) if C.counted_days_after(w, n) == 10) for w in W]
    assert dl == [C.TEN_DAY_DEADLINE[w] for w in W], "TEN_DAY_DEADLINE is not the day on which the count reaches ten"
    sun = [sum(1 for i in range(1, d + 1) if (W.index(w) + i) % 7 == 0) for w, d in zip(W, dl)]
    twelve = {"counted_days": 10, "deadline_min": min(dl), "deadline_max": max(dl), "sundays_min": min(sun),
              "sundays_max": max(sun), "max_weekday": W[dl.index(max(dl))].capitalize(),
              "weekdays": [w.capitalize() for w in W], "deadlines": dl}
    laws, election, points = [0, 1, 2], 3, [2, 3, 4]
    counts = [sum(1 for a in laws if C.comp_clears(True, a, p, [election])) for p in points]
    assert counts[0] == 0 and counts[1] == counts[2] == len(laws), "the example laws do not show the boundary"
    assert not any(C.comp_clears(True, a, a, [election]) for a in laws), "an example law clears at its enactment"
    many = {"amendment": "27th Amendment", "enactments": laws, "election": election, "effect_points": points,
            "clear_counts": counts, "laws": len(laws), "first_law": min(laws), "last_law": max(laws),
            "before_point": points[0], "before_count": counts[0], "after_point": points[2], "at_count": counts[1]}
    return {"ten-years": ten, "electors-tie": tie, "thirteen-block": thirteen, "four-days": four, "two-step": two,
            "twelve-days": twelve, "many-laws": many}


def prose(s):
    """Every reader-facing string of a story, with the name of its field."""
    out = [("title", s.get("title")), ("hook", s.get("hook")), ("scope", s.get("scope"))]
    out += [(f"answer[{i}]", a) for i, a in enumerate(s.get("answer") or [])]
    out += [(f"not_conclude[{i}]", a) for i, a in enumerate(s.get("not_conclude") or [])]
    out += [(f"theorems[{i}].says", t.get("says")) for i, t in enumerate(s.get("theorems") or [])]
    return out


def problems(tour, cites, checks, lean, exp):
    bad = []
    if tour.get("schema") != 1:
        bad.append("schema is not 1")
    stories = tour.get("stories") or []
    ids = [s.get("id") for s in stories]
    if ids != IDS:
        bad.append(f"story ids are {ids}, not {IDS}")
    by = {}
    for c in cites:
        by.setdefault((c["file"], c["name"]), []).append(c)
    thm = {}
    for t in checks:
        thm.setdefault(t["theorem"], []).append(t)
    for n, s in enumerate(stories):
        sid = s.get("id")
        miss = [f for f in FIELDS if not s.get(f) and s.get(f) is not False]
        if miss or set(s) - set(FIELDS):
            bad.append(f"{sid}: fields missing {miss}, unknown {sorted(set(s) - set(FIELDS))}")
            continue
        facts = s["facts"]
        uses = set(s["interaction"].get("uses") or [])
        used = set()
        want = THEOREMS.get(sid)
        got = [(t.get("name"), t.get("file")) for t in s["theorems"]]
        if want is not None and got != want:
            bad.append(f"{sid}: the theorems are {got}, not exactly {want}")
        if len(set(got)) != len(got):
            bad.append(f"{sid}: a theorem is listed more than once")
        for where, text in prose(s):
            if not isinstance(text, str) or not text.strip():
                bad.append(f"{sid}: {where} is empty"); continue
            names = [m.group(1) for m in PH.finditer(text)]
            used |= set(names)
            for m in PH.finditer(text):
                x, fmt = m.groups()
                if x not in facts:
                    bad.append(f"{sid}: {where} has the unknown placeholder {{{x}}}")
                elif fmt and not spelled(facts[x]):
                    bad.append(f"{sid}: {where} has the word form :{fmt} for {x}={facts[x]!r}, which is not a count from zero to twelve")
                elif not fmt and small(facts[x]):
                    bad.append(f"{sid}: {where} shows the small count {x}={facts[x]} as a digit: use {{{x}:word}}, {{{x}:Word}} or {{{x}:times}}")
            for w in wording(render(text, facts)):
                bad.append(f"{sid}: {where} has {w}")
            bare = PH.sub("", text)
            if "{" in bare or "}" in bare:
                bad.append(f"{sid}: {where} has a malformed placeholder")
            if re.search(r"\d", bare):
                bad.append(f"{sid}: {where} has a numeral outside a placeholder")
            if NUMBER_WORDS.search(bare):
                bad.append(f"{sid}: {where} has the number word {NUMBER_WORDS.search(bare).group(0)!r}")
            if "`" in text:
                bad.append(f"{sid}: {where} has a backtick: write code names in plain words")
        if not uses <= set(facts):
            bad.append(f"{sid}: interaction uses an unknown fact")
        only = INTERACTION_ONLY.get(sid, set())
        for f in sorted(set(facts) - used):
            if f not in only:
                bad.append(f"{sid}: the fact {f} is not in the prose")
            elif f not in uses:
                bad.append(f"{sid}: the fact {f} is in neither the prose nor interaction.uses")
        if n < len(TITLES) and render(s["title"], facts) != TITLES[n]:
            bad.append(f"{sid}: the rendered title is not {TITLES[n]!r}")
        if not 3 <= len(s["answer"]) <= 6 or any(not a.rstrip().endswith((".", "?")) or "\n" in a for a in s["answer"]):
            bad.append(f"{sid}: the answer is not 3 to 6 plain sentences")
        if n < len(KINDS) and s["interaction"].get("kind") != KINDS[n]:
            bad.append(f"{sid}: the interaction kind is not {KINDS[n]}")
        if sid in exp and facts != exp[sid]:
            diff = sorted(k for k in set(facts) | set(exp[sid]) if facts.get(k) != exp[sid].get(k))
            bad.append(f"{sid}: facts differ from the Python mirrors: "
                       + ", ".join(f"{k}={facts.get(k)!r} (mirror {exp[sid].get(k)!r})" for k in diff))
        for q in s["quotes"]:
            hit = by.get((q.get("file"), q.get("name")), [])
            if len(hit) != 1:
                bad.append(f"{sid}: the quote {q} is not exactly one entry of data/model_cites.json"); continue
            c = hit[0]
            if not C.speaks(c["in"], c["day"], c["says"]):
                bad.append(f"{sid}: the quote {q['name']} is not in {c['in']} on {c['day']}")
        if sid == "thirteen-block" and not any(facts.get("fraction", "?") in by.get((q.get("file"), q.get("name")), [{"says": ""}])[0]["says"]
                                               for q in s["quotes"]):
            bad.append(f"{sid}: the fraction {facts.get('fraction')!r} is not in a quote")
        for t in s["theorems"]:
            hit = thm.get(t.get("name"), [])
            if len(hit) != 1 or hit[0]["lean_file"] != t.get("file"):
                bad.append(f"{sid}: the theorem {t.get('name')} is not exactly once in data/model_checks.json with {t.get('file')}")
                continue
            short = t["name"].split(".")[-1]
            if not re.search(rf"^\s*(private\s+)?theorem\s+{re.escape(short)}\b", lean(t["file"]), re.M):
                bad.append(f"{sid}: {t['file']} declares no theorem {short}")
        text = " ".join(s["not_conclude"])
        for w in CAUTIONS.get(sid, []):
            if w not in text:
                bad.append(f"{sid}: the caution with {w!r} is missing")
    if len(set(ids)) != len(ids):
        bad.append("a story id is duplicated")
    return bad


def load():
    tour = json.loads((ROOT / "data" / "tour.json").read_text())
    cites = json.loads((ROOT / "data" / "model_cites.json").read_text())["cites"]
    checks = json.loads((ROOT / "data" / "model_checks.json").read_text())["theorems"]
    return tour, cites, checks


def lean(f):
    return (ROOT / f).read_text()


def selftest(tour, cites, checks, exp):
    def story(t, sid):
        return next(s for s in t["stories"] if s["id"] == sid)

    def ten(t, c, k):
        story(t, "ten-years")["facts"]["max_years"] = 11
    def theorem(t, c, k):
        k[:] = [x for x in k if x["theorem"] != "Model.ten_years_possible"]
    def quote(t, c, k):
        story(t, "ten-years")["quotes"][0]["name"] = "elected_thrice"
    def caution(t, c, k):
        s = story(t, "four-days")
        s["not_conclude"] = [x for x in s["not_conclude"] if "competing reading" not in x]
    def duplicate(t, c, k):
        th = story(t, "ten-years")["theorems"]
        th[0] = dict(th[1])
    def dropped(t, c, k):
        th = story(t, "two-step")["theorems"]
        del th[2:]
    def word(t, c, k):
        s = story(t, "ten-years")
        s["answer"][2] = s["answer"][2].replace("{elections_after:word}", "one")
    def ordinal(t, c, k):
        story(t, "four-days")["scope"] += " The first clock counts days."
    def one_days(t, c, k):
        s = story(t, "ten-years")
        s["answer"][2] = s["answer"][2].replace("{short_days:word} day.", "{short_days:word} days.")
    def pocket_veto(t, c, k):
        s = story(t, "twelve-days")
        s["not_conclude"] = [x for x in s["not_conclude"] if "pocket veto" not in x]
    def qualifying(t, c, k):
        s = story(t, "many-laws")
        s["not_conclude"] = [x for x in s["not_conclude"] if "qualifies" not in x]
    def effect_point(t, c, k):
        s = story(t, "many-laws")
        s["not_conclude"] = [x for x in s["not_conclude"] if "at the effect checkpoint" not in x]
    def digit_start(t, c, k):
        story(t, "electors-tie")["answer"][2] = "{house_majority} States are needed for a choice."
    def backtick(t, c, k):
        story(t, "many-laws")["not_conclude"][0] = "`variesCompensation` is an input."
    ok = True
    for name, mutate, want in [("a changed 10-year result", ten, "facts differ"), ("a missing theorem", theorem, ""),
                               ("a changed quotation reference", quote, ""), ("deletion of the four-day reading caution", caution, ""),
                               ("a required theorem replaced by a duplicate", duplicate, ""), ("required theorems deleted", dropped, ""),
                               ("a fact replaced by the word 'one'", word, ""), ("an ordinal in the prose", ordinal, ""),
                               ("deletion of the pocket-veto caution", pocket_veto, "caution"),
                               ("deletion of the qualifying-election caution", qualifying, "'qualifies'"),
                               ("deletion of the effect-point caution", effect_point, "'at the effect checkpoint'"),
                               ("'one days' in a story", one_days, "plural unit"),
                               ("a story sentence that starts with a digit", digit_start, "starts with a digit"),
                               ("a backtick in the prose", backtick, "backtick")]:
        t, c, k = copy.deepcopy(tour), copy.deepcopy(cites), copy.deepcopy(checks)
        mutate(t, c, k)
        got = [g for g in problems(t, c, k, lean, exp) if want in g]
        print(f"   {'ok  ' if got else 'MISS'} {name}: {got[0] if got else 'the checker passed'}")
        ok = ok and bool(got)
    # the same check on control outputs (tools/tour.py --page runs it on the real outputs)
    for text, want in [("Days served: 731. Total modeled tenure: 2191 days (6 years and 1 days).", "plural unit"),
                       ("Votes: 269 for A. 270 Electors are a majority.", "starts with a digit"),
                       ("731 days served.", "starts with a digit")]:
        got = [g for g in wording(text) if want in g]
        print(f"   {'ok  ' if got else 'MISS'} the control output {text!r}: {got[0] if got else 'the checker passed'}")
        ok = ok and bool(got)
    return ok


OLD_VIEWS = ["read", "write", "rules", "findings", "about"]
PLACEHOLDER = '<div class="tour-interaction" data-kind="${esc(s.interaction.kind)}"></div>'


def page_problems(tour, cites, html, app):
    """The built page against data/tour.json: the payload, the quotes, the view, and no second copy of the prose."""
    bad = []
    if '<section id="v-tour" class="view" hidden></section>' not in html:
        bad.append("the page has no v-tour section")
    for v in OLD_VIEWS:
        if f'<section id="v-{v}" class="view" hidden></section>' not in html or f"['{v}', " not in app:
            bad.append(f"the page has lost the {v} view")
    if "const VIEWS = [['tour', 'Guided tour'], " not in app:
        bad.append("the Guided tour is not the first entry of VIEWS")
    m = re.search(r'<script type="application/json" id="us-data">(.*?)</script>', html, re.S)
    data = json.loads(m.group(1)) if m else {}
    if data.get("tour") != tour:
        bad.append("the tour in the page is not data/tour.json (run python3 site/build.py)")
    by = {}
    for c in cites:
        by.setdefault(f"{c['file']}#{c['name']}", []).append(c)
    want = {f"{q['file']}#{q['name']}": {"prov": by[k][0]["in"], "day": by[k][0]["day"], "says": by[k][0]["says"]}
            for s in tour["stories"] for q in s["quotes"] for k in [f"{q['file']}#{q['name']}"] if len(by.get(k, [])) == 1}
    if data.get("tour_quotes") != want:
        bad.append("the resolved quotes in the page are not the entries of data/model_cites.json")
    payload = json.dumps(data.get("tour"), ensure_ascii=False)
    for sid in IDS:
        if f'"id": "{sid}"' not in payload:
            bad.append(f"the story id {sid} is not in the page payload")
    for sid, ts in THEOREMS.items():
        for name, _ in ts:
            if f'"name": "{name}"' not in payload:
                bad.append(f"the theorem {name} is not in the page payload")
    if [s["interaction"]["kind"] for s in (data.get("tour") or {}).get("stories", [])] != KINDS:
        bad.append(f"the interaction kinds in the page are not {KINDS}")
    seg = app.split("// ---------- TOUR ----------", 1)[-1].split("// ---------- READ ----------", 1)[0]
    if seg == app:
        bad.append("site/app.js has no TOUR section")
    if PLACEHOLDER not in seg:
        bad.append("the tour renderer has no interaction placeholder with the kind of the story")
    if "CONTROLS[s.interaction.kind](" not in seg:
        bad.append("the tour renderer does not call the control of the interaction kind")
    for s in tour["stories"]:
        if not re.search(rf"\n  {re.escape(s['interaction']['kind'])}\(el, s\) \{{", seg.split("const CONTROLS = {", 1)[-1]):
            bad.append(f"{s['id']}: site/app.js has no render handler in CONTROLS for the interaction kind {s['interaction']['kind']}")
    # no second copy: no prose, rendered sentence, story id or text fact in site/app.js; no number in the tour renderer
    for s in tour["stories"]:
        f = s["facts"]
        if re.search(rf"""['"`]{re.escape(s['id'])}['"`]""", app):
            bad.append(f"site/app.js has the story id {s['id']} as a literal")
        for where, text in prose(s):
            pieces = [text, render(text, f)] + [p for p in PH.split(text)[::3] if len(p.strip()) >= 24]
            hit = next((p for p in pieces if p.strip() and p in app), None)
            if hit:
                bad.append(f"{s['id']}: site/app.js has a second copy of {where}: {hit[:50]!r}")
        for k, v in f.items():
            if isinstance(v, str) and v in seg:
                bad.append(f"{s['id']}: the tour renderer has the fact {k} ({v!r}) as a literal")
    nums = sorted(set(re.findall(r"\b\d+\b", seg)) - {"0", "1"})
    if nums:
        bad.append(f"the tour renderer has number literals {nums}: each number must come from the facts")
    return bad


def page(tour, cites):
    p = ROOT / "site" / "index.html"
    if not p.exists():
        return ["site/index.html is not there (run python3 site/build.py)"]
    html, app = p.read_text(encoding="utf-8"), (ROOT / "site" / "app.js").read_text(encoding="utf-8")
    bad = [] if app in html else ["the app in the page is not site/app.js (run python3 site/build.py)"]
    return bad + page_problems(tour, cites, html, app) + control_problems(p)


def control_problems(p):
    """The English of the control outputs on the boundary inputs, from the calculators in the built page."""
    r = subprocess.run(["node", str(ROOT / "tools" / "tour_controls.mjs"), "--texts", str(p)], capture_output=True, text=True)
    try:
        texts = json.loads(r.stdout)
    except ValueError:
        return [f"node tools/tour_controls.mjs --texts gave no output words: {(r.stdout + r.stderr)[-200:]!r}"]
    return [f"the control output {t[:50]!r} has {w}" for t in texts for w in wording(t)]


def main():
    tour, cites, checks = load()
    if "--page" in sys.argv:
        bad = page(tour, cites)
        for b in bad:
            print(f"   FAIL {b}")
        if not bad:
            print(f"site/index.html: the v-tour view, {len(tour['stories'])} stories and their quotes from data/tour.json, "
                  f"{len(OLD_VIEWS)} earlier views, no second copy of the prose in site/app.js, the English of the control outputs")
        print("RESULT: all checks passed" if not bad else "RESULT: FAIL")
        return 1 if bad else 0
    try:
        exp = expected()
    except AssertionError as e:
        print(f"   FAIL the mirrors: {e}")
        print("RESULT: FAIL")
        return 1
    if "--selftest" in sys.argv:
        ok = not problems(tour, cites, checks, lean, exp) and selftest(tour, cites, checks, exp)
    else:
        bad = problems(tour, cites, checks, lean, exp)
        for b in bad:
            print(f"   FAIL {b}")
        ok = not bad
        if ok:
            n = sum(len(s["theorems"]) for s in tour["stories"])
            q = sum(len(s["quotes"]) for s in tour["stories"])
            f = sum(len(s["facts"]) for s in tour["stories"])
            print(f"{len(tour['stories'])} stories: {f} facts equal to the mirrors, {q} quotes in the operative text, "
                  f"{n} theorems in data/model_checks.json")
    print("RESULT: all checks passed" if ok else "RESULT: FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
