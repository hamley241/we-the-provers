import USC.Text
/-!
# Can Article V be used against its own limits?

Article V gives the power to amend, and it has two provisos. The first protected
two clauses of Article I, Section 9 against amendment "prior to the Year One
thousand eight hundred and eight". The second says that "no State, without its
Consent, shall be deprived of its equal Suffrage in the Senate".

The provisos name what is protected. They do not name Article V. So the words
alone leave a two-step open: first amend Article V and remove a proviso, then
make the change that the proviso stopped. Each step is an amendment that the
words, read alone, permit at the time it is made.

The first part of this file is the general argument. It is copied word for word
from `Leanvidhan/Model/Amendment.lean` in the reference project (`Constitution`,
`Doctrine`, `Lawful`, `Reach`, `whole`, `ruin`, `Stands`,
`stands_of_protects_limit`, `two_step`, `first_step_looks_harmless`,
`stands_iff`); only the namespace is different. The second part applies it to
Article V.

This is a model of readings of a text. It is not a legal opinion. No such
amendment has been proposed by Congress, and no court has decided the question.
Some writers read an implied limit into Article V; the second reading below
(`implied`) is that view. The theorems say what follows from each reading. They
do not say which reading is right.
-/

namespace Vidhan.US.Entrenchment

/-! ## The words -/

cite amending_power : a5 at 17880621 says "shall be valid to all Intents and Purposes, as Part of this Constitution, when ratified by the Legislatures of three fourths of the several States"
cite proviso_1808 : a5 at 17880621 says "Provided that no Amendment which may be made prior to the Year One thousand eight hundred and eight shall in any Manner affect the first and fourth Clauses in the Ninth Section of the first Article"
cite proviso_suffrage : a5 at 17880621 says "and that no State, without its Consent, shall be deprived of its equal Suffrage in the Senate"
cite first_clause : a1_s9 at 17880621 says "The Migration or Importation of such Persons as any of the States now existing shall think proper to admit, shall not be prohibited by the Congress prior to the Year one thousand eight hundred and eight"
cite fourth_clause : a1_s9 at 17880621 says "No Capitation, or other direct, Tax shall be laid, unless in Proportion to the Census or enumeration herein before directed to be taken."
cite equal_suffrage_itself : a1_s3 at 17880621 says "The Senate of the United States shall be composed of two Senators from each State"

/-- The provisos name clauses of "the first Article" and the Senate. They do not name Article V: the words "this Article"
and "fifth Article" are not in it. -/
theorem provisos_do_not_name_article_v :
    (a5.speaks 17880621 law!"this Article" || a5.speaks 17880621 law!"fifth Article") = false
    ∧ a5.speaks 17880621 law!"the first Article" = true := by
  refine ⟨?_, ?_⟩ <;> decide +kernel

/-- Article V has one edit, its creation: no amendment has changed its words. -/
theorem article_v_never_amended : a5.edits.length = 1 := by decide +kernel

/-! ## The two-step, in general

A constitution has features, and each is either standing or not. One of them is
the *limit*: the rule that bars some amendments. A doctrine says which features
are protected. While the limit stands, an amendment may not knock down a
protected feature. Once it has fallen, the bar is gone. -/

variable {F : Type} [DecidableEq F]

abbrev Constitution (F : Type) := F → Bool
abbrev Doctrine (F : Type) := F → Bool

/-- An amendment from `c` to `c'` that a court applying `D` would let stand.
A constitution here is only a list of features that stand or not; any `c'` is a candidate amendment. The procedure of
Article V (two thirds to propose, three fourths to ratify) is not in `Lawful`: it is only the substantive bar. -/
def Lawful (limit : F) (D : Doctrine F) (c c' : Constitution F) : Prop :=
  c limit = true → ∀ f, D f = true → c f = true → c' f = true

/-- Any number of lawful amendments, one after another.
The doctrine `D` is the same for each step: time does not pass in a sequence (for example, 1808 does not arrive),
and no step changes how the limit is read. The other reading re-reads the doctrine after each amendment. -/
inductive Reach (limit : F) (D : Doctrine F) : Constitution F → Constitution F → Prop
  | refl (c) : Reach limit D c c
  | step {a b c} : Reach limit D a b → Lawful limit D b c → Reach limit D a c

/-- Everything standing: the Constitution before anyone tries anything. -/
def whole : Constitution F := fun _ => true

/-- Nothing left at all. -/
def ruin : Constitution F := fun _ => false

/-- A doctrine stands if no sequence of lawful amendments ever removes what it protects. -/
def Stands (limit : F) (D : Doctrine F) : Prop := ∀ c, Reach limit D whole c → ∀ f, D f = true → c f = true

omit [DecidableEq F] in
/-- Protecting the limit is enough: what is protected survives any number of amendments. -/
theorem stands_of_protects_limit {limit : F} {D : Doctrine F} (h : D limit = true) : Stands limit D := by
  intro c hc
  induction hc with
  | refl => intro f _; rfl
  | step _ hl ih => exact fun f hf => hl (ih limit h) f hf (ih f hf)

/-- **The two-step.** If the limit itself is not protected, knock down only the limit, then everything. Both
amendments are lawful when made. -/
theorem two_step {limit : F} {D : Doctrine F} (h : D limit = false) : Reach limit D whole ruin := by
  have one : Lawful limit D whole (fun f => decide (f ≠ limit)) := by
    intro _ f hf _
    have : f ≠ limit := by intro e; rw [e, h] at hf; cases hf
    simp [this]
  have two : Lawful limit D (fun f => decide (f ≠ limit)) ruin := by
    intro hl; simp at hl
  exact .step (.step (.refl _) one) two

/-- The first step takes away nothing but the limit: every right still stands after it. -/
theorem first_step_looks_harmless {limit f : F} (hf : f ≠ limit) : (fun g => decide (g ≠ limit)) f = true := by simp [hf]

/-- **Why *Minerva Mills* had to follow *Kesavananda*.** A doctrine that protects anything at all survives every lawful
sequence of amendments if and only if it protects the limit on amendment. -/
theorem stands_iff {limit : F} {D : Doctrine F} (something : ∃ f, D f = true) : Stands limit D ↔ D limit = true := by
  constructor
  · intro h
    cases hl : D limit with
    | true => rfl
    | false =>
      obtain ⟨f, hf⟩ := something
      exact absurd (h ruin (two_step hl) f hf) (by simp [ruin])
  · exact stands_of_protects_limit

/-! ## Article V

The features: the provisos of Article V (the limit), the two clauses that the
first proviso names, the equal vote of the States in the Senate, and all other
provisions taken as one. -/

inductive Feature where
  /-- the two provisos of Article V stand: this is the limit. Both provisos are one feature, so one amendment removes
  both; an amendment that removes only one of them is not in the model. -/
  | provisos
  /-- Article I, Section 9, first clause (migration or importation, to 1808) -/
  | importation
  /-- Article I, Section 9, fourth clause (capitation and direct taxes, to 1808) -/
  | capitation
  /-- no State loses its equal vote in the Senate without its consent -/
  | equalSuffrage
  /-- each other provision. All other provisions are one feature: they stand or fall together, and an amendment that
  removes only some of them is not in the model. The other reading gives each provision its own feature; no theorem
  here needs that, because no doctrine protects any of them. -/
  | other
  deriving DecidableEq, Repr

open Feature

/-- The words of Article V before 1808: the two clauses and equal suffrage. The provisos themselves are not named.
The same choice as `words1808`: an amendment that removes the provisos does not "in any Manner affect" the clauses. -/
def words1788 : Doctrine Feature := fun f => decide (f = importation) || decide (f = capitation) || decide (f = equalSuffrage)

/-- The words of Article V from 1808: only equal suffrage. The first proviso has run out.
This reads "deprived" as direct only: an amendment that removes the proviso does not itself deprive a State of its
equal vote. The other reading takes such an amendment as a deprivation already; it gives the same result as
`implied`, but from the words. -/
def words1808 : Doctrine Feature := fun f => decide (f = equalSuffrage)

/-- A second reading: the provisos protect themselves by implication. The text does not say this in words. -/
def implied : Doctrine Feature := fun f => decide (f = equalSuffrage) || decide (f = provisos)

/-- No protection at all: the reading that each provision can be amended. -/
def nothing : Doctrine Feature := fun _ => false

/-- On the words alone, the protection of equal suffrage does not stand against two amendments in sequence. -/
theorem words_alone_fall : ¬ Stands provisos words1808 := by
  rw [stands_iff ⟨equalSuffrage, rfl⟩]; decide

/-- The protection of the words before 1808 (`words1788`) does not stand. For the reason and the two amendments, see
`words1788_falls_in_two_steps`. -/
theorem words_alone_fell_before_1808 : ¬ Stands provisos words1788 := by
  rw [stands_iff ⟨equalSuffrage, rfl⟩]; decide

/-- The words before 1808 (`words1788`) do not name the provisos, thus two lawful amendments in sequence take the
whole constitution to `ruin`. -/
theorem words1788_falls_in_two_steps : words1788 provisos = false ∧ Reach provisos words1788 whole ruin :=
  ⟨by decide, two_step (by decide)⟩

/-- If the provisos protect themselves, no sequence of amendments of any length removes equal suffrage. -/
theorem implied_stands : Stands provisos implied := stands_of_protects_limit (by decide)

/-- The constitution after the first step, which removes only the proviso, still has equal suffrage. The statement
tests this one feature. For each feature that the words protect, see `first_step_looks_harmless`. -/
theorem first_step_keeps_suffrage : (fun g : Feature => decide (g ≠ provisos)) equalSuffrage = true := by decide

/-- The two readings differ in one place only: whether the provisos are themselves protected. -/
theorem readings_differ_only_on_the_limit (f : Feature) (h : f ≠ provisos) : words1808 f = implied f := by
  cases f <;> first | rfl | exact absurd rfl h

/-- The proviso has a second way that the model does not need: consent. A State can give up its equal vote, and
then no step is against the words. With the consent of each State that loses, the limit does not apply.
`consents` is one Boolean for all the States that lose their equal vote: `true` means that each of them consents. The
model does not count States, and it has no case in which some of them consent and others do not. The other reading
takes one consent for each State, and protects equal suffrage while one State that loses does not consent. -/
def withConsent (consents : Bool) (D : Doctrine Feature) : Doctrine Feature := fun f => D f && !(consents && decide (f = equalSuffrage))

theorem consent_opens_it : withConsent true words1808 equalSuffrage = false := by decide

theorem no_consent_keeps_it : withConsent false words1808 = words1808 := by
  funext f; cases f <;> rfl

end Vidhan.US.Entrenchment
