# Expert review packet

A request to a reader with training in US constitutional law. Time: about one hour for Parts 1 and 2; Part 3 is
optional. No Lean knowledge is necessary.

## What this project is

We wrote small programs that read parts of the US Constitution (the 12th, 20th, 22nd, 25th and 27th Amendments,
Article I §2 and §7, Article V) and proved facts about them in Lean 4, a proof checker. Lean proves that the programs
do what we wrote. It cannot prove that what we wrote is what the Constitution says. That is the question for you.

Two checks already ran. A blind AI review (a model that had not seen our notes read the text and the code) flagged
possible differences; a later triage classified them, and one code error was fixed. A historical replay runs 18 real
entries through the model (`reports/history-replay.md`). Neither check is a lawyer.

This packet covers selected points: the 10 deviations in our register, the legal points for which we found no source,
and, in Part 3, other choices that our notes record (`docs/model-readings.md`). It is not every choice in the model.

## How to answer

For every row:

- **A**: our treatment, or our statement, is acceptable for the stated purpose.
- **B**: it is materially wrong or misleading.
- **C**: unresolved, or you do not know.

"Acceptable for the stated purpose" means: a reader of our site who is told about this choice would not be misled. It
does not mean that a court would decide it so. Where a row also asks for a source, the source is extra to the A/B/C
answer. A source (a case, a CRS report, a precedent) is the most valuable thing that you can give us. One line of
reason is enough. Use the reply form at the end, or the margin.

## Part 1. The deviations (`data/deviations.json`)

Each is a place where our model is narrower than the words, or chooses between readings. Each is disclosed on the
site and in the code.

**DEV-01. 22nd Amendment: years of equal length.** "more than two years of a term to which some other person was
elected". The model counts time in years of equal length, so a person who served exactly two years of another
person's term may still be elected twice. On the modeled path, exactly two years plus two elected terms of four years
gives ten years. Calendar effects, such as a leap day, are not in the model.
*Question:* Is "exactly two years" an acceptable boundary to state without calendar dates?

**DEV-02. 22nd Amendment: one path only.** The model counts one path: time served in another person's term, then
elected full terms of four years. It says nothing about other paths (for example a person who only acts as
President). Our public claim is "on this path the maximum is exactly ten years".
*Question:* Is that claim acceptable, given that the amendment limits elections and gives no limit in years?

**DEV-03. 25th Amendment §4: who acts during the four days.** After the President declares that no inability exists,
the Vice President and a majority of the officers have four days to answer. The model keeps the Vice President as
Acting President during those four days. The Constitution Annotated says that the framers "appear to have understood"
this, and cites the 1965 floor debate, in which the Senate rejected an amendment by Senator Moore for immediate
resumption (111 Cong. Rec. 7963–66). The other reading, that the President resumes at once, is the one that the
Senate rejected; we do not present the two as equally accepted.
*Question:* Is our reading acceptable? Do you know any contrary authority?

**DEV-04a. 25th Amendment §4: counting the four days.** The day of the declaration is not counted; the time runs to
the end of the fourth day after it, as for the ten days of Article I §7. Other counts (four periods of 24 hours, or
the day of the declaration as the first day) end the time up to one day earlier.
*Question:* Is this count acceptable? Do you know any authority on it?

**DEV-04b. 25th Amendment §4: the twenty-one days.** The same count, with 21. The model starts the clock on receipt
of the latter declaration; this represents only the branch of a Congress in session. It omits the other start: for a
Congress not in session, the text starts the 21 days "after Congress is required to assemble", up to forty-eight
hours later.
*Question:* Is it acceptable to state bounds (21 and 25 days) for a Congress in session only, with this disclosed?

**DEV-05a. Article I §2: a national or a State ceiling.** "The Number of Representatives shall not exceed one for
every thirty Thousand". Our main model (`Allowed`) tests the ceiling against the national population; a second
model (`StateAllowed`) tests it State by State. *Department of Commerce v. Montana*, 503 U.S. 442 (1992), recounts
that Washington's veto of 1792 applied the limit to the numbers of each State. It does not decide the
interpretation.
*Question:* Is the national reading acceptable as the main one?

**DEV-05b. Article I §2: the floor against the ceiling.** "but each State shall have at Least one". Under `Allowed`
the floor does not win over the ceiling, so for some populations the floor and the national ceiling cannot both be
met. Under `StateAllowed`, an allocation of one Representative to a State is always permitted.
*Question:* Is it acceptable that our main model does not let the floor override the ceiling?

**DEV-06. 22nd Amendment: the remainder clause.** The first exception covers the person holding the office when
Congress proposed the amendment. The separate remainder clause protects any person holding or acting as President
during the term in which the amendment became operative. Our `remainderApplies` requires the same tenure to cover
both the proposal date and 27 February 1951. That is narrower than the remainder clause, although both readings agree
for Truman.
*Question:* Is this narrowing acceptable for theorems about Truman only? Would it misstate the rule as a general
model?

**DEV-07. 22nd Amendment: whole days.** The office changes at noon, but the model counts whole days and gives the
whole day of a transfer to the successor, including the hours before noon.
*Question:* Is this whole-day abstraction acceptable for counting the years of a term?

**DEV-08. Article I §7: the records of an override.** The model requires a timely return by the President with his
objections, and two-thirds votes in each House. It treats as procedure, not as conditions of law: the yeas and nays,
the names in the Journal, the entry of the objections in the Journal, and the sending of the bill with the objections
to the other House. *Field v. Clark*, 143 U.S. 649 (1892): an authenticated enrolled act approved by the President is
conclusive evidence of passage by Congress; the Court reserved the case of a journal entry that the Constitution
requires.
*Question:* Is our treatment acceptable? Do you know a later case or a congressional precedent on a defective override
record?

**DEV-09. Article I §7: no "pending" outcome.** The model gives the final outcome of a presented bill. "No action"
means that the President neither signed nor returned it within the ten days. It has no "pending" state for a day
inside the ten days.
*Question:* Is this acceptable for a model of outcomes?

**DEV-10. 27th Amendment: the endpoints.** "until an election of Representatives shall have intervened". The model
has no calendar here, only ordered checkpoints: an election at the enactment checkpoint does not count; an election at
the effect checkpoint counts.
*Question:* Are these two endpoint choices acceptable? Separately: is it acceptable that the caller decides whether a
qualifying election means a regular nationwide election, any general House election, or a special election?

## Part 2. Points with no source (`data/court_points.json`)

A research pass looked for a source for each legal point that the blind review named. For these, we found none.

**P1. "Two thirds" in a vote is a minimum.** In the model, exactly two thirds of the denominator passes a vote
(Article I §7, Article V). CRS 98-778 and Deschler ch. 30 define the base (members voting, a quorum present), but we
found no text that says in words that exactly two thirds is enough.
*Question:* Is this acceptable? Can you name a source?

**P2. "Three fourths" of the States is a minimum.** In the model, exactly three fourths of the States ratifies
(Article V).
*Question:* Is this acceptable? Can you name a source?

**P3. The Senate quorum of the 12th Amendment.** "a quorum for the purpose shall consist of two-thirds of the whole
number of Senators". In the model, exactly two thirds makes a quorum. We found no source.
*Question:* Is this acceptable? Can you name a source? Does a vacant seat count in "the whole number"?

**P4. Whole votes.** Once "at least two thirds" is accepted, the number of votes needed follows by arithmetic: two
thirds of the selected denominator, rounded up to a whole vote (2 of 3, but 3 of 4). The denominator is an input
of the model, not a choice of it.
*Question:* Do you know precedents that apply these counts (for example a vote decided by one vote at the boundary)?

**P5. Article V: the "two-step".** `Entrenchment.Lawful` models only a substantive bar; it omits the proposal and the
ratification, and it does not prove that either amendment would be legally valid. Under the model's direct-protection
doctrine, the removal of the proviso makes the later step permissible inside the model. Under its implied-protection
doctrine, the proviso protects itself. Our notes say that no court has decided the question. The Constitution
Annotated describes a debate among scholars, and says that a two-step deprivation "would still violate Article V's
plain language".
*Question:* Is it acceptable to present both doctrines? Is "no court has decided the question" correct?

## Part 3. Other recorded choices (optional)

**R1. Rescission.** The model counts ratifications and has no rescission. The Constitution Annotated calls the
effect of a rescission unresolved.

**R2. 25th Amendment votes.** The denominator of the two-thirds vote, and whether an early failed vote ends the
contest or Congress may vote again.

**R3. 12th Amendment.** A tie for third place among the candidates for the House.

**R4. Article I §7.** Protective returns, and which adjournments prevent a return (an input of the model).

**R5. 27th Amendment.** Which elections qualify (a regular election, any general House election, a special election)
and which laws "vary" the compensation, including automatic adjustments, are inputs. The Constitution Annotated
reports *Boehner v. Anderson*, 30 F.3d 156 (D.C. Cir. 1994): the cost-of-living mechanism did not violate the
amendment.

**R6a. Seven-year limits: the last day.** `inTime` includes the last day of the seven years.

**R6b. Seven-year limits: 29 February.** For a proposal on 29 February, the model accepts a ratification on
28 February seven years later and refuses 1 March.

**R6c. Seven-year limits: the start.** The time starts at the proposal by Congress, not at the later transmission to
the States.

*Question for each:* Is our choice acceptable (A/B/C)? Is anything here more settled than our notes say?

## Reply form

| Point | A / B / C | Reason (one line) | Source |
|---|---|---|---|
| DEV-01 | | | |
| DEV-02 | | | |
| DEV-03 | | | |
| DEV-04a | | | |
| DEV-04b | | | |
| DEV-05a | | | |
| DEV-05b | | | |
| DEV-06 | | | |
| DEV-07 | | | |
| DEV-08 | | | |
| DEV-09 | | | |
| DEV-10 | | | |
| P1 | | | |
| P2 | | | |
| P3 | | | |
| P4 | | | |
| P5 | | | |
| R1 (optional) | | | |
| R2 (optional) | | | |
| R3 (optional) | | | |
| R4 (optional) | | | |
| R5 (optional) | | | |
| R6a (optional) | | | |
| R6b (optional) | | | |
| R6c (optional) | | | |

Anything else that a lawyer would find wrong on the site: ______

We will credit you by name in the repository, or not, as you prefer. Your answers go into the record as you give them,
and your corrections go into the code and the site.
