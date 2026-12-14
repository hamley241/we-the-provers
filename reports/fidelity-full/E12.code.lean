inductive Phase where
  | normal
  | ownDeclaration
  | declaredByOthers
  | fourDays (day : Nat)
  | congress (day : Nat)

def f (day : Nat) : Phase := if day < 4 then .fourDays (day + 1) else .normal
