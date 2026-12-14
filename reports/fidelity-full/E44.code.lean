inductive Chamber where
  | house
  | senate

structure ChamberVote where
  chamber : Chamber
  yes : Nat
  denominator : Nat
  yeasAndNays : Bool
  namesEntered : Bool

structure OverrideAttempt where
  first : ChamberVote
  second : ChamberVote
  objectionsEntered : Bool
  sentWithObjections : Bool

def Chamber.g1 : Chamber → Chamber
  | .house => .senate
  | .senate => .house

def g2 (v : ChamberVote) : Bool :=
  decide (0 < v.denominator ∧ v.yes ≤ v.denominator)

def g3 (v : ChamberVote) : Bool :=
  g2 v && decide (2 * v.denominator ≤ 3 * v.yes)

def f1 (origin : Chamber) (a : OverrideAttempt) : Bool :=
  (a.first.chamber == origin) &&
  (a.second.chamber == origin.g1) &&
  g3 a.first &&
  g3 a.second

def f2 (origin : Chamber) (a : OverrideAttempt) : Bool :=
  f1 origin a &&
  a.objectionsEntered &&
  a.sentWithObjections &&
  a.first.yeasAndNays &&
  a.first.namesEntered &&
  a.second.yeasAndNays &&
  a.second.namesEntered
