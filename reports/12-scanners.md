# Slice 12: the three source scanners fail closed (Codex review 6)

## Approach

Fail closed, with one shared tokenizer. `tools/leansrc.py` holds `blank_comments` (moved unchanged from
`tools/model_correspondence.py`: it blanks `--` and nested `/- -/` comments and string and char literals, and keeps
the positions) and two functions that find each declaration keyword as a token in the blanked source:

- `unread_theorems(src)`: each `theorem` or `lemma` token that is not in the one form that the theorem scanners read,
  `theorem <name>` at the start of a line with the name on the same line. So a `private theorem`, a `protected
  theorem`, a theorem after an attribute (`@[simp] theorem`), an indented theorem, a theorem with its name on the next
  line and any `lemma` are rejected, not read.
- `unread_decls(src, DECL)`: each `def`, `abbrev`, `inductive`, `structure`, `class`, `opaque` or `instance` token
  that the line pattern `DECL` of `tools/model_correspondence.py` does not read as the keyword of its line with the
  name on the same line (for example `def` alone at the end of a line, or `class inductive`), and each `inductive`,
  `structure` or `class` whose header does not end on its line in `where` or `Prop` (before, an `inductive` with
  `: Prop` on the next line was skipped as not `Prop`-valued). The one other form is an anonymous `instance`
  (`instance :` or `instance (` + binders at the start of a line); an `instance (priority := ...)` is not read, because
  a name can follow it. Modifiers and attributes on the line before (`@[simp]` then `private def x`) are read
  correctly, because `DECL` matches the `def` line, and the definition must then be classified.
- `DECL` and `scan_model_sources` read `structure`, `class`, `opaque` and named `instance` too (review 7, I1): before,
  `unread_decls` accepted a same-line `structure`, named `instance` or `opaque`, but `DECL` did not extract it, so it
  did not need a registry entry. Now an `opaque` and a named `instance` must be classified, and a `structure` or
  `class` must be classified if it is `Prop`-valued, as an `inductive`. A `structure` or `class` that is not
  `Prop`-valued (`Tenure`, `Offices`) is a data type, as a non-`Prop` `inductive`, and needs no entry. The model files
  have no named instance and no opaque now, so the registry did not change.

The scanners use these:

- `tools/cases.py`: a FAIL for each unread theorem in its `FILES`; also a FAIL if a file of `USC/Model/` or
  `USC/Cases/` is not in `FILES` (before, a new model file was not read at all).
- `tools/statements.py`: exits 1 (`RESULT: FAIL`) on an unread theorem in any file under `USC/`, in each mode.
- `tools/model_correspondence.py`: `registry_problems` gives a fault for each unread declaration of the model files.

The improved scanner finds the same 397 statements: `python3 tools/statements.py --check` passes with no change to
`data/statements.json`. No theorem of `USC/` is in an unread form.

## Finding 3

- `tools/audit.sh` and `tools/verify.sh`: the prohibited-form grep has `\bsorryAx\b`. The existing list has no
  pattern for `Classical.ofNonempty`, so none was added.
- `Audit.lean` imports `ModelOracle` too, and runs `collectAxioms` on each declaration of the `ModelOracle` module
  (defs, instances, theorems; 49 now), with the same allowed axioms. It prints `checked N oracle declarations`;
  `tools/audit.sh` needs N > 0 and the `ModelOracle` module in the module list. `tools/audit.sh` must now run after
  `lake build model-oracle` (the gate and CI already build it before the audit).
- `tools/audit.sh` compiles `Audit.lean` with `lake env lean -DwarningAsError=true Audit.lean` (review 7, I2).
  `Audit.lean` is not a module of `lake build --wfail`, so before, a warning in it (for example from `admit`, which no
  pattern finds) did not fail the audit. Checked by hand: on a file with `by admit`, `lean` exits 0 with a warning, and
  `lean -DwarningAsError=true` exits 1 with an error.
- The theorem count is now 1095 (before 1090): the 5 extra are theorems that Lean generates in `ModelOracle`.
- `tools/verify.sh` and `.github/workflows/lean.yml` build with `lake build --wfail` (and `lake build --wfail
  model-oracle`), so any Lean warning, for example the one that `sorry` or `admit` gives, fails the gate.

## Self-tests

- `tools/audit_selftest.sh` (changed): the old case "a theorem that uses a new axiom" used `sorryAx` directly, which
  the grep now catches; it now uses `by admit` (no pattern finds it) and expects `rests on [sorryAx]`. New cases: a
  direct `sorryAx` in `USC/Model.lean` and in `ModelOracle.lean` (grep); a def `by admit` in `ModelOracle.lean`
  (`selftestOracleAdmit rests on [sorryAx]`, dependency audit); `lake build --wfail` fails on a `sorry` warning; a
  theorem `by admit` in `Audit.lean` fails the audit (`Audit.lean failed`).
- `tools/scanner_selftest.sh` (new): on a copy, `tools/cases.py` and `tools/statements.py --check` fail on a
  `private theorem`, a theorem after `@[simp]`, a theorem with its name on the next line; `tools/cases.py` fails on a
  theorem with no check and on a model file not in `FILES`; the correspondence check fails on a `def` with its name on
  the next line, a `private noncomputable def` (not classified), an `@[simp]` line then `protected def` (not
  classified), an `inductive` with `: Prop` on the next line, and `opaque` with its name on the next line; a
  same-line `Prop` `structure`, `Prop` `class`, named `instance` and `opaque` (each `is not classified`), an
  `instance (priority := low) <name>` and a `class inductive` (unread). Each case
  must fail with words that name the cause. It also checks that the three tools pass on the unchanged copy.
- Both run in `tools/verify.sh` (full build) and in CI; the gate and CI fail if `tools/leansrc.py` or
  `tools/scanner_selftest.sh` is missing.

## Results

- `bash `tools/verify.sh` with an empty the stage file: exit 0, `all gates green`, no Lean warning in the log.
- `python3 tools/statements.py --check`: 397 statements in 36 files, the same (`RESULT: all checks passed`).
- `python3 tools/pins.py --check`, `bash tools/all.sh`, `python3 tools/cases.py` (195 entries): pass.
- `bash tools/audit.sh`: 1095 theorems examined (the source has 357), 49 ModelOracle declarations examined, passed.
- `bash tools/audit_selftest.sh`: 11 of 11 [ok]. `bash tools/scanner_selftest.sh`: 24 of 24 [ok].
- Correspondence check and `bash tools/model_correspondence_selftest.sh`: pass.
- No commit was made.

## Not done

- `decide +native` is not in the prohibited-form grep (the word `native_decide` does not match it). The dependency
  audit catches its axiom (`Lean.ofReduceBool`) in `USC`, `Leanvidhan` and `ModelOracle`.
- An anonymous `instance` is not in the registry (it has no name in the source); its axioms are checked by the
  dependency audit only through the theorems that use it.
- `unread_decls` treats any `def`/`instance`/... token that is not a declaration (none exist now) as unread: it fails
  closed, it does not parse Lean.
- The `cite`, `test` and `bill` forms of `tools/statements.py` are still read by line patterns; they are project
  syntax with no modifiers, and `tools/cases.py` counts `cite` lines against the lines it read.
