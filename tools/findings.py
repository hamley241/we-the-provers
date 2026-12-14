"""Print the numbers behind docs/findings.md from the data files.

Run: python3 -I tools/findings.py
No number in docs/findings.md is typed by hand without a line here that makes it.
"""
import collections
import datetime
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import check  # noqa: E402


def load(path):
    with open(os.path.join(ROOT, path)) as f:
        return json.load(f)


def word_variants():
    """F1, F2: places where copies differ by a word."""
    c = load("data/collation.json")
    out = []
    for p in c["provisions"]:
        for v in p.get("variants", []):
            if v.get("kind") == "word":
                out.append((p["name"], v["majority"], v["readings"]))
    return out


def operative_words():
    """F4: how many 1787 words are still operative under data/supersession.json."""
    prov = load("data/provisions.json")["provisions"]
    smap = load("data/supersession.json")
    rat = load("data/history/ratifications.json")["amendments"]
    P = check.build(prov, smap, {x["amendment"]: int(x["completed"].replace("-", "")) for x in rat})
    words = lambda b: len(re.findall(rb"[A-Za-z0-9'\-]+", b)) if b else 0
    orig = [n for n, p in P.items() if p["day"] == 17880621]
    return {
        "provisions_1787": len(orig),
        "provisions_1787_every_word_kept": sum(P[n]["printed"] == P[n]["now"] for n in orig),
        "words_1787": sum(words(P[n]["printed"]) for n in orig),
        "words_1787_operative": sum(words(P[n]["now"]) for n in orig),
        "words_operative_today": sum(words(p["now"]) for p in P.values()),
        "largest_cuts": sorted(((n, words(p["printed"]) - words(p["now"])) for n, p in P.items()
                                if words(p["printed"]) != words(p["now"])), key=lambda x: -x[1])[:3],
    }


def rule_counts():
    """F3: counts of readings, by kind and actor (text as ratified)."""
    kinds, powers, bans = collections.Counter(), collections.Counter(), collections.Counter()
    for f in sorted(glob.glob(os.path.join(ROOT, "data/rules/*.json"))):
        for r in load(f)["rules"]:
            kinds[r["k"]] += 1
            if r["k"] == "power":
                powers[r["who"]] += 1
            if r["k"] == "ban":
                bans[r["who"]] += 1
    return sum(kinds.values()), kinds, powers, bans


def ratification_days():
    """F6: days from proposal to completion."""
    d = datetime.date.fromisoformat
    return sorted(((d(x["completed"]) - d(x["proposed"])).days, x["amendment"])
                  for x in load("data/history/ratifications.json")["amendments"])


def main():
    print("F1/F2 word variants:")
    for name, maj, readings in word_variants():
        odd = {w: r for w, r in readings.items() if r != maj}
        print(f"  {name}: majority {maj!r}; others {odd}")
    ow = operative_words()
    print("F4", ow, f"share kept {100 * ow['words_1787_operative'] / ow['words_1787']:.1f}%",
          f"share of today {100 * ow['words_1787_operative'] / ow['words_operative_today']:.1f}%")
    total, kinds, powers, bans = rule_counts()
    print("F3 rules", total, "powers", kinds["power"], powers.most_common(3), "bans", kinds["ban"], bans.most_common(2))
    days = ratification_days()
    print("F6 fastest", days[0], "slowest", days[-1])
    m = load("data/mutation.json")
    print("F8 mutants", m["mutants"], "rejected", m["mutants"] - m["survivors"], "survivors in force", m["survivors_in_force"])


if __name__ == "__main__":
    main()
