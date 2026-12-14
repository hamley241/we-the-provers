inductive Weekday where
  | sunday
  | monday
  | tuesday
  | wednesday
  | thursday
  | friday
  | saturday

def f : Weekday → Nat
  | .sunday => 11
  | .monday => 11
  | .tuesday => 11
  | .wednesday => 12
  | .thursday => 12
  | .friday => 12
  | .saturday => 12
