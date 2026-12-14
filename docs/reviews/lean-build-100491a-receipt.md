# Lean build, slices 01 to 08: whole-repository validation (SHIP)

```reviewgate
reviewer.model: gpt-5.6-sol
reviewer.provider: openai
doer.provider: anthropic
reviewed_head: 100491a8dc8a048f2e80e25344708f8e7044c1d3
verdict: SHIP
date: 2026-12-11
findings: docs/reviews/lean-build-100491a-receipt.md
```

**Provider independence.** Doer: claude (Anthropic), through the harness, slices 01 to 08. Reviewer: codex (OpenAI),
started through a review harness (read-only sandbox). The tiebreaker was not used.

**reviewer.model from evidence.** The rollout
a local session log (not published) records `"model":"gpt-5.6-sol"`.

**Scope.** The whole build at 100491a. The prompt carried the handoff notes (not published), every the slice specs (not published)*.acceptance.md`, the
diff f234e49..100491a (less `site/index.html` and the empty `.done` markers), and the output of
`bash `tools/verify.sh` with an empty stage at 100491a (exit 0, "all gates green"). It asked especially for hidden
weakening in the theorems that slices 07 and 08 added.

**Since the previous receipt** (`lean-build-e49a5f1-receipt.md`, SHIP):
- slice 07 added five general theorems (from a read-only Codex survey) and their lemmas, and corrected eight comments;
  its harness review left one minor point;
- slice 08 proved that point (`Entrenchment.words1788_falls_in_two_steps`) and removed two deprecation warnings.

**Result.** VERDICT: SHIP, no findings. The reviewer confirmed:
- the new theorems match their specs, with no vacuous hypothesis or hidden weakening, and their `tools/cases.py`
  checks test the same model behavior (158/158, run by the reviewer);
- existing statements are unchanged; 14 statements were added (379 in all, fingerprint checked);
- the audit examines 1,038 theorem constants against 339 source declarations, and every negative self-test fails as
  expected; the gate and CI run the audit unconditionally;
- counts and documentation agree with the sources.

Usage: 1.98 M input tokens (94% cached), 18 k output tokens.
