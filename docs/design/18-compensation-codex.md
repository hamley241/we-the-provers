## Step 1: choice

Existing coverage removes the minimum-age portion of the qualifications candidate (`minAge`), the 20th Amendment’s fail-to-qualify rule (`Elections.atNoon`), and much of its effective-date machinery (`Sunsets.octoberAfter`). The 27th Amendment is quoted and its unusually long ratification is studied, but its operative compensation rule is not modeled.

Scores are 1–5; for “size,” 5 means smallest.

| Rank | Candidate | Surprising general result | Fidelity safety | Machinery fit | Size |
|---:|---|---:|---:|---:|---:|
| 1 | 27th Amendment compensation delay | 5 | 4 | 5 | 5 |
| 2 | Article I §5 quorum and adjournment | 4 | 4 | 5 | 4 |
| 3 | Senate classes | 4 | 3 | 4 | 2 |
| 4 | Electoral College dates | 3 | 4 | 5 | 5 |

Article I §5 can show that a body too small to do business may still adjourn day-to-day and compel attendance, and that the duration limb permits exactly three days without consent. Senate classes can support a six-year rotation result, but “as equally as may be,” new States, vacancies, and the meaning of “one third” increase risk and size. The electoral-date clause cleanly distinguishes choosing electors from their nationally uniform voting day, but its best theorems are comparatively close to restating the text. The remaining citizenship/residence qualifications rank below these: age is already modeled, while “natural born,” inhabitancy, residency continuity, and the relevant testing time introduce substantial classification choices.

I choose the 27th Amendment. Its operative rule is genuinely absent despite the existing quotation and ratification case; it fits the repository’s Boolean/list machinery; and it yields a concise, non-obvious theorem: a single qualifying election can clear the amendment’s timing bar for every compensation law enacted before that election, not merely one law. The model can make the uncertain parts conspicuous—what counts as an election, what counts as varying compensation, and whether the effect boundary is inclusive—without deciding them.

# Design: the 27th Amendment compensation delay

The new module should be `USC/Model/Compensation.lean`, under `Vidhan.US.Compensation`.

## 1. Scope

Model:

1. Whether a law varies congressional compensation is an input.

   - The model does not calculate compensation amounts.
   - “Varying” includes either direction only insofar as the caller classifies the law as varying.

2. A qualifying election is represented by its position in an ordered sequence.

   - The caller supplies the list of elections.
   - The model does not decide whether a regular, general, special, district, incomplete, or contested election qualifies.

3. An election intervenes when it is strictly after enactment and has occurred by the proposed effect point:

   ```text
   enacted < election ∧ election ≤ effective
   ```

4. A varying-compensation law clears the 27th Amendment only if some supplied election intervenes.

5. A non-varying law is not barred by this amendment.

6. One election may intervene for any number of laws enacted before it.

7. Passing the effect point later cannot restore the amendment’s bar once an election has intervened.

Leave out:

- Compensation amounts, direction, indexing, automatic adjustments, and what counts as “for the services” of members.
- Legislative passage, presentment, override, repeal, severability, and when a proposal becomes a “law.”
- A classifier for qualifying elections.
- Election completion, certification, contests, vacancies, districts, States, and nationwide versus special elections.
- Calendar dates and time of day. Inputs are ordered checkpoints, not `yyyymmdd` arithmetic.
- The start of a new congressional term, seating or swearing members, and whether the membership changed.
- Remedies, enforcement, standing, court decisions, and historical practice.
- General validity or actual effectiveness. `true` means only that the 27th Amendment supplies no remaining timing bar.

## 2. Data types and definitions

### Quotations

Both are exact substrings of the operative text on the named dates:

```lean
import USC.Text

namespace Vidhan.US.Compensation

cite compensation_ascertained_by_law : a1_s6 at 19920507 says "The Senators and Representatives shall receive a Compensation for their Services, to be ascertained by Law"

cite compensation_election_bar : am27 at 19920507 says "No law, varying the compensation for the services of the Senators and Representatives, shall take effect, until an election of Representatives shall have intervened."
```

The full amendment is already quoted in `USC/Cases/TwoHundredYears.lean`, but the new module needs its own checked connection between words and definitions.

### Inputs

No new inductive or structure is needed:

- `Nat` is an ordered checkpoint, not necessarily a date.
- `Bool` says whether the law varies compensation.
- `List Nat` contains the qualifying elections supplied by the caller.

Avoiding a `CompensationLaw` structure keeps the interval rule visible in every signature and makes the oracle grid simple.

### Definitions

```lean
/-- A supplied election intervenes when it is strictly after enactment and has
occurred by the proposed effect checkpoint.

Reading choice: the enactment endpoint is excluded and the effect endpoint is
included. The alternative requires `election < effective`, or uses a richer
type that can order events within one checkpoint. -/
def electionIntervenes
    (enacted effective election : Nat) : Bool :=
  decide (enacted < election ∧ election ≤ effective)

/-- Whether at least one caller-supplied qualifying election intervenes.

Reading choice: the caller decides which elections qualify. Alternatives include
only a regular general election for the House, or any election that chooses one
or more Representatives. -/
def hasInterveningElection
    (enacted effective : Nat)
    (elections : List Nat) : Bool :=
  elections.any (electionIntervenes enacted effective)

/-- Whether the 27th Amendment supplies no remaining timing bar.

`true` does not say that the law is valid or actually takes effect. It means
only that the law does not vary compensation, or a supplied qualifying election
has intervened.

Reading choices:
- `variesCompensation` is a caller classification; the model does not compare pay;
- enactment is the start of the interval;
- the election list is supplied rather than classified by the model. -/
def clearsTwentySeventh
    (variesCompensation : Bool)
    (enacted effective : Nat)
    (elections : List Nat) : Bool :=
  !variesCompensation ||
    hasInterveningElection enacted effective elections
```

### Reading choices and alternatives

1. **What varies compensation.** A Boolean input. Alternative: old and new compensation values with a definition of variation.

2. **Start of the interval.** Strictly after enactment. Alternatives might distinguish passage, presidential approval, override, or another point at which the measure becomes law.

3. **Qualifying election.** Supplied by the caller. Alternatives include only a regular nationwide House election, every general election involving Representatives, or special elections.

4. **Effect endpoint.** Included: an election at the proposed effect checkpoint counts. Alternative: require a strictly later checkpoint, `election < effective`.

5. **Checkpoint granularity.** `Nat` records order only. It does not decide the order of election and effect within a calendar day.

6. **Non-varying laws.** They clear this clause automatically, even if their chronology is otherwise malformed. That is intentional: this is a clause-specific condition, not a general law-validity predicate.

7. **Election list representation.** Order and duplicate entries have no legal effect because the definition asks only whether some entry satisfies the interval.

## 3. General theorems

### 1. Exact characterization for a varying law

```lean
theorem varying_law_clears_iff
    (enacted effective : Nat)
    (elections : List Nat) :
    clearsTwentySeventh true enacted effective elections = true ↔
      ∃ election ∈ elections,
        enacted < election ∧ election ≤ effective := by
  simp [clearsTwentySeventh, hasInterveningElection,
    electionIntervenes]
```

This is the main bridge between the executable Boolean and the reading in logical form.

### 2. The amendment does not bar a non-varying law

```lean
theorem nonvarying_clause_no_bar
    (enacted effective : Nat)
    (elections : List Nat) :
    clearsTwentySeventh false enacted effective elections = true := by
  simp [clearsTwentySeventh]
```

The name and comment must say “this clause,” not that the law is valid or effective.

### 3. An election at or before enactment does not count

```lean
theorem election_before_or_at_law_does_not_count
    (enacted effective election : Nat)
    (h : election ≤ enacted) :
    clearsTwentySeventh true enacted effective [election] = false := by
  have hn : ¬ (enacted < election ∧ election ≤ effective) := by
    omega
  simp [clearsTwentySeventh, hasInterveningElection,
    electionIntervenes, hn]
```

### 4. A varying law cannot clear the amendment at enactment

```lean
theorem no_immediate_effect
    (enacted : Nat)
    (elections : List Nat) :
    clearsTwentySeventh true enacted enacted elections ≠ true := by
  intro h
  obtain ⟨election, _, hafter, hby⟩ :=
    (varying_law_clears_iff enacted enacted elections).mp h
  omega
```

This is general over every supplied election list, including malformed or unsorted lists.

### 5. Delaying the proposed effect point preserves clearance

```lean
theorem later_effect_preserves
    (variesCompensation : Bool)
    (enacted effective later : Nat)
    (elections : List Nat)
    (hclear :
      clearsTwentySeventh
        variesCompensation enacted effective elections = true)
    (hlater : effective ≤ later) :
    clearsTwentySeventh
      variesCompensation enacted later elections = true := by
  cases variesCompensation with
  | false =>
      simp [clearsTwentySeventh]
  | true =>
      obtain ⟨election, hmem, hafter, hby⟩ :=
        (varying_law_clears_iff enacted effective elections).mp hclear
      exact
        (varying_law_clears_iff enacted later elections).2
          ⟨election, hmem, hafter, Nat.le_trans hby hlater⟩
```

### 6. One election clears every earlier law in a list

```lean
theorem one_election_clears_all_earlier_laws
    (enactments : List Nat)
    (election effective : Nat)
    (hbefore : ∀ enacted ∈ enactments, enacted < election)
    (hby : election ≤ effective) :
    enactments.all (fun enacted =>
      clearsTwentySeventh true enacted effective [election]) = true := by
  apply List.all_eq_true.mpr
  intro enacted hmem
  exact
    (varying_law_clears_iff enacted effective [election]).2
      ⟨election, by simp, hbefore enacted hmem, hby⟩
```

This is the principal non-obvious result. The theorem is general over lists of every length; it is not a fixed two-law example.

### 7. Under the inclusive reading, the election checkpoint suffices

```lean
theorem election_at_effect_time_counts
    (enacted election : Nat)
    (h : enacted < election) :
    clearsTwentySeventh true enacted election [election] = true := by
  exact
    (varying_law_clears_iff enacted election [election]).2
      ⟨election, by simp, h, Nat.le_refl election⟩
```

The comment and readings record must state that this depends on including the effect endpoint.

### 8. Refute the tempting requirement to wait beyond the election

```lean
theorem not_must_wait_beyond_election :
    ¬ (∀ enacted election : Nat,
      enacted < election →
      clearsTwentySeventh true enacted election [election] = false) := by
  intro h
  have hf := h 0 1 (by decide)
  decide at hf
```

This does not claim that actual compensation changes on an election day. It refutes that conclusion only inside the chosen ordered-checkpoint reading.

### Vacuity checks

The Python checks must exhibit:

- A varying law that clears and one that does not.
- A non-varying law that clears with an empty election list.
- An empty list that fails for a varying law.
- An election before enactment, at enactment, between endpoints, at the effect endpoint, and after the effect endpoint.
- A law with `effective < enacted`; the clause-specific result must not be described as general validity.
- One election clearing at least three distinct earlier enactments.
- At least one nonempty enactment list for `one_election_clears_all_earlier_laws`.
- Both sides of `later_effect_preserves`.
- Ordered, reversed, and duplicate election lists.
- The counterexample to the refuted claim must be the concrete `0 < 1` case, not an empty domain.

## 4. Oracle grids

All three definitions are directly executable. None needs an exclusion from the fail-closed registry.

Use:

```python
COMPENSATION_TIMES = range(9)
COMPENSATION_ELECTION_LISTS = [
    [],
    [0], [1], [2], [3], [4], [5], [6], [7], [8],
    [1, 2], [2, 1], [1, 1], [0, 4],
    [2, 4, 6], [6, 4, 2],
]
```

| Definition | Grid | Rows |
|---|---|---:|
| `electionIntervenes` | enacted × effective × election, each `0…8` | 729 |
| `hasInterveningElection` | enacted × effective `0…8` × 16 lists | 1,296 |
| `clearsTwentySeventh` | 2 variation flags × enacted × effective `0…8` × 16 lists | 2,592 |
| **Total** |  | **4,617** |

Expected repository totals after this exact grid are 98,632 oracle rows and 72 directly computable definitions, but the doer must report and publish the counts produced by the tools rather than trusting this arithmetic.

Stable JSON needs only integers, Booleans, and arrays; no `Repr` encoding is necessary.

In `tools/cases.py`:

- Add `USC/Model/Compensation.lean` to `FILES`.
- Add independent Python mirrors of all three definitions.
- Add `COMPENSATION_TIMES`, `COMPENSATION_ELECTION_LISTS`, and a small enactment-list domain to `DOMAIN_NAMES`.
- Add one `ARITH` entry for every theorem.
- Register all three definitions as `differential`.
- Generate `data/model_checks.json` with `--write-manifest`.

The comparator’s Python version of `hasInterveningElection` should use `any(...)`; it should not read expected outputs from the Lean oracle.

## 5. Seven-slice plan

Each slice has a 20-minute doer limit and runs with an empty the stage file.

### 18a — Quotations and module surface

Files:

- `USC/Model/Compensation.lean`
- `USC/Models.lean`
- `tools/cases.py`
- Generated `data/model_cites.json`
- Generated `data/statements.json`
- Generated `data/pins.json`
- `reports/lean-build.md`

Work:

- Add the module header, scope/omissions, namespace, and two citations.
- Import it through `USC/Models.lean`.
- Add it to `tools/cases.py`’s file list.
- Add no definitions or non-citation theorems.

Acceptance:

- Both quotations resolve on `19920507`.
- The audit lists the module.
- `data/statements.json` has only the new module’s citation additions; no existing entry changes.
- Record that the fingerprint additions are intentional.

Commands:

```sh
python3 tools/cases.py --write
python3 tools/statements.py --write
python3 tools/pins.py --write
python3 tools/cases.py
lake build --wfail
bash tools/audit.sh
`tools/verify.sh`
```

### 18b — Definitions and differential oracle

Files:

- `USC/Model/Compensation.lean`
- `ModelOracle.lean`
- `tools/model_correspondence.py`
- `tools/cases.py`
- Generated `data/model_checks.json`
- Generated `data/pins.json`
- `README.md`

Work:

- Add the three definitions and complete reading-choice comments.
- Add exactly the 4,617-row grid.
- Add independent Python mirrors and registry entries.
- Update README oracle/definition counts from actual tool output.

Acceptance:

- All three definitions are `differential`.
- The oracle and comparator report zero differences.
- The grid contains empty, reversed, and duplicate election lists and all endpoint arrangements.
- No model function classifies an election.

Commands:

```sh
python3 tools/cases.py --write-manifest
python3 tools/pins.py --write
bash tools/all.sh
lake build --wfail model-oracle
oracle=$(mktemp)
lake exe model-oracle "$oracle"
python3 tools/model_correspondence.py "$oracle"
rm -f "$oracle"
`tools/verify.sh`
```

### 18c — Characterization and boundary theorems

Files:

- `USC/Model/Compensation.lean`
- `tools/cases.py`
- Generated `data/model_checks.json`
- Generated `data/statements.json`
- Generated `data/pins.json`
- `reports/lean-build.md`

Add:

- `varying_law_clears_iff`
- `nonvarying_clause_no_bar`
- `election_before_or_at_law_does_not_count`
- `no_immediate_effect`

Acceptance:

- Statements match the design exactly.
- Python checks all `0…8` checkpoints and all 16 election lists.
- Checks have positive and negative witnesses and do not pass only because a hypothesis domain is empty.
- Existing statement fingerprints remain unchanged.

Commands:

```sh
python3 tools/cases.py --write-manifest
python3 tools/statements.py --write
python3 tools/pins.py --write
python3 tools/cases.py
lake build --wfail
bash tools/audit.sh
`tools/verify.sh`
```

### 18d — General, surprising, and refutation theorems

Files: the same files as 18c.

Add:

- `later_effect_preserves`
- `one_election_clears_all_earlier_laws`
- `election_at_effect_time_counts`
- `not_must_wait_beyond_election`

Acceptance:

- The many-laws theorem quantifies over a `List Nat`; it is not replaced by a fixed example.
- Its body applies `clearsTwentySeventh` independently to every enactment; no bulk helper makes it tautological.
- Python includes nonempty lists of several lengths.
- The refuted claim uses the explicit `0`, `1` counterexample.
- The manifest records exact finite domains.

Commands: the 18c commands.

### 18e — Readings and faithfulness record

Files:

- `docs/model-readings.md`
- `reports/faithfulness-v1.md`
- `README.md`
- `REPRODUCING.md`
- `reports/lean-build.md`

Work:

- Add entries for all three substantive definitions with Words, Model, Inputs, Choice and alternative, Omits, Kind of claim, and dependent theorems.
- Add faithfulness rows for variation classification, qualifying-election classification, enactment start, inclusive effect boundary, checkpoint granularity, and clause-only meaning.
- Update statement/theorem/check/oracle counts from tools.

Acceptance:

- No definition or Lean statement changes in this slice.
- Every choice above appears both in the Lean comments and readings record.
- The summary table includes `Compensation`.
- No prose says that the law is valid, that compensation actually changes, or that a new Congress must have taken office.

Commands:

```sh
python3 tools/statements.py --check
bash tools/all.sh
lake build --wfail
bash tools/audit.sh
`tools/verify.sh`
```

### 18f — Prewire the tour control

Files:

- `site/app.js`
- `tools/tour.py`
- `tools/tour_controls.mjs`
- Generated `site/index.html`

Work:

- Add a dormant generic `compensation` control.
- It receives enactments, election checkpoint, effect choices, and result counts solely from story facts.
- Do not add the story yet.

Acceptance:

- The existing six stories and their prose are unchanged.
- The renderer contains no constitutional threshold or checkpoint literal.
- Boundary-output English passes `tour_controls.mjs`.

Commands:

```sh
python3 site/build.py
python3 tools/tour.py --page
node tools/tour_controls.mjs
bash tools/all.sh
`tools/verify.sh`
```

### 18g — Seventh tour story

Files:

- `data/tour.json`
- `tools/tour.py`
- `tools/tour_controls.mjs`
- Generated `site/index.html`
- Generated `data/pins.json`

Suggested title:

> An election can clear many pay laws

Theorems:

- `Compensation.varying_law_clears_iff`
- `Compensation.no_immediate_effect`
- `Compensation.one_election_clears_all_earlier_laws`
- `Compensation.election_at_effect_time_counts`
- `Compensation.not_must_wait_beyond_election`

Suggested control facts, all recomputed by `tools/tour.py`:

```json
{
  "enactments": [0, 1, 2],
  "election": 3,
  "effect_points": [2, 3, 4],
  "clear_counts": [0, 3, 3]
}
```

The control selects an effect checkpoint. Before the election, none of the three example laws clears; at or after the election checkpoint, all three clear. The theorem, not the example, establishes the result for lists of arbitrary length.

The Do-not-conclude box must say:

- The model does not decide what qualifies as “an election of Representatives.”
- The checkpoints are ordered positions, not calendar dates or times of day.
- Counting an election at the effect checkpoint is a disclosed reading choice.
- `true` means only that the 27th Amendment supplies no remaining timing bar.
- The model does not decide whether compensation actually changes, whether members have been seated, or whether a new term has begun.
- `variesCompensation` is an input; automatic adjustments and pay amounts are not classified.
- The story makes no claim about historical practice or judicial doctrine.

Acceptance:

- The first six stories are unchanged.
- The seventh story’s facts equal Python-mirror results.
- Every quote and theorem resolves through the manifests.
- The self-test fails if either the qualifying-election caution or the inclusive-endpoint caution is removed.
- The control contains no rule-specific hard-coded result.

Commands:

```sh
python3 tools/tour.py
python3 tools/tour.py --selftest
python3 site/build.py
python3 tools/tour.py --page
node tools/tour_controls.mjs
python3 tools/pins.py --write
bash tools/all.sh
`tools/verify.sh`
```

## 6. Risks and acceptance blockers

| Risk | Required acceptance blocker |
|---|---|
| An election before the law is counted | Require strict `enacted < election`; exhaustive singleton tests cover before, equal, and after |
| The effect endpoint is silently strict or inclusive | Require `election_at_effect_time_counts`, its contrary refutation, and an explicit alternative in both readings records |
| Same-checkpoint ordering is mistaken for a time-of-day holding | Inputs and tour must say “ordered checkpoints”; prohibit claims about hours or actual election day timing |
| The model silently decides what election qualifies | Elections remain a caller-supplied list; acceptance rejects any general/special/nationwide classifier |
| A special election is implicitly treated as qualifying | The readings and Do-not-conclude box must name regular/general/special alternatives |
| “Varying” is silently reduced to an increase | `variesCompensation` remains an input; docs name increases, decreases, and automatic adjustments as omitted classifications |
| `clearsTwentySeventh` is described as validity or actual effect | Name and prose must say “no remaining 27th Amendment timing bar”; malformed chronology rows must remain in the grid |
| The many-laws result is a fixed example | Require the theorem to quantify over `List Nat`; Python must test several nonempty lengths |
| The many-laws theorem is tautological through a bulk definition | No bulk-clearance definition; the theorem’s `List.all` applies the independently mirrored `clearsTwentySeventh` |
| The theorem passes vacuously on an empty list | Python requires witnesses with at least two and three enactments |
| Empty election lists are not tested | A varying law with `[]` must fail; a non-varying law with `[]` must clear this clause |
| List ordering or duplicates alter the answer accidentally | Oracle includes `[1,2]`, `[2,1]`, and `[1,1]` |
| Delaying effect can accidentally restore the bar | Require `later_effect_preserves` and checks on both varying and non-varying laws |
| The story says that a new Congress has taken office | Required caution names terms, seating, and swearing as omitted |
| The story turns an abstract result into a historical claim | No historical election/pay row is used; required caution disclaims history and doctrine |
| A new definition escapes differential testing | Fail-closed registry must classify all three definitions and the comparator must see rows for each |
| A Python mirror copies oracle output | Comparator continues to generate its own grid and answers; mutation self-test must still fail |
| A theorem is weakened to compile | `data/statements.json` changes only through its tool, existing hashes stay fixed, and the reason is recorded |
| The module escapes the axiom audit | Raw audit output must list `USC.Model.Compensation`; full audit and self-test must pass |
| Generated data or site output is edited by hand | Acceptance requires generation through `cases.py`, `statements.py`, `pins.py`, and `site/build.py` only |

No files were edited.