# Reproducing the results

## What "reproduce" means here

- The Lean kernel checks each proof again on your machine (`lake build --wfail`), and the audit shows that the proofs
  use only the standard axioms (`propext`, `Classical.choice`, `Quot.sound`).
- The Python and JavaScript tools check the data, the text, the three engines against each other, and the
  correspondence between the Lean model definitions and their Python mirrors.
- It does not reproduce a legal judgment. A theorem is true about its model; whether the model is the correct legal
  reading is a separate question (see `docs/model-readings.md`).

## The one command

Prerequisites:

| Tool | Version | Install |
|---|---|---|
| `git` | any | `brew install git` / `sudo apt install git` (or https://git-scm.com/downloads) |
| `python3` | 3.9 or later (standard library only; `ast.unparse` and `str.removeprefix` are 3.9, Python 3.8 fails; CI tests 3.9) | `brew install python@3.12` / `sudo apt install python3.12` (or https://www.python.org/downloads/) |
| `node` | 15 or later (the tools use `&&=`, `\|\|=`, top-level `await`); tested with 22 and 26 | `brew install node@22` / `sudo apt install nodejs` (check the version; or https://nodejs.org/) |
| `elan`, `lake` | the toolchain in `lean-toolchain` (`leanprover/lean4:v4.36.0`); elan downloads it | `curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh \| sh -s -- -y --default-toolchain none` |

From a fresh clone:

    bash tools/reproduce.sh

The script checks the prerequisites (and names the install command for each one that is missing), prints the commit
and whether the tree is clean, checks that `site/index.html` is what `python3 site/build.py` writes from the sources in
the tree (`tools/page_fresh.sh`, before any step writes the page again; its self-test `tools/page_fresh_selftest.sh`
runs inside `tools/all.sh`), then runs the full gate `tools/verify.sh`, which stops at the first failure:

1. `bash tools/all.sh` (all Python and JavaScript checks; the generated files must not change);
2. `lake build --wfail` (the Lean kernel check; a warning is a failure);
3. the model oracle (`lake exe model-oracle`) and `tools/model_correspondence.py`;
4. the self-tests (`tools/model_correspondence_selftest.sh`, `tools/scanner_selftest.sh`; `tools/selftest_isolation.sh`
   runs inside `tools/all.sh`);
5. `bash tools/audit.sh` and `tools/audit_selftest.sh`.

At the end it fails if a step changed the tree, or if it cannot read one of the counts of the summary. `STAGE_FILE` must not be set (it limits the
build to some modules). CI runs the same command on each push (`.github/workflows/lean.yml`).

Expected time on a laptop (Apple M-series, 2026-12-11): about 1.5 minutes, also on a fresh clone with no `.lake/`
(measured: 1 min 26 s). The first use of elan adds the download of the Lean toolchain.

Expected final lines at the current commit (the commit line has your commit):

    == summary
    commit: <git rev-parse HEAD>
    436 statements in 41 files are the same as in data/statements.json
    1230 theorems examined; the source has 396
    218 model checks in data/model_checks.json
    99400 oracle rows, 99400 expected rows, 72 definitions, 0 differences
    RESULT: all checks passed

## How to check a single claim

Worked example: the Guided tour story "ten-years" on the site says

> For any year length, if the time served in another person's term is at most 4 years, the modeled tenure is at most
> 10 years.

1. **Sentence to theorem.** The sentence is the `says` of the theorem `Model.tenure_le_ten_years` in `data/tour.json`
   (story `ten-years`), and `python3 tools/tour.py` checks each number in it. The theorem is in `USC/Model.lean`:

       theorem tenure_le_ten_years (served year : Nat) (h : served ≤ 4 * year) : tenure served year ≤ 10 * year

   `lake build --wfail` checks its proof; `bash tools/audit.sh` checks its axioms.
2. **Statement fingerprint.** `data/statements.json` has, for each Lean file, the number of statements and a hash of
   their text: for `USC/Model.lean`, `{"count": 19, "hash": "bc9e3e71721eca0d"}`. `python3 tools/statements.py
   --check` fails if a statement in the file changes without a record.
3. **Python check.** `data/model_checks.json` has the entry `Model.tenure_le_ten_years`, kind `exhaustive`, with the
   exact bounds `all((tenure(s, y) <= 10 * y for y in range(200) for s in range(4 * y + 1)))`. `python3 tools/cases.py`
   runs it. It is a test within these bounds, not a proof for all inputs; the proof is the Lean theorem.
4. **Quotation.** The story quotes `elected_twice` and `held_or_acted` from `USC/Cases/TenYears.lean`. In
   `data/model_cites.json`, `held_or_acted` is in `am22` on day `19510227`: "no person who has held the office of
   President, or acted as President, for more than two years of a term to which some other person was elected
   President shall be elected to the office of the President more than once". `python3 tools/cases.py` checks that
   the words are in the operative text on that day, and the Lean `cite` checks them again in the kernel.

The limits of the model (other paths to the office, the exception for the person in office when the amendment was proposed) are in the story's
`not_conclude` and in `docs/model-readings.md`.

## How to repeat the review method

- `docs/reviews/`: the receipts of the reviews done, each one names the commit that it reviewed.

## Release checklist (for the owner)

- [ ] `bash tools/reproduce.sh` (the full gate) is green on the release commit.
- [ ] CI is green on the same commit.
- [ ] A whole-repository review gives SHIP, and its receipt in `docs/reviews/` names the commit.
- [ ] `docs/journey.md` is updated.
