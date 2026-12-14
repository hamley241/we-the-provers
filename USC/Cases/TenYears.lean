import USC.Model
/-!
# Case: ten years, and the word "elected"

The 22nd Amendment limits how many times a person can be *elected* President.
It counts time as President in a term of some other person in two forms: time
that the person "held the office of President", and time that the person "acted
as President". More than two years of such time, in the two forms together,
leaves one election.

`USC/Model.lean` has the result for one number `served`: not more than ten
years, and exactly ten years is possible. This case adds the wording about an
Acting President, the numbers of the two persons who succeeded to the office
after 1951, and a fact about the words: the limit is on election. The amendment
does not use the words "eligible" or "serve".

Whether a person who was elected two times can come to the office in a way
other than election is a question that writers answer differently. The theorems
here show only which words are in the text.
-/
namespace Vidhan.US.Cases.TenYears

cite held_or_acted : am22 at 19510227 says "no person who has held the office of President, or acted as President, for more than two years of a term to which some other person was elected President shall be elected to the office of the President more than once"
cite elected_twice : am22 at 19510227 says "No person shall be elected to the office of the President more than twice"
cite acting_president : am25 at 19670210 says "such powers and duties shall be discharged by the Vice President as Acting President"
cite ineligible_vice_president : am12 at 18040615 says "no person constitutionally ineligible to the office of President shall be eligible to that of Vice-President of the United States"

/-- Time in a term of some other person: as President, and as Acting President. The text counts the two together. -/
def served (held acted : Nat) : Nat := held + acted

/-- **Time as Acting President counts.** A person who held the office for one year and acted for a year and a day has
one election, not two. Each of the two times alone leaves two. -/
theorem acting_counts : maxElections (served 365 366) 365 = 1 ∧ maxElections (served 365 0) 365 = 2 ∧ maxElections (served 0 366) 365 = 2 := by decide

/-- Exactly two years is not "more than two years": two elections stay. One day more, and one stays. -/
theorem two_years_exactly (year : Nat) : maxElections (2 * year) year = 2 ∧ maxElections (2 * year + 1) year = 1 := by
  unfold maxElections
  constructor <;> split <;> omega

/-- **Ten years is the most**, for each division of the time between the two forms. -/
theorem ten_years_is_the_most (held acted year : Nat) (h : served held acted ≤ 4 * year) : tenure (served held acted) year ≤ 10 * year :=
  tenure_le_ten_years (served held acted) year h

/-- The most is reached only with exactly two years of the other person's term. With one day more, the most is six
years and one day. -/
theorem one_day_more_costs_four_years (year : Nat) : tenure (2 * year + 1) year = 6 * year + 1 := by
  unfold tenure maxElections
  split <;> omega

/-- The two successions after 1951 (`data/history/presidents.json`). Johnson was President for 425 days of the term to
which Kennedy was elected: two elections were open. Ford was President for 895 days of the term to which Nixon was
elected: one election was open. A year is 365 or 366 days; the result is the same for each. -/
theorem johnson_and_ford : maxElections 425 365 = 2 ∧ maxElections 425 366 = 2 ∧ maxElections 895 365 = 1 ∧ maxElections 895 366 = 1 := by decide

/-- **The limit is on election.** The amendment says "shall be elected". It does not say "eligible", "serve" or "term
of office". The 12th Amendment closes the office of Vice President to a person "ineligible to the office of President". -/
theorem the_word_is_elected : am22.speaks 19510227 law!"shall be elected to the office of the President" = true
    ∧ am22.speaks 19510227 law!"eligible" = false ∧ am22.speaks 19510227 law!"serve" = false
    ∧ am12.speaks 19510227 law!"constitutionally ineligible to the office of President" = true := by
  refine ⟨?_, ?_, ?_, ?_⟩ <;> decide +kernel

/-- Before 27 February 1951 the text had no limit: the amendment was not in force. Four elections of one person
(1932 to 1944) were inside the text of that time. -/
theorem no_limit_before_1951 : am22.on 19510226 = none := by decide +kernel

end Vidhan.US.Cases.TenYears
