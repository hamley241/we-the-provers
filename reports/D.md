# Report D: second engine (JavaScript), agreement test, and the site

Agent D. All tools were run on 2026-12-11. Lean was not touched and not compiled.

## What I made

| Path | What |
|---|---|
| `site/engine.js` | One ES module, no imports. Runs in a browser and in Node. Replay of the edits (operative text on a day), blame, bills (clause forms and errors of `docs/formats.md`), charter, lint, Article V numbers, its own sha256. All work is on UTF-8 bytes (`Uint8Array`). |
| `tools/agree_dump.py` | Python, imports `tools/check.py`. Writes `data/agree.json`: sha256 of each provision on each change day, the day before each, and 99999999. `--check` compares and does not write. |
| `data/agree.json` | Output of the tool above (19 change days, 39 days x 53 provisions = 2067 texts). |
| `tools/agree.mjs` | Node, no packages. Checks (a) (b) (c) (d) below. `--page` takes the engine and the data out of `site/index.html` and repeats all checks on the shipped file. |
| `site/build.py` | Python 3 standard library. Builds `site/index.html` from the data files. |
| `site/app.js`, `site/style.css` | Page code and styles. `build.py` inlines them. NOT in my task list by name; they are sources of the page and are in `site/`. |
| `site/index.html` | The built page: one file, 324552 bytes (317 KiB; limit 1.5 MB). |

## How to run (after each change of the data)

    python3 tools/bills.py --json     # agent C: data/expected.json
    python3 tools/rules.py            # agent B1: data/powers.json (needed if text or supersession changes)
    python3 tools/agree_dump.py       # data/agree.json
    node tools/agree.mjs              # site/engine.js against the Python results
    python3 site/build.py             # site/index.html
    node tools/agree.mjs --page       # the same checks on the engine + data inside site/index.html

## Exact output: `node tools/agree.mjs` (exit 0)

```
TWO ENGINES: site/engine.js (JavaScript) against tools/check.py and tools/bills.py (Python)

(a) OUTCOMES: data/expected.json (written by the Python engine, tools/bills.py)
   OK   format 1, the same `today` (20260501)
   OK   operative text today: 53 provisions, the same sha256 for each
   OK   charter: 60 tests, 0 do not hold today
   OK   lint today: 22 references, 1 dangling
   OK   6 bills here, 6 in data/expected.json
   OK   6 of 6 bills: the same outcome (9 changed provisions with the same sha256, 4 falling tests with the same names)
   OK   70 of 70 variants: the same outcome
   OK   58 of 58 spoiled variants refused with the same error object (kind, clause, provision, count, nearest, message)
        kinds: exists 18, no-provision 17, no-words 12, ambiguous 6, format 2, day 1, within-no-words 1, within-ambiguous 1
   OK   12 of 12 accepted variants: the same sha256, falling tests and lint

(b) OPERATIVE TEXT ON EACH DAY: data/agree.json (written by tools/agree_dump.py with tools/check.py)
   OK   data/agree.json is there (python3 tools/agree_dump.py)
   OK   the same 53 provisions in the same order
   OK   the same 19 days on which something changes (17880621 .. 19920507)
   OK   39 days in the file: each change day, the day before each, and 99999999
   OK   2067 of 2067 texts (provision x day): the same sha256 from the two engines
   OK   the same number of bytes in force on each of the 39 days

(c) BLAME: the runs in force, read from their sources and joined, are the operative text
   OK   2067 of 2067 (provision x day): blame gives the operative text (1782 runs in force, 186 superseded runs, each with its amendment)
   OK   the runs cover the text as ratified with no hole and no overlap
   OK   13 of 13 entries of data/supersession.json: blame gives the same words, amendment and reason

(d) MORE
   OK   sha256 of the engine is the sha256 of node:crypto (2067 texts and 9 block-edge cases)
   OK   report() for the page: 31 before/after views of 76 bills agree with outcome()
   OK   473 rules, each quotation is in the text as ratified (data/powers.json: 473)
   OK   rules in force today: {"in force":436,"superseded":30,"repealed":7} = data/powers.json
   OK   1768 of 1768 counts of data/powers.json (actor x kind x day) are the counts of the JavaScript engine

RESULT: all checks passed
```

## Exact output: `node tools/agree.mjs --page` (exit 0), section 0 and the end (sections a-d are the same lines as above)

```
TWO ENGINES, the shipped page: site/index.html

0. THE PAGE: 324552 bytes
   OK   the page has the data block and the engine block
   OK   the engine in the page is site/engine.js, byte for byte
   OK   the provisions in the page are data/provisions.json
   OK   the supersession entries in the page are data/supersession.json
   OK   the charter in the page is data/charter.json
   OK   the 6 bills in the page are the files of data/bills
   OK   no outside resource and no network call in the page (0 tags, 0 css url(), 0 calls)

...

RESULT: all checks passed
```

`python3 site/build.py` (exit 0):

```
site/index.html: 324552 bytes (317 KiB). Data 228401 bytes, engine 26761, app 54766, css 13205.
   53 provisions, 13 supersession entries, 60 tests, 6 bills, 473 rules, powers table: yes, Lean build report: no
RESULT: all checks passed
```

## What the checks are

- (a) `data/expected.json`: text of today (53 sha256), charter, lint of today, 6 bills, 70 variants (58 refused, 12 accepted). Compared by deep equality: accepted/refused, the full error object (kind, clause, sec, prov, count, nearest, message), sha256 of each changed provision, steps, falling tests, lint with Article V.
- (b) `data/agree.json`: 2067 texts (provision x day), sha256 from the JavaScript replay = sha256 from `check.run_edits`. Also the byte totals for each day.
- (c) Blame: `blame()` works on positions of the text as ratified and does not use the replay. For each of the 2067 (provision, day): the runs in force, joined, are the bytes of the replay; the runs cover the text with no hole and no overlap; each superseded run has its amendment, day and reason; each entry of `data/supersession.json` gives the same words in blame.
- (d) The sha256 of the engine against `node:crypto`; `report()` (the before/after views of the page) against `outcome()`; the status of 473 rules today and 1768 counts (actor x kind x day) of `data/powers.json` computed again with the JavaScript engine.
- `--page` adds: the engine text in the page is `site/engine.js` byte for byte; the data in the page are the data files; the page has no outside resource (script, link, img, css url, import, network call).

Do the checks see errors? I spoiled the engine in 5 ways in a scratch copy (/tmp/sim): `nearest` takes the last best place; an edit takes effect one day late; no `ambiguous` error; blame cut one byte long; one lint pattern changed. Each time `agree.mjs` gave exit 1 (12, 4, 9, 6 and 22 FAIL lines). These spoiled copies are not in the repository.

## Browser test (Playwright + Chromium were installed in the workspace)

Headless Chromium, 380x800 light, 380x800 dark, 1280x800 light. Screenshots in `/tmp/dshots/` (not in the repository). Steps: Read, deep link `#a1_s3@19130408` with both toggles, `#am18@19340101`, Write (load `HypPresidentAge30`, then spoil one word to get a refusal), Rules, chart with pointer, Findings, About.

- Console errors and page errors: 0. Network requests other than the file: 0. Horizontal overflow at 380 px: none in the five views.
- Found and corrected from the screenshots: the words "Today" two times in the day label; a link without `@day` kept the day of the link before it (now it is the text of today); the Rules day list did not show a day that is not a stop; the chart tooltip was on top of the line labels.

## The integrator's planned data changes (note received during the work)

Handled without a need to change code later:

1. Optional `day` on a supersession entry: `engine.js` uses `e.day` if it is an integer, else the day of Amendment `by`; entries are applied in order of that day (stable sort). Same as `eff()` in the `tools/check.py` that is now in the repository. The explorer makes a stop for a day that has an edit but no new provision ("A change takes effect on this day").
2. Kind `expired` (no `by`): each kind that is not `strike` or `repeal` is a dated note; the words stay. Blame notes have `kind` and `by` (null for expired). The explorer marks the passage from that day and shows "In the text; expired (from <day>). <why>". A day that has only notes is a stop of the slider (`E.noteDays`), but it is not in `E.days`, which stays the list of days on which bytes change (= `change_days` of `data/agree.json`).
3. `strike` to `modified` for a2_s1 by Amendment 25: no code depends on it.
4. Text corrections: nothing in the code or the page has a hash, a count, a quotation or a paragraph number of today's text. The page computes all numbers at build time or in the browser.

Tested in a scratch copy (/tmp/sim) with: `day` 19331015 on the a1_s4 entry, two `expired` entries (a1_s9 and a5, day 18080101), a2_s1/25 as `modified`, one capital letter changed, one paragraph break removed from am12; then `bills.py --json`, `agree_dump.py`, `agree.mjs`, `build.py`, `agree.mjs --page`. Result: (a) (b) (c) all OK. (d) failed in that copy only because my test changes of the text broke rule quotations, so `tools/rules.py` failed and `data/powers.json` was not complete. That is the correct behaviour: if `data/powers.json` or `data/rules` is not regenerated after a change, `agree.mjs` says FAIL in (d). Run `python3 tools/rules.py` before `agree.mjs`.

## The page

One inline module (engine, then app), one JSON data block, one style block. No storage is used at all. Light and dark by `prefers-color-scheme`. Views: Read, Write an amendment, Rules, Findings, About. Deep links: `#am14`, `#a1_s3@19130408`, `#read@18040615`, `#write/ERA`, `#rules`, `#findings`, `#about`.

- "Who wrote it": a US amendment adds its own article and does not put words into an old provision. Thus all bytes of one provision have one source. The toggle marks each provision by era (7 groups by ratification day, labels computed from the data), with the writer also in words below each heading.
- The page says "accepted" only for "each clause fits the words". It says in the Write view and in Findings that a falling test is information and that the hypothetical bills only show the tool.
- About says that agreement of the engines is tested on the listed cases and is not a proof for all bills, and that the Lean proofs were not compiled (no `reports/lean-build.md` at build time; if the file is there at the next build, the page shows it).

## Differences between the two engines that the tests do not reach

1. Create name: Python `NAME_RE.match` accepts a name with a newline at the end (`"am28\n"`), because `$` matches before a last newline. JavaScript refuses it (`format`). `docs/formats.md` gives the pattern only. Proposed patch for `tools/bills.py`: use `NAME_RE.fullmatch(name)`.
2. Day as a float: JSON `20270101.0` is an integer in JavaScript (accepted) and a float in Python (refused, `format`).
3. A strike clause with no `in` key (or a repeal/strike with a missing string): Python raises `KeyError` (`c["in"]`); JavaScript gives the `format` error of the specification.
4. A string with a lone surrogate (`"\ud800"`): Python fails at `.encode()`; JavaScript encodes U+FFFD.
None of these is in `data/expected.json`. Agent C can add variants for 1-3 after a decision.

## Not tested / limits

- No real phone and no Safari or Firefox: only headless Chromium. Touch on the chart and the slider was not tested with touch events.
- No screen reader test. Contrast was chosen with care but not measured with a tool for each pair. The four chart colours are the first four slots of a validated palette, and each line also has its own dash pattern, end marker and direct label; a table has the same numbers.
- The Findings view for history, collation and reports is generic (it reads `explain`, `status`, `below_minimum`, `summary`); it does not run `tools/history.py`. If the form of those files changes, a part can be empty but the build does not fail.
- `agree.mjs` checks agreement on 76 bills and 2067 texts. It does not prove agreement for all bills.
- The serif font is the system font (no font file is inlined), so the look differs between devices.

## For the integrator to decide

1. Keep `site/app.js` and `site/style.css` as separate source files (my choice), or ask for them inside `build.py`.
2. Patch `tools/bills.py` for points 1 and 3 above, or accept the difference.
3. `tools/expected_check.mjs` (agent C) now does a part of what `tools/agree.mjs` does. Keep it as an independent third reading of the specification, or delete it.
4. Add `python3 tools/agree_dump.py --check`, `node tools/agree.mjs` and `node tools/agree.mjs --page` to the gate (`tools/verify.sh`, CI). `site/index.html` must be built again before `--page` when data changes; `--page` fails if the page is old.
