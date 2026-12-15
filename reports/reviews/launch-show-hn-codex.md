VERDICT: CHANGES

The current title is valid at 78 characters, and the interactive page qualifies for Show HN. However, the 584-word body is too long, contains two overclaims, and describes the 1926 event as though it were the case year. Because HN URL submissions cannot include body text, use the revised copy as the first comment. [Show HN guidelines](https://news.ycombinator.com/showhn.html), [HN FAQ](https://news.ycombinator.com/newsfaq.html).

1. Replace:

   > **Title:** Show HN: Check claims about the US Constitution, with the text modeled in Lean

   with:

   > **Title:** Show HN: US Constitution quote checker and separate Lean models

   This is 63 characters and makes the JavaScript/Lean separation explicit.

2. Replace `**Text:**` and everything through the `Code:` line with:

   > **First comment:**
   >
   > Try the quote checker: paste wording that someone attributes to the US Constitution. It searches the text as ratified, including superseded words, and reports where the wording appears and whether it remains operative under our amendment map. For a near match, it shows the differing words; it also recognizes several familiar phrases from other documents.
   >
   > The page also calculates the last of the President’s “ten Days (Sundays excepted)” to sign or return a bill. Under the stated whole-day counting rules, that is 11 or 12 calendar days after presentment. For a bill presented on 24 June 1926, it gives 6 July—the same tenth day the Supreme Court counted in the Pocket Veto Case, decided in 1929. A reader shows the operative text from 21 June 1788 through 1 May 2026.
   >
   > The quote checker is JavaScript and is tested by the repository’s gate. It uses the same constitutional text and supersession map as the generated Lean model of the text’s history, but Lean does not prove the quote checker’s answers. Separate Lean models cover rules including the veto clock, Article V, electoral procedures and presidential succession.
   >
   > At release v1.0.0, Lean checks 436 statements, including 268 theorems written in the source. Separately written Lean and Python implementations of 72 definitions agree on 99,400 test rows, with zero differences. A text-history mutation test rejected 188 of 189 synthetic corruptions; the survivor changes only the repealed 18th Amendment and no text in force. A separate model-mutation review found an untested boundary—the last day of a seven-year ratification limit—and that boundary now has a test.
   >
   > This is not an official text or legal advice. Lean checks that the theorems follow from the definitions; it does not establish that the definitions are the correct legal reading. The supersession map is an interpretation, contested questions remain inputs, and no human legal expert has reviewed the readings.
   >
   > Claude produced the sliced implementation; Codex reviewed slice diffs and whole-repository states; Kimi found an alternative pocket-veto reading that earlier reviews had not disclosed. These were model reviews, not legal-expert review. Review receipts and the failure history are in the repository.
   >
   > I would particularly like reports of quotations the checker handles incorrectly or readings you disagree with.
   >
   > Code and reproduction instructions: https://github.com/hamley241/we-the-provers  
   > On a fresh clone, `bash tools/reproduce.sh` builds every proof and runs the full gate.

   This cuts the standalone findings list, duplicated examples and build chronology. The removed figures—90%, three missing House Manual words, the online variants and 74,003 days—are repository-supported, but belong on the linked page or in later comments.

3. Replace the first “Notes for the comments” bullet:

   > If asked "why Lean for this?": the arithmetic is simple on purpose. The value is that every claim on the page is a checked statement or a tested result, and that anyone can run the whole check again with one command.

   with:

   > If asked “why Lean for this?”: the arithmetic is simple on purpose. Lean kernel-checks deductions within the Lean models; separate build checks test the JavaScript and data outputs and compare computable Lean definitions with Python. Hand-written history, citations and interpretive readings are sourced and disclosed, not proved by Lean.