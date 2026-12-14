I’d make the tour the site’s new front door, not a separate `docs/tour.md`. The five stories below combine memorable arithmetic with the repository’s strongest disclosures about what each model does—and does not—establish.

Every theorem name below was verified in the current source.

## The five stories

### 1. The extra two years hiding in “more than”

**Hook question:** If a President may be elected twice, why is the modeled maximum 10 years rather than 8?

**Plain-English answer:** The 22nd Amendment says, “No person shall be elected to the office of the President more than twice.” A person who has held or acted as President “for more than two years” of someone else’s term may be elected only once. Exactly two years is not more than two, so the modeled path is 2 years plus two 4-year terms: 10 years. One day more crosses the line and leaves only one election, producing 6 years and one day in the model’s uniform-year arithmetic. This is a rule about election, not a proof of a universal lifetime limit on holding or acting as President.

**What Lean proves exactly:**

- `Vidhan.US.tenure_le_ten_years`: for any natural numbers `served` and `year`, if `served ≤ 4 * year`, then `tenure served year ≤ 10 * year`. Its scope is only the path encoded by `tenure`: time from another person’s term followed by fully served elected terms.
- `Vidhan.US.ten_years_possible`: for every natural-number `year`, `tenure (2 * year) year = 10 * year`.
- `Vidhan.US.Cases.TenYears.two_years_exactly`: exactly `2 * year` permits two elections; `2 * year + 1` permits one.
- `Vidhan.US.Cases.TenYears.one_day_more_costs_four_years`: the latter path totals `6 * year + 1`.
- `Vidhan.US.Cases.TenYears.the_word_is_elected`: checks that the operative text says “shall be elected,” does not say “eligible” or “serve,” and that the 12th Amendment separately says “constitutionally ineligible.”
- `Vidhan.US.Sunsets.truman_exempt`: proves `remainderApplies truman` for the model’s dates and definition.

See [USC/Model.lean](../../USC/Model.lean:129), [TenYears.lean](../../USC/Cases/TenYears.lean:36), and [Sunsets.lean](../../USC/Model/Sunsets.lean:199).

**Do not conclude:** Lean has not proved that nobody could ever hold or act as President for more than 10 years by another route. The `tenure` model omits such a route and the proposal-time exemption. Its `remainderApplies` definition is also narrower than the constitutional words: audit row 26 explains that the words cover anyone holding or acting during the 1949–1953 term, while the model requires the exempt person to hold office on 27 February 1951. `truman_exempt` agrees under both readings; the general definitions do not.

**Interaction:** A served-time slider from 0 through 1,460 days, initially at 730, with conspicuous stops at 730 and 731. Plain JS calculates elections remaining and total modeled tenure. The constants and quotations come from the inlined rules for `am22` and `a2_s1`; the Truman honesty note comes from the checked dates in `data/history/presidents.json`.

---

### 2. A perfect tie does not finish the election

**Hook question:** What happens if all 538 electoral votes split 269–269?

**Plain-English answer:** The constitutional threshold is “a majority of the whole number of Electors appointed,” so 269 is not enough and 270 is. With no majority, the choice goes to the House, where “the votes shall be taken by states, the representation from each state having one vote.” A majority of all 50 States requires 26, so the House itself can divide 25–25 without choosing anyone. If the Senate has selected a Vice President, the Vice President-elect acts as President; if neither office has a qualified winner, Congress provides by law who acts. This is a possible path through the rules, not a prediction that it will occur.

**What Lean proves exactly:**

- `Vidhan.US.Cases.ElectorsTie.tie`: for the fixed inputs 435 Representatives, 100 Senators and 3 District electors, there are 538; `269 + 269 = 538`; 269 is not a majority and 270 is.
- `Vidhan.US.Cases.ElectorsTie.tie_goes_to_the_house`: `Elections.count12 [269, 269] 538 = Outcome.house`.
- `Vidhan.US.Cases.ElectorsTie.twenty_six`: every modeled House choice among 50 States has at least 26 votes, and 26 with all 50 represented is a witness.
- `Vidhan.US.Cases.ElectorsTie.house_tie`: the fixed 25–25 and 25–24-with-one-divided examples do not produce a modeled House choice.
- `Vidhan.US.Cases.ElectorsTie.then_the_vice_president_elect`: for `atNoon false true`, the result is `vicePresidentElectActs`; it also checks 51 Senate votes succeed and 50 do not.

See [ElectorsTie.lean](../../USC/Cases/ElectorsTie.lean:26).

**Do not conclude:** The Constitution itself does not contain the numbers 435, 538 or 50; they are present-day parameters. The model takes counted votes as input and does not resolve disputed votes or who counts them. It uses Electors appointed, not merely Electors who cast a ballot.

**Interaction:** Two accessible number inputs divide the current 538 appointed electors and immediately report “elected” or “House chooses.” A second control allocates the 50 State votes and shows the 26-vote threshold. Inputs come from the site engine’s current parameters, the latest confirmed election row in `data/history/elections.json`, and the inlined `am12` rules.

---

### 3. Thirteen States can stop 37

**Hook question:** With 50 States, how many “no” States are enough to stop ratification?

**Plain-English answer:** Article V makes an amendment valid “when ratified by the Legislatures of three fourths of the several States” or by conventions in the same fraction. With 50 States, 38 ratifications meet that reading and 37 do not. Therefore 13 non-ratifying States leave only 37 yes votes and block ratification, while 12 leave exactly 38 and do not. The result assumes exactly 50 States and treats exactly three fourths as sufficient.

**What Lean proves exactly:**

- `Vidhan.US.ratify_50`: for every natural-number `yes`, `threeFourths yes 50 ↔ 38 ≤ yes`.
- `Vidhan.US.thirteen_block`: `¬ threeFourths (50 - 13) 50 ∧ threeFourths (50 - 12) 50`.
- `Vidhan.US.blocking`: for arbitrary natural numbers `yes` and `n`, if `yes ≤ n` and `n < 4 * (n - yes)`, then `threeFourths yes n` is false.

See [USC/Model.lean](../../USC/Model.lean:40).

**Do not conclude:** This is the ratification threshold, not the threshold for proposing an amendment or calling a convention. The model counts each State’s ratification once and has no rescission operation; Article V itself says nothing about rescission. Fifty States is an external parameter.

**Interaction:** A State-count slider and yes-vote slider calculate `3 * states ≤ 4 * yes`, the least yes count, and the least number of non-ratifying States that blocks. The fraction and quotation come from the inlined `a5` rules; 50 is the site engine’s existing `STATES` parameter.

---

### 4. Who has the powers during the four-day “unless”?

**Hook question:** When a President says no inability exists, who exercises presidential powers during the next four days?

**Plain-English answer:** Section 4 says the President “shall resume the powers and duties of his office unless” the Vice President and a majority of the relevant officers respond “within four days.” The model chooses the reading that the Vice President remains Acting President during those four days. Starting at `fourDays 0`, four ends of days leave the clock at `fourDays 4`, where an answer is still timely; a fifth end of day with no answer returns the model to normal. A timely answer starts Congress’s 21-day clock, so one modeled contest with Congress in session has at most 4 + 21 = 25 ends of days without a vote. The repository explicitly records that the competing reading gives the President the powers immediately.

**What Lean proves exactly:**

- `Vidhan.US.Succession.four_days_no_answer`: four `dayPasses` from `.fourDays 0` yield `.fourDays 4`; five yield `.normal`; an `othersDeclare` event at `.fourDays 4` starts `.congress 0`.
- `Vidhan.US.Succession.run_days_fourDays`: for `d ≤ 4`, after `n` day-ending events the phase is `.fourDays (d+n)` exactly when `d+n ≤ 4`, otherwise `.normal`.
- `Vidhan.US.Succession.longest_without_a_vote_bound`: in one specified contest, if the answer arrives after at most four modeled days and the Vice President is still acting after the subsequent no-vote run, then `four + congress ≤ 25`.
- `Vidhan.US.Succession.run_clock_bounds`: every event sequence from `.normal` has first-clock values at most 4 and Congress-clock values at most 21.

See [Succession.lean](../../USC/Model/Succession.lean:213).

**Do not conclude:** Lean does not select the legally correct reading of “shall resume … unless.” The repository’s attribution of its chosen reading to 1965 committee reports has no recorded source and is marked unconfirmed. The 25-day bound is for Congress already in session; the model omits the alternative start after Congress is required to assemble.

**Interaction:** An event-by-event timeline with buttons for “a day ends,” “answer arrives,” and “Congress votes.” The live region names who has the powers, which clock is running, and whether an event remains timely. The numbers and quotations come from the inlined `am25` rules; the state transitions are the small JS mirror checked against the fixed and bounded Succession predicates.

---

### 5. The lock can be removed before the door

**Hook question:** Can an amendment first remove Article V’s protection of equal State suffrage and then remove equal suffrage itself?

**Plain-English answer:** Article V says that “no State, without its Consent, shall be deprived of its equal Suffrage in the Senate.” It names what is protected, but it does not explicitly say that the protective proviso itself cannot be amended. Under the repository’s words-alone reading, step one removes the proviso while equal suffrage remains; step two removes equal suffrage after the bar is gone. Under the alternative implied reading, the proviso protects itself and no sequence can remove the protected feature. These are results inside an abstract feature model, not judgments that either amendment would be accepted as valid law.

**What Lean proves exactly:**

- `Vidhan.US.Entrenchment.provisos_do_not_name_article_v`: the Article V text lacks “this Article” and “fifth Article,” while containing “the first Article.”
- `Vidhan.US.Entrenchment.two_step`: for any decidable feature type, limit and doctrine, if the doctrine does not protect its limit, the proof constructs a two-step `Reach` from `whole` to `ruin`.
- `Vidhan.US.Entrenchment.first_step_keeps_suffrage`: in the Article V instance, the first-step constitution still has `equalSuffrage`.
- `Vidhan.US.Entrenchment.words_alone_fall`: the post-1808 words-alone doctrine does not satisfy `Stands`.
- `Vidhan.US.Entrenchment.words1788_falls_in_two_steps`: the pre-1808 words doctrine also leaves the provisos unprotected and reaches `ruin`.
- `Vidhan.US.Entrenchment.implied_stands`: when the provisos protect themselves, the protected doctrine stands through every modeled sequence.

See [Entrenchment.lean](../../USC/Model/Entrenchment.lean:42).

**Do not conclude:** `Lawful` models only a substantive feature bar; it omits Article V’s proposal and ratification procedure. The five-feature abstraction treats both provisos as one feature and all other provisions as one feature. The result does not establish how Congress, the States or a court would treat either amendment.

**Interaction:** A two-position “words alone / self-protecting” switch and two step buttons. The diagram shows the proviso and equal-suffrage features as standing, removed or blocked, with a textual status alongside every visual change. The quotation comes from the inlined `a5` rule; the truth table is checked against the Entrenchment predicates.

The relevant disclosed choices are documented in [docs/model-readings.md](../../docs/model-readings.md:97), and the Truman mismatch is [faithfulness audit row 26](../../reports/faithfulness-v1.md:70).

## Implementation shape

Use a new `tour` view and make it the no-hash default. Each story gets a shareable fragment such as `#tour/ten-years`; existing views retain their current hashes. Do not create `docs/tour.md`: it would become a second copy of the prose.

Store the five story records in `data/tour.json`. Resolve quotations from `data/model_cites.json` or the rule files, and render all numerical claims from structured fact fields rather than embedding numerals in JavaScript prose. `site/build.py` embeds this as `D.tour`; `site/app.js` renders it and implements the five small calculators.

The drift chain should be:

```text
tour facts and theorem references
        ↓  tools/tour.py
Python mirrors + model_checks manifest + exact model citations
        ↓  existing gates
Lean theorem scanner/fingerprint + lake build
```

## Slice 13a specification

Suggested file: the spec of slice 13a-tour-content (not published)

```markdown
# Slice 13a: Guided tour content and its fact gate

The site is technically strong but begins with tools rather than an explanation. Add the checked content source for
a five-story Guided tour and a gate connecting every displayed fact to existing repository data and model checks.
This slice does not change the site UI; slice 13b renders the content.

A doer step has a 15-minute limit. Keep the schema and checker small.

## Part A: `data/tour.json`

Create one structured source with schema version 1 and exactly these five story ids, in this order:

1. `ten-years`
   - Title: `The extra two years hiding in “more than”`
   - Hook: why the modeled maximum is 10 rather than 8.
   - Answer: the 22nd Amendment permits two elections normally, only one after more than two years of another
     person's term, exactly two years is not more than two, and the modeled totals are 10 years versus 6 years plus
     one day.
   - Theorem references: `Model.tenure_le_ten_years`, `Model.ten_years_possible`,
     `TenYears.two_years_exactly`, `TenYears.one_day_more_costs_four_years`,
     `TenYears.the_word_is_elected`, `Sunsets.truman_exempt`.
   - Caution: election path only; not a universal service ceiling. State the row-26 `remainderApplies` mismatch.
   - Interaction kind: `tenure`.

2. `electors-tie`
   - Title: `A perfect tie does not finish the election`
   - Hook: what follows from 269–269 among 538 appointed Electors.
   - Answer: 270 is the majority; no majority sends the choice to the House; each State has one vote; 26 States
     choose and 25 do not; describe the Vice-President-elect/Congress fallback.
   - Theorem references: `ElectorsTie.tie`, `ElectorsTie.tie_goes_to_the_house`,
     `ElectorsTie.twenty_six`, `ElectorsTie.house_tie`,
     `ElectorsTie.then_the_vice_president_elect`.
   - Caution: 435, 538 and 50 are parameters, and the model takes counted votes as input.
   - Interaction kind: `electors`.

3. `thirteen-block`
   - Title: `Thirteen States can stop 37`
   - Hook: how many non-ratifying States stop ratification when there are 50.
   - Answer: 38 of 50 satisfies three fourths, 37 does not, so 13 block and 12 do not.
   - Theorem references: `Model.ratify_50`, `Model.thirteen_block`, `Model.blocking`.
   - Caution: ratification only; no rescission; 50 is a parameter.
   - Interaction kind: `ratification`.

4. `four-days`
   - Title: `Who has the powers during the four-day “unless”?`
   - Hook: who exercises the powers after a President says no inability exists.
   - Answer: disclose that the model keeps the Vice President acting; four ends of days remain timely, the fifth
     returns to normal; a timely answer starts a 21-day clock; the in-session bound is 25 ends of days.
   - Theorem references: `Succession.four_days_no_answer`, `Succession.run_days_fourDays`,
     `Succession.longest_without_a_vote_bound`, `Succession.run_clock_bounds`.
   - Caution: competing reading; unconfirmed source attribution; Congress-not-in-session start omitted.
   - Interaction kind: `succession`.

5. `two-step`
   - Title: `The lock can be removed before the door`
   - Hook: whether the equal-suffrage proviso can first be removed.
   - Answer: distinguish the words-alone and implied-self-protection readings and describe the two steps.
   - Theorem references: `Entrenchment.provisos_do_not_name_article_v`, `Entrenchment.two_step`,
     `Entrenchment.first_step_keeps_suffrage`, `Entrenchment.words_alone_fall`,
     `Entrenchment.words1788_falls_in_two_steps`, `Entrenchment.implied_stands`.
   - Caution: the abstract relation omits proposal and ratification and does not establish legal validity.
   - Interaction kind: `entrenchment`.

Each record has: `id`, `title`, `hook`, `answer` (3–6 plain-text sentences), `quotes`, `theorems`,
`scope`, `not_conclude`, `interaction`, and structured `facts`.

Quote references identify an entry of `data/model_cites.json` by Lean file and cite name; do not copy a constitutional
quotation into a second data field. The build will resolve the words, provision and day.

Reader-facing copy uses `{fact_name}` placeholders for numerical results. Do not put independent numerical claims in
the prose. The rendered phrases “22nd Amendment” and “25th Amendment” may also come from fact fields. This lets the
checker prove that every displayed number came from structured data.

`data/tour.json` is the only copy of the tour prose. Do not create `docs/tour.md`.

## Part B: `tools/tour.py`

Create a Python 3 standard-library checker. It exits 0 only with
`RESULT: all checks passed`, otherwise exits 1 and prints `RESULT: FAIL`.

It must:

- require schema 1 and exactly the five ids above, with no duplicate id;
- require every story field, every placeholder to resolve, and every fact to be used;
- resolve each quote through `data/model_cites.json`, then use `tools/check.py` to verify that the provision says the
  exact words on the recorded day;
- require every theorem reference to occur exactly once in `data/model_checks.json`, with the named Lean file;
- check the tour facts with the existing Python mirrors in `tools/cases.py`:
  - tenure at exactly two years and one day more;
  - 269/269, majority 270, House 26/25;
  - 37/38 ratification and 13/12 blockers;
  - the four-day, fifth-day, 21-day and 25-day outcomes;
  - words-alone first and second steps and the implied self-protection result;
- check the Truman dates against `data/history/presidents.json`, while requiring the copy to label the row-26
  mismatch rather than generalizing `remainderApplies`;
- fail if a theorem is renamed, a quote no longer resolves, a fact changes, an unknown placeholder appears, or a
  required caution disappears.

Add `--selftest`. It operates on in-memory copies or a temporary directory, never the real tree, and demonstrates
failure for: a changed 10-year result, a missing theorem, a changed quotation reference, and deletion of the
four-day reading caution.

## Part C: gate and pins

- Run `python3 tools/tour.py` in `tools/all.sh` immediately after `tools/cases.py`.
- Add `data/tour.json` to the explicit patterns in `tools/pins.py`.
- Deliberately run `python3 tools/pins.py --write` and keep the resulting `data/pins.json` change.
- Do not alter a Lean definition or theorem statement.
- Do not change `site/index.html` in this slice.

## Rules

- No new historical or legal claim. Use only facts already in the repository.
- Keep political language neutral.
- Python standard library only.
- No `sorry`, `native_decide`, new axiom, `extern`, `unsafe` or `implemented_by`.
- Do not commit and do not push; the harness commits after review.
- the stage file is empty, so the full gate runs.
```

Suggested acceptance file: the slice specs (not published)13a-tour-content.acceptance.md`

```markdown
- `data/tour.json` has schema 1 and exactly the five required stories in the required order.
- Each story contains the title, hook, 3–6 sentence answer, exact theorem references and scope, a `not_conclude`
  disclosure, quote references, structured facts and one interaction specification.
- Every theorem reference exists in `data/model_checks.json` and in the named Lean source; no theorem is claimed more
  broadly than its statement.
- Every constitutional quotation resolves through `data/model_cites.json` and is present in operative text on its day.
- The 10-year story states the election-path limit and the faithfulness row-26 mismatch.
- The four-day story states the competing reading, unconfirmed attribution and Congress-not-in-session omission.
- The two-step story says that `Lawful` omits Article V procedure and makes no claim of legal validity.
- `python3 tools/tour.py` and `python3 tools/tour.py --selftest` pass.
- Each self-test mutation is observed to make the checker fail.
- `tools/all.sh` runs the tour check; `data/tour.json` is pinned and `python3 tools/pins.py --check` passes.
- `python3 tools/statements.py --check`, `bash tools/all.sh` and the full `tools/verify.sh` pass without warnings.
- No Lean statement, model definition or generated site file changed. The doer made no commit.
```

## Slice 13b specification

Suggested file: the spec of slice 13b-tour-site (not published)

```markdown
# Slice 13b: render the Guided tour as the site's front door

Slice 13a created `data/tour.json` and `tools/tour.py`. Render it as a new, shareable `tour` view in the existing
single-file offline site. Do not duplicate or rewrite the story prose.

A doer step has a 15-minute limit. Keep the UI small and use the existing visual language.

## Part A: build and routing

In `site/build.py`:

- load `data/tour.json` as a required input and include it as `D.tour`;
- resolve each quote reference against `data/model_cites.json`, embedding only its provision, day and exact words;
- add `<section id="v-tour" class="view" hidden></section>` to the page;
- update the description/search metadata to mention the five-story Guided tour;
- keep the result one self-contained file with no network request.

In `site/app.js`:

- add `['tour', 'Guided tour']` as the first entry of `VIEWS`;
- make `tour` the initial state and the no-hash default;
- preserve all existing `#read`, `#write`, `#rules`, `#findings` and `#about` routes;
- support shareable story hashes:
  `#tour/ten-years`, `#tour/electors-tie`, `#tour/thirteen-block`,
  `#tour/four-days`, and `#tour/two-step`;
- an unknown tour id falls back to the first story without throwing.

## Part B: story presentation

Render one story at a time:

- “Story N of 5”, title and hook;
- the 3–6 sentence answer;
- constitutional quotation in a `<blockquote>`, with a link to the provision in the Read view on the cited day;
- “What Lean proves” using the exact theorem names and scope from the data;
- a visually distinct “Do not conclude” box;
- the story's interactive element;
- Previous and Next links plus a five-item story index.

Do not show Lean source syntax before the plain-English answer. The theorem section may use `<code>` for names, but
its scope remains ordinary prose.

## Part C: interactions

All calculations run locally in plain JavaScript from `D.tour.facts`, the inlined rules and existing site parameters.
Do not type a conclusion number independently into the renderer.

1. `tenure`: a labeled range control in days with stops at exactly two years and one day more; show elections left
   and total modeled tenure.
2. `electors`: two number inputs whose votes must sum to the appointed-elector total; show majority/House outcome,
   then a 50-State House control showing the 26 threshold.
3. `ratification`: total-State and yes-State controls; show the least yes count and least blocking count using
   `3 * states <= 4 * yes`.
4. `succession`: native buttons for `dayPasses`, `othersDeclare` and a Congress vote; show the current phase, current
   clock and who has the powers. Include Reset.
5. `entrenchment`: a native radio group for words-alone or self-protecting and buttons for step one and step two;
   show each feature as standing, removed or blocked.

The controls are teaching aids, not new legal models. The output beside each one repeats the relevant model limitation.

## Part D: accessibility and small screens

- Use `<article>`, headings in order, `<fieldset>` and `<legend>` for grouped controls, and explicit `<label>` elements.
- Each changing result is an `<output aria-live="polite">`; keyboard operation requires no custom key handling.
- Do not communicate standing/removed, pass/fail or who has power by color alone; always include words or symbols.
- Previous/Next links have descriptive accessible names.
- Focus remains sensible after hash navigation: focus the story heading, not a transient output.
- Respect `prefers-reduced-motion`; no interaction requires animation.
- At 320 CSS pixels there is no horizontal page scroll and controls do not overlap.
- The source links, controls and story index have visible keyboard focus.

Add only the necessary styles to `site/style.css`; retain the existing typography and light/dark color behavior.

## Part E: page gate and verification

Extend `tools/tour.py` with `--page` and run it in `tools/all.sh` immediately after `site/build.py`. It checks:

- the built page contains the `v-tour` section;
- the inlined `us-data` contains exactly the checked `data/tour.json` payload and resolved quotes;
- every story id and theorem name appears in the page payload;
- no story or conclusion is independently duplicated as a second literal in `site/app.js`;
- all five interaction kinds have render handlers;
- the page still contains each pre-existing view.

Run:

- `python3 site/build.py`
- `python3 tools/tour.py --page`
- `node tools/agree.mjs --page`
- `bash tools/all.sh`
- the full `tools/verify.sh`

Open the built page in Chromium at about 320×700 and 1280×800. Visit every story, operate every control by keyboard,
follow one source link, reload one deep story hash, and confirm no console error.

## Rules

- `data/tour.json` is the only tour-copy source; change it only to correct a rendering blocker.
- Do not change a Lean statement or definition.
- Keep the page below the existing 1,500,000-byte limit.
- No package, framework, network request, storage or analytics.
- Do not commit and do not push; the harness commits after review.
- the stage file is empty, so the full gate runs.
```

Suggested acceptance file: the slice specs (not published)13b-tour-site.acceptance.md`

```markdown
- With no hash, `site/index.html` opens the Guided tour; all five previous views remain reachable and unchanged.
- Each required `#tour/<id>` deep link opens the correct story and survives reload.
- Each story shows its plain answer before Lean details, an exact linked quotation, theorem names with accurate scope,
  a visible “Do not conclude” disclosure and its working interaction.
- Every displayed conclusion number is read from structured facts or calculated; it is not duplicated in renderer prose.
- The five interactions produce the checked boundary results: 730/731 days, 269/270 and 25/26, 37/38 and 13/12,
  four/five and 21/22 days, and the two Article V readings.
- Controls are keyboard-operable, labeled and grouped; changing results use a polite live region.
- Status is never communicated by color alone, focus is visible, and story navigation moves focus to the story heading.
- At 320×700 and 1280×800 there is no horizontal page scroll, overlap or console error.
- A source link opens the correct provision and historical day in Read.
- `python3 tools/tour.py`, `python3 tools/tour.py --selftest`, `python3 tools/tour.py --page`,
  `node tools/agree.mjs --page`, `bash tools/all.sh` and `tools/verify.sh` pass.
- `site/index.html` is regenerated, self-contained, makes no network request and remains below 1,500,000 bytes.
- `python3 tools/statements.py --check` passes; no Lean statement or definition changed. The doer made no commit.
```

No repository files were changed in producing this design.