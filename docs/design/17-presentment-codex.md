The model should be a new module, `USC/Model/Presentment.lean`, under namespace `Vidhan.US.Presentment`. It should treat Article I §7 as a small decision procedure over an already-passed, already-presented bill, while keeping revenue origination and non-bill measures as separate clause-level definitions. The legally contested pocket-veto question remains an input.

## 1. Scope

Model these rules:

1. Revenue bills originate in the House.

   - `raisesRevenue` is an input; the model does not decide which bills count as revenue bills.
   - Quote the Senate’s power to propose or concur in amendments, but do not build a bill-amendment language here. That would duplicate the repository’s separate amendment machinery and requires a general legislative-process model.

2. A bill that passed both Houses triggers presentment.

   - Model passage as two Boolean inputs.
   - The outcome procedure begins only after presentment; it does not determine whether the Houses passed identical text.

3. Presidential signature or return with objections.

   - A return records elapsed calendar days but not the substance of the objections.
   - A signature is a causal path only if it occurs before the modeled ten-day window closes.

4. Override in constitutional order.

   - The House of origin votes first.
   - The other House votes second.
   - Both need two thirds under a caller-supplied denominator.
   - The denominator must be positive, and yes votes cannot exceed it.

5. Yeas, nays, objections, transmission, and journal entries.

   - Record these separately in `overrideProcedureComplies`.
   - Do not make them conditions of `overrideApproved`; the model should not claim that a recording defect necessarily prevents a bill from becoming law.

6. Ten days, Sundays excepted.

   - Presentation is calendar day zero and is not counted.
   - Whole calendar days after presentation are counted, except Sundays.
   - Return or signature on the tenth counted day is timely.
   - Depending on the weekday of presentment, the tenth counted day is 11 or 12 calendar days later.

7. No timely action.

   - With no adjournment that prevents return, the bill becomes law by lapse.
   - With such an adjournment, it does not become law.

8. Orders, resolutions, and votes.

   - If bicameral concurrence is necessary and the measure is not a question of adjournment, Article I §7 requires presentment.
   - Presidential approval or a two-thirds repassage clears the modeled Article I §7 condition.
   - Name the definition `otherMeasureClearsArticleI7`, not `takesEffect` or `isValid`.

Leave out:

- What counts as a “Bill for raising Revenue.”
- Whether two Houses passed identical text, enrollment, delivery mechanics, receipt time, and signatures’ authenticity.
- The contents or sufficiency of objections.
- Quorum, vacancies, abstentions, and the legally correct denominator for “two thirds of that House.”
- Whether failures to record objections, yeas and nays, or names invalidate an enactment.
- Hours and Gregorian dates; the model uses elapsed whole days plus a weekday.
- Federal holidays; only Sundays are excluded by the quoted words.
- Any rule deciding whether an intra-session, inter-session, or sine die adjournment “prevents” return.
- Whether all ten-day and pocket-veto rules also apply to orders, resolutions, and votes through “according to the Rules and Limitations.” Record that as an alternative reading.
- Court decisions, historical practice, and justiciability.

## 2. Data types and definitions

The module should begin with checked quotations such as:

```lean
import USC.Model

namespace Vidhan.US.Presentment

cite revenue_origin : a1_s7 at 17880621 says
  "All Bills for raising Revenue shall originate in the House of Representatives"

cite revenue_amendments : a1_s7 at 17880621 says
  "the Senate may propose or concur with Amendments as on other Bills"

cite bill_presentment : a1_s7 at 17880621 says
  "Every Bill which shall have passed the House of Representatives and the Senate, shall, before it become a Law, be presented to the President of the United States"

cite sign_bill : a1_s7 at 17880621 says
  "If he approve he shall sign it"

cite return_with_objections : a1_s7 at 17880621 says
  "if not he shall return it, with his Objections to that House in which it shall have originated"

cite first_override : a1_s7 at 17880621 says
  "If after such Reconsideration two thirds of that House shall agree to pass the Bill, it shall be sent, together with the Objections, to the other House"

cite second_override : a1_s7 at 17880621 says
  "if approved by two thirds of that House, it shall become a Law"

cite override_roll_call : a1_s7 at 17880621 says
  "the Votes of both Houses shall be determined by yeas and Nays"

cite override_names : a1_s7 at 17880621 says
  "the Names of the Persons voting for and against the Bill shall be entered on the Journal of each House respectively"

cite ten_days : a1_s7 at 17880621 says
  "If any Bill shall not be returned by the President within ten Days (Sundays excepted) after it shall have been presented to him, the Same shall be a Law, in like Manner as if he had signed it"

cite preventing_adjournment : a1_s7 at 17880621 says
  "unless the Congress by their Adjournment prevent its Return, in which Case it shall not be a Law"

cite other_measures : a1_s7 at 17880621 says
  "Every Order, Resolution, or Vote to which the Concurrence of the Senate and House of Representatives may be necessary (except on a question of Adjournment) shall be presented to the President of the United States"

cite other_measure_approval : a1_s7 at 17880621 says
  "before the Same shall take Effect, shall be approved by him"

cite other_measure_repassage : a1_s7 at 17880621 says
  "being disapproved by him, shall be repassed by two thirds of the Senate and House of Representatives"
```

### Core types

```lean
inductive Chamber where
  | house
  | senate
  deriving DecidableEq, Repr

def Chamber.other : Chamber → Chamber
  | .house => .senate
  | .senate => .house

inductive Weekday where
  | sunday
  | monday
  | tuesday
  | wednesday
  | thursday
  | friday
  | saturday
  deriving DecidableEq, Repr

def Weekday.next : Weekday → Weekday
  | .sunday => .monday
  | .monday => .tuesday
  | .tuesday => .wednesday
  | .wednesday => .thursday
  | .thursday => .friday
  | .friday => .saturday
  | .saturday => .sunday

structure ChamberVote where
  chamber : Chamber
  yes : Nat
  denominator : Nat
  yeasAndNays : Bool
  namesEntered : Bool
  deriving DecidableEq, Repr

structure OverrideAttempt where
  first : ChamberVote
  second : ChamberVote
  objectionsEntered : Bool
  sentWithObjections : Bool
  deriving DecidableEq, Repr

inductive PresidentialAction where
  | signed (elapsedCalendarDays : Nat)
  | returnedWithObjections (elapsedCalendarDays : Nat)
  | noAction
  deriving DecidableEq, Repr

inductive BillOutcome where
  | lawBySignature
  | lawByOverride
  | lawByLapse
  | notLawReturned
  | notLawPreventedReturn
  deriving DecidableEq, Repr

inductive OtherMeasureKind where
  | order
  | resolution
  | vote
  deriving DecidableEq, Repr
```

### Clause-level definitions

```lean
def revenueOriginOK (raisesRevenue : Bool) (origin : Chamber) : Bool :=
  !raisesRevenue || origin == .house

def billRequiresPresentment (passedHouse passedSenate : Bool) : Bool :=
  passedHouse && passedSenate

def otherMeasureRequiresPresentment
    (kind : OtherMeasureKind)
    (concurrenceNecessary questionOfAdjournment : Bool) : Bool :=
  match kind with
  | .order | .resolution | .vote =>
      concurrenceNecessary && !questionOfAdjournment
```

`raisesRevenue`, `concurrenceNecessary`, and `questionOfAdjournment` are classifications supplied by the caller. The model must not purport to decide them.

### Override definitions

```lean
def validTally (v : ChamberVote) : Bool :=
  decide (0 < v.denominator ∧ v.yes ≤ v.denominator)

def passesTwoThirds (v : ChamberVote) : Bool :=
  validTally v && decide (2 * v.denominator ≤ 3 * v.yes)

def overrideApproved (origin : Chamber) (a : OverrideAttempt) : Bool :=
  (a.first.chamber == origin) &&
  (a.second.chamber == origin.other) &&
  passesTwoThirds a.first &&
  passesTwoThirds a.second

def overrideProcedureComplies (origin : Chamber) (a : OverrideAttempt) : Bool :=
  overrideApproved origin a &&
  a.objectionsEntered &&
  a.sentWithObjections &&
  a.first.yeasAndNays &&
  a.first.namesEntered &&
  a.second.yeasAndNays &&
  a.second.namesEntered
```

Reading choices:

- `denominator` is an input. Alternatives are whole membership, members present, or votes cast.
- Exactly two thirds is enough, matching existing `twoThirds`.
- Chamber order is part of `overrideApproved`.
- Roll calls, names, objection entry, and transmission are modeled as procedural compliance but not as separate conditions of law. The alternative is to treat one or more of those defects as defeating the override.

### Ten-day definitions

```lean
def countedDaysAfter : Weekday → Nat → Nat
  | _, 0 => 0
  | w, n + 1 =>
      (if w.next == .sunday then 0 else 1) +
        countedDaysAfter w.next n

def tenDayDeadline : Weekday → Nat
  | .sunday => 11
  | .monday => 11
  | .tuesday => 11
  | .wednesday => 12
  | .thursday => 12
  | .friday => 12
  | .saturday => 12

def signaturePath (presented : Weekday) : PresidentialAction → Bool
  | .signed elapsed => decide (elapsed ≤ tenDayDeadline presented)
  | _ => false

def timelyReturn (presented : Weekday) : PresidentialAction → Bool
  | .returnedWithObjections elapsed =>
      decide (elapsed ≤ tenDayDeadline presented)
  | _ => false
```

Reading choices:

- Presentation day is excluded. Alternative: count it as day one.
- The tenth counted day is included. Alternative: require action before that day starts.
- Days are whole calendar days. Alternative: ten periods of 24 hours from receipt.
- A Sunday after presentation is skipped even if presentation itself was on Sunday.
- A late signature or return does not supply its named path; by then the lapse/prevented-return branch has resolved the bill.
- The model records no time of day, so “12 calendar days” is not necessarily twelve complete 24-hour periods.

### Outcome and path definitions

```lean
def overridePath
    (presented : Weekday)
    (action : PresidentialAction)
    (origin : Chamber)
    (attempt : OverrideAttempt) : Bool :=
  timelyReturn presented action && overrideApproved origin attempt

def lapsePath
    (presented : Weekday)
    (action : PresidentialAction)
    (preventsReturn : Bool) : Bool :=
  !signaturePath presented action &&
  !timelyReturn presented action &&
  !preventsReturn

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

def becomesLaw : BillOutcome → Bool
  | .lawBySignature | .lawByOverride | .lawByLapse => true
  | .notLawReturned | .notLawPreventedReturn => false
```

`preventsReturn` is deliberately a parameter. Neither the module nor its Python mirror may derive it from “intra-session,” “inter-session,” “sine die,” recess length, or any other adjournment label.

### Orders, resolutions, and votes

```lean
def otherMeasureClearsArticleI7
    (kind : OtherMeasureKind)
    (concurrenceNecessary questionOfAdjournment approved : Bool)
    (origin : Chamber)
    (attempt : OverrideAttempt) : Bool :=
  !otherMeasureRequiresPresentment kind concurrenceNecessary questionOfAdjournment ||
  approved ||
  overrideApproved origin attempt
```

This means only that Article I §7 adds no remaining presidential condition. It does not establish that the measure is otherwise valid or effective.

## 3. Ten general theorems

### 1. Outcomes are exhaustive

```lean
theorem outcomes_exhaustive (o : BillOutcome) :
    o = .lawBySignature ∨
    o = .lawByOverride ∨
    o = .lawByLapse ∨
    o = .notLawReturned ∨
    o = .notLawPreventedReturn := by
  cases o <;> simp
```

### 2. Outcomes are pairwise exclusive

```lean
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
```

The Python check should additionally demonstrate that all five constructors are reachable. That prevents a technically exhaustive type theorem from hiding dead branches in `outcomeOfPresentedBill`.

### 3. A presented bill becomes law by exactly the three modeled paths

```lean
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
  cases action <;>
    simp [outcomeOfPresentedBill, becomesLaw, signaturePath,
      timelyReturn, overridePath, lapsePath]
  all_goals
    split <;> simp_all [overrideApproved]
```

If elaboration produces additional Boolean branches, use `by_cases` on the elapsed comparison and on `overrideApproved ... = true`, then `simp_all`. Do not weaken the statement.

### 4. Override means valid two-thirds votes in constitutional order

```lean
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
  simp [overrideApproved, passesTwoThirds, validTally, twoThirds]
```

If `simp` does not rewrite a Boolean equality, first use `rw [Bool.and_eq_true]` repeatedly.

### 5. Revenue origination

```lean
theorem revenue_origin_iff (origin : Chamber) :
    revenueOriginOK true origin = true ↔ origin = .house := by
  cases origin <;> decide
```

### 6. Bicameral passage triggers bill presentment

```lean
theorem bill_presentment_iff (passedHouse passedSenate : Bool) :
    billRequiresPresentment passedHouse passedSenate = true ↔
      passedHouse = true ∧ passedSenate = true := by
  cases passedHouse <;> cases passedSenate <;> decide
```

### 7. The adjournment-question exception is exact

```lean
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
```

### 8. The table reaches ten counted days at its boundary

```lean
theorem ten_day_deadline_boundary (w : Weekday) :
    countedDaysAfter w (tenDayDeadline w - 1) = 9 ∧
    countedDaysAfter w (tenDayDeadline w) = 10 := by
  cases w <;> decide
```

This is stronger and less misleading than proving only that the final count is ten.

### 9. The maximum is twelve calendar days

```lean
theorem maximum_calendar_deadline :
    tenDayDeadline .wednesday = 12 ∧
    (∀ w : Weekday, tenDayDeadline w ≤ 12) := by
  constructor
  · decide
  · intro w
    cases w <;> decide
```

The exact table is:

| Presented on | Tenth non-Sunday day is |
|---|---:|
| Sunday–Tuesday | 11 calendar days later |
| Wednesday–Saturday | 12 calendar days later |

The tour copy should say “the automatic-law boundary can be twelve calendar days after presentment,” not “the President always has twelve days.”

### 10. The obvious ten-calendar-day reading is false in this model

```lean
theorem not_always_ten_calendar_days :
    ¬ (∀ w : Weekday, tenDayDeadline w = 10) := by
  intro h
  have hw := h Weekday.wednesday
  decide at hw
```

This is the slice-07-style sanity theorem: it states the tempting false claim explicitly and refutes it with a concrete weekday.

### Vacuity checks

The acceptance file should require the Python checks to demonstrate:

- All five `BillOutcome` constructors are reachable.
- Each of the three law paths is reachable.
- Failed-first-vote, failed-second-vote, wrong-first-House, and wrong-second-House cases exist.
- `preventsReturn = true` and `false` both occur with no timely action.
- Exact two-thirds and one-vote-short cases both occur.
- All seven weekdays occur.
- The counterexample to “always ten calendar days” is Wednesday, not an empty domain.

## 4. Oracle grid

All proposed definitions are directly executable. None needs a registry exclusion.

Use stable JSON tags for `Weekday`, `Chamber`, `PresidentialAction`, `BillOutcome`, and `OtherMeasureKind`; do not serialize `Repr`.

Suggested grids:

| Definitions | Grid |
|---|---|
| `Chamber.other` | Both chambers: 2 rows |
| `Weekday.next`, `tenDayDeadline` | All weekdays: 7 rows each |
| `countedDaysAfter` | 7 weekdays × elapsed `0…14`: 105 rows |
| `revenueOriginOK` | 2 revenue flags × 2 origins: 4 rows |
| `billRequiresPresentment` | 2 × 2 passage flags: 4 rows |
| `otherMeasureRequiresPresentment` | 3 kinds × 2 concurrence flags × 2 adjournment flags: 12 rows |
| `validTally`, `passesTwoThirds` | `(yes, denominator)` in `0…4 × 0…4`, plus `(66,100)`, `(67,100)`, `(68,100)`, `(289,435)`, `(290,435)`, `(291,435)` |
| `overrideApproved` | Both origins; both chamber labels for each vote; cross-product of the tally grid; record flags fixed true |
| `overrideProcedureComplies` | Passing baseline plus each of its six recording flags individually false; one-vote-short and wrong-order cases, for both origins |
| `signaturePath`, `timelyReturn` | All weekdays; `noAction`; signed and returned actions with elapsed `0…14` |
| `overridePath` | All weekdays/actions against a curated set containing pass, first-fail, second-fail, and both wrong-order attempts |
| `lapsePath` | All weekdays/actions × both `preventsReturn` values |
| `outcomeOfPresentedBill`, `becomesLaw` | All weekdays/actions × both `preventsReturn` values × both origins × the curated attempt set |
| `otherMeasureClearsArticleI7` | 3 kinds × all three Boolean inputs × both origins × curated attempts |

The full cross-product for `overrideApproved` is approximately 7,700 rows with the proposed tally grid. The entire addition should remain well below 20,000 rows, reasonable beside the existing 76,607-row oracle.

In `tools/cases.py`:

- Add `USC/Model/Presentment.lean` to `FILES`.
- Add independent Python mirrors for every definition.
- Add domains such as `WEEKDAYS`, `PRESENTMENT_ACTIONS`, `PRESENTMENT_TALLIES`, and `PRESENTMENT_ATTEMPTS` to `DOMAIN_NAMES`.
- Add one `ARITH` entry per theorem.
- Add every definition to `DEFINITIONS` as `differential`.
- Generate the manifest with `python3 tools/cases.py --write-manifest`; do not edit `data/model_checks.json` manually.

## 5. Slice plan

Each slice should use an empty the stage file for its final gate.

### P1 — Article I §7 surface

Files:

- `USC/Model/Presentment.lean`
- `USC/Models.lean`
- `tools/cases.py`
- `data/model_cites.json`
- `data/statements.json`
- `data/pins.json`

Work:

- Add all citations, inductives, and structures.
- Add no substantive `def` or theorem yet.
- Import the module and add it to `tools/cases.py`.

Acceptance:

- Every citation is found in `a1_s7` on `17880621`.
- `USC.Model.Presentment` is imported by `USC.Models`.
- The audit sees the module.
- No definition registry change is needed yet.

Commands:

```sh
python3 tools/cases.py --write
python3 tools/statements.py --write
python3 tools/pins.py --write
python3 tools/cases.py
lake build --wfail
lake env lean -DwarningAsError=true Audit.lean
bash tools/audit.sh
`tools/verify.sh`
```

### P2 — Revenue, votes, override, and other measures

Files:

- `USC/Model/Presentment.lean`
- `ModelOracle.lean`
- `tools/model_correspondence.py`
- `tools/cases.py`
- `data/model_checks.json`
- `data/pins.json`

Work:

- Add the clause-level, tally, override, procedural-compliance, and other-measure definitions.
- Add oracle rows, mirrors, and registry entries.

Acceptance:

- Every new definition is classified `differential`.
- Wrong-order and threshold-boundary rows are present.
- `overrideApproved` does not read journal or roll-call fields.
- `overrideProcedureComplies` does read all six procedural fields.

Commands:

```sh
python3 tools/cases.py --write-manifest
python3 tools/pins.py --write
bash tools/all.sh
lake build --wfail model-oracle
tmp=$(mktemp)
lake exe model-oracle "$tmp"
python3 tools/model_correspondence.py "$tmp"
rm -f "$tmp"
`tools/verify.sh`
```

### P3 — Calendar and bill outcome definitions

Files: same as P2.

Work:

- Add weekday counting, deadline, action/path, outcome, and `becomesLaw` definitions.
- Extend both oracle implementations and the registry.

Acceptance:

- All seven weekdays and elapsed values around 10, 11, and 12 are in the grid.
- All five outcomes appear in the oracle output.
- `preventsReturn` is an input only; no adjournment classification computes it.
- Path definitions do not call `outcomeOfPresentedBill`.

Commands: same as P2, plus:

```sh
python3 tools/statements.py --check
bash tools/audit.sh
```

### P4 — Calendar theorems

Files:

- `USC/Model/Presentment.lean`
- `tools/cases.py`
- `data/model_checks.json`
- `data/statements.json`
- `data/pins.json`
- `reports/lean-build.md`

Add:

- `ten_day_deadline_boundary`
- `maximum_calendar_deadline`
- `not_always_ten_calendar_days`

Acceptance:

- Python enumerates all seven weekdays.
- The false claim has the explicit Wednesday counterexample.
- The manifest describes the exact finite bounds.
- Only additions appear for the new module in `data/statements.json`.

Commands:

```sh
python3 tools/cases.py --write-manifest
python3 tools/statements.py --write
python3 tools/pins.py --write
python3 tools/cases.py
lake build --wfail
bash tools/audit.sh
`tools/verify.sh`
```

### P5 — Clause and override theorems

Add:

- `override_approved_iff`
- `revenue_origin_iff`
- `bill_presentment_iff`
- `other_measure_presentment_iff`

Use the same files and commands as P4.

Acceptance must require tests for both origins, both chamber orders, exact threshold, one short, zero denominator, and `yes > denominator`.

### P6 — Outcome theorems

Add:

- `outcomes_exhaustive`
- `outcomes_exclusive`
- `law_iff_three_paths`

Acceptance:

- The direct path predicates may not mention `BillOutcome` or `outcomeOfPresentedBill`.
- Python independently computes the outcome and the three predicates.
- Every outcome and every law path has a witness.
- Late return, late signature, timely failed override, and both values of `preventsReturn` are tested.

Use the P4 commands.

### P7 — Reading and faithfulness record

Files:

- `docs/model-readings.md`
- `reports/faithfulness-v1.md`
- `README.md`
- `REPRODUCING.md`
- `reports/lean-build.md`
- doc comments in `USC/Model/Presentment.lean`

Acceptance:

- Every substantive definition has Words, Model, Inputs, Choice with alternative, Omits, Kind of claim, and dependent theorems.
- The summary table includes the new module and has no undisclosed choices.
- The faithfulness report records the day-count, denominator, procedural-defect, late-action, ORV, and pocket-veto choices.
- README counts come from tools, not hand calculation.
- No statement or definition changes in this slice.

Commands:

```sh
python3 tools/statements.py --check
bash tools/all.sh
lake build --wfail
bash tools/audit.sh
`tools/verify.sh`
```

### P8 — Prewire the tour control

Files:

- `site/app.js`
- `tools/tour.py`
- `tools/tour_controls.mjs`
- generated `site/index.html`

Work:

- Add a generic `presentment` weekday selector that reads all values from story facts.
- Do not add the story yet.

Acceptance:

- Existing five stories are unchanged.
- The dormant handler introduces no hard-coded constitutional fact.
- Existing control and page checks still pass.

### P9 — Add the tour story

This story is worth adding: the 11/12-day result is surprising, accessible, and proved for every weekday.

Files:

- `data/tour.json`
- `tools/tour.py`
- `data/pins.json`
- generated `site/index.html`

Suggested title:

> Why “ten Days” can mean twelve calendar days

The theorem list should include:

- `Presentment.ten_day_deadline_boundary`
- `Presentment.maximum_calendar_deadline`
- `Presentment.not_always_ten_calendar_days`
- `Presentment.law_iff_three_paths`

The Do-not-conclude box must say:

- The model excludes the presentation day, counts whole days, and skips only Sundays.
- Twelve is a maximum over weekdays, not the result for every presentation.
- The model omits time of day.
- It does not decide whether any particular adjournment prevents return.
- It makes no conclusion about intra-session versus sine die adjournments or judicial doctrine.

Acceptance:

- The sixth story’s facts come from the Python mirrors.
- The weekday selector agrees on all seven weekdays.
- Every theorem and quote resolves through the existing manifests.
- Deleting the pocket-veto caution makes `tools/tour.py --selftest` fail.

Commands:

```sh
python3 tools/tour.py
python3 tools/tour.py --selftest
python3 site/build.py
python3 tools/tour.py --page
node tools/tour_controls.mjs
python3 tools/pins.py --write
bash tools/all.sh
`tools/verify.sh`
```

## 6. Risks and acceptance blockers

| Risk | Required blocker |
|---|---|
| “Exclusive and exhaustive” proved only as `∃! o, f x = o`, which is true of every function | Require explicit constructor enumeration, pairwise inequalities, and Python reachability of all five outcomes |
| The three paths are defined by inspecting `billOutcome`, making `law_iff_three_paths` tautological | Acceptance rejects any path definition mentioning `BillOutcome` or `outcomeOfPresentedBill` |
| A malformed vote such as 3 of 1 overrides | `validTally` requires positive denominator and `yes ≤ denominator`; test zero and over-denominator cases |
| “Two thirds of that House” silently becomes whole membership | Denominator remains an input; docs name present-members and votes-cast alternatives |
| Journal or roll-call failures are silently treated as invalidating a law | Keep `overrideApproved` separate from `overrideProcedureComplies`; acceptance checks field dependencies |
| The second House votes first, or the same House votes twice | Oracle and Python grids include both wrong-order cases |
| Presentation day or Sunday is counted incorrectly | Test all seven weekdays and deadline−1/deadline/deadline+1 |
| “Ten Days” is reported as ten calendar days | Require the maximum theorem and the explicit negated sanity theorem |
| “Twelve days” is reported as universal or as twelve full 24-hour periods | Tour caution and model-reading entry must state maximum, weekday dependence, and omission of time of day |
| The model decides the pocket-veto controversy | `preventsReturn` must remain a Boolean parameter; acceptance rejects an intra-session/sine-die classifier |
| Late signature is still called the signature path | Test signed actions immediately before, on, and after the deadline |
| `otherMeasureClearsArticleI7` is described as general validity | Acceptance rejects names or prose saying `valid`, `law`, or `takesEffect` without the qualification “Article I §7 condition” |
| Revenue classification is presented as decided by Lean | `raisesRevenue` remains an input and the docs explicitly say classification is omitted |
| New theorems lack independent checks | `tools/cases.py` coverage, generated manifest equality, and exact theorem count must pass |
| New definitions escape differential testing | Fail-closed registry scan must classify every new `def`; mutation of any new definition must make the comparator fail |
| A statement is weakened to make Lean compile | `data/statements.json` is updated only with `python3 tools/statements.py --write`; the acceptance review compares the statement diff |
| The new module escapes the axiom audit | Raw `Audit.lean` output must list `USC.Model.Presentment`, then `bash tools/audit.sh` and the full gate must pass |

No files were edited.