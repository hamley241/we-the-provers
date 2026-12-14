abbrev g1 (F : Type) := F → Bool

inductive Feature where
  | provisos
  | importation
  | capitation
  | equalSuffrage
  | other

def f (consents : Bool) (D : g1 Feature) : g1 Feature := fun f => D f && !(consents && decide (f = equalSuffrage))
