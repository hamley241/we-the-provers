#!/usr/bin/env python3
"""Pin the data. A check that writes its expected file again before it compares cannot see a changed value.
This tool keeps the sha256 of each data file in data/pins.json and fails when a file is different.

Run it LAST in tools/all.sh: the generated data (expected.json, agree.json, mutation.json, powers.json)
must come out equal to the pinned bytes. A change by hand, or a change in an engine, then shows as a failure,
and it needs a deliberate `--write`, which a reviewer sees in the diff of data/pins.json.

Usage: python3 tools/pins.py --check | --write
"""
import hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "data" / "pins.json"
PATTERNS = ["data/provisions.json", "data/supersession.json", "data/charter.json", "data/model_cites.json", "data/model_checks.json", "data/tour.json", "data/deviations.json", "data/fidelity_cases.json", "data/court_points.json",
            "data/expected.json", "data/agree.json", "data/mutation.json", "data/powers.json",
            "data/text_patch_applied_*.json", "data/text_outliers_accepted.json", "data/official_changes.json",
            "data/bills/*.json", "data/rules/*.json", "data/history/*.json", "data/witnesses/*.json"]


def scan():
    out = {}
    for pat in PATTERNS:
        for f in sorted(ROOT.glob(pat)):
            out[str(f.relative_to(ROOT))] = hashlib.sha256(f.read_bytes()).hexdigest()[:16]
    return out


now = scan()
if "--write" in sys.argv:
    STORE.write_text(json.dumps(now, indent=1) + "\n")
    print(f"wrote data/pins.json: {len(now)} files")
    print("RESULT: all checks passed")
    sys.exit(0)
old = json.loads(STORE.read_text()) if STORE.exists() else {}
bad = sorted(f for f in set(old) | set(now) if old.get(f) != now.get(f))
for f in bad:
    print(f"   CHANGED {f}: {old.get(f)} -> {now.get(f)}")
# the README states the number of pinned files: it must be the number here
said = re.findall(r"keeps the sha256 of (\d+) data files", (ROOT / "README.md").read_text(encoding="utf-8"))
if said != [str(len(now))]:
    print(f"   README.md says {said} pinned data files; there are {len(now)}. Correct the number in README.md.")
    print("RESULT: FAIL")
    sys.exit(1)
if bad:
    print("A pinned data file changed. If the change is intended, run `python3 tools/pins.py --write` and say why in the commit message.")
    print("RESULT: FAIL")
    sys.exit(1)
print(f"{len(now)} data files are the same as in data/pins.json")
print("RESULT: all checks passed")
