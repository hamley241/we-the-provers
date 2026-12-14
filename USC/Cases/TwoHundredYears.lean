import USC.Model
import USC.Model.Sunsets
/-!
# Case: two hundred and two years

Congress proposed the 27th Amendment on 25 September 1789, with the articles
that became the Bill of Rights. Six States ratified it by 1791. The 38th State
ratified it on 7 May 1992.

Nothing in its text sets a time limit. Four other amendments say in their own
words that they are "inoperative" unless ratified "within seven years". The
27th Amendment has no such words, and Article V has no words about time for
ratification at all.

Dates: `data/history/ratifications.json`. The theorems say which words are in
the text. They do not say whether a ratification after 202 years ought to count.
-/
namespace Vidhan.US.Cases.TwoHundredYears

cite the_whole_amendment : am27 at 19920507 says "No law, varying the compensation for the services of the Senators and Representatives, shall take effect, until an election of Representatives shall have intervened."
cite limit_18 : am18 at 19190116 says "This article shall be inoperative unless it shall have been ratified as an amendment to the Constitution by the legislatures of the several States, as provided in the Constitution, within seven years from the date of the submission hereof to the States by the Congress."
cite limit_20 : am20 at 19330123 says "This article shall be inoperative unless it shall have been ratified as an amendment to the Constitution by the legislatures of three-fourths of the several States within seven years from the date of its submission."
cite limit_21 : am21 at 19331205 says "This article shall be inoperative unless it shall have been ratified as an amendment to the Constitution by conventions in the several States, as provided in the Constitution, within seven years from the date of the submission hereof to the States by the Congress."
cite limit_22 : am22 at 19510227 says "This article shall be inoperative unless it shall have been ratified as an amendment to the Constitution by the legislatures of three-fourths of the several States within seven years from the date of its submission to the States by the Congress."
cite article_v_ratified : a5 at 17880621 says "when ratified by the Legislatures of three fourths of the several States, or by Conventions in three fourths thereof"

/-- **The words "within seven years" are in the 18th, 20th, 21st and 22nd Amendments, and not in the 27th.** -/
theorem seven_years_present_and_absent :
    am18.speaks 19190116 law!"within seven years" = true ∧ am20.speaks 19330123 law!"within seven years" = true
    ∧ am21.speaks 19331205 law!"within seven years" = true ∧ am22.speaks 19510227 law!"within seven years" = true
    ∧ am27.speaks 19920507 law!"within seven years" = false := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> decide +kernel

/-- The 27th Amendment has no word of time at all: not "year", "month" or "day", and not "inoperative". -/
theorem no_clock_in_27 : [law!"year", law!"month", law!"day", law!"inoperative", law!"within"].all (fun w => !am27.speaks 19920507 w) = true := by
  decide +kernel

/-- Article V has no time limit for ratification. Its one mention of a year is the proviso about 1808. -/
theorem no_clock_in_article_v : [law!"within", law!"years", law!"inoperative"].all (fun w => !a5.speaks 19920507 w) = true
    ∧ a5.speaks 19920507 law!"prior to the Year One thousand eight hundred and eight" = true := by
  refine ⟨?_, ?_⟩ <;> decide +kernel

/-- Of the amendments in force today, only the 20th, 21st and 22nd have the words. (The 18th had them; it is repealed.) -/
theorem only_three_today :
    ([am1, am2, am3, am4, am5, am6, am7, am8, am9, am10, am11, am12, am13, am14, am15, am16, am17, am18, am19, am20, am21, am22, am23,
      am24, am25, am26, am27].filter (fun a => a.speaks 20261211 law!"within seven years")).map (·.id)
      = ["Amendment XX", "Amendment XXI", "Amendment XXII"] := by decide +kernel

/-- Proposed on 25 September 1789 and completed on 7 May 1992: 202 full years. -/
theorem two_hundred_and_two : (19920507 - 17890925) / 10000 = 202 := by decide

/-- With the limit of the four other amendments, the last day would have been 25 September 1796. -/
theorem would_have_failed : ¬ Sunsets.inTime 17890925 19920507 ∧ Sunsets.sevenYearsAfter 17890925 = 17960925 := by decide

/-- The amendment was not in the operative text on the day before, and it was on the day. -/
theorem in_force_from : am27.on 19920506 = none ∧ am27.speaks 19920507 law!"until an election of Representatives shall have intervened" = true := by
  refine ⟨?_, ?_⟩ <;> decide +kernel

/-- The count on the official day: 38 of 50 is three fourths, and 37 is not. -/
theorem thirty_eight : threeFourths 38 50 ∧ ¬ threeFourths 37 50 := by
  unfold threeFourths; omega

/-- In 1789 there were 11 States and 9 were necessary; when Vermont came in (1791) there were 14 and 11 were
necessary. Six had ratified. Each new State made the number larger: 38 at the end. -/
theorem the_bar_moved : threeFourths 9 11 ∧ ¬ threeFourths 8 11 ∧ threeFourths 11 14 ∧ ¬ threeFourths 10 14 ∧ ¬ threeFourths 6 14 := by
  unfold threeFourths; omega

end Vidhan.US.Cases.TwoHundredYears
