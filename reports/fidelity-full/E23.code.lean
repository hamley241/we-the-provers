abbrev g1 (F : Type) := F → Bool
abbrev g2 (F : Type) := F → Bool

abbrev g2 (F : Type) := F → Bool

def f (limit : F) (D : g2 F) (c c' : g1 F) : Prop :=
  c limit = true → ∀ f, D f = true → c f = true → c' f = true

inductive Reach (limit : F) (D : g2 F) : g1 F → g1 F → Prop
  | refl (c) : Reach limit D c c
  | step {a b c} : Reach limit D a b → f limit D b c → Reach limit D a c
