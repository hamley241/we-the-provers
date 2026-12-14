inductive Weekday where
  | sunday
  | monday
  | tuesday
  | wednesday
  | thursday
  | friday
  | saturday

inductive PresidentialAction where
  | signed (elapsedCalendarDays : Nat)
  | returnedWithObjections (elapsedCalendarDays : Nat)
  | noAction

def g1 : Weekday → Nat
  | .sunday => 11
  | .monday => 11
  | .tuesday => 11
  | .wednesday => 12
  | .thursday => 12
  | .friday => 12
  | .saturday => 12

def f1 (presented : Weekday) : PresidentialAction → Bool
  | .signed elapsed => decide (elapsed ≤ g1 presented)
  | _ => false

def f2 (presented : Weekday) : PresidentialAction → Bool
  | .returnedWithObjections elapsed =>
      decide (elapsed < g1 presented)
  | _ => false
