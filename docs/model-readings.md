# Model readings: what each Lean model reads, and how

The Lean kernel checks that each theorem follows from the definitions. It does not check that a definition is a good
reading of the words. This file is the record of that step: for each definition that encodes a rule in
`USC/Model.lean` and `USC/Model/*.lean`, the words that it reads, what it does, and each choice of reading that the
text does not force.

Each entry has these fields:

- **Words:** the quoted words (the `cite` name, if there is one, and the quotation). A `cite` is checked against the
  text in force on its day (`yyyymmdd`).
- **Model:** the definition in plain words, with its name and `file:line`.
- **Inputs:** what each input means, and what number each fraction is of.
- **Choice:** each choice of reading that the text does not force, the other plausible readings, and `stated` (a Lean
  comment states the choice) or `undisclosed`.
- **Omits:** what the model leaves out.
- **Kind of claim:** textual (what the words say), historical (data of past events) or doctrinal (practice or courts).
- **Theorems:** the theorems whose meaning changes if another reading is used.

Slice 10a wrote the first three groups below, and slice 10b the other four. Each choice that was `undisclosed`
before these slices now has a Lean doc comment ("since slice 10a" or "since slice 10b"), so the tables show each choice
as `stated`. No `def`, `structure`, `inductive` or statement changed. Nobody with legal training has reviewed these
readings yet. The audit record is `reports/faithfulness-v1.md`. Slice 17f added the group for
`USC/Model/Presentment.lean`, whose choices were stated when the module was written. Slice 18e added the group for
`USC/Model/Compensation.lean` in the same way.

## `USC/Model.lean`

### `twoThirds`

- **Words:** `v_propose` "two thirds of both Houses"; `v_convention` "two thirds of the several States";
  `ec_house_quorum` "a member or members from two-thirds of the states".
- **Model:** `twoThirds yes n` is `2 * n ≤ 3 * yes`: `yes` is not less than two thirds of `n` (`USC/Model.lean:24`).
- **Inputs:** `yes` is the yes count; `n` is the number that the fraction is of. The definition does not fix `n`. The
  examples use 435 Representatives, 100 Senators and 50 States, that is, the whole membership.
- **Choice:**
  1. Exactly two thirds is enough ("two thirds" read as "not less than"). The alternative "more than two thirds" is
     weak, but the text does not exclude it. `stated` (since slice 10a).
  2. The denominator. For Article V and the 25th Amendment the examples take `n` as the whole membership, which is the
     case in which each member votes. The alternatives are two thirds of the members present (a quorum) or of the
     votes given; under them fewer yes votes can be enough. For the States (`convention_50`, `house_quorum`) the
     text says "of the several States" and "of the states", so the whole number is the plain reading. `stated`
     (since slice 10a).
- **Omits:** practice and court decisions on the denominator; abstentions; the quorum rules of each House.
- **Kind of claim:** textual. The denominator, for the Houses, is also a doctrinal question that the model does not
  decide.
- **Theorems:** `propose_house`, `propose_senate` (290 and 67 are correct only if all members vote), `convention_50`,
  `one_third_blocks`, `house_quorum`; `Succession.without_two_thirds_president_resumes`,
  `Succession.with_two_thirds_vice_president_continues` (both through `afterVote`); `Elections.house_reads_model`.

### `threeFourths`

- **Words:** `v_ratify` "three fourths of the several States".
- **Model:** `threeFourths yes n` is `3 * n ≤ 4 * yes` (`USC/Model.lean:29`).
- **Inputs:** `yes` is the States that ratified; `n` is the number of States at the time.
- **Choice:**
  1. Exactly three fourths is enough ("three fourths" read as "not less than"). The alternative "more than three
     fourths" is weak, but the text does not exclude it. `stated` (since slice 10a).
  2. Each ratification counts once, and a rescission is not in the model. The alternative is that a rescission
     before three fourths takes the State out of `yes`. `stated` (since slice 10a).
- **Omits:** the time limits that Congress sets; the question which States count as "the several States" at a date.
- **Kind of claim:** textual.
- **Theorems:** `ratify_50`, `ratify_13`, `blocking`, `thirteen_block`.

### `majority`

- **Words:** `ec_majority_text` "a majority of the whole number of Electors appointed"; `ec_house_choice` "a majority
  of all the states shall be necessary to a choice"; and the 25th Amendment, Section 2 (`Succession`).
- **Model:** `majority yes n` is `n < 2 * yes`: more than half of `n` (`USC/Model.lean:35`).
- **Inputs:** `yes` is the votes for one person; `n` is the number that the majority is of. Each use takes `n` from
  the words of its rule: the whole number of Electors appointed (538 in `electors_majority`, that is, all appointed),
  all the States (50), the whole number of Senators (100). In `Succession.confirmed`, `n` is the votes given.
- **Choice:**
  1. A tie is not a majority ("more than half"). There is no plausible alternative; `stated`.
  2. The denominator is a parameter, and the examples take it from the words. The alternative for "a majority vote of
     both Houses" is a majority of the members present or of the whole membership. `stated` (since slice 10a: here
     and in `Succession.confirmed`).
- **Omits:** a plurality rule (the text has none for these votes).
- **Kind of claim:** textual.
- **Theorems:** `electors_majority`, `electors_tie`, `one_winner`, `house_choice`, `house_tie`, `senate_choice`;
  `Elections.count12_elected_has_majority`, `at_most_one_winner`, `second_never_wins`, `three_way_no_majority`,
  `election_1824`, `senate_1837`, `two_majorities_possible`, `four_majorities_impossible`;
  `Succession.confirmed_reads_model`.

### `electors`

- **Words:** Article II, Section 1 (no `cite`) "a Number of Electors, equal to the whole Number of Senators and
  Representatives to which the State may be entitled in the Congress"; `ec_dc` "in no event more than the least
  populous State".
- **Model:** `electors r s d` is `r + s + d` (`USC/Model.lean:77`).
- **Inputs:** Representatives, Senators and Electors of the District: numbers of seats, not of persons.
- **Choice:** the result is the number of Electors to which the States and the District are entitled. The 12th
  Amendment counts the Electors "appointed", which can be fewer (a State that appoints none). `Elections.count12`
  takes the number appointed as its own input. `stated` (since slice 10a).
- **Omits:** the limit on `district` from the 23rd Amendment (`ec_dc`); the number 435, which is a law, not the text.
- **Kind of claim:** textual (435 is a parameter).
- **Theorems:** `electors_now`; `electors_majority` and `electors_tie` take 538 as all appointed.

### `maxElections` and `tenure`

- **Words:** `terms_twice` "elected to the office of the President more than twice"; `terms_two_years` "for more than
  two years of a term to which some other person was elected President"; `terms_once` "more than once"; and
  Article II, Section 1 (no `cite`; the test `Charter.president_term_four_years` checks these words) "He shall hold
  his Office during the Term of four Years", which gives the `4 * year` of `tenure`.
- **Model:** `maxElections served year` is 1 if `served` is more than two years, else 2 (`USC/Model.lean:116`).
  `tenure served year` is `served` plus 4 years for each election (`USC/Model.lean:123`).
- **Inputs:** `year` is the length of a year in any unit; `served` is the time that the person held the office of
  President, or acted as President, in a term to which another person was elected.
- **Choice:**
  1. "more than two years" is strict: exactly two years gives two elections. This is the plain reading; `stated`
     (since slice 10a).
  2. Each year has the same length, and each elected term is exactly 4 years and is served in full. The alternative
     is calendar time (leap days, the shorter term of 1933 under the 20th Amendment). `stated` (since slice 10a).
  3. Only one path is counted: time in another person's term, then terms by election. The 22nd Amendment limits
     elections, not service. A path by which a person becomes or acts as President without an election, after two
     elections, is not in the model. `stated` (since slice 10a).
- **Omits:** the exception for the person who was President when Congress proposed the amendment ("this Article shall
  not apply to any person holding the office of President when this Article was proposed by the Congress"); the
  12th Amendment words on persons "constitutionally ineligible to the office of President".
- **Kind of claim:** textual.
- **Theorems:** `tenure_le_ten_years` (its "No person can be President for more than 10 years" is true only on the
  path that the model counts), `ten_years_possible`.

### `minAge`

- **Words:** `age_representative` "attained to the Age of twenty five Years"; `age_senator` "attained to the Age of
  thirty Years"; `age_president` "attained to the Age of thirty five Years".
- **Model:** 25, 30 and 35 for the three offices of `Office` (`USC/Model.lean:143`).
- **Inputs:** an office; ages in whole years.
- **Choice:** the time at which the age is tested (the election or the first day in office) is not in the model; the
  theorem compares numbers only, so the choice does not change it. `stated` (since slice 10a).
- **Omits:** citizenship and residence (inhabitant) qualifications.
- **Kind of claim:** textual. (The record of members seated below the age is historical, in `tools/history.py`.)
- **Theorems:** `president_age_is_enough` (not changed by the choice).

### Summary for `USC/Model.lean`

| Definition | Choice | Status | Kind of claim |
|---|---|---|---|
| `twoThirds` | exactly two thirds is enough | stated | textual |
| `twoThirds` | denominator of the Houses: whole membership in the examples (vs. present, votes given) | stated | textual, doctrinal question |
| `threeFourths` | exactly three fourths is enough (vs. more than three fourths) | stated | textual |
| `threeFourths` | no rescission | stated | textual |
| `majority` | more than half; a tie is not a majority | stated | textual |
| `majority` | denominator from the words of each rule (vs. votes given) | stated | textual |
| `electors` | entitled, not appointed | stated | textual |
| `maxElections` | "more than two years" is strict | stated | textual |
| `maxElections`, `tenure` | uniform years, full 4-year terms | stated | textual |
| `tenure` | only the path by election is counted | stated | textual |
| `minAge` | time of the age test not modeled | stated | textual |

## `USC/Model/Succession.lean`

The 25th Amendment. Days here are counts of ends of days (`dayPasses`), not `yyyymmdd` numbers. The `cite` days are
`19670210`.

### `Offices` and `presidentLeaves`

- **Words:** `s1_becomes_president` "In case of the removal of the President from office or of his death or
  resignation, the Vice President shall become President."
- **Model:** `Offices` records only whether each office has a person (`Succession.lean:50`). `presidentLeaves` gives
  the office of President to the Vice President, if there is one, and leaves the office of Vice President empty
  (`Succession.lean:57`).
- **Inputs:** two Booleans.
- **Choice:** removal, death and resignation are one event. With no Vice President the result is no President; who
  acts then is a law of Congress (Article II). `stated` (`two_vacancies`).
- **Omits:** the persons; the law of succession of Congress.
- **Kind of claim:** textual.
- **Theorems:** `section_1_leaves_a_vacancy`, `section_1_gives_a_president`, `two_vacancies`, `neither_elected`.

### `confirmed`

- **Words:** `s2_nominate` "the President shall nominate a Vice President who shall take office upon confirmation by
  a majority vote of both Houses of Congress".
- **Model:** a majority of `houseN` in the House and of `senateN` in the Senate (`Succession.lean:62`).
- **Inputs:** `houseYes`, `senateYes` are the yes votes; `houseN`, `senateN` are the votes given in each House.
- **Choice:** "a majority vote" is a majority of the votes given. The alternatives are a majority of the members
  present or of the whole membership; with all members voting the three are the same. `stated` (`confirmed_reads_model`;
  the alternatives since slice 10a).
- **Omits:** the quorum of each House; the rules of each House for the vote.
- **Kind of claim:** textual. The votes of 1973 and 1974 in `the_two_times` are historical (CRS report 98-730).
- **Theorems:** `both_houses_confirm`, `confirmed_reads_model`, `the_two_times`, `neither_elected`.

### `fillVacancy`

- **Words:** `s2_nominate` (above).
- **Model:** if there is a President, no Vice President, and `confirmed`, both offices are full (`Succession.lean:68`).
- **Inputs:** `Offices` and the four vote counts of `confirmed`.
- **Choice:** the nomination and the two votes are one step; the model does not record the person or the time.
  `stated` (since slice 10a).
- **Omits:** the nominee; a nomination that fails and a second nomination.
- **Kind of claim:** textual.
- **Theorems:** `no_president_no_nomination`, `neither_elected`, `fillVacancy_preserves_no_orphan`.

### `Phase`, `Event`, `step` and `acting`: the four-day allocation of the powers

- **Words:** `s3_own_declaration`; `s4_others_declare` "the Vice President shall immediately assume the powers and
  duties of the office as Acting President"; `s4_four_days` "he shall resume the powers and duties of his office
  unless the Vice President and a majority of either the principal officers of the executive department or of such
  other body as Congress may by law provide, transmit within four days".
- **Model:** `Phase` (`Succession.lean:112`) is who has the powers and which clock runs. `Event`
  (`Succession.lean:125`) is a declaration, the end of a day or a vote. `step` (`Succession.lean:164`) gives the next
  phase. `acting` (`Succession.lean:180`) is true in each phase except `normal`, so also in `fourDays`.
- **Inputs:** `presidentAble` is both the Section 3 "declaration to the contrary" and the Section 4 declaration "that no
  inability exists". `othersDeclare` is the declaration of the Vice President and a majority of the officers.
- **Choice:**
  1. **The four days.** After the President declares that no inability exists, the Vice President stays Acting
     President during the four days (`acting (.fourDays _) = true`). The header of `Succession.lean` attributes
     this reading to the committee reports of 1965; no source URL for that attribution is recorded, so it is not
     confirmed. The other reading gives the powers back to the President at once, and the Vice President takes them again
     only if the answer comes ("shall resume ... unless"). `stated` (header of `Succession.lean`, and `acting`).
  2. One event `presidentAble` for the two declarations of the President. `stated` (`Event`).
  3. An event that the text does not give for a phase leaves the phase unchanged (for example, a declaration of
     inability by the President while Section 4 is in use). Section 4 can start while Section 3 is in use. The
     alternative for the second point is that Section 4 cannot start while the President has declared an inability.
     `stated` (since slice 10a, on `step`).
- **Omits:** the "other body" that Congress may provide; the check that a majority of the officers signed; the
  transmission to the President pro tempore and the Speaker; when Section 4 should be used.
- **Kind of claim:** textual. The attribution of the four-day reading to the committee reports of 1965 is a
  historical claim with no recorded source; it is not confirmed.
- **Theorems:** for choice 1: `longest_without_a_vote`, `longest_without_a_vote_general`,
  `longest_without_a_vote_bound` (under the other reading the Vice President does not act during the four days, so
  "acts for not more than 25 ends of days" counts differently). For choices 2 and 3: `section_3_ends_at_once`,
  `section_4_does_not_end_at_once`, `can_repeat`, `contests_return_to_normal`, `can_repeat_without_limit`,
  `president_can_ask_again`, `step_keeps_clock`, `run_keeps_clock`, `run_clock_bounds`.

### `fourDaysTick`: the count of the four days

- **Words:** `s4_four_days` "transmit within four days".
- **Model:** `fourDays d` goes to `fourDays (d + 1)` at the end of a day while `d < 4`, and to `normal` after that
  (`Succession.lean:152`).
- **Inputs:** `fourDays 0` is the day of the President's declaration; each `dayPasses` is the end of a day.
- **Choice:** the day of the declaration is not counted, and an answer is in time until the end of the fourth day
  after it. The alternatives are four periods of 24 hours from the declaration, or the day of the declaration counted
  as the first day; under them the time for the answer ends earlier, by less than one day or by one day. `stated`
  (since slice 10a; `four_days_no_answer` also states the count).
- **Omits:** hours; the time at which a declaration is received.
- **Kind of claim:** textual.
- **Theorems:** `four_days_no_answer`, `run_days_fourDays`, `longest_without_a_vote`,
  `longest_without_a_vote_general`, `longest_without_a_vote_bound`, `run_clock_bounds`.

### `congressTick`: the twenty-one days

- **Words:** `s4_twenty_one_days` "within twenty-one days after receipt of the latter written declaration";
  `s4_forty_eight_hours`. The text continues (no `cite`): "or, if Congress is not in session, within twenty-one days
  after Congress is required to assemble".
- **Model:** the same count as `fourDaysTick`, with 21 (`Succession.lean:159`).
- **Inputs:** `congress 0` is the day on which Congress receives the answer.
- **Choice:**
  1. The count of days is the same as for the four days. `stated` (since slice 10a).
  2. Only the first start of the clock is modeled. For a Congress not in session, the text starts the 21 days when
     Congress is required to assemble, that is, up to forty-eight hours later. So the bounds of 21 and 25 days are for
     a Congress in session. `stated` (since slice 10a).
- **Omits:** the second start; the forty-eight hours to assemble.
- **Kind of claim:** textual.
- **Theorems:** `twenty_one_days_no_decision`, `run_days_congress`, `longest_without_a_vote`,
  `longest_without_a_vote_general`, `longest_without_a_vote_bound`, `run_clock_bounds`.

### `afterVote`: the vote denominators

- **Words:** `s4_two_thirds` "determines by two-thirds vote of both Houses that the President is unable to discharge
  the powers and duties of his office, the Vice President shall continue to discharge the same as Acting President;
  otherwise, the President shall resume the powers and duties of his office".
- **Model:** with two thirds of `houseN` and of `senateN` (exactly two thirds is enough), the Vice President
  continues (`declaredByOthers`); else `normal` (`Succession.lean:144`).
- **Inputs:** `houseYes`, `senateYes` are the votes for "unable"; `houseN`, `senateN` are the votes given. The
  examples (290 of 435, 67 of 100) are the case in which all members vote.
- **Choice:**
  1. The denominator is the votes given. The alternatives are two thirds of the members present or of the whole
     membership. With all members voting they are the same; with absent members, "of the whole membership" needs more
     yes votes. `stated` (`Event.vote` names the votes given; the alternatives since slice 10a).
  2. One vote decides: a vote without two thirds returns the powers at once. The alternative is that Congress can vote
     again within the twenty-one days, and the President resumes only when no vote of two thirds came in that time.
     `stated` (since slice 10a).
- **Omits:** the quorum of each House; the rules of each House for the vote.
- **Kind of claim:** textual.
- **Theorems:** `without_two_thirds_president_resumes`, `with_two_thirds_vice_president_continues`,
  `one_house_is_enough` (its "146 Representatives against" is for all members voting), `twenty_one_days_no_decision`,
  `can_repeat`, `contests_return_to_normal`, `can_repeat_without_limit`, `president_can_ask_again`.

### Summary for `USC/Model/Succession.lean`

| Definition | Choice | Status | Kind of claim |
|---|---|---|---|
| `presidentLeaves` | one event for removal, death, resignation; no President if no Vice President | stated | textual |
| `confirmed` | majority of the votes given (vs. present, whole membership) | stated | textual |
| `fillVacancy` | nomination and votes are one step | stated | textual |
| `acting` | the Vice President acts during the four days | stated | textual |
| `Event` | one event for the two declarations of the President | stated | textual |
| `step` | other events change nothing; Section 4 can start during Section 3 | stated | textual |
| `fourDaysTick` | day of the declaration not counted; whole days | stated | textual |
| `congressTick` | same count; only the start for a Congress in session | stated | textual |
| `afterVote` | two thirds of the votes given (vs. present, whole membership) | stated | textual |
| `afterVote` | one vote decides | stated | textual |

## `USC/Model/Elections.lean`

The 12th Amendment, Article II before 1804, and the 20th Amendment, Section 3. The model takes the counted votes as
its input; which votes to count is not in the model (stated in the header).

### `count12`

- **Words:** `greatest_number` "The person having the greatest Number of votes for President, shall be the President,
  if such number be a majority of the whole number of Electors appointed".
- **Model:** if exactly one place has a majority of `n` (`majorities`), that person is elected; else the House chooses
  (`Elections.lean:85`).
- **Inputs:** `votes` are the counted votes for President of each person; `n` is the Electors appointed.
- **Choice:**
  1. `n` is the Electors appointed. The alternative is the Electors who voted; the two differ in 10 elections and no
     result changes (`tools/history.py`). `stated` (`n` since before; the alternative since slice 10a).
  2. If two places have a majority (possible only if the votes are more than `n`), the result is `house`. The text
     cannot give this case with one vote for each elector. `stated` (since slice 10a).
- **Omits:** the count itself (who counts, disputed votes: 1872, 1876); the Vice President.
- **Kind of claim:** textual; the elections in the examples are historical (`data/history/elections.json`).
- **Theorems:** `count12_elected_has_majority`, `tie_538`, `examples_majority`, `election_1824`,
  `houseList_from_house`.

### `countOld`

- **Words:** `two_persons` "vote by Ballot for two Persons"; Article II, Section 1 (no `cite`) "The Person having
  the greatest Number of Votes shall be the President, if such Number be a Majority of the whole Number of Electors
  appointed", which gives the main branch; `more_than_one_majority` "if there be more than one who
  have such Majority, and have an equal Number of Votes, then the House of Representatives shall immediately chuse by
  Ballot one of them for President"; `five_highest`.
- **Model:** if the greatest number is a majority of `n`, the one leader is elected, or the House chooses among tied
  leaders (`houseTie`); with no majority, the House chooses (`Elections.lean:93`).
- **Inputs:** `votes` are all the votes (two for each elector); `n` is the Electors appointed, not the votes (`2 * n`).
- **Choice:** the majority is of the Electors, not of the votes ("a Majority of the whole Number of Electors
  appointed"). This is the plain reading; `stated` (since slice 10a). With no majority the result is `house`; the
  "five highest" are not in the model. `stated` (since slice 10a).
- **Omits:** the list of the five highest; the choice of the Vice President (the second person).
- **Kind of claim:** textual; 1796 and 1800 are historical.
- **Theorems:** `election_1800`, `one_vote_less`, `election_1796`.

### `houseList`: the tie at the third place

- **Words:** `not_exceeding_three` "from the persons having the highest numbers not exceeding three on the list of
  those voted for as President, the House of Representatives shall choose immediately, by ballot, the President".
- **Model:** a place is eligible if its number is positive and fewer than three places have a strictly greater
  number (`Elections.lean:164`).
- **Inputs:** `votes` are the counted votes for President.
- **Choice:**
  1. **Ties at the third place.** All the persons in the tie are eligible, so the list can have more than three
     persons (`houseList_tie`: `[10, 9, 8, 8]` gives four). Alternatives: (a) all the persons in the tie are out, so
     the list has two; (b) "the highest numbers not exceeding three" counts numbers of votes, not persons, so each
     person with one of the three highest different numbers is eligible (for `[10, 10, 9, 8]` this includes the
     person with 8, whom this model excludes); (c) the House or some other rule breaks the tie. `stated` (the tie and
     its result before; the alternatives since slice 10a).
  2. A person with no votes is not eligible ("those voted for"). `stated`.
- **Omits:** the House's own rules for a tie.
- **Kind of claim:** textual. In 1824, the one choice by the House under the 12th Amendment, there was no such tie.
- **Theorems:** `mem_houseList`, `houseList_up_closed`, `leaders_in_houseList`, `houseList_from_house`,
  `houseList_1824`, `houseList_tie`. `houseList_le_three_of_nodup` is about lists without equal numbers, where the
  readings give the same list.

### `houseChooses`

- **Words:** `by_states` "the votes shall be taken by states, the representation from each state having one vote";
  `quorum_and_choice` "a quorum for this purpose shall consist of a member or members from two-thirds of the states,
  and a majority of all the states shall be necessary to a choice".
- **Model:** `present` is at least two thirds of `states`, and `v` is a majority of `states` (`Elections.lean:345`).
- **Inputs:** `states` is all the States; `present` is the States with a member present; `v` is the States that vote
  for the person.
- **Choice:** the majority is of all the States, not of those present. This is what the words say; `stated`
  (`absent_states_do_not_lower_it`).
- **Omits:** how the members of a State decide its one vote, and a divided State (a rule of the House); full ballots
  (`house_can_deadlock` says so).
- **Kind of claim:** textual; 1801 and 1825 are historical.
- **Theorems:** `house_reads_model`, `house_one_choice`, `house_50`, `absent_states_do_not_lower_it`,
  `house_can_deadlock`, `seventeen_states_stop_it`, `house_1801`, `house_1825`.

### `AtNoon` and `atNoon`

- **Words:** `not_chosen_in_time` "If a President shall not have been chosen before the time fixed for the beginning of
  his term, or if the President elect shall have failed to qualify, then the Vice President elect shall act as
  President until a President shall have qualified"; `neither_qualified`.
- **Model:** a President who has qualified, or else the Vice President elect acts, or else the person that a law of
  Congress names (`Elections.lean:397`).
- **Inputs:** the first Boolean: a President has been chosen and has qualified. The second: the Vice President elect
  has qualified (`deadlock_has_an_answer` names it `vicePresidentChosen`).
- **Choice:** the model reads only the second sentence of the 20th Amendment, Section 3. Its first sentence (the
  President elect has died: the Vice President elect becomes President), Section 4, and the rule before 1933
  (`vice_president_acts_1804`) are not in this definition. `stated` (since slice 10a).
- **Omits:** the time after noon ("until a President shall have qualified"); the law of Congress itself.
- **Kind of claim:** textual.
- **Theorems:** `deadlock_has_an_answer`, `vice_president_acts`, `text_names_no_person`.

### `senateChooses`

- **Words:** `senate_two_highest` "from the two highest numbers on the list, the Senate shall choose the
  Vice-President"; and (no `cite`) "a quorum for the purpose shall consist of two-thirds of the whole number of
  Senators, and a majority of the whole number shall be necessary to a choice".
- **Model:** `present` is at least two thirds of `senators`, and `v` is a majority of `senators`
  (`Elections.lean:418`).
- **Inputs:** `senators` is the whole number of Senators; `present` the Senators present; `v` the votes for the person.
- **Choice:** the whole number is taken as given. The text does not say if a vacant seat is in it; the alternative
  (only the Senators chosen and sworn) gives a smaller number. `stated` (since slice 10a; the old comment said "two
  thirds of all the Senators present", which is now "a quorum requires two thirds of the whole number of Senators to
  be present").
- **Omits:** the "two highest numbers" list (ties there).
- **Kind of claim:** textual; 1837 is historical.
- **Theorems:** `senate_100`, `senate_1837`.

### Summary for `USC/Model/Elections.lean`

| Definition | Choice | Status | Kind of claim |
|---|---|---|---|
| `count12` | Electors appointed (vs. Electors who voted) | stated | textual |
| `count12` | two majorities give `house` | stated | textual |
| `countOld` | majority of the Electors, not of the votes; "five highest" not modeled | stated | textual |
| `houseList` | all persons tied at the third place are eligible (vs. all out; distinct numbers; other tie rule) | stated | textual |
| `houseList` | a person with no votes is not eligible | stated | textual |
| `houseChooses` | majority of all the States, not of those present | stated | textual |
| `atNoon` | second sentence of 20th Amendment, Section 3 only | stated | textual |
| `senateChooses` | whole number of Senators taken as given (vs. Senators chosen and sworn) | stated | textual |

## `USC/Model/Entrenchment.lean`

Article V and its two provisos. The general part (`Lawful`, `Reach`, `whole`, `ruin`, `Stands` and their theorems) is
a copy of the reference project; only the namespace is different. The `cite` days are `17880621`.

### `Lawful` and `Reach`: what the abstract relation supports about Article V

- **Words:** `amending_power` "shall be valid to all Intents and Purposes, as Part of this Constitution, when ratified
  by the Legislatures of three fourths of the several States"; `proviso_1808` "Provided that no Amendment which may
  be made prior to the Year One thousand eight hundred and eight shall in any Manner affect the first and fourth
  Clauses in the Ninth Section of the first Article"; `proviso_suffrage` "and that no State, without its Consent,
  shall be deprived of its equal Suffrage in the Senate".
- **Model:** `Lawful limit D c c'` (`Entrenchment.lean:65`): if the limit stands in `c`, each feature that `D`
  protects and that stands in `c` also stands in `c'`. `Reach` (`Entrenchment.lean:71`) is any finite sequence of
  lawful steps. `Stands limit D` (`Entrenchment.lean:82`): from `whole`, no sequence removes a protected feature.
- **Inputs:** `F` is a type of features; a `Constitution` is which features stand; a `Doctrine` is which features are
  protected; `limit` is the feature whose presence makes the bar apply.
- **Choice:**
  1. A constitution is only a list of features that stand or not, and any `c'` is a candidate amendment. The
     procedure of Article V (two thirds, three fourths) is not in `Lawful`; it is the substantive bar only. `stated`
     (since slice 10b).
  2. The bar applies only while the limit stands in the constitution before the step. After the limit falls, each
     step is lawful: there is no other source of protection (courts, an implied limit, politics). `stated` (the
     comment above `Constitution`: "Once it has fallen, the bar is gone").
  3. The doctrine `D` is the same for each step of a `Reach`, and time does not pass in it (1808 does not arrive in a
     sequence). The alternative re-reads the doctrine after each amendment. `stated` (since slice 10b).
- **What it supports:** `two_step` and `stands_iff` prove that, in this abstract relation, a doctrine that does not
  protect its own limit can be emptied by two steps. For Article V this is a claim about the readings `words1788`,
  `words1808` and `implied`, not about what Congress, the States or a court would accept. The model does not say that
  the two steps would be valid law.
- **Omits:** the procedure; judicial review of amendments (no court has decided the question, per the header; that
  claim has no source in the repository); the political cost of each step.
- **Kind of claim:** textual (a reading of the provisos); the general part is pure logic.
- **Theorems:** `stands_of_protects_limit`, `two_step`, `first_step_looks_harmless`, `stands_iff`,
  `words_alone_fall`, `words_alone_fell_before_1808`, `words1788_falls_in_two_steps`, `implied_stands`.

### `Feature`

- **Words:** the provisos (`proviso_1808` and `proviso_suffrage`, quoted above) and the clauses that they name:
  `first_clause` "The Migration or Importation of such Persons as any of the States now existing shall think proper to
  admit, shall not be prohibited by the Congress prior to the Year one thousand eight hundred and eight";
  `fourth_clause` "No Capitation, or other direct, Tax shall be laid, unless in Proportion to the Census or
  enumeration herein before directed to be taken."; `equal_suffrage_itself` "The Senate of the United States shall be
  composed of two Senators from each State".
- **Model:** five features: `provisos`, `importation`, `capitation`, `equalSuffrage`, `other` (`Entrenchment.lean:124`).
- **Inputs:** none.
- **Choice:**
  1. Both provisos are one feature, `provisos`; an amendment that removes only one of them is not in the model. The
     alternative gives each proviso its own feature. `stated` (since slice 10b).
  2. All other provisions are one feature, `other`: they stand or fall together, and an amendment that removes only
     some of them is not in the model. The alternative gives each provision its own feature. No theorem needs it,
     because no doctrine protects any of them. `stated` (since slice 10b; the old constructor comment "each other
     provision" did not say this).
- **Omits:** the other words of Article V.
- **Kind of claim:** textual.
- **Theorems:** each theorem of the Article V part.

### `words1788`, `words1808`, `implied`, `nothing`: the doctrines

- **Words:** `proviso_1808` "Provided that no Amendment which may be made prior to the Year One thousand eight
  hundred and eight shall in any Manner affect the first and fourth Clauses in the Ninth Section of the first
  Article"; `proviso_suffrage` "and that no State, without its Consent, shall be deprived of its equal Suffrage in the
  Senate".
- **Model:** `words1788` protects the two clauses and equal suffrage (`Entrenchment.lean:144`); `words1808` protects
  equal suffrage only (`Entrenchment.lean:150`); `implied` also protects `provisos` (`Entrenchment.lean:153`);
  `nothing` protects nothing (`Entrenchment.lean:156`).
- **Inputs:** a feature.
- **Choice:**
  1. The provisos do not protect themselves: an amendment that removes them does not "in any Manner affect" the
     clauses and does not itself "deprive" a State of its equal vote. The alternative reads such an amendment as a
     deprivation (or as one that affects the clauses) already; it gives the result of `implied`, but from the words.
     `stated` (since slice 10b, on `words1788` and `words1808`; `implied` says that the text does not say this in
     words).
  2. The 1808 limit is two doctrines at two times, not a time inside one doctrine. `stated` (doc comments).
- **Omits:** the views of writers on implied limits (named, not cited, in the header).
- **Kind of claim:** textual.
- **Theorems:** `words_alone_fall`, `words_alone_fell_before_1808`, `words1788_falls_in_two_steps`,
  `implied_stands`, `readings_differ_only_on_the_limit`.

### `withConsent`

- **Words:** `proviso_suffrage` "and that no State, without its Consent, shall be deprived of its equal Suffrage in
  the Senate".
- **Model:** with `consents`, `equalSuffrage` is not protected (`Entrenchment.lean:188`).
- **Inputs:** one Boolean for the consent of all the States that lose their equal vote.
- **Choice:** one Boolean for all the States that lose: `true` means that each of them consents. The model does not
  count States, and it has no case in which some consent and others do not. The alternative takes one consent for
  each State, and protects equal suffrage while one State that loses does not consent. `stated` (since slice 10b;
  the old comment did not name the alternative).
- **Omits:** how a State gives consent (its legislature, a convention).
- **Kind of claim:** textual.
- **Theorems:** `consent_opens_it`, `no_consent_keeps_it`.

### Summary for `USC/Model/Entrenchment.lean`

| Definition | Choice | Status | Kind of claim |
|---|---|---|---|
| `Lawful` | features only; the procedure of Article V not in the relation | stated | textual |
| `Lawful` | no protection after the limit falls | stated | textual |
| `Reach` | one doctrine for the whole sequence; time does not pass | stated | textual |
| `Feature` | the two provisos are one feature (vs. one feature for each proviso) | stated | textual |
| `Feature` | all other provisions are one feature `other` (vs. one feature for each provision) | stated | textual |
| `words1788`, `words1808` | removing the provisos is not itself a deprivation (vs. it is, as in `implied`) | stated | textual |
| `words1788`, `words1808` | the 1808 limit as two doctrines | stated | textual |
| `withConsent` | one Boolean for the consent of all the States that lose (vs. one for each State) | stated | textual |

## `USC/Model/Apportionment.lean`

Article I, Section 2. The `cite` days are `17880621`.

### `Allowed`: the national reading of the ceiling

- **Words:** `ceiling_and_floor` "The Number of Representatives shall not exceed one for every thirty Thousand, but
  each State shall have at Least one Representative".
- **Model:** `30000 * house ≤ pop` and `states ≤ house` (`Apportionment.lean:44`).
- **Inputs:** `pop` is a population; `states` the number of States; `house` the number of Representatives.
- **Choice:**
  1. The ceiling is for the nation as a whole. The other reading is for each State (`StateAllowed`). `stated`
     (header).
  2. "one for every thirty Thousand" allows `pop / 30000` rounded down. `stated` (`ceiling`).
  3. `pop` is not fixed: the persons counted for apportionment (Article I, Section 2, and the 14th Amendment) or the
     whole population. `stated` (since slice 10b).
  4. The model tests the total only, not how the members are shared among the States; the floor is used only as
     `states ≤ house`. `stated` (since slice 10b).
  5. If `pop < 30000 * states`, no House is allowed: the floor does not win over the ceiling. The alternative ("but"
     makes the floor an exception) is the per-State reading. `stated` (since slice 10b; `possible_iff`).
- **Omits:** the three-fifths clause and "Indians not taxed"; the census; the statute that fixes 435.
- **Changed 2026-12-13 (DEV-05):** the one source found (Washington's veto of 1792, recounted in *Department of
  Commerce v. Montana*, 503 U.S. 442 (1992)) supports the per-State reading. The case ThirtyThousand now says that its
  sizes are under the national reading, uses the apportionment population (331,108,434), and proves with
  `state_total_le_national` that its largest size, 11,036, also bounds the per-State reading when each State has
  30,000 persons or more.
- **Kind of claim:** textual.
- **Theorems:** `ceiling`, `bounds`, `every_size_between`, `possible_iff`, `growth_keeps_it`, `first_ceiling`.

### `StateAllowed`: the per-State reading of the ceiling

- **Words:** `ceiling_and_floor`.
- **Model:** at least one, and either exactly one or `30000 * reps ≤ pop` (`Apportionment.lean:98`).
- **Inputs:** `pop` the population of one State; `reps` its Representatives.
- **Choice:**
  1. The ceiling is for each State. `stated` (header).
  2. The floor wins over the ceiling ("but"): a State of any population can have one. `stated`
     (`one_is_always_allowed`).
  3. `pop` is not fixed, as in `Allowed`. `stated` (since slice 10b).
- **Omits:** practice on the per-State reading; the method of apportionment.
- **Kind of claim:** textual.
- **Theorems:** `one_is_always_allowed`, `small_state`, `state_most`.

### `firstNumbers`

- **Words:** `first_numbers` "the State of New Hampshire shall be entitled to chuse three, Massachusetts eight,
  Rhode-Island and Providence Plantations one, Connecticut five, New-York six, New Jersey four, Pennsylvania eight,
  Delaware one, Maryland six, Virginia ten, North Carolina five, South Carolina five, and Georgia three".
- **Model:** the thirteen numbers in the order of the text (`Apportionment.lean:73`).
- **Inputs:** none; a fixed list of thirteen numbers of Representatives, one for each State in the order of the text.
- **Choice:** none; `cite` checks the words.
- **Omits:** the census and the ratio of one for every thirty thousand, which the first numbers precede; the
  States admitted later; the names of the States (only the order of the text).
- **Kind of claim:** textual. The 69 Electors who voted in the first election (doc of `first_electors`) is historical
  (`data/history/elections.json`).
- **Theorems:** `first_house`, `first_floor`, `first_electors`, `first_majority`.

### Summary for `USC/Model/Apportionment.lean`

| Definition | Choice | Status | Kind of claim |
|---|---|---|---|
| `Allowed` | the ceiling for the nation (vs. each State) | stated | textual |
| `Allowed` | rounded down | stated | textual |
| `Allowed`, `StateAllowed` | which population `pop` is, not fixed | stated | textual |
| `Allowed` | total only, not the distribution | stated | textual |
| `Allowed` | no House if the two rules conflict (vs. the floor wins) | stated | textual |
| `StateAllowed` | the ceiling for each State | stated | textual |
| `StateAllowed` | the floor wins | stated | textual |

## `USC/Model/Sunsets.lean`

Days are `yyyymmdd` numbers. Adding or comparing such numbers is calendar arithmetic only for valid days, and only
for the operations used here: the order of two valid days, and a change of the year digits. The theorems hold for each
number; their calendar meaning is for valid days.

### `before1808`

- **Words:** `first_clause` (in `Entrenchment.lean`) "The Migration or Importation of such Persons as any of the
  States now existing shall think proper to admit, shall not be prohibited by the Congress prior to the Year one
  thousand eight hundred and eight"; `proviso_1808` (in `Entrenchment.lean`) "Provided that no Amendment which may be
  made prior to the Year One thousand eight hundred and eight shall in any Manner affect the first and fourth Clauses
  in the Ninth Section of the first Article".
- **Model:** `y < 1808` (`Sunsets.lean:43`).
- **Inputs:** a year, not a day.
- **Choice:**
  1. "prior to the Year 1808" ends on 31 December 1807. `stated` (`importation_1808_still_printed`: "no effect since
     1 January 1808").
  2. For the proviso, the model does not say if an amendment is "made" when Congress proposes it or when the last
     State needed ratifies it. `stated` (since slice 10b).
- **Omits:** the statute of 1807 that stopped the importation.
- **Kind of claim:** textual.
- **Theorems:** `limit_1808`, `twenty_years`.

### `sevenYearsAfter` and `inTime`: the `yyyymmdd` arithmetic

- **Words:** (no `cite`; the strings of the `seven_years_*` theorems) the 18th and 21st Amendments "within seven
  years from the date of the submission hereof to the States by the Congress"; the 20th Amendment "within seven years
  from the date of its submission"; the 22nd Amendment "several States within seven years from the date of its
  submission to the States by the Congress".
- **Model:** `sevenYearsAfter p` is `p + 70000` (`Sunsets.lean:87`); `inTime proposed done` is
  `done ≤ sevenYearsAfter proposed` (`Sunsets.lean:93`).
- **Inputs:** `proposed` the day of the proposal; `done` the day of the last ratification needed.
- **Choice:**
  1. `+ 70000` adds 7 to the year digits. For each valid day except 29 February this is the same day seven years
     later. For 29 February the result is not a day; it is between 28 February and 1 March. Thus, for a valid day
     `done`, the model takes 28 February as the last day. The alternative takes 1 March as the last day. `stated`
     (since slice 10b; the first comment of slice 10b said only that the order "is still right" and did not name
     this choice).
  2. "within" includes the last day (`≤`). The alternative ends the day before. `stated` (since slice 10b).
  3. "the date of the submission" is the day on which Congress proposed the amendment. The alternative is the later
     day on which it was sent to the States. `stated` (since slice 10b).
- **Omits:** time limits that are not in the text (in a resolution of Congress); a ratification after a rescission.
- **Kind of claim:** textual; the four pairs of days are historical (`data/history/ratifications.json`).
- **Theorems:** `all_four_in_time`, `nearest_22` (its 39906 is a difference of day numbers, not of days, as its
  comment says).

### `octoberAfter`

- **Words:** `effective_date` "Sections 1 and 2 shall take effect on the 15th day of October following the
  ratification of this article."
- **Model:** 15 October of the same year if the month and day are before `1015`, else of the next year
  (`Sunsets.lean:121`).
- **Inputs:** `r` the day of the ratification.
- **Choice:**
  1. "following" is strict: a ratification on 15 October waits a year. `stated` (`october_within_a_year`).
  2. "the ratification" is the day of the last ratification needed, not the day on which it was proclaimed. `stated`
     (since slice 10b).
  3. `october_is_after` and `october_within_a_year` hold for each number; as calendar facts they are for valid days.
     `stated` (since slice 10b).
- **Omits:** hours.
- **Kind of claim:** textual; 19330123 is historical.
- **Theorems:** `sections_1_2_start`, `october_is_after`, `october_within_a_year`.

### `Tenure` and `holds`

- **Words:** `exemption` "But this Article shall not apply to any person holding the office of President when this
  Article was proposed by the Congress"; `remainder_of_term` "during the term within which this Article becomes
  operative from holding the office of President or acting as President during the remainder of such term".
- **Model:** a tenure is a first day in office and a first day out of office (`Sunsets.lean:159`); `holds` is
  `start ≤ d < finish` (`Sunsets.lean:166`).
- **Inputs:** a tenure is two days as `yyyymmdd` numbers (first day in office, first day out of office); `holds`
  takes a tenure and one day as a `yyyymmdd` number.
- **Choice:** whole days; on a day on which the office passes at noon, the model gives the day to the new person
  only. `stated` (since slice 10b).
- **Omits:** the hour of noon (20th Amendment, Section 1).
- **Kind of claim:** textual; the days of `truman` are historical (`data/history/presidents.json`).
- **Theorems:** `exempt_unique`, `exempt_of_holds_both`, `remainder_needs_both_dates`, `truman_exempt`.

### `exempt` and `remainderApplies`

- **Words:** `exemption` "But this Article shall not apply to any person holding the office of President when this
  Article was proposed by the Congress"; `remainder_of_term` "during the term within which this Article becomes
  operative from holding the office of President or acting as President during the remainder of such term", and the
  words before it (no `cite`): "and shall not
  prevent any person who may be holding the office of President, or acting as President, during the term within
  which this Article becomes operative".
- **Model:** `exempt t` is `holds t proposed22` (`Sunsets.lean:177`); `remainderApplies t` is `exempt t` and
  `holds t operative22` (`Sunsets.lean:184`).
- **Inputs:** a tenure; `proposed22` is 19470321, `operative22` is 19510227.
- **Choice:**
  1. A person acting as President is not "holding the office". `stated` (since slice 10b).
  2. `proposed22` is the day of the proposal in `data/history/ratifications.json`, not the later day on which it
     was sent to the States. `stated` (since slice 10b).
  3. **`remainderApplies` is narrower than the words.** The words cover any person who holds the office or acts as
     President at any time during the term within which the article became operative (20 January 1949 to 20 January
     1953). The model needs the exempt person and the one day 19510227. A person who became President after
     27 February 1951 and before 20 January 1953 is in the words and not in the model. For Truman the two agree.
     `stated` (since slice 10b; the old comment did not say that it was narrower).
- **Omits:** the effect of the remainder clause (how long the person can serve).
- **Kind of claim:** textual; the Truman days are historical.
- **Theorems:** `remainder_needs_both_dates` (true of the model, not of the words), `truman_exempt` (agrees under both
  readings), `exempt_unique`.

### Summary for `USC/Model/Sunsets.lean`

| Definition | Choice | Status | Kind of claim |
|---|---|---|---|
| `before1808` | ends on 31 December 1807 | stated | textual |
| `before1808` | "made" (proposed vs. ratified) not fixed | stated | textual |
| `sevenYearsAfter` | `+ 70000` on `yyyymmdd`; for 29 February the last day is 28 February (vs. 1 March) | stated | textual |
| `inTime` | the last day is included (vs. the day before) | stated | textual |
| `inTime` | submission is the day proposed (vs. the day sent) | stated | textual, historical |
| `octoberAfter` | "following" is strict | stated | textual |
| `octoberAfter` | ratification is the last needed (vs. proclaimed); calendar meaning for valid days | stated | textual |
| `holds` | whole days; the day of the change goes to the new person | stated | textual |
| `exempt` | holding, not acting; the day of the proposal | stated | textual, historical |
| `remainderApplies` | narrower than the words: the exempt person on one day (vs. anyone in the term) | stated | textual |

## `USC/Model/Ribbon.lean`

A copy of the reference project's helpers, word for word. It reads no words of the Constitution.

### `lit` and `Article.follows`

- **Words:** none; the `Sunsets` theorems give the words.
- **Model:** `lit ends d` (`Ribbon.lean:23`) is on from the first day in `ends`, off from the second, and so on.
  `Article.follows` (`Ribbon.lean:25`) checks a question on each version of the text; `Article.follows_sound` says
  that the ribbon is then right on each day from `s`.
- **Inputs:** `d` is any number, not only a valid day; the days of the edits come from `data/provisions.json` through
  `USC/Text.lean`, and an edit is in the text from its own day (`Article.upTo` in the kernel).
- **Choice:** none of reading. The ribbon theorems hold for each number `d`; for a number that is not a day they say
  only what the order of numbers gives.
- **Omits:** —
- **Kind of claim:** textual (what the printed text has on each day); the days are historical data.
- **Theorems:** each `*_still_printed`, `seven_years_*`, `no_limit_27`, `fourth_of_march` in `Sunsets`.

### Summary for `USC/Model/Ribbon.lean`

| Definition | Choice | Status | Kind of claim |
|---|---|---|---|
| `lit`, `Article.follows` | none (helpers) | — | textual |

## `USC/Model/Presentment.lean`

Slice 17f wrote this group. Each choice below was `stated` in a Lean doc comment when the module was written (slices
17a to 17e); slice 17f changed no comment, no `def` and no statement. All quotations are `cite`s of `a1_s7` at
17880621 (`Presentment.lean:41` to `:54`).

### `revenueOriginOK`

- **Words:** `revenue_origin` "All Bills for raising Revenue shall originate in the House of Representatives";
  `revenue_amendments` "the Senate may propose or concur with Amendments as on other Bills".
- **Model:** `revenueOriginOK raisesRevenue origin` is true if the bill does not raise revenue or it originated in the
  House (`Presentment.lean:136`).
- **Inputs:** `raisesRevenue` is given by the caller; `origin` is the House in which the bill originated.
- **Choice:** whether a bill is one "for raising Revenue" is an input; the model does not decide it. A Senate
  amendment does not change the House of origin; the alternative (an amendment so wide that the bill originates in
  the Senate) is not in the model. `stated`.
- **Omits:** what counts as a bill for raising revenue; the limits of a Senate amendment.
- **Kind of claim:** textual. What a revenue bill is, is a doctrinal question that the model does not decide.
- **Theorems:** `revenue_origin_iff`.

### `billRequiresPresentment`

- **Words:** `bill_presentment` "Every Bill which shall have passed the House of Representatives and the Senate,
  shall, before it become a Law, be presented to the President of the United States".
- **Model:** `billRequiresPresentment passedHouse passedSenate` is `passedHouse && passedSenate`
  (`Presentment.lean:141`).
- **Inputs:** two Booleans: each House passed the bill.
- **Choice:** "passed" is one Boolean for each House; identical text and enrollment are not in the model. `stated`.
- **Omits:** identical text, enrollment, delivery and the time of receipt.
- **Kind of claim:** textual.
- **Theorems:** `bill_presentment_iff`.

### `otherMeasureRequiresPresentment`

- **Words:** `other_measures` "Every Order, Resolution, or Vote to which the Concurrence of the Senate and House of
  Representatives may be necessary (except on a question of Adjournment) shall be presented to the President of the
  United States".
- **Model:** for each of the three kinds, presentment is needed when `concurrenceNecessary` and not
  `questionOfAdjournment` (`Presentment.lean:147`).
- **Inputs:** `kind` (order, resolution, vote); `concurrenceNecessary` and `questionOfAdjournment` from the caller.
- **Choice:** when concurrence is "necessary" and what is a "question of Adjournment" are inputs; the three kinds
  have the same rule. The alternative is a rule that decides which measures need concurrence (for example, a
  resolution that proposes an amendment under Article V). `stated`.
- **Omits:** the relation to Article V and to measures of one House only.
- **Kind of claim:** textual; which measures need concurrence is a doctrinal question that the model does not decide.
- **Theorems:** `other_measure_presentment_iff`.

### `ChamberVote`, `validTally` and `passesTwoThirds`

- **Words:** `first_override` "two thirds of that House shall agree to pass the Bill"; `second_override` "if approved
  by two thirds of that House".
- **Model:** `validTally v` is `0 < denominator` and `yes ≤ denominator` (`Presentment.lean:160`);
  `passesTwoThirds v` is a valid tally with `2 * denominator ≤ 3 * yes` (`Presentment.lean:166`), the test of
  `twoThirds` in `USC/Model.lean`.
- **Inputs:** a `ChamberVote` (`Presentment.lean:77`): the House, the yes votes, the denominator, and two records
  (`yeasAndNays`, `namesEntered`).
- **Choice:**
  1. The denominator of "two thirds of that House" is an input. The alternatives are the whole membership, the
     members present, or the votes cast. `stated`.
  2. Exactly two thirds is enough, as in `twoThirds`. The alternative is to need more than two thirds. `stated`.
- **Omits:** quorum, vacancies and abstentions.
- **Kind of claim:** textual. The denominator is also a doctrinal question that the model does not decide.
- **Theorems:** `override_approved_iff`, `law_iff_three_paths`.

### `overrideApproved` and `overrideProcedureComplies`

- **Words:** `first_override`, `second_override`; `override_roll_call` "the Votes of both Houses shall be determined
  by yeas and Nays"; `override_names` "the Names of the Persons voting for and against the Bill shall be entered on
  the Journal of each House respectively".
- **Model:** `overrideApproved origin a` is true if the House of origin votes first, the other House second, and each
  vote passes two thirds (`Presentment.lean:178`). `overrideProcedureComplies origin a` adds the four records and
  the entry and sending of the objections (`Presentment.lean:189`).
- **Inputs:** the House of origin; an `OverrideAttempt` (`Presentment.lean:86`) with the two votes and two records
  of the objections.
- **Choice:**
  1. The order of the Houses is part of the approval. The alternative accepts the two votes in any order. `stated`.
  2. The records (yeas and nays, names in the Journal, objections entered and sent) are procedure, not conditions of
     law: `overrideApproved`, not `overrideProcedureComplies`, decides the override. The alternative is that one or
     more defects of the record defeat the override. `stated`.
- **Omits:** the contents or sufficiency of the objections; the time of the reconsideration.
- **Kind of claim:** textual. The effect of a defect of the record is a doctrinal question that the model does not
  decide.
- **Theorems:** `override_approved_iff`, `law_iff_three_paths`. No theorem uses `overrideProcedureComplies`.

### `countedDaysAfter`

- **Words:** `ten_days` "If any Bill shall not be returned by the President within ten Days (Sundays excepted) after
  it shall have been presented to him, the Same shall be a Law, in like Manner as if he had signed it".
- **Model:** `countedDaysAfter w n` is the number of the `n` whole calendar days after presentment on weekday `w`
  that are not Sundays (`Presentment.lean:208`).
- **Inputs:** the weekday of presentment; whole calendar days. `PresidentialAction` (`Presentment.lean:94`) records
  the elapsed whole calendar days after presentment, not a date or an hour.
- **Choice:**
  1. The day of presentment is not counted. The alternative counts it as day one. `stated`.
  2. Only Sundays are excepted, also when the bill was presented on a Sunday. The alternative also excepts federal
     holidays; the quoted words name only Sundays. `stated` (header and `Weekday`).
  3. Days are whole calendar days. The alternative is ten periods of 24 hours from the time of receipt, which the
     model cannot state because it records no time of day. `stated`.
- **Omits:** hours, calendar dates and holidays.
- **Kind of claim:** textual.
- **Theorems:** `ten_day_deadline_boundary`.

### `tenDayDeadline`

- **Words:** `ten_days`.
- **Model:** the last whole calendar day after presentment that is "within ten Days (Sundays excepted)": 11 for a
  bill presented from Sunday to Tuesday, 12 from Wednesday to Saturday (`Presentment.lean:221`).
- **Inputs:** the weekday of presentment.
- **Choice:**
  1. The tenth counted day is included. The alternative needs the action before that day starts. `stated`.
  2. "12 calendar days" is a count of whole days, not of twelve periods of 24 hours. `stated`.
- **Omits:** as `countedDaysAfter`.
- **Kind of claim:** textual.
- **Theorems:** `ten_day_deadline_boundary`, `maximum_calendar_deadline`, `not_always_ten_calendar_days`;
  `law_iff_three_paths` through `signaturePath` and `timelyReturn`.

### `signaturePath` and `timelyReturn`: late action

- **Words:** `sign_bill` "If he approve he shall sign it"; `return_with_objections` "if not he shall return it, with
  his Objections to that House in which it shall have originated"; `ten_days`.
- **Model:** `signaturePath` is a signature on or before `tenDayDeadline` (`Presentment.lean:234`); `timelyReturn`
  is a return with objections on or before it (`Presentment.lean:242`).
- **Inputs:** the weekday of presentment; a `PresidentialAction`.
- **Choice:**
  1. A late signature does not give the path of signature: by then the lapse or the prevented return decided the
     bill. The alternative gives effect to a signature at any time. `stated`.
  2. A late return is not a return "within ten Days" and does not stop the lapse. The alternative lets a late return
     still start a reconsideration. `stated`.
- **Omits:** the return to the House of origin when that House is not in session; the time of the act in the day.
- **Kind of claim:** textual.
- **Theorems:** `law_iff_three_paths`.

### `overridePath`, `lapsePath`, `outcomeOfPresentedBill` and `becomesLaw`

- **Words:** `ten_days`; `preventing_adjournment` "unless the Congress by their Adjournment prevent its Return, in
  which Case it shall not be a Law"; `first_override`, `second_override`.
- **Model:** `overridePath` is a timely return and an approved override (`Presentment.lean:251`); `lapsePath` is no
  timely signature, no timely return, and no prevented return (`Presentment.lean:263`). `outcomeOfPresentedBill`
  gives one of the five `BillOutcome`s: signature in time, else a timely return with or without an approved
  override, else a prevented return, else a lapse (`Presentment.lean:282`). `becomesLaw` is true for the three
  outcomes of law (`Presentment.lean:301`).
- **Inputs:** the weekday of presentment, the action, `preventsReturn`, the House of origin and the override attempt.
- **Choice:**
  1. `preventsReturn` (the pocket veto) is an input. The model does not decide which adjournment, within a session,
     between sessions or sine die, prevents the return. The alternative is a rule over the kinds of adjournment.
     `stated`.
  2. `preventsReturn` is read only when the bill was neither signed nor returned in time. The alternative lets an
     adjournment defeat a bill that was signed in time, and also lets an adjournment prevent a return that was
     attempted within the ten days (the return to a House not in session, the "protective return" question; see the
     Omits of `timelyReturn`). `stated`.
  3. The override uses `overrideApproved`, not `overrideProcedureComplies` (see above). `stated`.
- **Omits:** court decisions and practice on the pocket veto; justiciability.
- **Kind of claim:** textual. Which adjournment prevents the return is a doctrinal question that the model does not
  decide.
- **Theorems:** `law_iff_three_paths`; `outcomes_exhaustive` and `outcomes_exclusive` are about `BillOutcome` only.

### `otherMeasureClearsArticleI7`

- **Words:** `other_measures`; `other_measure_approval` "before the Same shall take Effect, shall be approved by
  him"; `other_measure_repassage` "being disapproved by him, shall be repassed by two thirds of the Senate and House
  of Representatives".
- **Model:** true if the measure does not need presentment, or the President approved it, or the President
  disapproved it and it was repassed as in `overrideApproved` (`Presentment.lean:322`).
- **Inputs:** the inputs of `otherMeasureRequiresPresentment`; `approved`; `disapproved`; a House of origin and an
  override attempt.
- **Changed 2026-12-13:** before, the path of repassage needed no disapproval. The blind fidelity pass found this
  (branch `fidelity-pilot`, `reports/fidelity-full.md`, E49): the words give the repassage only "being disapproved by
  him". The path of repassage now needs `disapproved`; approval and "no presentment needed" still clear by
  themselves. The Booleans are independent inputs.
- **Choice:**
  1. `true` means only that this section adds no remaining presidential condition, not that the measure is valid or
     takes effect. `stated`.
  2. The repassage uses the rules of `overrideApproved`: the House of origin first, the same denominator, the same
     records left out. The alternative accepts the two Houses in any order. `stated`.
  3. The ten days and the pocket veto do not apply to orders, resolutions and votes. The alternative applies them
     through "according to the Rules and Limitations prescribed in the Case of a Bill". `stated`.
- **Omits:** the time of the approval; the effect of a measure that does not need presentment.
- **Kind of claim:** textual.
- **Theorems:** none (the oracle and `tools/model_correspondence.py` test it).

### Summary for `USC/Model/Presentment.lean`

| Definition | Choice | Status | Kind of claim |
|---|---|---|---|
| `revenueOriginOK` | "for raising Revenue" an input; a Senate amendment does not change the origin | stated | textual, doctrinal question |
| `billRequiresPresentment` | one Boolean for "passed" in each House; identical text not modeled | stated | textual |
| `otherMeasureRequiresPresentment` | concurrence "necessary" and "question of Adjournment" are inputs; one rule for the three kinds | stated | textual, doctrinal question |
| `validTally`, `passesTwoThirds` | denominator an input (vs. whole membership, present, votes cast) | stated | textual, doctrinal question |
| `passesTwoThirds` | exactly two thirds is enough (vs. more than two thirds) | stated | textual |
| `overrideApproved` | House of origin first (vs. any order) | stated | textual |
| `overrideApproved`, `overrideProcedureComplies` | records are procedure, not conditions of law (vs. a defect defeats the override) | stated | textual, doctrinal question |
| `countedDaysAfter` | day of presentment not counted (vs. day one) | stated | textual |
| `countedDaysAfter` | Sundays only (vs. also holidays) | stated | textual |
| `countedDaysAfter`, `tenDayDeadline` | whole calendar days (vs. periods of 24 hours) | stated | textual |
| `tenDayDeadline` | tenth counted day included (vs. action before it starts) | stated | textual |
| `signaturePath` | late signature has no effect (vs. effect at any time) | stated | textual |
| `timelyReturn` | late return does not stop the lapse (vs. starts a reconsideration) | stated | textual |
| `lapsePath`, `outcomeOfPresentedBill` | pocket veto an input (vs. a rule over adjournments) | stated | textual, doctrinal question |
| `outcomeOfPresentedBill` | adjournment read only with no timely action (vs. it defeats a signed bill, or it prevents a return attempted within the ten days: the return to a House not in session, the "protective return" question; see the Omits of `timelyReturn`) | stated | textual |
| `otherMeasureClearsArticleI7` | `true` means no remaining presidential condition, not validity or effect | stated | textual |
| `otherMeasureClearsArticleI7` | repassage as `overrideApproved` (vs. any order) | stated | textual |
| `otherMeasureClearsArticleI7` | no ten days, no pocket veto (vs. both through "Rules and Limitations") | stated | textual |

## `USC/Model/Compensation.lean`

Slice 18e wrote this group. Each choice below was `stated` in a Lean doc comment when the module was written (slices
18a to 18d); slice 18e changed no comment, no `def` and no statement. The quotations are `compensation_ascertained_by_law`
(`a1_s6` at 19920507) and `compensation_election_bar` (`am27` at 19920507) (`Compensation.lean:42`, `:43`).

The inputs are ordered checkpoints (`Nat`), not `yyyymmdd` days: they record order only. They do not order an
election and an effect in one day. A result `true` means only that the 27th Amendment supplies no remaining timing
bar. It does not say that the law is valid, that it takes effect, or that the compensation changes.

### `electionIntervenes`

- **Words:** `compensation_election_bar` "No law, varying the compensation for the services of the Senators and
  Representatives, shall take effect, until an election of Representatives shall have intervened."
- **Model:** `electionIntervenes enacted effective election` is `enacted < election ∧ election ≤ effective`
  (`Compensation.lean:58`).
- **Inputs:** three checkpoints: the enactment of the law, the proposed effect point, and one supplied election.
- **Choice:**
  1. Enactment starts the interval, and the enactment endpoint is excluded: an election at the enactment checkpoint
     does not count. The alternatives use another start: passage, presidential approval, override, or another point
     at which the measure becomes law. `stated`.
  2. The effect endpoint is included: an election at the proposed effect checkpoint counts. The alternative is
     `election < effective`, or a richer type that orders events within one checkpoint. `stated`.
  3. Checkpoints record order only. The alternative is calendar days with a time of day. `stated`.
- **Omits:** calendar dates and time of day; election completion, certification and contests; the start of a new
  congressional term, and the seating of members.
- **Kind of claim:** textual.
- **Theorems:** `varying_law_clears_iff`, `election_before_or_at_law_does_not_count`, `no_immediate_effect`,
  `election_at_effect_time_counts`, `not_must_wait_beyond_election`, `one_election_clears_all_earlier_laws`.

### `hasInterveningElection`

- **Words:** `compensation_election_bar` "until an election of Representatives shall have intervened".
- **Model:** `hasInterveningElection enacted effective elections` is true if some entry of `elections` intervenes
  (`List.any` of `electionIntervenes`) (`Compensation.lean:66`).
- **Inputs:** the enactment and effect checkpoints; a list of qualifying elections that the caller supplies.
- **Choice:** the caller decides which elections qualify; the model does not classify an election. The alternatives
  are only a regular nationwide general election for the House, every general election that chooses Representatives,
  or special elections too. The order of the list and duplicate entries have no effect. `stated`.
- **Omits:** a classifier for qualifying elections; vacancies, districts, States, and nationwide versus special
  elections.
- **Kind of claim:** textual. Which election qualifies is a doctrinal question that the model does not decide.
- **Theorems:** `varying_law_clears_iff`, `later_effect_preserves`, `one_election_clears_all_earlier_laws`.

### `clearsTwentySeventh`

- **Words:** `compensation_election_bar` (above); `compensation_ascertained_by_law` "The Senators and Representatives
  shall receive a Compensation for their Services, to be ascertained by Law".
- **Model:** `clearsTwentySeventh variesCompensation enacted effective elections` is
  `!variesCompensation || hasInterveningElection enacted effective elections` (`Compensation.lean:81`).
- **Inputs:** `variesCompensation` from the caller; the two checkpoints; the supplied election list.
- **Choice:**
  1. Whether a law varies the compensation is a caller classification; the model does not compare pay. The
     alternative is old and new compensation values with a definition of variation. `stated`.
  2. `true` means only that this clause adds no remaining timing bar. A law that does not vary the compensation
     clears this clause even if its checkpoints are otherwise malformed. The alternative is a general validity or
     effectiveness predicate. `stated`.
  3. Enactment starts the interval, and the election list is supplied (see `electionIntervenes` and
     `hasInterveningElection`). `stated`.
- **Omits:** compensation amounts, direction, indexing and automatic adjustments; what counts as "for the services";
  passage, presentment, override, repeal and severability; remedies, enforcement, standing, court decisions and
  historical practice.
- **Kind of claim:** textual. What varies the compensation is a doctrinal question that the model does not decide.
- **Theorems:** all eight theorems of the module: `varying_law_clears_iff`, `nonvarying_clause_no_bar`,
  `election_before_or_at_law_does_not_count`, `no_immediate_effect`, `later_effect_preserves`,
  `one_election_clears_all_earlier_laws`, `election_at_effect_time_counts`, `not_must_wait_beyond_election`.

### Summary for `USC/Model/Compensation.lean`

| Definition | Choice | Status | Kind of claim |
|---|---|---|---|
| `electionIntervenes` | enactment starts the interval and is excluded (vs. passage, approval, override, another point) | stated | textual |
| `electionIntervenes` | effect endpoint included (vs. `election < effective`) | stated | textual |
| `electionIntervenes` | checkpoints are order only (vs. calendar days with time of day) | stated | textual |
| `hasInterveningElection` | the caller supplies the qualifying elections (vs. regular House elections only, all general, also special) | stated | textual, doctrinal question |
| `clearsTwentySeventh` | "varying the compensation" an input (vs. old and new values with a definition of variation) | stated | textual, doctrinal question |
| `clearsTwentySeventh` | `true` means no remaining timing bar of this clause, not validity or effect | stated | textual |

## Helpers (no choice of reading)

- `Elections.nth` (`Elections.lean:54`): the number at a place of a list, 0 if there is none.
- `Elections.top` (`Elections.lean:60`): the greatest number of a list.
- `Elections.majorities` (`Elections.lean:65`): the places with a majority of `n` (uses the test of `majority`).
- `Elections.leaders` (`Elections.lean:69`): the places with the greatest number.
- `Elections.Outcome` (`Elections.lean:72`): the three results of a count.
- `Elections.above` (`Elections.lean:153`): the places with a strictly greater number.
- `Succession.run` (`Succession.lean:177`): the phases after a list of events.
- `Succession.clockLegal` (`Succession.lean:296`): the clocks are in their limits (4 and 21).
- `Office` (`USC/Model.lean:137`): the three offices with a minimum age.
- `Entrenchment.whole`, `Entrenchment.ruin` (`Entrenchment.lean:76`, `:79`): all features stand; none stand.
- `Entrenchment.Constitution`, `Entrenchment.Doctrine` (`Entrenchment.lean:59`, `:60`): a function from features to
  `Bool`.
- `Apportionment.total` (`Apportionment.lean:75`): the sum of a list.
- `Sunsets.proposed22`, `Sunsets.operative22`, `Sunsets.truman` (`Sunsets.lean:171`, `:172`, `:204`): historical days
  (see `exempt`).
- `Days.lit_two`, `Days.lit_one`, `lit_congr` (`Ribbon.lean`): theorems on `lit`.
- `Presentment.Chamber`, `Presentment.Weekday`, `Presentment.BillOutcome`, `Presentment.OtherMeasureKind`
  (`Presentment.lean:59`, `:65`, `:101`, `:110`): the two Houses, the seven days, the five outcomes, the three kinds.
- `Presentment.Chamber.other`, `Presentment.Weekday.next` (`Presentment.lean:117`, `:122`): the other House; the day
  after.

## Summary of all files

| File | Choices recorded | `stated` | `undisclosed` |
|---|---|---|---|
| `USC/Model.lean` | 11 | 11 | 0 |
| `USC/Model/Succession.lean` | 10 | 10 | 0 |
| `USC/Model/Elections.lean` | 8 | 8 | 0 |
| `USC/Model/Entrenchment.lean` | 8 | 8 | 0 |
| `USC/Model/Apportionment.lean` | 7 | 7 | 0 |
| `USC/Model/Sunsets.lean` | 10 | 10 | 0 |
| `USC/Model/Ribbon.lean` | 0 (helpers) | — | 0 |
| `USC/Model/Presentment.lean` | 18 | 18 | 0 |
| `USC/Model/Compensation.lean` | 6 | 6 | 0 |
