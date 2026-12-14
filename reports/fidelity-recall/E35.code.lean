structure Tenure where
  start : Day
  finish : Day

def f (t : Tenure) (d : Day) : Prop := t.start < d ∧ d < t.finish
