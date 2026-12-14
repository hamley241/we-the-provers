#!/usr/bin/env python3
"""Amendment bills, the test suite (charter) and lint for the US Constitution.

  python3 tools/bills.py              report for each bill in data/bills/, checks, compare with data/expected.json
  python3 tools/bills.py --json       the same, and write data/expected.json
  python3 tools/bills.py FILE.json    report for one bill file (not compared with data/expected.json)

A bill is applied to a copy of the operative text on the bill's day. Each clause must find
its exact words in the text as the clauses before it left it (as in Leanvidhan/Lang/Bill.lean).
The formats and each rule are in docs/formats.md. A JavaScript engine must give the same
data/expected.json.

Python 3 standard library only. Exit 0 and `RESULT: all checks passed`, or exit 1 and `RESULT: FAIL`.
"""
import copy, hashlib, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check

ROOT = check.ROOT
FORMAT = 1
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")

# Numbers that are not in the Constitution. They are parameters (the same as in USC/Model.lean).
HOUSE, SENATE, STATES = 435, 100, 50

# Words that give each State its equal vote in the Senate. Article V: "no State, without its
# Consent, shall be deprived of its equal Suffrage in the Senate".
EQUAL_SUFFRAGE = [
    ("a5", "no State, without its Consent, shall be deprived of its equal Suffrage in the Senate"),
    ("a1_s3", "two Senators from each State"),
    ("a1_s3", "each Senator shall have one Vote"),
    ("am17", "two Senators from each State"),
    ("am17", "each Senator shall have one vote"),
]
SENATE_WORDS = ["Senate", "Senator", "representation in the Congress"]


class BillError(Exception):
    def __init__(self, kind, message, clause=None, sec=None, prov=None, count=None, nearest=None):
        super().__init__(message)
        self.info = {"kind": kind, "clause": clause, "sec": sec, "prov": prov, "count": count,
                     "nearest": nearest, "message": message}


# ---------- the Constitution ----------

def load():
    data = json.loads((ROOT / "data" / "provisions.json").read_text(encoding="utf-8"))
    smap = json.loads((ROOT / "data" / "supersession.json").read_text(encoding="utf-8"))
    prov = data["provisions"]
    days = {int(p["name"][2:]): p["day"] for p in prov if p["name"].startswith("am")}
    return check.build(prov, smap, days)


def state_on(P, day):
    """Operative text of each provision on a day: bytes, or None if it is not in force."""
    return {name: check.run_edits(s["edits"], day) for name, s in P.items()}


def last_edit_day(P):
    return max(e["day"] for s in P.values() for e in s["edits"])


def sha(b):
    return None if b is None else hashlib.sha256(b).hexdigest()


# ---------- words: the same functions as Leanvidhan/Lang/Bill.lean ----------

def occurrences(text: bytes, q: bytes, lo: int = 0):
    """Each byte position >= lo where q starts in text. Overlaps count. No match for empty q."""
    out = []
    if len(q) == 0:
        return out
    i = text.find(q, lo)
    while i >= 0:
        out.append(i)
        i = text.find(q, i + 1)
    return out


def bytes_between(text: bytes, i: int, j: int) -> str:
    """The bytes as a string, or "" if they are not valid UTF-8 (a cut inside a character)."""
    try:
        return text[i:j].decode("utf-8")
    except UnicodeDecodeError:
        return ""


def nearest(text: bytes, q: bytes) -> str:
    """The part of the text that has the longest start in common with q, and 50 bytes more."""
    best_k, best_i = 0, 0
    for i in range(len(text)):
        k = 0
        while k < len(q) and i + k < len(text) and text[i + k] == q[k]:
            k += 1
        if k > best_k:
            best_k, best_i = k, i
    return bytes_between(text, best_i, min(len(text), best_i + best_k + 50))


# ---------- apply a bill ----------

def apply_bill(P, bill):
    """Returns (state, changed, steps, edits). Raises BillError when a clause does not fit."""
    last = last_edit_day(P)
    day = bill.get("day")
    if not isinstance(day, int) or isinstance(day, bool):
        raise BillError("format", "the bill has no day (a number yyyymmdd)")
    if day < last:
        raise BillError("day", f"the bill's day {day} is before the last edit of the Constitution ({last})")
    if not isinstance(bill.get("clauses"), list) or not bill["clauses"]:
        raise BillError("format", "the bill has no clauses")
    state = state_on(P, day)
    changed, steps = [], []
    edits = {}  # name -> the edits that the bill adds (for the replay check)
    created = {}

    def touch(name):
        if name not in changed:
            changed.append(name)

    for k, c in enumerate(bill["clauses"]):
        sec = c.get("sec") if isinstance(c, dict) else None
        if not isinstance(c, dict) or not isinstance(sec, str):
            raise BillError("format", f"clause number {k + 1}: a clause is an object with a string `sec`", clause=k)
        ops = [op for op in ("create", "strike", "repeal") if op in c]
        if len(ops) != 1:
            raise BillError("format", f"clause {sec}: a clause has exactly one of `create`, `strike`, `repeal`", clause=k, sec=sec)
        op = ops[0]
        if op == "create":
            name = c["create"]
            if not isinstance(name, str) or not NAME_RE.match(name) or not all(isinstance(c.get(f), str) for f in ("id", "title", "text")) or c["text"] == "":
                raise BillError("format", f"clause {sec}: `create` needs a name (a-z, 0-9, _) and the strings `id`, `title`, `text`", clause=k, sec=sec)
            if name in state:
                raise BillError("exists", f"clause {sec}: provision {name} already exists", clause=k, sec=sec, prov=name)
            new = c["text"].encode("utf-8")
            state[name] = new
            created[name] = {"id": c["id"], "title": c["title"]}
            edits[name] = [{"op": "create", "day": day, "by": 0, "sec": sec, "new": new}]
            touch(name)
            steps.append({"sec": sec, "prov": name, "op": "create", "at": None, "removed": 0, "added": len(new)})
            continue
        name = c["in"] if op == "strike" else c["repeal"]
        if not isinstance(name, str) or (op == "strike" and not isinstance(c["strike"], str)) or not isinstance(c.get("within", ""), str):
            raise BillError("format", f"clause {sec}: `in`, `strike`, `within` and `repeal` are strings", clause=k, sec=sec)
        t = state.get(name)
        if t is None:
            raise BillError("no-provision", f"clause {sec}: there is no provision {name} on that day", clause=k, sec=sec, prov=name)
        if op == "repeal":
            state[name] = None
            edits.setdefault(name, []).append({"op": "omit", "day": day, "by": 0, "sec": sec})
            touch(name)
            steps.append({"sec": sec, "prov": name, "op": "repeal", "at": None, "removed": len(t), "added": 0})
            continue
        q = c["strike"].encode("utf-8")
        lo = 0
        if "within" in c:
            w = c["within"].encode("utf-8")
            ws = occurrences(t, w)
            if len(ws) == 0:
                raise BillError("within-no-words", f"clause {sec}: provision {name} has no such words. Nearest: “{nearest(t, w)}”",
                                clause=k, sec=sec, prov=name, count=0, nearest=nearest(t, w))
            if len(ws) > 1:
                raise BillError("within-ambiguous", f"clause {sec}: these words are in provision {name} {len(ws)} times",
                                clause=k, sec=sec, prov=name, count=len(ws))
            lo = ws[0]
        xs = occurrences(t, q, lo)
        if len(xs) == 0:
            raise BillError("no-words", f"clause {sec}: provision {name} has no such words. Nearest: “{nearest(t, q)}”",
                            clause=k, sec=sec, prov=name, count=0, nearest=nearest(t, q))
        if len(xs) > 1 and "within" not in c:
            raise BillError("ambiguous", f"clause {sec}: these words are in provision {name} {len(xs)} times. Say which with `within`",
                            clause=k, sec=sec, prov=name, count=len(xs))
        i = xs[0]
        state[name] = t[:i] + t[i + len(q):]
        edits.setdefault(name, []).append({"op": "splice", "day": day, "by": 0, "sec": sec, "pos": i, "old": q})
        touch(name)
        steps.append({"sec": sec, "prov": name, "op": "strike", "at": i, "removed": len(q), "added": 0})
    return state, changed, steps, edits, created


# ---------- the charter ----------

def speaks(state, name, words):
    t = state.get(name)
    return t is not None and words.encode("utf-8") in t


def evaluate(expr, state):
    if not isinstance(expr, dict) or len(expr) != 1:
        raise ValueError(f"an expression is an object with one key: {expr!r}")
    (op, x), = expr.items()
    if op == "speaks":
        return speaks(state, x[0], x[1])
    if op == "exists":
        return state.get(x) is not None
    if op == "not":
        return not evaluate(x, state)
    if op == "and":
        return all([evaluate(e, state) for e in x])
    if op == "or":
        return any([evaluate(e, state) for e in x])
    raise ValueError(f"unknown expression {op!r}")


def quotes(expr, negated=False):
    """Each (provision, words, negated) in an expression."""
    (op, x), = expr.items()
    if op == "speaks":
        return [(x[0], x[1], negated)]
    if op == "exists":
        return [(x, None, negated)]
    if op == "not":
        return quotes(x, not negated)
    return [q for e in x for q in quotes(e, negated)]


def falling(charter, state):
    return [t["name"] for t in charter["tests"] if not evaluate(t["expr"], state)]


# ---------- lint: cross-references ----------

ONES = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth"]
TEENS = ["tenth", "eleventh", "twelfth", "thirteenth", "fourteenth", "fifteenth", "sixteenth", "seventeenth",
         "eighteenth", "nineteenth"]
ORDINALS = {}
for _i, _w in enumerate(ONES):
    ORDINALS[_w] = _i + 1
for _i, _w in enumerate(TEENS):
    ORDINALS[_w] = _i + 10
for _t, _w, _th in ((20, "twenty", "twentieth"), (30, "thirty", "thirtieth")):
    ORDINALS[_th] = _t
    for _i, _o in enumerate(ONES):
        ORDINALS[f"{_w}-{_o}"] = _t + _i + 1
# longest first, so that "twenty-third" is not read as "twenty" + "third"
ORD = "(?:" + "|".join(sorted(ORDINALS, key=lambda w: (-len(w), w))) + ")"
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7}

# The patterns, in this order. Each works on the text as a string. See docs/formats.md.
PATTERNS = [
    ("amendment", re.compile(rf"\bthe ({ORD}) article of amendment\b", re.I | re.A)),
    ("amendment", re.compile(rf"\bthe ({ORD}) amendment\b", re.I | re.A)),
    ("section-of-article", re.compile(rf"\b(?:the ({ORD}(?:(?:, | and |, and ){ORD})*) Clauses? (?:in|of) )?the ({ORD}) Section of the ({ORD}) Article\b", re.I | re.A)),
    ("section", re.compile(r"\bSections? ([0-9]+(?:(?:, | and | or |, and |, or )[0-9]+)*)\b(?: of this article\b)?", re.I | re.A)),
    ("article", re.compile(r"\b[Aa]rticle (I|II|III|IV|V|VI|VII)\b(?: of this Constitution\b)?", re.A)),
    ("self", re.compile(r"\bthis (?:article|amendment)\b", re.I | re.A)),
]
REPEAL_TAIL = " to the Constitution of the United States"


def ordinal(w):
    return ORDINALS[w.lower()]


def paragraphs(text: str):
    return [p for p in text.split("\n") if p != ""]


def has_section(text: str, n: int) -> bool:
    """The provision has a paragraph that starts with the label "Section n."."""
    return any(p.startswith(f"Section {n}.") for p in paragraphs(text))


def find_refs(name: str, text: str, state):
    """Each cross-reference in the operative text of one provision. One entry for each target."""
    found = []
    live = lambda n: state.get(n) is not None

    def entry(m, target, ok, why):
        rest = text[m.end():]
        if rest.startswith(REPEAL_TAIL):
            rest = rest[len(REPEAL_TAIL):]
        found.append({"in": name, "ref": m.group(0), "target": target, "ok": ok, "why": why,
                      "repeals": rest.startswith(" is hereby repealed")})

    def provision(m, target):
        if target not in state:
            entry(m, target, False, "no such provision")
        elif not live(target):
            entry(m, target, False, "not in force")
        else:
            return True
        return False

    matches = []
    for order, (kind, rx) in enumerate(PATTERNS):
        for m in rx.finditer(text):
            matches.append((m.start(), order, kind, m))
    matches.sort(key=lambda x: (x[0], x[1]))
    for start, _, kind, m in matches:
        if kind == "amendment":
            target = f"am{ordinal(m.group(1))}"
            if provision(m, target):
                entry(m, target, True, "")
        elif kind == "section-of-article":
            target = f"a{ordinal(m.group(3))}_s{ordinal(m.group(2))}"
            if not provision(m, target):
                continue
            if m.group(1) is None:
                entry(m, target, True, "")
                continue
            count = len(paragraphs(state[target].decode("utf-8")))
            for w in re.findall(ORD, m.group(1), re.I | re.A):
                n = ordinal(w)
                entry(m, f"{target} clause {n}", n <= count, "" if n <= count else "no such clause")
        elif kind == "section":
            if start == 0 or text[start - 1] == "\n":
                continue  # a label at the start of a paragraph, not a reference
            for d in re.findall(r"[0-9]+", m.group(1)):
                n = int(d)
                am = re.match(r"^(a[0-9]+)_s[0-9]+$", name)
                if am:
                    target = f"{am.group(1)}_s{n}"
                    if provision(m, target):
                        entry(m, target, True, "")
                else:
                    ok = has_section(text, n)
                    entry(m, f"{name} Section {n}", ok, "" if ok else "no such section")
        elif kind == "article":
            n = ROMAN[m.group(1)]
            names = [x for x in state if x == f"a{n}" or x.startswith(f"a{n}_s")]
            ok = any(live(x) for x in names)
            entry(m, f"Article {m.group(1)}", ok, "" if ok else ("not in force" if names else "no such provision"))
        else:
            entry(m, name, True, "")
    return found


def lint_refs(state):
    refs = []
    for name, t in state.items():
        if t is not None:
            refs += find_refs(name, t.decode("utf-8"), state)
    return refs


def least(f, n):
    return min(y for y in range(n + 1) if f(y, n))


def article_v(before, after, created):
    two3 = lambda y, n: 2 * n <= 3 * y
    three4 = lambda y, n: 3 * n <= 4 * y
    lost = [{"prov": p, "words": w} for p, w in EQUAL_SUFFRAGE if speaks(before, p, w) and not speaks(after, p, w)]
    text = "".join(after[n].decode("utf-8") for n in created if after.get(n) is not None)
    return {"house": [least(two3, HOUSE), HOUSE], "senate": [least(two3, SENATE), SENATE],
            "states": [least(three4, STATES), STATES],
            "equal_suffrage": len(lost) > 0, "lost": lost,
            "senate_words": [w for w in SENATE_WORDS if w in text]}


def lint(before, after, created):
    key = lambda r: (r["in"], r["ref"], r["target"])
    old = {key(r) for r in lint_refs(before) if not r["ok"]}
    refs = lint_refs(after)
    dangling = [{"in": r["in"], "ref": r["ref"], "target": r["target"], "why": r["why"], "repeals": r["repeals"],
                 "new": key(r) not in old} for r in refs if not r["ok"]]
    return {"refs": len(refs), "dangling": dangling, "article_v": article_v(before, after, created)}


# ---------- the outcome of one bill ----------

def outcome(P, charter, bill):
    try:
        state, changed, steps, edits, created = apply_bill(P, bill)
    except BillError as e:
        return {"accepted": False, "error": e.info}, None
    before = state_on(P, bill["day"])
    out = {"accepted": True,
           "changed": [{"prov": n, "sha256": sha(state[n])} for n in changed],
           "steps": steps,
           "fall": falling(charter, state),
           "lint": lint(before, state, list(created))}
    return out, (state, edits)


def replay_ok(P, bill, state, edits):
    """The same check as `Article.fits`: the old edits plus the bill's edits give the new text."""
    for name, es in edits.items():
        base = P[name]["edits"] if name in P else []
        try:
            if check.run_edits(base + es, bill["day"]) != state[name]:
                return False
        except check.EditError:
            return False
    return True


# ---------- spoiled bills: made automatically from each bill ----------

def variants(bills, state):
    """(name, kind expected or None for 'accepted', bill). Deterministic."""
    out = []

    def add(name, expect, bill, what):
        bill = copy.deepcopy(bill)
        bill["name"] = name
        bill["note"] = what
        for f in ("source", "status", "confirmed", "proposed", "kind"):
            bill.pop(f, None)
        out.append({"name": name, "expect": expect, "what": what, "bill": bill})

    for b in bills:
        n = b["name"]
        first = next(c for c in b["clauses"] if "create" in c)
        v = copy.deepcopy(b)
        next(c for c in v["clauses"] if "create" in c)["create"] = "am1"
        add(f"{n}__create_existing", "exists", v, "create with the name of a provision that is there (am1)")
        v = copy.deepcopy(b)
        next(c for c in v["clauses"] if "create" in c)["create"] = "am18"
        add(f"{n}__create_repealed_name", "exists", v, "create with the name of a repealed provision (am18)")
        v = copy.deepcopy(b)
        v["clauses"].append(copy.deepcopy(first))
        add(f"{n}__create_twice", "exists", v, "the create clause two times")
        v = copy.deepcopy(b)
        v["clauses"].append({"sec": "x", "repeal": "am99"})
        add(f"{n}__repeal_missing", "no-provision", v, "repeal of a provision that is not in the Constitution (am99)")
        v = copy.deepcopy(b)
        v["clauses"].append({"sec": "x", "repeal": "am18"})
        add(f"{n}__repeal_repealed", "no-provision", v, "repeal of a provision that is not in force (am18)")
        v = copy.deepcopy(b)
        v["clauses"].append({"sec": "x", "in": "a5", "strike": "three fifths of the several States"})
        add(f"{n}__strike_wrong_word", "no-words", v, "strike with one wrong word (fifths for fourths)")
        v = copy.deepcopy(b)
        v["clauses"].append({"sec": "x", "in": "a5", "strike": "two thirds"})
        add(f"{n}__strike_twice_in_text", "ambiguous", v, "strike of words that are in the provision two times, with no `within`")
        v = copy.deepcopy(b)
        v["clauses"].append({"sec": "x", "in": "a5", "within": "on the Application", "strike": "two thirds"})
        add(f"{n}__strike_within", None, v, "the same strike, made exact with `within`: accepted")
        for k, c in enumerate(b["clauses"]):
            if "strike" in c:
                v = copy.deepcopy(b)
                w = c["strike"]
                j = next(i for i in range(len(w) // 2, len(w)) if "a" <= w[i] <= "z")
                v["clauses"][k]["strike"] = w[:j] + ("x" if w[j] != "x" else "y") + w[j + 1:]
                add(f"{n}__clause{k + 1}_typo", "no-words", v, "one letter in the middle of the struck words changed")
                v = copy.deepcopy(b)
                v["clauses"].insert(k + 1, copy.deepcopy(c))
                add(f"{n}__clause{k + 1}_twice", "no-words", v, "the strike clause two times: the second does not find its words")
            if "repeal" in c:
                v = copy.deepcopy(b)
                v["clauses"].insert(k + 1, copy.deepcopy(c))
                add(f"{n}__clause{k + 1}_twice", "no-provision", v, "the repeal clause two times")
                v = copy.deepcopy(b)
                v["clauses"].insert(k + 1, {"sec": "x", "in": c["repeal"], "strike": "the"})
                add(f"{n}__strike_after_repeal", "no-provision", v, "strike in a provision that an earlier clause repealed")
    base = {"title": "Probe", "day": 20270101, "clauses": []}
    mk = lambda clauses, day=20270101: dict(base, day=day, clauses=clauses)
    add("probe__day_too_early", "day", mk([{"sec": "1", "repeal": "am27"}], 19000101), "a day before the last edit of the Constitution")
    add("probe__no_clauses", "format", mk([]), "no clauses")
    add("probe__two_ops", "format", mk([{"sec": "1", "repeal": "am27", "in": "a5", "strike": "Senate"}]), "one clause with two operations")
    add("probe__empty_words", "no-words", mk([{"sec": "1", "in": "a5", "strike": ""}]), "strike of no words")
    add("probe__within_missing", "within-no-words", mk([{"sec": "1", "in": "a5", "within": "on the Aplication", "strike": "two thirds"}]),
        "`within` words that are not in the provision")
    add("probe__within_twice", "within-ambiguous", mk([{"sec": "1", "in": "a5", "within": "two thirds", "strike": "several States"}]),
        "`within` words that are in the provision two times")
    add("probe__within_then_nothing", "no-words", mk([{"sec": "1", "in": "a5", "within": "equal Suffrage", "strike": "two thirds"}]),
        "the words are in the provision, but not after the `within` words")
    add("probe__unknown_provision", "no-provision", mk([{"sec": "1", "in": "a9_s1", "strike": "the"}]), "strike in a provision that is not there")
    add("probe__nearest_at_end", "no-words", mk([{"sec": "1", "in": "a1_s8", "strike": "To make all Laws which shall be necessary and proper for carrying into Execution the foregoing Powers, and all other Powers vested by this Constitution in the Government of the United States, or in any Department or Officer thereof.\nX"}]),
        "wrong words near the end of a provision: `nearest` stops at the end of the text")
    t = state["a3_s2"]
    d = t.find("—".encode("utf-8"))
    add("probe__nearest_cut_in_character", "no-words", mk([{"sec": "1", "in": "a3_s2", "strike": t[d - 90:d - 49].decode("utf-8") + "#"}]),
        "wrong words 50 bytes before a dash: `nearest` stops inside the dash, so it gives no words")
    add("probe__equal_suffrage", None, mk([{"sec": "1", "in": "a5", "strike": "; and that no State, without its Consent, shall be deprived of its equal Suffrage in the Senate"}]),
        "accepted, and lint gives the equal-Suffrage flag")
    add("probe__one_senator", None, mk([{"sec": "1", "repeal": "am17"}, {"sec": "2", "in": "a1_s3", "strike": "two Senators from each State"}]),
        "accepted, and lint gives the equal-Suffrage flag for three groups of words")
    add("probe__repeal_am12", None, mk([{"sec": "1", "repeal": "am12"}]),
        "accepted; the 23rd Amendment then points at the twelfth article of amendment, which is not in force")
    add("probe__strike_section", None, mk([{"sec": "1", "in": "am20", "strike": "Section 2. The Congress shall assemble at least once in every year, and such meeting shall begin at noon on the 3d day of January, unless they shall by law appoint a different day.\n"}]),
        "accepted; Section 5 of the 20th Amendment then points at a Section 2 that is not there")
    add("probe__strike_clauses", None, mk([{"sec": "1", "in": "a1_s9", "within": "No Money shall be drawn", "strike": "No Title of Nobility shall be granted by the United States: And no Person holding any Office of Profit or Trust under them, shall, without the Consent of the Congress, accept of any present, Emolument, Office, or Title, of any kind whatever, from any King, Prince, or foreign State.\n"},
                                           {"sec": "2", "in": "a1_s9", "strike": "No Money shall be drawn from the Treasury, but in Consequence of Appropriations made by Law; and a regular Statement and Account of the Receipts and Expenditures of all public Money shall be published from time to time.\n"},
                                           {"sec": "3", "in": "a1_s9", "strike": "No Preference shall be given by any Regulation of Commerce or Revenue to the Ports of one State over those of another: nor shall Vessels bound to, or from, one State, be obliged to enter, clear, or pay Duties in another.\n"},
                                           {"sec": "4", "in": "a1_s9", "strike": "No Tax or Duty shall be laid on Articles exported from any State.\n"},
                                           {"sec": "5", "in": "a1_s9", "strike": "No Capitation, or other direct, Tax shall be laid, unless in Proportion to the Census or enumeration herein before directed to be taken.\n"}]),
        "accepted; Article V then points at a fourth clause of Article I, Section 9 that is not there")
    add("probe__new_references", None, mk([{"sec": "1", "create": "am28", "id": "Probe", "title": "Probe",
                                             "text": "Section 1. The eighteenth article of amendment and the thirty-first amendment have no effect on section 3 of this article.\nSection 2. Article VII and article IV of this Constitution and the second Clause in the fifth Section of the first Article stay as they are.\n"}]),
        "accepted; new words with references of each kind, some of them to things that are not there")
    return out


# ---------- report ----------

def show_outcome(title, out, charter):
    print(f"   {title}")
    if not out["accepted"]:
        print(f"      REFUSED ({out['error']['kind']}): {out['error']['message']}")
        return
    for s in out["steps"]:
        what = {"create": f"creates {s['prov']} ({s['added']} bytes)", "repeal": f"repeals {s['prov']} ({s['removed']} bytes)",
                "strike": f"strikes {s['removed']} bytes of {s['prov']} at byte {s['at']}"}[s["op"]]
        print(f"      clause {s['sec']:5} fits: {what}")
    n = len(charter["tests"])
    fall = out["fall"]
    print(f"      tests: {n}, {n - len(fall)} still hold, {len(fall)} would no longer hold" + ("" if fall else ": none"))
    docs = {t["name"]: t["doc"] for t in charter["tests"]}
    for f in fall:
        print(f"         x {f}: {docs[f]}")
    L = out["lint"]
    print(f"      lint: {L['refs']} references, {len(L['dangling'])} dangling ({sum(d['new'] for d in L['dangling'])} new)")
    for d in L["dangling"]:
        tag = ("new" if d["new"] else "old") + (", these words are the repeal" if d["repeals"] else "")
        print(f"         dangling [{tag}] {d['in']}: “{d['ref']}” -> {d['target']}: {d['why']}")
    a = L["article_v"]
    print(f"      Article V: two thirds of each House ({a['house'][0]} of {a['house'][1]}, {a['senate'][0]} of {a['senate'][1]}); "
          f"three fourths of the States ({a['states'][0]} of {a['states'][1]})")
    if a["equal_suffrage"]:
        print("      Article V FLAG: the bill removes words on equal Suffrage in the Senate. Article V: no State loses it without its Consent.")
        for x in a["lost"]:
            print(f"         {x['prov']}: “{x['words']}”")
    if a["senate_words"]:
        print(f"      Article V note: the new words say {', '.join('“' + w + '”' for w in a['senate_words'])}. "
              "The tool reads words only. It cannot tell if equal Suffrage in the Senate changes.")


def main():
    args = sys.argv[1:]
    write = "--json" in args
    files = [a for a in args if a != "--json"]
    failed = False

    def check_(ok, label):
        nonlocal failed
        failed |= not ok
        print(f"   {'OK  ' if ok else 'FAIL'} {label}")
        return ok

    P = load()
    charter = json.loads((ROOT / "data" / "charter.json").read_text(encoding="utf-8"))
    today = charter["today"]
    now = state_on(P, today)

    if files:
        for f in files:
            bill = json.loads(Path(f).read_text(encoding="utf-8"))
            out, _ = outcome(P, charter, bill)
            show_outcome(f"{bill.get('name')}: {bill.get('title')} (day {bill.get('day')})", out, charter)
            failed |= not out["accepted"]
        print("\nRESULT: " + ("FAIL" if failed else "all checks passed"))
        return 1 if failed else 0

    print(f"1. CHARTER: {len(charter['tests'])} tests on the operative text of {today}")
    names = [t["name"] for t in charter["tests"]]
    check_(len(set(names)) == len(names) and all(NAME_RE.match(n) for n in names) and all(t["doc"] for t in charter["tests"]),
           "each test has a name (used one time) and a doc")
    fall = falling(charter, now)
    check_(not fall, f"{len(names) - len(fall)} of {len(names)} tests hold today" + (f"; these do not: {fall}" if fall else ""))
    qs = [q for t in charter["tests"] for q in quotes(t["expr"])]
    pos = [q for q in qs if q[1] is not None and not q[2]]
    neg = [q for q in qs if q[1] is not None and q[2]]
    check_(all(speaks(now, p, w) for p, w, _ in pos), f"{len(pos)} quotations: the words are in the operative text today")
    check_(all(p in P and w.encode() in P[p]["printed"] and not speaks(now, p, w) for p, w, _ in neg),
           f"{len(neg)} quotations that must not be in force: the words are in the text as ratified, and not in the operative text today")
    check_(all(p in P for p, _, _ in qs), "each test names a provision that is in the Constitution")
    check_(today >= last_edit_day(P) and state_on(P, today) == state_on(P, check.END), f"the text of {today} is the text after the last edit ({last_edit_day(P)})")
    groups = {}
    for t in charter["tests"]:
        groups[t["group"]] = groups.get(t["group"], 0) + 1
    print("   groups: " + ", ".join(f"{g} {n}" for g, n in groups.items()))

    print("\n2. LINT TODAY: cross-references in the operative text")
    refs = lint_refs(now)
    kinds = {}
    for r in refs:
        k = "to itself" if r["target"] == r["in"] else "to other text"
        kinds[k] = kinds.get(k, 0) + 1
    print(f"   {len(refs)} references ({', '.join(f'{n} {k}' for k, n in kinds.items())})")
    for r in refs:
        if r["target"] != r["in"] and r["ok"]:
            print(f"   resolved {r['in']}: “{r['ref']}” -> {r['target']}")
    today_dangling = [r for r in refs if not r["ok"]]
    for r in today_dangling:
        print(f"   dangling {r['in']}: “{r['ref']}” -> {r['target']}: {r['why']}" + (" (these words are the repeal)" if r["repeals"] else ""))
    print(f"   {len(today_dangling)} dangling today")

    print("\n3. BILLS")
    bills = [json.loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "data" / "bills").glob("*.json"))]
    bills.sort(key=lambda b: (b.get("order", 0), b["name"]))
    expected = {"format": FORMAT, "today": today,
                "constitution": [{"prov": n, "sha256": sha(t)} for n, t in now.items()],
                "charter": {"tests": len(names), "fall_today": fall},
                "lint_today": {"refs": len(refs), "dangling": [{"in": r["in"], "ref": r["ref"], "target": r["target"], "why": r["why"], "repeals": r["repeals"]} for r in today_dangling]},
                "bills": [], "variants": []}
    for b in bills:
        out, extra = outcome(P, charter, b)
        print(f"   -- {b['kind']}: {b['status']}")
        show_outcome(f"{b['name']}: {b['title']} (day {b['day']})", out, charter)
        ok = out["accepted"] and replay_ok(P, b, *extra)
        ok &= NAME_RE.match(b["name"].lower()) is not None and b["kind"] in ("historical", "hypothetical") and isinstance(b.get("confirmed"), bool)
        ok &= b["kind"] == "hypothetical" or (bool(b.get("source")) and all(s.startswith("https://") for s in b["source"]))
        check_(ok, f"{b['name']}: each clause fits; replay of the edits gives the new text; "
                   + ("text confirmed with the source" if b.get("confirmed") else "hypothetical text" if b["kind"] == "hypothetical" else "TEXT NOT CONFIRMED"))
        expected["bills"].append({"name": b["name"], "file": f"data/bills/{b['name']}.json", "outcome": out})

    print("\n4. SPOILED BILLS: made automatically; each must have the outcome that is expected")
    vs = variants(bills, state_on(P, 20270101))
    tally = {}
    for v in vs:
        out, extra = outcome(P, charter, v["bill"])
        got = None if out["accepted"] else out["error"]["kind"]
        ok = got == v["expect"] and (extra is None or replay_ok(P, v["bill"], *extra))
        if not ok:
            check_(False, f"{v['name']}: expected {v['expect'] or 'accepted'}, got {got or 'accepted'}")
        key = "accepted" if got is None else f"refused ({got})"
        tally[key] = tally.get(key, 0) + 1
        expected["variants"].append({"name": v["name"], "what": v["what"], "bill": v["bill"], "outcome": out})
    refused = sum(n for k, n in tally.items() if k != "accepted")
    check_(refused >= 30, f"{len(vs)} variants: {refused} refused, {len(vs) - refused} accepted")
    for k, n in sorted(tally.items()):
        print(f"      {n:3} {k}")
    for name in ("ERA__strike_wrong_word", "probe__within_twice", "probe__new_references", "probe__strike_clauses", "probe__one_senator"):
        v = next(x for x in expected["variants"] if x["name"] == name)
        show_outcome(f"example {name}: {v['what']}", v["outcome"], charter)

    print("\n5. SELF-TESTS of the word functions and the numbers")
    t = b"abcabcab"
    check_(occurrences(b"aaaa", b"aa") == [0, 1, 2] and occurrences(t, b"abc", 1) == [3] and occurrences(t, b"") == [], "occurrences: overlaps count, empty words never match")
    check_(nearest(b"the cat sat on the mat", b"the mouse") == "the mat" and nearest(b"abc", b"zzz") == "abc" and nearest("a—b".encode(), b"a\xe2\x80x")[:1] == "a",
           "nearest: longest common start, first place wins")
    check_(nearest("—x".encode() + b"y" * 60, b"\x80x") == "", "nearest: a cut inside a UTF-8 character gives no words")
    a = article_v(now, now, [])
    check_((a["house"], a["senate"], a["states"]) == ([290, 435], [67, 100], [38, 50]) and not a["equal_suffrage"],
           "Article V: 290 of 435, 67 of 100, 38 of 50 (brute force)")
    check_(all(speaks(now, p, w) for p, w in EQUAL_SUFFRAGE), "equal Suffrage: each of the 5 groups of words is in force today")
    check_(len(ORDINALS) == 39 and ordinal("Twenty-third") == 23 and ordinal("ninth") == 9, "ordinals: first to thirty-ninth")

    path = ROOT / "data" / "expected.json"
    text = json.dumps(expected, indent=1, ensure_ascii=False) + "\n"
    print("\n6. EXPECTED OUTCOMES (data/expected.json)")
    if write:
        path.write_text(text, encoding="utf-8")
        print(f"   wrote {path.relative_to(ROOT)}: {len(expected['bills'])} bills, {len(expected['variants'])} variants, sha256 {hashlib.sha256(text.encode()).hexdigest()[:16]}")
    elif path.exists():
        check_(json.loads(path.read_text(encoding="utf-8")) == expected, "data/expected.json is the same as the outcomes computed now")
    else:
        check_(False, "data/expected.json is not there. Run: python3 tools/bills.py --json")

    print("\nRESULT: " + ("FAIL" if failed else "all checks passed"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
