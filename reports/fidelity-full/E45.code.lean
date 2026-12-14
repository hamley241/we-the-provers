inductive Weekday where
  | sunday
  | monday
  | tuesday
  | wednesday
  | thursday
  | friday
  | saturday

def Weekday.g1 : Weekday → Weekday
  | .sunday => .monday
  | .monday => .tuesday
  | .tuesday => .wednesday
  | .wednesday => .thursday
  | .thursday => .friday
  | .friday => .saturday
  | .saturday => .sunday

def f : Weekday → Nat → Nat
  | _, 0 => 0
  | w, n + 1 =>
      (if w.g1 == .sunday then 0 else 1) +
        f w.g1 n
