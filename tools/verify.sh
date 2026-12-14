#!/usr/bin/env bash
# The full gate of this repository (tools/reproduce.sh runs it from a fresh clone).
# exit 0 = green, exit 1 = a check ran and failed, exit 2 = the gate could not run (missing tool).
set -uo pipefail
cd "$(dirname "$0")/.."

for tool in python3 node git; do
  command -v "$tool" >/dev/null 2>&1 || { echo "verify.sh: '$tool' not found" >&2; exit 2; }
done
export PATH="$HOME/.elan/bin:$PATH"
lake --version >/dev/null 2>&1 || { echo "verify.sh: 'lake' not found (install elan; see REPRODUCING.md)" >&2; exit 2; }

for f in tools/audit.sh tools/audit_selftest.sh tools/model_correspondence.py tools/model_correspondence_selftest.sh tools/leansrc.py tools/scanner_selftest.sh tools/selftest_copy.sh tools/selftest_isolation.sh; do
  [ -f "$f" ] || { echo "verify.sh: $f does not exist"; exit 1; }
done

echo "-> no sorry, no native_decide, no new axioms"
bad=$(grep -rnE '\bsorry\b|\bsorryAx\b|native_decide|(^|[[:space:]])axiom([[:space:]]|$)|\bextern\b' USC USC.lean Leanvidhan Audit.lean ModelOracle.lean 2>/dev/null || true)
[ -z "$bad" ] || { echo "$bad"; exit 1; }
bad=$(grep -nE '\bunsafe\b|implemented_by' ModelOracle.lean 2>/dev/null || true)
[ -z "$bad" ] || { echo "$bad"; exit 1; }

snap() { git ls-files -z --cached --others --exclude-standard -- USC | xargs -0 git hash-object | git hash-object --stdin; }
before=$(snap)
echo "-> Python and JavaScript engines; generated Lean files in step with the data"
bash tools/all.sh || exit 1
[ "$before" = "$(snap)" ] || { echo "generated Lean changed when the tools ran: run 'bash tools/all.sh' and keep its output, or correct the generator"; exit 1; }

echo "-> no Lean statement changed without a record"
python3 tools/statements.py --check || exit 1

# The modules to build. STAGE_FILE (optional) names a file with one Lean module name on each line; without it, build all.
stage="${STAGE_FILE:-}"
if [ -n "$stage" ] && [ -s "$stage" ]; then targets=$(tr '\n' ' ' < "$stage"); else targets=""; fi
# --wfail: a Lean warning (for example the one that `sorry` gives) fails the gate
echo "-> lake build --wfail $targets"
lake build --wfail $targets || exit 1

if [ -z "$targets" ]; then
  echo "-> Lean/Python model correspondence"
  oracle=$(mktemp) || exit 1
  trap 'rm -f "$oracle"' EXIT
  lake build --wfail model-oracle || exit 1
  lake exe model-oracle "$oracle" || exit 1
  python3 tools/model_correspondence.py "$oracle" || exit 1
  echo "-> the correspondence check fails on a changed Lean definition"
  bash tools/model_correspondence_selftest.sh || exit 1
  echo "-> the source scanners fail on a declaration that they do not read"
  bash tools/scanner_selftest.sh || exit 1
  echo "-> axiom audit"
  bash tools/audit.sh || exit 1
  echo "-> the audit fails on each bad form"
  bash tools/audit_selftest.sh || exit 1
fi
echo "all gates green"
