def g1 (enacted effective election : Nat) : Bool :=
  decide (enacted < election ∧ election ≤ effective)

def g2 (enacted effective : Nat) (elections : List Nat) : Bool :=
  elections.any (g1 enacted effective)

def f (variesCompensation : Bool) (enacted effective : Nat) (elections : List Nat) : Bool :=
  !variesCompensation || g2 enacted effective elections
