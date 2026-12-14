import USC.Text
/-!
# The size of the House: Article I, Section 2

The text gives the House a ceiling and a floor, and no number. "The Number of
Representatives shall not exceed one for every thirty Thousand, but each State
shall have at Least one Representative". Until the first census the text gave
each of the thirteen States a number; the thirteen numbers sum to 65.

The number 435 is not in the Constitution. It is in a statute. Here the
population and the number of States are parameters.

The ceiling can be read for the nation as a whole or for each State. The first
part reads it for the nation; the second part reads it for one State. The
theorems say what follows from each reading.
-/

namespace Vidhan.US.Apportionment

/-! ## The words -/

cite ceiling_and_floor : a1_s2 at 17880621 says "The Number of Representatives shall not exceed one for every thirty Thousand, but each State shall have at Least one Representative"
cite first_numbers : a1_s2 at 17880621 says "the State of New Hampshire shall be entitled to chuse three, Massachusetts eight, Rhode-Island and Providence Plantations one, Connecticut five, New-York six, New Jersey four, Pennsylvania eight, Delaware one, Maryland six, Virginia ten, North Carolina five, South Carolina five, and Georgia three"
cite every_ten_years : a1_s2 at 17880621 says "within every subsequent Term of ten Years"
cite two_senators : a1_s3 at 17880621 says "two Senators from each State"
cite electors_equal : a2_s1 at 17880621 says "a Number of Electors, equal to the whole Number of Senators and Representatives to which the State may be entitled in the Congress"

/-- The ceiling and the floor have been in the text on every day from 21 June 1788: no amendment changed them. -/
theorem ceiling_never_amended :
    a1_s2.always 17880621 (fun t => hears t law!"shall not exceed one for every thirty Thousand, but each State shall have at Least one Representative") = true := by
  decide +kernel

/-- The number 435 is not in Article I, Section 2, in figures or in words. -/
theorem no_435 : a1_s2.speaks 20261211 law!"435" = false ∧ a1_s2.speaks 20261211 law!"four hundred" = false := by
  refine ⟨?_, ?_⟩ <;> decide +kernel

/-! ## The nation as a whole -/

/-- A House of `house` members is inside the words, for a population `pop` in `states` States.
`pop` is a parameter: the model does not say which count it is (the persons counted for apportionment under
Article I, Section 2 and the 14th Amendment, or the whole population). This tests the total only, not how the
members are shared among the States. If `pop` is less than 30,000 for each State, no House is allowed: here the
floor does not win over the ceiling. The other reading ("but" makes the floor an exception) is `StateAllowed`. -/
def Allowed (pop states house : Nat) : Prop := 30000 * house ≤ pop ∧ states ≤ house

instance (p s h : Nat) : Decidable (Allowed p s h) := inferInstanceAs (Decidable (_ ∧ _))

/-- The ceiling is the population divided by 30,000, rounded down. -/
theorem ceiling (pop house : Nat) : 30000 * house ≤ pop ↔ house ≤ pop / 30000 := by omega

/-- **The bounds.** The House has not fewer members than there are States and not more than the population divided by 30,000. -/
theorem bounds (pop states house : Nat) : Allowed pop states house ↔ states ≤ house ∧ house ≤ pop / 30000 := by
  unfold Allowed; omega

/-- Each size between the two bounds is inside the words: the text does not choose one. -/
theorem every_size_between (pop states house : Nat) (h1 : states ≤ house) (h2 : house ≤ pop / 30000) : Allowed pop states house := by
  unfold Allowed; omega

/-- The two rules can be met together only if the population is at least 30,000 for each State. -/
theorem possible_iff (pop states : Nat) : (∃ house, Allowed pop states house) ↔ 30000 * states ≤ pop := by
  constructor
  · rintro ⟨house, h1, h2⟩; omega
  · intro h; exact ⟨states, by unfold Allowed; omega⟩

/-- A larger population never makes an allowed House unlawful. -/
theorem growth_keeps_it (pop pop' states house : Nat) (h : Allowed pop states house) (hp : pop ≤ pop') : Allowed pop' states house := by
  unfold Allowed at *; omega

/-! ## The first numbers -/

/-- The numbers that the text gives, in its order: New Hampshire, Massachusetts, Rhode Island, Connecticut, New York,
New Jersey, Pennsylvania, Delaware, Maryland, Virginia, North Carolina, South Carolina, Georgia. -/
def firstNumbers : List Nat := [3, 8, 1, 5, 6, 4, 8, 1, 6, 10, 5, 5, 3]

def total (l : List Nat) : Nat := l.foldl (· + ·) 0

/-- **Thirteen States and 65 Representatives.** -/
theorem first_house : firstNumbers.length = 13 ∧ total firstNumbers = 65 := by decide

/-- Each State had one or more, and two States had exactly one. -/
theorem first_floor : firstNumbers.all (fun r => decide (1 ≤ r)) = true ∧ (firstNumbers.filter (fun r => r == 1)).length = 2 := by decide

/-- With two Senators for each State: 26 Senators, and 91 electors if each State appoints. In the first election 69
electors voted (`data/history/elections.json`). -/
theorem first_electors : 2 * firstNumbers.length = 26 ∧ total firstNumbers + 2 * firstNumbers.length = 91 := by decide

/-- The first House was inside the ceiling if the population was 1,950,000 or more. -/
theorem first_ceiling (pop : Nat) : Allowed pop 13 65 ↔ 1950000 ≤ pop := by
  unfold Allowed; omega

/-- A majority of the first House was 33, and Virginia, Massachusetts and Pennsylvania had 26 of the 65 together. -/
theorem first_majority : 65 < 2 * 33 ∧ ¬ (65 < 2 * 32) ∧ 10 + 8 + 8 = 26 := by decide

/-! ## Each State -/

/-- The words for one State: `reps` members for a State of population `pop`. One member is always allowed. More than
one is allowed up to one for every thirty thousand. `pop` is a parameter, as in `Allowed`. -/
def StateAllowed (pop reps : Nat) : Prop := 1 ≤ reps ∧ (reps = 1 ∨ 30000 * reps ≤ pop)

instance (p r : Nat) : Decidable (StateAllowed p r) := inferInstanceAs (Decidable (_ ∧ (_ ∨ _)))

/-- For a State of 30,000 persons or more, the per-State reading allows from one member up to its population divided
by 30,000, rounded down. -/
theorem state_allowed_iff_bounds (pop reps : Nat) (hp : 30000 ≤ pop) :
    StateAllowed pop reps ↔ 1 ≤ reps ∧ reps ≤ pop / 30000 := by
  unfold StateAllowed; omega

/-- The State ceilings (each population divided by 30,000, rounded down) add up to no more than the national ceiling
(the sum of the populations divided by 30,000). This is arithmetic of floors only; `state_total_le_national` is the
statement about the members. -/
theorem sum_state_ceilings_le_national (pops : List Nat) :
    (pops.map (fun pop => pop / 30000)).sum ≤ pops.sum / 30000 := by
  induction pops with
  | nil => simp
  | cons p ps ih => simp only [List.map_cons, List.sum_cons]; omega

/-- **Under the per-State reading the House is no larger than the national ceiling** (DEV-05). Each pair is a State:
its population and its members. If each State has 30,000 persons or more and its members are allowed by
`StateAllowed`, the members of all the States add up to at most the sum of the populations divided by 30,000. The
premise is needed: `StateAllowed` always allows one member, also for a State of fewer than 30,000 persons. -/
theorem state_total_le_national (states : List (Nat × Nat))
    (h : ∀ s ∈ states, 30000 ≤ s.1 ∧ StateAllowed s.1 s.2) :
    (states.map Prod.snd).sum ≤ (states.map Prod.fst).sum / 30000 := by
  induction states with
  | nil => simp
  | cons s ss ih =>
    have hs := h s (List.mem_cons_self ..)
    have hr := ih (fun x hx => h x (List.mem_cons_of_mem _ hx))
    obtain ⟨hp, h1, h2⟩ := hs
    simp only [List.map_cons, List.sum_cons]
    rcases h2 with h2 | h2 <;> omega

/-- Each State can have one Representative, for each population: the floor wins over the ceiling. -/
theorem one_is_always_allowed (pop : Nat) : StateAllowed pop 1 := by
  unfold StateAllowed; omega

/-- A State with fewer than 60,000 persons can have one Representative and not two. -/
theorem small_state (pop reps : Nat) (h : pop < 60000) : StateAllowed pop reps ↔ reps = 1 := by
  unfold StateAllowed; omega

/-- For a State the most is the population divided by 30,000, or one. -/
theorem state_most (pop reps : Nat) (h : StateAllowed pop reps) : reps ≤ pop / 30000 ∨ reps = 1 := by
  unfold StateAllowed at h; omega

end Vidhan.US.Apportionment
