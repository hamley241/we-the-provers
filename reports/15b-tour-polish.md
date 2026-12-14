# Slice 15b: polish the Guided tour wording

No Lean file changed; no fact value, theorem reference or quotation changed; no commit was made.

## What changed

- `site/app.js`
  - Before the TOUR section: `SMALL` (zero to ten) and `numWord(n, fmt)`. `fill` accepts `{fact:word}` (2 → two),
    `{fact:Word}` (1 → One) and `{fact:times}` (1 → once, 2 → twice, else "N times"). The table is outside the TOUR
    section because `tools/tour.py --page` forbids the string facts `two` and `four` as literals in the tour renderer.
  - In the TOUR-CALC region: `plural(n, unit)` and `SAY`, one pure function for the output words of each control
    (tenure, electors, house, ratification, succession, entrenchment). `FEATURE_NAMES` moved into the region. The
    five controls now call `SAY`; the tenure, electors, ratification and entrenchment labels use `plural`. The
    succession control builds no count with a unit, so it does not need `plural`.
  - Output wording: no output starts with a digit now ("Days served: 730.", "Votes: 269 for A and 269 for B, 538 in
    all.", "States: 25 for A, ...", "Ratifications: 37 of 50. Not ratified."). "6 years and 1 days" is now "6 years
    and 1 day". The House output no longer shows "-1 present and divided" for an input that is not a count.
- `tools/tour_controls.mjs`: the checks call the calculators through a recorder (`CALC_`). It keeps each input that a
  check gives to a calculator. For succession and entrenchment, it keeps the state before and the state after each
  event or step. The checks and the English check therefore use one table of boundary cases. `--texts` runs the same
  checks silently, adds the inputs in `MORE` (tenure 0, 1 and 1460 days; electors 1 to 537; House 1-0 with 49 absent
  and 25-25 with 25 absent; ratification 50 of 50+1 and of 1 State; one day of the answer clock), and prints, as JSON,
  the `SAY` output of each different input: 60 texts. These include the House cases (26, 0, 24) and (25, 0, 16), each
  succession state after an answer on day four and through 21 and 22 days of the Congress clock, and each entrenchment
  second step. If a check fails, `--texts` writes the failure to stderr and exits 1. Without `--texts` it does what it
  did before.
- `tools/tour.py`
  - The placeholder form `{fact}` or `{fact:word|Word|times}`. `render` mirrors `fill`; a node run showed that the JS
    and the Python output are equal for all prose of the five stories.
  - New checks on each prose string: a format on a value that is not an integer from 0 to 10 fails; an integer fact
    from 0 to 10 shown as a digit fails (so small counts in prose are words, and each still comes from a fact whose
    value the mirrors check); the rendered text fails on a plural unit after a count of one (`1 days`, `one days`) and
    on a sentence that starts with a digit.
  - `--page` also runs `node tools/tour_controls.mjs --texts` on the built page and applies the same English check to
    each control output.
  - The self-test has five new cases (below). Two old mutations were adapted to the new placeholder form.
- `data/tour.json`: the prose only. The small counts use the word forms. Editorial changes:
  - "What follows if 538 appointed Electors split" → "What happens if the 538 Electors appointed split";
  - "the votes are taken by States, each State having 1 vote" → "it votes by States, with one vote for each State";
  - "3 District electors there are 538" → "three electors for the District, there are 538 Electors";
  - "The modeled count of 269 and 269 votes among 538" → "A modeled count of 269 votes to 269 among 538 Electors";
  - "50 minus 13 ratifications do not meet ..." (a sentence that started with a digit) → "Ratifications by 50 minus 13
    States do not meet ..., and ratifications by 50 minus 12 States do.";
  - "after 4 ends of days an answer is still timely, and after 5 with no answer" → "an answer is still timely after
    four days end; after five days end with no answer";
  - "at most 25 ends of days without a vote" → "at most 25 days without a vote, counted by the ends of days";
  - "an answer at day 4" → "an answer on day four".
  The title "Thirteen States can stop 37" stays: slice 13a fixes it, and `tools/tour.py` checks it.
- `data/pins.json`: the new pin of `data/tour.json` (`python3 tools/pins.py --write`), because the prose changed.

## Facts, references, quotations, cautions

- Facts: the diff of the `facts` objects of the five stories, before and after, is empty (0 lines of unified diff).
- `quotes` and the `(name, file)` pairs of `theorems` are equal before and after.
- Two cautions changed only in the placeholder format, not in their words: `ten-years` `not_conclude[0]`
  `{max_years}` → `{max_years:word}` ("more than ten years"), and `two-step` `not_conclude[1]` `{features}` →
  `{features:word}` ("five features"). The required caution words of `CAUTIONS` are all present.

## How to run, and the results

    python3 site/build.py
    python3 tools/tour.py            # 5 stories: 53 facts equal to the mirrors, 9 quotes ..., 24 theorems; RESULT: all checks passed
    python3 tools/tour.py --selftest # RESULT: all checks passed
    python3 tools/tour.py --page     # RESULT: all checks passed (includes "the English of the control outputs")
    node tools/tour_controls.mjs     # RESULT: all checks passed
    bash `tools/verify.sh`           # empty the stage file: "all gates green", exit 0

New self-test lines (each must fail the checker):

    ok   'one days' in a story: ten-years: answer[2] has a plural unit after a count of one ('one days')
    ok   a story sentence that starts with a digit: electors-tie: answer[2] has a sentence that starts with a digit ('26 States are needed for a cho')
    ok   the control output 'Days served: 731. Total modeled tenure: 2191 days (6 years and 1 days).': a plural unit after a count of one ('1 days')
    ok   the control output 'Votes: 269 for A. 270 Electors are a majority.': a sentence that starts with a digit ('270 Electors are a majority.')
    ok   the control output '731 days served.': a sentence that starts with a digit ('731 days served.')

A manual test of `--page`: a copy of the page with `plural` changed to always add "s" gave 4 problems, for example
"the control output 'Days served: 731. ...' has a plural unit after a count of one ('1 days')".

The page is 382,852 bytes (below 1,500,000). `tools/verify.sh` had no Lean warning; the only lines with "warning"
are the self-test labels "lake build --wfail fails on a sorry warning" and "the audit fails on a warning in Audit.lean".

## Not done, limits

- The plural check knows a fixed list of units (years, days, times, votes, States, elections, Electors, features,
  ends). A new unit in later prose needs an addition to `ONE_PLURAL` in `tools/tour.py`.
- The English check of the control outputs runs in `--page` mode only, because it needs the built page and node.
- Static labels of the controls (for example "One day more", "Two thirds of both Houses") are not in `SAY`, so the
  headless check does not read them.
