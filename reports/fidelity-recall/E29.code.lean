def f (pop reps : Nat) : Prop := 1 ≤ reps ∧ reps ≤ 50 ∧ (reps = 1 ∨ 30000 * reps ≤ pop)
