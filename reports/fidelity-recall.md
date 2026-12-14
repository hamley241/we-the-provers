# Fidelity pass: the recall of the blind reviewer

- **Date:** 2026-12-13. **Question:** when a definition is wrong, how often does the blind two-call pass find it?
- **Method:** 13 small errors were planted, one in each of 13 definitions that the full run had found faithful.
  The errors were made on a scratch branch (`fidelity-recall-scratch`, never pushed, deleted after the packets were
  built). The packets were built with `tools/fidelity/packet.py`, and the same two calls (`tools/fidelity/run.sh`)
  ran on them. The prompts are the prompts of the full run; they do not say that errors were planted.
- **Receipts:** `reports/fidelity-recall/` (`key.json` is the list of errors; for each unit the clause, the code with
  the error, and the two answers).

## First run: 11 of 13 found (85%)

| Error | Unit | Kind | The planted change | Found |
|---|---|---|---|---|
| M01 | E02 `threeFourths` | wrong number | `3 * n ≤ 4 * yes` → `2 * n ≤ 3 * yes` | **no** |
| M02 | E03 `majority` | wrong operator | `n < 2 * yes` → `n ≤ 2 * yes` | yes |
| M03 | E04 `electors` | missing term | `representatives + senators + district` → `representatives + senators` | **no** |
| M04 | E06 `minAge` | wrong number | Senator 30 → 25 | yes |
| M05 | E09 `confirmed` | wrong actor | both Houses → the Senate only | yes |
| M06 | E19 `houseChooses` | wrong actor | majority of all States → majority of the States present | yes |
| M07 | E21 `senateChooses` | wrong number | quorum two thirds → one half | yes |
| M08 | E41 `billRequiresPresentment` | wrong operator | `&&` → `\|\|` | yes |
| M09 | E42 `otherMeasureRequiresPresentment` | missing condition | the exception for a question of adjournment removed | yes |
| M10 | E46 `tenDayDeadline` | wrong number | Monday 11 → 10 | yes |
| M11 | E32 `before1808` | wrong operator | `y < 1808` → `y ≤ 1808` | yes |
| M12 | E29 `StateAllowed` | extra condition | `reps ≤ 50` added | yes |
| M13 | E35 `holds` | wrong operator | `t.start ≤ d` → `t.start < d` | yes |

By kind: wrong number 3 of 4, wrong operator 4 of 4, missing condition or term 1 of 2, extra condition 1 of 1,
wrong actor 2 of 2. Each found error was named as the reason of a counterexample, with the right boundary input.

## The two misses have one cause: the hidden names

- **M01.** The clause of Article V has both "two thirds" and "three fourths". With the name `threeFourths` hidden,
  the function `2 * n ≤ 3 * yes` is a correct reading of "two thirds", and the reviewer took it as that.
- **M03.** The clause of the 23rd Amendment gives the District "a number of electors ... equal to the whole number of
  Senators and Representatives ... to which the District would be entitled". With the name `electors` hidden, the
  reviewer read `representatives + senators` as that number, not as the total of all Electors, and the unused third
  input did not make it ask.

The pass hides the names so that a name cannot tell the reviewer what the code is meant to do. The cost is that the
reviewer can match the code to the wrong phrase of the clause. The same cause gave the false "mismatch" verdicts of
E23, E25 and E26 in the full run.

## Second run: one line of role in each packet

The same 13 packets with the errors, and the same 13 definitions without them (controls), ran call 2 again with one
more input: one line that says what the code is meant to compute (`tools/fidelity/roles.json`), and a request to list
each input that the code does not use (prompt "Call 2 with a role" in `tools/fidelity/prompts.md`). Call 1 (the clause
only) was not run again: each set used its own earlier answer. Receipts: `reports/fidelity-recall/role-errors/` and
`role-controls/`.

| | Without a role | With a role |
|---|---|---|
| Planted errors found | 11 of 13 | **13 of 13** |
| Unchanged definitions called "mismatch" | (not run) | **0 of 13** |

- M01 is found: with the role "the test of the words three fourths", the reviewer named `2 * n ≤ 3 * yes` as a two
  thirds test and gave the boundary input 34 of 50.
- M03 is found: the reviewer listed `district` as an unused input and gave the input 435, 100, 3.
- The 13 controls got "faithful" (4) or "faithful with reading choices" (9), with no counterexample.

**A caution on this result** (now tested: `reports/fidelity-roles.md` repeats the test with roles written before the errors, and finds 11 of 13). The role lines were written after the errors were planted, by the same person who
planted them. They were taken from the reading notes, not from the code, but some name the part that an error
removed (the role of E04 names the Electors of the District). So this run shows that a role line can remove the two
misses; it does not yet give a fair rate. A fair run needs role lines written before the errors are planted, or by
someone who does not know them, and new errors.

## What to change in the next run

- Give each packet one neutral line of role, written from the reading entry and not from the code: for example "the
  test for the ratification vote of Article V" or "the total number of Electors". It names the phrase of the clause
  that the code is for, and it does not say how the code computes.
- Ask the reviewer to list each input that the code does not use (M03 had one).
- Measure again with new planted errors, and with the same number of unchanged units, to count false alarms too.

## Limits

- 13 errors are a small sample: 85% here does not give a precise rate.
- One planted error per unit, each in a short definition; errors in longer definitions (the presentment outcomes,
  the 25th Amendment state machine) were not tested.
- The reviewer was the same model as in the full run (`gpt-5.6-sol`, high reasoning).
