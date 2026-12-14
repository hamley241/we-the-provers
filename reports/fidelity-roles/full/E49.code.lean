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

inductive OtherMeasureKind where
  | order
  | resolution
  | vote

def Chamber.g1 : Chamber → Chamber
  | .house => .senate
  | .senate => .house

def g2
    (kind : OtherMeasureKind)
    (concurrenceNecessary questionOfAdjournment : Bool) : Bool :=
  match kind with
  | .order | .resolution | .vote =>
      concurrenceNecessary && !questionOfAdjournment

def g3 (v : ChamberVote) : Bool :=
  decide (0 < v.denominator ∧ v.yes ≤ v.denominator)

def g4 (v : ChamberVote) : Bool :=
  g3 v && decide (2 * v.denominator ≤ 3 * v.yes)

def g5 (origin : Chamber) (a : OverrideAttempt) : Bool :=
  (a.first.chamber == origin) &&
  (a.second.chamber == origin.g1) &&
  g4 a.first &&
  g4 a.second

def f
    (kind : OtherMeasureKind)
    (concurrenceNecessary questionOfAdjournment approved disapproved : Bool)
    (origin : Chamber)
    (attempt : OverrideAttempt) : Bool :=
  !g2 kind concurrenceNecessary questionOfAdjournment ||
  approved ||
  (disapproved && g5 origin attempt)
