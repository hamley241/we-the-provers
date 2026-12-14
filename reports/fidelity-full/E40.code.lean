inductive Chamber where
  | house
  | senate

def f (raisesRevenue : Bool) (origin : Chamber) : Bool :=
  !raisesRevenue || origin == .house
