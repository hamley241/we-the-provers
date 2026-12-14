# Slice 11b: the Lean model oracle and the Python comparator (core models)

## What was made

- `ModelOracle.lean` and the `model-oracle` `lean_exe` target in `lakefile.toml`. It imports `USC.Models`, needs exactly
  one argument (the output file), and writes one JSON document: `schema` 1, `grid` `model-correspondence-v1`, 30,094
  rows in a fixed order. Propositions become `Bool` with `decide`; for `twoThirds`, `threeFourths` and `majority` the
  oracle has local `Decidable` instances made by `unfold` (the production files have none). No production definition
  or statement changed.
- `tools/model_correspondence.py` (standard library). It has its own mirror of each definition and its own copy of
  each grid. It does not read answers from the oracle output or from `data/model_checks.json`. For `Article.follows`
  it finds the ten ribbon theorems in `USC/Model/Sunsets.lean` with the regex of `tools/cases.py` and computes
  `follows` from the edit lists of `tools/check.py` (`run_edits`), not from the final ribbon.
- `tools/verify.sh` (empty stage): `lake build model-oracle`, `lake exe model-oracle "$oracle"`, the comparator; each
  checked, the temporary file removed by a trap. `ModelOracle.lean` is in the prohibited-form grep, with an added check
  for `unsafe` and `implemented_by` in it.
- `tools/audit.sh`: `ModelOracle.lean` is in `src` (so the `sorry`/`native_decide`/`axiom`/`extern` grep and the
  exact `implemented_by` check cover it), plus an `unsafe` check for it.
- `.github/workflows/lean.yml`: the step "Lean/Python model correspondence" after `lake build`.
- `README.md`: a paragraph on the oracle; it says that Elections, Succession and Entrenchment follow in slice 11c.

## Definitions: all 23

`twoThirds`, `threeFourths`, `majority`, `electors`, `maxElections`, `tenure`, `minAge`, `lit`, `Article.follows`,
`before1808`, `sevenYearsAfter`, `inTime`, `octoberAfter`, `holds`, `proposed22`, `operative22`, `exempt`,
`remainderApplies`, `truman`, `Allowed`, `firstNumbers`, `total`, `StateAllowed`. `Article.follows` is not deferred.

## Deviation from the design grids

- The design lists `(0,0,0)` as a fixed `electors` triple, but it is already in the `0..8` cube. A duplicate key is a
  failure, so both sides leave out the second copy (732 to 731 rows).
- `lit` on the Sunsets ribbons: the ribbon `[17880621]` occurs in two theorems; it is evaluated once. `[]` has no end,
  so it gives no rows.

## Results

    $ lake exe model-oracle /tmp/mo.json && python3 tools/model_correspondence.py /tmp/mo.json
    30094 oracle rows, 30094 expected rows, 23 definitions, 0 differences
    RESULT: all checks passed

Mutations of the oracle output (each exit 1):

| change | output |
|---|---|
| delete row 100 | `missing row ["Vidhan.US.twoThirds",[1,19]]` |
| duplicate row 5 | `row 6: duplicate row ["Vidhan.US.twoThirds",[0,5]]` |
| change row 7000 | `different output for ["Vidhan.US.threeFourths",[5,34]]: Lean true, Python false` |
| add a row | `extra row ["Vidhan.US.majority",[1000,1]]` |
| grid `model-correspondence-v2` | `wrong schema or grid: ...` |
| `"schema": true`, `1.0` or `"1"` | `wrong schema or grid: ...` (the schema must be the integer 1) |
| empty file / no file | `... is empty` / `cannot read ...` |

The oracle exits 1 with no argument (`usage: model-oracle <output.json>`) and with a path that cannot be written.

- `bash `tools/verify.sh` with an empty the stage file: exit 0, `all gates green`, no Lean warning in the log.
- `python3 tools/statements.py --check`, `python3 tools/pins.py --check`, `bash tools/all.sh`, `bash tools/audit.sh`,
  `bash tools/audit_selftest.sh`: all pass (inside the gate run).

## Not done

- Elections, Succession and Entrenchment: slice 11c. Definition-coverage enforcement and the mutation self-test:
  later slices.
- The oracle's ribbon-theorem list is written by hand in `ModelOracle.lean`; a new ribbon theorem in `Sunsets.lean`
  makes the comparator fail (missing row) until the oracle list is updated. That is the intended drift check.
- No commit was made.
