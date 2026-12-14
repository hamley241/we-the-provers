import USC
import ModelOracle
/-! Checks what each theorem of the `USC` and `Leanvidhan` modules, and each declaration of the `ModelOracle` module,
rests on. It fails if anything but Lean's standard axioms appears. It prints the modules and the numbers of theorems
and of oracle declarations; tools/audit.sh compares them with the source files. -/
open Lean

run_cmd do
  let env ← getEnv
  let root (n : Name) : Option Name := (env.getModuleIdxFor? n).map fun i => env.header.moduleNames[i.toNat]!.getRoot
  let ours (n : Name) : Bool := [some `USC, some `Leanvidhan].contains (root n)
  for m in env.header.moduleNames do
    if [`USC, `Leanvidhan, `ModelOracle].contains m.getRoot then logInfo m!"module {m}"
  let (thms, assumed) := env.constants.map₁.fold (init := ((#[] : Array Name), (#[] : Array Name))) fun (t, a) n ci =>
    if !ours n && root n != some `ModelOracle then (t, a) else match ci with
      | .thmInfo _ => (t.push n, a)
      | .axiomInfo _ => (t, a.push n)
      | _ => (t, a)
  let oracle := env.constants.map₁.fold (init := (#[] : Array Name)) fun o n _ =>
    if root n == some `ModelOracle then o.push n else o
  let mut bad : Array MessageData := assumed.map fun n => m!"{n} is assumed, not proved"
  for n in thms ++ oracle do
    let extra := (← collectAxioms n).filter fun a => ![``propext, ``Classical.choice, ``Quot.sound].contains a
    unless extra.isEmpty do bad := bad.push m!"{n} rests on {extra}"
  logInfo m!"checked {thms.size} theorems"
  logInfo m!"checked {oracle.size} oracle declarations"
  unless bad.isEmpty do throwError "unexpected axioms:\n{MessageData.joinSep bad.toList "\n"}"
