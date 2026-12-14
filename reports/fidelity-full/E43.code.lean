inductive Chamber where
  | house
  | senate

structure ChamberVote where
  chamber : Chamber
  yes : Nat
  denominator : Nat
  yeasAndNays : Bool
  namesEntered : Bool

def f1 (v : ChamberVote) : Bool :=
  decide (0 < v.denominator ∧ v.yes ≤ v.denominator)

def f2 (v : ChamberVote) : Bool :=
  f1 v && decide (2 * v.denominator ≤ 3 * v.yes)
