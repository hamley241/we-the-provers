#!/usr/bin/env python3
"""Run each counterexample of the blind fidelity pass in Lean.

   python3 tools/fidelity/replay.py ANSWERS_DIR OUT.json [--current]

For each unit with a "mismatch" verdict, each call of call2.json is mapped back from the neutral names to the
real names (tools/fidelity/full.json), written as a Lean file, and run with `lake env lean`: first `#eval CALL`,
then `#eval decide (CALL)` for a proposition. The output records, for each call: the real call, the result that
Lean gives, the result that the reviewer said the code gives, and the result that the reviewer said the text gives.
E49 is the special case: its calls were made against the definition before the fix of 2026-12-13, which had no
`disapproved`; each is run twice, with `disapproved` false and true. With `--current` the answers were made against
the code as it is now, and E49 is run as written.
"""
import json, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NS = {"USC/Model.lean": "Vidhan.US"}
for f in (ROOT / "USC/Model").glob("*.lean"):
    NS["USC/Model/" + f.name] = "Vidhan.US." + f.stem


def unmap(call, rename):
    for real, neutral in sorted(rename.items(), key=lambda kv: -len(kv[1])):
        call = re.sub(rf"(?<![\w.']){re.escape(neutral)}(?![\w'])", real, call)
    return call


def run_lean(imports, opens, expr):
    for form in (f"#eval ({expr})", f"#eval decide ({expr})"):
        src = "\n".join(f"import {m}" for m in imports) + "\n" + "".join(f"open {o}\n" for o in opens) + form + "\n"
        with tempfile.NamedTemporaryFile("w", suffix=".lean", delete=False, dir=ROOT / ".lake") as t:
            t.write(src)
        r = subprocess.run(["lake", "env", "lean", t.name], cwd=ROOT, capture_output=True, text=True)
        Path(t.name).unlink()
        out = (r.stdout + r.stderr).strip().replace(str(ROOT) + "/", "").replace(t.name, "<file>")
        if r.returncode == 0:
            return {"form": form.split(" (")[0], "lean": out}
    return {"form": "error", "lean": out[-600:]}


def main():
    ans, out = Path(sys.argv[1]), Path(sys.argv[2])
    current = "--current" in sys.argv[3:]
    old49 = lambda uid: uid == "E49" and not current
    units = {u["id"]: u for u in json.loads((ROOT / "tools/fidelity/full.json").read_text())["units"]}
    jobs = []
    for f in sorted(ans.glob("E*.call2.json")):
        uid = f.name.split(".")[0]
        t = f.read_text(); d = json.loads(t[t.find("{"):t.rfind("}") + 1])
        if d["verdict"] != "mismatch":
            continue
        u = units[uid]
        files = sorted({l[0] for l in u["lean"]})
        imports = sorted({"USC.Model" if p == "USC/Model.lean" else p[:-5].replace("/", ".") for p in files})
        opens = sorted({NS[p] for p in files}) + (["Vidhan.US.Entrenchment.Feature"] if any("Entrenchment" in p for p in files) else [])
        for i, m in enumerate(d["mismatches"]):
            call = unmap(m["call"], u["rename"])
            calls = [call]
            if old49(uid):
                calls = [call.replace(".resolution true false false", ".resolution true false false false", 1),
                         call.replace(".resolution true false false", ".resolution true false false true", 1)]
            for j, c in enumerate(calls):
                jobs.append((uid, i, j, imports, opens, c, m))
    def go(job):
        uid, i, j, imports, opens, c, m = job
        r = run_lean(imports, opens, c)
        return {"unit": uid, "n": i + 1, "variant": (["disapproved=false", "disapproved=true"][j] if old49(uid) else None),
                "call": c, "lean_form": r["form"], "lean_result": r["lean"], "reviewer_code_result": m["code_result"],
                "text_result": m["text_result"], "why": m.get("why", "")}
    with ThreadPoolExecutor(6) as ex:
        rows = list(ex.map(go, jobs))
    out.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    bad = [r for r in rows if r["lean_form"] == "error"]
    print(f"{len(rows)} runs, {len(bad)} did not run")
    for r in bad:
        print(" ", r["unit"], r["n"], r["lean_result"][-200:].replace("\n", " "))


if __name__ == "__main__":
    main()
