# Slice 11c: the oracle for Elections, Succession and Entrenchment, and the definition registry

## What was made

- `ModelOracle.lean`: three new row groups, `electionRows`, `successionRows`, `entrenchmentRows`, with the grids of the
  design (Slice 11b, Parts A to C). Each value of `Outcome`, `AtNoon`, `Phase` and `Event` is a JSON object with a
  `tag` (the constructor name) and named fields, for example `{"tag":"elected","place":0}`,
  `{"tag":"congress","day":3}`, `{"tag":"vote","houseYes":290,"houseN":435,"senateYes":67,"senateN":100}`. `Offices`
  is `{"president":b,"vicePresident":b}`. A `Feature` and a doctrine are their constructor or definition name as a
  string. No `Repr` is used. `clockLegal` has a local `Decidable` instance in the oracle, by cases on the phase; it
  decides the existing proposition (`inferInstanceAs (Decidable True)`, `(d ≤ 4)`, `(d ≤ 21)`). No production model
  definition or theorem statement changed.
- `tools/model_correspondence.py`: Python mirrors of the 28 new definitions (Elections 11, Succession 10,
  Entrenchment 7), their grids, and the registry check:
  - it scans `USC/Model.lean` and `USC/Model/*.lean` for each `def`, `abbrev`, and `inductive` whose type ends in
    `Prop`, at any indentation, after it removes comments and string and char literals; it follows `namespace`,
    `section`, `mutual` and `end` to make the full name; it needs each one to have a registry entry with that exact
    full name in the same file;
  - it fails if a source definition is not classified, if a registry entry names no source definition, if a
    `differential` entry has no Python mirror or no oracle row, if a Python mirror has no registry entry, or if a
    definition other than the five fixed exclusions (`EXCLUDED`) has a status other than `differential`;
  - it prints the summary line `registry: 51 of 53 model defs differentially checked; ...`.
- `tools/cases.py`: the `DEFINITIONS` table, written into `data/model_checks.json` as `definitions` by
  `--write-manifest` (the ordinary run fails if the file differs). 56 entries: 51 `differential` (each with
  `lean_file`, `grid` family and `output` `decide` or `value`), `Lawful` and `Stands` `not_directly_computable`,
  `Reach` `proof_relation`, `Constitution` and `Doctrine` `type_abbreviation`, each excluded one with a reason.
- `data/model_checks.json` regenerated; `data/pins.json` repinned with `python3 tools/pins.py --write` (the only
  change is the hash of `data/model_checks.json`, for the new `definitions` section and one sentence of `note`).
- `README.md`: the oracle paragraph states the real coverage (51 of 53) and why `Lawful` and `Stands` are not
  directly executable.

`Article.follows` was already done in slice 11b; nothing was deferred.

## Counts (real)

- `def`s in the model files: 53 (Model 7, Ribbon 2, Sunsets 10, Apportionment 4, Elections 11, Succession 10,
  Entrenchment 9). Differential: 51. Not directly executable: 2 (`Lawful`, `Stands`). Codex's counts are correct.
- Oracle rows: 76,607 (30,094 before). The Succession event lists have length 0 to 3, as in the design: the oracle
  run takes about 1.4 s (with the 9.7 MB output), so the fallback to length 2 was not necessary.

## Results

    $ lake build model-oracle && lake exe model-oracle /tmp/mo11c.json && python3 tools/model_correspondence.py /tmp/mo11c.json
    76607 oracle rows, 76607 expected rows, 51 definitions, 0 differences
    registry: 51 of 53 model defs differentially checked; not directly executable: Vidhan.US.Entrenchment.Lawful, Vidhan.US.Entrenchment.Stands; also classified: Vidhan.US.Entrenchment.Reach (proof_relation), Vidhan.US.Entrenchment.Constitution (type_abbreviation), Vidhan.US.Entrenchment.Doctrine (type_abbreviation)
    RESULT: all checks passed

An unclassified indented `def`, on a scratch copy (`cp -R tools data USC` to a temporary directory; the line
`  def extra (n : Nat) : Nat := n + 1`, with two spaces of indent, put before `end Vidhan.US.Elections` in
`USC/Model/Elections.lean`):

    USC/Model/Elections.lean: the definition Vidhan.US.Elections.extra is not classified in the `definitions` registry of data/model_checks.json
    76607 oracle rows, 76607 expected rows, 51 definitions, 1 differences
    RESULT: FAIL            (exit 1)

An indented `@[simp] def nested := 1` inside `namespace Days` of `USC/Model/Ribbon.lean`, with `def inComment` in a
block comment and `def lineComment` in a line comment next to it: only `Vidhan.Days.nested` is reported, exit 1.

Registry changes on the scratch copy (`Elections.top` set to `not_directly_computable`, the `Sunsets.truman` entry
removed, an entry `Sunsets.gone` added), exit 1:

    Vidhan.US.Elections.top has the status 'not_directly_computable'; only [...the five exclusions...] may be excluded, each with its fixed status
    Vidhan.US.Sunsets.gone is marked differential but has no Python mirror
    Vidhan.US.Sunsets.gone is marked differential but the oracle emitted no row for it
    the Python mirror Vidhan.US.Sunsets.truman has no registry entry
    USC/Model/Sunsets.lean: the definition Vidhan.US.Sunsets.truman is not classified in the `definitions` registry of data/model_checks.json
    Vidhan.US.Sunsets.gone (USC/Model/Sunsets.lean) is in the registry but there is no such definition in the source

Gate: `bash `tools/verify.sh` with an empty the stage file: exit 0, `all gates green`, zero lines with `warning` in
the log. Inside it: `bash tools/all.sh`, `python3 tools/statements.py --check`, `lake build`, the oracle and the
comparator, `bash tools/audit.sh`, `bash tools/audit_selftest.sh` all pass. `python3 tools/pins.py --check` passes.

## Deviations and notes

- The fixed boundary vote tuples are used for `confirmed`, `fillVacancy` (for each of the four `Offices`) and
  `afterVote`. None of them is inside the small cubes, so there is no duplicate key.
- The scan is a line-based reader, not a Lean parser. It finds a declaration keyword at the start of a line after
  optional indent and modifiers (`noncomputable`, `private`, `protected`, `partial`, `unsafe`, `@[...]`). A
  declaration that a macro makes, or one whose keyword is not first on its line, is not found. The model files
  have no such declaration now.
- `withConsent` is evaluated only for the four named doctrines, as the design says, not for arbitrary functions.

## Not done

- The mutation self-test (`tools/model_correspondence_selftest.sh`, design Part E) and the final README wording of
  Part F that names it: slice 11d.
- No commit and no push were made.
