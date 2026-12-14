import USC.Model
/-!
# Case: one State short

Article V counts "three fourths of the several States". The number of States is
not fixed, so the number that is necessary moves when a State is admitted. And
Article V has no words about a State that votes to take back its ratification.

Three records show the arithmetic.

* 1789 to 1792, the first of the twelve articles that Congress proposed (on the
  number of Representatives). Ten States had ratified when 11 of 14 were
  necessary. Kentucky became a State and ratified: 11, but then 12 of 15 were
  necessary. The article is one short to this day.
* 1810 to 1812, the article on titles of nobility: 12 States ratified. 13 of 17
  were necessary, and 14 of 18 after Louisiana became a State.
* 1868, the 14th Amendment: on 9 July 1868 the count was 28 of 37 with Ohio and
  New Jersey, which had voted to rescind, and 26 without them.

Counts: `data/history/ratifications.json`, where the count for the first record
is marked as not confirmed (the sources give 10 and 11). The theorems are
arithmetic. They do not say whether a rescission is valid.
-/
namespace Vidhan.US.Cases.OneShort

cite three_fourths : a5 at 17880621 says "when ratified by the Legislatures of three fourths of the several States"
cite new_states : a4_s3 at 17880621 says "New States may be admitted by the Congress into this Union"

/-- The least number of States that is three fourths of `n`. -/
def needed (n : Nat) : Nat := (3 * n + 3) / 4

/-- `needed n` is three fourths of `n`, and one less is not. -/
theorem needed_is_least (n : Nat) (h : 0 < n) : threeFourths (needed n) n ∧ ¬ threeFourths (needed n - 1) n := by
  unfold threeFourths needed; omega

/-- The numbers of history: 13, 14, 15, 17, 18, 36, 37, 48 and 50 States. -/
theorem needed_table : [13, 14, 15, 17, 18, 36, 37, 48, 50].map needed = [10, 11, 12, 13, 14, 27, 28, 36, 38] := by decide

/-- **A new State never helps.** A count that is three fourths after a State is admitted was three fourths before. -/
theorem new_state_never_helps (yes n : Nat) (h : threeFourths yes (n + 1)) : threeFourths yes n := by
  unfold threeFourths at *; omega

/-- A new State that ratifies does not always help: 10 of 14 is one short, and 11 of 15 is also one short. -/
theorem kentucky : ¬ threeFourths 10 14 ∧ threeFourths 11 14 ∧ ¬ threeFourths 11 15 ∧ threeFourths 12 15 := by
  unfold threeFourths; omega

/-- With each State from then to now, the article needs 38 of 50 and has 11. -/
theorem still_pending : needed 50 = 38 ∧ ¬ threeFourths 11 50 ∧ 38 - 11 = 27 := by
  unfold threeFourths needed; omega

/-- Titles of nobility: 12 of 17 is one short, and 12 of 18 is two short. -/
theorem titles_of_nobility : ¬ threeFourths 12 17 ∧ threeFourths 13 17 ∧ ¬ threeFourths 12 18 ∧ ¬ threeFourths 13 18 ∧ threeFourths 14 18 := by
  unfold threeFourths; omega

/-- **9 July 1868**: 28 of 37 is three fourths. 27 is not, and 26 is not. The official date counts two States that had
voted to rescind. -/
theorem fourteenth : threeFourths 28 37 ∧ ¬ threeFourths 27 37 ∧ ¬ threeFourths 26 37 ∧ 28 - 2 = 26 := by
  unfold threeFourths; omega

/-- Without the two States, the next two ratifications (Alabama on 13 July, Georgia on 21 July 1868) complete it: twelve days later. -/
theorem twelve_days : threeFourths (26 + 2) 37 ∧ 21 - 9 = 12 := by
  unfold threeFourths; omega

/-- The 15th Amendment, 3 February 1870: 28 of 37 with New York, which had voted to rescind, and 27 without. -/
theorem fifteenth : threeFourths 28 37 ∧ ¬ threeFourths (28 - 1) 37 := by
  unfold threeFourths; omega

/-- The words of Article V do not speak of this: "rescind", "withdraw" and "revoke" are not in it. -/
theorem no_word_on_rescission : [law!"rescind", law!"withdraw", law!"revoke", law!"reconsider"].all (fun w => !a5.speaks 18680709 w) = true := by
  decide +kernel

end Vidhan.US.Cases.OneShort
