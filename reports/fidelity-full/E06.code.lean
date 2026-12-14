inductive Office where
  | representative | senator | president

def f : Office → Nat
  | .representative => 25
  | .senator => 30
  | .president => 35
