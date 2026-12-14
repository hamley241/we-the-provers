import USC.Text
/-!
# The arithmetic of the Constitution

Each definition here is a reading of words in the text. The words are in
`USC.Text` as `cite` theorems, so a definition cannot quote words that are not
in force. The step from the words to the definition is done by a person, and
Lean does not check that step.

Numbers that are not in the Constitution (435 Representatives, 50 States) are
parameters. The theorems give them as examples.

Core Lean only.
-/
namespace Vidhan
namespace US

/-- "two thirds" of `n`: `yes` is not less than 2/3 of `n` (exactly two thirds is enough).
The text does not say two thirds of what number: `n` is a parameter. The examples with 435 Representatives and
100 Senators (`propose_house`, `propose_senate`, and the 290 and 67 of `Succession`) take `n` as the whole
membership, which is the case in which each member votes. The other readings are two thirds of the members present
(a quorum) or of the votes given; under them fewer yes votes can be enough. Practice and court decisions on this
point are not in the model. -/
def twoThirds (yes n : Nat) : Prop := 2 * n ≤ 3 * yes

/-- "three fourths" of `n`: `yes` is not less than 3/4 of `n` (exactly three fourths is enough; the other reading,
more than three fourths, is weak, but the text does not exclude it). For Article V, `n` is the number of States at the
time. The model counts each ratification once: a rescission is not in the model (Article V has no word on it). -/
def threeFourths (yes n : Nat) : Prop := 3 * n ≤ 4 * yes

/-- "a majority" of `n`: more than half (a tie is not a majority). `n` is a parameter, and the examples take it from
the words of each rule: the whole number of Electors appointed (`electors_majority`, with all 538 appointed), all the
States (`house_choice`), the whole number of Senators (`senate_choice`). The other reading, a majority of the votes
given, is used only where a comment says so (`Succession.confirmed`). -/
def majority (yes n : Nat) : Prop := n < 2 * yes

/-! ## Article V (`v_propose`, `v_convention`, `v_ratify`) -/

/-- With 50 States, ratification needs 38. -/
theorem ratify_50 (yes : Nat) : threeFourths yes 50 ↔ 38 ≤ yes := by
  unfold threeFourths; omega

/-- With the 13 original States, ratification needed 10. -/
theorem ratify_13 (yes : Nat) : threeFourths yes 13 ↔ 10 ≤ yes := by
  unfold threeFourths; omega

/-- For all numbers of States: if more than one fourth do not ratify, the amendment fails. -/
theorem blocking (yes n : Nat) (h : yes ≤ n) (hb : n < 4 * (n - yes)) : ¬ threeFourths yes n := by
  unfold threeFourths; omega

/-- Thus 13 of 50 States can stop an amendment, and 12 cannot. -/
theorem thirteen_block : ¬ threeFourths (50 - 13) 50 ∧ threeFourths (50 - 12) 50 := by
  unfold threeFourths; omega

/-- A proposal needs 290 of 435 Representatives. -/
theorem propose_house (yes : Nat) : twoThirds yes 435 ↔ 290 ≤ yes := by
  unfold twoThirds; omega

/-- A proposal needs 67 of 100 Senators. -/
theorem propose_senate (yes : Nat) : twoThirds yes 100 ↔ 67 ≤ yes := by
  unfold twoThirds; omega

/-- 34 of 50 States can call a convention. -/
theorem convention_50 (yes : Nat) : twoThirds yes 50 ↔ 34 ≤ yes := by
  unfold twoThirds; omega

/-- For all two-thirds votes (veto, conviction, treaties): if more than one third vote no, the vote fails. -/
theorem one_third_blocks (yes no n : Nat) (h : yes + no = n) (hb : n < 3 * no) : ¬ twoThirds yes n := by
  unfold twoThirds; omega

/-! ## Electors (`ec_majority_text`, `ec_house_choice`, `ec_house_quorum`, `ec_dc`) -/

/-- One Elector for each Representative and Senator, and the Electors of the District (23rd Amendment).
This is the number of Electors to which the States and the District are entitled. The 12th Amendment counts the
Electors "appointed", which can be fewer; `n` of `Elections.count12` is that number. The limit of the 23rd Amendment on
`district` ("in no event more than the least populous State") is not in the model. -/
def electors (representatives senators district : Nat) : Nat := representatives + senators + district

theorem electors_now : electors 435 100 3 = 538 := by decide

/-- With 538 Electors, a majority is 270. -/
theorem electors_majority (v : Nat) : majority v 538 ↔ 270 ≤ v := by
  unfold majority; omega

/-- A tie of 269 to 269 is possible, and then no person has a majority. -/
theorem electors_tie : 269 + 269 = 538 ∧ ¬ majority 269 538 := by
  unfold majority; omega

/-- For all numbers of Electors: two persons cannot each have a majority. -/
theorem one_winner (a b n : Nat) (h : a + b ≤ n) : ¬ (majority a n ∧ majority b n) := by
  unfold majority; omega

/-- When the House chooses, each State has one vote, and 26 of 50 are necessary. -/
theorem house_choice (v : Nat) : majority v 50 ↔ 26 ≤ v := by
  unfold majority; omega

/-- The House can also tie, 25 to 25. -/
theorem house_tie : 25 + 25 = 50 ∧ ¬ majority 25 50 := by
  unfold majority; omega

/-- The quorum for that vote is members from 34 States. -/
theorem house_quorum (q : Nat) : twoThirds q 50 ↔ 34 ≤ q := by
  unfold twoThirds; omega

/-- The Senate chooses the Vice President with 51 of 100. -/
theorem senate_choice (v : Nat) : majority v 100 ↔ 51 ≤ v := by
  unfold majority; omega

/-! ## The 22nd Amendment (`terms_twice`, `terms_two_years`, `terms_once`)

`year` is the length of a year in any unit. `served` is the time that a person
held the office of President, or acted as President, in a term to which a different person was elected. -/

/-- How many times the person can be elected. "more than two years" is strict: exactly two years served still
gives two elections. Time is in one unit, `year`, and each year has the same length; calendar days are not in the model. -/
def maxElections (served year : Nat) : Nat := if 2 * year < served then 1 else 2

/-- The longest time as President: the time served, and then each election gives 4 years.
The model counts only this path, and takes each elected term as served in full and as exactly 4 years. The 22nd
Amendment limits elections, not service: a path by which a person becomes or acts as President without an election
after two elections (for example as Vice President) is not in the model, and `tenure_le_ten_years` says nothing about
it. The exception for the person who was President when Congress proposed the amendment is also not in the model. -/
def tenure (served year : Nat) : Nat := served + maxElections served year * (4 * year)

/-- On the path that `tenure` counts (time served from another person's term, then terms by election, each served
in full), and when the time served is at most one term, the total is at most 10 years. The model does not say that
no person can be President for more than 10 years: other paths, for example acting as President, are not in it
(see `tenure`). -/
theorem tenure_le_ten_years (served year : Nat) (h : served ≤ 4 * year) : tenure served year ≤ 10 * year := by
  unfold tenure maxElections
  split <;> omega

/-- Exactly 10 years is possible: serve exactly 2 years, then win two elections. -/
theorem ten_years_possible (year : Nat) : tenure (2 * year) year = 10 * year := by
  unfold tenure maxElections
  split <;> omega

/-! ## Minimum ages (`age_representative`, `age_senator`, `age_president`) -/

inductive Office where
  | representative | senator | president
  deriving DecidableEq, Repr

/-- The minimum ages, in whole years. The other qualifications (citizenship, residence) and the time at which the age
is tested (the election or the first day in office) are not in the model. -/
def minAge : Office → Nat
  | .representative => 25
  | .senator => 30
  | .president => 35

/-- A person who is old enough to be President is old enough for each office. -/
theorem president_age_is_enough (o : Office) (age : Nat) (h : minAge .president ≤ age) : minAge o ≤ age := by
  have hp : minAge .president = 35 := rfl
  have hs : minAge .senator = 30 := rfl
  have hr : minAge .representative = 25 := rfl
  cases o <;> omega

end US
end Vidhan
