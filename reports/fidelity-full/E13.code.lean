inductive Phase where
  | normal
  | ownDeclaration
  | declaredByOthers
  | fourDays (day : Nat)
  | congress (day : Nat)

def f (day : Nat) : Phase := if day < 21 then .congress (day + 1) else .normal
