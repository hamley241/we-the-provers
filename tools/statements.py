#!/usr/bin/env python3
"""Fingerprint of each Lean statement (theorem, cite, test, bill) under USC/. Proofs are not in the hash.

A changed hash means that a statement was changed, added or removed. This stops a silent "fix" that makes
a theorem weaker and keeps its name.

Usage: python3 tools/statements.py            # print
       python3 tools/statements.py --check    # exit 1 if different from data/statements.json
       python3 tools/statements.py --write    # accept the present statements (say why in reports/lean-build.md)
"""
import re, glob, hashlib, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from leansrc import unread_theorems

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "data" / "statements.json"


def scan():
    out = {}
    for f in sorted(glob.glob(str(ROOT / "USC" / "**" / "*.lean"), recursive=True)):
        for ln in unread_theorems(open(f, encoding="utf-8").read()):
            print(f"   FAIL {Path(f).relative_to(ROOT)}:{ln}: a theorem in a form that this scanner does not read (write `theorem <name>` at the start of a line)")
            print("RESULT: FAIL")
            sys.exit(1)
        s = re.sub(r"/-.*?-/", "", open(f, encoding="utf-8").read(), flags=re.S)
        items = [" ".join(m.group(1).split()) for m in re.finditer(r"^(theorem\s+[\w.]+.*?):=", s, re.M | re.S)]
        items += [" ".join(m.group(1).split()) for m in re.finditer(r"^((?:cite|test|bill)\s.*(?:\n  clause .*)*)$", s, re.M)]
        out[str(Path(f).relative_to(ROOT))] = {"count": len(items), "hash": hashlib.sha256("\n".join(items).encode()).hexdigest()[:16]}
    return out


now = scan()
total = sum(v["count"] for v in now.values())
if "--write" in sys.argv:
    STORE.write_text(json.dumps(now, indent=1) + "\n")
    print(f"wrote data/statements.json: {total} statements in {len(now)} files")
    print("RESULT: all checks passed")
    sys.exit(0)
if "--check" in sys.argv:
    old = json.loads(STORE.read_text()) if STORE.exists() else {}
    bad = sorted(f for f in set(old) | set(now) if old.get(f) != now.get(f))
    for f in bad:
        print(f"   CHANGED {f}: {old.get(f)} -> {now.get(f)}")
    if bad:
        print("A Lean statement changed. If the change is intended, run `python3 tools/statements.py --write` and give the reason in reports/lean-build.md.")
        print("RESULT: FAIL")
        sys.exit(1)
    print(f"{total} statements in {len(now)} files are the same as in data/statements.json")
    print("RESULT: all checks passed")
    sys.exit(0)
for f, v in now.items():
    print(f"{v['count']:4d} {v['hash']} {f}")
print(f"{total:4d} TOTAL")
