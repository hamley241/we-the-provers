# Lean build, slices 01 to 09: whole-repository validation (SHIP)

```reviewgate
reviewer.model: gpt-5.6-sol
reviewer.provider: openai
doer.provider: anthropic
reviewed_head: 898da4884fa38fe367a1d66ecaf1ed1dcc303b29
verdict: SHIP
date: 2026-12-11
findings: docs/reviews/lean-build-898da48-receipt.md
```

**Provider independence.** Doer: claude (Anthropic), through the harness, slices 01 to 09. Reviewer: codex (OpenAI),
started with a review script (not published) through a review harness (read-only sandbox). The
tiebreaker was not used.

**reviewer.model from evidence.** The rollout
a local session log (not published) records `"model":"gpt-5.6-sol"`.

**Scope.** The whole build at 898da48, with the diff f234e49..898da48 and the output of `bash `tools/verify.sh` with
an empty stage at 898da48 (exit 0, "all gates green", no build warning). The prompt asked especially about slice 09:
whether the two new readings (`houseList`, `Tenure`/`exempt`/`remainderApplies`) are stated honestly, and whether
unused hypotheses hide a weaker claim.

**Since the previous receipt** (`lean-build-100491a-receipt.md`, SHIP): slice 09 added the House list "not exceeding
three" (with the tie gap as a theorem, `houseList_tie`) and the tenure model of the 22nd Amendment exemption.

**Result.** VERDICT: SHIP, no findings. The reviewer confirmed:
- the new theorems match their comments and the spec, with no hidden weakening;
- the Python checks cover the same predicates and pass 176/176 (run by the reviewer);
- all 397 statements are preserved in order; counts (3,716 lines, 245 theorems) match the sources;
- history, pins and Node checks pass, and the full build and audit evidence exercises the fail-closed gates.

The reviewer could not query GitHub Actions from its sandbox. CI for 898da48 is the independent evidence of the build.

Usage: 2.43 M input tokens (94% cached), 14 k output tokens.
