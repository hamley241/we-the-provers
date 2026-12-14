def g1 : List Nat → Nat → Nat
  | [], _ => 0
  | v :: _, 0 => v
  | _ :: vs, i + 1 => g1 vs i

def g2 (votes : List Nat) (i : Nat) : List Nat :=
  (List.range votes.length).filter (fun j => decide (g1 votes i < g1 votes j))

def f (votes : List Nat) : List Nat :=
  (List.range votes.length).filter (fun i => decide (0 < g1 votes i ∧ (g2 votes i).length < 3))
