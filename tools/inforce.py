#!/usr/bin/env python3
"""Print the words of one provision that are in force on a day.
Usage: python3 tools/inforce.py a1_s3 19200101"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check

name, day = sys.argv[1], int(sys.argv[2])
prov = json.loads((check.ROOT / "data" / "provisions.json").read_text())["provisions"]
smap = json.loads((check.ROOT / "data" / "supersession.json").read_text())
days = {int(p["name"][2:]): p["day"] for p in prov if p["name"].startswith("am")}
t = check.run_edits(check.build(prov, smap, days)[name]["edits"], day)
print("(not in force)" if t is None else t.decode(), end="")
