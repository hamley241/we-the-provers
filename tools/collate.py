#!/usr/bin/env python3
"""Collation of the text in data/provisions.json against independent witnesses.

Usage:
  python3 -I tools/collate.py                 # read data/witnesses/*.json, write collation + patch
  python3 -I tools/collate.py --src DIR       # first parse the raw witness checkouts in DIR again
                                              # (default DIR: ../src-usc, used only if --src is given)

Writes: data/witnesses/<name>.json (only with --src), data/collation.json, data/text_patch.json.
Never writes data/provisions.json.

Method
  1. Each witness is parsed to {provision name: [paragraphs]}. Headings and section labels are removed.
  2. Normalization (the full list is NORMALIZED below) is applied to all copies.
  3. Each provision is split into word tokens. Each witness is aligned to our copy with
     difflib.SequenceMatcher on a comparison key (letters and digits only, lower case).
  4. A word of our copy that all witnesses match is an anchor. An anchor where a witness has a
     different form is a variant of one word. The words between two anchors are a variant region.
  5. Witnesses vote by family (copies with one upstream source share one vote).
  6. A patch is proposed only if our copy is the outlier and the rules in `decide` are satisfied.

Exit status 1 only if a provision cannot be aligned (or an internal self-test fails).
Python 3 standard library only. Witness files are data. This tool runs no code from them.
"""
import difflib
import html
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WDIR = ROOT / "data" / "witnesses"

NORMALIZED = [
    "Runs of spaces, tabs and line ends are one space. Paragraph breaks are not compared (the count of paragraphs is recorded).",
    "Curly quotation marks and apostrophes are changed to the straight forms.",
    "The dash forms U+2014, U+2013, U+2015 and '--' are one token (U+2014). The spaces around a dash are compared in a separate pass (kind 'dash-spacing').",
    "Headings (Article, Section, Amendment) and section labels at the start of a paragraph ('Section. 1.', 'Section 1.', 'SECTION 1.', '1.') are removed from all copies. Labels are not compared.",
    "Markdown emphasis marks (** __ *) and HTML tags are removed. HTML entities are decoded. No-break space is a space.",
    "GPO House Manual only: annotations are removed, the continuation marks '* * *' are removed, editorial words in brackets of 5 words or less are removed, and the brackets around superseded passages are removed (the spans are recorded in the witness file).",
    "m1mollykay only: a space is added where two sentences are joined without a space ('chosen.Representatives'). The 9 dashes of the file are saved with a wrong encoding (U+00E2 U+0080 U+0080); they are read as U+2014, and this witness does not vote on the spaces around a dash.",
    "Gutenberg only: the text between the START line and the signatures is used; lines are joined.",
    "Signatures are not compared.",
]

# name, directory under --src, family, description, upstream stated by the witness
WITNESSES = [
    ("gpo_hman117", "usgpo_house-manual", "gpo",
     "Constitution in the House Manual, 117th Congress (official GPO XML, USLM schema)",
     "https://github.com/usgpo/house-manual", "117/govinfo-file-names/HMAN-117-constitution.xml"),
    ("cadojo", "cadojo_constitution", "congress-senate",
     "Markdown copy; README says the text is from constitution.congress.gov",
     "https://github.com/cadojo/constitution", "src/"),
    ("publicdocs", "publicdocs_usconstitution", "congress-senate",
     "Markdown copy; the file says the plain text is from www.senate.gov/civics/constitution_item/constitution.htm",
     "https://github.com/publicdocs/usconstitution", "assets/md/constitution.md"),
    ("m1mollykay", "m1mollykay_usa-constitution", "archives.gov",
     "HTML copy of the National Archives transcript (1787 text only, with the note on interlined words)",
     "https://github.com/m1mollykay/usa-constitution", "usa-constitution.html"),
    ("gutenberg5", "GITenberg_The-United-States-Constitution_5", "gutenberg",
     "Project Gutenberg EBook #5 (1787 text only; made in the 1970s, edition 11)",
     "https://github.com/GITenberg/The-United-States-Constitution_5", "5-0.txt"),
    ("koubenecn", "koubenecn_theconstitution", "congress-senate",
     "Markdown copy (1787 text only); no source stated; 85-87% the same readings as the senate.gov copy, with modern spelling",
     "https://github.com/koubenecn/theconstitution", "constitution.md"),
    ("hsurden", "hsurden_us-constitution", "usconstitution.net",
     "XML copy by Harry Surden; no source stated; numbered sections like usconstitution.net",
     "https://github.com/hsurden/us-constitution", "constitution.xml"),
    ("sartaj", "sartaj_United-States-Constitution-Markdown", "usconstitution.net",
     "Markdown copy, one file for each section; no source stated; numbered sections like usconstitution.net",
     "https://github.com/sartaj/United-States-Constitution-Markdown", ""),
    ("markbiek", "markbiek_constitution.json", "usconstitution.net",
     "JSON copy; README says: adapted from www.usconstitution.net/const.txt",
     "https://github.com/markbiek/constitution.json", "constitution.json"),
    ("digitallawyer", "digitallawyer_uslaw", "usconstitution.net",
     "Markdown copy; no source stated; numbered sections like usconstitution.net",
     "https://github.com/digitallawyer/uslaw", "Constitution.md"),
]
NO_DASH_SPACING = {"m1mollykay"}
OURS = "ours"          # data/provisions.json (JesseKPhillips/USA-Constitution), family "jkp"
FAMILY = {w[0]: w[2] for w in WITNESSES}
FAMILY[OURS] = "jkp"

ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII",
         "XVIII", "XIX", "XX", "XXI", "XXII", "XXIII", "XXIV", "XXV", "XXVI", "XXVII"]
NUMWORD = {"ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "FIVE": 5, "SIX": 6, "SEVEN": 7}

# 18th-century forms of the engrossed text and the modern form. Used (1) to measure if a witness keeps
# the old spelling, (2) to class a difference as 'spelling'. Lower case.
OLD_FORMS = {"chuse": "choose", "chusing": "choosing", "defence": "defense", "labour": "labor",
             "behaviour": "behavior", "encreased": "increased", "controul": "control", "erazure": "erasure",
             "offences": "offenses", "it's": "its"}

LABEL = re.compile(r"^(?:(?:Section|SECTION|Sec)\.?\s*\d+\s*[.:]?|\d+\s*[.:])\s+(?=\S)")


# ---------------------------------------------------------------- parsing of witnesses

def clean(s):
    s = html.unescape(s).replace(" ", " ").replace("﻿", "").replace("­", "")
    s = re.sub(r"\*\*|__", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = LABEL.sub("", s)
    return s.strip()


def to_int(tok):
    tok = tok.strip(". ").upper()
    if tok.isdigit():
        return int(tok)
    if tok in ROMAN:
        return ROMAN.index(tok) + 1
    return NUMWORD.get(tok)


def heading_kind(h):
    h = re.sub(r"\(.*?\)", "", h).strip()
    m = re.match(r"(?i)^(article|section|amendment)\.?\s+([A-Za-z0-9]+)\.?$", h)
    if m:
        n = to_int(m.group(2))
        if n is not None:
            return m.group(1).lower(), n
    if re.match(r"(?i)^preamble$", h):
        return "preamble", 0
    return "other", 0


class Sink:
    """Collects paragraphs under provision names."""

    def __init__(self):
        self.prov = defaultdict(list)
        self.art = self.sec = self.am = None
        self.pre = True

    def heading(self, text):
        kind, n = heading_kind(text)
        if kind == "article":
            self.art, self.sec, self.am, self.pre = n, None, None, False
        elif kind == "amendment":
            self.am, self.art, self.sec, self.pre = n, None, None, False
        elif kind == "section" and self.art is not None:
            self.sec = n
        elif kind == "other" and self.art == 7:
            self.art = None          # for example the heading 'AMENDMENTS'
        return kind

    def name(self):
        if self.am is not None:
            return f"am{self.am}"
        if self.art is not None:
            if self.art in (5, 6, 7):
                return f"a{self.art}"
            return f"a{self.art}_s{self.sec}" if self.sec else None
        return "preamble" if self.pre else None

    def para(self, text):
        t = clean(text)
        if not t:
            return
        n = self.name()
        if n == "preamble":
            if not t.lower().startswith("we the people") or self.prov["preamble"]:
                return
        if n == "a7":
            low = t.lower()
            if low.startswith("done in convention") or low.startswith("attest william jackson secretary done"):
                t = re.sub(r"(?i)^attest william jackson secretary ", "", t)
                self.prov["attestation"].append(t)
                self.art = None      # the signatures follow
                return
            if low.startswith("the word"):
                self.prov["attestation"].append(t)
                return
            if self.prov["a7"]:
                return
        if n:
            self.prov[n].append(t)


def parse_markdown(text, sink=None, plain_headings=False):
    sink = sink or Sink()
    for block in re.split(r"\n[ \t]*\n", text.replace("\r", "")):
        lines = [ln for ln in block.split("\n") if ln.strip()]
        buf = []
        for ln in lines:
            m = re.match(r"^\s*#{1,6}\s*(.+?)\s*#*\s*$", ln)
            if m or (plain_headings and heading_kind(ln.strip())[0] in ("article", "amendment")):
                if buf:
                    sink.para(" ".join(buf))
                    buf = []
                sink.heading(m.group(1) if m else ln.strip())
            elif ln.strip().startswith("```"):
                if buf:
                    sink.para(" ".join(buf))
                    buf = []
                sink.art = None
            else:
                buf.append(ln)
        if buf:
            sink.para(" ".join(buf))
    return sink.prov


def parse_cadojo(d):
    sink = Sink()
    files = sorted((d / "src" / "original").glob("*.md"), key=lambda p: (p.name != "preamble.md", p.name))
    files += sorted((d / "src" / "amendments").glob("*.md"))
    for f in files:
        if f.name == "preamble.md":
            sink.pre = True
            sink.art = sink.am = None
        parse_markdown(f.read_text(encoding="utf-8"), sink)
    return sink.prov


def parse_sartaj(d):
    sink = Sink()
    sink.para((d / "0. Preamble.md").read_text(encoding="utf-8"))
    for f in sorted(d.glob("[1-7]. Article */*.md")):
        art = int(f.parent.name[0])
        m = re.match(r"Section (\d+)\.md", f.name)
        sink.heading(f"Article {art}")
        if m:
            sink.heading(f"Section {int(m.group(1))}")
        parse_markdown(f.read_text(encoding="utf-8"), sink)
    for f in sorted((d / "Amendments").glob("Amendment *.md")):
        number = int(re.search(r"(\d+)", f.name).group(1))
        sink.heading(f"Amendment {number}")
        parse_markdown(f.read_text(encoding="utf-8"), sink)
    return sink.prov


def parse_hsurden(d):
    sink = Sink()
    root = ET.parse(d / "constitution.xml").getroot()

    def walk(e):
        typ = e.get("type")
        if typ in ("article", "amendment", "section"):
            sink.heading((e.get("name") or "").strip())
        if e.tag == "content":
            sink.para(e.text or "")
        for c in e:
            walk(c)
    walk(root)
    return sink.prov


def parse_markbiek(d):
    j = json.loads((d / "constitution.json").read_text(encoding="utf-8"))
    sink = Sink()
    sink.para(j["preamble"])
    for a, secs in enumerate(j["articles"], 1):
        sink.heading(f"Article {a}")
        for s, body in enumerate(secs, 1):
            if a <= 4:
                sink.heading(f"Section {s}")
            for p in body.split("\n"):
                sink.para(p)
    # the file gives the attestation inside the last article; Sink.para moves it
    for n, body in enumerate(j["amendments"], 1):
        sink.heading(f"Amendment {n}")
        for p in body.split("\n"):
            sink.para(p)
    return sink.prov


def parse_gutenberg(d):
    t = (d / "5-0.txt").read_text(encoding="utf-8", errors="replace").replace("\r", "")
    i = t.index("THE CONSTITUTION OF THE UNITED STATES OF AMERICA, 1787")
    t = t[i:].split("\n", 1)[1]
    sink = Sink()
    for block in re.split(r"\n[ \t]*\n", t):
        b = " ".join(block.split())
        if not b:
            continue
        if heading_kind(b)[0] == "article":
            sink.heading(b)
            continue
        m = re.match(r"^Section (\d+)\.\s+", b)
        if m and sink.art is not None:
            sink.heading(f"Section {m.group(1)}")
        sink.para(b)
    return sink.prov


def parse_m1mollykay(d):
    t = (d / "usa-constitution.html").read_text(encoding="utf-8", errors="replace")
    t = t.replace("\u00e2\u0080\u0080", "\u2014")       # a dash that was saved with the wrong encoding
    sink = Sink()
    # the file has a broken tag (<h3>Section. 1.<h3>): take the text up to the next h/p/ul tag
    for m in re.finditer(r"<(h[1-6]|p)\b[^>]*>((?:[^<]|<(?!/?(?:h[1-6]|p|ul)\b))*)", t):
        body = re.sub(r"<[^>]+>", " ", m.group(2))
        if not body.strip():
            continue
        body = re.sub(r"(?<=[a-z][.,;:])(?=[A-Z])", " ", " ".join(body.split()))
        if m.group(1) == "p":
            if sink.art == 7:
                # one <p> holds Article VII and the note on interlined words
                k = body.find("The Word")
                if k > 0:
                    sink.para(body[:k])
                    sink.para(body[k:])
                    continue
            sink.para(body)
        else:
            sink.heading(body.replace("Article III.", "Article. III.").replace("Article.", "Article").replace("Section.", "Section"))
    return sink.prov


GPO_NS = "{http://xml.house.gov/schemas/uslm/1.0}"


def parse_gpo(d):
    """Official print. The text of a clause is cut into parts by annotations ('* * *').
    Long brackets mark superseded passages. Short brackets are editorial words."""
    root = ET.parse(d / "117" / "govinfo-file-names" / "HMAN-117-constitution.xml").getroot()
    prov = defaultdict(list)
    brackets = []
    state = {"open": None}

    def name_of(pid):
        m = re.match(r"article-([IVX]+)(?:-(\d+))?", pid)
        if m:
            a = ROMAN.index(m.group(1)) + 1
            return f"a{a}" if a >= 5 else f"a{a}_s{m.group(2)}"
        m = re.match(r"amendment-([IVX]+)", pid)
        if m:
            return f"am{ROMAN.index(m.group(1)) + 1}"
        return {"preamble": "preamble"}.get(pid)

    def take(e, name, newpara):
        s = " ".join("".join(e.itertext()).split())
        cont = s.startswith("* * *")
        s = s.replace("* * *", " ")
        out, pos = [], 0
        for m in re.finditer(r"\[([^\]]*)(\]?)", s):
            out.append(s[pos:m.start()])
            inner = m.group(1)
            if m.group(2) and len(inner.split()) <= 5:
                pass                                   # editorial words: dropped
            else:
                out.append(inner)
                brackets.append({"provision": name, "start": " ".join(inner.split()[:8]), "closed": bool(m.group(2)),
                                 "end": " ".join(inner.split()[-8:]) if m.group(2) else None})
                if not m.group(2):
                    state["open"] = len(brackets) - 1
            pos = m.end()
        rest = s[pos:]
        if "]" in rest and state["open"] is not None:
            head = rest[:rest.index("]")]
            brackets[state["open"]]["end"] = " ".join(head.split()[-8:])
            brackets[state["open"]]["end_provision"] = name
            brackets[state["open"]]["closed"] = True
            state["open"] = None
            rest = rest.replace("]", "", 1)
        out.append(rest)
        s = clean(" ".join(out))
        if not s:
            return
        if (cont or not newpara) and prov[name]:
            prov[name][-1] += " " + s
        else:
            prov[name].append(s)

    def walk(e, name, fresh):
        tag = e.tag.replace(GPO_NS, "")
        if tag in ("note", "meta", "num", "heading", "signatures", "docTitle"):
            return fresh
        pid = e.get("id") or ""
        if tag in ("preamble", "article", "section", "level", "clause", "subsection", "paragraph"):
            nn = name_of(pid)
            if pid == "signatures":
                nn = "attestation"
            if nn:
                name = nn
            fresh = True
        if tag in ("text", "recital", "chapeau", "p", "content") and name and tag != "content":
            if name == "attestation" and not "".join(e.itertext()).strip().lower().startswith("done in convention"):
                return fresh
            take(e, name, fresh)
            return False
        for c in e:
            fresh = walk(c, name, fresh)
        return fresh

    walk(root, None, True)
    return prov, brackets


PARSERS = {
    "cadojo": parse_cadojo,
    "publicdocs": lambda d: parse_markdown((d / "assets/md/constitution.md").read_text(encoding="utf-8")),
    "m1mollykay": parse_m1mollykay,
    "gutenberg5": parse_gutenberg,
    "koubenecn": lambda d: parse_markdown((d / "constitution.md").read_text(encoding="utf-8")),
    "hsurden": parse_hsurden,
    "sartaj": parse_sartaj,
    "markbiek": parse_markbiek,
    "digitallawyer": lambda d: parse_markdown((d / "Constitution.md").read_text(encoding="utf-8")),
}


def parse_all(src):
    WDIR.mkdir(parents=True, exist_ok=True)
    for name, sub, family, desc, url, path in WITNESSES:
        d = Path(src) / sub
        if not d.is_dir():
            print(f"   (skip {name}: {d} is not there)")
            continue
        commit = subprocess.run(["git", "-C", str(d), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        extra = {}
        if name == "gpo_hman117":
            prov, brackets = parse_gpo(d)
            extra["bracketed_passages"] = brackets
        else:
            prov = PARSERS[name](d)
        out = {"name": name, "family": family, "description": desc, "source_url": url, "commit": commit,
               "path": path, "official": name == "gpo_hman117",
               "provisions": {k: v for k, v in prov.items() if v}, **extra}
        (WDIR / f"{name}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- tokens

DASH = "—"
TOKEN = re.compile(r"--+|[—–―]|[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*|[^\sA-Za-z0-9]")
QUOTES = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", " ": " "})
OUR_LABEL = re.compile(r"(?:^|(?<=\n))(?:Section|SECTION)\.? \d+\.\s+")


def tokens(text):
    """-> (list of {t: normalized token, a: start, b: end, w: is a word}, text with straight quotes).
    Words keep an inner hyphen or apostrophe. Each other mark is one token. Offsets are in characters."""
    text = text.translate(QUOTES)
    skip = [(m.start(), m.end()) for m in OUR_LABEL.finditer(text)]
    out = []
    for m in TOKEN.finditer(text):
        if any(a <= m.start() < b for a, b in skip):
            continue
        t = m.group(0)
        if t[0] in "—–―" or t.startswith("--"):
            t = DASH
        out.append({"t": t, "a": m.start(), "b": m.end(), "w": t[0].isalnum()})
    return out, text


def key(t):
    k = re.sub(r"[^0-9a-z]", "", t.lower())
    return k or t


def letters(s):
    return re.sub(r"[^0-9a-z]", "", s.lower())


def words_only(s):
    """Words of a reading; marks are removed, but a hyphen inside a word stays."""
    return [w for w in re.sub(r"[^0-9A-Za-z\s-]", " ", s).split() if w.strip("-")]


def norm_raw(s):
    """Dash forms are one; a run of white space is one space, or one line end if it has a paragraph break."""
    s = re.sub("--+|[\u2013\u2015]", DASH, s)
    return re.sub(r"\s+", lambda m: "\n" if "\n" in m.group(0) else " ", s)


def classify(a, b):
    """Kind of the difference between two readings (token strings)."""
    if a == b:
        return "same"
    if a.lower() == b.lower():
        return "capitalization"
    wa, wb = words_only(a), words_only(b)
    if wa == wb:
        return "punctuation"
    if [w.lower() for w in wa] == [w.lower() for w in wb]:
        return "capitalization+punctuation"
    if letters(" ".join(wa)) == letters(" ".join(wb)):
        return "spacing"                     # hyphen or space between the same letters
    la, lb = [letters(w) for w in wa], [letters(w) for w in wb]
    if la and len(la) == len(lb):
        def near(x, y):
            return (x == y or OLD_FORMS.get(x) == y or OLD_FORMS.get(y) == x
                    or (min(len(x), len(y)) >= 4 and difflib.SequenceMatcher(None, x, y).ratio() >= 0.75))
        if all(near(x, y) for x, y in zip(la, lb)):
            return "spelling"
    return "word"


RANK = ["same", "dash-spacing", "capitalization", "punctuation", "capitalization+punctuation", "spacing", "spelling", "word"]


# ---------------------------------------------------------------- alignment

def align(ours, wit):
    """-> (index in wit or None for each of our tokens, lacuna set, ratio of matched words, coverage)."""
    ka, kb = [key(t["t"]) for t in ours], [key(t["t"]) for t in wit]
    sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
    m = [None] * len(ka)
    lac = set()
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for d in range(i2 - i1):
                m[i1 + d] = j1 + d
        elif (i2 - i1) - (j2 - j1) >= 10:
            lac.update(range(i1, i2))        # the witness does not have this passage
    wi = [i for i, t in enumerate(ours) if t["w"] and i not in lac]
    matched = sum(1 for i in wi if m[i] is not None)
    return m, lac, (matched / len(wi) if wi else 0.0), (len(ka) - len(lac)) / max(1, len(ka))


def gap(toks, text, prev, nxt):
    """Raw text between token prev and token nxt (the ends of the provision if out of range)."""
    n = len(toks)
    s = toks[prev]["b"] if prev >= 0 else (toks[0]["a"] if n else 0)
    e = toks[nxt]["a"] if nxt < n else (toks[-1]["b"] if n else 0)
    return s, max(s, e)


def collate_provision(ours, otext, wits):
    """ours: our tokens; wits: {witness: (tokens, text)}. -> (variants, per-witness info)."""
    n = len(ours)
    al, info = {}, {}
    for w, (wt, wtext) in wits.items():
        m, lac, ratio, cover = align(ours, wt)
        info[w] = {"ratio": round(ratio, 4), "coverage": round(cover, 4), "tokens": len(wt),
                   "aligned": ratio >= 0.6 and cover >= 0.05}
        if info[w]["aligned"]:
            al[w] = (m, lac, wt, wtext)
    variants = []

    def covering(i):
        return [w for w in al if i not in al[w][1]]

    anchor = [ours[i]["w"] and bool(covering(i)) and all(al[w][0][i] is not None for w in covering(i)) for i in range(n)]

    def emit(pos, ours_str, readings, **extra):
        if readings and any(r != ours_str for r in readings.values()):
            variants.append({"position": pos, "char": ours[pos]["a"] if pos < n else len(otext), "ours": ours_str,
                             "readings": readings, **extra})

    prev = -1
    for i in list(range(n)) + [n]:
        if i < n and not anchor[i]:
            continue
        lo, hi = prev + 1, i                 # the tokens between two anchors
        ours_str = " ".join(t["t"] for t in ours[lo:hi])
        s, e = gap(ours, otext, prev, i)
        ours_raw = norm_raw(otext[s:e])
        readings, raws = {}, {}
        for w, (m, lac, wt, wtext) in al.items():
            if any(k in lac for k in range(max(prev, 0), min(i + 1, n))):
                continue
            if (prev >= 0 and m[prev] is None) or (i < n and m[i] is None):
                continue
            jp = m[prev] if prev >= 0 else -1
            jn = m[i] if i < n else len(wt)
            readings[w] = " ".join(t["t"] for t in wt[jp + 1:jn])
            ws, we = gap(wt, wtext, jp, jn)
            raws[w] = norm_raw(wtext[ws:we])
        if ours_str or any(readings.values()):
            emit(lo, ours_str, readings, span=hi - lo, region=[prev, i], raw=dict(raws, **{OURS: ours_raw}))
            if DASH in ours_str:
                same = {w: raws[w].replace("\n", " ") for w in readings if readings[w] == ours_str and w not in NO_DASH_SPACING}
                emit(lo, ours_raw.replace("\n", " "), same, span=hi - lo, region=[prev, i], kind="dash-spacing")
        if i < n:
            emit(i, ours[i]["t"], {w: al[w][2][al[w][0][i]]["t"] for w in covering(i)}, span=1)
        prev = i
    return variants, info


def vote(ours_str, readings):
    """Family-weighted vote of all copies. -> (majority reading or None, {reading: weight}, total)."""
    all_r = dict(readings)
    all_r[OURS] = ours_str
    fam = defaultdict(list)
    for w, r in all_r.items():
        fam[FAMILY[w]].append(r)
    weight = Counter()
    for f, rs in fam.items():
        for r in rs:
            weight[r] += 1.0 / len(rs)
    total = sum(weight.values())
    best, bw = weight.most_common(1)[0]
    return (best if bw > total / 2 + 1e-9 else None), {r: round(x, 3) for r, x in weight.items()}, round(total, 3)


# ---------------------------------------------------------------- patch

def decide(v, literal, maj):
    """Patch rules for a place where our copy is not the majority. -> (propose, confidence, reason)."""
    readers = v["readings"]
    pro = [w for w, r in readers.items() if r == maj]
    con = [w for w, r in readers.items() if r != maj]
    fam_pro = {FAMILY[w] for w in pro}
    if len(fam_pro) < 2:
        return False, None, "fewer than 2 independent families have the majority reading"
    lit = [w for w in readers if w in literal]
    lit_pro = [w for w in lit if readers[w] == maj]
    if len(lit_pro) != len(lit) or len({FAMILY[w] for w in lit_pro}) < 2:
        return False, None, ("the witnesses that keep the 18th-century spelling are not unanimous: "
                             f"{len(lit_pro)} of {len(lit)} have the majority reading")
    if not con and len(fam_pro) >= 3:
        return True, "high", f"all {len(pro)} witnesses ({len(fam_pro)} families) agree against our copy"
    return True, "medium", (f"{len(pro)} witnesses in {len(fam_pro)} families against our copy; "
                            f"{len(con)} modernized witnesses have another reading" if con else
                            f"all {len(pro)} witnesses agree against our copy, but they are only {len(fam_pro)} families")


def make_patch(text, toks, v, new_raw):
    """Exact (old, new) for a variant. `text` has straight quotes, the same length as the provision text."""
    n = len(toks)
    if "region" in v:
        prev, nxt = v["region"]
        s, e = gap(toks, text, prev, nxt)
        g = text[s:e]
        lead, trail = g[:len(g) - len(g.lstrip())], g[len(g.rstrip()):]
        core = new_raw.strip()
        if core:
            # white space: our own where the witness also has white space (our paragraph breaks stay);
            # none where the witness has none
            new_gap = ((lead or " ") if new_raw[:1].isspace() else "") + core + ((trail or " ") if new_raw[-1:].isspace() else "")
        else:
            new_gap = "" if not new_raw else ("\n" if "\n" in g else " ")
        a, b = max(prev, 0), min(nxt, n - 1)
    else:
        i = v["position"]
        s, e = toks[i]["a"], toks[i]["b"]
        new_gap = new_raw
        a = b = i
    while True:
        S, E = min(toks[a]["a"], s), max(toks[b]["b"], e)
        if text.count(text[S:E]) == 1 or (a == 0 and b == n - 1):
            break
        a, b = max(a - 1, 0), min(b + 1, n - 1)
    return text[S:E], text[S:s] + new_gap + text[e:E], (S, E, s, e, new_gap)


# ---------------------------------------------------------------- main

def load_witnesses():
    out = {}
    for name, *_ in WITNESSES:
        f = WDIR / f"{name}.json"
        if f.exists():
            out[name] = json.loads(f.read_text(encoding="utf-8"))
    return out


def old_spelling_score(ptok, wtok):
    """(kept, seen): the 18th-century forms of our copy that each witness has in the same place."""
    score = {}
    for w in wtok:
        kept = seen = 0
        for name, (ours, _) in ptok.items():
            if name not in wtok[w]:
                continue
            m, lac, _, _ = align(ours, wtok[w][name][0])
            for i, t in enumerate(ours):
                if t["t"].lower() in OLD_FORMS and "'" not in t["t"] and i not in lac:
                    seen += 1
                    kept += m[i] is not None
        score[w] = (kept, seen)
    return score


def collate_all(prov, ptok, wtok, W):
    result, failed = [], []
    for p in prov:
        name = p["name"]
        wits = {w: wtok[w][name] for w in W if name in wtok[w]}
        variants, info = collate_provision(ptok[name][0], ptok[name][1], wits)
        ok = [w for w in info if info[w]["aligned"]]
        bad = [w for w in info if not info[w]["aligned"]]
        if not ok:
            failed.append(f"{name} (no witness)")
        if bad:
            failed.append(f"{name} ({', '.join(bad)})")
        for v in variants:
            maj, weights, total = vote(v["ours"], v["readings"])
            v["majority"], v["weights"], v["voters"] = maj, weights, total
            if "kind" not in v:
                kinds = [classify(v["ours"], r) for r in v["readings"].values()]
                v["kind"] = classify(v["ours"], maj) if maj is not None and maj != v["ours"] else max(kinds, key=RANK.index)
            v["ours_is_outlier"] = maj is not None and maj != v["ours"]
            # no majority, but no witness has the reading of our copy: the candidate is the most common reading
            v["ours_is_alone"] = maj is None and v["ours"] not in v["readings"].values()
            if v["ours_is_alone"]:
                top = sorted(weights.items(), key=lambda kv: -kv[1])
                v["candidate"] = top[0][0] if len(top) == 1 or top[0][1] > top[1][1] else None
                if v["candidate"] is None:
                    v["ours_is_alone"] = False
                else:
                    v["kind"] = classify(v["ours"], v["candidate"]) if v["kind"] != "dash-spacing" else v["kind"]
        result.append({"name": name, "tokens": len(ptok[name][0]), "words": sum(t["w"] for t in ptok[name][0]),
                       "paragraphs": p["text"].count("\n"),
                       "witnesses": {w: dict(info[w], paragraphs=len(W[w]["provisions"][name])) for w in info},
                       "variants": variants})
    return result, failed


def main():
    args = sys.argv[1:]
    if "--src" in args:
        k = args.index("--src")
        src = args[k + 1] if k + 1 < len(args) else str(ROOT.parent / "src-usc")
        print(f"0. PARSE raw witnesses from {src}")
        parse_all(src)
    data = json.loads((ROOT / "data" / "provisions.json").read_text(encoding="utf-8"))
    prov = data["provisions"]
    order = [p["name"] for p in prov]
    W = load_witnesses()
    if not W:
        print("no witness files in data/witnesses; run with --src DIR")
        print("\nRESULT: FAIL")
        sys.exit(1)
    ptok = {p["name"]: tokens(p["text"]) for p in prov}
    wtok = {w: {n: tokens("\n".join(ps)) for n, ps in W[w]["provisions"].items()} for w in W}

    print(f"1. WITNESSES: {len(W)} (+ our copy), {len(set(FAMILY[w] for w in W))} families")
    score = old_spelling_score(ptok, wtok)
    literal = set()
    for w in W:
        kept, seen = score[w]
        if seen and kept / seen >= 0.9:
            literal.add(w)
        words = sum(sum(t["w"] for t in tk) for tk, _ in wtok[w].values())
        print(f"   {w:14} family {FAMILY[w]:19} {len(wtok[w]):2} provisions {words:5} words  commit {W[w]['commit'][:10]}  "
              f"old spelling kept {kept}/{seen}{'  (literal)' if w in literal else '  (modernized)'}")

    print("\n2. ALIGNMENT of the 53 provisions")
    result, failed = collate_all(prov, ptok, wtok, W)
    counts, counts_outlier = Counter(), Counter()
    by_check = 0
    checks = []            # official pages (answers from WebFetch, written by hand): a tie-breaker
    f = WDIR / "official_checks.json"
    if f.exists():
        checks = json.loads(f.read_text(encoding="utf-8"))["checks"]
    pair_same, pair_all = Counter(), Counter()
    patch, rejected = [], []
    for p, r in zip(prov, result):
        name = p["name"]
        for v in r["variants"]:
            counts[v["kind"]] += 1
            rd = dict(v["readings"], **{OURS: v["ours"]})
            ws = sorted(rd)
            for x in ws:
                for y in ws:
                    if x < y:
                        pair_all[(x, y)] += 1
                        pair_same[(x, y)] += rd[x] == rd[y]
            if not (v["ours_is_outlier"] or v["ours_is_alone"]):
                # a place that the vote does not decide, but an official page was asked about it
                c = [c for c in checks if c["prov"] == name and c["ours"] == v["ours"]
                     and c["majority"] in v["readings"].values() and c["majority"] != v["ours"]
                     and c.get("near", "") in ptok[name][1][max(0, v["char"] - 40):v["char"] + 40]]
                if not c:
                    continue
                maj = c[0]["majority"]
                pro = sorted(w for w, x in v["readings"].items() if x == maj)
                why = (f"the vote does not decide this place: {len(pro)} witnesses in {len({FAMILY[w] for w in pro})} families "
                       f"have this reading, {len(v['readings']) - len(pro)} have another")
                good, conf = False, None
                by_check += 1
            else:
                counts_outlier[v["kind"]] += 1
                maj = v["majority"] if v["ours_is_outlier"] else v["candidate"]
                good, conf, why = decide(v, literal, maj)
                if good and v["ours_is_alone"]:
                    conf, why = "medium", "no majority, but no witness has the reading of our copy; " + why
            pro = sorted(w for w, x in v["readings"].items() if x == maj)
            if "region" in v and v["kind"] != "dash-spacing":
                forms = Counter()
                for w in pro:
                    forms[v["raw"][w]] += 1.0 / sum(1 for x in pro if FAMILY[x] == FAMILY[w])
                # spacing of the new words: the form of most families, then of most witnesses, then of the official print
                new_raw = max(forms, key=lambda r: (round(forms[r], 6), sum(v["raw"][w] == r for w in pro),
                                                    any(v["raw"][w] == r and W[w].get("official") for w in pro)))
            else:
                new_raw = maj
            old, new, at = make_patch(ptok[name][1], ptok[name][0], v, new_raw)
            orig = p["text"][at[0]:at[1]]          # the same place with the quote marks of our file
            if orig != old:
                new = new.replace('"', "“", 1).replace('"', "”", 1) if "“" in orig else new
                old = orig
            item = {"prov": name, "old": old, "new": new, "kind": v["kind"], "position": v["position"], "char": v["char"],
                    "ours": v["ours"], "majority": maj, "confidence": conf, "reason": why,
                    "witnesses": {"for": pro, "against": {w: x for w, x in sorted(v["readings"].items()) if x != maj}},
                    "official_check": None, "_at": at}
            (patch if good else rejected).append(item)
        nv = len(r["variants"])
        no = sum(v["ours_is_outlier"] or v["ours_is_alone"] for v in r["variants"])
        allok = all(i["aligned"] for i in r["witnesses"].values()) and r["witnesses"]
        print(f"   {'OK  ' if allok else 'FAIL'} {name:11} {r['words']:4} words  {len(r['witnesses']):2} witnesses  "
              f"{nv:3} places differ, our copy is the outlier in {no}")

    kept, dropped = [], []
    for it in patch + rejected:
        for c in checks:
            if (c["prov"] == it["prov"] and c["ours"] == it["ours"] and c["majority"] == it["majority"]
                    and c.get("near", "") in ptok[it["prov"]][1][max(0, it["char"] - 40):it["char"] + 40]):
                it["official_check"] = {k: c[k] for k in ("verdict", "promote", "official_reading", "source_url", "note") if k in c}
        oc = it["official_check"]
        if it in patch:
            if oc and oc["verdict"] == "contradicts":
                it["reason"] += "; NOT proposed: the official page has the reading of our copy"
                it["confidence"] = None
                dropped.append(it)
            else:
                if oc and oc["verdict"] == "confirms":
                    it["confidence"] = "high"
                    it["reason"] += "; the official page confirms"
                kept.append(it)
        elif oc and oc["verdict"] == "confirms" and oc.get("promote", True):
            it["confidence"] = "medium"
            it["reason"] = "tie-break by the official page: " + it["reason"]
            kept.append(it)
        else:
            dropped.append(it)
    kept.sort(key=lambda it: (order.index(it["prov"]), it["position"]))
    # patches that touch the same words become one patch
    merged = []
    for it in kept:
        last = merged[-1] if merged else None
        if last and last["prov"] == it["prov"] and last["_at"][1] > it["_at"][0]:
            t = ptok[it["prov"]][1]
            parts = last.pop("parts", None) or [dict(last)]
            parts.append(dict(it))
            S, E = min(x["_at"][0] for x in parts), max(x["_at"][1] for x in parts)
            new = t[S:E]
            for x in sorted(parts, key=lambda x: -x["_at"][2]):
                new = new[:x["_at"][2] - S] + x["_at"][4] + new[x["_at"][3] - S:]
            last.update(old=next(p["text"] for p in prov if p["name"] == it["prov"])[S:E], new=new,
                        kind="+".join(dict.fromkeys(x["kind"] for x in parts)),
                        ours=" ... ".join(x["ours"] for x in parts), majority=" ... ".join(x["majority"] for x in parts),
                        confidence="medium" if any(x["confidence"] == "medium" for x in parts) else "high",
                        reason="; ".join(dict.fromkeys(x["reason"] for x in parts)), _at=(S, E, S, E, new))
            last["parts"] = [{k: x[k] for k in ("position", "kind", "ours", "majority", "confidence", "witnesses", "official_check")} for x in parts]
            last["_n"] = len(parts)
        else:
            merged.append(it)
    n_places = len(kept)
    kept = merged
    dropped.sort(key=lambda it: (order.index(it["prov"]), it["position"]))

    # self-test: each 'old' is in the provision one time, no two patches overlap, and after the patch
    # the collation has no outlier at the patched places
    text = {p["name"]: p["text"] for p in prov}
    problems = []
    by_prov = defaultdict(list)
    for it in kept:
        if text[it["prov"]].count(it["old"]) != 1 or it["old"] == it["new"]:
            problems.append(f"patch is not exact: {it['prov']} {it['old']!r}")
        by_prov[it["prov"]].append(it)
    outliers_before = sum(counts_outlier.values())
    patched_prov = []
    for p in prov:
        t = p["text"]
        items = sorted(by_prov.get(p["name"], []), key=lambda it: it["_at"])
        for x, y in zip(items, items[1:]):
            if x["_at"][1] > y["_at"][0]:
                problems.append(f"patches overlap: {p['name']} {x['old']!r} and {y['old']!r}")
        for it in reversed(items):
            if t.count(it["old"]) == 1:
                t = t.replace(it["old"], it["new"])
        patched_prov.append(dict(p, text=t))
    r2, f2 = collate_all(patched_prov, {p["name"]: tokens(p["text"]) for p in patched_prov}, wtok, W)
    outliers_after = sum(v["ours_is_outlier"] or v["ours_is_alone"] for r in r2 for v in r["variants"])
    expected = outliers_before + by_check - n_places
    if outliers_after > expected or f2:
        problems.append(f"after the patch the outliers are {outliers_after}, expected {expected} or less")
    for it in kept + dropped:
        del it["_at"]
        it.pop("_n", None)

    (ROOT / "data" / "collation.json").write_text(json.dumps({
        "note": "Made by tools/collate.py. 'position' is the index of the token in our copy after normalization (words and marks are tokens; section labels are not counted); 'char' is the character offset in the provision text. A variant with 'region' is the text between two words that all witnesses have; 'readings' has one token string for each witness that has the passage, 'raw' the same with the original spacing. 'majority' is the family-weighted majority of all copies (our copy is one family), or null. 'ours_is_outlier': there is a majority and it is not our reading. 'ours_is_alone': there is no majority, no witness has our reading, and 'candidate' is the most common reading.",
        "normalized": NORMALIZED,
        "base": data["source"],
        "families": {f: sorted(w for w in W if FAMILY[w] == f) for f in sorted(set(FAMILY[w] for w in W))},
        "witnesses": {w: dict({k: W[w][k] for k in ("family", "description", "source_url", "commit", "path", "official")},
                              literal_spelling=w in literal, old_forms_kept=list(score[w])) for w in W},
        "summary": {"places_that_differ": sum(counts.values()), "by_kind": dict(counts),
                    "our_copy_is_outlier": outliers_before, "outlier_by_kind": dict(counts_outlier),
                    "patches_proposed": len(kept), "places_patched": n_places, "outliers_not_proposed": len(dropped),
                    "outliers_after_patch": outliers_after},
        "provisions": result}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "data" / "text_patch.json").write_text(json.dumps({
        "note": "Proposed replacements for data/provisions.json. NOT applied. Each 'old' is in the text of the provision exactly one time; apply all patches of a provision to the original text (they do not overlap). confidence: high = all witnesses (3 families or more) agree against our copy, or an official page confirms; medium = see 'reason'. 'not_proposed' are places where our copy is the outlier in the vote but the rules do not permit a patch.",
        "rules": ["2 or more independent families must have the majority reading",
                  "all witnesses that keep the 18th-century spelling (literal witnesses) must have the majority reading: modernized witnesses cannot outvote the engrossed text",
                  "an official page that has the reading of our copy stops the patch; an official page that confirms the majority reading permits a patch that the vote alone does not (WebFetch answers in data/witnesses/official_checks.json)"],
        "patches": kept, "not_proposed": dropped}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    print("\n3. PLACES THAT DIFFER, by kind (all / our copy is the outlier)")
    for k in RANK[1:]:
        if counts[k]:
            print(f"   {k:27} {counts[k]:4} / {counts_outlier[k]:3}")
    print(f"   {'total':27} {sum(counts.values()):4} / {outliers_before:3}")

    print("\n4. AGREEMENT between copies at the places that differ (% same reading)")
    names = [OURS] + list(W)
    print("   " + " " * 14 + "".join(f"{x[:4]:>5}" for x in names))
    for x in names:
        row = []
        for y in names:
            a = pair_all[tuple(sorted((x, y)))]
            row.append("    -" if x == y else (f"{100 * pair_same[tuple(sorted((x, y)))] // a:4d}%" if a else "    ."))
        print(f"   {x:14}" + "".join(row))

    conf = Counter(it["confidence"] for it in kept)
    print(f"\n5. PATCH: {len(kept)} replacements for {n_places} places (high {conf['high']}, medium {conf['medium']}); "
          f"{len(dropped)} outliers not proposed; outliers after the patch: {outliers_after}")
    for it in kept:
        oc = it["official_check"]
        print(f"   {it['prov']:11} {it['kind']:14} {it['ours']!r} -> {it['majority']!r}  [{it['confidence']}"
              f"{', official page: ' + oc['verdict'] if oc else ''}]")
    print("   not proposed:")
    for it in dropped:
        oc = it["official_check"]
        print(f"   {it['prov']:11} {it['kind']:14} {it['ours']!r} -> {it['majority']!r}"
              f"{'  [official page: ' + oc['verdict'] + ']' if oc else ''}")
    print("   wrote data/collation.json, data/text_patch.json")

    # effect of the patch on the other data: the supersession map, its citations, the rule quotations
    print("\n6. EFFECT of the patch on other data (nothing is changed; this is a test in memory)")
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("check", ROOT / "tools" / "check.py")
        check = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(check)
        smap = json.loads((ROOT / "data" / "supersession.json").read_text(encoding="utf-8"))
        amend_day = {int(p["name"][2:]): p["day"] for p in prov if p["name"].startswith("am")}
        try:
            P = check.build(patched_prov, smap, amend_day)
            bad = [c["name"] for c in smap["cites"]
                   if c["says"].encode() not in (check.run_edits(P[c["in"]]["edits"], c["day"]) or b"")]
            print(f"   supersession map: all {len(smap['entries'])} entries find their words in the patched text; "
                  f"citations that fail: {bad or 'none'}")
        except check.EditError as err:
            print(f"   supersession map: an entry must change with the patch: {err}")
    except Exception as err:                      # the engine is not ours; a failure here is a note
        print(f"   (tools/check.py was not used: {err})")
    ptext = {p["name"]: p["text"] for p in patched_prov}
    broken, total = [], 0
    for rf in sorted((ROOT / "data" / "rules").glob("*.json")):
        try:
            rj = json.loads(rf.read_text(encoding="utf-8"))
        except ValueError:
            continue
        for r in rj.get("rules", []):
            q = r.get("q")
            if not q or rj.get("prov") not in text:
                continue
            total += 1
            if q in text[rj["prov"]] and q not in ptext[rj["prov"]]:
                broken.append(f"{rj['prov']}: {q[:70]!r}")
    print(f"   rule quotations (data/rules): {total} read; {len(broken)} are in the present text but not in the patched text")
    for b in broken:
        print(f"      {b}")

    if failed or problems:
        for x in failed:
            print(f"   FAIL cannot align {x}")
        for x in problems:
            print(f"   FAIL {x}")
        print("\nRESULT: FAIL")
        sys.exit(1)
    print("\nRESULT: all checks passed")


if __name__ == "__main__":
    main()
