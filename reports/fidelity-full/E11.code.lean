inductive Phase where
  | normal
  | ownDeclaration
  | declaredByOthers
  | fourDays (day : Nat)
  | congress (day : Nat)

inductive Event where
  | presidentUnable
  | presidentAble
  | othersDeclare
  | dayPasses
  | vote (houseYes houseN senateYes senateN : Nat)

def g1 (houseYes houseN senateYes senateN : Nat) : Phase :=
  if 2 * houseN ≤ 3 * houseYes ∧ 2 * senateN ≤ 3 * senateYes then .declaredByOthers else .normal

def g2 (day : Nat) : Phase := if day < 4 then .fourDays (day + 1) else .normal

def g3 (day : Nat) : Phase := if day < 21 then .congress (day + 1) else .normal

def f1 : Phase → Event → Phase
  | .normal, .presidentUnable => .ownDeclaration
  | .normal, .othersDeclare => .declaredByOthers
  | .ownDeclaration, .presidentAble => .normal
  | .ownDeclaration, .othersDeclare => .declaredByOthers
  | .declaredByOthers, .presidentAble => .fourDays 0
  | .fourDays _, .othersDeclare => .congress 0
  | .fourDays day, .dayPasses => g2 day
  | .congress _, .vote hy hn sy sn => g1 hy hn sy sn
  | .congress day, .dayPasses => g3 day
  | p, _ => p

def f2 : Phase → Bool
  | .normal => false
  | _ => true
