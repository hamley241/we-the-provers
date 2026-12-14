#!/usr/bin/env bash
# The source scanners of tools/cases.py, tools/statements.py and tools/model_correspondence.py must fail on a
# declaration that they do not read or that has no check. Works on a copy of the repository. Run after `lake build`
# and `lake build model-oracle`.
set -euo pipefail
cd "$(dirname "$0")/.."
source tools/selftest_copy.sh    # into "$tmp/repo"; stops unless the current directory is the copy
fail=0
# the oracle of the unchanged copy: the correspondence check reads the declarations from the source, not from it
lake exe model-oracle "$tmp/oracle.json" >/dev/null 2>&1 || { echo "[FAIL] the oracle does not run on the copy"; echo "RESULT: FAIL"; exit 1; }
for t in "python3 tools/cases.py" "python3 tools/statements.py --check" "python3 tools/model_correspondence.py $tmp/oracle.json"; do
  if $t >/dev/null 2>&1; then echo "[ok] $t passes on the copy with no change"; else echo "[FAIL] $t fails on the copy with no change"; fail=1; fi
done
# bad <name> <file> <text> <words> <tool...>: add the text to the file, run the tool, put the file back.
# The tool must fail, and its output must have the words: a failure for a different cause does not count.
bad() {
  local name=$1 file=$2 text=$3 words=$4
  shift 4
  cp "$file" "$tmp/keep"
  printf '%s\n' "$text" >> "$file"
  if out=$("$@" 2>&1); then echo "[FAIL] $* passes with $name"; fail=1
  elif grep -qF -- "$words" <<<"$out"; then echo "[ok] $* fails on $name"
  else echo "[FAIL] $* fails with $name, but for a different cause"; { grep -E 'FAIL' <<<"$out" || true; } | head -5; fail=1; fi
  cp "$tmp/keep" "$file"
}
m=USC/Model/Apportionment.lean
for tool in "python3 tools/cases.py" "python3 tools/statements.py --check"; do
  bad "a private theorem" $m 'private theorem selftest_private : True := trivial' "$m:" $tool
  bad "a theorem after an attribute" $m '@[simp] theorem selftest_attr : True := trivial' "$m:" $tool
  bad "a theorem with its name on the next line" $m $'theorem\nselftest_split : True := trivial' "$m:" $tool
done
bad "a theorem with no check" $m 'theorem selftest_nocheck : True := trivial' 'no check for the theorem Apportionment.selftest_nocheck' python3 tools/cases.py
: > USC/Model/SelftestNew.lean
bad "a model file that tools/cases.py does not read" USC/Model/SelftestNew.lean 'theorem selftest_new : True := trivial' 'USC/Model/SelftestNew.lean is not in FILES' python3 tools/cases.py
rm USC/Model/SelftestNew.lean
mc="python3 tools/model_correspondence.py $tmp/oracle.json"
bad "a def with its name on the next line" $m $'def\nselftest_extra (n : Nat) : Nat := n + 1' "$m:" $mc
bad "a def with modifiers" $m 'private noncomputable def selftest_mod (n : Nat) : Nat := n' 'selftest_mod is not classified' $mc
bad "a def after an attribute on its own line" $m $'@[simp]\nprotected def selftest_attrdef (n : Nat) : Nat := n' 'selftest_attrdef is not classified' $mc
bad "an inductive with its type on the next line" $m $'inductive SelftestRel (n : Nat)\n  : Prop where\n  | mk : SelftestRel n' "$m:" $mc
bad "an opaque with its name on the next line" $m $'opaque\nselftestOpaque : Nat' "$m:" $mc
# the ordinary form of each other kind, on one line, must be classified too
bad "a Prop structure" $m $'structure SelftestStruct (n : Nat) : Prop where\n  pos : 0 < n' 'SelftestStruct is not classified' $mc
bad "a Prop class" $m $'class SelftestClass (n : Nat) : Prop where\n  pos : 0 < n' 'SelftestClass is not classified' $mc
bad "a named instance" $m 'instance selftestInst : Inhabited Nat := ⟨7⟩' 'selftestInst is not classified' $mc
bad "an opaque" $m 'opaque selftestOpaqueLine : Nat' 'selftestOpaqueLine is not classified' $mc
bad "an instance with a priority" $m 'instance (priority := low) selftestPrio : Inhabited Nat := ⟨7⟩' "$m:" $mc
bad "a class inductive" $m $'class inductive SelftestCI : Prop where\n  | mk' "$m:" $mc
[ $fail -eq 0 ] && echo "RESULT: all checks passed" || echo "RESULT: FAIL"
exit $fail
