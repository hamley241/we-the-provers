inductive Weekday where
  | sunday
  | monday
  | tuesday
  | wednesday
  | thursday
  | friday
  | saturday

def Weekday.next : Weekday → Weekday
  | .sunday => .monday
  | .monday => .tuesday
  | .tuesday => .wednesday
  | .wednesday => .thursday
  | .thursday => .friday
  | .friday => .saturday
  | .saturday => .sunday

def g1 : Weekday → Nat → Nat
  | _, 0 => 0
  | w, n + 1 =>
      (if w.next == .sunday then 0 else 1) +
        g1 w.next n

def f : Weekday → Nat
  | .sunday => 11
  | .monday => 11
  | .tuesday => 11
  | .wednesday => 12
  | .thursday => 12
  | .friday => 12
  | .saturday => 12
