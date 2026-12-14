import USC.Model
import USC.Model.Elections
import USC.Model.Succession
import USC.Model.Presentment
import USC.Model.Sunsets

/-!
# Historical replay

Real events, run through the model. Each example gives the inputs as the record gives them and the result that
happened. If the model and history disagree, the build fails. The numbers were checked against the sources named
(`reports/history-replay.md` lists each source and each correction).

The replay checks the model's arithmetic and its reading against events. Where the model takes a fact as an input
(for example whether an adjournment prevented a return), the input is the fact as the record or the Court found it;
the replay then checks only what the model does with it.
-/

open Vidhan.US Vidhan.US.Elections Vidhan.US.Succession Vidhan.US.Presentment Vidhan.US.Sunsets

/-! ## Elections of the President and the Vice President -/

-- 1800 (Article II, before the 12th Amendment). 138 Electors; Jefferson 73, Burr 73, Adams 65, C. C. Pinckney 64,
-- Jay 1 (archives.gov). Two persons with a majority and an equal number: the House chooses between them.
example : countOld [73, 73, 65, 64, 1] 138 = .houseTie := by decide
-- The House, 36th ballot, 1801: Jefferson 10 of 16 States, Burr 4, 2 made no choice. 9 States are a majority.
example : houseChooses 16 16 10 := by decide
example : ¬ houseChooses 16 16 8 := by decide

-- 1824 (12th Amendment). 261 Electors; Jackson 99, J. Q. Adams 84, Crawford 41, Clay 37 (archives.gov).
-- No majority (131 needed): the House chooses from the three highest, so Clay is out.
example : count12 [99, 84, 41, 37] 261 = .house := by decide
example : houseList [99, 84, 41, 37] = [0, 1, 2] := by decide
-- The House, 9 February 1825: Adams 13 of 24 States, Jackson 7, Crawford 4 (history.house.gov).
example : houseChooses 24 24 13 := by decide

-- 1836, Vice President. 294 Electors; Johnson 147, Granger 77, Tyler 47, Smith 23 (archives.gov). The 12th
-- Amendment uses the same words for the Vice President: "a majority of the whole number of Electors appointed". 147
-- is one half, not a majority, so no person was elected; the words then send the choice to the Senate (the model has
-- no count for the Vice President, so this checks the majority only).
example : ¬ majority 147 294 := by unfold majority; omega
example : majority 148 294 := by unfold majority; omega
-- The Senate, 8 February 1837: Johnson 33, Granger 16, of 52 Senators (senate.gov). The record gives the vote, not
-- the number present: at least the 49 who voted, and at most 52. Johnson is chosen for each number in between.
example : [49, 50, 51, 52].all (fun p => decide (senateChooses 52 p 33)) = true := by decide

-- 1876: Hayes 185, Tilden 184, of 369 Electors (archives.gov). 185 is a majority by one half vote.
example : count12 [185, 184] 369 = .elected 0 := by decide

-- 2000: Bush 271, Gore 266, one blank ballot, of 538 Electors appointed (archives.gov). The majority is of the
-- Electors appointed (270), not of the votes cast.
example : count12 [271, 266] 538 = .elected 0 := by decide

/-! ## The 25th Amendment, Section 2 -/

-- Gerald Ford, 1973: Senate 92 to 3 (27 November), House 387 to 35 (6 December) (Ford Library; voteview.com).
example : confirmed 387 (387 + 35) 92 (92 + 3) := by decide
-- Nelson Rockefeller, 1974: Senate 90 to 7 (10 December), House 287 to 128 (19 December) (voteview.com).
example : confirmed 287 (287 + 128) 90 (90 + 7) := by decide

/-! ## The 22nd Amendment -/

-- Lyndon Johnson became President on 1963-11-22, in a term that ended 1965-01-20: 425 days, not more than two
-- years. He could be elected twice.
example : maxElections 425 365 = 2 := by decide
-- Gerald Ford became President on 1974-08-09, in a term that ended 1977-01-20: 895 days, more than two years. He
-- could be elected once.
example : maxElections 895 365 = 1 := by decide

/-! ## Article I, Section 9: 1808 -/

-- The Act of 2 March 1807 prohibited the importation of slaves "from and after" 1 January 1808. The clause bound
-- Congress only "prior to the Year one thousand eight hundred and eight".
example : ¬ before1808 1808 := by decide

/-! ## Article I, Section 7: overrides and the pocket veto -/

-- The first override, 3 March 1845 (S. 66, vetoed by Tyler on 20 February). The Senate, the House of origin, first:
-- 41 to 1; then the House: 127 to 30 (Senate veto record; voteview.com). The denominator is the members voting.
example : overrideApproved .senate
    ⟨⟨.senate, 41, 42, true, true⟩, ⟨.house, 127, 157, true, true⟩, true, true⟩ = true := by decide

-- The Webb-Kenyon Act, 1913 (S. 4043, vetoed by Taft on 28 February). Senate 63 to 21 the same day; House 246 to 95
-- on 1 March (Senate veto record; Congressional Record).
example : overrideApproved .senate
    ⟨⟨.senate, 63, 84, true, true⟩, ⟨.house, 246, 341, true, true⟩, true, true⟩ = true := by decide

-- The Pocket Veto Case, 279 U.S. 655 (1929). S. 3185 was presented on Thursday, 24 June 1926. The ten days
-- (Sundays excepted) ended on 6 July, the 12th calendar day; Congress had adjourned on 3 July, and the Court held
-- that the adjournment prevented the return. The bill did not become law.
example : tenDayDeadline .thursday = 12 := by decide
example : outcomeOfPresentedBill .thursday .noAction true .senate
    ⟨⟨.senate, 0, 1, false, false⟩, ⟨.house, 0, 1, false, false⟩, false, false⟩ = .notLawPreventedReturn := by decide
example : becomesLaw .notLawPreventedReturn = false := by decide

/-! ## The 20th Amendment -/

-- Ratified 1933-01-23; Sections 1 and 2 took effect on 1933-10-15 (Section 5).
example : octoberAfter 19330123 = 19331015 := by decide
