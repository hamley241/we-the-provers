# What we found

The findings of the project, each with its sources and the caveat that must go with it. F1 to F6 were
fact-checked by Codex (gpt-5.6-sol, with web search, 2026-12-12) and the National Archives pages were checked again by
Claude; F9 and F10 were fact-checked by Codex on 2026-12-13. `python3 -I tools/findings.py` makes the numbers of F1
to F6 from the data. F7 is a correction of our own first draft, not a finding.

## F1. The House Manual's Constitution leaves out three words

**Headline.** The Constitution printed in the House Manual leaves out three words that the enrolled
Constitution and the enrolled Twelfth Amendment have.

| Place | Enrolled text | House Manual (117th and 119th) |
|---|---|---|
| Art. II §1 | "transmit sealed to the Seat of **the** Government" | "Seat of Government" |
| 12th Am. | "and **of** the number of votes for each" | "and the number of votes" |
| 12th Am. | "in **the** presence of the Senate" | "in presence of the Senate" |

The Library of Congress text on constitution.congress.gov (the "Constitution Annotated") has all
three words: "Seat of the Government", "and of the number of votes", "in the presence of" (pages saved
by hand on 2026-12-12; the site blocks automated access). So every official text that we read has
the words, except the House Manual: the enrolled originals, 2 Stat. 306, the National Archives
transcripts and the Constitution Annotated.

**Caveat.** This is a difference of text, not a proved printing error. The variant is in more than one
edition. We do not know how it started or whether GPO calls it an error. We found it with a collation
of 10 copies (`data/collation.json`), where every other copy has the words.

Sources: [Archives, Constitution](https://www.archives.gov/founding-docs/constitution-transcript),
[Archives, Amendments 11-27](https://www.archives.gov/founding-docs/amendments-11-27),
[enrolled 12th Amendment](https://docsteach.org/document/twelfth-amendment/),
[2 Stat. 306](https://www.govinfo.gov/content/pkg/STATUTE-2/pdf/STATUTE-2-Pg303.pdf#page=4),
[HMAN-117](https://www.govinfo.gov/content/pkg/HMAN-117/html/HMAN-117-constitution.htm),
[HMAN-119](https://www.govinfo.gov/content/pkg/HMAN-119/html/HMAN-119-constitution.htm),
[Constitution Annotated, Art. II](https://constitution.congress.gov/constitution/article-2/),
[Constitution Annotated, 12th Am.](https://constitution.congress.gov/constitution/amendment-12/).

## F4. Nine words in ten from 1787 still operate

**Headline.** Under our supersession map, 90% of the 1787 words still operate (4,048 of 4,483), and
they are 58% of the operative text today. 21 of the 26 original provisions keep every word. The
largest cut is 287 words of Art. II §1, the old procedure of the Electors, which the 12th Amendment
replaced.

**Caveat.** The supersession map is an interpretation (`data/supersession.json`), not a legal
decision. A word is a run of letters, digits, apostrophes and hyphens. The count includes the
attestation. Contrast for the site: Leanvidhan reports that 45,160 of India's 78,362 words are still
those of 1949.

## F2. Online copies differ in words

**Headline.** A collation of 10 online copies, each at a fixed commit, found word differences:

- "shall not **lie** an Inhabitant" for "be" (3 copies of the usconstitution.net family);
- "Information **on** the State of the Union" for "of" (2 copies of the Senate family; a current Senate
  publication also has "on");
- "**The** article shall be inoperative" for "This" in the 21st Amendment §3 (4 copies; the live
  usconstitution.net page also has "The");
- one copy drops "chosen by the Legislature thereof" (Art. I §3) and puts an editor's note into the
  text of Art. I §9.

**Caveat.** Do not call each one an independent error: copies in one family share a source. We did not
measure which copies are popular. Copies that differ is not news; a systematic collation is.

Sources: [Senate Publication 103-21, p. 26](https://www.senate.gov/civics/resources/pdf/US_Constitution-Senate_Publication_103-21.pdf#page=26),
[usconstitution.net, 21st Amendment](https://usconstitution.net/xconst_am21-html/).

## F6. 74,003 days, and a forgotten vote

**Headline.** The 27th Amendment took 74,003 days from proposal (25 September 1789) to the official
completion day (7 May 1992). The 26th took 100 days. Kentucky's ratification of June 1792 was
forgotten. With it, Alabama (5 May 1992) was the 38th State, two days before the official date.

**Caveat.** The official date stays 7 May 1992; 5 May is a count made later. This history is well
known, so it is a good story but not a discovery. Our 27th Amendment model uses the official date.

Sources: [National Archives, Prologue](https://prologue.blogs.archives.gov/2016/04/11/a-record-setting-amendment/),
[Congressional Record, 24 May 2017](https://www.govinfo.gov/content/pkg/CREC-2017-05-24/pdf/CREC-2017-05-24-extensions.pdf#page=5).

## F8. The text checker rejects broken histories

**Headline.** Our mutation test rejected 188 of 189 deliberate corruptions of the 61 edits that build
the text. The one that got through changes the repealed 18th Amendment, and no text in force.

**Caveat.** These are made-up mistakes, not mistakes found. The test shows that the replay is
consistent. It does not show that the sources, the map or the readings are correct.

## F9. A mutation test found a rule of the Lean model that no test held

**Headline.** We changed the Lean model one token at a time. The first run (285 mutants) found that one rule was
held by nothing: under Article V, a ratification on the last day of the seven-year limit is in time. Changed to
"before the last day", the model still passed every theorem and all 99,400 oracle rows. 13 more changes were caught
only by the oracle, our own Python copy of the same reading. We then wrote boundary tests from the words. The second
run made 291 mutants in 65 definitions: 279 were rejected by a theorem or a test (10 of them checked by hand), 12 did
not compile, and none was caught by the oracle only. The repaired `inTime` mutant is now killed by a boundary test. All
26 errors that we had planted for the AI reviewer are also rejected.

**Caveat.** The gap was in our tests, not in the model: the model gave the right answer, but nothing would have
noticed a wrong one. The 12 mutants that did not compile test nothing. A mutant changes one token, so this test cannot
make the bug that the blind review found (a missing input, E49). The run takes about 40 minutes and is not in the gate.
Report: `reports/model-mutation.md`.

## F10. The model gives the tenth day of the 1929 Pocket Veto Case

**Headline.** 22 Lean checks run 18 historical entries through the model, and all pass. In the Pocket Veto Case
(decided 1929), a bill presented on Thursday 24 June 1926 had its tenth day, Sundays excepted, on 6 July, as the
Supreme Court counted; the model computes that day from the weekday alone. In the 1836 election Richard M. Johnson
received 147 of 294 electoral votes for Vice President, exactly one half; the model's majority predicate returns false.
Historically, the Senate elected him 33–16 on 8 February 1837.

**Caveat.** Some of the 22 checks are boundaries next to a real event (8 of 16 States, 148 of 294), not events that
happened. Where the model takes a fact as an input (whether an adjournment prevented the return, how many Senators
were present), the input is the fact as the record or the Court found it; the replay checks only what the model does
with it. A research agent checked each number against official sources and corrected the details listed in the
report. No event has reached Section 4 of the 25th Amendment or a House tie at the third place. Report:
`reports/history-replay.md`.

## F5. Official prints mark superseded text in different ways

**Headline.** Official presentations of the Constitution do not mark superseded or changed text in
the same way. The House Manual brackets 7 passages, but not the changes made by the 11th, 13th, 19th,
20th, 25th and 26th Amendments. The Archives still prints "male inhabitants" in the 14th Amendment §2
with a note only about the 26th.

**Caveat.** Different editorial customs are not a legal disagreement. Limit the claim to the
Archives, Senate and House Manual pages that we read (`data/official_changes.json`).

## F3. On paper, Congress has most of the powers

**Headline.** In our reading of 473 rules in the text as ratified, 71 of the 112 rules of kind
"power" name Congress, and 13 name the President. The States are the subject of 23 of the 63 bans.

**Caveat.** A language model labeled the rules. Lean checks only that each quotation is exact. A
count of clauses is not a measure of power. The count includes superseded text. Leanvidhan reports
the reverse for India (President 175, Parliament 162), with the same caveat.

## Not a headline: F7

Our first draft said that two old amendments are still pending. That is false: four proposals without
a time limit are still before the States (Congressional Apportionment, Titles of Nobility, Corwin,
Child Labor; [House hearing, p. 36](https://www.govinfo.gov/content/pkg/CHRG-116hhrg41176/pdf/CHRG-116hhrg41176.pdf#page=36)).
We model only Corwin and Child Labor. If either is added, none of the 60 charter tests fails, because
the tests check the words of protections, not conflicts of meaning between amendments. This goes in
the limits section, not in the findings.
