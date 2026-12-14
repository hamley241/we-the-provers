import USC.Model.Elections
import USC.Model.Presentment
import USC.Model.Sunsets

/-!
# Boundaries that only the oracle held

The mutation test of the model (`tools/model_mutation.py`, `reports/model-mutation.md`) changed each comparison, each
connective and each number in each definition. Thirteen changes broke no theorem: only the oracle, which compares the
Lean model with our own Python copy, saw them. One more (`inTime`) was seen by nothing. Each example here states the rule at its exact boundary, from the
words, so that the build fails on such a change.
-/

open Vidhan.US.Elections Vidhan.US.Presentment Vidhan.US.Sunsets

-- Article II, Section 1, before the 12th Amendment: "a Majority of the whole Number of Electors appointed".
-- 138 Electors (as in 1800): 69 votes is one half, not a majority; 70 is a majority.
example : countOld [69, 69] 138 = .house := by decide
example : countOld [70, 69] 138 = .elected 0 := by decide
example : countOld [70, 70] 138 = .houseTie := by decide

-- 12th Amendment, the Senate's choice: "a quorum for the purpose shall consist of two-thirds of the whole number of
-- Senators". Exactly two thirds present is a quorum.
example : senateChooses 3 2 2 := by decide
example : ¬ senateChooses 3 1 2 := by decide

-- Article I, Section 7: a bill signed on the last day of the ten (Sundays excepted) is signed in time; a day later is
-- not.
example : [Weekday.sunday, .monday, .tuesday, .wednesday, .thursday, .friday, .saturday].all (fun w => signaturePath w (.signed (tenDayDeadline w))) = true := by decide
example : [Weekday.sunday, .monday, .tuesday, .wednesday, .thursday, .friday, .saturday].all (fun w => !signaturePath w (.signed (tenDayDeadline w + 1))) = true := by decide

-- Article I, Section 7, clause 3: an order, resolution or vote "on a question of Adjournment" is not presented, so
-- it clears without approval or a second vote.
example : otherMeasureClearsArticleI7 .resolution true true false false .house
    ⟨⟨.house, 0, 1, false, false⟩, ⟨.senate, 0, 1, false, false⟩, false, false⟩ = true := by decide

-- 20th Amendment, Section 5: "the 15th day of October following the ratification". Ratified 1933-01-23, so
-- sections 1 and 2 took effect on 1933-10-15. "Following" is strict: a ratification on October 15 waits a year.
example : octoberAfter 19330123 = 19331015 := by decide
example : octoberAfter 19331014 = 19331015 := by decide
example : octoberAfter 19331015 = 19341015 := by decide

-- 22nd Amendment: Congress proposed it on 1947-03-21, and it became operative on 1951-02-27 (the 36th
-- ratification). A tenure covers its first day and not the day of `finish` (DEV-07).
example : exempt ⟨19470321, 19470322⟩ := by simp only [exempt, holds, proposed22]; decide
example : ¬ exempt ⟨19470322, 19480101⟩ := by simp only [exempt, holds, proposed22]; decide
example : ¬ exempt ⟨19450412, 19470321⟩ := by simp only [exempt, holds, proposed22]; decide
example : remainderApplies ⟨19450412, 19510228⟩ := by
  simp only [remainderApplies, exempt, holds, proposed22, operative22]; decide
example : ¬ remainderApplies ⟨19450412, 19510227⟩ := by
  simp only [remainderApplies, exempt, holds, proposed22, operative22]; decide

-- Harry S. Truman became President on 1945-04-12, when Franklin D. Roosevelt died, and left office on 1953-01-20,
-- when Dwight D. Eisenhower was inaugurated (`data/history/presidents.json`).
example : truman = ⟨19450412, 19530120⟩ := rfl

-- Article V time limits ("within seven years from the date of its submission"): the model includes the last day
-- (the reading of `inTime`). The 22nd Amendment was proposed on 1947-03-21; a last ratification on 1954-03-21 is in
-- time, and on 1954-03-22 it is not. Found by the mutation test: with `<` in place of `≤` no theorem and no oracle row
-- failed (`reports/model-mutation.md`).
example : inTime 19470321 19540321 := by simp only [inTime, sevenYearsAfter]; decide
example : ¬ inTime 19470321 19540322 := by simp only [inTime, sevenYearsAfter]; decide
