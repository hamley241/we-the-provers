import USC.Text
import USC.Model
/-!
# Bills, the veto and the ten days: Article I, Section 7

The model reads Article I, Section 7 as a small decision procedure over a bill
that both Houses passed and that was presented to the President. Revenue
origination and the orders, resolutions and votes are separate rules at the
level of the clause. Whether an adjournment of Congress prevents the return of a
bill is an input: the model does not decide it.

This part has the quotations, the types, the rules at the level of the clause, the override, the ten days, the
outcome of a bill and the orders, resolutions and votes.

The model leaves out:

- what counts as a "Bill for raising Revenue";
- whether the two Houses passed identical text, enrollment, delivery, the time of
  receipt and the authenticity of signatures;
- the contents or sufficiency of the objections;
- quorum, vacancies, abstentions, and the correct denominator for "two thirds of
  that House";
- whether a failure to record the objections, the yeas and nays, or the names
  makes an enactment invalid;
- hours and calendar dates: the model uses whole elapsed days and a weekday;
- federal holidays: the quoted words except only Sundays;
- a rule that decides whether an adjournment within a session, between sessions,
  or sine die "prevents" the return;
- whether the ten-day rule and the pocket veto also apply to orders, resolutions
  and votes through "according to the Rules and Limitations" (an alternative
  reading);
- court decisions, historical practice and justiciability.

The model does not say that a rule is good or bad.
-/

namespace Vidhan.US.Presentment

/-! ## The words -/

cite revenue_origin : a1_s7 at 17880621 says "All Bills for raising Revenue shall originate in the House of Representatives"
cite revenue_amendments : a1_s7 at 17880621 says "the Senate may propose or concur with Amendments as on other Bills"
cite bill_presentment : a1_s7 at 17880621 says "Every Bill which shall have passed the House of Representatives and the Senate, shall, before it become a Law, be presented to the President of the United States"
cite sign_bill : a1_s7 at 17880621 says "If he approve he shall sign it"
cite return_with_objections : a1_s7 at 17880621 says "if not he shall return it, with his Objections to that House in which it shall have originated"
cite first_override : a1_s7 at 17880621 says "If after such Reconsideration two thirds of that House shall agree to pass the Bill, it shall be sent, together with the Objections, to the other House"
cite second_override : a1_s7 at 17880621 says "if approved by two thirds of that House, it shall become a Law"
cite override_roll_call : a1_s7 at 17880621 says "the Votes of both Houses shall be determined by yeas and Nays"
cite override_names : a1_s7 at 17880621 says "the Names of the Persons voting for and against the Bill shall be entered on the Journal of each House respectively"
cite ten_days : a1_s7 at 17880621 says "If any Bill shall not be returned by the President within ten Days (Sundays excepted) after it shall have been presented to him, the Same shall be a Law, in like Manner as if he had signed it"
cite preventing_adjournment : a1_s7 at 17880621 says "unless the Congress by their Adjournment prevent its Return, in which Case it shall not be a Law"
cite other_measures : a1_s7 at 17880621 says "Every Order, Resolution, or Vote to which the Concurrence of the Senate and House of Representatives may be necessary (except on a question of Adjournment) shall be presented to the President of the United States"
cite other_measure_approval : a1_s7 at 17880621 says "before the Same shall take Effect, shall be approved by him"
cite other_measure_repassage : a1_s7 at 17880621 says "being disapproved by him, shall be repassed by two thirds of the Senate and House of Representatives"

/-! ## The types -/

/-- The two Houses of Congress. -/
inductive Chamber where
  | house
  | senate
  deriving DecidableEq, Repr

/-- The days of the week. Only Sundays are excepted from the ten days. -/
inductive Weekday where
  | sunday
  | monday
  | tuesday
  | wednesday
  | thursday
  | friday
  | saturday
  deriving DecidableEq, Repr

/-- The vote of one House on a returned bill. The denominator is an input: the model does not say what "two thirds of
that House" counts. -/
structure ChamberVote where
  chamber : Chamber
  yes : Nat
  denominator : Nat
  yeasAndNays : Bool
  namesEntered : Bool
  deriving DecidableEq, Repr

/-- An attempt to pass a returned bill over the objections: the House of origin votes first, the other House second. -/
structure OverrideAttempt where
  first : ChamberVote
  second : ChamberVote
  objectionsEntered : Bool
  sentWithObjections : Bool
  deriving DecidableEq, Repr

/-- What the President does with a presented bill, with the whole calendar days after presentment.
`noAction` is the end of the ten days with no signature and no return. The outcome of the model is the final one:
it has no "pending" outcome for a day within the ten days. The other reading gives the state of the bill on each day
(deviation DEV-09 in `data/deviations.json`; found by the blind fidelity pass, E48). -/
inductive PresidentialAction where
  | signed (elapsedCalendarDays : Nat)
  | returnedWithObjections (elapsedCalendarDays : Nat)
  | noAction
  deriving DecidableEq, Repr

/-- The five outcomes for a presented bill. -/
inductive BillOutcome where
  | lawBySignature
  | lawByOverride
  | lawByLapse
  | notLawReturned
  | notLawPreventedReturn
  deriving DecidableEq, Repr

/-- The three kinds of measure, other than a bill, that the second paragraph names. -/
inductive OtherMeasureKind where
  | order
  | resolution
  | vote
  deriving DecidableEq, Repr

/-- The other House. -/
def Chamber.other : Chamber → Chamber
  | .house => .senate
  | .senate => .house

/-- The day after. -/
def Weekday.next : Weekday → Weekday
  | .sunday => .monday
  | .monday => .tuesday
  | .tuesday => .wednesday
  | .wednesday => .thursday
  | .thursday => .friday
  | .friday => .saturday
  | .saturday => .sunday

/-! ## The rules at the level of the clause -/

/-- A bill obeys the origination rule if it does not raise revenue or it originated in the House. Whether a bill
is one "for raising Revenue" is an input from the caller: the model does not decide it. The Senate amendments that
`revenue_amendments` permits do not change the House of origin. -/
def revenueOriginOK (raisesRevenue : Bool) (origin : Chamber) : Bool :=
  !raisesRevenue || origin == .house

/-- A bill must be presented to the President when it has passed both Houses. Identical text and enrollment are
not modeled. -/
def billRequiresPresentment (passedHouse passedSenate : Bool) : Bool :=
  passedHouse && passedSenate

/-- An order, resolution or vote must be presented when the concurrence of both Houses is necessary and it is not on
a question of adjournment. Both conditions are inputs from the caller: the model does not decide when concurrence is
"necessary" or what is a "question of Adjournment". The three kinds have the same rule. -/
def otherMeasureRequiresPresentment
    (kind : OtherMeasureKind)
    (concurrenceNecessary questionOfAdjournment : Bool) : Bool :=
  match kind with
  | .order | .resolution | .vote =>
      concurrenceNecessary && !questionOfAdjournment

/-! ## The override -/

/-- A tally is valid if its denominator is not zero and the yes votes are not more than the denominator.

Reading choice: the denominator is an input. The alternatives are the whole membership, the members present, or the
votes cast. -/
def validTally (v : ChamberVote) : Bool :=
  decide (0 < v.denominator ∧ v.yes ≤ v.denominator)

/-- A valid tally with at least two thirds yes.

Reading choice: exactly two thirds is enough, as in `twoThirds`. The alternative is to need more than two thirds. -/
def passesTwoThirds (v : ChamberVote) : Bool :=
  validTally v && decide (2 * v.denominator ≤ 3 * v.yes)

/-- The override is approved if the House of origin votes first, the other House votes second, and each vote has two
thirds. It does not read the yeas and nays, the names in the Journal, the entry of the objections, or the sending
with the objections.

Reading choices:
- the order of the Houses is part of the approval; the alternative is to accept the two votes in any order;
- the records of `override_roll_call`, `override_names` and the objections are procedure, not conditions of law
  (see `overrideProcedureComplies`); the alternative is that one or more defects of the record defeat the
  override. -/
def overrideApproved (origin : Chamber) (a : OverrideAttempt) : Bool :=
  (a.first.chamber == origin) &&
  (a.second.chamber == origin.other) &&
  passesTwoThirds a.first &&
  passesTwoThirds a.second

/-- The approved override with all of its records: the objections entered and sent, and in each House the yeas and
nays and the names entered on the Journal.

Reading choice: this is procedural compliance only; `overrideApproved`, not this, decides the override in this
model. The alternative reading makes this the condition of law. -/
def overrideProcedureComplies (origin : Chamber) (a : OverrideAttempt) : Bool :=
  overrideApproved origin a &&
  a.objectionsEntered &&
  a.sentWithObjections &&
  a.first.yeasAndNays &&
  a.first.namesEntered &&
  a.second.yeasAndNays &&
  a.second.namesEntered

/-! ## The ten days -/

/-- The counted days in the `n` whole calendar days after a bill was presented on weekday `w`: each day after
presentment counts unless it is a Sunday (`ten_days`).

Reading choices:
- the day of presentment is not counted; the alternative counts it as day one;
- a Sunday after presentment is skipped, also when the bill was presented on a Sunday;
- days are whole calendar days; the alternative is ten periods of 24 hours from the time of receipt, which the model
  cannot state because it records no time of day. -/
def countedDaysAfter : Weekday → Nat → Nat
  | _, 0 => 0
  | w, n + 1 =>
      (if w.next == .sunday then 0 else 1) +
        countedDaysAfter w.next n

/-- The last whole calendar day after presentment that is still "within ten Days (Sundays excepted)": the day on
which `countedDaysAfter` first reaches ten. It is 11 when one Sunday falls in the period and 12 when two Sundays fall
in it.

Reading choices:
- the tenth counted day is included; the alternative requires the action before that day starts;
- "12 calendar days" is a count of whole days, not of twelve complete periods of 24 hours. -/
def tenDayDeadline : Weekday → Nat
  | .sunday => 11
  | .monday => 11
  | .tuesday => 11
  | .wednesday => 12
  | .thursday => 12
  | .friday => 12
  | .saturday => 12

/-- The bill takes the path of signature if the President signed it (`sign_bill`) by the deadline.

Reading choice: a late signature does not give this path; by then the ten days have run and the path of lapse or of
a prevented return decided the bill. The alternative gives effect to a signature at any time. -/
def signaturePath (presented : Weekday) : PresidentialAction → Bool
  | .signed elapsed => decide (elapsed ≤ tenDayDeadline presented)
  | _ => false

/-- The President returned the bill with objections (`return_with_objections`) by the deadline.

Reading choice: a late return is not a return "within ten Days"; it does not stop the lapse. The alternative lets a
late return still start a reconsideration. -/
def timelyReturn (presented : Weekday) : PresidentialAction → Bool
  | .returnedWithObjections elapsed =>
      decide (elapsed ≤ tenDayDeadline presented)
  | _ => false

/-! ## The outcome of a bill -/

/-- The bill takes the path of override if it was returned in time and the override was approved (`first_override`,
`second_override`). The records of the override do not count here (see `overrideApproved`). -/
def overridePath
    (presented : Weekday)
    (action : PresidentialAction)
    (origin : Chamber)
    (attempt : OverrideAttempt) : Bool :=
  timelyReturn presented action && overrideApproved origin attempt

/-- The bill takes the path of lapse (`ten_days`) if it was neither signed nor returned in time and the adjournment
of Congress did not prevent its return (`preventing_adjournment`).

`preventsReturn` is an input. The model does not decide which adjournment, within a session, between sessions or
sine die, prevents the return; nothing in this model computes it. -/
def lapsePath
    (presented : Weekday)
    (action : PresidentialAction)
    (preventsReturn : Bool) : Bool :=
  !signaturePath presented action &&
  !timelyReturn presented action &&
  !preventsReturn

/-- The outcome of a presented bill: a signature in time, else a return in time with or without an approved override,
else a prevented return, else a lapse.

Reading choices:
- `preventsReturn` is an input, as in `lapsePath`; the model does not decide which adjournment prevents the return;
- `preventsReturn` is read only when the bill was neither signed nor returned in time; the alternative lets an
  adjournment defeat a bill that was signed in time, and also lets an adjournment prevent a return that was
  attempted within the ten days (the return to a House not in session, the "protective return" question; see the
  Omits of `timelyReturn` in `docs/model-readings.md`);
- the override uses `overrideApproved`, not `overrideProcedureComplies`; the alternative makes a defect of the record
  defeat the override. -/
def outcomeOfPresentedBill
    (presented : Weekday)
    (action : PresidentialAction)
    (preventsReturn : Bool)
    (origin : Chamber)
    (attempt : OverrideAttempt) : BillOutcome :=
  if signaturePath presented action then
    .lawBySignature
  else if timelyReturn presented action then
    if overrideApproved origin attempt then
      .lawByOverride
    else
      .notLawReturned
  else if preventsReturn then
    .notLawPreventedReturn
  else
    .lawByLapse

/-- Three outcomes make the bill a law; the other two do not. -/
def becomesLaw : BillOutcome → Bool
  | .lawBySignature | .lawByOverride | .lawByLapse => true
  | .notLawReturned | .notLawPreventedReturn => false

/-! ## Orders, resolutions and votes -/

/-- An order, resolution or vote clears Article I, Section 7 if it does not need presentment, or the President
approved it, or the President disapproved it and it was repassed by two thirds as for an override
(`other_measure_repassage`: "being disapproved by him, shall be repassed by two thirds"). The path of repassage needs
a disapproval: the words give the repassage only after one. The three Booleans are independent inputs; `approved`
and `disapproved` both `true` is harmless, because approval already clears. (Before 2026-12-13 the path of repassage
needed no disapproval; the blind fidelity pass found it: branch `fidelity-pilot`, `reports/fidelity-full.md`, E49.)

This is only the condition of Article I, Section 7: `true` means that this section adds no remaining presidential
condition. It does not say that the measure is valid or that it takes effect.

Reading choices:
- a repassage is read with the rules of `overrideApproved`: the House of origin first, then the other House, with
  the same denominator and the same records left out; the alternative is to accept the two Houses in any order;
- the ten days and the pocket veto do not apply here; the alternative applies them through "according to the Rules
  and Limitations prescribed in the Case of a Bill". -/
def otherMeasureClearsArticleI7
    (kind : OtherMeasureKind)
    (concurrenceNecessary questionOfAdjournment approved disapproved : Bool)
    (origin : Chamber)
    (attempt : OverrideAttempt) : Bool :=
  !otherMeasureRequiresPresentment kind concurrenceNecessary questionOfAdjournment ||
  approved ||
  (disapproved && overrideApproved origin attempt)

/-! ## The ten days: theorems -/

/-- The deadline is the day on which the count reaches ten: the day before it has nine counted days. -/
theorem ten_day_deadline_boundary (w : Weekday) :
    countedDaysAfter w (tenDayDeadline w - 1) = 9 ∧
    countedDaysAfter w (tenDayDeadline w) = 10 := by
  cases w <;> decide

/-- The deadline is at most twelve calendar days after presentment, and it is twelve for a bill presented on a
Wednesday. -/
theorem maximum_calendar_deadline :
    tenDayDeadline .wednesday = 12 ∧
    (∀ w : Weekday, tenDayDeadline w ≤ 12) := by
  constructor
  · decide
  · intro w
    cases w <;> decide

/-- The tempting reading "always ten calendar days" is false in this model: Wednesday is a counterexample. -/
theorem not_always_ten_calendar_days :
    ¬ (∀ w : Weekday, tenDayDeadline w = 10) := by
  intro h
  exact absurd (h Weekday.wednesday) (by decide)

/-! ## The clause and the override: theorems -/

/-- The override is approved exactly when the House of origin votes first, the other House second, and each tally is
valid and has two thirds (`twoThirds` of `USC/Model.lean`). -/
theorem override_approved_iff
    (origin : Chamber) (a : OverrideAttempt) :
    overrideApproved origin a = true ↔
      a.first.chamber = origin ∧
      a.second.chamber = origin.other ∧
      0 < a.first.denominator ∧
      a.first.yes ≤ a.first.denominator ∧
      twoThirds a.first.yes a.first.denominator ∧
      0 < a.second.denominator ∧
      a.second.yes ≤ a.second.denominator ∧
      twoThirds a.second.yes a.second.denominator := by
  unfold overrideApproved passesTwoThirds validTally twoThirds
  simp only [Bool.and_eq_true, beq_iff_eq, decide_eq_true_eq, and_assoc]

/-- A bill for raising revenue obeys the origination rule exactly when it originated in the House. -/
theorem revenue_origin_iff (origin : Chamber) :
    revenueOriginOK true origin = true ↔ origin = .house := by
  cases origin <;> decide

/-- A bill must be presented exactly when both Houses passed it. -/
theorem bill_presentment_iff (passedHouse passedSenate : Bool) :
    billRequiresPresentment passedHouse passedSenate = true ↔
      passedHouse = true ∧ passedSenate = true := by
  cases passedHouse <;> cases passedSenate <;> decide

/-- An order, resolution or vote must be presented exactly when concurrence is necessary and it is not on a question
of adjournment. -/
theorem other_measure_presentment_iff
    (kind : OtherMeasureKind)
    (concurrenceNecessary questionOfAdjournment : Bool) :
    otherMeasureRequiresPresentment
        kind concurrenceNecessary questionOfAdjournment = true ↔
      concurrenceNecessary = true ∧ questionOfAdjournment = false := by
  cases kind <;>
    cases concurrenceNecessary <;>
    cases questionOfAdjournment <;>
    decide

/-- **A repassage alone does not clear (fidelity E49).** An order, resolution or vote that needs presentment, that
the President did not approve and did not disapprove, does not clear Article I, Section 7, whatever the votes of the
repassage: the words give the repassage only "being disapproved by him" (`other_measure_repassage`). -/
theorem repassage_needs_disapproval
    (kind : OtherMeasureKind) (origin : Chamber) (attempt : OverrideAttempt) :
    otherMeasureClearsArticleI7 kind true false false false origin attempt = false := by
  cases kind <;> rfl

/-! ## The outcome of a bill: theorems -/

/-- Each outcome is one of the five outcomes. -/
theorem outcomes_exhaustive (o : BillOutcome) :
    o = .lawBySignature ∨
    o = .lawByOverride ∨
    o = .lawByLapse ∨
    o = .notLawReturned ∨
    o = .notLawPreventedReturn := by
  cases o <;> simp

/-- The five outcomes are different from each other. -/
theorem outcomes_exclusive :
    BillOutcome.lawBySignature ≠ .lawByOverride ∧
    BillOutcome.lawBySignature ≠ .lawByLapse ∧
    BillOutcome.lawBySignature ≠ .notLawReturned ∧
    BillOutcome.lawBySignature ≠ .notLawPreventedReturn ∧
    BillOutcome.lawByOverride ≠ .lawByLapse ∧
    BillOutcome.lawByOverride ≠ .notLawReturned ∧
    BillOutcome.lawByOverride ≠ .notLawPreventedReturn ∧
    BillOutcome.lawByLapse ≠ .notLawReturned ∧
    BillOutcome.lawByLapse ≠ .notLawPreventedReturn ∧
    BillOutcome.notLawReturned ≠ .notLawPreventedReturn := by
  decide

/-- A presented bill becomes a law exactly when it takes the path of signature, of override or of lapse. The three
paths do not read `BillOutcome` or `outcomeOfPresentedBill`. -/
theorem law_iff_three_paths
    (presented : Weekday)
    (action : PresidentialAction)
    (preventsReturn : Bool)
    (origin : Chamber)
    (attempt : OverrideAttempt) :
    becomesLaw
        (outcomeOfPresentedBill presented action preventsReturn origin attempt) = true ↔
      signaturePath presented action = true ∨
      overridePath presented action origin attempt = true ∨
      lapsePath presented action preventsReturn = true := by
  unfold outcomeOfPresentedBill overridePath lapsePath
  cases signaturePath presented action <;>
    cases timelyReturn presented action <;>
    cases overrideApproved origin attempt <;>
    cases preventsReturn <;>
    simp [becomesLaw]

end Vidhan.US.Presentment
