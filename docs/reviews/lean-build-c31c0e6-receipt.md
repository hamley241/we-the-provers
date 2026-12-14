# Lean build, slices 01 to 10b: whole-repository validation with the fidelity record (SHIP)

```reviewgate
reviewer.model: gpt-5.6-sol
reviewer.provider: openai
doer.provider: anthropic
reviewed_head: c31c0e6ffcd2e817b61581d1b72cdac7407ab69e
verdict: SHIP
date: 2026-12-11
findings: docs/reviews/lean-build-c31c0e6-receipt.md
```

**Provider independence.** Doer: claude (Anthropic), through the harness, slices 01 to 10b. Reviewer: codex (OpenAI),
started with a review script (not published) through a review harness (read-only sandbox). The
tiebreaker was not used. No third provider and no human legal expert has reviewed the readings.

**reviewer.model from evidence.** The rollout a local session log (not published) records
`"model":"gpt-5.6-sol"`.

**Scope.** The whole build at c31c0e6, with the output of `bash `tools/verify.sh` with an empty stage at c31c0e6
(exit 0, "all gates green", no build warning). New since the previous receipt (`lean-build-898da48-receipt.md`,
SHIP): slices 10a and 10b, the fidelity record `docs/model-readings.md` and `reports/faithfulness-v1.md`, with
comment-only changes to the Lean models.

**Result.** VERDICT: SHIP, two minor findings. The reviewer confirmed that no Lean statement was removed or weakened
since the cloud-sync base f234e49, that `Leanvidhan/` is unchanged, 176/176 model checks, 397 statement
fingerprints, 87 data pins, and a clean generated-file diff.

**Findings and fixes** (fixed in the commit that adds this receipt; comments and documents only; the full gate passes
after the fix, exit 0, no warning, 397 statements unchanged):

1. `READINGS-ENTRY-FIELDS` (minor): the `firstNumbers` entry of `docs/model-readings.md` had no **Inputs** and no
   **Omits**; the `Tenure`/`holds` entry had no **Inputs**. Fixed: the fields are added.
2. `LEAN-TENURE-OVERCLAIM` (minor): the doc of `tenure_le_ten_years` said "No person can be President for more than
   10 years", and the README repeated it, but the theorem has a hypothesis and counts one path only. Fixed: the doc
   and the README now state the path and the hypothesis, and say that other paths are not in the model.

**Not checked by the reviewer:** the live GitHub Actions status (not reachable from the sandbox).
