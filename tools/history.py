#!/usr/bin/env python3
"""Replay history through the rules of the model.

Reads data/history/*.json and data/provisions.json and compares what the rules
of the text give with what happened:

  1. each presidential election: the rule of Article II, Section 1 (before the
     12th Amendment) or of the 12th Amendment, against the recorded outcome
  2. each amendment: three fourths of the States on the completion day
  3. each President: age 35, and the 22nd Amendment since 1951
  4. members of Congress seated below the minimum age

An exception is printed as a FINDING, with the explanation from the data.
The tool exits 1 only when the model contradicts history and the data has no
explanation, or when the data is not consistent with itself.

The rules here are the Python twins of USC/Model.lean, USC/Model/Elections.lean
and USC/Cases/*.lean. The tool states what a text says and what the record
shows. It does not say that an outcome was right or wrong.

Usage: python3 tools/history.py [-v]
"""
import json, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
H = ROOT / "data" / "history"
VERBOSE = "-v" in sys.argv

fails = []
findings = []
unconfirmed = []


def fail(msg):
    fails.append(msg)
    print("   FAIL " + msg)


def finding(where, msg):
    findings.append((where, msg))


def d(s):
    y, m, dd = s.split("-")
    return date(int(y), int(m), int(dd))


def years_after(a: date, n: int) -> date:
    """The same day of the year, n years later (29 February goes to 1 March)."""
    try:
        return a.replace(year=a.year + n)
    except ValueError:
        return date(a.year + n, 3, 1)


# ---------- the rules (twins of the Lean definitions) ----------

def majority(yes, n):            # USC/Model.lean `majority`
    return n < 2 * yes


def two_thirds(yes, n):          # USC/Model.lean `twoThirds`
    return 2 * n <= 3 * yes


def three_fourths(yes, n):       # USC/Model.lean `threeFourths`
    return 3 * n <= 4 * yes


def need_three_fourths(n):       # the least yes with three_fourths(yes, n)
    return (3 * n + 3) // 4


def ranked(votes):
    return sorted(votes.items(), key=lambda kv: (-kv[1], kv[0]))


def top_with_ties(votes, k):
    """The persons with the highest numbers, not more than k places; ties at the last place stay in."""
    r = ranked(votes)
    if len(r) <= k:
        return [n for n, _ in r]
    cut = r[k - 1][1]
    return [n for n, v in r if v >= cut]


def am12(votes, appointed):
    """12th Amendment: USC/Model/Elections.lean `Elections.decide`."""
    r = ranked(votes)
    if r and majority(r[0][1], appointed):
        return ("electors", r[0][0], [r[0][0]])
    return ("house", None, top_with_ties(votes, 3))


def article2(votes, appointed):
    """Article II, Section 1 before 1804: USC/Model/Elections.lean `Elections.decideOld`.
    Each elector has two votes, so two persons can each have a majority."""
    r = ranked(votes)
    withmaj = [n for n, v in r if majority(v, appointed)]
    if withmaj:
        best = r[0][1]
        tied = [n for n, v in r if v == best]
        if len(tied) > 1:
            return ("house", None, tied)
        return ("electors", r[0][0], [r[0][0]])
    return ("house", None, top_with_ties(votes, 5))


def am12_vp(votes, appointed):
    r = ranked(votes)
    if r and majority(r[0][1], appointed):
        return ("electors", r[0][0], [r[0][0]])
    return ("senate", None, top_with_ties(votes, 2))


# ---------- 1. elections ----------

def elections():
    print("\n1. ELECTIONS: the rule of the text against the record")
    data = json.loads((H / "elections.json").read_text())["elections"]
    n_ok = 0
    by = {"electors": 0, "house": 0}
    denominators_differ = []
    for e in data:
        y = e["year"]
        old = e["rule"] == "article2"
        votes = e["president_votes"]
        counted = e.get("president_votes_counted", votes)
        app, cast = e["electors_appointed"], e["electors_voting"]
        if not e.get("electors_appointed_confirmed", True):
            unconfirmed.append(f"elections {y}: electors appointed = {app} (derived; alternatives {e.get('electors_appointed_alt')})")
        # the data must be consistent with itself
        per = 2 if old else 1
        if sum(votes.values()) != per * cast:
            fail(f"{y}: the votes for President sum to {sum(votes.values())}, not {per} x {cast}")
        if cast > app:
            fail(f"{y}: more electors voted ({cast}) than were appointed ({app})")
        vp = e.get("vice_president_votes")
        if vp is not None and sum(vp.values()) != cast and not any("sum to" in n for n in e.get("notes", [])):
            fail(f"{y}: the votes for Vice President sum to {sum(vp.values())}, not {cast}")
        if e["president"] not in votes:
            fail(f"{y}: the President is not in the list of persons voted for")
        # the model, for each number that can be read as 'Electors appointed'
        rule = article2 if old else am12
        how, who, eligible = rule(counted, app)
        outcomes = {app: (how, who)}
        for alt in [cast] + e.get("electors_appointed_alt", []):
            outcomes[alt] = rule(counted, alt)[:2]
        if len(set(outcomes.values())) > 1:
            denominators_differ.append((y, outcomes))
        agree = how == e["how"] and (who == e["president"] if how == "electors" else e["president"] in eligible)
        if agree:
            n_ok += 1
            by[how] += 1
        elif e.get("explain"):
            finding(f"election {y}", f"the model gives {how} {who or eligible}; the record: {e['president']} by {e['how']}. {e['explain']}")
        else:
            fail(f"election {y}: the model gives {how} {who or eligible}; the record: {e['president']} by {e['how']}; no explanation in the data")
        # Vice President
        if old:
            rest = {n: v for n, v in votes.items() if n != e["president"]}
            second = ranked(rest)[0][0]
            if second != e["vice_president"]:
                fail(f"{y}: the person with the most votes after the President is {second}, the record says {e['vice_president']}")
        else:
            vhow, vwho, velig = am12_vp(vp, app)
            vagree = vhow == e["vice_president_how"] and (vwho == e["vice_president"] if vhow == "electors" else e["vice_president"] in velig)
            if not vagree:
                fail(f"{y}: Vice President: the model gives {vhow} {vwho or velig}; the record: {e['vice_president']} by {e['vice_president_how']}")
        # what the model can say only as a finding
        m_app, m_cast = app // 2 + 1, cast // 2 + 1
        src = e["source_majority_needed"]
        if m_app != m_cast or src not in (m_app,):
            which = "electors appointed" if src == m_app else ("electors who voted" if src == m_cast else "another count")
            finding(f"election {y}", f"{app} electors appointed, {cast} voted. Majority of the appointed: {m_app}. Majority of those who voted: {m_cast}. "
                    f"The source gives {src} (a majority of the {which}). The winner had {counted[e['president']] if e['how'] == 'electors' else max(counted.values())}; the outcome is the same for each count.")
        if e.get("explain") and agree:
            finding(f"election {y}", ("the model agrees with the record (" + (f"{who} by majority" if how == "electors" else f"House chooses among {', '.join(eligible)}; chose {e['president']}") + "). ") + e["explain"])
        if not old and e["vice_president_how"] == "senate":
            finding(f"election {y}", f"Vice President: the model gives no majority ({max(vp.values())} of {app}; {app // 2 + 1} needed) and sends the choice to the Senate between {', '.join(velig)}. The record: the Senate chose {e['vice_president']}.")
        if VERBOSE:
            print(f"   {y:8} {e['rule']:8} appointed {app:3} model: {how:8} {who or '/'.join(eligible)}")
    # winner without the most votes: a fact about the rule
    for e in data:
        v = e.get("president_votes_counted", e["president_votes"])
        top = ranked(v)[0]
        if e["president"] != top[0] and v[e["president"]] < top[1]:
            finding(f"election {e['year']}", f"{e['president']} ({v[e['president']]} electoral votes) became President; {top[0]} had the most ({top[1]}). The text lets the House choose any of the eligible persons.")
    total = len(data)
    print(f"   {total} elections, 1788-89 to 2024. The model agrees with the record in {n_ok}: {by['electors']} by a majority of the electors, {by['house']} by the House.")
    print(f"   Elections where the reading of 'Electors appointed' changes the outcome: {len(denominators_differ)}")
    for y, o in denominators_differ:
        fail(f"{y}: the outcome depends on the count: {o}")
    ties = [e["year"] for e in data if e["rule"] == "am12" and len([1 for v in e["president_votes"].values() if 2 * v == e["electors_appointed"]]) == 2]
    print(f"   Exact ties under the 12th Amendment: {len(ties)} (a 269-269 tie is possible with 538, see ElectorsTie.lean; it has not happened)")
    closest = min((e for e in data if e["how"] == "electors"), key=lambda e: e["president_votes"][e["president"]] - (e["electors_appointed"] // 2 + 1))
    print(f"   Closest majority: {closest['year']}, {closest['president_votes'][closest['president']]} of {closest['electors_appointed']} (needed {closest['electors_appointed'] // 2 + 1})")
    return total


# ---------- 2. ratifications ----------

def ratifications():
    print("\n2. AMENDMENTS: three fourths of the States on the completion day")
    R = json.loads((H / "ratifications.json").read_text())
    prov = json.loads((ROOT / "data" / "provisions.json").read_text())["provisions"]
    pday = {int(p["name"][2:]): p["day"] for p in prov if p["name"].startswith("am")}
    ptext = {int(p["name"][2:]): p["text"] for p in prov if p["name"].startswith("am")}
    adm = [d(a["date"]) for a in R["admissions"]]
    if len(adm) != 50 or adm != sorted(adm):
        fail("the list of admissions must have 50 States in date order")
    states_on = lambda day: sum(1 for a in adm if a <= day)
    ok = 0
    for a in R["amendments"]:
        n = a["amendment"]
        comp = d(a["completed"])
        good = True
        asnum = comp.year * 10000 + comp.month * 100 + comp.day
        if pday.get(n) != asnum:
            good = False
            fail(f"Amendment {n}: completion day {asnum} is not the day in data/provisions.json ({pday.get(n)})")
        s = states_on(comp)
        if s != a["states_in_union"]:
            good = False
            fail(f"Amendment {n}: {a['states_in_union']} States in the data, {s} by the admission dates")
        need = need_three_fourths(s)
        if need != a["needed"]:
            good = False
            fail(f"Amendment {n}: needed {a['needed']} in the data, three fourths of {s} is {need}")
        k = a["ratified_at_completion"]
        if not three_fourths(k, s):
            good = False
            fail(f"Amendment {n}: {k} of {s} is not three fourths")
        if three_fourths(k - 1, s):
            good = False
            fail(f"Amendment {n}: {k - 1} of {s} is already three fourths")
        before = a.get("ratified_before_completion_day")
        if before is not None and three_fourths(before, s):
            good = False
            fail(f"Amendment {n}: {before} States before the completion day is already three fourths")
        eod = a.get("ratified_by_end_of_completion_day")
        if eod is not None and not three_fourths(eod, s):
            good = False
            fail(f"Amendment {n}: {eod} States at the end of the completion day is not three fourths")
        if before is None:
            unconfirmed.append(f"ratifications {n}: the count before the completion day (several States ratified on that day: {a.get('states_on_completion_day')})")
        if not a.get("confirmed", True):
            unconfirmed.append(f"ratifications {n}")
        # the time limit in the text
        has_limit = "within seven years" in ptext[n]
        if has_limit != (a.get("deadline_in_text_years") == 7):
            good = False
            fail(f"Amendment {n}: the data and the text do not agree on a seven-year limit")
        prop = d(a["proposed"])
        if has_limit:
            for p in [a["proposed"]] + a.get("proposed_alt", []):
                if not comp <= years_after(d(p), 7):
                    good = False
                    fail(f"Amendment {n}: completed after the seven years in its text")
        if a.get("proposed_alt"):
            unconfirmed.append(f"ratifications {n}: proposal date {a['proposed']} (sources also give {a['proposed_alt']})")
        days = (comp - prop).days
        a["_days"] = days
        ok += good
        c = a.get("counts", {})
        if "without_rescinded_states" in c:
            w = c["without_rescinded_states"]
            finding(f"Amendment {n}", f"on {a['completed']}: {c['with_rescinded_states']} of {s} States with the States that had voted to rescind ({', '.join(c['rescinded_before_completion'])}); {w} without them. "
                    f"threeFourths({c['with_rescinded_states']}, {s}) = {three_fourths(c['with_rescinded_states'], s)}, threeFourths({w}, {s}) = {three_fourths(w, s)}. {a['explain']}")
        elif "with_kentucky_1792_before_completion_day" in c:
            w = c["with_kentucky_1792_before_completion_day"]
            finding(f"Amendment {n}", f"official count before {a['completed']}: {c['as_certified_before_completion_day']} (not three fourths); with Kentucky (1792): {w}, and threeFourths({w}, {s}) = {three_fourths(w, s)}. {a['explain']}")
        elif a.get("explain"):
            finding(f"Amendment {n}", a["explain"])
    print(f"   {ok} of {len(R['amendments'])} amendments: the day equals data/provisions.json, the count is three fourths, and one less is not")
    slow = max(R["amendments"], key=lambda a: a["_days"])
    fast = min(R["amendments"], key=lambda a: a["_days"])
    print(f"   Longest: Amendment {slow['amendment']}, {slow['_days']} days ({slow['_days'] // 365} years). Shortest: Amendment {fast['amendment']}, {fast['_days']} days.")
    lim = [a["amendment"] for a in R["amendments"] if a.get("deadline_in_text_years")]
    print(f"   A seven-year limit in the text of the amendment: {lim}; each was completed inside its limit")
    finding("Amendment 27", f"{slow['_days']} days from proposal to completion. The text has no time limit (see USC/Cases/TwoHundredYears.lean); the amendments with 'within seven years' in the text are {lim}.")
    print("   Proposals sent to the States and not ratified:")
    for u in R["unratified"]:
        line = []
        for t in u["thresholds"]:
            day = d(t["on"])
            s = states_on(day)
            if s != t["states_in_union"]:
                fail(f"{u['title']}: {t['states_in_union']} States on {t['on']} in the data, {s} by the admission dates")
            if need_three_fourths(s) != t["needed"]:
                fail(f"{u['title']}: needed {t['needed']} in the data, three fourths of {s} is {need_three_fourths(s)}")
            line.append(f"{t['on']}: {t['ratified']} of {s}, needed {t['needed']}, threeFourths = {three_fourths(t['ratified'], s)}")
        print(f"     {u['title']:46} " + "; ".join(line))
        last = u["thresholds"][-1]
        reached = three_fourths(last["ratified"], last["states_in_union"])
        if reached and not u.get("explain"):
            fail(f"{u['title']}: the count is three fourths, the proposal is not an amendment, and the data has no explanation")
        if reached:
            finding(u["title"], f"{last['ratified']} of {last['states_in_union']} is three fourths, and the proposal is not certified. {u['explain']}")
        elif last["needed"] - last["ratified"] <= 2:
            finding(u["title"], f"{last['needed'] - last['ratified']} short: " + " ".join(u["notes"][:1]))
        if not u.get("confirmed", True):
            unconfirmed.append(f"unratified: {u['title']}: {u['ratified']} ratifications (sources also give {u.get('ratified_alt')})")
    return len(R["amendments"])


# ---------- 3. presidents ----------

def presidents():
    print("\n3. PRESIDENTS: age 35, and the 22nd Amendment")
    P = json.loads((H / "presidents.json").read_text())["presidents"]
    AM22 = date(1951, 2, 27)
    young = []
    for p in P:
        born, start = d(p["born"]), d(p["took_office"])
        if start < years_after(born, 35):
            fail(f"{p['name']}: took office on {start} before the age of 35")
        age = start.year - born.year - ((start.month, start.day) < (born.month, born.day))
        young.append((age, (start - born).days, p["name"], p["number"]))
    young.sort()
    print(f"   {len(P)} presidencies: each person was 35 or older on taking office. Youngest: {young[0][2]}, {young[0][0]} years. Oldest: {young[-1][2]}, {young[-1][0]} years.")
    # consecutive presidencies must join
    for a, b in zip(P, P[1:]):
        if a["left_office"] != b["took_office"]:
            fail(f"{a['name']} left on {a['left_office']} and {b['name']} began on {b['took_office']}")
    # per person
    people = {}
    for p in P:
        people.setdefault(p["name"], []).append(p)
    year_days = 365
    n22 = 0
    for name, ps in people.items():
        elections = [y for p in ps for y in p["elected_in"]]
        # time served of a term to which another person was elected
        served_other = None
        for p in ps:
            if p["first_came_by"] == "succeeded":
                start = d(p["took_office"])
                # the term ends on the next 4 March (to 1933) or 20 January (from 1937) of the cycle
                i = P.index(p)
                elected_before = [q for q in P[:i] if q["first_came_by"] == "elected"][-1]
                t0 = d(elected_before["took_office"])
                # start of the four-year term in which the succession fell
                while True:
                    nxt = date(t0.year + 4, 3, 4) if t0.year + 4 < 1937 else date(t0.year + 4, 1, 20)
                    if nxt > start:
                        break
                    t0 = nxt
                served_other = (start, nxt)
        total_days = sum(((d(p["left_office"]) if p["left_office"] else date(2029, 1, 20)) - d(p["took_office"])).days for p in ps)
        after = [y for y in elections if int(y[:4]) >= 1952]
        if served_other:
            a, b = served_other
            over_two = b > years_after(a, 2)
            allowed = 1 if over_two else 2
        else:
            over_two, allowed = False, 2
        exempt = any(p.get("am22_exempt") for p in ps)
        if after or (served_other and served_other[0] >= AM22):
            n22 += 1
            if len([y for y in elections]) > allowed and not exempt:
                fail(f"{name}: elected {len(elections)} times; the 22nd Amendment allows {allowed}")
            if not exempt and ps[-1]["left_office"] and total_days > 10 * 365 + 3:
                fail(f"{name}: {total_days} days as President, more than ten years")
            if served_other:
                a, b = served_other
                finding(f"22nd Amendment: {name}", f"served {(b - a).days} days of a term to which another person was elected ({'more' if over_two else 'not more'} than two years), "
                        f"so the text allows {allowed} election{'s' if allowed > 1 else ''}; elected {len(elections)} time{'s' if len(elections) != 1 else ''}. Longest time the text allows for this person: {(b - a).days} + {allowed} x 4 years.")
        if len(elections) > 2:
            ex = [p.get("explain") for p in ps if p.get("explain")]
            if int(elections[2][:4]) >= 1952 or not ex:
                fail(f"{name}: elected {len(elections)} times and the data has no explanation")
            else:
                finding(f"22nd Amendment: {name}", f"elected {len(elections)} times, {total_days} days in office ({total_days / 365.25:.1f} years). {ex[0]}")
        if exempt:
            finding(f"22nd Amendment: {name}", [p["am22_exempt"] for p in ps if p.get("am22_exempt")][0] + " The text exempts that person by description, not by name.")
    twice = [n for n, ps in people.items() if len([y for p in ps for y in p["elected_in"] if int(y[:4]) >= 1952]) == 2]
    print(f"   Since 27 February 1951: {n22} persons under the 22nd Amendment, none elected more than twice. Elected twice: {len(twice)}.")
    split = [n for n, ps in people.items() if len(ps) > 1]
    for n in split:
        finding(f"22nd Amendment: {n}", "two presidencies that are not consecutive. The text counts elections ('more than twice'), not consecutive terms, so the limit is the same.")
    return len(P)


# ---------- 4. Congress ----------

def congress():
    print("\n4. CONGRESS: members seated below the minimum age")
    f = H / "congress_ages.json"
    if not f.exists():
        print("   (no data)")
        return 0
    M = json.loads(f.read_text())["members"]
    minage = {"senator": 30, "representative": 25}
    below = 0
    for m in M:
        if m["min_age"] != minage[m["office"]]:
            fail(f"{m['name']}: the minimum age for a {m['office']} is {minage[m['office']]}")
        model_ok = m["age_years"] >= m["min_age"]
        if model_ok == m["below_minimum"]:
            fail(f"{m['name']}: age {m['age_years']} and 'below_minimum' = {m['below_minimum']} do not agree")
        if not model_ok:
            below += 1
            finding(f"age: {m['name']}", f"seated as {m['office']} for {m['state']} on {m['seated']} at {m['age_text']}; the text says {m['min_age']}. The model says: not qualified. The record: seated."
                    + ("" if m.get("confirmed", True) else " (not confirmed)"))
        if not m.get("confirmed", True):
            unconfirmed.append(f"congress_ages: {m['name']}")
    print(f"   {len(M)} cases in the data; {below} seated below the minimum age of the text (the model and the record differ; each is a finding)")
    return len(M)


def main():
    print("History against the model (data/history)")
    ne = elections()
    na = ratifications()
    np_ = presidents()
    nc = congress()
    print(f"\nFINDINGS ({len(findings)}): exceptions and notes, each with its explanation")
    for where, msg in findings:
        print(f"   FINDING {where}: {msg}")
    print(f"\nNOT CONFIRMED ({len(unconfirmed)}): values that the sources did not settle")
    for u in unconfirmed:
        print("   " + u)
    print(f"\nSUMMARY: {ne} elections, {na} amendments, {np_} presidencies, {nc} members of Congress; {len(findings)} findings; {len(fails)} contradictions without explanation")
    print("\nRESULT: " + ("FAIL" if fails else "all checks passed"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
