import USC.Model.Ribbon
import USC.Text
/-!
# Time limits that the text sets for itself

Some words of the Constitution carry their own end date or their own start
date. The text is not changed when such a date passes, so the words stay in the
print after they have no more work to do.

Each theorem of the first part gives the days on which the words are in the
operative text, for every day `d` (a number yyyymmdd). `lit [p] d` is true from
day `p`. `lit [p, q] d` is true from day `p` to the day before `q`. `lit [] d` is
never true. The pattern is that of `Leanvidhan/Model/Sunsets.lean`; the helper
`Article.follows_sound` is in `USC/Model/Ribbon.lean`.

The second part is the arithmetic of the limits.

Days are the days of ratification in `data/provisions.json`. The model does not
say that a limit was good or bad.
-/

namespace Vidhan.US.Sunsets

variable {d : Nat}

/-! ## The year 1808 -/

/-- Congress could not stop the migration or importation of persons before 1808. The words are still in Article I,
Section 9; they have had no effect since 1 January 1808. -/
theorem importation_1808_still_printed :
    a1_s9.speaks d law!"shall not be prohibited by the Congress prior to the Year one thousand eight hundred and eight" = lit [17880621] d :=
  Article.follows_sound (s := 0) (P := fun t => hears t law!"shall not be prohibited by the Congress prior to the Year one thousand eight hundred and eight") (by decide +kernel) (Nat.zero_le d)

/-- The first proviso of Article V protected two clauses against amendment before 1808. It is still printed too. -/
theorem proviso_1808_still_printed :
    a5.speaks d law!"no Amendment which may be made prior to the Year One thousand eight hundred and eight" = lit [17880621] d :=
  Article.follows_sound (s := 0) (P := fun t => hears t law!"no Amendment which may be made prior to the Year One thousand eight hundred and eight") (by decide +kernel) (Nat.zero_le d)

/-- The limit as a rule: in year `y`, the words stop Congress (and stop an amendment of the two clauses).
The input is a year, not a day. For the proviso, the model does not say if an amendment is "made" on the day that
Congress proposes it or on the day of the last ratification needed; an amendment proposed before 1808 and ratified
from 1808 is the case in which the two readings differ. -/
def before1808 (y : Nat) : Prop := y < 1808

instance (y : Nat) : Decidable (before1808 y) := inferInstanceAs (Decidable (_ < _))

/-- The limit was in effect for the years 1788 to 1807, and not from 1808. -/
theorem limit_1808 (y : Nat) : before1808 y ↔ y ≤ 1807 := by unfold before1808; omega

/-- From ratification (1788) the limit had twenty years to run. -/
theorem twenty_years : before1808 1788 ∧ before1808 1807 ∧ ¬ before1808 1808 ∧ 1808 - 1788 = 20 := by decide

/-! ## Seven years to ratify

Four amendments say in their own text that they are "inoperative" unless
ratified "within seven years". The 18th was the first. -/

/-- The 18th Amendment carried its limit from 16 January 1919 until its repeal on 5 December 1933. -/
theorem seven_years_18 :
    am18.speaks d law!"within seven years from the date of the submission hereof to the States by the Congress" = lit [19190116, 19331205] d :=
  Article.follows_sound (s := 0) (P := fun t => hears t law!"within seven years from the date of the submission hereof to the States by the Congress") (by decide +kernel) (Nat.zero_le d)

theorem seven_years_20 : am20.speaks d law!"within seven years from the date of its submission" = lit [19330123] d :=
  Article.follows_sound (s := 0) (P := fun t => hears t law!"within seven years from the date of its submission") (by decide +kernel) (Nat.zero_le d)

theorem seven_years_21 :
    am21.speaks d law!"within seven years from the date of the submission hereof to the States by the Congress" = lit [19331205] d :=
  Article.follows_sound (s := 0) (P := fun t => hears t law!"within seven years from the date of the submission hereof to the States by the Congress") (by decide +kernel) (Nat.zero_le d)

theorem seven_years_22 :
    am22.speaks d law!"several States within seven years from the date of its submission to the States by the Congress" = lit [19510227] d :=
  Article.follows_sound (s := 0) (P := fun t => hears t law!"several States within seven years from the date of its submission to the States by the Congress") (by decide +kernel) (Nat.zero_le d)

/-- The 27th Amendment has never had such words: not on any day. -/
theorem no_limit_27 : am27.speaks d law!"within seven years" = lit [] d :=
  Article.follows_sound (s := 0) (P := fun t => hears t law!"within seven years") (by decide +kernel) (Nat.zero_le d)

/-- A ribbon with no ends is never on. -/
theorem lit_none : lit [] d = false := rfl

/-- Seven years after day `p` (a number yyyymmdd): the same day of the year, seven years later.
Adding 70000 adds 7 to the year digits. This is the same day seven years later for each valid day `p` except
29 February. For 29 February the result is a number that is not a day (seven years later is not a leap year). It is
between 28 February and 1 March, so for a valid day `done`, `inTime` accepts 28 February and refuses 1 March: the
model takes 28 February as the last day. This is a choice of reading; the other reading takes 1 March as the last
day. For a number that is not a day, the result has no calendar meaning. -/
def sevenYearsAfter (p : Day) : Day := p + 70000

/-- `done` is inside the limit of an amendment that Congress submitted on day `proposed`.
"within seven years" includes the last day (`≤`); the other reading ends the day before. The model reads "the date
of the submission" as the day on which Congress proposed the amendment (the days in `all_four_in_time`); the other
reading is the later day on which it was sent to the States. `done` is the day of the last ratification needed. -/
def inTime (proposed done : Day) : Prop := done ≤ sevenYearsAfter proposed

instance (p q : Day) : Decidable (inTime p q) := inferInstanceAs (Decidable (_ ≤ _))

/-- Each of the four was ratified inside its own limit. Dates: `data/history/ratifications.json`. -/
theorem all_four_in_time :
    inTime 19171218 19190116 ∧ inTime 19320302 19330123 ∧ inTime 19330220 19331205 ∧ inTime 19470321 19510227 := by decide

/-- The 22nd Amendment: the day number of the ratification less the day number of the submission is 39906. That is less
than 70000, the seven years of `sevenYearsAfter`. -/
theorem nearest_22 : 19510227 - 19470321 = 39906 ∧ 39906 < 70000 := by decide

/-! ## The 20th Amendment: a start date in the text

Section 5 gives Sections 1 and 2 a later start than the ratification. -/

cite effective_date : am20 at 19330123 says "Sections 1 and 2 shall take effect on the 15th day of October following the ratification of this article."
cite new_meeting_day : am20 at 19330123 says "such meeting shall begin at noon on the 3d day of January"
cite old_meeting_day : a1_s4 at 19330122 says "such Meeting shall be on the first Monday in December"

theorem effective_date_still_printed :
    am20.speaks d law!"Sections 1 and 2 shall take effect on the 15th day of October following the ratification of this article." = lit [19330123] d :=
  Article.follows_sound (s := 0) (P := fun t => hears t law!"Sections 1 and 2 shall take effect on the 15th day of October following the ratification of this article.") (by decide +kernel) (Nat.zero_le d)

/-- The 15th day of October that follows day `r` (yyyymmdd).
"the ratification" is the day of the last ratification needed (19330123), not the day on which it was proclaimed.
`october_is_after` and `october_within_a_year` hold for each number `r`; as calendar facts they mean something only
for a valid day `r`. -/
def octoberAfter (r : Day) : Day := if r % 10000 < 1015 then r / 10000 * 10000 + 1015 else (r / 10000 + 1) * 10000 + 1015

/-- Ratified on 23 January 1933, so Sections 1 and 2 took effect on 15 October 1933. -/
theorem sections_1_2_start : octoberAfter 19330123 = 19331015 := by decide

/-- The start is always later than the ratification. -/
theorem october_is_after (r : Nat) : r < octoberAfter r := by
  unfold octoberAfter Day
  split <;> omega

/-- And it is not more than one year later (a ratification on 15 October waits a full year). -/
theorem october_within_a_year (r : Nat) : octoberAfter r ≤ r + 10000 := by
  unfold octoberAfter Day
  split <;> omega

/-- The days from ratification to the start in 1933: the rest of January, then February to September, then 15 days. -/
theorem days_to_wait : (31 - 23) + 28 + 31 + 30 + 31 + 30 + 31 + 31 + 30 + 15 = 265 := by decide

/-! ## The 22nd Amendment: an exemption for one person

The text exempts the person who was President when Congress proposed the
article. It gives a description, not a name. -/

cite exemption : am22 at 19510227 says "But this Article shall not apply to any person holding the office of President when this Article was proposed by the Congress"
cite remainder_of_term : am22 at 19510227 says "during the term within which this Article becomes operative from holding the office of President or acting as President during the remainder of such term"

/-- The exemption is still printed. The one person that it described left office in 1953. -/
theorem exemption_still_printed :
    am22.speaks d law!"this Article shall not apply to any person holding the office of President when this Article was proposed by the Congress" = lit [19510227] d :=
  Article.follows_sound (s := 0) (P := fun t => hears t law!"this Article shall not apply to any person holding the office of President when this Article was proposed by the Congress") (by decide +kernel) (Nat.zero_le d)

/-- Three inequalities of dates: 12 April 1945 is not after 21 March 1947 (proposed), which is not after 27 February 1951
(operative), which is before 20 January 1953. The statement has only these numbers. `tools/cases.py` checks that the
first and the last are the days on which one person took and left office in `data/history/presidents.json`. The model
of the person is below: `Tenure`, `exempt`, `remainderApplies`, and `truman_exempt`. -/
theorem one_person_both_clauses : 19450412 ≤ 19470321 ∧ 19470321 ≤ 19510227 ∧ 19510227 < 19530120 := by decide

/-- A time in the office of President: the first day in office, and the first day out of office. -/
structure Tenure where
  start : Day
  finish : Day

/-- The tenure holds the office on day `d`.
Whole days: the first day counts and the day of `finish` does not. On a day on which the office passes at noon, the
model gives the day to the new person only. -/
def holds (t : Tenure) (d : Day) : Prop := t.start ≤ d ∧ d < t.finish

instance (t : Tenure) (d : Day) : Decidable (holds t d) := inferInstanceAs (Decidable (_ ∧ _))

/-- The day on which Congress proposed the 22nd Amendment, and the day on which it became operative. -/
def proposed22 : Day := 19470321
def operative22 : Day := 19510227

/-- The citation `exemption`: the person held the office when the article was proposed.
A person acting as President is not "holding the office of President" in this model. `proposed22` is the day of the
proposal in `data/history/ratifications.json` (19470321), not the later day on which it was sent to the States. -/
def exempt (t : Tenure) : Prop := holds t proposed22

/-- The citation `remainder_of_term`: the exempt person also held the office when the article became operative.
This is narrower than the words. The words cover "any person who may be holding the office of President, or acting
as President, during the term within which this Article becomes operative", that is, at any time in that term, and
not only the exempt person. The model needs the exempt person and the one day `operative22`. For Truman the two
readings agree. -/
def remainderApplies (t : Tenure) : Prop := exempt t ∧ holds t operative22

instance (t : Tenure) : Decidable (exempt t) := inferInstanceAs (Decidable (holds _ _))
instance (t : Tenure) : Decidable (remainderApplies t) := inferInstanceAs (Decidable (_ ∧ _))

/-- **One person at most.** Two tenures that do not overlap are not both exempt. -/
theorem exempt_unique (t u : Tenure) (h : t.finish ≤ u.start) : ¬ (exempt t ∧ exempt u) := by
  unfold exempt holds Day at *; omega

/-- A tenure that holds on `proposed22` and on a later day `d` holds on every day between them. -/
theorem exempt_of_holds_both (t : Tenure) (d e : Day) (h1 : exempt t) (h2 : holds t d)
    (he : proposed22 ≤ e ∧ e ≤ d) : holds t e := by
  unfold exempt holds Day at *; omega

/-- The remainder clause needs a tenure that began not later than the proposal and ended after the day operative. -/
theorem remainder_needs_both_dates (t : Tenure) :
    remainderApplies t ↔ t.start ≤ proposed22 ∧ operative22 < t.finish := by
  unfold remainderApplies exempt holds proposed22 operative22 Day; omega

/-- Harry S. Truman: took office 1945-04-12, left office 1953-01-20 (`data/history/presidents.json`). -/
def truman : Tenure := ⟨19450412, 19530120⟩

/-- The one person: Truman held the office on both days, so both clauses applied to him. -/
theorem truman_exempt : remainderApplies truman := by decide

/-! ## The 12th Amendment: a date that the 20th replaced -/

/-- "The fourth day of March" was the limit for the House to choose a President, from 1804 until the 20th Amendment. -/
theorem fourth_of_march : am12.speaks d law!"before the fourth day of March next following" = lit [18040615, 19330123] d :=
  Article.follows_sound (s := 0) (P := fun t => hears t law!"before the fourth day of March next following") (by decide +kernel) (Nat.zero_le d)

end Vidhan.US.Sunsets
