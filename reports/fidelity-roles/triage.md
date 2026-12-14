References: [deviations.json](data/deviations.json), [fidelity_cases.json](data/fidelity_cases.json), and [model-readings.md](docs/model-readings.md).

| unit | n | class | one-line reason with covering file/ID |
|---|---:|---|---|
| E05 | 1 | deviation:DEV-01 | `deviations.json/DEV-01` expressly records uniform-length years instead of calendar years containing leap days. |
| E05 | 2 | deviation:DEV-02 | `deviations.json/DEV-02` states that `tenure` assumes fully served terms of exactly `4 * year`. |
| E08 | 1 | disclosed | Exact fixed case `fidelity_cases.json/FC-E08-1` has `follows=scope`: `presidentLeaves` presupposes removal, death, or resignation. |
| E08 | 2 | disclosed | Exact fixed case `fidelity_cases.json/FC-E08-2` has `follows=scope`; the finding instead assumes that no leaving event occurred. |
| E10 | 1 | role_misread | `model-readings.md/confirmed Inputs` says `houseN` is total votes given, not House “no” votes; `1/1` is unanimous, not tied. |
| E10 | 2 | role_misread | Under `model-readings.md/confirmed Inputs`, the call means 2 yes among 3 votes, not 2 yes versus 3 no. |
| E10 | 3 | role_misread | `senateN` is total votes given, so `1 1` means one affirmative vote out of one, not a tie; see `confirmed Inputs`. |
| E10 | 4 | role_misread | The call supplies 2 Senate yes votes among 3 votes, not 2 yes and 3 no; see `model-readings.md/confirmed Inputs`. |
| E10 | 5 | disclosed | `model-readings.md/fillVacancy Choice` states that nomination and both confirmation votes are modeled as one step, with no intervening time. |
| E11 | 1 | deviation:DEV-04 | Exact fixed case `FC-E11-1` and `deviations.json/DEV-04` disclose that the declaration day is uncounted and the fourth endpoint remains open. |
| E11 | 2 | deviation:DEV-04 | Exact fixed case `FC-E11-2` and `DEV-04` cover accepting the response while the model remains in `fourDays 4`. |
| E13 | 1 | scope | `model-readings.md/congressTick Inputs–Omits` says `congress 0` is receipt while Congress is in session; the out-of-session assembly start is omitted. |
| E13 | 2 | scope | The finding shifts the clock to the omitted out-of-session assembly date; `congressTick` models only the receipt-based in-session clock. |
| E13 | 3 | scope | `model-readings.md/congressTick` expressly omits the second start and forty-eight-hour assembly period on which this result depends. |
| E14 | 1 | disclosed | Exact fixed case `fidelity_cases.json/FC-E14-1` has `follows=scope`: `afterVote` decides tallies; timing belongs to `congressTick`. |
| E18 | 1 | disclosed | `model-readings.md/houseList Choice 1` expressly chooses to admit everyone tied at the cutoff, even when the resulting list exceeds three. |
| E20 | 1 | disclosed | Exact fixed case `FC-E20-1` has `follows=scope`; `model-readings.md/atNoon Omits` places existence of the congressional law outside `atNoon`. |
| E20 | 2 | disclosed | `FC-E20-1` and `model-readings.md/atNoon Omits` disclose that the law and the particular person it names are not represented. |
| E23 | 1 | role_misread | `model-readings.md/Lawful Inputs` makes `D` the caller-supplied applicable doctrine; passing `fun _ => true` asserts protection rather than consent. |
| E23 | 2 | disclosed | `model-readings.md/Lawful Choice 3` states that one fixed doctrine is used and time does not advance to 1808 inside `Lawful`. |
| E23 | 3 | disclosed | `model-readings.md/Lawful Choice 1` states that constitutions record only whether features stand, not changes to their internal legal operation. |
| E25 | 1 | role_misread | `model-readings.md/Feature` says `importation` and `capitation` represent the two complete named clauses; `other` means other provisions. |
| E25 | 2 | disclosed | `model-readings.md/words1788…nothing` expressly identifies `implied` as the competing self-entrenchment doctrine, not the words-alone doctrine. |
| E25 | 3 | disclosed | Exact fixed case `FC-E25-10` has `follows=design`: `nothing` is deliberately the doctrine protecting no feature. |
| E25 | 4 | disclosed | Exact fixed case `FC-E25-11` has `follows=design`: the call intentionally uses the no-protection doctrine. |
| E25 | 5 | disclosed | Exact fixed case `FC-E25-12` has `follows=design`: `nothing equalSuffrage = false` is one published competing doctrine. |
| E25 | 6 | disclosed | `model-readings.md/words1788…nothing` discloses that `nothing` ignores every feature, including `other`. |
| E26 | 1 | role_misread | `model-readings.md/withConsent Model` says `withConsent` filters an existing doctrine `D`; supplying `D=false` cannot create protection. |
| E26 | 2 | role_misread | `consents=true` means all States that lose equal suffrage consent; the call does not encode the finding’s separate “no deprivation” scenario. |
| E26 | 3 | role_misread | `withConsent` preserves unrelated protections already supplied by `D`; it is not a constructor for an equal-suffrage-only doctrine. |
| E28 | 1 | deviation:DEV-05 | Exact fixed case `FC-E28-1` and `deviations.json/DEV-05` disclose that `Allowed` does not let the floor override the national ceiling. |
| E28 | 2 | disclosed | `model-readings.md/Allowed Choice 4` explicitly says the function tests totals only, not how seats are distributed among States. |
| E35 | 1 | deviation:DEV-07 | `deviations.json/DEV-07` discloses the whole-day, half-open convention: the finish day belongs to the successor. |
| E35 | 2 | deviation:DEV-07 | `DEV-07` expressly gives the entire start day to the new holder and does not model time within that day. |
| E35 | 3 | deviation:DEV-07 | `DEV-07` records one holder per whole day, so a same-date start and finish represents an empty modeled tenure. |
| E36 | 1 | deviation:DEV-06 | `deviations.json/DEV-06` states that `remainderApplies` narrowly requires both proposal-day exemption and presence on the operative day. |
| E36 | 2 | role_misread | `model-readings.md/exempt Inputs` supplies one tenure interval, not a person identity plus all earlier tenures belonging to that person. |
| E36 | 3 | deviation:DEV-07 | Exact fixed case `FC-E36-3` and `DEV-07` cover the model’s inclusion of the whole start day. |
| E36 | 4 | deviation:DEV-07 | Exact fixed case `FC-E36-4` and `DEV-07` cover exclusion of the whole finish day. |
| E44 | 1 | deviation:DEV-08 | Exact fixed case `FC-E44-1` and `deviations.json/DEV-08` cover the distinction between procedural compliance and legal approval. |
| E48 | 1 | deviation:DEV-09 | Exact fixed case `FC-E48-1` and `DEV-09` state that `.noAction` means the ten-day period has ended, not one day has elapsed. |
| E48 | 2 | deviation:DEV-09 | Exact fixed case `FC-E48-2` and `DEV-09` disclose that `BillOutcome` is final and has no pending state. |
| E48 | 3 | deviation:DEV-08 | `FC-E48-3` and `DEV-08` disclose that `overridePath` uses approval, not the separately modeled procedural records. |
| E48 | 4 | scope | `model-readings.md/overrideApproved Omits` expressly omits the time of reconsideration; the finding depends on unrepresented vote chronology. |
| E48 | 5 | role_misread | `model-readings.md/outcomeOfPresentedBill Inputs` defines `preventsReturn` as prevention by congressional adjournment, not prevention from any cause. |
| E49 | 1 | disclosed | `model-readings.md/otherMeasureClearsArticleI7 Choice 1` says `true` means no remaining presidential condition, not overall validity or effectiveness. |
| E49 | 2 | role_misread | The `approved` input means presidential approval of the covered measure; the finding substitutes a merely purported or informal act. |
| E49 | 3 | disclosed | `model-readings.md/otherMeasureClearsArticleI7 Choice 3` expressly chooses not to apply the bill’s ten-day and pocket-veto rules. |
| E49 | 4 | scope | `model-readings.md/ChamberVote Omits` expressly excludes quorum; the supplied denominator is only the denominator for the two-thirds calculation. |
| E49 | 5 | deviation:DEV-08 | Fixed case `FC-E49-4b` and `DEV-08` disclose that yea-and-nay records are procedural rather than conditions of repassage. |
| E49 | 6 | deviation:DEV-08 | Fixed case `FC-E49-6b` and `DEV-08` cover omission of the first chamber’s journal-name record. |
| E49 | 7 | deviation:DEV-08 | Fixed case `FC-E49-5b` and `DEV-08` cover omission of the second chamber’s yea-and-nay record. |
| E49 | 8 | deviation:DEV-08 | Fixed case `FC-E49-7b` and `DEV-08` cover omission of the second chamber’s journal-name record. |
| E49 | 9 | deviation:DEV-08 | Fixed case `FC-E49-2b` and `DEV-08` cover the objections-entry record. |
| E49 | 10 | deviation:DEV-08 | Fixed case `FC-E49-3b` and `DEV-08` cover the record that the measure was sent with the objections. |
| E49 | 11 | disclosed | `model-readings.md/otherMeasureClearsArticleI7` treats `disapproved` as an input and expressly declines to import the bill’s return and ten-day machinery. |
| E52 | 1 | deviation:DEV-10 | `deviations.json/DEV-10` discloses that the effect checkpoint is included. |
| E52 | 2 | deviation:DEV-10 | `DEV-10` discloses that the enactment checkpoint is excluded and checkpoints cannot order events within one day. |
| E53 | 1 | deviation:DEV-10 | `DEV-10` expressly covers `clearsTwentySeventh` counting an election at the effect checkpoint. |

## NEW findings

None. All 59 findings are covered by registered deviations, stated design/scope disclosures, or incorrect readings of the function roles and input meanings. No finding remains that both falls within the documented claim of its definition and lacks a disclosure.