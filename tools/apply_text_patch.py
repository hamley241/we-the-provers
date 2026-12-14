#!/usr/bin/env python3
"""Apply data/text_patch.json (the result of the witness vote) to data/provisions.json,
and move each quotation in the repository to the corrected words.

A quotation is "stale" when it is in the old text of a provision and not in the new text.
The tool maps its byte span through the replacements and writes the new words.

Usage: python3 tools/apply_text_patch.py [--patch data/<file>.json] [--dry-run]
After a real run: run the generators again (tools/all.sh does that).
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRY = "--dry-run" in sys.argv
QUOTE_KEYS = {"q", "says", "from", "through", "strike", "within", "words_start", "words_end", "after", "replace"}
MIN = 12

prov_file = ROOT / "data" / "provisions.json"
data = json.loads(prov_file.read_text())
PATCH = Path(sys.argv[sys.argv.index("--patch") + 1]) if "--patch" in sys.argv else ROOT / "data" / "text_patch.json"
patch = json.loads(PATCH.read_text())
items = patch["patches"] if isinstance(patch, dict) else patch
applied = data.get("text_patches_applied", [])
if PATCH.name in [a["file"] for a in applied]:
    print("This patch is already applied.")
    sys.exit(0)

OLD, NEW, SPANS = {}, {}, {}
for p in data["provisions"]:
    OLD[p["name"]] = p["text"]
by_prov = {}
for it in items:
    by_prov.setdefault(it["prov"], []).append(it)
for name, its in by_prov.items():
    t = OLD[name]
    spans = []
    for it in its:
        n = t.count(it["old"])
        if n != 1:
            print(f"FAIL {name}: {it['old']!r} is in the text {n} times")
            sys.exit(1)
        i = t.find(it["old"])
        spans.append((i, i + len(it["old"]), it["new"]))
    spans.sort()
    for a, b in zip(spans, spans[1:]):
        if a[1] > b[0]:
            print(f"FAIL {name}: replacements overlap")
            sys.exit(1)
    out, pos = [], 0
    for i, j, new in spans:
        out.append(t[pos:i]); out.append(new); pos = j
    out.append(t[pos:])
    NEW[name] = "".join(out)
    SPANS[name] = spans
for name in OLD:
    NEW.setdefault(name, OLD[name])


def map_span(name, a, b):
    """Old character span [a, b) -> new span. A boundary inside a replaced span keeps the words that
    did not change on its outer side, where that is possible; if not, it moves out to the edge."""
    t = OLD[name]
    shift, na, nb = 0, None, None
    for i, j, new in SPANS.get(name, []):
        if na is None and a < j:
            if a <= i:
                na = a + shift
            else:
                head = t[i:a]
                na = i + shift + (len(head) if new.startswith(head) else 0)
        if nb is None and b <= i:
            nb = b + shift
        if nb is None and b <= j:
            tail = t[b:j]
            nb = i + shift + len(new) - (len(tail) if new.endswith(tail) else 0)
        shift += len(new) - (j - i)
    if na is None:
        na = a + shift
    if nb is None:
        nb = b + shift
    return na, nb


changes = []


def remap(s, hint=None, where=""):
    if len(s) < MIN:
        return s
    cands = [n for n in SPANS if s in OLD[n] and s not in NEW[n]]
    if not cands:
        return s
    if any(s in NEW[n] for n in NEW):          # still a true quotation of some provision
        if hint is None or s in NEW.get(hint, ""):
            return s
    name = hint if hint in cands else cands[0]
    a = OLD[name].find(s)
    na, nb = map_span(name, a, a + len(s))
    new = NEW[name][na:nb]
    if new != s:
        changes.append((where, name, s, new))
    return new


def walk(x, hint, where):
    if isinstance(x, dict):
        h = x.get("prov") or x.get("in") or x.get("provision") or hint
        if not isinstance(h, str):
            h = hint
        out = {}
        for k, v in x.items():
            if k in QUOTE_KEYS and isinstance(v, str):
                out[k] = remap(v, h, where)
            elif k in ("speaks", "not_speaks") and isinstance(v, list) and len(v) == 2 and all(isinstance(e, str) for e in v):
                out[k] = [v[0], remap(v[1], v[0], where)]
            else:
                out[k] = walk(v, h, where)
        return out
    if isinstance(x, list):
        return [walk(e, hint, where) for e in x]
    return x


LIT = re.compile(r'"((?:[^"\\\n]|\\.)*)"')
ESC = {"n": "\n", '"': '"', "\\": "\\", "t": "\t"}


def unesc(s):
    return re.sub(r"\\(.)", lambda m: ESC.get(m.group(1), m.group(0)), s)


def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def rewrite_source(path):
    src = path.read_text()

    def sub(m):
        raw = unesc(m.group(1))
        new = remap(raw, None, str(path.relative_to(ROOT)))
        return m.group(0) if new == raw else '"' + esc(new) + '"'
    out = LIT.sub(sub, src)
    if out != src and not DRY:
        path.write_text(out)


json_files = [ROOT / "data" / n for n in ("supersession.json", "supersession_proposed.json", "charter.json", "model_cites.json", "official_changes.json")]
json_files += sorted((ROOT / "data" / "rules").glob("*.json")) + sorted((ROOT / "data" / "bills").glob("*.json"))
for f in json_files:
    if not f.exists():
        continue
    d = json.loads(f.read_text())
    hint = d.get("prov") if isinstance(d, dict) else None
    new = walk(d, hint, str(f.relative_to(ROOT)))
    if new != d and not DRY:
        f.write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n")

GENERATED = re.compile(r"Generated by")
src_files = [ROOT / "USC" / "Model.lean"] + sorted((ROOT / "USC" / "Model").glob("*.lean")) + sorted((ROOT / "USC" / "Cases").glob("*.lean"))
src_files += [p for p in sorted((ROOT / "tools").glob("*")) if p.suffix in (".py", ".mjs") and p.name != "apply_text_patch.py"]
for f in src_files:
    if f.exists() and not GENERATED.search(f.read_text()[:600]):
        rewrite_source(f)

changed = sum(1 for n in OLD if OLD[n] != NEW[n])
print(f"{len(items)} replacements in {changed} provisions; {len(changes)} quotations moved to the corrected words")
for where, name, old, new in changes:
    print(f"  {where} [{name}]\n     - {old[:110]!r}\n     + {new[:110]!r}")
if not DRY:
    for p in data["provisions"]:
        p["text"] = NEW[p["name"]]
    data.pop("text_patch_applied", None)
    data["text_patches_applied"] = applied + [{"file": PATCH.name, "replacements": len(items), "provisions": changed}]
    prov_file.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print("data/provisions.json is corrected. Run the generators and all checks again.")
else:
    print("dry run: no file changed")
