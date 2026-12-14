#!/usr/bin/env python3
"""Write data/agree.json: the sha256 of the operative text of each provision on each
day on which something changes, and on the day before each. Made with the Python
engine (tools/check.py). tools/agree.mjs compares the JavaScript engine with it.

Usage: python3 tools/agree_dump.py          # write data/agree.json
       python3 tools/agree_dump.py --check  # compare with the file, do not write
"""
import hashlib, json, sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check

OUT = check.ROOT / "data" / "agree.json"


def day_before(d: int) -> int:
    x = date(d // 10000, d // 100 % 100, d % 100) - timedelta(days=1)
    return x.year * 10000 + x.month * 100 + x.day


def make():
    prov = json.loads((check.ROOT / "data" / "provisions.json").read_text())["provisions"]
    smap = json.loads((check.ROOT / "data" / "supersession.json").read_text())
    amend_day = {int(p["name"][2:]): p["day"] for p in prov if p["name"].startswith("am")}
    P = check.build(prov, smap, amend_day)
    change = sorted({e["day"] for s in P.values() for e in s["edits"]})
    days = sorted(set(change) | {day_before(d) for d in change} | {check.END})
    sha = lambda b: None if b is None else hashlib.sha256(b).hexdigest()
    return {
        "note": "Made by tools/agree_dump.py with the Python engine (tools/check.py). For each day: the sha256 of the "
                "operative text (UTF-8 bytes) of each provision in the order of data/provisions.json; null = not in force. "
                "The days are each day on which an edit takes effect, the day before each, and 99999999.",
        "change_days": change,
        "provisions": list(P),
        "days": [{"day": d, "sha256": [sha(check.run_edits(s["edits"], d)) for s in P.values()]} for d in days],
        "bytes": {str(d): sum(len(check.run_edits(s["edits"], d) or b"") for s in P.values()) for d in days},
    }


def main():
    data = make()
    text = json.dumps(data, indent=1) + "\n"
    n = len(data["days"]) * len(data["provisions"])
    if "--check" in sys.argv:
        ok = OUT.exists() and json.loads(OUT.read_text()) == data
        print(f"data/agree.json: {len(data['days'])} days x {len(data['provisions'])} provisions = {n} texts: " + ("the same" if ok else "DIFFERENT or missing"))
        print("\nRESULT: " + ("all checks passed" if ok else "FAIL"))
        sys.exit(0 if ok else 1)
    OUT.write_text(text)
    print(f"wrote data/agree.json: {len(data['change_days'])} change days, {len(data['days'])} days x {len(data['provisions'])} provisions = {n} texts")
    print("\nRESULT: all checks passed")


if __name__ == "__main__":
    main()
