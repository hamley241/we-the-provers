import USC.Model.Apportionment
/-!
# Case: one for every thirty thousand

Article I, Section 2 says that the number of Representatives "shall not exceed
one for every thirty Thousand". The words set a ceiling. They do not set a
ratio.

The population here is the apportionment population of the 2020 census: the
resident population of the 50 States, plus the overseas military and federal
civilian employees and their dependents living with them, 331,108,434 (U.S. Census Bureau, 2020 Census, Table 1,
"Apportionment Population and Number of Representatives by State",
https://www2.census.gov/programs-surveys/decennial/2020/data/apportionment/apportionment-2020-table01.pdf).
It is not the resident population of the United States (331,449,281), which
includes the District of Columbia.

There are two readings of the ceiling (`data/deviations.json`, DEV-05):
- national (`Apportionment.Allowed`): the whole House against the whole
  population. Under it the words allow each size from 50 (one for each State)
  to 11,036.
- per State (`Apportionment.StateAllowed`): each State's members against its own
  population. Washington's veto of 1792, as recounted in *Department of Commerce
  v. Montana*, 503 U.S. 442 (1992), supports this reading. Under it the largest
  House is the sum of the State ceilings; `per_state_at_most` proves that the
  members are at most 11,036 when each State has 30,000 persons or more (true in
  2020: the smallest, Wyoming, had 577,719). This file does not have the 50 State counts, so it does
  not give the exact per-State maximum.

If the words were a requirement of one Representative for every thirty
thousand persons, the House would have about 11,036 members (national
calculation). The House has 435 members: one for about every 761,000 persons.
The number 435 is from a statute and is not in the Constitution.

The theorems give the arithmetic of the words. They do not say what size the
House ought to have.
-/
namespace Vidhan.US.Cases.ThirtyThousand

cite shall_not_exceed : a1_s2 at 20261211 says "The Number of Representatives shall not exceed one for every thirty Thousand"
cite at_least_one : a1_s2 at 20261211 says "but each State shall have at Least one Representative"

/-- The apportionment population of the 2020 census (the 50 States and the overseas federal employees). -/
def population2020 : Nat := 331108434

/-- **As a requirement (national calculation) the words would give a House of 11,036.** -/
theorem eleven_thousand : population2020 / 30000 = 11036 ∧ 11000 < population2020 / 30000 := by decide +kernel

/-- **Under the national reading (DEV-05) the ceiling allows each size from 50 to 11,036.** -/
theorem what_the_words_allow (house : Nat) : Apportionment.Allowed population2020 50 house ↔ 50 ≤ house ∧ house ≤ 11036 := by
  unfold Apportionment.Allowed population2020; omega

/-- Under the national reading, 435 is inside the words. So is 50, and so is 11,036. 11,037 is not, and 49 is not. -/
theorem sizes : Apportionment.Allowed population2020 50 435 ∧ Apportionment.Allowed population2020 50 50
    ∧ Apportionment.Allowed population2020 50 11036 ∧ ¬ Apportionment.Allowed population2020 50 11037
    ∧ ¬ Apportionment.Allowed population2020 50 49 := by decide +kernel

/-- With 435 members there is one Representative for each 761,168 persons (rounded down): more than 25 times thirty thousand. -/
theorem one_for_each : population2020 / 435 = 761168 ∧ 25 * 30000 < population2020 / 435 := by decide +kernel

/-- The national ceiling is 25 times the present size, and then 161 more. -/
theorem how_far : 11036 = 25 * 435 + 161 := by decide

/-- **Under the per-State reading the House is also at most 11,036.** Each pair is a State: its population and its
members. If the populations add up to the 2020 apportionment population, each State has 30,000 persons or more (in
2020 the smallest, Wyoming, had 577,719), and each State's members are allowed by `StateAllowed`, then the House has
at most 11,036 members. -/
theorem per_state_at_most (states : List (Nat × Nat)) (hsum : (states.map Prod.fst).sum = population2020)
    (h : ∀ s ∈ states, 30000 ≤ s.1 ∧ Apportionment.StateAllowed s.1 s.2) :
    (states.map Prod.snd).sum ≤ 11036 := by
  have := Apportionment.state_total_le_national states h
  rw [hsum] at this; exact Nat.le_trans this (by decide +kernel)

/-- The word in the text is "exceed". The text does not say "one for every thirty Thousand" as a rule by itself: the
words "shall be one for every" and "at least one for every" are not there. -/
theorem the_word_is_exceed : a1_s2.speaks 20261211 law!"shall not exceed one for every thirty Thousand" = true
    ∧ a1_s2.speaks 20261211 law!"shall be one for every" = false ∧ a1_s2.speaks 20261211 law!"at least one for every" = false := by
  refine ⟨?_, ?_, ?_⟩ <;> decide +kernel

/-- In 1788 the same words allowed the first House of 65 only for a population of 1,950,000 or more. -/
theorem first_house_needed : Apportionment.Allowed 1950000 13 65 ∧ ¬ Apportionment.Allowed 1949999 13 65 := by decide

end Vidhan.US.Cases.ThirtyThousand
