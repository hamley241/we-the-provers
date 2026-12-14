VERDICT: CHANGES

- The provenance claim is true only if “Lean model” means the generated text-history model: both paths use the same JSON files ([launch/build.py](launch/build.py:272), [tools/check.py](tools/check.py:152)). Other Lean models are handwritten, so the original wording is slightly broad.
- Lean defines and proves the ten-day boundaries ([Presentment.lean](USC/Model/Presentment.lean:224), [Presentment.lean](USC/Model/Presentment.lean:337)).
- The quote matching is JavaScript, independently tested—not Lean-proved ([quote.js](launch/quote.js:102), [quote_selftest.mjs](tools/quote_selftest.mjs:17)). Adding “separately” prevents that implication.
- The one-command claim is supported: the gate rebuilds the page, runs JavaScript/Python checks, builds all Lean proofs, compares the model implementations, and audits axioms ([all.sh](tools/all.sh:12), [verify.sh](tools/verify.sh:25), [reproduce.sh](tools/reproduce.sh:54)).
- This does not undersell Lean: “Lean kernel” and “every proof” are strong, accurate signals. The 99,400-row differential test should remain separate because it concerns model correspondence, not quote results ([REPRODUCING.md](REPRODUCING.md:47)).

FINAL: The quote checker’s data and the Lean text-history model come from the same constitutional text and amendment map; separately, the Lean kernel checks the ten-day table. One command rebuilds this page and reruns every proof and check. How to check it →