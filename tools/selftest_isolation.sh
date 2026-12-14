#!/usr/bin/env bash
# Each self-test that changes files must change only its copy of the repository (tools/selftest_copy.sh). Here the
# copy step fails (SELFTEST_BREAK=copy), or the `cd` stays in the repository (SELFTEST_BREAK=cd): each self-test must
# exit nonzero and leave the real tree as it was. Needs no Lean: each self-test stops before it builds.
set -euo pipefail
cd "$(dirname "$0")/.."
fail=0
state() { { git status --porcelain --untracked-files=all; git diff; } | git hash-object --stdin; }
for t in tools/model_correspondence_selftest.sh tools/audit_selftest.sh tools/scanner_selftest.sh tools/page_fresh_selftest.sh; do
  for b in copy cd; do
    before=$(state)
    if SELFTEST_BREAK=$b bash "$t" >/dev/null 2>&1; then echo "[FAIL] $t passes when its $b step fails"; fail=1
    else echo "[ok] $t exits nonzero when its $b step fails"; fi
    if [ "$before" = "$(state)" ]; then echo "[ok] $t changes no file of the real tree when its $b step fails"
    else echo "[FAIL] $t changed the real tree when its $b step fails"; git status --short; fail=1; fi
  done
done
[ $fail -eq 0 ] && echo "RESULT: all checks passed" || echo "RESULT: FAIL"
exit $fail
