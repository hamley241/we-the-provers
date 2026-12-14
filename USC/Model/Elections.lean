import USC.Model
/-!
# Choosing a President: the 12th Amendment as a program

The electors vote. A person who has "a majority of the whole number of Electors
appointed" is President. If no person has such a majority, the House chooses
among the three highest, each State with one vote, and "a majority of all the
states shall be necessary to a choice". If the House has chosen no President
when the term begins, the 20th Amendment, Section 3 says who acts.

Before the 12th Amendment (1804) each elector had two votes and did not say
which vote was for President. So two persons could each have a majority, and a
tie between them went to the House. That happened in 1800.

`majority` and `twoThirds` are from `USC/Model.lean`. The numbers of electors
and of States are parameters. The numbers of real elections are in
`data/history/elections.json`, and `tools/history.py` runs the same rules on
each of the 60 elections.

The model takes the counted votes as its input. Which votes to count is a
different question (1872, 1876), and the model does not decide it.
-/

namespace Vidhan.US.Elections

/-! ## The words -/

cite greatest_number : am12 at 18040615 says "The person having the greatest Number of votes for President, shall be the President, if such number be a majority of the whole number of Electors appointed"
cite not_exceeding_three : am12 at 18040615 says "from the persons having the highest numbers not exceeding three on the list of those voted for as President, the House of Representatives shall choose immediately, by ballot, the President"
cite by_states : am12 at 18040615 says "the votes shall be taken by states, the representation from each state having one vote"
cite quorum_and_choice : am12 at 18040615 says "a quorum for this purpose shall consist of a member or members from two-thirds of the states, and a majority of all the states shall be necessary to a choice"
cite distinct_ballots : am12 at 18040615 says "they shall name in their ballots the person voted for as President, and in distinct ballots the person voted for as Vice-President"
cite senate_two_highest : am12 at 18040615 says "from the two highest numbers on the list, the Senate shall choose the Vice-President"
cite vice_president_acts_1804 : am12 at 18040615 says "then the Vice-President shall act as President, as in the case of the death or other constitutional disability of the President"
cite not_chosen_in_time : am20 at 19330123 says "If a President shall not have been chosen before the time fixed for the beginning of his term, or if the President elect shall have failed to qualify, then the Vice President elect shall act as President until a President shall have qualified"
cite neither_qualified : am20 at 19330123 says "the Congress may by law provide for the case wherein neither a President elect nor a Vice President elect shall have qualified, declaring who shall then act as President"
cite two_persons : a2_s1 at 17880621 says "vote by Ballot for two Persons"
cite more_than_one_majority : a2_s1 at 17880621 says "if there be more than one who have such Majority, and have an equal Number of Votes, then the House of Representatives shall immediately chuse by Ballot one of them for President"
cite five_highest : a2_s1 at 17880621 says "if no Person have a Majority, then from the five highest on the List the said House shall in like Manner chuse the President"

/-- The rule of 1787 for the vote of the electors was in Article II until the 12th Amendment replaced it. -/
theorem old_rule_struck : a2_s1.speaks 18040614 law!"vote by Ballot for two Persons" = true
    ∧ a2_s1.speaks 18040615 law!"vote by Ballot for two Persons" = false := by
  refine ⟨?_, ?_⟩ <;> decide +kernel

/-- The rule of 1804 for a House that does not choose in time was in the 12th Amendment until the 20th replaced it. -/
theorem march_rule_struck : am12.speaks 19330122 law!"then the Vice-President shall act as President" = true
    ∧ am12.speaks 19330123 law!"then the Vice-President shall act as President" = false := by
  refine ⟨?_, ?_⟩ <;> decide +kernel

/-! ## The count of the electors -/

/-- The number at place `i` of a list of votes; 0 if there is no such place. -/
def nth : List Nat → Nat → Nat
  | [], _ => 0
  | v :: _, 0 => v
  | _ :: vs, i + 1 => nth vs i

/-- The greatest number in the list. -/
def top : List Nat → Nat
  | [] => 0
  | v :: vs => if top vs < v then v else top vs

/-- The places whose number is a majority of `n`. -/
def majorities (votes : List Nat) (n : Nat) : List Nat :=
  (List.range votes.length).filter (fun i => Nat.blt n (2 * nth votes i))

/-- The places that have the greatest number. -/
def leaders (votes : List Nat) : List Nat :=
  (List.range votes.length).filter (fun i => Nat.beq (nth votes i) (top votes))

inductive Outcome where
  /-- the person at this place in the list is President -/
  | elected (place : Nat)
  /-- no majority: the House chooses among the highest on the list -/
  | house
  /-- before 1804 only: two or more persons have a majority and an equal number; the House chooses one of them -/
  | houseTie
  deriving DecidableEq, Repr

/-- The 12th Amendment. `votes`: the votes for President of each person. `n`: the Electors appointed ("a majority of
the whole number of Electors appointed"). The other count is the Electors who voted; the two differ in 10 elections and
no result changes (`tools/history.py`). If two places have a majority (possible only if the votes are more than `n`),
the result is `house`. -/
def count12 (votes : List Nat) (n : Nat) : Outcome :=
  match majorities votes n with
  | [i] => .elected i
  | _ => .house

/-- Article II, Section 1, before the 12th Amendment. Each elector has two votes. `n` is the Electors appointed, not
the votes (`2 * n`): "a Majority of the whole Number of Electors appointed". With no majority the result is `house`;
the "five highest" are not in the model. -/
def countOld (votes : List Nat) (n : Nat) : Outcome :=
  if n < 2 * top votes then
    match leaders votes with
    | [i] => .elected i
    | _ => .houseTie
  else .house

/-- **Only a majority elects.** For each list of votes and each number of electors: if `count12` elects the person at
place `i`, the votes of that person are a majority of `n`. -/
theorem count12_elected_has_majority (votes : List Nat) (n i : Nat)
    (h : count12 votes n = Outcome.elected i) : majority (nth votes i) n := by
  unfold count12 at h
  split at h
  · rename_i j hj
    have hji : j = i := by injection h
    have hm : i ∈ majorities votes n := by rw [hj, hji]; exact List.mem_singleton.mpr rfl
    unfold majorities at hm
    have hb := (List.mem_filter.mp hm).2
    unfold majority
    simpa using hb
  · cases h

/-- **At most one winner.** If the votes of two persons are not more than the number of electors, the two cannot each
have a majority. This is `one_winner` of `USC/Model.lean`, for electors who each have one vote. -/
theorem at_most_one_winner (a b n : Nat) (h : a + b ≤ n) : ¬ (majority a n ∧ majority b n) := by
  unfold majority; omega

/-- Thus the second-highest person never has a majority. -/
theorem second_never_wins (a b n : Nat) (h : a + b ≤ n) (hab : b ≤ a) : ¬ majority b n := by
  unfold majority; omega

/-- With three persons it is possible that no person has a majority: divide `n` electors (2 or more) as equally as
possible among three persons; the largest share, `(n + 2) / 3`, is not a majority. -/
theorem three_way_no_majority (n : Nat) (h : 2 ≤ n) : ¬ majority ((n + 2) / 3) n := by
  unfold majority; omega

/-- **With 538 electors a tie is possible**: 269 to 269, and then the House chooses. -/
theorem tie_538 : count12 [269, 269] 538 = .house ∧ 269 + 269 = 538 := by decide +kernel

/-- A tie between two persons who have all the votes is possible if and only if the number of electors is even. -/
theorem tie_iff_even (n : Nat) : (∃ a, a + a = n) ↔ n % 2 = 0 := by
  constructor
  · rintro ⟨a, h⟩; omega
  · intro h; exact ⟨n / 2, by omega⟩

/-- 270 of 538 elects; the record of 2000 (271 to 266, one blank) and of 1876 (185 to 184) are the nearest. -/
theorem examples_majority : count12 [270, 268] 538 = .elected 0 ∧ count12 [271, 266] 538 = .elected 0
    ∧ count12 [184, 185] 369 = .elected 1 := by decide +kernel

/-- 1824: Jackson 99, Adams 84, Crawford 41, Clay 37 of 261 electors. No majority (131 necessary): the House chooses. -/
theorem election_1824 : count12 [99, 84, 41, 37] 261 = .house ∧ 99 + 84 + 41 + 37 = 261 ∧ ¬ majority 99 261 ∧ majority 131 261 := by
  refine ⟨by decide +kernel, by decide, ?_, ?_⟩ <;> unfold majority <;> omega

/-- One list, the votes of 1824 in order: its first three numbers are 99, 84 and 41, and the fourth number, 37, is less
than the third. The rule itself (the House chooses among not more than three) is the citation `not_exceeding_three`. -/
theorem fourth_is_out : [99, 84, 41, 37].take 3 = [99, 84, 41] ∧ 37 < 41 := by decide

/-! ## The persons that the House may choose from -/

/-- The places whose number is strictly greater than the number at place `i`. -/
def above (votes : List Nat) (i : Nat) : List Nat :=
  (List.range votes.length).filter (fun j => decide (nth votes i < nth votes j))

/-- The places that the House may choose from (the citation `not_exceeding_three`), in increasing order.

The reading of the model: a place `i` of the list, with a positive number (a person voted for), is eligible if fewer
than three places have a strictly greater number. The text does not settle a tie at the third place: under this
reading all the persons in such a tie are eligible, so the list can have more than three places. Other readings:
all the persons in the tie at the third place are out (the list has two places); or "the highest numbers not exceeding
three" counts numbers of votes, not persons, so each person with one of the three highest different numbers is
eligible (for `[10, 10, 9, 8]` this includes the person with 8, whom this model excludes). -/
def houseList (votes : List Nat) : List Nat :=
  (List.range votes.length).filter (fun i => decide (0 < nth votes i ∧ (above votes i).length < 3))

theorem mem_houseList (votes : List Nat) (i : Nat) :
    i ∈ houseList votes ↔ i < votes.length ∧ 0 < nth votes i ∧ (above votes i).length < 3 := by
  simp [houseList]

/-- The number at a place of the list is in the list. -/
theorem nth_mem (votes : List Nat) (i : Nat) (h : i < votes.length) : nth votes i ∈ votes := by
  induction votes generalizing i with
  | nil => simp at h
  | cons v vs ih =>
    cases i with
    | zero => exact List.mem_cons_self ..
    | succ i => exact List.mem_cons_of_mem _ (ih i (by simpa using h))

/-- No number is greater than `top`. -/
theorem nth_le_top (votes : List Nat) (i : Nat) : nth votes i ≤ top votes := by
  induction votes generalizing i with
  | nil => exact Nat.zero_le _
  | cons v vs ih =>
    cases i with
    | zero => simp only [nth, top]; split <;> omega
    | succ i =>
      have := ih i
      simp only [nth, top]; split <;> omega

/-- A list that is not empty has a place with the number `top`. -/
theorem exists_top (votes : List Nat) (h : votes ≠ []) : ∃ i, i < votes.length ∧ nth votes i = top votes := by
  induction votes with
  | nil => exact absurd rfl h
  | cons v vs ih =>
    by_cases hv : top vs < v
    · exact ⟨0, by simp, by simp [nth, top, hv]⟩
    · cases vs with
      | nil =>
        have : v = 0 := by simp [top] at hv; omega
        exact ⟨0, by simp, by subst this; rfl⟩
      | cons w ws =>
        obtain ⟨i, hi, he⟩ := ih (by simp)
        have ht : top (v :: w :: ws) = top (w :: ws) := by
          show (if top (w :: ws) < v then v else top (w :: ws)) = _
          exact ite_eq_right hv
        exact ⟨i + 1, by simp at hi ⊢; omega, by rw [ht, ← he]; rfl⟩

/-- If someone has a vote, `top` is positive. -/
theorem top_pos (votes : List Nat) (h : 0 < votes.sum) : 0 < top votes := by
  induction votes with
  | nil => simp at h
  | cons v vs ih =>
    by_cases hs : 0 < vs.sum
    · have := ih hs
      simp only [top]; split <;> omega
    · simp only [List.sum_cons] at h
      simp only [top]; split <;> omega

/-- With no two equal numbers, two places with the same number are the same place. -/
theorem nth_inj (votes : List Nat) (h : votes.Nodup) (i j : Nat) (hi : i < votes.length) (hj : j < votes.length)
    (e : nth votes i = nth votes j) : i = j := by
  induction votes generalizing i j with
  | nil => simp at hi
  | cons v vs ih =>
    have hn := List.nodup_cons.mp h
    cases i with
    | zero =>
      cases j with
      | zero => rfl
      | succ j =>
        have hm := nth_mem vs j (by simpa using hj)
        simp only [nth] at e
        exact absurd (e ▸ hm) hn.1
    | succ i =>
      cases j with
      | zero =>
        have hm := nth_mem vs i (by simpa using hi)
        simp only [nth] at e
        exact absurd (e ▸ hm) hn.1
      | succ j =>
        have := ih hn.2 i j (by simpa using hi) (by simpa using hj) e
        omega

/-- A greater or equal number has no more places above it. -/
theorem above_le (votes : List Nat) (i j : Nat) (h : nth votes i ≤ nth votes j) :
    (above votes j).length ≤ (above votes i).length :=
  List.Nodup.length_le_of_subset (List.nodup_range.sublist List.filter_sublist)
    (fun x hx => by simp [above] at hx ⊢; omega)

/-- A strictly greater number has fewer places above it. -/
theorem above_lt (votes : List Nat) (i j : Nat) (hj : j < votes.length) (h : nth votes i < nth votes j) :
    (above votes j).length < (above votes i).length := by
  have hn : (j :: above votes j).Nodup :=
    List.nodup_cons.mpr ⟨by simp [above], List.nodup_range.sublist List.filter_sublist⟩
  have := List.Nodup.length_le_of_subset hn (l₂ := above votes i) (fun x hx => by
    simp [above] at hx ⊢
    rcases hx with rfl | hx
    · exact ⟨hj, h⟩
    · omega)
  simp at this; omega

/-- **Not more than three, if no two numbers are equal.** -/
theorem houseList_le_three_of_nodup (votes : List Nat) (h : votes.Nodup) : (houseList votes).length ≤ 3 := by
  have hL : (houseList votes).Nodup := List.nodup_range.sublist List.filter_sublist
  have hM : ((houseList votes).map (fun i => (above votes i).length)).Nodup := by
    refine List.pairwise_map.mpr (hL.imp_of_mem fun {a b} ha hb hab => ?_)
    have ha' := (mem_houseList votes a).mp ha
    have hb' := (mem_houseList votes b).mp hb
    have hne : nth votes a ≠ nth votes b := fun e => hab (nth_inj votes h a b ha'.1 hb'.1 e)
    rcases Nat.lt_or_gt_of_ne hne with hl | hl
    · exact Nat.ne_of_gt (above_lt votes a b hb'.1 hl)
    · exact Nat.ne_of_lt (above_lt votes b a ha'.1 hl)
  have := List.Nodup.length_le_of_subset hM (l₂ := List.range 3) (fun x hx => by
    simp only [List.mem_map] at hx
    obtain ⟨i, hi, rfl⟩ := hx
    exact List.mem_range.mpr ((mem_houseList votes i).mp hi).2.2)
  simpa using this

/-- **Up-closed.** Whoever has at least as many votes as an eligible person is eligible. -/
theorem houseList_up_closed (votes : List Nat) (i j : Nat) (hi : i ∈ houseList votes) (hj : j < votes.length)
    (h : nth votes i ≤ nth votes j) : j ∈ houseList votes := by
  have hi' := (mem_houseList votes i).mp hi
  have := above_le votes i j h
  exact (mem_houseList votes j).mpr ⟨hj, by omega, by omega⟩

/-- Each leader with a positive number is eligible. -/
theorem leaders_in_houseList (votes : List Nat) (i : Nat) (hi : i ∈ leaders votes) (hp : 0 < nth votes i) :
    i ∈ houseList votes := by
  simp only [leaders, List.mem_filter, List.mem_range, Nat.beq_eq] at hi
  have h0 : above votes i = [] := List.filter_eq_nil_iff.mpr (fun j _ => by
    have := nth_le_top votes j
    simp only [decide_eq_true_eq]; omega)
  exact (mem_houseList votes i).mpr ⟨hi.1, hp, by simp [h0]⟩

/-- **The House has someone to choose from** when the House chooses and someone was voted for. The proof uses only
`0 < votes.sum`: the first two hypotheses are the setting of the 12th Amendment, not needed for the conclusion. -/
theorem houseList_from_house (votes : List Nat) (n : Nat) (_hh : count12 votes n = .house) (_hs : votes.sum ≤ n)
    (hp : 0 < votes.sum) : houseList votes ≠ [] := by
  have ht := top_pos votes hp
  have hne : votes ≠ [] := by rintro rfl; simp at hp
  obtain ⟨i, hi, he⟩ := exists_top votes hne
  have hl : i ∈ leaders votes := by simp [leaders, hi, he]
  have := leaders_in_houseList votes i hl (by omega)
  exact List.ne_nil_of_mem this

/-- 1824: Jackson, Adams and Crawford are on the list of the House; Clay (place 3) is out. -/
theorem houseList_1824 : houseList [99, 84, 41, 37] = [0, 1, 2] := by decide

/-- A tie at the third place gives four persons under this reading. The words "not exceeding three" do not say which
tied person is out. -/
theorem houseList_tie : houseList [10, 9, 8, 8] = [0, 1, 2, 3] := by decide

/-! ## Before 1804: two votes for each elector -/

/-- With two votes for each elector, two persons can each have a majority, and three persons also. -/
theorem two_majorities_possible : majority 73 138 ∧ 73 + 73 ≤ 2 * 138 ∧ majority 6 10 ∧ 6 + 6 + 6 ≤ 2 * 10 := by
  unfold majority; omega

/-- But four persons cannot. So not more than three persons can tie with a majority. -/
theorem four_majorities_impossible (a b c e n : Nat) (h : a + b + c + e ≤ 2 * n) :
    ¬ (majority a n ∧ majority b n ∧ majority c n ∧ majority e n) := by
  unfold majority; omega

/-- **1800**: 138 electors, 276 votes: Jefferson 73, Burr 73, Adams 65, Pinckney 64, Jay 1. Two persons have a majority
(70 necessary) and an equal number. The House chooses between them. -/
theorem election_1800 : countOld [73, 73, 65, 64, 1] 138 = .houseTie ∧ 73 + 73 + 65 + 64 + 1 = 2 * 138
    ∧ leaders [73, 73, 65, 64, 1] = [0, 1] := by decide +kernel

/-- One elector less for Burr, as the plan was, and there is no tie. -/
theorem one_vote_less : countOld [73, 72, 65, 64, 2] 138 = .elected 0 := by decide +kernel

/-- 1796: Adams 71 of 138 electors (70 necessary) is elected. The second person, Jefferson with 68, became Vice President. -/
theorem election_1796 : countOld [71, 68, 59, 30, 15, 11, 7, 5, 3, 2, 2, 2, 1] 138 = .elected 0
    ∧ 71 + 68 + 59 + 30 + 15 + 11 + 7 + 5 + 3 + 2 + 2 + 2 + 1 = 2 * 138 := by decide +kernel

/-- Under the 12th Amendment the votes of 1800 for President could not tie in that way: with one vote for each
elector, 73 and 73 are more than 138. -/
theorem no_such_tie_after_1804 : ¬ (73 + 73 ≤ 138) := by decide

/-! ## The House -/

/-- The House chooses a person: members from two thirds of the States are present, and a majority of all the States
vote for the person. `states`: all the States. `present`: the States with a member present. `v`: the States for the person. -/
def houseChooses (states present v : Nat) : Prop := 2 * states ≤ 3 * present ∧ states < 2 * v

instance (s p v : Nat) : Decidable (houseChooses s p v) := inferInstanceAs (Decidable (_ ∧ _))

/-- The definition is the two tests of `USC/Model.lean`: two thirds of the States for the quorum, a majority of all for the choice. -/
theorem house_reads_model (states present v : Nat) : houseChooses states present v ↔ twoThirds present states ∧ majority v states := Iff.rfl

/-- The House cannot choose two persons on one ballot. -/
theorem house_one_choice (states present x y : Nat) (h : x + y ≤ present) (hp : present ≤ states) :
    ¬ (houseChooses states present x ∧ houseChooses states present y) := by
  unfold houseChooses; omega

/-- With 50 States: a quorum is members from 34 States, and 26 States are necessary. -/
theorem house_50 (present v : Nat) : houseChooses 50 present v ↔ 34 ≤ present ∧ 26 ≤ v := by
  unfold houseChooses; omega

/-- The number 26 does not go down when States are absent: it is a majority of all the States, not of those present. -/
theorem absent_states_do_not_lower_it : houseChooses 50 34 26 ∧ ¬ houseChooses 50 34 25 := by decide

/-- **The House can deadlock.** With 50 States, all present, a person with the votes of 25, of 24 or of 20 States is not
chosen. The statement tests these three totals, and that 25 + 25 and 20 + 20 + 10 are 50; it does not model full ballots. -/
theorem house_can_deadlock : ¬ houseChooses 50 50 25 ∧ 25 + 25 = 50
    ∧ ¬ houseChooses 50 50 24 ∧ ¬ houseChooses 50 50 20 ∧ 20 + 20 + 10 = 50 := by decide

/-- Members from 17 States who stay away stop the vote: 33 States are not a quorum. -/
theorem seventeen_states_stop_it (v : Nat) : ¬ houseChooses 50 33 v := by
  unfold houseChooses; omega

/-- 1801: 16 States, 9 necessary. For 35 ballots the count was 8 for Jefferson, 6 for Burr, 2 divided: no choice.
On the last ballot it was 10, 4 and 2. -/
theorem house_1801 : ¬ houseChooses 16 16 8 ∧ houseChooses 16 16 10 ∧ 8 + 6 + 2 = 16 ∧ 10 + 4 + 2 = 16 := by decide

/-- 1825: 24 States, 13 necessary. Adams had 13, Jackson 7, Crawford 4. -/
theorem house_1825 : houseChooses 24 24 13 ∧ ¬ houseChooses 24 24 12 ∧ 13 + 7 + 4 = 24 := by decide

/-! ## If the House has not chosen when the term begins

The 20th Amendment, Section 3. -/

inductive AtNoon where
  /-- a President has been chosen and has qualified -/
  | president
  /-- the Vice President elect acts as President until a President has qualified -/
  | vicePresidentElectActs
  /-- neither has qualified: the person that a law of Congress names acts -/
  | asCongressProvides
  deriving DecidableEq, Repr

/-- Who has the powers of the President when the term begins. The first input: a President has been chosen and has
qualified. The second: the Vice President elect has qualified (`deadlock_has_an_answer` calls it chosen). This is
the second sentence of the 20th Amendment, Section 3; its first sentence (the President elect has died) and Section 4
are not in the model, and the rule before 1933 (`vice_president_acts_1804`) is not in this definition. -/
def atNoon : Bool → Bool → AtNoon
  | true, _ => .president
  | false, true => .vicePresidentElectActs
  | false, false => .asCongressProvides

/-- A deadlock in the House does not leave the office empty in the model: one of the two other cases applies. -/
theorem deadlock_has_an_answer (vicePresidentChosen : Bool) : atNoon false vicePresidentChosen ≠ AtNoon.president := by
  cases vicePresidentChosen <;> decide

/-- If the Senate has chosen a Vice President, that person acts. -/
theorem vice_president_acts : atNoon false true = .vicePresidentElectActs := rfl

/-- If the Senate is also without a choice, the text names no person: it gives the question to a law of Congress. -/
theorem text_names_no_person : atNoon false false = .asCongressProvides := rfl

/-! ## The Senate and the Vice President -/

/-- The Senate chooses a Vice President: a quorum requires two thirds of the whole number of Senators to be present,
and a majority of the whole number is necessary to choose. `senators` is the whole number of Senators. The text does not say if a vacant seat is in the whole
number: this model takes the number as given, and the other reading (only the Senators chosen and sworn) gives a
smaller number. -/
def senateChooses (senators present v : Nat) : Prop := 2 * senators ≤ 3 * present ∧ senators < 2 * v

instance (s p v : Nat) : Decidable (senateChooses s p v) := inferInstanceAs (Decidable (_ ∧ _))

/-- With 100 Senators: 67 present and 51 votes. A vote of 50 to 50 chooses no person. -/
theorem senate_100 (present v : Nat) : senateChooses 100 present v ↔ 67 ≤ present ∧ 51 ≤ v := by
  unfold senateChooses; omega

/-- 1837, the one time: 52 Senators, 27 necessary; Johnson had 33 and Granger 16. In the count of the electors Johnson
had 147 of 294, one less than a majority. -/
theorem senate_1837 : senateChooses 52 49 33 ∧ ¬ senateChooses 52 49 16 ∧ ¬ majority 147 294 ∧ majority 148 294 := by
  refine ⟨by decide, by decide, ?_, ?_⟩ <;> unfold majority <;> omega

end Vidhan.US.Elections
