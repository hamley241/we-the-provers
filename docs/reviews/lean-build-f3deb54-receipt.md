# Review receipt: whole-repository validation 10 (Codex) and validation 1 (Kimi)

Two independent reviews of `f3deb54` (slices 18a to 18f: the 27th Amendment), each read-only on its own worktree,
with the whole repository in view. Gate evidence given to both: `bash `tools/verify.sh` at `f3deb54`, `all gates
green`, exit 0. The full texts are in `docs/design/19-codex-review-10.md` and `docs/design/19-kimi-validation-1.md`.

| Reviewer | Model | Verdict | Findings |
|---|---|---|---|
| Codex (validation 10) | `gpt-5.6-sol` | **SHIP** | 2 minor |
| Kimi (validation 1, the first third-provider review) | Kimi Code 2.5.2 | **SHIP** | 1 minor, 2 nits |

## Findings and status (all fixed in slice 19, `9995581`)

| Id | From | Severity | Summary |
|---|---|---|---|
| COMPENSATION-EFFECT-OVERCLAIM | Codex | minor | A doc comment said a law "can take effect"; the theorem proves only that the 27th Amendment timing bar clears |
| LEAN-BUILD-STALE-HEAD | Codex | minor | The hand-written "State at HEAD" section of `reports/lean-build.md` went stale one slice later |
| P-1 | Kimi | minor | The pocket-veto reading named one alternative only; the contested "protective return" (an adjournment that prevents a return attempted within the ten days) was not named |
| P-2 | Kimi | nit | A Python check began with `0 < 1 and`, which cannot fail |
| P-3 | Kimi | nit | The tour said "a supplied election" where the theorem says "some" |

Found by the owner in a browser, by neither reviewer: two "Do not conclude" items showed raw code marks.
Found by the owner, by neither reviewer: the committed page could be stale with no gate failing.
Slice 19 fixed both, with a self-tested page freshness check (`tools/page_fresh.sh`) that runs in CI and in
`tools/reproduce.sh`, and a `tools/tour.py` check that rejects backticks in reader prose.

## Checks by the owner

- A fresh clone of `f3deb54`: `bash tools/reproduce.sh` passes (431 statements, 213 model checks, 98,632 oracle rows,
  0 differences). All eight theorem statements equal the design.
- A strict effect point (`election < effective`, the alternative reading) breaks three theorems.
- After slice 19: `tools/page_fresh.sh` passes on a fresh clone and fails after a one-line edit of
  `reports/lean-build.md` with no rebuild.
