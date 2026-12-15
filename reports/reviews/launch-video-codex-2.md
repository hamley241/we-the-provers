VERDICT: CHANGES

The event dates, special notes, word totals, and counter formulas check out. The hook, end card, full dates, two denominators, cut/dotted legend, and removal of future empty rows are fixed. Remaining changes:

1. Replace “operates/operative” throughout. The count deliberately includes 90 expired words, so “still operate” contradicts the definition line. Use:

   - Title: “How much of the 1787 Constitution survives under our map?”
   - Counter: “of the words of 1787 survive under our map”
   - Second counter: “of the surviving text is from 1787”
   - End: “90% of the words of 1787 survive under our map.”
   - Definition: “Surviving here means not cut or repealed under our map; expired or later-modified words remain in the count.”

   The arithmetic itself needs no change: 4,048 ÷ 4,483 rounds to 90%; 4,048 ÷ 6,933 rounds to 58%.

2. Replace the Lean claim at [record.mjs:131](launch/video/record.mjs:131) with: “The text is modeled in Lean 4; the kernel checks that every encoded cut and repeal fits the text history.”  
   “Every dated change” is too broad: `modified` and `expired` entries become Python-side notes in [tools/check.py:86](tools/check.py:86), not dated Lean edits. Lean’s `constitution_ok` checks the create/splice/omit replay, while the corresponding citations only establish that marked words remain present.

3. Tighten two handwritten amendment summaries:

   - 13th: “bars slavery and involuntary servitude, except as punishment for crime”
   - 22nd: “limits how often a person may be elected President”

   The current versions omit the Thirteenth Amendment’s express exception and turn the Twenty-Second’s election limit into a strict two-term service limit. The remaining summaries are fair headline descriptions. [National Archives amendment text](https://www.archives.gov/founding-docs/amendments-11-27).

4. Increase dwell time. A changing date, headline, detail line, chart, and counters cannot be read in 0.89–1.25 seconds. In [encode.py:14](launch/video/encode.py:14), use approximately:

   - First frame: 2.5 seconds
   - Events: `min(2.8, 1.1 + 0.09 × note words)` seconds
   - End card: at least 6 seconds

   This should produce roughly a 50-second cut.

5. Enlarge the phone-critical type. At a 390-pixel display width, the 28-pixel detail line becomes about 10 pixels, the 21-pixel legend about 8 pixels, and the 19-pixel footer about 7 pixels. Target roughly 46px for event headlines, 36–40px for dates/details/counter captions and end-card body, and at least 32–36px for the legend and URL. Remove the repeated live-frame footer if space is needed.

6. Explain the yellow outline. Add a hollow amber legend item labeled “row changed on this date,” preferably with a darker amber for phone contrast. It currently looks like a selection or warning and highlights an entire row even when only a short segment changed.

The ninth-state note, the two 1808 expirations, and the 20th Amendment’s 15 October effective date are accurate. [National Archives ratification history](https://www.archives.gov/founding-docs/constitution-q-and-a), [original Constitution](https://www.archives.gov/founding-docs/constitution-transcript), [Amendment XX](https://www.archives.gov/founding-docs/amendments-11-27).