I recommend making the first slice establish the manifest and an end-to-end oracle for the simpler models. The second slice completes the state-machine/list models and adds the mutation self-test. The final gate covers 195 theorems and 51 directly computable definitions.

## Slice 11a spec

Suggested file: the spec of slice 11a-correspondence-core (not published)

```markdown
# Slice 11a: Lean/Python correspondence, manifest and core models

`tools/cases.py` currently reports 176/176 theorem checks, but the association is only by theorem name. The Python
predicate can continue to pass after the Lean definition it is intended to mirror changes.

This slice adds:

1. a checked manifest describing exactly what each Python theorem check tests;
2. a Lean executable that evaluates the simpler computable model definitions on fixed finite grids;
3. a Python comparator that evaluates the independent Python mirrors on the same grids;
4. the correspondence check to the gate and CI.

Slice 11b extends the same executable and comparator to Elections, Succession and Entrenchment and adds the mutation
self-test.

Do not change any constitutional model definition or theorem statement in this slice.

## Part A: make theorem coverage complete and explicit

### Include `USC/Model.lean`

Add `USC/Model.lean` to `FILES` in `tools/cases.py`. Add name-keyed checks for its 19 theorems to `ARITH`, using the
existing mirrors:

- `two_thirds`
- `three_fourths`
- `majority`
- `max_elections`
- `tenure`
- the three minimum ages

The checks in `tools/check.py:model_checks` are useful coarse duplicates and may remain unchanged. After this change,
`python3 tools/cases.py` must report 195/195 rather than 176/176:

- 19 in `USC/Model.lean`
- 132 in `USC/Model/*.lean`
- 44 in `USC/Cases/*.lean`

### Create `data/model_checks.json`

Add `python3 tools/cases.py --write-manifest`. It writes `data/model_checks.json`; an ordinary
`python3 tools/cases.py` reconstructs the expected object in memory and fails if the committed file differs.

The file has this shape:

    {
      "schema": 1,
      "scope": [
        "USC/Model.lean",
        "USC/Model/*.lean",
        "USC/Cases/*.lean"
      ],
      "domains": {
        "N": "range(0, 130)",
        "LISTS": "all lists of length 0 through 5 with entries 0 through 5",
        "...": "..."
      },
      "theorems": [
        {
          "theorem": "Elections.at_most_one_winner",
          "lean_file": "USC/Model/Elections.lean",
          "kind": "exhaustive",
          "bounds": {
            "python": "all(not (...) for n in range(0, 130) ...)"
          }
        }
      ]
    }

Every theorem entry must have exactly one primary `kind`:

- `exhaustive`: every value in the finite domain shown by `bounds`;
- `fixed`: one or more explicitly listed cases;
- `engine`: operative-text results from `tools/check.py`;
- `historical`: rows from the named files under `data/history/`.

For a mixed check, use the external or stronger primary kind (`historical` before `engine`, `engine` before
`exhaustive`, `exhaustive` before `fixed`) and put every component in `bounds`.

The `bounds.python` value must be the normalized source expression of the predicate, not a description such as
“small values”. For named domains such as `N`, `LISTS`, `LEGAL`, `KINDS`, `GRID` and `TENURES`, put their exact
definitions in the top-level `domains` object.

It is acceptable to derive most classifications from the Python AST:

- a comprehension, `all`, `any`, `range` or `itertools.product` is `exhaustive`;
- otherwise an `ARITH` entry is `fixed`;
- use a short explicit override table for checks involving `P`, `speaks`, ribbons or `data/history/`.

Fail if a theorem is absent, appears twice, has an unknown kind, has empty bounds, or if the manifest contains a
theorem that is no longer in the Lean source.

Add `data/model_checks.json` to `tools/pins.py:PATTERNS`, run:

    python3 tools/cases.py --write-manifest
    python3 tools/pins.py --write

The ordinary checks must never rewrite either file.

## Part B: add the Lean oracle executable

Create `ModelOracle.lean` and add this target to `lakefile.toml`:

    [[lean_exe]]
    name = "model-oracle"
    root = "ModelOracle"

`ModelOracle.lean` imports `USC.Models`. Its `main` requires exactly one argument: the output filename. It evaluates
the model and writes one valid JSON document to that file.

Do not use `#eval`, `native_decide`, `unsafe`, `axiom`, `extern`, `implemented_by` or `sorry`. Propositions are
converted to `Bool` with ordinary `decide`; the executable is test machinery, not a proof.

Output format:

    {
      "schema": 1,
      "grid": "model-correspondence-v1",
      "rows": [
        {
          "definition": "Vidhan.US.majority",
          "input": [270, 538],
          "output": true
        }
      ]
    }

Rows are in a deterministic order. Definition names are fully qualified. Inputs and outputs use only JSON numbers,
booleans, strings, arrays and objects. The executable exits nonzero for a missing or extra command-line argument or
an output-write error.

### Definitions covered in this slice

`USC/Model.lean`:

- `Vidhan.US.twoThirds`
- `Vidhan.US.threeFourths`
- `Vidhan.US.majority`
- `Vidhan.US.electors`
- `Vidhan.US.maxElections`
- `Vidhan.US.tenure`
- `Vidhan.US.minAge`

`USC/Model/Ribbon.lean`:

- `Vidhan.lit`
- `Vidhan.Article.follows`

`USC/Model/Sunsets.lean`:

- `Vidhan.US.Sunsets.before1808`
- `sevenYearsAfter`
- `inTime`
- `octoberAfter`
- `holds`
- `proposed22`
- `operative22`
- `exempt`
- `remainderApplies`
- `truman`

`USC/Model/Apportionment.lean`:

- `Vidhan.US.Apportionment.Allowed`
- `firstNumbers`
- `total`
- `StateAllowed`

This is 23 definitions.

### Fixed grids

Use these exact grids in both Lean and Python. Each side defines its grid independently; equality of the complete row
key set detects drift.

Threshold arithmetic:

- ordinary values: every natural number from 0 through 64;
- constitutional boundary values:
  `99, 100, 101, 217, 218, 219, 269, 270, 289, 290, 434, 435, 436, 537, 538, 539`;
- evaluate `twoThirds`, `threeFourths` and `majority` on the Cartesian square of the union.

`electors`:

- all triples from `0..8`;
- the fixed triples `(435,100,3)`, `(435,100,0)` and `(0,0,0)`.

`maxElections` and `tenure`:

- every `served` in `0..40` and `year` in `0..10`;
- fixed pairs `(729,365)`, `(730,365)`, `(731,365)`, `(731,366)`, `(732,366)`, `(733,366)`.

`minAge`:

- all three constructors of `Office`.

`lit`:

- all lists of length `0..3` whose entries are in `0..4`, including lists that are not sorted;
- each day in `0..6`;
- the actual one- and two-end ribbons used in `Sunsets.lean`, evaluated one day before, on, and one day after each end.

`Article.follows`:

- the ten ribbon theorem tuples already discovered by `tools/cases.py`: article, quotation, start `0`, and stated
  `ends`;
- use the actual generated `Article` and `hears` predicate in Lean;
- Python evaluates the definition of `follows` from the article edit list built by `tools/check.py`, not merely the
  final ribbon theorem.

Sunsets:

- years `1775..1810` for `before1808`;
- date values consisting of `0`, `19000101`, `20000101` and each of
  `19450412`, `19470321`, `19510227`, `19530120` plus `-1`, `0`, `+1`;
- evaluate `sevenYearsAfter` on every date value;
- evaluate `inTime` on the Cartesian square;
- evaluate `holds` for every pair of start/finish date values and every date value;
- evaluate `exempt` and `remainderApplies` for every start/finish pair;
- evaluate `octoberAfter` on
  `0, 1014, 1015, 1016, 19330123, 19331014, 19331015, 19331016, 99999999`;
- emit the values of `proposed22`, `operative22` and both fields of `truman`.

Apportionment:

- populations:
  `0, 1, 29999, 30000, 30001, 59999, 60000, 60001, 1949999, 1950000, 1950001`;
- states, house and reps: `0..15`, plus `65`;
- evaluate `Allowed` on population × states × house;
- evaluate `StateAllowed` on population × reps;
- emit `firstNumbers`;
- evaluate `total` on every list of length `0..3` with entries `0..4`, plus `firstNumbers`.

## Part C: add the Python comparator

Create `tools/model_correspondence.py`, standard library only.

It reads the oracle JSON filename from its one argument. It independently implements the Python mirrors and grids
above. Do not import expected answers from the Lean output or from `data/model_checks.json`.

For each expected row, compare the exact normalized `(definition, input, output)` value. Print the first useful
differences, including the definition and input, then a summary.

Fail closed on:

- missing file;
- empty file;
- malformed JSON;
- wrong schema or grid identifier;
- a malformed row;
- duplicate `(definition,input)` keys;
- an unknown definition;
- a missing expected row;
- an extra row;
- a differing output;
- zero rows.

Exit 0 only on exact equality and print:

    RESULT: all checks passed

On any error exit 1 and print:

    RESULT: FAIL

## Part D: wire the partial correspondence check into the gates

In the empty-stage/full-build branch of `tools/verify.sh`, after `lake build` and before the axiom audit:

1. create a temporary output file with `mktemp`;
2. `lake build model-oracle`;
3. `lake exe model-oracle "$output"`;
4. `python3 tools/model_correspondence.py "$output"`;
5. remove the file through a trap.

Every command must be checked; a missing executable or output is a failure.

Add the same build, run and compare operations as a distinct “Lean/Python model correspondence” step in
`.github/workflows/lean.yml`.

Do not add this to `tools/all.sh`: that script intentionally runs before Lean is installed in CI.

Add `ModelOracle.lean` to the prohibited-form grep in `tools/verify.sh` and `tools/audit.sh`. Do not add it to
`Audit.lean` or the USC module inventory: it contains no theorem and is test machinery. Its imported USC theorems
remain covered by the existing axiom audit.

## Part E: README

Add a short paragraph near the existing explanation of Python checks:

- `data/model_checks.json` gives the exact kind and finite bounds of every Python theorem check;
- Lean proves the theorem for all inputs;
- the Python check is finite or historical as recorded in the manifest;
- the model oracle differentially checks the 23 definitions listed in this slice;
- Elections, Succession and Entrenchment follow in slice 11b.

## Rules

- Core Lean v4.36 only; no Mathlib.
- No production model definition or theorem statement changes.
- No `sorry`, `native_decide`, new axiom, `extern`, `unsafe` or `implemented_by`.
- Oracle output is test data and is not a proof.
- Python is standard library only.
- Do not commit generated oracle output.
- `python3 tools/statements.py --check` must remain green. The new executable should introduce no tracked statement.
- Run the full empty-stage gate.
```

### Slice 11a acceptance criteria

Suggested file: the slice specs (not published)11a-correspondence-core.acceptance.md`

```markdown
- `tools/verify.sh` exits 0 with an empty the stage file, with no Lean warning.
- `python3 tools/cases.py` reports 195 theorem checks, 195 covered, and `RESULT: all checks passed`.
- `data/model_checks.json` has exactly 195 distinct theorem entries; every entry has a valid kind and nonempty exact
  bounds.
- Changing or deleting a theorem entry in `data/model_checks.json` makes `python3 tools/cases.py` exit 1.
- `python3 tools/pins.py --check` passes and pins `data/model_checks.json`.
- `lake build model-oracle` succeeds.
- `lake exe model-oracle "$tmp"` writes one nonempty, valid JSON document with schema 1 and grid
  `model-correspondence-v1`.
- `python3 tools/model_correspondence.py "$tmp"` checks all 23 named definitions and exits 0.
- Deleting one oracle row, duplicating one row, changing one output, adding one row, or changing the grid identifier
  makes `tools/model_correspondence.py` exit 1.
- `.github/workflows/lean.yml` runs the oracle check and cannot pass if the executable or comparator is missing.
- `bash tools/audit.sh` and `bash tools/audit_selftest.sh` still pass.
- The prohibited-form checks include `ModelOracle.lean`.
- `python3 tools/statements.py --check` passes; no existing statement or production definition changed.
```

## Slice 11b spec

Suggested file: the spec of slice 11b-correspondence-models (not published)

```markdown
# Slice 11b: Lean/Python correspondence for the remaining models

Slice 11a established the theorem-check manifest and differential oracle for 23 simpler model definitions. This slice
adds Elections, Succession and the computable part of Entrenchment, enforces complete definition coverage, and adds a
mutation self-test proving that the gate detects semantic drift in a Lean definition even when the theorem-name checks
still pass.

Do not change a production model definition or theorem statement.

## Part A: Elections

Extend `ModelOracle.lean` and `tools/model_correspondence.py` for all 11 definitions in
`USC/Model/Elections.lean`:

- `Vidhan.US.Elections.nth`
- `top`
- `majorities`
- `leaders`
- `count12`
- `countOld`
- `above`
- `houseList`
- `houseChooses`
- `atNoon`
- `senateChooses`

Use these exact grids.

Vote lists:

- every list of length `0..3` with entries `0..4`;
- plus:
  `[269,269]`,
  `[270,268]`,
  `[99,84,41,37]`,
  `[10,9,8,8]`,
  `[10,10,9,8]`,
  `[73,73,65,64,1]`,
  `[73,72,65,64,2]`.

For each list:

- evaluate `top`, `leaders` and `houseList`;
- evaluate `nth` and `above` for each index `0..(length + 1)`;
- evaluate `majorities`, `count12` and `countOld` for
  `n = 0..12`, plus `138`, `261` and `538`.

Contingent-election predicates:

- evaluate both `houseChooses` and `senateChooses` for every triple in `0..12`;
- also evaluate their constitutional boundary cases:
  `(50,33,25)`, `(50,34,25)`, `(50,34,26)`, `(50,50,25)`,
  `(100,66,50)`, `(100,67,50)`, `(100,67,51)`, `(52,49,33)`.

`atNoon`:

- all four Boolean input pairs.

Encode `Outcome` and `AtNoon` by stable constructor names and fields, for example:

    {"tag":"elected","place":0}
    {"tag":"house"}
    {"tag":"vicePresidentElectActs"}

Do not use Lean’s `Repr` strings as the interchange format.

## Part B: Succession

Extend the oracle and comparator for all 10 definitions in `USC/Model/Succession.lean`:

- `Vidhan.US.Succession.presidentLeaves`
- `confirmed`
- `fillVacancy`
- `afterVote`
- `fourDaysTick`
- `congressTick`
- `step`
- `run`
- `acting`
- `clockLegal`

Grids:

Offices:

- all four Boolean `(president, vicePresident)` pairs.

Vote counts:

- every four-tuple from `0..5` for `confirmed` and `fillVacancy`;
- every four-tuple from `0..8` for `afterVote`;
- fixed boundary votes:
  `(217,435,51,100)`,
  `(218,435,50,100)`,
  `(218,435,51,100)`,
  `(289,435,67,100)`,
  `(290,435,66,100)`,
  `(290,435,67,100)`.

Phases:

- `.normal`, `.ownDeclaration`, `.declaredByOthers`;
- `.fourDays d` for `d = 0..5`;
- `.congress d` for `d = 0..22`.

Events:

- the four nullary events;
- votes:
  `(0,435,0,100)`,
  `(289,435,67,100)`,
  `(290,435,66,100)`,
  `(290,435,67,100)`.

Evaluate:

- `fourDaysTick` on `0..6`;
- `congressTick` on `0..23`;
- `acting` and `clockLegal` on every phase;
- `step` on phase × event;
- `run` from every phase on every event list of length `0..3`.

If Lean cannot synthesize `Decidable (clockLegal p)` for an unknown runtime `p`, add a local ordinary `Decidable`
instance in `ModelOracle.lean` by cases on `p`. It must decide the existing `clockLegal` proposition; do not implement
a separate Boolean mirror in Lean.

Encode `Offices`, `Phase` and `Event` with stable JSON tags and fields, not `Repr`.

## Part C: Entrenchment

Extend the oracle and comparator for these seven directly computable definitions in
`USC/Model/Entrenchment.lean`:

- `Vidhan.US.Entrenchment.whole`
- `ruin`
- `words1788`
- `words1808`
- `implied`
- `nothing`
- `withConsent`

Evaluate `whole`, `ruin` and each doctrine on all five `Feature` constructors. Evaluate `withConsent` for both Boolean
consent values, for each of `words1788`, `words1808`, `implied` and `nothing`, and for every feature.

Encode `Feature` by stable constructor name.

Do not claim direct differential coverage for:

- `Lawful`: its definition has higher-order universal quantification and has no executable `Decidable` instance as
  written;
- `Reach`: an inductive proof relation, not a result-producing model function;
- `Stands`: quantifies over constitutions and `Reach` and has no executable decision procedure as written;
- `Constitution` and `Doctrine`: type abbreviations, not result-producing definitions.

The existing finite Python reachability search remains theorem-test support, as recorded in `data/model_checks.json`;
it is not represented as direct evaluation of Lean’s `Reach` relation.

## Part D: enforce definition coverage

Extend the generated `data/model_checks.json` with a `definitions` section.

It must list every declaration in:

- `USC/Model.lean`
- `USC/Model/*.lean`

For each of the 51 directly computable `def`s, record:

- fully qualified name;
- Lean file;
- status `differential`;
- grid family;
- whether its output is a Boolean decision of a `Prop` or a direct data value.

Record `Lawful` and `Stands` as `not_directly_computable`, with the reasons above. Record `Reach`,
`Constitution` and `Doctrine` separately as a proof relation or type abbreviation.

`tools/model_correspondence.py` must scan the model source for top-level `def` declarations and compare the discovered
`(file, short-name)` set with this registry. Fail if:

- a new definition is not classified;
- a definition is removed but remains classified;
- a directly computable definition has no emitted row;
- a definition marked `differential` has no Python mirror;
- a definition is silently moved to an excluded status.

After this slice the correspondence summary must be:

- 51 of 53 `def`s differentially checked;
- 2 of 53 not directly executable as written: `Lawful`, `Stands`;
- `Reach` separately recorded as an inductive proof relation;
- both type abbreviations separately recorded.

Regenerate and repin the manifest deliberately.

## Part E: mutation self-test

Create `tools/model_correspondence_selftest.sh`.

Like `tools/audit_selftest.sh`, it works only on a temporary copy of the repository and uses the existing `.lake`
build products as a cache.

The mutation is in `USC/Model/Apportionment.lean`. Replace exactly:

    def total (l : List Nat) : Nat := l.foldl (· + ·) 0

with:

    def total (l : List Nat) : Nat := if l = [] then 1 else l.foldl (· + ·) 0

This mutation is intentional because:

- the existing `first_house` theorem still compiles: `firstNumbers` is nonempty;
- the existing Python theorem check still passes because it tests `sum(FIRST)`;
- the differential grid contains the empty list and must find
  `Vidhan.US.Apportionment.total [] = 1` in Lean versus `0` in Python;
- only the leaf model module and oracle need rebuilding.

The self-test must:

1. verify the exact source text occurs once before changing it;
2. mutate only the temporary copy;
3. `lake build model-oracle` successfully;
4. run `python3 tools/cases.py` and require it to pass;
5. generate mutated oracle JSON;
6. require `tools/model_correspondence.py` to fail;
7. require its output to name `Vidhan.US.Apportionment.total`;
8. print `RESULT: all checks passed` only if all of these conditions hold.

A build failure is not evidence that the correspondence checker caught the mutation. The self-test fails if the
mutated build does not succeed.

Add this self-test to:

- the empty-stage/full-build branch of `tools/verify.sh`, after the normal correspondence check;
- `.github/workflows/lean.yml`, after the normal correspondence check.

Check near the start of `tools/verify.sh` and CI that both
`tools/model_correspondence.py` and `tools/model_correspondence_selftest.sh` exist. Missing files must fail, not skip.

Do not add this self-test to `tools/all.sh`.

## Part F: final README wording

Replace the temporary slice-11a wording with a precise final statement:

- Lean proves all 195 model and case theorems for all inputs.
- `data/model_checks.json` records whether each Python check is exhaustive within stated finite bounds, a fixed case,
  an operative-text engine check, or a historical-data check, together with its exact bounds.
- The checks are independent tests, not proofs for unbounded inputs.
- A Lean executable and Python mirror differentially test all 51 directly computable model definitions on fixed grids.
- `Lawful` and `Stands` are not directly executable as written; `Reach` is an inductive proof relation.
- `tools/model_correspondence_selftest.sh` demonstrates that the differential gate catches a changed Lean definition
  even when theorem-name coverage and the existing Python theorem check still pass.

Keep the wording neutral: this is mechanical correspondence between implementations, not evidence that a model is
the legally correct reading.

## Performance

The oracle must emit rows in one pass and the comparator must use dictionaries keyed by `(definition,input)`.
Do not invoke Lean once per input.

Target normal incremental cost:

- one small executable build after the library build;
- one oracle process;
- one Python comparison;
- no committed generated output.

The mutation self-test may rebuild the affected leaf module in a cached temporary copy, but must not perform multiple
full clean builds.

## Rules

- Core Lean v4.36 only; no Mathlib.
- No change to production model definitions or theorem statements except the temporary mutation made by the
  self-test in its private copy.
- No `sorry`, `native_decide`, new axiom, `extern`, `unsafe` or `implemented_by`.
- Axiom audit and its existing self-test must still pass.
- Standard-library Python only.
- Every missing, malformed, unknown, duplicate or extra row fails closed.
- Run the full empty-stage gate.
```

### Slice 11b acceptance criteria

Suggested file: the slice specs (not published)11b-correspondence-models.acceptance.md`

```markdown
- `tools/verify.sh` exits 0 with an empty the stage file, with no Lean warning.
- `python3 tools/cases.py` reports 195/195 theorem coverage and validates the committed manifest.
- `data/model_checks.json` contains exactly 195 theorem entries and a complete definition registry.
- The registry reports 51 of 53 `def`s as `differential`; only `Entrenchment.Lawful` and
  `Entrenchment.Stands` are `not_directly_computable`.
- `Entrenchment.Reach`, `Constitution` and `Doctrine` are explicitly classified and are not falsely reported as
  differentially executed functions.
- Adding an unclassified `def` to any model file makes `tools/model_correspondence.py` exit 1.
- `lake build model-oracle` succeeds.
- The oracle/comparator covers all 51 directly computable definitions and exits 0 on the unmodified tree.
- Elections output uses stable JSON constructor tags and covers every stated list, index and vote-count grid.
- Succession output covers all stated phases, events, vote grids and event lists through length 3.
- Entrenchment output covers all five features, both consent values and all four concrete doctrines.
- Missing, duplicate, malformed, unknown and extra oracle rows each cause failure.
- `bash tools/model_correspondence_selftest.sh` exits 0 and prints `RESULT: all checks passed`.
- In the self-test’s mutated copy, `lake build model-oracle` succeeds and `python3 tools/cases.py` passes, but the
  differential comparator fails and names `Vidhan.US.Apportionment.total`.
- `tools/verify.sh` and CI fail if the comparator or correspondence self-test is missing.
- `bash tools/audit.sh` and `bash tools/audit_selftest.sh` pass.
- `python3 tools/statements.py --check` and `python3 tools/pins.py --check` pass.
- No production model definition or theorem statement changed.
```

The important design choice is the `total []` mutation: it demonstrates precisely the gap you identified—a Lean definition can change while the named theorem and its Python check remain green—without relying on a compile failure as evidence.