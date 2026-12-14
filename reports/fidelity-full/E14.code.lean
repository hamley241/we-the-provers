inductive Phase where
  | normal
  | ownDeclaration
  | declaredByOthers
  | fourDays (day : Nat)
  | congress (day : Nat)

def f (houseYes houseN senateYes senateN : Nat) : Phase :=
  if 2 * houseN ≤ 3 * houseYes ∧ 2 * senateN ≤ 3 * senateYes then .declaredByOthers else .normal
