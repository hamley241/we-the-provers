import USC.Model.Elections
/-!
# Case: 269 to 269

There are 538 electors: 435 for the Representatives, 100 for the Senators, 3 for
the District. The number is even, so two persons can have 269 each. Then no
person has "a majority of the whole number of Electors appointed", and the
House chooses.

In the House each State has one vote, and 26 are necessary. The District has
electors and no vote in the House. The 50 States can divide 25 to 25, and a
State whose members divide equally gives no vote. So the House can be without a
choice too. Then the 20th Amendment says who acts.

It has not happened with 538. The House chose in 1801 and in 1825, and the
record of each is in `USC/Model/Elections.lean`. The theorems say what the
words give for each count; they do not say that a result is likely.
-/
namespace Vidhan.US.Cases.ElectorsTie

cite district_electors : am23 at 19610329 says "they shall be considered, for the purposes of the election of President and Vice President, to be electors appointed by a State"
cite one_vote_each : am12 at 19610329 says "the votes shall be taken by states, the representation from each state having one vote"
cite acts_until_qualified : am20 at 19610329 says "then the Vice President elect shall act as President until a President shall have qualified"

/-- **A tie is possible**: 269 and 269 are all 538 electors, and 269 is not a majority. 270 is the least majority. -/
theorem tie : electors 435 100 3 = 538 ∧ 269 + 269 = 538 ∧ ¬ majority 269 538 ∧ majority 270 538 := by
  unfold majority electors; omega

/-- The program of the 12th Amendment gives the choice to the House. -/
theorem tie_goes_to_the_house : Elections.count12 [269, 269] 538 = Elections.Outcome.house := by decide +kernel

/-- From 1964, when the District first appointed electors, the number has been even. With the 537 electors of 1960 two
persons could not tie with all the votes. -/
theorem even_since_1964 : 538 % 2 = 0 ∧ 537 % 2 = 1 ∧ ¬ (∃ a, a + a = 537) := by
  refine ⟨by decide, by decide, ?_⟩
  rintro ⟨a, h⟩; omega

/-- A tie is not the only way to the House: one elector who votes for a third person is enough at 269 to 268. -/
theorem one_elector : Elections.count12 [269, 268, 1] 538 = Elections.Outcome.house ∧ 269 + 268 + 1 = 538 := by decide +kernel

/-- The words are "Electors appointed", not electors who vote. In 2000 one elector gave a blank ballot: 538 appointed and
537 votes. With 269 votes a person would have had a majority of the 537 and no majority of the 538. -/
theorem appointed_not_voting : majority 269 537 ∧ ¬ majority 269 538 ∧ Elections.count12 [269, 268] 538 = Elections.Outcome.house := by
  refine ⟨?_, ?_, by decide +kernel⟩ <;> unfold majority <;> omega

/-- **In the House**: 26 of 50 States. The 3 electors of the District have no part in this vote. -/
theorem twenty_six : (∀ present v, Elections.houseChooses 50 present v → 26 ≤ v) ∧ Elections.houseChooses 50 50 26 := by
  refine ⟨?_, by decide⟩
  intro present v h
  unfold Elections.houseChooses at h; omega

/-- **The House can tie too**: 25 States to 25. Or 25 to 24, if the members of one State divide equally. -/
theorem house_tie : 25 + 25 = 50 ∧ ¬ Elections.houseChooses 50 50 25 ∧ 25 + 24 + 1 = 50 ∧ ¬ Elections.houseChooses 50 50 24 := by decide

/-- For each division of the 50 States between two persons, a choice needs a margin of two States or more. -/
theorem margin_of_two (x y : Nat) (h : x + y ≤ 50) (hx : Elections.houseChooses 50 50 x) : y + 2 ≤ x := by
  unfold Elections.houseChooses at hx; omega

/-- **Then**: with no President chosen, the Vice President elect acts if the Senate has chosen one. In the Senate 51 of
100 are necessary, and 50 to 50 is not a choice. -/
theorem then_the_vice_president_elect : Elections.atNoon false true = Elections.AtNoon.vicePresidentElectActs
    ∧ Elections.senateChooses 100 100 51 ∧ ¬ Elections.senateChooses 100 100 50 := by
  refine ⟨rfl, by decide, by decide⟩

/-- And with neither chosen, the Constitution names no person: a law of Congress decides who acts. -/
theorem then_a_law : Elections.atNoon false false = Elections.AtNoon.asCongressProvides := rfl

/-- The numbers of the three stages: 270 electors, or 26 States, or (for the Vice President) 51 Senators. -/
theorem three_numbers : majority 270 538 ∧ majority 26 50 ∧ majority 51 100 ∧ ¬ majority 269 538 ∧ ¬ majority 25 50 ∧ ¬ majority 50 100 := by
  unfold majority; omega

end Vidhan.US.Cases.ElectorsTie
