## A. Build today, in this order

1. **Quote checker**

   Best attention hook and broadest utility. Paste disputed wording; return every matching provision, whether the passage is fully/partly superseded or repealed, and the amendment responsible.

   Reuse [data/provisions.json](data/provisions.json), [data/supersession.json](data/supersession.json), and `occurrences`, `makeEngine`, `spanStatus`, and `spanCause` in [site/engine.js](site/engine.js:52). Cross-check with `build` and `run_edits` in [tools/check.py](tools/check.py:37).

   Risk: “in force” reflects the project’s incomplete supersession map, not a legal ruling. Do not use the existing `nearest()` as the close-match algorithm—it only finds a common byte prefix. Use a tested word-level diff and label its result “closest wording,” not “verified.”

2. **Real-date Article I ten-day calculator**

   This turns the strongest existing demonstration into something immediately usable: enter an actual presentment date and receive the modeled tenth counted day, date, and weekday.

   Reuse `ten_days()` in [launch/build.py](launch/build.py:43), `CALC.presentment` in [site/app.js](site/app.js:240), the boundary tests in [tools/tour_controls.mjs](tools/tour_controls.mjs:103), and the Python mirror in [tools/model_correspondence.py](tools/model_correspondence.py:134).

   Risk: call it the **“Article I ten-day window,”** not an unconditional veto deadline. The model ignores time of receipt, counts whole calendar days, excepts Sundays but not holidays, and does not decide whether an adjournment prevents return.

3. **Surface “Constitution on any date”; do not rebuild it**

   It is already a useful product. Add a real date field and a prominent top-page link into the explorer.

   Reuse `textOn`/`stateOn` in [site/engine.js](site/engine.js:349) and `parseHash`, `setDay`, and `readRender` in [site/app.js](site/app.js:113).

   Risk: this is operative **text under the supersession map**, not the complete law on that date. Also, the current model snapshot called “today” is **May 1, 2026** in [data/charter.json](data/charter.json:4); update it or display that date explicitly.

Defer the term-limit checker. It is narrower, already represented in the quiz/explorer, assumes a uniform year, and is unusually easy to misread as proving an absolute ten-year limit.

## B. Top positioning copy

**Headline:**  
Check a claim against the U.S. Constitution.

**Subline:**  
For reporters, teachers, students, and anyone checking a claim; every modeled answer names its reading and limits. Independent, not legal advice.

**Use-it-to line:**  
Use it to verify a quote, read the text in force on any date, or calculate a modeled constitutional deadline.

## C. Cut or move down

- Put the quote checker and three-use line before the quiz. Move “Three questions…” immediately below them as “Test your intuition.”
- Replace the large weekday-only veto section with the real-date calculator; keep the weekday visualization inside “How this is calculated.”
- Move “Four findings…” and “Three more results…” below the primary tools and reproduction section.
- Move the AI-construction and three-provider-review material into a collapsed “Method and audit” section.
- Keep “Draft an amendment” lower as an experiment, not a primary use case.
- Merge “What this is not” and “Limitations.” Keep one short disclaimer near the tools and the full list at the bottom.