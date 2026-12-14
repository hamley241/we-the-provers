#!/usr/bin/env bash
# tools/cases.py must catch a manifest that does not define a domain that a predicate uses, a callable one included.
# Works on a copy of the repository: removes `runs_to` from `domains` of data/model_checks.json.
set -euo pipefail
cd "$(dirname "$0")/.."
source tools/selftest_copy.sh    # into "$tmp/repo"; stops unless the current directory is the copy
fail=0
ok() { echo "[ok] $1"; }
no() { echo "[FAIL] $1"; fail=1; }
python3 - <<'EOF' || { no "the mutation was not made"; echo "RESULT: FAIL"; exit 1; }
import json
p = "data/model_checks.json"
m = json.load(open(p, encoding="utf-8"))
assert "runs_to" in m["domains"]
del m["domains"]["runs_to"]
open(p, "w", encoding="utf-8").write(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
EOF
ok "the copy has no domain runs_to"
if out=$(python3 tools/cases.py 2>&1); then no "python3 tools/cases.py passes without the domain runs_to"
elif grep -qF 'uses the domain runs_to, which `domains` does not define' <<<"$out"; then ok "python3 tools/cases.py fails and names runs_to"
else no "python3 tools/cases.py fails, but does not name runs_to"; echo "$out" | tail -5; fi
[ $fail -eq 0 ] && echo "RESULT: all checks passed" || echo "RESULT: FAIL"
exit $fail
