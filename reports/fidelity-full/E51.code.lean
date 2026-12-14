def f (enacted effective election : Nat) : Bool :=
  decide (enacted < election ∧ election ≤ effective)
