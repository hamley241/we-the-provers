structure Tenure where
  start : Day
  finish : Day

def g1 (t : Tenure) (d : Day) : Prop := t.start ≤ d ∧ d < t.finish

def g2 : Day := 19470321
def g3 : Day := 19510227

def g3 : Day := 19510227

def f1 (t : Tenure) : Prop := g1 t g2

def f2 (t : Tenure) : Prop := f1 t ∧ g1 t g3
