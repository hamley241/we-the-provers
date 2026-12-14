import USC.Text
import USC.Model
/-!
# The compensation delay: the 27th Amendment

The model reads the 27th Amendment as a rule over ordered checkpoints. Whether a
law varies the compensation of the Senators and Representatives is an input. A
qualifying election is a position in an ordered list that the caller supplies.
An election intervenes when it is strictly after enactment and has occurred by
the proposed effect point. A law that varies the compensation clears the
amendment only if some supplied election intervenes; a law that does not vary
it is not barred by this amendment. One election may intervene for any number of
laws enacted before it, and a later effect point cannot restore the bar once an
election has intervened.

This part has the quotations.

The model leaves out:

- compensation amounts, direction, indexing, automatic adjustments, and what
  counts as "for the services" of members;
- legislative passage, presentment, override, repeal, severability, and when a
  proposal becomes a "law";
- a classifier for qualifying elections;
- election completion, certification, contests, vacancies, districts, States,
  and nationwide versus special elections;
- calendar dates and time of day: the inputs are ordered checkpoints, not
  `yyyymmdd` arithmetic;
- the start of a new congressional term, seating or swearing members, and
  whether the membership changed;
- remedies, enforcement, standing, court decisions and historical practice;
- general validity or actual effectiveness: `true` means only that the 27th
  Amendment supplies no remaining timing bar.

The model does not say that a rule is good or bad.
-/

namespace Vidhan.US.Compensation

/-! ## The words -/

cite compensation_ascertained_by_law : a1_s6 at 19920507 says "The Senators and Representatives shall receive a Compensation for their Services, to be ascertained by Law"
cite compensation_election_bar : am27 at 19920507 says "No law, varying the compensation for the services of the Senators and Representatives, shall take effect, until an election of Representatives shall have intervened."

/-! ## The definitions

Checkpoints are `Nat`: they record order only, not calendar dates, and they do not order an election and an effect
within one day. The elections are a list input: the caller decides which elections qualify, and the model does not
classify an election. Whether a law varies the compensation is a `Bool` input: the model does not compare pay. -/

/-- A supplied election intervenes when it is strictly after enactment and has occurred by the proposed effect
checkpoint.

Reading choice: the enactment endpoint is excluded and the effect endpoint is included, so an election at the
proposed effect checkpoint counts. Alternative: require `election < effective`, or use a richer type that orders
events within one checkpoint. Reading choice: enactment starts the interval. Alternatives distinguish passage,
presidential approval, override, or another point at which the measure becomes law. -/
def electionIntervenes (enacted effective election : Nat) : Bool :=
  decide (enacted < election ∧ election ≤ effective)

/-- Whether at least one caller-supplied qualifying election intervenes.

Reading choice: the caller decides which elections qualify. Alternatives include only a regular nationwide general
election for the House, every general election that chooses Representatives, or special elections too. The order of
the list and duplicate entries have no effect: the definition asks only whether some entry intervenes. -/
def hasInterveningElection (enacted effective : Nat) (elections : List Nat) : Bool :=
  elections.any (electionIntervenes enacted effective)

/-- Whether the 27th Amendment supplies no remaining timing bar.

`true` means only that the 27th Amendment adds no remaining timing bar: the law does not vary the compensation, or a
supplied qualifying election has intervened. `true` does not say that the law is valid or that it takes effect.

Reading choices:
- `variesCompensation` is a caller classification; the model does not compare pay. Alternative: old and new
  compensation values with a definition of variation.
- Enactment starts the interval (see `electionIntervenes`).
- The election list is supplied, not classified by the model (see `hasInterveningElection`).
- A law that does not vary the compensation clears this clause even if its checkpoints are otherwise malformed: this is
  a clause-specific condition, not a general validity predicate. -/
def clearsTwentySeventh (variesCompensation : Bool) (enacted effective : Nat) (elections : List Nat) : Bool :=
  !variesCompensation || hasInterveningElection enacted effective elections

/-! ## The characterization and the boundaries -/

/-- A law that varies the compensation clears the 27th Amendment exactly when some supplied election is strictly after
enactment and at or before the proposed effect checkpoint. -/
theorem varying_law_clears_iff
    (enacted effective : Nat)
    (elections : List Nat) :
    clearsTwentySeventh true enacted effective elections = true ↔
      ∃ election ∈ elections,
        enacted < election ∧ election ≤ effective := by
  simp [clearsTwentySeventh, hasInterveningElection,
    electionIntervenes]

/-- This clause does not bar a law that does not vary the compensation, for any checkpoints and any election list.
It says nothing about whether the law is valid or takes effect. -/
theorem nonvarying_clause_no_bar
    (enacted effective : Nat)
    (elections : List Nat) :
    clearsTwentySeventh false enacted effective elections = true := by
  simp [clearsTwentySeventh]

/-- An election at or before enactment does not intervene. -/
theorem election_before_or_at_law_does_not_count
    (enacted effective election : Nat)
    (h : election ≤ enacted) :
    clearsTwentySeventh true enacted effective [election] = false := by
  have hn : ¬ (enacted < election ∧ election ≤ effective) := by
    omega
  simp [clearsTwentySeventh, hasInterveningElection,
    electionIntervenes, hn]

/-- A law that varies the compensation cannot clear the 27th Amendment at its enactment checkpoint, for any supplied
election list. -/
theorem no_immediate_effect
    (enacted : Nat)
    (elections : List Nat) :
    clearsTwentySeventh true enacted enacted elections ≠ true := by
  intro h
  obtain ⟨election, _, hafter, hby⟩ :=
    (varying_law_clears_iff enacted enacted elections).mp h
  omega

/-! ## The general results and a refutation -/

/-- A later proposed effect checkpoint keeps the clearance: a later effect point cannot restore the bar, whether or not
the law varies the compensation. -/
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

/-- One election clears every law that varies the compensation and was enacted before it, for a list of enactments of
any length, when the election occurs by the common proposed effect checkpoint. `clearsTwentySeventh` is applied to
each enactment separately. -/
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

/-- An election at the proposed effect checkpoint counts: a law that varies the compensation can clear the 27th Amendment
timing bar at the checkpoint of the election.

This depends on the reading that includes the effect endpoint (see `electionIntervenes`). Under the alternative
`election < effective`, this result is false. -/
theorem election_at_effect_time_counts
    (enacted election : Nat)
    (h : enacted < election) :
    clearsTwentySeventh true enacted election [election] = true := by
  exact
    (varying_law_clears_iff enacted election [election]).2
      ⟨election, by simp, h, Nat.le_refl election⟩

/-- The model refutes the claim that a law that varies the compensation must wait beyond the intervening election.
The counterexample is enactment at `0` and the election at `1`. This is a result inside the ordered-checkpoint reading
only; it does not say when actual compensation changes. -/
theorem not_must_wait_beyond_election :
    ¬ (∀ enacted election : Nat,
      enacted < election →
      clearsTwentySeventh true enacted election [election] = false) := by
  intro h
  exact absurd (h 0 1 (by decide)) (by decide)

end Vidhan.US.Compensation
