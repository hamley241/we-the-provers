#!/usr/bin/env bash
# tools/audit.sh must fail on each bad form. Works on a copy of the repository. Run after `lake build` and
# `lake build model-oracle`.
set -euo pipefail
cd "$(dirname "$0")/.."
source tools/selftest_copy.sh    # into "$tmp/repo"; stops unless the current directory is the copy
fail=0
# bad <name> <file> <line> <words> [build]: add the line to the file, run the audit, put the file back.
# The audit must fail, and its output must have the words: a failure for a different cause does not count.
bad() {
  cp "$2" "$tmp/keep"
  printf '%s\n' "$3" >> "$2"
  if [ -n "${5:-}" ] && ! { lake build && lake build model-oracle; } >/dev/null 2>&1; then echo "[FAIL] the copy with $1 does not build"; fail=1; fi
  if out=$(bash tools/audit.sh 2>&1); then echo "[FAIL] the audit passed with $1"; fail=1
  elif grep -qF -- "$4" <<<"$out"; then echo "[ok] the audit fails on $1"
  else echo "[FAIL] the audit failed with $1, but for a different cause"; echo "$out" | tail -5; fail=1; fi
  cp "$tmp/keep" "$2"
}
bad "an indented axiom" USC/Model.lean '  axiom selftest_assumed : False' 'axiom selftest_assumed'
bad "a sorry under Leanvidhan" Leanvidhan/Kernel/Text.lean 'theorem selftest_sorry : False := by sorry' 'selftest_sorry'
bad 'a spaced @[ extern "x"]' USC/Model.lean '@[ extern "x"] opaque selftestExtern : Nat' 'selftestExtern'
bad "a second implemented_by in Cite.lean" Leanvidhan/Kernel/Cite.lean '@[ implemented_by evalWordsUnsafe] opaque evalWords2 (a d : Expr) : MetaM (Option String)' 'unexpected implemented_by'
bad "a direct sorryAx" USC/Model.lean 'theorem selftest_sorryAx : (1 : Nat) = 2 := sorryAx _ false' 'selftest_sorryAx'
bad "a direct sorryAx in the oracle" ModelOracle.lean 'def selftestOracleSorryAx : Nat := sorryAx Nat false' 'selftestOracleSorryAx'
# no pattern finds these (`admit` is `sorry` with another name): only the check of each declaration in Audit.lean does
bad "a theorem that uses a new axiom" USC.lean 'theorem selftest_unproved : (1 : Nat) = 2 := by admit' 'selftest_unproved rests on [sorryAx]' build
bad "an oracle declaration that uses sorryAx" ModelOracle.lean 'def selftestOracleAdmit : Nat := by admit' 'selftestOracleAdmit rests on [sorryAx]' build
# the gate builds with --wfail: the warning that a sorry gives fails the build
cp USC.lean "$tmp/keep"
printf '%s\n' 'theorem selftest_warning : True := by admit' >> USC.lean
if lake build --wfail >/dev/null 2>&1; then echo "[FAIL] lake build --wfail passes with a sorry warning"; fail=1
else echo "[ok] lake build --wfail fails on a sorry warning"; fi
cp "$tmp/keep" USC.lean
# Audit.lean is compiled by tools/audit.sh, not by `lake build`: a warning in it must fail the audit
bad "a warning in Audit.lean" Audit.lean 'theorem selftest_audit_warning : True := by admit' 'Audit.lean failed'
{ lake build && lake build model-oracle; } >/dev/null 2>&1 || true    # a failure shows in the next check
if bash tools/audit.sh >/dev/null 2>&1; then echo "[ok] the audit passes on the copy with no change"; else echo "[FAIL] the audit fails on the copy with no change"; fail=1; fi
[ $fail -eq 0 ] && echo "RESULT: all checks passed" || echo "RESULT: FAIL"
exit $fail
