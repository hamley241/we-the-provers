#!/usr/bin/env python3
"""Make data/provisions.json from a git checkout of github.com/JesseKPhillips/USA-Constitution.

The 1787 text is Constitution.md at commit 3e88d89 ("We the People").
Each amendment is read from the commit that added its file, before later edits.
Usage: python3 -I tools/build_text.py <path-to-checkout>
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = sys.argv[1]
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII",
         "XIX", "XX", "XXI", "XXII", "XXIII", "XXIV", "XXV", "XXVI", "XXVII"]
RATIFIED = [17911215] * 10 + [17950207, 18040615, 18651206, 18680709, 18700203, 19130203, 19130408, 19190116, 19200818,
                               19330123, 19331205, 19510227, 19610329, 19640123, 19670210, 19710701, 19920507]


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True, check=True).stdout


def show(path, added=True):
    c = git("log", "--diff-filter=A", "--format=%H", "--", path).split()[-1]
    return git("show", f"{c}:{path}")


def paras(md):
    """Join wrapped lines. One paragraph = one line."""
    out = []
    for block in re.split(r"\n\s*\n", md.strip()):
        t = re.sub(r"\s+", " ", block.replace("**", "")).strip()
        if t:
            out.append(t)
    return out


prov = []
orig = git("show", "3e88d89:Constitution.md")
art, sec, buf = None, None, []


def flush():
    global buf
    if not buf:
        return
    if art is None:
        prov.append({"name": "preamble", "id": "Preamble", "title": "Preamble", "day": 17880621, "text": "\n".join(buf) + "\n"})
    else:
        n = ROMAN.index(art) + 1
        name = f"a{n}" + (f"_s{sec}" if sec else "")
        ident = f"Article {art}" + (f", Section {sec}" if sec else "")
        prov.append({"name": name, "id": ident, "title": ident, "day": 17880621, "text": "\n".join(buf) + "\n"})
    buf = []


for p in paras(orig):
    if p.startswith("# "):
        continue
    m = re.match(r"## Article\. ([IVX]+)\.$", p)
    if m:
        flush(); art, sec = m.group(1), None
        continue
    m = re.match(r"Section\. (\d+)\. +", p)
    if m:
        flush(); sec = m.group(1)
    if art == "VII" and (p.startswith("The Word") or p.startswith("done in Convention")):
        if not any(x["name"] == "a7" for x in prov):
            flush()
            art, sec = "ATT", None
        buf.append(p)
        continue
    buf.append(p)
if art == "ATT":
    prov.append({"name": "attestation", "id": "Attestation", "title": "Attestation", "day": 17880621, "text": "\n".join(buf) + "\n"})
else:
    flush()

am = {}
for path in ["BillOfRights.md"] + [f"amendments/{i:05d}.md" for i in range(11, 28)]:
    cur = None
    for p in paras(show(path)):
        m = re.match(r"## Amendment ([IVX]+)\.?$", p)
        if m:
            cur = m.group(1); am[cur] = []
        elif p.startswith("# "):
            continue
        elif cur:
            am[cur].append(p)
for i, r in enumerate(ROMAN):
    prov.append({"name": f"am{i+1}", "id": f"Amendment {r}", "title": f"Amendment {r}", "day": RATIFIED[i], "text": "\n".join(am[r]) + "\n"})

src = {"repository": "https://github.com/JesseKPhillips/USA-Constitution", "head": git("rev-parse", "HEAD").strip(), "original": "3e88d89"}
(ROOT / "data" / "provisions.json").write_text(json.dumps({"source": src, "provisions": prov}, indent=1, ensure_ascii=False) + "\n")
print(len(prov), "provisions;", sum(len(p["text"].split()) for p in prov), "words")
for p in prov:
    print(f"  {p['name']:12} {p['day']} {len(p['text']):6}  {p['text'][:60]!r}")
