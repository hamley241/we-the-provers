abbrev g1 (F : Type) := F → Bool

inductive Feature where
  | provisos
  | importation
  | capitation
  | equalSuffrage
  | other

def f1 : g1 Feature := fun f => decide (f = importation) || decide (f = capitation) || decide (f = equalSuffrage)

def f2 : g1 Feature := fun f => decide (f = equalSuffrage)

def f3 : g1 Feature := fun f => decide (f = equalSuffrage) || decide (f = provisos)

def f4 : g1 Feature := fun _ => false
