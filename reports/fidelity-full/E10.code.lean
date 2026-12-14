structure Offices where
  president : Bool
  vicePresident : Bool

def g1 (houseYes houseN senateYes senateN : Nat) : Prop := houseN < 2 * houseYes ∧ senateN < 2 * senateYes

def f (o : Offices) (houseYes houseN senateYes senateN : Nat) : Offices :=
  if o.president = true ∧ o.vicePresident = false ∧ g1 houseYes houseN senateYes senateN then ⟨true, true⟩ else o
