import Leanvidhan.Kernel.Search
/-!
# A whole timeline, checked at once

This file is a copy of the helper definitions of `Leanvidhan/Model/Days.lean` in
the reference project (`lit`, `Article.follows`, `lit_congr`,
`Article.follows_sound`, `Days.lit_two`, `Days.lit_one`). The words of the
definitions and of the proofs are not changed. The reference file also has
theorems about the Constitution of India; those are not copied.

A question put to a provision on every day gives a ribbon: yes from one day, no
from another. The answer can change only on the day of an amendment, so one look
at each version of the text settles the ribbon.

`follows a s ends P`: from day `s`, the answer to `P` turns on at the first day
in `ends`, off at the second, and so on. `follows_sound` says that the ribbon is
then right on every day from `s`.
-/

namespace Vidhan

/-- On or off on day `d`, if it switches on each day in `ends`. -/
def lit (ends : List Day) (d : Day) : Bool := ends.foldr (fun p b => xor (Nat.ble p d) b) false

def Article.follows (a : Article) (s : Day) (ends : List Day) (P : Option Text → Bool) : Bool :=
  (P (a.on s) == lit ends s) && a.edits.all (fun e => Nat.blt e.day s || (P (a.on e.day) == lit ends e.day))
    && ends.all (fun p => Nat.ble p s || a.edits.any (fun e => Nat.beq e.day p))

theorem lit_congr {x d : Nat} : ∀ {ends : List Day}, (∀ p ∈ ends, (p ≤ d ↔ p ≤ x)) → lit ends d = lit ends x
  | [], _ => rfl
  | p :: ps, h => by
    have ih := lit_congr (ends := ps) (fun q hq => h q (List.mem_cons_of_mem _ hq))
    have hp : Nat.ble p d = Nat.ble p x := by
      rw [Bool.eq_iff_iff, Nat.ble_eq, Nat.ble_eq]
      exact h p (by simp)
    simp only [lit, List.foldr_cons] at ih ⊢
    rw [ih, hp]

theorem Article.follows_sound {a : Article} {s d : Nat} {ends : List Day} {P : Option Text → Bool}
    (h : a.follows s ends P = true) (hd : s ≤ d) : P (a.on d) = lit ends d := by
  unfold follows at h
  rw [Bool.and_eq_true, Bool.and_eq_true] at h
  obtain ⟨⟨h0, he⟩, hp⟩ := h
  obtain ⟨x, hx, h1, h2, h3⟩ := last_edit_before d a.edits s hd
  have e : a.on d = a.on x := by
    have : a.upTo d = a.upTo x := by
      unfold upTo
      apply List.filter_congr
      intro f hf
      rw [Bool.eq_iff_iff]
      exact ⟨fun k => Nat.ble_eq_true_of_le (h3 f hf (Nat.le_of_ble_eq_true k)), fun k => Nat.ble_eq_true_of_le (Nat.le_trans (Nat.le_of_ble_eq_true k) h2)⟩
    unfold on; rw [this]
  have l : lit ends d = lit ends x := by
    apply lit_congr
    intro p hm
    refine ⟨fun k => ?_, fun k => Nat.le_trans k h2⟩
    have := List.all_eq_true.mp hp p hm
    rw [Bool.or_eq_true] at this
    rcases this with c | c
    · exact Nat.le_trans (Nat.le_of_ble_eq_true c) h1
    · obtain ⟨f, hf, r⟩ := List.any_eq_true.mp c
      have r' : f.day = p := Nat.eq_of_beq_eq_true r
      exact r' ▸ h3 f hf (r' ▸ k)
  rw [e, l]
  rcases hx with r | ⟨f, hf, r⟩
  · rw [r]; exact eq_of_beq h0
  · have := List.all_eq_true.mp he f hf
    rw [Bool.or_eq_true] at this
    rcases this with k | k
    · have k' : f.day < s := Nat.le_of_ble_eq_true k
      exact absurd (r ▸ h1) (Nat.not_le_of_lt k')
    · rw [r]; exact eq_of_beq k

namespace Days

variable {d : Nat}

/-- What a ribbon with two ends says, in plain terms. -/
theorem lit_two {p q : Nat} (h : p ≤ q) : lit [p, q] d = true ↔ p ≤ d ∧ d < q := by
  have e : lit [p, q] d = xor (Nat.ble p d) (xor (Nat.ble q d) false) := rfl
  rw [e]
  cases h1 : Nat.ble p d <;> cases h2 : Nat.ble q d <;>
    simp only [← Bool.not_eq_true, Nat.ble_eq] at h1 h2 <;> simp <;> omega

/-- And with one. -/
theorem lit_one {p : Nat} : lit [p] d = true ↔ p ≤ d := by simp [lit]

end Days
end Vidhan
