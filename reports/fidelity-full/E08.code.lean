structure Offices where
  president : Bool
  vicePresident : Bool

def f (o : Offices) : Offices := ⟨o.vicePresident, false⟩
