VERDICT: CHANGES

At 409 words, the post is a reasonable Zulip announcement length. The candid limitations and questions fit the audience. The compressed metrics, unnamed axioms, and reviewer language currently sound more promotional than precise.

1. Replace the **“The text”** bullet with:

   > - **The text.** `USC/Text.lean` is generated from the constitutional text and supersession map. It proves `constitution.all Article.ok = true` with `by decide +kernel`; `Article.ok` replays date-ordered edits, and every splice must find the specified old bytes at the specified position before the final text is compared. A `cite` uses the elaborator to find a candidate position, then emits a `Says` theorem whose byte match is checked again by `by decide +kernel`. Thus a citation compiles only when the exact bytes occur in the model’s operative text on that date.

   “Checks the replay” was vague but defensible. “The text” needed qualification: Lean checks the repository’s modeled text history, not an independently authoritative constitutional text.

2. Replace the **models** bullet with:

   > - **Models and decision procedures.** `USC/Model.lean` covers voting thresholds, Electoral College arithmetic, one modeled 22nd Amendment tenure path, and minimum ages. `USC/Model/` adds Article V entrenchment, presidential elections, 25th Amendment succession, House apportionment, Article I §7 presentment and veto timing, 27th Amendment compensation, and constitutional time limits. `Ribbon.lean` is a timeline proof helper.

   The original list omitted minimum ages and entrenchment and called everything “decidable,” which is too broad for the higher-order entrenchment model.

3. Replace the entire **Numbers** bullet with:

   > - **Inventory and audit.** The source contains 268 `theorem` declarations and 110 `example`s. The statement manifest separately fingerprints 436 declarations: 268 `theorem`s, 102 `cite`s, 60 `test`s, and 6 `bill`s. An unrecorded change to any of those statements—including weakening a theorem under the same name—fails the gate; an intentional change can be accepted only by updating the manifest and recording the reason. There is no `sorry`. The axiom audit examined 1,230 theorem constants and found no axioms beyond `propext`, `Classical.choice`, and `Quot.sound`.

   “268 theorems and 110 examples, 436 statements in all” was misleading: the 110 examples are not included in 436 and are not fingerprinted. The fingerprint detects any textual statement change, not weakening specifically.

4. Replace the **Python mirror** bullet with:

   > - For 72 executable model definitions, separately written Lean and Python implementations agree on 99,400 rows, with zero differences. This is differential testing on those rows, not a proof of equivalence.

5. Replace the **mutation** bullet with:

   > - `tools/model_mutation.py` generated 291 one-token mutants. Current evidence rejects 279 with a Lean theorem or `example`; 10 of those required checking past an initially broken `Decidable` instance. The remaining 12 did not compile and therefore tested nothing. The first pass exposed an untested endpoint: ratification on the last day of a seven-year limit. Exact endpoint examples in `USC/Tests/Boundaries.lean` now hold that reading.

   The original totals are correct, but they combine the automated run with manual follow-up, and the 12 compile failures should not sound like successful mutation kills.

6. Replace:

   > Ten places where a model chooses between readings are named in `data/deviations.json`.

   with:

   > Reading choices and omissions are documented in `docs/model-readings.md`; `data/deviations.json` registers the 10 cases where a model deliberately departs from the recorded plain-word reading.

   There are more than ten reading choices overall; ten is the deviation-register count.

7. Replace the entire **How it was built** paragraph with:

   > How it was built: an AI cloud session produced the initial draft, and Claude handled the subsequent sliced implementation. The gate uses `lake build --wfail`, rejects `sorry`, `sorryAx`, and unexpected axioms, and runs the Python/JavaScript checks. Codex reviewed slice diffs and multiple whole-repository states; Kimi reviewed an earlier version and identified a missing pocket-veto alternative. These were code/model reviews, not legal-expert review. Failures are summarized in `docs/journey.md`; review receipts are under `docs/reviews/`.

   “Codex and Kimi reviewed it” implied that both reviewed the final release. Kimi reviewed an earlier state.

8. Replace the reproduction sentence with:

   > On a fresh clone, `bash tools/reproduce.sh` runs the full release gate. The recorded Apple M-series run took 1 min 26 s with the Lean toolchain already installed; first use of elan adds the toolchain download.

   “Runs every check” was false: notably, the roughly 40-minute model-mutation campaign is not part of the gate.