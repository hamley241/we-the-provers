def g1 : List Nat → Nat → Nat
  | [], _ => 0
  | v :: _, 0 => v
  | _ :: vs, i + 1 => g1 vs i

def g2 : List Nat → Nat
  | [] => 0
  | v :: vs => if g2 vs < v then v else g2 vs

def g3 (votes : List Nat) : List Nat :=
  (List.range votes.length).filter (fun i => Nat.beq (g1 votes i) (g2 votes))

inductive Outcome where
  | elected (place : Nat)
  | house
  | houseTie

def f (votes : List Nat) (n : Nat) : Outcome :=
  if n < 2 * g2 votes then
    match g3 votes with
    | [i] => .elected i
    | _ => .houseTie
  else .house
