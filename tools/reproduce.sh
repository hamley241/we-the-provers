#!/usr/bin/env bash
# Reproduce every check from a fresh clone: see REPRODUCING.md.
# Checks the prerequisites and that site/index.html is fresh (tools/page_fresh.sh), then runs the full gate
# (tools/verify.sh with no STAGE_FILE: tools/all.sh, lake build --wfail, the model oracle and tools/model_correspondence.py, the self-tests,
# tools/audit.sh), then prints the commit and the counts. Exit 0 and "RESULT: all checks passed" only if each
# step passes and no step changed the tree. 
set -uo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.elan/bin:$PATH"

echo "== prerequisites"
missing=0
need() { echo "MISSING: $1"; echo "  install: $2"; missing=1; }
# Install commands: macOS with Homebrew / Debian or Ubuntu with apt; the download page if neither fits.
if command -v git >/dev/null 2>&1; then echo "git: $(git --version)"
else need git "brew install git / sudo apt install git (or https://git-scm.com/downloads)"; fi
py_install="brew install python@3.12 / sudo apt install python3.12 (or https://www.python.org/downloads/)"
# Python 3.9 or later: tools/cases.py uses ast.unparse (3.9) and tools/model_correspondence.py str.removeprefix (3.9);
# no tool uses a 3.10 feature. Python 3.8 fails at ast.unparse. CI runs tools/all.sh with 3.9 (job python-minimum).
if command -v python3 >/dev/null 2>&1; then
  pyv=$(python3 -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])')
  if python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))'; then echo "python3: $pyv (3.9 or later needed)"
  else need "python3 3.9 or later (found $pyv)" "$py_install"; fi
else need "python3 3.9 or later" "$py_install"; fi
# Node 15 or later: the tools use the logical assignment operators (&&=, ||=, Node 15), top-level await and
# node: imports in ES modules. Tested with Node 22 (CI) and 26.
node_install="brew install node@22 / sudo apt install nodejs (check that it is 15 or later; else https://nodejs.org/, 22 LTS)"
if command -v node >/dev/null 2>&1; then
  nv=$(node --version)
  if [ "$(echo "$nv" | sed -E 's/^v([0-9]+).*/\1/')" -ge 15 ] 2>/dev/null; then echo "node: $nv (15 or later needed)"
  else need "node 15 or later (found $nv)" "$node_install"; fi
else need "node 15 or later" "$node_install"; fi
want=$(sed -E 's/.*:v?//' lean-toolchain)
if command -v elan >/dev/null 2>&1 && command -v lake >/dev/null 2>&1; then
  # lake in this directory uses the toolchain in lean-toolchain; elan downloads it on first use
  if lv=$(lake --version 2>&1) && echo "$lv" | grep -q "Lean version $want"; then echo "lake: $lv"
  else echo "$lv"; need "Lean toolchain $want (from lean-toolchain)" "elan toolchain install $(cat lean-toolchain)"; fi
else need "elan and lake" "curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none"; fi
if [ $missing -ne 0 ]; then echo "a prerequisite is missing"; echo "RESULT: FAIL"; exit 1; fi

commit=$(git rev-parse HEAD)
snap() { { git status --porcelain=v1 -uall; git diff HEAD --binary; git ls-files -z -o --exclude-standard | xargs -0 git hash-object --; } | git hash-object --stdin; }
before=$(snap)
dirty=$(git status --porcelain -uall)
echo "== commit $commit"
if [ -z "$dirty" ]; then echo "tree: clean"
else echo "tree: changed ($(echo "$dirty" | wc -l | tr -d ' ') paths): the result is for this commit plus these changes"; echo "$dirty"; fi

# tools/verify.sh builds only part of the modules when STAGE_FILE names a file that is not empty.
if [ -n "${STAGE_FILE:-}" ]; then
  echo "STAGE_FILE is set, so tools/verify.sh would run only part of the checks. Unset it and run again."; echo "RESULT: FAIL"; exit 1
fi

# Before the gate: tools/all.sh (in the gate) writes site/index.html again, so only here can a stale page fail.
echo "== the page is fresh: tools/page_fresh.sh"
page=0
bash tools/page_fresh.sh || page=1

log=$(mktemp) || exit 1
trap 'rm -f "$log"' EXIT
echo "== full gate: tools/verify.sh"
bash tools/verify.sh 2>&1 | tee "$log"
gate=${PIPESTATUS[0]}

echo "== summary"
fail=0
[ "$page" -eq 0 ] || { echo "site/index.html is stale, or launch/index.html (tools/page_fresh.sh)"; fail=1; }
[ "$gate" -eq 0 ] || { echo "the gate failed (exit $gate)"; fail=1; }
grep -q '^-> the audit fails on each bad form' "$log" || { echo "the gate did not run the full set of checks"; fail=1; }
if [ -z "$dirty" ]; then
  [ -z "$(git status --porcelain -uall)" ] || { echo "a step changed the tree:"; git status --porcelain -uall; fail=1; }
else
  [ "$before" = "$(snap)" ] || { echo "a step changed the tree:"; git status --porcelain -uall; fail=1; }
fi
# Each count must be present and in the expected form; else the result is FAIL.
count() { # $1 name, $2 value, $3 extended regex for the whole value
  if [ -n "$2" ] && printf '%s\n' "$2" | grep -Eqx "$3"; then echo "$2"
  else echo "could not read the count: $1"; fail=1; fi
}
statements=$(grep -E '^[0-9]+ statements in [0-9]+ files' "$log" | tail -1)
theorems=$(grep -E '^[0-9]+ theorems examined' "$log" | tail -1)
checks=$(python3 -c 'import json; print(len(json.load(open("data/model_checks.json"))["theorems"]))' 2>/dev/null)
oracle=$(grep -E '^[0-9]+ oracle rows' "$log" | tail -1)
echo "commit: $commit"
count "statements" "$statements" '[0-9]+ statements in [0-9]+ files .*'
count "theorems examined" "$theorems" '[0-9]+ theorems examined; the source has [0-9]+'
if printf '%s\n' "$checks" | grep -Eqx '[0-9]+'; then echo "$checks model checks in data/model_checks.json"
else echo "could not read the count: model checks in data/model_checks.json"; fail=1; fi
count "oracle rows" "$oracle" '[0-9]+ oracle rows, [0-9]+ expected rows, [0-9]+ definitions, [0-9]+ differences'
if [ $fail -eq 0 ]; then echo "RESULT: all checks passed"; else echo "RESULT: FAIL"; fi
exit $fail
