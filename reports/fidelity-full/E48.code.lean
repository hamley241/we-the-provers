inductive Chamber where
  | house
  | senate

inductive Weekday where
  | sunday
  | monday
  | tuesday
  | wednesday
  | thursday
  | friday
  | saturday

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

inductive PresidentialAction where
  | signed (elapsedCalendarDays : Nat)
  | returnedWithObjections (elapsedCalendarDays : Nat)
  | noAction

inductive BillOutcome where
  | lawBySignature
  | lawByOverride
  | lawByLapse
  | notLawReturned
  | notLawPreventedReturn

def Chamber.g1 : Chamber → Chamber
  | .house => .senate
  | .senate => .house

def g2 (v : ChamberVote) : Bool :=
  decide (0 < v.denominator ∧ v.yes ≤ v.denominator)

def g3 (v : ChamberVote) : Bool :=
  g2 v && decide (2 * v.denominator ≤ 3 * v.yes)

def g4 (origin : Chamber) (a : OverrideAttempt) : Bool :=
  (a.first.chamber == origin) &&
  (a.second.chamber == origin.g1) &&
  g3 a.first &&
  g3 a.second

def g5 : Weekday → Nat
  | .sunday => 11
  | .monday => 11
  | .tuesday => 11
  | .wednesday => 12
  | .thursday => 12
  | .friday => 12
  | .saturday => 12

def g6 (presented : Weekday) : PresidentialAction → Bool
  | .signed elapsed => decide (elapsed ≤ g5 presented)
  | _ => false

def g7 (presented : Weekday) : PresidentialAction → Bool
  | .returnedWithObjections elapsed =>
      decide (elapsed ≤ g5 presented)
  | _ => false

def f1
    (presented : Weekday)
    (action : PresidentialAction)
    (origin : Chamber)
    (attempt : OverrideAttempt) : Bool :=
  g7 presented action && g4 origin attempt

def f2
    (presented : Weekday)
    (action : PresidentialAction)
    (preventsReturn : Bool) : Bool :=
  !g6 presented action &&
  !g7 presented action &&
  !preventsReturn

def f3
    (presented : Weekday)
    (action : PresidentialAction)
    (preventsReturn : Bool)
    (origin : Chamber)
    (attempt : OverrideAttempt) : BillOutcome :=
  if g6 presented action then
    .lawBySignature
  else if g7 presented action then
    if g4 origin attempt then
      .lawByOverride
    else
      .notLawReturned
  else if preventsReturn then
    .notLawPreventedReturn
  else
    .lawByLapse

def f4 : BillOutcome → Bool
  | .lawBySignature | .lawByOverride | .lawByLapse => true
  | .notLawReturned | .notLawPreventedReturn => false
