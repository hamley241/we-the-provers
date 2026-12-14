def g1 (enacted effective election : Nat) : Bool :=
  decide (enacted < election ∧ election ≤ effective)

def f (enacted effective : Nat) (elections : List Nat) : Bool :=
  elections.any (g1 enacted effective)
