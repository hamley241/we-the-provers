import USC.Model
/-!
# The 25th Amendment as a state machine

Sections 1 and 2 are about an empty office. Sections 3 and 4 are about a
President who is in office and is unable, or is said to be unable, to discharge
the powers and duties of the office.

Section 4 has two clocks. After the President declares that "no inability
exists", the Vice President and a majority of the principal officers have "four
days" to answer. If they answer, Congress has "twenty-one days" to decide, and
only a "two-thirds vote of both Houses" keeps the Vice President as Acting
President. In each other case the President resumes.

One point of the text is read in two ways. In the four days after the
President's declaration, the text says that the President "shall resume ...
unless" the answer comes. This model keeps the Vice President as Acting
President during the four days (a reading attributed to the committee reports
of 1965; no source for that attribution is recorded, so it is not confirmed).
The other reading gives the powers to the President during those days. The
theorems that depend on this choice say so.

Section 4 has not been used. The model says what the words give; it does not
say when the section should be used.
-/

namespace Vidhan.US.Succession

/-! ## The words -/

cite s1_becomes_president : am25 at 19670210 says "In case of the removal of the President from office or of his death or resignation, the Vice President shall become President."
cite s2_nominate : am25 at 19670210 says "the President shall nominate a Vice President who shall take office upon confirmation by a majority vote of both Houses of Congress"
cite s3_own_declaration : am25 at 19670210 says "his written declaration that he is unable to discharge the powers and duties of his office, and until he transmits to them a written declaration to the contrary, such powers and duties shall be discharged by the Vice President as Acting President"
cite s4_others_declare : am25 at 19670210 says "the Vice President shall immediately assume the powers and duties of the office as Acting President"
cite s4_four_days : am25 at 19670210 says "he shall resume the powers and duties of his office unless the Vice President and a majority of either the principal officers of the executive department or of such other body as Congress may by law provide, transmit within four days"
cite s4_forty_eight_hours : am25 at 19670210 says "Thereupon Congress shall decide the issue, assembling within forty-eight hours for that purpose if not in session."
cite s4_twenty_one_days : am25 at 19670210 says "within twenty-one days after receipt of the latter written declaration"
cite s4_two_thirds : am25 at 19670210 says "determines by two-thirds vote of both Houses that the President is unable to discharge the powers and duties of his office, the Vice President shall continue to discharge the same as Acting President; otherwise, the President shall resume the powers and duties of his office"
cite before_1967 : a2_s1 at 19670209 says "the Same shall devolve on the Vice President"

/-- Before 1967 the text said that "the Same" (the office, or its powers and duties) "shall devolve on the Vice President".
The 25th Amendment says "shall become President". -/
theorem becomes_president_is_new : am25.speaks 19670210 law!"the Vice President shall become President" = true
    ∧ a2_s1.speaks 19670209 law!"shall become President" = false := by
  refine ⟨?_, ?_⟩ <;> decide +kernel

/-! ## Sections 1 and 2: the two offices -/

/-- Which of the two offices has a person in it. -/
structure Offices where
  president : Bool
  vicePresident : Bool
  deriving DecidableEq, Repr

/-- Section 1: the President is removed, dies or resigns. The Vice President, if there is one, becomes President, and
then the office of Vice President is empty. -/
def presidentLeaves (o : Offices) : Offices := ⟨o.vicePresident, false⟩

/-- Section 2: both Houses confirm, each by a majority of `n` votes. `n` is the votes given in that House (see
`confirmed_reads_model`). The other readings are a majority of the members present or of the whole membership; with all
members voting the three readings are the same (`both_houses_confirm`). -/
def confirmed (houseYes houseN senateYes senateN : Nat) : Prop := houseN < 2 * houseYes ∧ senateN < 2 * senateYes

instance (a b c e : Nat) : Decidable (confirmed a b c e) := inferInstanceAs (Decidable (_ ∧ _))

/-- Section 2: a President nominates, and the nominee takes office when both Houses confirm.
The nomination and the two votes are one step: the model does not record the person or the time. -/
def fillVacancy (o : Offices) (houseYes houseN senateYes senateN : Nat) : Offices :=
  if o.president = true ∧ o.vicePresident = false ∧ confirmed houseYes houseN senateYes senateN then ⟨true, true⟩ else o

/-- After Section 1 the office of Vice President is always empty. -/
theorem section_1_leaves_a_vacancy (o : Offices) : (presidentLeaves o).vicePresident = false := rfl

/-- With both offices full, Section 1 gives a President. -/
theorem section_1_gives_a_president : (presidentLeaves ⟨true, true⟩).president = true := rfl

/-- **Two vacancies.** If the President leaves when there is no Vice President, the 25th Amendment gives no President.
Who acts then is not in this amendment: Article II let Congress provide for it by law. -/
theorem two_vacancies : presidentLeaves ⟨true, false⟩ = (⟨false, false⟩ : Offices) := rfl

/-- Without a President there is nobody to nominate: Section 2 cannot fill the office of Vice President. -/
theorem no_president_no_nomination (o : Offices) (a b c e : Nat) (h : o.president = false) : fillVacancy o a b c e = o := by
  simp [fillVacancy, h]

/-- Section 2 needs both Houses: 218 of 435 and 51 of 100, if all vote. One House alone is not enough. -/
theorem both_houses_confirm : confirmed 218 435 51 100 ∧ ¬ confirmed 217 435 100 100 ∧ ¬ confirmed 435 435 50 100 := by decide

/-- Section 2 says "a majority vote of both Houses": it is the reading of this model that this is a majority of the
votes given. The test is `majority` of `USC/Model.lean` for each House. -/
theorem confirmed_reads_model (a b c e : Nat) : confirmed a b c e ↔ majority a b ∧ majority c e := Iff.rfl

/-- 1973 and 1974, the two times: Ford 387 to 35 in the House and 92 to 3 in the Senate; Rockefeller 287 to 128 and 90 to 7.
Votes: CRS report 98-730 (https://www.everycrsreport.com/reports/98-730.html). -/
theorem the_two_times : confirmed 387 (387 + 35) 92 (92 + 3) ∧ confirmed 287 (287 + 128) 90 (90 + 7) := by decide

/-- Two uses of Section 1 and Section 2 in sequence: in August 1974 neither the President nor the Vice President had
been chosen by the electors. -/
theorem neither_elected : fillVacancy (presidentLeaves (fillVacancy ⟨true, false⟩ 387 422 92 95)) 287 415 90 97 = (⟨true, true⟩ : Offices) := by decide

/-- Section 2 never gives a Vice President without a President: if the offices had no such state before, they have
none after, for all votes. -/
theorem fillVacancy_preserves_no_orphan (o : Offices) (hy hn sy sn : Nat)
    (h : o.vicePresident = true → o.president = true) :
    (fillVacancy o hy hn sy sn).vicePresident = true → (fillVacancy o hy hn sy sn).president = true := by
  unfold fillVacancy
  split
  · intro _; rfl
  · exact h

/-! ## Sections 3 and 4: who has the powers -/

inductive Phase where
  /-- the President has the powers and duties -/
  | normal
  /-- Section 3: the President has declared the inability; the Vice President is Acting President -/
  | ownDeclaration
  /-- Section 4, first paragraph: the Vice President and a majority of the principal officers have declared it -/
  | declaredByOthers
  /-- Section 4: the President has declared that no inability exists, `day` days ago; an answer can come -/
  | fourDays (day : Nat)
  /-- Section 4: the answer came; Congress received it `day` days ago and has not decided -/
  | congress (day : Nat)
  deriving DecidableEq, Repr

inductive Event where
  /-- the President's written declaration of inability (Section 3) -/
  | presidentUnable
  /-- the President's written declaration to the contrary (Section 3), or that no inability exists (Section 4) -/
  | presidentAble
  /-- the written declaration of the Vice President and a majority of the principal officers (Section 4) -/
  | othersDeclare
  /-- a day ends -/
  | dayPasses
  /-- Congress votes on the issue: the votes for "unable" and the votes given, in each House -/
  | vote (houseYes houseN senateYes senateN : Nat)
  deriving DecidableEq, Repr

/-- The decision of Congress: two thirds of both Houses keep the Vice President as Acting President.
`houseN` and `senateN` are the votes given in each House, and exactly two thirds is enough. The other readings of
"two-thirds vote of both Houses" are two thirds of the members present or of the whole membership.
One vote decides: a vote without two thirds returns the powers to the President at once. The other reading is that
Congress can vote again within the twenty-one days, and the President resumes only when no vote of two thirds came in
that time. -/
def afterVote (houseYes houseN senateYes senateN : Nat) : Phase :=
  if 2 * houseN ≤ 3 * houseYes ∧ 2 * senateN ≤ 3 * senateYes then .declaredByOthers else .normal

/-- A day ends during the four days. On the fifth day, with no answer, the President has resumed.
The count: `fourDays 0` is the day of the President's declaration, and each `dayPasses` is the end of a day. Thus the
day of the declaration is not counted, and an answer is in time until the end of the fourth day after it. Other
readings: four periods of 24 hours from the declaration, or the day of the declaration counted as the first day. Under
them the time for the answer ends earlier, by less than one day or by one day. -/
def fourDaysTick (day : Nat) : Phase := if day < 4 then .fourDays (day + 1) else .normal

/-- A day ends while Congress has the issue. After twenty-one days with no decision, the President resumes.
The count is the same as in `fourDaysTick`: `congress 0` is the day on which Congress receives the answer. The text has
a second start, "or, if Congress is not in session, within twenty-one days after Congress is required to assemble"
(after the forty-eight hours of `s4_forty_eight_hours`). The model has only the first start, so its bounds (21 days,
and 25 in `longest_without_a_vote_bound`) are for a Congress in session. -/
def congressTick (day : Nat) : Phase := if day < 21 then .congress (day + 1) else .normal

/-- One event. An event that the text does not give for a phase leaves the phase unchanged: for example, a
declaration of inability by the President while Section 4 is in use. Section 4 can start while Section 3 is in use
(`ownDeclaration`, `othersDeclare`); the text does not exclude it. -/
def step : Phase → Event → Phase
  | .normal, .presidentUnable => .ownDeclaration
  | .normal, .othersDeclare => .declaredByOthers
  | .ownDeclaration, .presidentAble => .normal
  | .ownDeclaration, .othersDeclare => .declaredByOthers
  | .declaredByOthers, .presidentAble => .fourDays 0
  | .fourDays _, .othersDeclare => .congress 0
  | .fourDays day, .dayPasses => fourDaysTick day
  | .congress _, .vote hy hn sy sn => afterVote hy hn sy sn
  | .congress day, .dayPasses => congressTick day
  | p, _ => p

/-- A sequence of events. -/
def run (p : Phase) (es : List Event) : Phase := es.foldl step p

/-- The Vice President is Acting President in this phase. (For `fourDays` this is the reading that the header names.) -/
def acting : Phase → Bool
  | .normal => false
  | _ => true

/-- **Without two thirds of both Houses the President resumes.** -/
theorem without_two_thirds_president_resumes (day hy hn sy sn : Nat) (h : ¬ (twoThirds hy hn ∧ twoThirds sy sn)) :
    step (.congress day) (.vote hy hn sy sn) = .normal := by
  unfold twoThirds at h
  show afterVote hy hn sy sn = Phase.normal
  unfold afterVote
  rw [ite_eq_right h]

/-- With two thirds of both Houses the Vice President continues as Acting President. -/
theorem with_two_thirds_vice_president_continues (day hy hn sy sn : Nat) (h : twoThirds hy hn ∧ twoThirds sy sn) :
    step (.congress day) (.vote hy hn sy sn) = .declaredByOthers := by
  unfold twoThirds at h
  show afterVote hy hn sy sn = Phase.declaredByOthers
  unfold afterVote
  rw [ite_eq_left h]

/-- One House is enough for the President: with all members voting, 146 Representatives against (289 for) return the
powers, even if the Senate is of one mind. So are 34 Senators against. -/
theorem one_house_is_enough : afterVote 289 435 100 100 = .normal ∧ afterVote 435 435 66 100 = .normal
    ∧ afterVote 290 435 67 100 = .declaredByOthers := by decide

/-- Section 3 has no clock and no vote: the President's own declaration to the contrary ends it at once. -/
theorem section_3_ends_at_once : run Phase.normal [Event.presidentUnable, Event.presidentAble] = Phase.normal := rfl

/-- After Section 4 is used, the President's declaration does not end it at once: the four days begin. -/
theorem section_4_does_not_end_at_once : run Phase.normal [Event.othersDeclare, Event.presidentAble] = Phase.fourDays 0 := rfl

/-- One `dayPasses` is the end of a day. After four of them with no answer the clock shows `fourDays 4`: the Vice
President still acts, and an answer in that phase is in time. After the fifth the President has the powers again. -/
theorem four_days_no_answer : run (.fourDays 0) (List.replicate 4 Event.dayPasses) = .fourDays 4
    ∧ run (.fourDays 0) (List.replicate 5 Event.dayPasses) = .normal
    ∧ step (.fourDays 4) .othersDeclare = .congress 0 := by decide

/-- After 21 `dayPasses` (ends of days) with no decision of Congress the clock shows `congress 21`: the Vice President
still acts, and a vote in that phase is in time. After the 22nd the President has the powers again. -/
theorem twenty_one_days_no_decision : run (.congress 0) (List.replicate 21 Event.dayPasses) = .congress 21
    ∧ run (.congress 0) (List.replicate 22 Event.dayPasses) = .normal
    ∧ step (.congress 21) (.vote 290 435 67 100) = .declaredByOthers := by decide

/-- Two runs of the model with no vote of Congress: after the four days and then twenty-one days, the Vice President
still acts; after one more day, the President has the powers again. -/
theorem longest_without_a_vote :
    acting (run (.fourDays 0) (List.replicate 4 Event.dayPasses ++ [Event.othersDeclare] ++ List.replicate 21 Event.dayPasses)) = true
    ∧ run (.fourDays 0) (List.replicate 4 Event.dayPasses ++ [Event.othersDeclare] ++ List.replicate 22 Event.dayPasses) = .normal := by decide

/-- A run of two lists of events is the run of the second list from the end of the first. -/
theorem run_append (p : Phase) (xs ys : List Event) : run p (xs ++ ys) = run (run p xs) ys := by
  unfold run
  rw [List.foldl_append]

/-- While the President has the powers, days that pass change nothing. -/
theorem run_days_normal (n : Nat) : run Phase.normal (List.replicate n Event.dayPasses) = Phase.normal := by
  induction n with
  | zero => rfl
  | succ n ih => rw [List.replicate_succ]; exact ih

/-- `n` days pass on the first clock, with no answer: the clock shows the sum while the sum is not more than 4, and
then the President has resumed. -/
theorem run_days_fourDays (d n : Nat) (h : d ≤ 4) :
    run (.fourDays d) (List.replicate n Event.dayPasses) = if d + n ≤ 4 then .fourDays (d + n) else .normal := by
  induction n generalizing d with
  | zero => rw [ite_eq_left (by omega)]; rfl
  | succ n ih =>
    rw [List.replicate_succ]
    show run (fourDaysTick d) (List.replicate n Event.dayPasses) = _
    unfold fourDaysTick
    by_cases hd : d < 4
    · rw [ite_eq_left hd, ih (d + 1) (by omega)]
      by_cases hs : d + 1 + n ≤ 4
      · rw [ite_eq_left hs, ite_eq_left (by omega)]; congr 1; omega
      · rw [ite_eq_right hs, ite_eq_right (by omega)]
    · rw [ite_eq_right hd, run_days_normal, ite_eq_right (by omega)]

/-- `n` days pass on the second clock, with no vote: the clock shows the sum while the sum is not more than 21, and
then the President has resumed. -/
theorem run_days_congress (d n : Nat) (h : d ≤ 21) :
    run (.congress d) (List.replicate n Event.dayPasses) = if d + n ≤ 21 then .congress (d + n) else .normal := by
  induction n generalizing d with
  | zero => rw [ite_eq_left (by omega)]; rfl
  | succ n ih =>
    rw [List.replicate_succ]
    show run (congressTick d) (List.replicate n Event.dayPasses) = _
    unfold congressTick
    by_cases hd : d < 21
    · rw [ite_eq_left hd, ih (d + 1) (by omega)]
      by_cases hs : d + 1 + n ≤ 21
      · rw [ite_eq_left hs, ite_eq_left (by omega)]; congr 1; omega
      · rw [ite_eq_right hs, ite_eq_right (by omega)]
    · rw [ite_eq_right hd, run_days_normal, ite_eq_right (by omega)]

/-- **Each single contest with no vote.** The answer comes after `four` days (not more than 4), and then `congress`
days pass with no vote of Congress: the Vice President still acts if and only if `congress` is not more than 21.
This is one contest: an `othersDeclare` after the President resumes starts a new contest (see `can_repeat`). -/
theorem longest_without_a_vote_general (four congress : Nat) (hfour : four ≤ 4) :
    acting (run (.fourDays 0) (List.replicate four Event.dayPasses ++ [Event.othersDeclare]
      ++ List.replicate congress Event.dayPasses)) = true ↔ congress ≤ 21 := by
  rw [run_append, run_append, run_days_fourDays 0 four (by omega), ite_eq_left (by omega)]
  show acting (run (Phase.congress 0) (List.replicate congress Event.dayPasses)) = true ↔ congress ≤ 21
  rw [run_days_congress 0 congress (by omega)]
  by_cases hc : 0 + congress ≤ 21
  · rw [ite_eq_left hc]; exact ⟨fun _ => by omega, fun _ => rfl⟩
  · rw [ite_eq_right hc]; exact ⟨fun h => absurd h (by decide), fun h => by omega⟩

/-- Thus in one contest with no vote the Vice President acts for not more than 25 ends of days after the President's
declaration: 4 on the first clock and 21 on the second. -/
theorem longest_without_a_vote_bound (four congress : Nat) (hfour : four ≤ 4)
    (h : acting (run (.fourDays 0) (List.replicate four Event.dayPasses ++ [Event.othersDeclare]
      ++ List.replicate congress Event.dayPasses)) = true) : four + congress ≤ 25 := by
  have := (longest_without_a_vote_general four congress hfour).mp h
  omega

/-- The clock of a phase is in its limits: not more than 4 on the first clock, not more than 21 on the second. -/
def clockLegal : Phase → Prop
  | .fourDays day => day ≤ 4
  | .congress day => day ≤ 21
  | _ => True

/-- One event keeps the clock in its limits. -/
theorem step_keeps_clock (p : Phase) (e : Event) (h : clockLegal p) : clockLegal (step p e) := by
  cases p <;> cases e <;> first
    | trivial
    | exact h
    | exact Nat.zero_le _
    | (show clockLegal (fourDaysTick _); unfold fourDaysTick; split <;> first | trivial | (show _ + 1 ≤ 4; omega))
    | (show clockLegal (congressTick _); unfold congressTick; split <;> first | trivial | (show _ + 1 ≤ 21; omega))
    | (show clockLegal (afterVote _ _ _ _); unfold afterVote; split <;> trivial)

/-- Each sequence of events keeps the clock in its limits. -/
theorem run_keeps_clock (p : Phase) (es : List Event) (h : clockLegal p) : clockLegal (run p es) := by
  induction es generalizing p with
  | nil => exact h
  | cons e es ih => exact ih (step p e) (step_keeps_clock p e h)

/-- **No run reaches an illegal clock.** From the phase in which the President has the powers, each sequence of events
gives a first clock of not more than 4 and a second clock of not more than 21. -/
theorem run_clock_bounds (es : List Event) :
    (∀ day, run Phase.normal es = Phase.fourDays day → day ≤ 4)
    ∧ (∀ day, run Phase.normal es = Phase.congress day → day ≤ 21) := by
  have h := run_keeps_clock Phase.normal es trivial
  constructor <;> intro day hd <;> rw [hd] at h <;> exact h

/-- One run of the model: after the President resumes, Section 4 can be used again. For each number of times, see
`can_repeat_without_limit`. -/
theorem can_repeat : run Phase.normal [Event.othersDeclare, Event.presidentAble, Event.othersDeclare, Event.vote 0 435 0 100, Event.othersDeclare] = Phase.declaredByOthers := by decide

/-- A contest that the President wins in Congress, `n` times in sequence: the President has the powers after it. -/
theorem contests_return_to_normal (n : Nat) :
    run Phase.normal (List.replicate n [Event.othersDeclare, Event.presidentAble, Event.othersDeclare,
      Event.vote 0 435 0 100]).flatten = Phase.normal := by
  induction n with
  | zero => rfl
  | succ n ih => rw [List.replicate_succ, List.flatten_cons, run_append]; exact ih

/-- **The model sets no limit on the number of times.** After `n` such contests, for each `n`, Section 4 can be used
again. -/
theorem can_repeat_without_limit (n : Nat) :
    run Phase.normal ((List.replicate n [Event.othersDeclare, Event.presidentAble, Event.othersDeclare,
      Event.vote 0 435 0 100]).flatten ++ [Event.othersDeclare]) = Phase.declaredByOthers := by
  rw [run_append, contests_return_to_normal]; rfl

/-- After a vote of two thirds the President can declare again that no inability exists, and the clocks start again. -/
theorem president_can_ask_again : run (Phase.congress 3) [Event.vote 290 435 67 100, Event.presidentAble] = Phase.fourDays 0 := by decide

end Vidhan.US.Succession
