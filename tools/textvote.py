#!/usr/bin/env python3
"""The witness vote as a gate. tools/collate.py reports; this tool fails.

FAIL if the vote proposes a correction that is not applied, or if the places where our text is an
outlier are not exactly the places accepted in data/text_outliers_accepted.json (each with its reason).
Run tools/collate.py first: it writes data/text_patch.json.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
tp = json.loads((ROOT / "data" / "text_patch.json").read_text())
acc_file = ROOT / "data" / "text_outliers_accepted.json"
key = lambda x: [x["prov"], x["old"], x["new"]]
now = sorted(key(x) for x in tp["not_proposed"])
if "--write" in sys.argv:
    acc_file.write_text(json.dumps({"note": "Places where our text differs from the majority of the witness copies, and stays. tools/textvote.py fails if this list and the vote differ.",
                                    "accepted": [{"prov": x["prov"], "ours": x["old"], "majority": x["new"], "reason": x.get("reason", "")} for x in sorted(tp["not_proposed"], key=key)]},
                                   indent=1, ensure_ascii=False) + "\n")
acc = json.loads(acc_file.read_text())["accepted"] if acc_file.exists() else []
want = sorted([a["prov"], a["ours"], a["majority"]] for a in acc)
bad = False
for x in tp["patches"]:
    bad = True
    print(f"   FAIL the vote proposes a correction that is not applied: {x['prov']}: {x['old']!r} -> {x['new']!r} ({x.get('confidence')})")
for k in now:
    if k not in want:
        bad = True
        print(f"   FAIL our text is an outlier in a place that is not accepted: {k}")
for k in want:
    if k not in now:
        bad = True
        print(f"   FAIL an accepted outlier is not in the vote now: {k}")
print(f"{len(tp['patches'])} corrections not applied; {len(now)} outliers, {len(want)} accepted")
print("RESULT: FAIL" if bad else "RESULT: all checks passed")
sys.exit(1 if bad else 0)
