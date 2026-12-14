inductive Office where
  | representative | senator | president

def f : Office → Nat
  | .representative => 25
  | .senator => 25
  | .president => 35
