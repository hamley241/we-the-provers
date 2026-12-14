CHANGES

1. Replace the claim at [expert-review.md:11](docs/expert-review.md:11) that the blind review “named the places where they differ.” It produced possible mismatches, including scope findings and a reviewer error, and missed planted errors. Say: “A blind AI review flagged possible differences; later triage classified them and fixed one code error.” Also clarify that this packet covers selected issues, not every choice in `model-readings.md`.

2. Make the A/B/C rubric usable for source questions. Add: “For every row, A means our treatment or statement is acceptable; B means it is materially wrong or misleading; C means unresolved. A source request is additional.” As written, DEV-04, DEV-07, DEV-08, DEV-10, P1, and P2 ask only whether a source exists and do not map cleanly to A/B/C.

3. In DEV-01, replace the unqualified “a maximum of ten years” with “on the modeled path, exactly two years plus two full four-year elected terms totals ten years.” Otherwise it contradicts DEV-02’s acknowledgment that the Amendment limits elections rather than total service.

4. Update DEV-03. The assertion that no source supports the model is obsolete, while the specific attribution to “committee reports” remains unsupported. Constitution Annotated says the Amendment’s framers appear to have understood that the Vice President remains Acting President during the four days, citing 1965 floor debates and rejection of an immediate-resumption amendment. Replace the paragraph with that characterization and ask whether any contrary authority should be included. Do not present the two readings as equally accepted. [Constitution Annotated](https://www.law.cornell.edu/constitution-conan/amendment-25/overview-of-twenty-fifth-amendment-presidential-vacancy-and-disability)

5. Split DEV-04. The four-day period and twenty-one-day period have different triggering language and may receive different answers. Add a separate disclosure that `congressTick` models only Congress already in session; it omits the alternative start after Congress is required to assemble and the intervening forty-eight-hour assembly period described at [model-readings.md:242](docs/model-readings.md:242).

6. Split DEV-05 into two rows. The current question covers only national versus State-by-State application and omits the independent floor issue actually recorded in `data/deviations.json`:

   - DEV-05a: national ceiling versus separate State ceilings.
   - DEV-05b: whether “but each State shall have at Least one” overrides the ceiling for a small State.

   Explain that `Allowed` can make the floor and national ceiling jointly impossible, while `StateAllowed` always permits one Representative. Also describe *Montana* as recounting Washington’s State-by-State application, not as a holding that resolves the interpretation.

7. Replace DEV-06 entirely. It conflates two different clauses and misstates the remainder clause. Use: “The first exception covers the person holding the office when Congress proposed the Amendment. The separate remainder clause protects any person holding or acting as President during the term in which the Amendment became operative. `remainderApplies` requires the same tenure to cover both the proposal date and 27 February 1951; that is narrower than the remainder clause, although both readings agree for Truman.” Replace the leading “Is this narrowing harmless?” with “Is this narrowing acceptable for Truman-only theorems, and would it misstate the rule if exposed as a general model?”

8. Reframe DEV-07. The Constitution does not assign an entire transfer date to one officeholder; the office changes at noon. Ask whether a whole-day abstraction that assigns the entire date to the successor is acceptable and disclose that it gives the successor the pre-noon portion as well. “Does any source decide who held the office on a day?” is not a legally coherent A/B/C question.

9. Correct DEV-08’s description of the records. The model does require a timely presidential return with objections. What it treats as non-dispositive are the roll calls, names, entry of the objections in the journal, and sending the bill together with the objections to the second House. Replace “the return with the objections” accordingly. Also narrow the *Field* statement to: “An authenticated enrolled act approved by the President is conclusive evidence of congressional passage; *Field* reserved constitutionally required journal entries.” [Field v. Clark](https://www.law.cornell.edu/supremecourt/text/143/649)

10. Rewrite DEV-10 in terms of checkpoints, not days. The code has no calendar-day type here: an election equal to the enactment checkpoint fails, while one equal to the effect checkpoint succeeds. Ask whether those endpoint inequalities are acceptable. Add a separate question about what qualifies as “an election of Representatives”—regular nationwide election, any general House election, or a special election—which the caller currently decides.

11. Repair P1/P2:

   - Split voting thresholds from the Twelfth Amendment Senate quorum; one answer need not cover both.
   - Add the omitted parallel question whether exactly three-fourths suffices under Article V.
   - In P2 replace “two thirds of the members voting” with “two thirds of the selected denominator”; the model does not uniformly choose members voting.
   - Explain that rounding up is not an independent legal rule once “at least two thirds” is accepted; it follows arithmetically because votes are whole numbers. Ask for precedents applying the resulting counts.

12. Replace P3’s legal conclusion. `Entrenchment.Lawful` models only a substantive bar, omits Article V proposal and ratification, and expressly does not prove that either amendment would be legally valid. Use: “Under the model’s direct-protection doctrine, removal of the proviso makes the later step permissible inside the abstract relation; under its implied-protection doctrine, the proviso protects itself.” Then ask separately whether that fairly represents the competing doctrines and whether any court has decided the issue. Constitution Annotated describes the academic debate but says a two-step deprivation would still violate Article V’s plain language, so “On the words alone … can” is currently one-sided. [Constitution Annotated](https://www.law.cornell.edu/constitution-conan/article-5/unamendable-subjects)

13. Add an appendix of omitted substantive choices, or expressly exclude them from the requested review. At minimum it should contain separate A/B/C rows for:

   - State rescission of an Article V ratification, expressly identified as unresolved by Constitution Annotated. [Source](https://www.law.cornell.edu/constitution-conan/article-5/effect-of-prior-rejection-of-an-amendment-or-rescission-of-ratification)
   - The Twenty-Fifth Amendment vote denominator and whether an early failed vote ends the contest or Congress may vote again.
   - Twelfth Amendment ties for third place and whether a vacant Senate seat counts in the “whole number.”
   - Article I §7 protective returns and which adjournments prevent return.
   - Twenty-Seventh Amendment classifications of a qualifying election and a law “varying” compensation, including automatic adjustments. Existing lower-court authority makes this especially conspicuous. [Constitution Annotated](https://www.law.cornell.edu/constitution-conan/amendment-27/scope-of-the-twenty-seventh-amendment)
   - The seven-year ratification choices: leap-day endpoint, inclusion of the last day, and proposal date versus later transmission to the States.