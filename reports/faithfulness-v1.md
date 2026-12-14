# Faithfulness audit, version 1: are the models good readings of the words?

- **Date:** 2026-12-11 (slices 10a and 10b).
- **Who reviewed:** the doer of slices 10a and 10b (an AI agent), and the harness reviewer (an AI agent) of each slice.
  No human legal expert has reviewed these readings yet. A review by a third provider is planned.
- **Scope:** each definition that encodes a rule in `USC/Model.lean`, `USC/Model/Succession.lean`,
  `USC/Model/Elections.lean`, `USC/Model/Entrenchment.lean`, `USC/Model/Apportionment.lean`, `USC/Model/Sunsets.lean`
  and `USC/Model/Ribbon.lean`; since slice 17f also `USC/Model/Presentment.lean` (rows 30 to 40). The entries are in
  `docs/model-readings.md`.

## Method

1. Read each definition and its doc comment, and the words that it reads (its `cite`, or the provision in
   `data/provisions.json` when there is no `cite`).
2. Write down each choice of reading that the words do not force, with the other plausible readings, and mark it
   `stated` (a Lean comment states it) or `undisclosed`.
3. Look for a comment that claims more than the model, and for a case that the words cover and the model gets wrong.
4. For each finding, add or extend a Lean doc comment, or defer it with a reason, or propose a future change.
5. Check that only comments changed: `python3 tools/statements.py --check` passes with no `--write` (the fingerprint
   leaves out comments), and the gate builds all targets with no warning.

The Lean kernel checks the step from the definitions to the theorems. This audit is about the step from the words to
the definitions; nothing mechanical checks that step. No legal source was fetched in these slices: historical days
come from the data files that are named in the entries.

## Findings and dispositions

"Disclosed" means that a Lean doc comment now states the choice and names the alternative ("since slice 10a" or
"since slice 10b" in `docs/model-readings.md`).

### Undisclosed choices

| # | Definition | Finding | Disposition |
|---|---|---|---|
| 1 | `twoThirds` | exactly two thirds is enough; the denominator of the Houses (whole membership in the examples vs. present, votes given) | disclosed (10a) |
| 2 | `threeFourths` | exactly three fourths is enough; no rescission | disclosed (10a) |
| 3 | `majority` | the denominator comes from the words of each rule (vs. votes given) | disclosed (10a) |
| 4 | `electors` | Electors entitled, not appointed | disclosed (10a) |
| 5 | `maxElections`, `tenure` | "more than two years" is strict; uniform years and full terms; only the path by election | disclosed (10a) |
| 6 | `minAge` | the time of the age test is not modeled | disclosed (10a) |
| 7 | `Succession.confirmed`, `afterVote` | the denominator is the votes given (vs. present, whole membership); one vote decides | disclosed (10a) |
| 8 | `Succession.fillVacancy`, `step` | nomination and votes are one step; other events change nothing; Section 4 can start during Section 3 | disclosed (10a) |
| 9 | `Succession.fourDaysTick`, `congressTick` | how the days are counted; only the start for a Congress in session | disclosed (10a) |
| 10 | `Elections.count12`, `countOld` | Electors appointed (vs. voted); two majorities give `house`; "five highest" not modeled | disclosed (10a) |
| 11 | `Elections.houseList` | the alternatives for a tie at the third place | disclosed (10a) |
| 12 | `Elections.atNoon` | only the second sentence of the 20th Amendment, Section 3 | disclosed (10a) |
| 13 | `Entrenchment.Lawful` | features only; the procedure of Article V is not in the relation | disclosed (10b) |
| 14 | `Entrenchment.Reach` | one doctrine for the whole sequence; time does not pass | disclosed (10b) |
| 15 | `Entrenchment.Feature` | the two provisos are one feature; all other provisions are one feature `other` (the old comment "each other provision" did not say this or name the alternative, one feature for each provision) | disclosed (10b) |
| 16 | `Entrenchment.words1788`, `words1808` | removing the provisos is not itself a deprivation (the other reading gives `implied` from the words) | disclosed (10b) |
| 17 | `Apportionment.Allowed`, `StateAllowed` | which population `pop` is; the total only; no House when the two rules conflict | disclosed (10b) |
| 18 | `Sunsets.before1808` | "made" (proposed vs. ratified) is not fixed | disclosed (10b) |
| 19 | `Sunsets.sevenYearsAfter`, `inTime` | `+ 70000` on `yyyymmdd`: for a proposal on 29 February the model takes 28 February as the last day (vs. 1 March; the first 10b comment said only that the order is "correct" and did not name this choice); the last day is included; submission is the day proposed | disclosed (10b) |
| 20 | `Sunsets.octoberAfter` | the ratification is the last needed (vs. proclaimed); calendar meaning for valid days only | disclosed (10b) |
| 21 | `Sunsets.holds`, `exempt` | whole days; holding, not acting; the day of the proposal from the data | disclosed (10b) |
| 21a | `Entrenchment.withConsent` | one Boolean for the consent of all the States that lose their equal vote (vs. one consent for each State); the old comment did not name the alternative | disclosed (10b) |

### Comments that claimed more than the model

| # | Place | Finding | Disposition |
|---|---|---|---|
| 22 | `Model.tenure_le_ten_years` | "No person can be President for more than 10 years" is true only on the path that the model counts | disclosed (10a, on `tenure`) |
| 23 | `Elections.senateChooses` | the old comment said "two thirds of all the Senators present"; the words say two thirds of the whole number | comment corrected (10a) |
| 24 | `Sunsets.remainderApplies` | the comment read the citation as about the exempt person on one day; the words are wider (row 26) | disclosed (10b) |
| 25 | `Entrenchment.stands_iff` | "Why *Minerva Mills* had to follow *Kesavananda*" is a claim about Indian doctrine, not about the model | deferred: the general part is a word-for-word copy of the reference project, and the header says so; the note is in `docs/model-readings.md` |

### Cases that the words cover and the model gets wrong

| # | Place | Finding | Disposition |
|---|---|---|---|
| 26 | `Sunsets.remainderApplies` | The words cover any person who holds the office or acts as President at any time in the term within which the 22nd Amendment became operative (20 January 1949 to 20 January 1953). The model needs the exempt person on 19510227. A person who became President after 27 February 1951 in that term is in the words and not in the model. `remainder_needs_both_dates` is true of the model, not of the words; `truman_exempt` agrees under both readings. | disclosed (10b); proposed future change: a second definition over the term, with acting Presidents, and a theorem that it agrees with `remainderApplies` for Truman |
| 27 | `Succession.congressTick` | for a Congress not in session the 21 days start later; the bounds of 21 and 25 days are for a Congress in session | disclosed (10a); proposed future change: model the second start |

### Claims with no recorded source

| # | Place | Finding | Disposition |
|---|---|---|---|
| 28 | header of `Succession.lean` | the four-day reading is attributed to the committee reports of 1965; no source URL is recorded | disclosed as not confirmed (10a); deferred: find and record the source |
| 29 | header of `Entrenchment.lean` | "no court has decided the question" has no source in the repository | deferred: needs a legal source; recorded in `docs/model-readings.md` |

## Slice 17f: `USC/Model/Presentment.lean` (Article I, Section 7)

Added on 2026-12-12 by the doer of slice 17f (an AI agent). The same method applies. Each choice below was stated in a
Lean doc comment when the module was written (slices 17a to 17e); slice 17f changed no comment, no `def` and no
statement. The entries are in `docs/model-readings.md`. Step 3 of the method found no doc comment that claims more
than its theorem proves (row 40).

| # | Definition | Choice | Alternative reading | Disposition |
|---|---|---|---|---|
| 30 | `countedDaysAfter` | the day of presentment is not counted | it counts as day one | stated (17a–17e) |
| 31 | `tenDayDeadline` | the tenth counted day is included: action on day 11 or 12 is in time | the action must be before the tenth counted day starts | stated (17a–17e) |
| 32 | `countedDaysAfter`, `tenDayDeadline`, `PresidentialAction` | whole calendar days | ten periods of 24 hours from the time of receipt (the model records no time of day) | stated (17a–17e) |
| 33 | `countedDaysAfter`, `Weekday` | only Sundays are excepted, also for a bill presented on a Sunday | federal holidays are also excepted | stated (17a–17e) |
| 34 | `ChamberVote`, `validTally`, `passesTwoThirds` | the denominator of "two thirds of that House" is an input; exactly two thirds is enough | the whole membership, the members present, or the votes cast; more than two thirds | stated (17a–17e) |
| 35 | `overrideApproved`, `overrideProcedureComplies`, `outcomeOfPresentedBill` | a defect of the records (yeas and nays, names in the Journal, objections entered and sent) does not defeat the override | one or more defects of the record defeat the override | stated (17a–17e) |
| 36 | `signaturePath`, `timelyReturn` | a late signature has no effect; a late return does not stop the lapse | a signature at any time has effect; a late return still starts a reconsideration | stated (17a–17e) |
| 37 | `otherMeasureRequiresPresentment`, `otherMeasureClearsArticleI7` | concurrence "necessary" and "question of Adjournment" are inputs; the repassage uses the rules of `overrideApproved` (House of origin first); `true` means no remaining presidential condition, not validity | a rule that decides which measures need concurrence; the two Houses in any order | stated (17a–17e) |
| 38 | `otherMeasureClearsArticleI7` | the ten days and the pocket veto do not apply to orders, resolutions and votes | both apply through "according to the Rules and Limitations prescribed in the Case of a Bill" | stated (17a–17e) |
| 39 | `lapsePath`, `outcomeOfPresentedBill` | the pocket veto is an input (`preventsReturn`), read only when the bill was neither signed nor returned in time | a rule over adjournments within a session, between sessions and sine die; an adjournment that defeats a bill signed in time; an adjournment that prevents a return attempted within the ten days (the return to a House not in session, the "protective return" question; see the Omits of `timelyReturn`) | stated (17a–17e) |
| 40 | doc comments of the theorems | each was compared with its statement: `ten_day_deadline_boundary`, `maximum_calendar_deadline`, `not_always_ten_calendar_days`, `override_approved_iff`, `revenue_origin_iff`, `bill_presentment_iff`, `other_measure_presentment_iff`, `outcomes_exhaustive`, `outcomes_exclusive`, `law_iff_three_paths` | — | no comment claims more than its theorem; no change |

Not done for this module: no legal source was fetched, and no human legal expert has reviewed the readings. The
holiday exclusion, the pocket veto and the denominator are doctrinal questions that the model leaves as inputs or
states as choices; it does not decide them.

## Slice 18e: `USC/Model/Compensation.lean` (the 27th Amendment)

Added on 2026-12-12 by the doer of slice 18e (an AI agent). The same method applies. Each choice below was stated in a
Lean doc comment when the module was written (slices 18a to 18d); slice 18e changed no comment, no `def` and no
statement. The entries are in `docs/model-readings.md`.

| # | Definition | Choice | Alternative reading | Disposition |
|---|---|---|---|---|
| 41 | `clearsTwentySeventh` | whether a law varies the compensation is a caller input (`variesCompensation`); the model does not compare pay | old and new compensation values with a definition of variation | stated (18b) |
| 42 | `hasInterveningElection` | the caller supplies the qualifying elections; the model does not classify an election | only a regular nationwide general election for the House; every general election that chooses Representatives; special elections too | stated (18b) |
| 43 | `electionIntervenes`, `clearsTwentySeventh` | enactment starts the interval; an election at the enactment checkpoint does not count | another start: passage, presidential approval, override, or another point at which the measure becomes law | stated (18b) |
| 44 | `electionIntervenes` | the effect endpoint is included: an election at the proposed effect checkpoint counts (`election_at_effect_time_counts`) | `election < effective`: the law must take effect at a strictly later checkpoint | stated (18b) |
| 45 | `electionIntervenes` (all inputs) | checkpoints are `Nat` and record order only; they do not order an election and an effect in one day | calendar days with a time of day, or a richer type that orders events within one checkpoint | stated (18b) |
| 46 | `clearsTwentySeventh` | `true` means only that this clause supplies no remaining timing bar; a law that does not vary the compensation clears it for any checkpoints | a general predicate of validity or effect, which also needs the other conditions of a law | stated (18b) |

Not done for this module: no legal source was fetched, and no human legal expert has reviewed the readings. What
varies the compensation and which election qualifies are doctrinal questions that the model leaves as inputs; it does
not decide them.

## Deferred items from `reports/integration.md`

These are the "Not done" items of the integration record. None is in the scope of slice 10, which changes comments
only.

| Item | Reason for deferral |
|---|---|
| `expired` entries for the first apportionment, the first Senate classes, the adoption-time citizenship words, the seven-year clauses and the 22nd Amendment exemption | a change of `data/supersession.json` changes the engine output and the generated Lean; it needs its own slice. The README says that the count of words not in force is a lower limit. |
| Engine lines that no test reaches (38 of 177 changed lines passed), for example the `or` operator of the charter and a bill on the day of the last edit | needs new tests; not a reading of a model |
| Four charter doc lines say more than their quotation tests | in `USC/Charter`, not a model file; the same method as this audit applies |
| The 16th Amendment proposal date: the data has July 12, 1909; an archives.gov page gives July 2 | needs a confirmed source before the data changes |
| 45 elections and 423 rules were not in the audit samples | needs a new sample audit |

## What is not done

- No human legal expert and no third provider has reviewed the readings.
- The proposed future changes (rows 26 and 27) are not made: they add definitions and theorems.
- The Python checks were not changed; they test the same predicates as before.
