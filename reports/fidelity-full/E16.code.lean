def g1 : List Nat → Nat → Nat
  | [], _ => 0
  | v :: _, 0 => v
  | _ :: vs, i + 1 => g1 vs i

def g2 (votes : List Nat) (n : Nat) : List Nat :=
  (List.range votes.length).filter (fun i => Nat.blt n (2 * g1 votes i))

inductive Outcome where
  | elected (place : Nat)
  | house
  | houseTie

def f (votes : List Nat) (n : Nat) : Outcome :=
  match g2 votes n with
  | [i] => .elected i
  | _ => .house
