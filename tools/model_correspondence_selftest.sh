#!/usr/bin/env bash
# tools/model_correspondence.py must catch a changed Lean definition that the theorems and tools/cases.py do not see.
# Works on a copy of the repository (the .lake build products are the cache). Run after `lake build`.
set -euo pipefail
cd "$(dirname "$0")/.."
source tools/selftest_copy.sh    # into "$tmp/repo"; stops unless the current directory is the copy
fail=0
ok() { echo "[ok] $1"; }
no() { echo "[FAIL] $1"; fail=1; }
file=USC/Model/Apportionment.lean
old='def total (l : List Nat) : Nat := l.foldl (· + ·) 0'
new='def total (l : List Nat) : Nat := if l = [] then 1 else l.foldl (· + ·) 0'
n=$(grep -cxF "$old" "$file" || true)
if [ "$n" != 1 ]; then
  no "the source text of total occurs $n times in $file, not once"
  echo "RESULT: FAIL"; exit 1
fi
python3 - "$file" "$old" "$new" <<'EOF' || { no "the mutation was not made"; echo "RESULT: FAIL"; exit 1; }
import sys
p, old, new = sys.argv[1:]
s = open(p, encoding="utf-8").read()
assert s.count(old) == 1
open(p, "w", encoding="utf-8").write(s.replace(old, new))
EOF
ok "the copy has the mutation: total [] = 1"
if lake build model-oracle >"$tmp/build.log" 2>&1; then ok "lake build model-oracle passes with the mutation"
else no "lake build model-oracle fails with the mutation"; tail -20 "$tmp/build.log"; echo "RESULT: FAIL"; exit 1; fi
if python3 tools/cases.py >"$tmp/cases.log" 2>&1; then ok "python3 tools/cases.py passes with the mutation"
else no "python3 tools/cases.py fails with the mutation"; tail -5 "$tmp/cases.log"; fi
if lake exe model-oracle "$tmp/oracle.json" >"$tmp/oracle.log" 2>&1; then ok "the mutated oracle runs"
else no "the mutated oracle does not run"; tail -5 "$tmp/oracle.log"; echo "RESULT: FAIL"; exit 1; fi
if out=$(python3 tools/model_correspondence.py "$tmp/oracle.json" 2>&1); then no "the comparator passes with the mutation"
elif grep -qF 'Vidhan.US.Apportionment.total' <<<"$out"; then ok "the comparator fails and names Vidhan.US.Apportionment.total"
else no "the comparator fails, but does not name Vidhan.US.Apportionment.total"; echo "$out" | tail -5; fi
[ $fail -eq 0 ] && echo "RESULT: all checks passed" || echo "RESULT: FAIL"
exit $fail
