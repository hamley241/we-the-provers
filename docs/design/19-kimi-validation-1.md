  Wait — actually, let me reconsider finding 1 once more to make sure it's even real, playing devil's advocate: is "an adjournment prevents a timely attempted return" genuinely an *alternative reading of the same words*, or is it simply outside the model's scope (a delivery-mechanics question)? The words "unless the Congress by their Adjournment prevent its Return" — "its Return" = the return of the bill. If Congress adjourns and thereby prevents the President from returning the bill within ten days, the clause says "it shall not be a Law". One reading: "prevent its Return" encompasses any adjournment that makes return impossible, including within the ten days (this is literally how pocket vetoes happen in practice: adjournment within the 10 days + no return). The model's structure: if the President's return is recorded within the deadline → timely → override proceeds; the preventsReturn input is ignored. So yes — for a caller who believes the adjournment prevented the (attempted) return, the model gives an answer (lawByOverride) that contradicts that caller's reading (notLawPreventedReturn). The model's reading is: the clause conditions on the bill "not being returned within ten days" + adjournment preventing return; a return that happened (was executed/delivered to an agent per Wright) within the deadline defeats the clause. This is a genuine reading choice (and the majority doctrine post-Wright). The alternative (the adjournment prevents the return even when the President attempts it in time) is the minority/protective-return-controversy reading. The model picks the majority reading *implicitly* and names only the signed-bill alternative. So finding 1 stands as minor.

  Also worth one line in the report: the compensation model's `election_at_effect_time_counts` doc says "a law enacted before the election can clear at the checkpoint of the election" — phrased as "can take effect at the checkpoint of the election" in the theorem doc — careful ("can", model-only). ✓ checked, no overclaim.

  Let me also mention in the report the checks I ran: tools/cases.py (213/213), tour.py --selftest, tour_controls.mjs, history.py, statements --check, pins --check, model_correspondence expected() count (98,632 rows / 72 defs), and my independent recomputation of the deadline table and compensation counts.

  Now write it.

• All checks pass and my independent recomputations match. I have enough evidence to write the report.

  ## Review complete

  I reviewed read-only: both new model files, both design docs, `docs/model-readings.md`, `reports/faithfulness-v1.md`, `tools/cases.py`, `tools/model_correspondence.py`, `ModelOracle.lean`, `data/tour.json`, `tools/tour.py`, `site/app.js`, `tools/tour_controls.mjs`, the gate (`verify.sh`, `all.sh`, `audit.sh`, `reproduce.sh`, statements/pins machinery, `leansrc.py`), CI, and the README/lean-build records. I ran the read-only gates (`tools/cases.py` 213/213, `tour.py --selftest`, `tour_controls.mjs`, `history.py`, `statements.py --check`, `pins.py --check`) and independently recomputed the headline numbers (deadline table, clear counts, oracle totals 98,632 rows / 72 defs, last-weekday table). All agree.

  ---

  # Third-provider review: Presentment.lean, Compensation.lean, and the repository

  ## Findings

  ### P-1 — minor — an alternative adjacent to the pocket-veto input is named incompletely
  **Files:** `USC/Model/Presentment.lean:271-279` (doc of `outcomeOfPresentedBill`), `docs/model-readings.md:920-921`, `reports/faithfulness-v1.md` row 39.

  **Evidence.** Choice 2 is stated as: "`preventsReturn` is read only when the bill was neither signed nor returned in time; the alternative lets an adjournment defeat a bill that was signed in time." The named alternative covers only the signature branch. Because `timelyReturn` (`Presentment.lean:242-245`) treats any recorded `returnedWithObjections` at `elapsed ≤ tenDayDeadline` as a return, and the branch order at `Presentment.lean:286-296` consults `preventsReturn` only when there is no timely return, a caller who reads the words "unless the Congress by their Adjournment prevent its Return" as covering an adjournment that prevents the *delivery* of a return attempted within the ten days (the contested "protective return" question of *Wright v. United States* and the 2007–08 pocket-veto dispute) gets `lawByOverride`/`notLawReturned` where that reading says `notLawPreventedReturn`. That alternative is disclosed only as an Omit under `signaturePath`/`timelyReturn` ("the return to the House of origin when that House is not in session", `Presentment.lean:258`, `docs/model-readings.md:858`) and is not named as an alternative of this choice, while the readings table advertises "no undisclosed choices".

  **Fix.** Extend the choice-2 doc comment (and the readings/faithfulness rows) with: "the alternative also lets an adjournment prevent a return attempted within the ten days (the return to a House not in session; see the Omits of `timelyReturn`)". No definition or statement change.

  ### P-2 — nit — one documentary clause in a Python check cannot fail
  **File:** `tools/cases.py:640`.

  **Evidence.** `Compensation.not_must_wait_beyond_election` begins `0 < 1 and comp_clears(True, 0, 1, [1]) and ...`. The literal `0 < 1` cannot fail under any mutation; it only instantiates the theorem's `enacted < election` hypothesis at the counterexample, which the next conjunct already exercises.

  **Fix.** Delete `0 < 1 and`. (I checked every other new clause: the `len(...) == ...` conjuncts guard the domain literals against shrinkage, and e.g. `all(comp_clears(False, *c) ...)` at `tools/cases.py:618` does fail under the mutation `not v and ...`, so those are mutation guards, not vacuous checks.)

  ### P-3 — nit — existential quantified as "a" in the tour prose
  **File:** `data/tour.json` (`many-laws`, `answer[0]`).

  **Evidence.** "clears the {amendment} exactly when **a** supplied election is strictly after its enactment and at or before its effect checkpoint." The theorem's own `says` text in the same file uses "**some** supplied election", matching `∃ election ∈ elections` in `varying_law_clears_iff` (`USC/Model/Compensation.lean:88-93`). "A" invites the misreading that one designated election is meant.

  **Fix.** Replace "a supplied election" with "some supplied election".

  ## Categories with no findings

  - **Blocking: none.** Quotations are exact substrings (engine-verified, 70/70); the deadline table, compensation interval, override arithmetic, and all theorem statements match the quoted words on the disclosed readings; I recomputed the 11/12-day table, the last-weekday table, and the tour's `clear_counts` independently and they agree everywhere.
  - **Major: none.** No overclaim found. README counts match the tools (431 statements; 98,632 rows / 72 defs; 213 theorems each with a check). Tour theorem `says` texts match the Lean statements; every required caution is present and the selftest confirms each caution deletion fails (`tools/tour.py` selftest lines for pocket-veto, qualifying-election, effect-point). The `maximum_calendar_deadline` copy says "maximum"/"can be", never "always".
  - **Vacuity:** the trivial theorems (`nonvarying_clause_no_bar`, `outcomes_exhaustive`, `outcomes_exclusive`) are true by construction, but they are deliberate boundary/sanity records whose doc comments say exactly what they prove, and the design's anti-vacuity requirements are met — all five `BillOutcome`s and all three law paths have witnesses (`outcome_witnesses`, `tools/cases.py:290-309`), the many-laws theorem quantifies over `List Nat` (not a fixed example), and the counterexamples are concrete (Wednesday; 0/1), not empty domains. No theorem is true for a reason its comment conceals.
  - **Gate holes:** I found no way a wrong change passes the full gate. The definition registry is fail-closed (`tools/model_correspondence.py:465-501` fails on any unclassified/removed/excluded definition); the source scanners fail on any declaration form they cannot read (`tools/leansrc.py`); the manifest pins the exact source of every check (`bounds.python`), so weakening a check requires a visible `--write-manifest`; theorem statements are fingerprinted (`tools/statements.py`), data files pinned (`tools/pins.py`); the comparator self-test proves a mutated Lean definition is caught; generated Lean is snapshotted before/after `tools/all.sh`. The the stage file skip of the oracle/audit steps is real, but it is a deliberate slice mechanism: `tools/reproduce.sh` refuses a non-empty stage and CI (`.github/workflows/lean.yml`) runs the full reproduce on every push. (Unpinned `data/collation.json`/`data/text_patch.json` are generated from the pinned witnesses; `data/supersession_proposed.json` is checked-but-unapplied scratch.)
  - **Non-expert tour readers:** the two new stories carry the model-limit notes beside the controls (`limitNote`), the scope boxes, and the do-not-conclude boxes; fact numbers all resolve through the Python mirrors; the interaction outputs are English-checked on boundary inputs. Nothing found that would mislead, besides P-3.

  ## VERDICT: SHIP

  The minor item P-1 is a two-sentence documentation addition, not a model change; it can ride the next readings slice.

