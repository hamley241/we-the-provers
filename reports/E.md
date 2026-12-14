# Report E: models, cases, and the check of the models against history

## What I made

| Path | Contents |
|---|---|
| `data/history/elections.json` | 60 presidential elections, 1788-89 to 2024: electors appointed, electors who voted, votes for each person (President; Vice President from 1804), the result and how it came |
| `data/history/ratifications.json` | 27 amendments (proposed, completed, States in the Union, number necessary, counts), 6 proposals that were not ratified, and the 50 admission dates |
| `data/history/presidents.json` | 47 presidencies: birth date, dates in office, elected or succeeded, elections won |
| `data/history/congress_ages.json` | 7 cases of members seated below or near the minimum age |
| `data/model_cites.json` | the 54 quotations of the Lean files as `{name, in, day, says, file}` |
| `tools/history.py` | replays the data through the rules; prints findings |
| `tools/cases.py` | checks each quotation with the engine and each Lean theorem by brute force; checks that no theorem is without a check |
| `USC/Model/Ribbon.lean` | copy of the helper definitions of the reference `Model/Days.lean` (`lit`, `Article.follows`, `follows_sound`, `lit_two`, `lit_one`), words not changed |
| `USC/Model/Entrenchment.lean` | the general two-step (word for word from the reference `Model/Amendment.lean`) and Article V |
| `USC/Model/Sunsets.lean` | 1808, the seven-year limits, the start date of the 20th Amendment, the exemption in the 22nd |
| `USC/Model/Elections.lean` | 12th Amendment count, the rule before 1804, the House, the 20th Amendment Section 3, the Senate |
| `USC/Model/Succession.lean` | 25th Amendment Sections 1 to 4 as a state machine |
| `USC/Model/Apportionment.lean` | ceiling and floor of the House; the first 65 |
| `USC/Cases/TenYears.lean`, `TwoHundredYears.lean`, `ElectorsTie.lean`, `ThirtyThousand.lean`, `OneShort.lean` | five cases |
| `USC/Models.lean` | imports all of the above |

Counts: 11 Lean files, 144 theorems, 54 `cite` quotations, 10 ribbons (statements for every day). No `sorry`, no `native_decide`, no axiom.

I did not edit `USC/Model.lean`, `USC/Text.lean`, `data/provisions.json`, `data/supersession.json`, `tools/check.py` or the kernel.
I ran `python3 tools/check.py` one time. It writes `USC/Text.lean` again; `git diff` shows no change to that file.

## How to run

    python3 tools/history.py            # history against the model; -v prints one line for each election
    python3 tools/cases.py              # quotations, text statements, ribbons, brute force, coverage
    python3 tools/cases.py --table      # the same, and the table: theorem -> check
    python3 tools/cases.py --write      # writes data/model_cites.json from the Lean files, then runs

Each tool exits 0 on pass and 1 on fail, and prints `RESULT: all checks passed` or `RESULT: FAIL`.
Lean was not compiled (not possible in this workspace).

## Results

### `python3 tools/cases.py`

```
Models and cases: runnable support for the Lean files

1. CITATIONS in the Lean files (the engine finds the words on the stated day)
   54 of 54 citations hold, in 10 files
   wrote data/model_cites.json
   data/model_cites.json is the same as the Lean files

2. WORDS in force or not, as the Lean theorems state them
   23 of 23 statements agree with the engine

3. RIBBONS: the words on every day, checked at each change of the text
   10 of 10 ribbons agree with the engine

4. THEOREMS: each checked by brute force or by the engine
   144 of 144 checks pass

5. COVERAGE: each Lean theorem has a check
   144 theorems in 11 Lean files; 144 have a check; no sorry, native_decide or axiom

RESULT: all checks passed
```

### `python3 tools/history.py`

```
History against the model (data/history)

1. ELECTIONS: the rule of the text against the record
   60 elections, 1788-89 to 2024. The model agrees with the record in 60: 58 by a majority of the electors, 2 by the House.
   Elections where the reading of 'Electors appointed' changes the outcome: 0
   Exact ties under the 12th Amendment: 0 (a 269-269 tie is possible with 538, see ElectorsTie.lean; it has not happened)
   Closest majority: 1876, 185 of 369 (needed 185)

2. AMENDMENTS: three fourths of the States on the completion day
   27 of 27 amendments: the day equals data/provisions.json, the count is three fourths, and one less is not
   Longest: Amendment 27, 74003 days (202 years). Shortest: Amendment 26, 100 days.
   A seven-year limit in the text of the amendment: [18, 20, 21, 22]; each was completed inside its limit
   Proposals sent to the States and not ratified:
     Congressional Apportionment Amendment          1791-12-15: 10 of 14, needed 11, threeFourths = False; 1792-06-27: 11 of 15, needed 12, threeFourths = False
     Titles of Nobility Amendment                   1810-05-01: 0 of 17, needed 13, threeFourths = False; 1812-12-31: 12 of 18, needed 14, threeFourths = False
     Corwin Amendment                               1863-12-31: 5 of 35, needed 27, threeFourths = False
     Child Labor Amendment                          1937-12-31: 28 of 48, needed 36, threeFourths = False
     Equal Rights Amendment                         1982-06-30: 35 of 50, needed 38, threeFourths = False; 2020-01-27: 38 of 50, needed 38, threeFourths = True
     District of Columbia Voting Rights Amendment   1985-08-22: 16 of 50, needed 38, threeFourths = False

3. PRESIDENTS: age 35, and the 22nd Amendment
   47 presidencies: each person was 35 or older on taking office. Youngest: Theodore Roosevelt, 42 years. Oldest: Donald Trump, 78 years.
   Since 27 February 1951: 13 persons under the 22nd Amendment, none elected more than twice. Elected twice: 7.

4. CONGRESS: members seated below the minimum age
   7 cases in the data; 5 seated below the minimum age of the text (the model and the record differ; each is a finding)

FINDINGS (36): exceptions and notes, each with its explanation
   FINDING election 1788-89: 72 electors appointed, 69 voted. Majority of the appointed: 37. Majority of those who voted: 35. The source gives 35 (a majority of the electors who voted). The winner had 69; the outcome is the same for each count.
   FINDING election 1788-89: the model agrees with the record (George Washington by majority). The source gives 35 as the majority, which is a majority of the 69 electors who voted. The text says 'a Majority of the whole Number of Electors appointed' (37 of 72, or 37 of 73). Washington had 69, so the outcome is the same.
   FINDING election 1800: the model agrees with the record (House chooses among Aaron Burr, Thomas Jefferson; chose Thomas Jefferson). Tie between two persons who each had a majority. Article II, Section 1 sends this case to the House. The 12th Amendment (1804) changed the rule to separate ballots.
   FINDING election 1808: 176 electors appointed, 175 voted. Majority of the appointed: 89. Majority of those who voted: 88. The source gives 89 (a majority of the electors appointed). The winner had 122; the outcome is the same for each count.
   FINDING election 1812: 218 electors appointed, 217 voted. Majority of the appointed: 110. Majority of those who voted: 109. The source gives 109 (a majority of the electors who voted). The winner had 128; the outcome is the same for each count.
   FINDING election 1816: 221 electors appointed, 217 voted. Majority of the appointed: 111. Majority of those who voted: 109. The source gives 111 (a majority of the electors appointed). The winner had 183; the outcome is the same for each count.
   FINDING election 1820: 235 electors appointed, 232 voted. Majority of the appointed: 118. Majority of those who voted: 117. The source gives 118 (a majority of the electors appointed). The winner had 231; the outcome is the same for each count.
   FINDING election 1824: the model agrees with the record (House chooses among Andrew Jackson, John Quincy Adams, William H. Crawford; chose John Quincy Adams). No majority of the electors. The 12th Amendment sends the choice to the House, among the three highest. Clay was fourth and thus not eligible. The House chose the person who was second in electoral votes.
   FINDING election 1832: 288 electors appointed, 286 voted. Majority of the appointed: 145. Majority of those who voted: 144. The source gives 144 (a majority of the electors who voted). The winner had 219; the outcome is the same for each count.
   FINDING election 1836: the model agrees with the record (Martin Van Buren by majority). No majority for Vice President. The 12th Amendment sends the choice to the Senate, between the two highest. This is the only time.
   FINDING election 1836: Vice President: the model gives no majority (147 of 294; 148 needed) and sends the choice to the Senate between Richard M. Johnson, Francis Granger. The record: the Senate chose Richard M. Johnson.
   FINDING election 1864: 234 electors appointed, 233 voted. Majority of the appointed: 118. Majority of those who voted: 117. The source gives 117 (a majority of the electors who voted). The winner had 212; the outcome is the same for each count.
   FINDING election 1872: 366 electors appointed, 352 voted. Majority of the appointed: 184. Majority of those who voted: 177. The source gives 177 (a majority of the electors who voted). The winner had 286; the outcome is the same for each count.
   FINDING election 1872: the model agrees with the record (Ulysses S. Grant by majority). A candidate died before the electors voted. The text has no rule for that case (the 20th Amendment, Section 4, later let Congress make one for the House stage only). The source gives 177 as the majority (of 352). A majority of 366 is 184. Grant had 286, so the outcome is the same for each count.
   FINDING election 1876: the model agrees with the record (Rutherford B. Hayes by majority). The model takes the counted votes as input: 185 is a majority of 369 by one vote. The dispute was about which returns to count. The text says only that 'the votes shall then be counted'; it does not say who decides between two returns. The model does not decide that question.
   FINDING election 2000: 538 electors appointed, 537 voted. Majority of the appointed: 270. Majority of those who voted: 269. The source gives 270 (a majority of the electors appointed). The winner had 271; the outcome is the same for each count.
   FINDING election 1824: John Quincy Adams (84 electoral votes) became President; Andrew Jackson had the most (99). The text lets the House choose any of the eligible persons.
   FINDING Amendment 12: The completion date depends on whether a governor can veto a ratification. Article V says 'ratified by the Legislatures'. The usual date, 15 June 1804, takes the New Hampshire legislature's act as enough.
   FINDING Amendment 14: on 1868-07-09: 28 of 37 States with the States that had voted to rescind (Ohio (1868-01-13), New Jersey (1868)); 26 without them. threeFourths(28, 37) = True, threeFourths(26, 37) = False. The date 9 July 1868 counts two States that had voted to take back their ratification. Article V has no words on rescission. Without those two States the threshold of 28 was reached on 21 July 1868.
   FINDING Amendment 15: on 1870-02-03: 28 of 37 States with the States that had voted to rescind (New York (1870-01-05)); 27 without them. threeFourths(28, 37) = True, threeFourths(27, 37) = False. The date 3 February 1870 counts one State that had voted to take back its ratification. Article V has no words on rescission.
   FINDING Amendment 27: official count before 1992-05-07: 37 (not three fourths); with Kentucky (1792): 38, and threeFourths(38, 50) = True. The official date counts 38 States with Michigan as the last. With the Kentucky ratification of 1792, which was not known in 1992, three fourths was reached on 5 May 1992. The amendment has no time limit in its text, so ratifications 202 years apart were counted together.
   FINDING Amendment 27: 74003 days from proposal to completion. The text has no time limit (see USC/Cases/TwoHundredYears.lean); the amendments with 'within seven years' in the text are [18, 20, 21, 22].
   FINDING Congressional Apportionment Amendment: 1 short: Ten States had ratified at the end of 1791, when 11 of 14 were needed. Kentucky ratified in June 1792 (the 11th), but Kentucky's admission had made the number of States 15, so 12 were needed.
   FINDING Titles of Nobility Amendment: 2 short: Twelve States ratified, the last in 1812. Thirteen were needed with 17 States, and 14 after Louisiana was admitted in April 1812.
   FINDING Equal Rights Amendment: 38 of 50 is three fourths, and the proposal is not certified. By the arithmetic of Article V alone, 38 of 50 is three fourths. Whether a deadline outside the text of the article binds, and whether a State can rescind, are not answered by the words of Article V. The model reports both counts and takes no position.
   FINDING 22nd Amendment: Franklin D. Roosevelt: elected 4 times, 4422 days in office (12.1 years). Elected four times (1932 to 1944), before the 22nd Amendment (in force 27 February 1951).
   FINDING 22nd Amendment: Harry S. Truman: Held the office of President when the 22nd Amendment was proposed by Congress (March 1947). The text exempts that person by description, not by name.
   FINDING 22nd Amendment: Lyndon B. Johnson: served 425 days of a term to which another person was elected (not more than two years), so the text allows 2 elections; elected 1 time. Longest time the text allows for this person: 425 + 2 x 4 years.
   FINDING 22nd Amendment: Gerald Ford: served 895 days of a term to which another person was elected (more than two years), so the text allows 1 election; elected 0 times. Longest time the text allows for this person: 895 + 1 x 4 years.
   FINDING 22nd Amendment: Grover Cleveland: two presidencies that are not consecutive. The text counts elections ('more than twice'), not consecutive terms, so the limit is the same.
   FINDING 22nd Amendment: Donald Trump: two presidencies that are not consecutive. The text counts elections ('more than twice'), not consecutive terms, so the limit is the same.
   FINDING age: Henry Clay: seated as senator for Kentucky on 1806-12-29 at 29 years, 261 days; the text says 30. The model says: not qualified. The record: seated.
   FINDING age: Armistead Mason: seated as senator for Virginia on 1816-01-22 at 28 years, 5 months, 18 days (senate.gov); 28 years, 171 days (Wikipedia); the text says 30. The model says: not qualified. The record: seated.
   FINDING age: John Henry Eaton: seated as senator for Tennessee on 1818-11-16 at 28 years, 4 months, 29 days (senate.gov); the text says 30. The model says: not qualified. The record: seated.
   FINDING age: John Crittenden: seated as senator for Kentucky on 1817-03-04 at 29 years, 175 days (Wikipedia); the text says 30. The model says: not qualified. The record: seated. (not confirmed)
   FINDING age: William C. C. Claiborne: seated as representative for Tennessee on 1797-11-23 at about 21 to 22 (birth year is not certain); the text says 25. The model says: not qualified. The record: seated. (not confirmed)

NOT CONFIRMED (15): values that the sources did not settle
   elections 1788-89: electors appointed = 72 (derived; alternatives [73])
   elections 1812: electors appointed = 218 (derived; alternatives [217])
   ratifications 16: the count before the completion day (several States ratified on that day: ['Delaware', 'Wyoming', 'New Mexico'])
   ratifications 18: the count before the completion day (several States ratified on that day: ['Nebraska', 'North Carolina', 'Utah', 'Missouri', 'Wyoming'])
   ratifications 20: the count before the completion day (several States ratified on that day: ['Georgia', 'Missouri', 'Ohio', 'Utah'])
   ratifications 22: proposal date 1947-03-21 (sources also give ['1947-03-24'])
   ratifications 23: the count before the completion day (several States ratified on that day: ['Ohio', 'Kansas'])
   ratifications 23: proposal date 1960-06-16 (sources also give ['1960-06-17'])
   ratifications 24: proposal date 1962-08-27 (sources also give ['1962-09-14'])
   ratifications 26: the count before the completion day (several States ratified on that day: ['North Carolina', 'Oklahoma'])
   ratifications 27: the count before the completion day (several States ratified on that day: ['Michigan', 'New Jersey'])
   unratified: Congressional Apportionment Amendment: 11 ratifications (sources also give [10])
   unratified: Corwin Amendment: 5 ratifications (sources also give [2])
   congress_ages: John Crittenden
   congress_ages: William C. C. Claiborne

SUMMARY: 60 elections, 27 amendments, 47 presidencies, 7 members of Congress; 36 findings; 0 contradictions without explanation

RESULT: all checks passed
```

I also tested the failure path of `tools/history.py` on a copy of the data in `/tmp`. Each of these six changes gave exit 1 and a `FAIL` line: 1824 recorded as chosen by the electors with no explanation; 2000 changed to 269 to 268; the completion day of Amendment 19 moved one day; the count of Amendment 27 set to 37; a birth date that makes a President 30 years old; a third election for a President after 1951.

## Findings (neutral: what the text says and what the record shows)

1. **The model agrees with all 60 elections.** 58 were decided by a majority of the electors and 2 by the House (1800, 1824). The Senate chose the Vice President one time (1836: 147 of 294, one less than a majority).
2. **"Electors appointed" and electors who voted are different numbers in 9 elections** (1788-89, 1808, 1812, 1816, 1820, 1832, 1864, 1872, 2000). The archives.gov pages give the majority sometimes from the one count (1808, 1816, 1820, 2000) and sometimes from the other (1788-89, 1812, 1832, 1864, 1872). In no election does the choice change the outcome. `ElectorsTie.appointed_not_voting` shows where it would: 269 votes with 538 appointed and 537 voting.
3. **1800**: 73 to 73 with 138 electors; two persons had a majority, which is possible only with two votes for each elector (`Elections.election_1800`, `no_such_tie_after_1804`). Up to three persons can have a majority under that rule and four cannot (`four_majorities_impossible`).
4. **1824**: the House chose the person who was second in electoral votes (84 to 99). The fourth person (37) was not eligible.
5. **1872**: a candidate died before the electors voted. The text has no rule for that. 366 electors in the State table, 352 votes accepted for Vice President, 349 for President.
6. **1876**: the model takes the counted votes as input (185 of 369, a majority by one). The text does not say who decides between two returns from one State; the model does not decide that.
7. **14th Amendment**: the official day (9 July 1868) counts 28 of 37 with Ohio and New Jersey, which had voted to rescind. Without them the count is 26, and the 28th State came on 21 July 1868. Article V has no word on rescission (`OneShort.fourteenth`, `no_word_on_rescission`). The 15th is the same with New York (28 or 27).
8. **27th Amendment**: 74,003 days from proposal to completion. Its text has no time limit; the words "within seven years" are in the 18th, 20th, 21st and 22nd only (`TwoHundredYears.seven_years_present_and_absent`, `only_three_today`). The official 38th State was Michigan (7 May 1992). With the Kentucky ratification of 1792, found later, the 38th was Alabama on 5 May 1992, two days before the day in `data/provisions.json`.
9. **12th Amendment**: the completion day depends on whether the veto of the New Hampshire governor counts (15 June or 27 July 1804).
10. **One State short** (`OneShort`): the article on the number of Representatives had 10 of 14 (11 necessary); Kentucky became a State and ratified, and then it had 11 of 15 (12 necessary). A new State never lowers the number (`new_state_never_helps`). Titles of nobility: 12, with 13 of 17 and then 14 of 18 necessary.
11. **Equal Rights Amendment**: 35 of 50 on the last day that Congress set; 38 of 50 in 2020 if the later ratifications count and the rescissions do not. 38 of 50 is three fourths. The tool prints both counts and takes no position.
12. **Presidents**: each of the 47 presidencies began at 35 years or more (youngest: 42). Since 1951 no person was elected more than two times. Johnson (425 days of another person's term) had two elections open; Ford (895 days) had one. One person was elected four times, before 1951. The amendment says "elected"; it does not have the word "eligible" (`TenYears.the_word_is_elected`).
13. **Congress**: 5 cases in the data of a member seated below the minimum age of the text (Clay, Mason, Eaton confirmed on senate.gov; Crittenden and Claiborne from Wikipedia only). Here the model and the record differ, and the tool lists each as a finding.
14. **Article V, on its words alone**: the provisos name two clauses of Article I and the equal vote in the Senate; they do not name Article V. With the general theorem `stands_iff`, a protection stands against each sequence of amendments if and only if the limit protects itself. So on the words alone the two-step is open (`words_alone_fall`), and on the reading that the provisos protect themselves it is closed (`implied_stands`). The file states both readings and does not choose.
15. **25th Amendment**: without two thirds of both Houses the President resumes (`without_two_thirds_president_resumes`); 146 Representatives or 34 Senators are enough for that if all vote. The longest time in the model with no vote of Congress is 4 days and then 21 days. The text has no limit on a second use (`can_repeat`). If the President leaves when there is no Vice President, the amendment gives no President (`two_vacancies`).
16. **House size**: at the 2020 population (331,449,281) the words allow each size from 50 to 11,048; 435 is one for each 761,952 persons. The thirteen numbers in the text sum to 65 (read from the words of the provision by `tools/cases.py`), and with 26 Senators they give the 91 electors of the first election.
    *Corrected 2026-12-13:* that number is the resident population with the District of Columbia. With the apportionment population of the 50 States (331,108,434) the national bounds are 50 to 11,036 and 761,168 persons for each member; the per-State reading has the same upper bound when each State has 30,000 persons or more, as in 2020 (`USC/Cases/ThirtyThousand.lean`, DEV-05).

## Problems found in files that I do not own (proposed patches)

1. `data/supersession.json`, entry `a2_s1` by Amendment 25. The strike runs from "In Case of the Removal of the President from Office" through "a President shall be elected." It thus removes the words "the Congress may by Law provide for the Case of Removal, Death, Resignation or Inability, both of the President and Vice President, declaring what Officer shall then act as President". The 25th Amendment has no rule for the case where the two offices are empty at one time (see `Succession.two_vacancies`), and the succession statute depends on those words. Proposed patch: make this entry `"kind": "modified"`, or strike only through "the Same shall devolve on the VicePresident". If the integrator changes this, the citation `Succession.before_1967` still holds (it is dated 19670209).
2. `data/supersession.json`, entry `a1_s4` by Amendment 20, Section 2. The engine applies the strike on 23 January 1933. Section 5 of the same amendment says "Sections 1 and 2 shall take effect on the 15th day of October following the ratification". So for 265 days (to 15 October 1933) the operative text of the engine is ahead of the text (`Sunsets.sections_1_2_start`, `days_to_wait`). The existing theorem `no_december_meeting` (day 19330123) depends on this. Proposed patch: an optional `"day"` for an entry (here 19331015), used in place of the ratification day.
3. The same kind of note for the 18th Amendment: Section 1 says "After one year from the ratification". No strike depends on it, so no patch is necessary.
4. `tools/check.py` writes `USC/Text.lean` on each run. A tool that only checks is safer for parallel work.
5. `USC/Model.lean` defines `twoThirds`, `threeFourths` and `majority` with no `Decidable` instance. I did not use `decide` on them; where a test must be decidable I wrote the arithmetic directly and proved the link with `Iff.rfl` (`Elections.house_reads_model`, `Succession.confirmed_reads_model`).

## Lean: what to look at first when it is compiled

All files follow patterns of the reference (`cite`, `decide`, `decide +kernel`, `omega`, `rfl`, `cases`, `unfold`, `split <;> omega`, `Article.follows_sound`). These are the places with the most risk:

- `Sunsets`: each ribbon uses `Article.follows_sound (s := 0) ... (Nat.zero_le d)`. The reference starts at a day `s` with a hypothesis `s ≤ d`; I start at day 0, so the theorems have no hypothesis.
- `omega` on goals with `↔` and with `¬ (_ ∧ _)` after `unfold` (the same as in `USC/Model.lean`).
- `Succession.no_president_no_nomination` uses `simp [fillVacancy, h]`.
- `Succession.without_two_thirds_president_resumes` uses `show afterVote ... = Phase.normal` (true by reduction of `step`).
- `Entrenchment.readings_differ_only_on_the_limit` uses `cases f <;> first | rfl | exact absurd rfl h`.
- `Apportionment.possible_iff`, `Elections.tie_iff_even`: `rintro ⟨_, _⟩; omega` and `exact ⟨_, by omega⟩`.
- `USC/Model/Ribbon.lean` puts `lit` and `Article.follows` in namespace `Vidhan` (as in the reference). If a different file also copies `Days.lean`, the names collide.
- `lakefile.toml` needs no change: the files are in the `USC` library. `USC.lean` does not import `USC.Models`; the integrator can add the import.

## Table: Lean theorem -> Python check

`engine` = the operative text from `tools/check.py`. `brute force` = all values in a range, or the full computation. Checks that also read `data/history` compare the numbers in the Lean statement with the data.

| Lean file | Theorem | Python check in `tools/cases.py` | Result |
|---|---|---|---|
| `Model/Ribbon.lean` | `lit_congr` | `Ribbon.lit_congr`: brute force | ok |
| `Model/Ribbon.lean` | `follows_sound` | `Ribbon.follows_sound`: engine: the 10 ribbons hold on each sample day | ok |
| `Model/Ribbon.lean` | `lit_two` | `Ribbon.lit_two`: brute force | ok |
| `Model/Ribbon.lean` | `lit_one` | `Ribbon.lit_one`: brute force | ok |
| `Model/Entrenchment.lean` | `provisos_do_not_name_article_v` | `Entrenchment.provisos_do_not_name_article_v`: brute force | ok |
| `Model/Entrenchment.lean` | `article_v_never_amended` | `Entrenchment.article_v_never_amended`: brute force | ok |
| `Model/Entrenchment.lean` | `stands_of_protects_limit` | `Entrenchment.stands_of_protects_limit`: brute force | ok |
| `Model/Entrenchment.lean` | `two_step` | `Entrenchment.two_step`: brute force | ok |
| `Model/Entrenchment.lean` | `first_step_looks_harmless` | `Entrenchment.first_step_looks_harmless`: brute force | ok |
| `Model/Entrenchment.lean` | `stands_iff` | `Entrenchment.stands_iff`: brute force | ok |
| `Model/Entrenchment.lean` | `words_alone_fall` | `Entrenchment.words_alone_fall`: brute force | ok |
| `Model/Entrenchment.lean` | `words_alone_fell_before_1808` | `Entrenchment.words_alone_fell_before_1808`: brute force | ok |
| `Model/Entrenchment.lean` | `implied_stands` | `Entrenchment.implied_stands`: brute force | ok |
| `Model/Entrenchment.lean` | `first_step_keeps_suffrage` | `Entrenchment.first_step_keeps_suffrage`: brute force | ok |
| `Model/Entrenchment.lean` | `readings_differ_only_on_the_limit` | `Entrenchment.readings_differ_only_on_the_limit`: brute force | ok |
| `Model/Entrenchment.lean` | `consent_opens_it` | `Entrenchment.consent_opens_it`: brute force | ok |
| `Model/Entrenchment.lean` | `no_consent_keeps_it` | `Entrenchment.no_consent_keeps_it`: brute force | ok |
| `Model/Sunsets.lean` | `importation_1808_still_printed` | `Sunsets.importation_1808_still_printed`: engine: ribbon [17880621] on 24647 days | ok |
| `Model/Sunsets.lean` | `proviso_1808_still_printed` | `Sunsets.proviso_1808_still_printed`: engine: ribbon [17880621] on 24647 days | ok |
| `Model/Sunsets.lean` | `limit_1808` | `Sunsets.limit_1808`: brute force | ok |
| `Model/Sunsets.lean` | `twenty_years` | `Sunsets.twenty_years`: brute force | ok |
| `Model/Sunsets.lean` | `seven_years_18` | `Sunsets.seven_years_18`: engine: ribbon [19190116, 19331205] on 24652 days | ok |
| `Model/Sunsets.lean` | `seven_years_20` | `Sunsets.seven_years_20`: engine: ribbon [19330123] on 24649 days | ok |
| `Model/Sunsets.lean` | `seven_years_21` | `Sunsets.seven_years_21`: engine: ribbon [19331205] on 24649 days | ok |
| `Model/Sunsets.lean` | `seven_years_22` | `Sunsets.seven_years_22`: engine: ribbon [19510227] on 24649 days | ok |
| `Model/Sunsets.lean` | `no_limit_27` | `Sunsets.no_limit_27`: engine: ribbon [] on 24649 days | ok |
| `Model/Sunsets.lean` | `lit_none` | `Sunsets.lit_none`: brute force | ok |
| `Model/Sunsets.lean` | `all_four_in_time` | `Sunsets.all_four_in_time`: brute force | ok |
| `Model/Sunsets.lean` | `nearest_22` | `Sunsets.nearest_22`: brute force | ok |
| `Model/Sunsets.lean` | `effective_date_still_printed` | `Sunsets.effective_date_still_printed`: engine: ribbon [19330123] on 24649 days | ok |
| `Model/Sunsets.lean` | `sections_1_2_start` | `Sunsets.sections_1_2_start`: brute force | ok |
| `Model/Sunsets.lean` | `october_is_after` | `Sunsets.october_is_after`: brute force | ok |
| `Model/Sunsets.lean` | `october_within_a_year` | `Sunsets.october_within_a_year`: brute force | ok |
| `Model/Sunsets.lean` | `days_to_wait` | `Sunsets.days_to_wait`: brute force | ok |
| `Model/Sunsets.lean` | `exemption_still_printed` | `Sunsets.exemption_still_printed`: engine: ribbon [19510227] on 24649 days | ok |
| `Model/Sunsets.lean` | `one_person_both_clauses` | `Sunsets.one_person_both_clauses`: brute force | ok |
| `Model/Sunsets.lean` | `fourth_of_march` | `Sunsets.fourth_of_march`: engine: ribbon [18040615, 19330123] on 24652 days | ok |
| `Model/Elections.lean` | `old_rule_struck` | `Elections.old_rule_struck`: engine: words in force on a day (2 text tests) | ok |
| `Model/Elections.lean` | `march_rule_struck` | `Elections.march_rule_struck`: engine: words in force on a day (2 text tests) | ok |
| `Model/Elections.lean` | `at_most_one_winner` | `Elections.at_most_one_winner`: brute force | ok |
| `Model/Elections.lean` | `second_never_wins` | `Elections.second_never_wins`: brute force | ok |
| `Model/Elections.lean` | `three_way_no_majority` | `Elections.three_way_no_majority`: brute force | ok |
| `Model/Elections.lean` | `tie_538` | `Elections.tie_538`: brute force | ok |
| `Model/Elections.lean` | `tie_iff_even` | `Elections.tie_iff_even`: brute force | ok |
| `Model/Elections.lean` | `examples_majority` | `Elections.examples_majority`: brute force | ok |
| `Model/Elections.lean` | `election_1824` | `Elections.election_1824`: brute force | ok |
| `Model/Elections.lean` | `fourth_is_out` | `Elections.fourth_is_out`: brute force | ok |
| `Model/Elections.lean` | `two_majorities_possible` | `Elections.two_majorities_possible`: brute force | ok |
| `Model/Elections.lean` | `four_majorities_impossible` | `Elections.four_majorities_impossible`: brute force | ok |
| `Model/Elections.lean` | `election_1800` | `Elections.election_1800`: brute force | ok |
| `Model/Elections.lean` | `one_vote_less` | `Elections.one_vote_less`: brute force | ok |
| `Model/Elections.lean` | `election_1796` | `Elections.election_1796`: brute force | ok |
| `Model/Elections.lean` | `no_such_tie_after_1804` | `Elections.no_such_tie_after_1804`: brute force | ok |
| `Model/Elections.lean` | `house_reads_model` | `Elections.house_reads_model`: brute force | ok |
| `Model/Elections.lean` | `house_one_choice` | `Elections.house_one_choice`: brute force | ok |
| `Model/Elections.lean` | `house_50` | `Elections.house_50`: brute force | ok |
| `Model/Elections.lean` | `absent_states_do_not_lower_it` | `Elections.absent_states_do_not_lower_it`: brute force | ok |
| `Model/Elections.lean` | `house_can_deadlock` | `Elections.house_can_deadlock`: brute force | ok |
| `Model/Elections.lean` | `seventeen_states_stop_it` | `Elections.seventeen_states_stop_it`: brute force | ok |
| `Model/Elections.lean` | `house_1801` | `Elections.house_1801`: brute force | ok |
| `Model/Elections.lean` | `house_1825` | `Elections.house_1825`: brute force | ok |
| `Model/Elections.lean` | `deadlock_has_an_answer` | `Elections.deadlock_has_an_answer`: brute force | ok |
| `Model/Elections.lean` | `vice_president_acts` | `Elections.vice_president_acts`: brute force | ok |
| `Model/Elections.lean` | `text_names_no_person` | `Elections.text_names_no_person`: brute force | ok |
| `Model/Elections.lean` | `senate_100` | `Elections.senate_100`: brute force | ok |
| `Model/Elections.lean` | `senate_1837` | `Elections.senate_1837`: brute force | ok |
| `Model/Succession.lean` | `becomes_president_is_new` | `Succession.becomes_president_is_new`: engine: words in force on a day (2 text tests) | ok |
| `Model/Succession.lean` | `section_1_leaves_a_vacancy` | `Succession.section_1_leaves_a_vacancy`: brute force | ok |
| `Model/Succession.lean` | `section_1_gives_a_president` | `Succession.section_1_gives_a_president`: brute force | ok |
| `Model/Succession.lean` | `two_vacancies` | `Succession.two_vacancies`: brute force | ok |
| `Model/Succession.lean` | `no_president_no_nomination` | `Succession.no_president_no_nomination`: brute force | ok |
| `Model/Succession.lean` | `both_houses_confirm` | `Succession.both_houses_confirm`: brute force | ok |
| `Model/Succession.lean` | `confirmed_reads_model` | `Succession.confirmed_reads_model`: brute force | ok |
| `Model/Succession.lean` | `the_two_times` | `Succession.the_two_times`: brute force | ok |
| `Model/Succession.lean` | `neither_elected` | `Succession.neither_elected`: brute force | ok |
| `Model/Succession.lean` | `without_two_thirds_president_resumes` | `Succession.without_two_thirds_president_resumes`: brute force | ok |
| `Model/Succession.lean` | `with_two_thirds_vice_president_continues` | `Succession.with_two_thirds_vice_president_continues`: brute force | ok |
| `Model/Succession.lean` | `one_house_is_enough` | `Succession.one_house_is_enough`: brute force | ok |
| `Model/Succession.lean` | `section_3_ends_at_once` | `Succession.section_3_ends_at_once`: brute force | ok |
| `Model/Succession.lean` | `section_4_does_not_end_at_once` | `Succession.section_4_does_not_end_at_once`: brute force | ok |
| `Model/Succession.lean` | `four_days_no_answer` | `Succession.four_days_no_answer`: brute force | ok |
| `Model/Succession.lean` | `twenty_one_days_no_decision` | `Succession.twenty_one_days_no_decision`: brute force | ok |
| `Model/Succession.lean` | `longest_without_a_vote` | `Succession.longest_without_a_vote`: brute force | ok |
| `Model/Succession.lean` | `can_repeat` | `Succession.can_repeat`: brute force | ok |
| `Model/Succession.lean` | `president_can_ask_again` | `Succession.president_can_ask_again`: brute force | ok |
| `Model/Apportionment.lean` | `ceiling_never_amended` | `Apportionment.ceiling_never_amended`: brute force | ok |
| `Model/Apportionment.lean` | `no_435` | `Apportionment.no_435`: engine: words in force on a day (2 text tests) | ok |
| `Model/Apportionment.lean` | `ceiling` | `Apportionment.ceiling`: brute force | ok |
| `Model/Apportionment.lean` | `bounds` | `Apportionment.bounds`: brute force | ok |
| `Model/Apportionment.lean` | `every_size_between` | `Apportionment.every_size_between`: brute force | ok |
| `Model/Apportionment.lean` | `possible_iff` | `Apportionment.possible_iff`: brute force | ok |
| `Model/Apportionment.lean` | `growth_keeps_it` | `Apportionment.growth_keeps_it`: brute force | ok |
| `Model/Apportionment.lean` | `first_house` | `Apportionment.first_house`: brute force | ok |
| `Model/Apportionment.lean` | `first_floor` | `Apportionment.first_floor`: brute force | ok |
| `Model/Apportionment.lean` | `first_electors` | `Apportionment.first_electors`: brute force | ok |
| `Model/Apportionment.lean` | `first_ceiling` | `Apportionment.first_ceiling`: brute force | ok |
| `Model/Apportionment.lean` | `first_majority` | `Apportionment.first_majority`: brute force | ok |
| `Model/Apportionment.lean` | `one_is_always_allowed` | `Apportionment.one_is_always_allowed`: brute force | ok |
| `Model/Apportionment.lean` | `small_state` | `Apportionment.small_state`: brute force | ok |
| `Model/Apportionment.lean` | `state_most` | `Apportionment.state_most`: brute force | ok |
| `Cases/TenYears.lean` | `acting_counts` | `TenYears.acting_counts`: brute force | ok |
| `Cases/TenYears.lean` | `two_years_exactly` | `TenYears.two_years_exactly`: brute force | ok |
| `Cases/TenYears.lean` | `ten_years_is_the_most` | `TenYears.ten_years_is_the_most`: brute force | ok |
| `Cases/TenYears.lean` | `one_day_more_costs_four_years` | `TenYears.one_day_more_costs_four_years`: brute force | ok |
| `Cases/TenYears.lean` | `johnson_and_ford` | `TenYears.johnson_and_ford`: brute force | ok |
| `Cases/TenYears.lean` | `the_word_is_elected` | `TenYears.the_word_is_elected`: engine: words in force on a day (4 text tests) | ok |
| `Cases/TenYears.lean` | `no_limit_before_1951` | `TenYears.no_limit_before_1951`: brute force | ok |
| `Cases/TwoHundredYears.lean` | `seven_years_present_and_absent` | `TwoHundredYears.seven_years_present_and_absent`: engine: words in force on a day (5 text tests) | ok |
| `Cases/TwoHundredYears.lean` | `no_clock_in_27` | `TwoHundredYears.no_clock_in_27`: brute force | ok |
| `Cases/TwoHundredYears.lean` | `no_clock_in_article_v` | `TwoHundredYears.no_clock_in_article_v`: brute force | ok |
| `Cases/TwoHundredYears.lean` | `only_three_today` | `TwoHundredYears.only_three_today`: brute force | ok |
| `Cases/TwoHundredYears.lean` | `two_hundred_and_two` | `TwoHundredYears.two_hundred_and_two`: brute force | ok |
| `Cases/TwoHundredYears.lean` | `would_have_failed` | `TwoHundredYears.would_have_failed`: brute force | ok |
| `Cases/TwoHundredYears.lean` | `in_force_from` | `TwoHundredYears.in_force_from`: brute force | ok |
| `Cases/TwoHundredYears.lean` | `thirty_eight` | `TwoHundredYears.thirty_eight`: brute force | ok |
| `Cases/TwoHundredYears.lean` | `the_bar_moved` | `TwoHundredYears.the_bar_moved`: brute force | ok |
| `Cases/ElectorsTie.lean` | `tie` | `ElectorsTie.tie`: brute force | ok |
| `Cases/ElectorsTie.lean` | `tie_goes_to_the_house` | `ElectorsTie.tie_goes_to_the_house`: brute force | ok |
| `Cases/ElectorsTie.lean` | `even_since_1964` | `ElectorsTie.even_since_1964`: brute force | ok |
| `Cases/ElectorsTie.lean` | `one_elector` | `ElectorsTie.one_elector`: brute force | ok |
| `Cases/ElectorsTie.lean` | `appointed_not_voting` | `ElectorsTie.appointed_not_voting`: brute force | ok |
| `Cases/ElectorsTie.lean` | `twenty_six` | `ElectorsTie.twenty_six`: brute force | ok |
| `Cases/ElectorsTie.lean` | `house_tie` | `ElectorsTie.house_tie`: brute force | ok |
| `Cases/ElectorsTie.lean` | `margin_of_two` | `ElectorsTie.margin_of_two`: brute force | ok |
| `Cases/ElectorsTie.lean` | `then_the_vice_president_elect` | `ElectorsTie.then_the_vice_president_elect`: brute force | ok |
| `Cases/ElectorsTie.lean` | `then_a_law` | `ElectorsTie.then_a_law`: brute force | ok |
| `Cases/ElectorsTie.lean` | `three_numbers` | `ElectorsTie.three_numbers`: brute force | ok |
| `Cases/ThirtyThousand.lean` | `eleven_thousand` | `ThirtyThousand.eleven_thousand`: brute force | ok |
| `Cases/ThirtyThousand.lean` | `what_the_words_allow` | `ThirtyThousand.what_the_words_allow`: brute force | ok |
| `Cases/ThirtyThousand.lean` | `sizes` | `ThirtyThousand.sizes`: brute force | ok |
| `Cases/ThirtyThousand.lean` | `one_for_each` | `ThirtyThousand.one_for_each`: brute force | ok |
| `Cases/ThirtyThousand.lean` | `how_far` | `ThirtyThousand.how_far`: brute force | ok |
| `Cases/ThirtyThousand.lean` | `the_word_is_exceed` | `ThirtyThousand.the_word_is_exceed`: engine: words in force on a day (3 text tests) | ok |
| `Cases/ThirtyThousand.lean` | `first_house_needed` | `ThirtyThousand.first_house_needed`: brute force | ok |
| `Cases/OneShort.lean` | `needed_is_least` | `OneShort.needed_is_least`: brute force | ok |
| `Cases/OneShort.lean` | `needed_table` | `OneShort.needed_table`: brute force | ok |
| `Cases/OneShort.lean` | `new_state_never_helps` | `OneShort.new_state_never_helps`: brute force | ok |
| `Cases/OneShort.lean` | `kentucky` | `OneShort.kentucky`: brute force | ok |
| `Cases/OneShort.lean` | `still_pending` | `OneShort.still_pending`: brute force | ok |
| `Cases/OneShort.lean` | `titles_of_nobility` | `OneShort.titles_of_nobility`: brute force | ok |
| `Cases/OneShort.lean` | `fourteenth` | `OneShort.fourteenth`: brute force | ok |
| `Cases/OneShort.lean` | `twelve_days` | `OneShort.twelve_days`: brute force | ok |
| `Cases/OneShort.lean` | `fifteenth` | `OneShort.fifteenth`: brute force | ok |
| `Cases/OneShort.lean` | `no_word_on_rescission` | `OneShort.no_word_on_rescission`: brute force | ok |

## Data sources, and what is not confirmed

Sources (all read with WebFetch on 2026-12-11; URLs are in the data files):

- Elections: the archives.gov page of each of the 60 elections (`https://www.archives.gov/electoral-college/<year>`), and the totals of the Wikipedia table of Electoral College margins.
- Ratifications: GPO Constitution Annotated 1992 (ratification notes), the Wikipedia list of amendments, CRS report 97-922, and the Wikipedia pages of the 14th, 15th, 25th and 27th Amendments for the order of the States.
- Presidents: two Wikipedia tables (list of presidents; presidents by age). No government source was read for these.
- Congress ages: senate.gov (youngest Senator) and the Wikipedia list of youngest members.
- Population 2020: census.gov press release. Confirmation votes of 1973 and 1974: CRS report 98-730.

Not confirmed, or sources do not agree (the data files mark each):

- 1788-89: the number of electors appointed (72, or 73). archives.gov gives only the 69 who voted; the number is derived from the Wikipedia account.
- 1812: 218 appointed is derived (217 on archives.gov, and one Ohio elector who did not vote, from a Wikipedia footnote).
- Amendments 16, 18, 20, 23, 26: several States ratified on the completion day, and the source does not give the count before that day. For the 18th, Nebraska as the 36th State is the usual account and was not confirmed from a primary source.
- Proposal dates where sources differ: Amendment 22 (21 or 24 March 1947), 23 (16 or 17 June 1960), 24 (27 August or 14 September 1962).
- Congressional Apportionment Amendment: 11 ratifications (Wikipedia) or 10 (CRS). Corwin Amendment: 5 (Wikipedia) or 2 (CRS).
- Equal Rights Amendment: the number of rescissions (5 or 6).
- Congress ages: Crittenden and Claiborne (Wikipedia only); no birth dates were read, so ages are as the sources give them.
- Days of ratification were compared with `data/provisions.json`: all 27 are equal; no mismatch.

## Not done

- Lean is not compiled.
- No per-State electoral votes and no popular votes in the election data.
- The elections data has no record of the dates of the House ballots; the numbers of States in 1801 and 1825 come from the admission dates.
- `tools/history.py` does not test the 14-year residence rule or the citizenship rule for Presidents, and it has no data on Vice Presidents who acted under Section 3 of the 25th Amendment.
- Apportionment by State (census by census) is not in the data; the ceiling is tested only for the nation and for the first House.
