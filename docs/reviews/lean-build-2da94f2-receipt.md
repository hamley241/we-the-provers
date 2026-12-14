# Lean build, slices 01 to 14: whole-repository validation (SHIP, no findings)

```reviewgate
reviewer.model: gpt-5.6-sol
reviewer.provider: openai
doer.provider: anthropic
reviewed_head: 2da94f26b6622ba19eb0057a3909b47655bc5b3c
verdict: SHIP
date: 2026-12-11
findings: docs/reviews/lean-build-2da94f2-receipt.md
```

**Provider independence.** Doer: claude (Anthropic), through the harness, slices 01 to 14. Reviewer: codex (OpenAI),
started with a review script (not published) through a review harness (read-only sandbox), on a
separate worktree at 2da94f2. The tiebreaker was not used. No third provider and no human legal expert has reviewed
the readings.

**reviewer.model from evidence.** The rollout
a local session log (not published) records
`"model":"gpt-5.6-sol"`.

**Scope.** The whole build at 2da94f2, with the output of `bash `tools/verify.sh` with an empty stage at 2da94f2
(exit 0, "all gates green", no Lean warning). New since the previous receipt (`lean-build-c31c0e6-receipt.md`):
slices 11a-11d (the theorem-check manifest, the Lean model oracle and the Python comparator, the definition registry,
the mutation self-test), slice 12 (scanners that fail closed), slices 13a-13c (the Guided tour), slice 14 (the review
7 findings: self-test isolation, manifest domains, pin count, the bill scanner).

**Between the receipts.** Validation 6 (at 87c4f30) gave CHANGES with three major findings, fixed in slice 12.
Validation 7 (at 8e68693) gave CHANGES: one major finding was a false positive (it read the acceptance criteria of
slices 13a-13c, which were only specs at that commit); the others were fixed in slice 14.

**Result.** VERDICT: SHIP, no blocking, major, minor or nit findings. The reviewer confirmed: existing Lean statements
unchanged; the 32 statement additions substantive; nothing under `Leanvidhan/` changed; the general theorems match
their comments and specs without vacuous assumptions; the build, correspondence, scanner, audit and isolation gates
fail closed; 195/195 model theorems, 397 statements and 89 pinned files checked locally; README and report counts
agree with the repository.

**Not checked by the reviewer:** the live GitHub Actions status (GitHub was not reachable from the sandbox). CI on
GitHub was green for 2da94f2 (`gh run list`).

**Known after the review:** the harness per-slice review of slice 14 recorded one minor point that validation 8 did
not raise: `named_domains()` in `tools/cases.py` drops callable domains such as `runs_to`, so a missing callable
domain would not be reported. It is queued as a follow-up.
