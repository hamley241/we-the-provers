#!/usr/bin/env bash
# Nothing assumed: no sorry, no native code in proofs, no new axioms. Run after `lake build` and `lake build model-oracle`.
set -e
cd "$(dirname "$0")/.."
src="USC USC.lean Leanvidhan Audit.lean ModelOracle.lean"
bad=$(grep -rnE '\bsorry\b|\bsorryAx\b|native_decide|(^|[[:space:]])axiom([[:space:]]|$)|\bextern\b' $src || true)
[ -z "$bad" ] || { echo "$bad"; exit 1; }
# the oracle is test machinery: no unsafe code in it
bad=$(grep -nE '\bunsafe\b' ModelOracle.lean || true)
[ -z "$bad" ] || { echo "$bad"; exit 1; }
# implemented_by only in the elaborator that finds a quotation, which the kernel checks again
[ "$(grep -rn 'implemented_by' $src | cut -d: -f1,3-)" = 'Leanvidhan/Kernel/Cite.lean:@[implemented_by evalWordsUnsafe] opaque evalWords (a d : Expr) : MetaM (Option String)' ] || { echo "unexpected implemented_by"; exit 1; }
grep -q 'constitution_ok : constitution.all Article.ok = true := by decide +kernel' USC/Text.lean || { echo "no history theorem in USC/Text.lean"; exit 1; }
# Audit.lean examines each theorem of the USC and Leanvidhan modules, and each declaration of ModelOracle, and fails on
# an axiom that is not standard. Audit.lean is not part of `lake build --wfail`: -DwarningAsError=true makes a warning in
# it (for example the one that `admit` gives) an error here
if ! out=$(lake env lean -DwarningAsError=true Audit.lean); then echo "$out"; echo "Audit.lean failed"; exit 1; fi
echo "$out" | grep -vE '^(.*: )?module '
# each source file must be a module that Audit.lean examined
files=$(find USC USC.lean Leanvidhan ModelOracle.lean -name '*.lean' | sed 's/\.lean$//' | tr '/' '.' | sort)
[ "$files" = "$(echo "$out" | sed -nE 's/^(.*: )?module //p' | sort)" ] || { echo "the modules that Audit.lean examined are not the source files"; exit 1; }
# the number of examined theorems must not be smaller than the number of theorems in the source
checked=$(echo "$out" | sed -nE 's/^(.*: )?checked ([0-9]+) theorems$/\2/p')
written=$(grep -rhE '^[[:space:]]*((private|protected)[[:space:]]+)?(theorem|cite)[[:space:]]' USC USC.lean Leanvidhan ModelOracle.lean | wc -l | tr -d ' ')
[ -n "$checked" ] && [ "$checked" -gt 0 ] && [ "$checked" -ge "$written" ] || { echo "Audit.lean examined ${checked:-no} theorems; the source has $written"; exit 1; }
echo "$checked theorems examined; the source has $written"
oracle=$(echo "$out" | sed -nE 's/^(.*: )?checked ([0-9]+) oracle declarations$/\2/p')
[ -n "$oracle" ] && [ "$oracle" -gt 0 ] || { echo "Audit.lean examined no ModelOracle declaration"; exit 1; }
echo "$oracle ModelOracle declarations examined"
echo "audit passed"
