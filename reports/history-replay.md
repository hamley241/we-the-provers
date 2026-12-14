# Historical replay

Date: 2026-12-13. Tests: `USC/Tests/History.lean` (in the build). Each real event runs through the model with the
inputs that the record gives, and must give the result that happened.

## Result: 22 checks in 22 examples, each matches history

| Event | Model | Result |
|---|---|---|
| 1800: Jefferson 73, Burr 73 of 138 | `countOld` | tie, House chooses |
| 1801: Jefferson 10 of 16 States | `houseChooses` | chosen (8 would not be) |
| 1824: Jackson 99, Adams 84, Crawford 41, Clay 37 of 261 | `count12`, `houseList` | House; Clay out |
| 1825: Adams 13 of 24 States | `houseChooses` | chosen |
| 1836: Johnson 147 of 294 (Vice President) | `majority` | one half is not a majority (the words then give the choice to the Senate; the model has no Vice-President count) |
| 1837: Johnson 33 of 52 Senators, 49 voting | `senateChooses` | chosen, for each number present from 49 to 52 |
| 1876: Hayes 185 of 369 | `count12` | elected |
| 2000: Bush 271 of 538 appointed, one blank | `count12` | elected (majority of those appointed) |
| 1973: Ford, Senate 92–3, House 387–35 | `confirmed` | confirmed |
| 1974: Rockefeller, Senate 90–7, House 287–128 | `confirmed` | confirmed |
| Lyndon Johnson: 425 days of Kennedy's term | `maxElections` | two elections |
| Gerald Ford: 895 days of Nixon's term | `maxElections` | one election |
| 1808: the Act of 1807 | `before1808` | the clause no longer bound Congress |
| 1845: first override, Senate 41–1, House 127–30 | `overrideApproved` | approved |
| 1913: Webb-Kenyon, Senate 63–21, House 246–95 | `overrideApproved` | approved |
| 1926: S. 3185, presented Thursday 24 June | `tenDayDeadline` | the 12th calendar day, 6 July, as the Court counted |
| 1926: Congress adjourned 3 July | `outcomeOfPresentedBill` | not law (prevented return) |
| 1933: 20th Amendment ratified 23 January | `octoberAfter` | Sections 1 and 2 effective 15 October |

The strongest checks are those where the record has its own count: the Court's tenth day in the Pocket Veto Case
(the model computes it from the weekday), and 1836 (an exact half, which the model's strict majority rejects).

## Sources and corrections

Each number was checked by a research agent against an official source where one exists (archives.gov,
history.house.gov, senate.gov, voteview.com, the Senate veto records, U.S. Reports at law.cornell.edu). Corrections
to the first list:

- 1800: the two States in the last ballot "made no choice"; they were not "divided".
- 1845 and 1913: in both overrides the Senate, the House of origin, voted first.
- 1913: the House vote was 246–95 (Senate veto record); other sources give 245–95, 246–85 or 249–97.
- 1825: the House Historian gives Adams 85 electoral votes; the National Archives gives 84, which is used.
- 1837: 49 Senators voted; the record does not give the number present, so the test runs each number from 49 to 52.
- 1926: one catalog gives the presentment as 22 or 23 June; the Court found 24 June, which is used.

## Limits

- Where the model takes a fact as an input (whether an adjournment prevented a return, the denominator of a vote),
  the input is the fact as the record or the Court found it. The replay then checks only what the model does with it.
- The events test the rules that they reach. No event has reached `atNoon` (a President elect who fails to qualify),
  Section 4 of the 25th Amendment, or a tie at the third place.
