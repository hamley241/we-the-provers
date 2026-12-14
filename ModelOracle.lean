import USC.Models
/-!
# The model oracle

Test machinery, not a proof. `lake exe model-oracle out.json` computes each directly computable definition of
`USC/Model.lean` and `USC/Model/*.lean` on the fixed grid
`model-correspondence-v1` and writes the rows as one JSON document. `tools/model_correspondence.py` computes its own
Python mirrors on its own copy of the grid and compares. A proposition is converted to `Bool` with `decide`.
-/
open Lean (Json toJson)
open Vidhan Vidhan.US Vidhan.US.Sunsets Vidhan.US.Apportionment

namespace ModelOracle

instance (a b : Nat) : Decidable (twoThirds a b) := by unfold twoThirds; exact inferInstance
instance (a b : Nat) : Decidable (threeFourths a b) := by unfold threeFourths; exact inferInstance
instance (a b : Nat) : Decidable (majority a b) := by unfold majority; exact inferInstance

def range (a b : Nat) : List Nat := (List.range (b + 1 - a)).map (· + a)

/-- All lists of length 0 to 3 with entries 0 to 4. -/
def smallLists : List (List Nat) :=
  [[]] ++ (range 0 4).map (fun a => [a]) ++ (range 0 4).flatMap (fun a => (range 0 4).map (fun b => [a, b]))
    ++ (range 0 4).flatMap (fun a => (range 0 4).flatMap (fun b => (range 0 4).map (fun c => [a, b, c])))

def nats (l : List Nat) : Json := toJson l

def row (d : String) (input : List Json) (output : Json) : Json :=
  Json.mkObj [("definition", Json.str d), ("input", Json.arr input.toArray), ("output", output)]

def thresholds : List Nat :=
  range 0 64 ++ [99, 100, 101, 217, 218, 219, 269, 270, 289, 290, 434, 435, 436, 537, 538, 539]

def thresholdRows : List Json :=
  let sq := thresholds.flatMap (fun a => thresholds.map (fun b => (a, b)))
  sq.map (fun (a, b) => row "Vidhan.US.twoThirds" [toJson a, toJson b] (toJson (decide (twoThirds a b))))
    ++ sq.map (fun (a, b) => row "Vidhan.US.threeFourths" [toJson a, toJson b] (toJson (decide (threeFourths a b))))
    ++ sq.map (fun (a, b) => row "Vidhan.US.majority" [toJson a, toJson b] (toJson (decide (majority a b))))

def coreRows : List Json :=
  let triples := (range 0 8).flatMap (fun a => (range 0 8).flatMap (fun b => (range 0 8).map (fun c => (a, b, c))))
    ++ [(435, 100, 3), (435, 100, 0)]  -- the fixed triple (0, 0, 0) is already in the cube
  let pairs := (range 0 40).flatMap (fun s => (range 0 10).map (fun y => (s, y)))
    ++ [(729, 365), (730, 365), (731, 365), (731, 366), (732, 366), (733, 366)]
  let offices : List (String × Office) :=
    [("representative", .representative), ("senator", .senator), ("president", .president)]
  triples.map (fun (a, b, c) => row "Vidhan.US.electors" [toJson a, toJson b, toJson c] (toJson (electors a b c)))
    ++ pairs.map (fun (s, y) => row "Vidhan.US.maxElections" [toJson s, toJson y] (toJson (maxElections s y)))
    ++ pairs.map (fun (s, y) => row "Vidhan.US.tenure" [toJson s, toJson y] (toJson (tenure s y)))
    ++ offices.map (fun (n, o) => row "Vidhan.US.minAge" [Json.str n] (toJson (minAge o)))

/-- The distinct ribbons of the theorems of `USC/Model/Sunsets.lean`. -/
def sunsetRibbons : List (List Nat) :=
  [[17880621], [19190116, 19331205], [19330123], [19331205], [19510227], [], [18040615, 19330123]]

/-- The ribbon theorems of `USC/Model/Sunsets.lean`: article, quotation, start, ends. -/
def ribbonTheorems : List (String × Article × Text × List Nat) :=
  [("a1_s9", a1_s9, law!"shall not be prohibited by the Congress prior to the Year one thousand eight hundred and eight", [17880621]),
   ("a5", a5, law!"no Amendment which may be made prior to the Year One thousand eight hundred and eight", [17880621]),
   ("am18", am18, law!"within seven years from the date of the submission hereof to the States by the Congress", [19190116, 19331205]),
   ("am20", am20, law!"within seven years from the date of its submission", [19330123]),
   ("am21", am21, law!"within seven years from the date of the submission hereof to the States by the Congress", [19331205]),
   ("am22", am22, law!"several States within seven years from the date of its submission to the States by the Congress", [19510227]),
   ("am27", am27, law!"within seven years", []),
   ("am20", am20, law!"Sections 1 and 2 shall take effect on the 15th day of October following the ratification of this article.", [19330123]),
   ("am22", am22, law!"this Article shall not apply to any person holding the office of President when this Article was proposed by the Congress", [19510227]),
   ("am12", am12, law!"before the fourth day of March next following", [18040615, 19330123])]

def ribbonRows : List Json :=
  smallLists.flatMap (fun l => (range 0 6).map (fun d => row "Vidhan.lit" [nats l, toJson d] (toJson (lit l d))))
    ++ sunsetRibbons.flatMap (fun l => l.flatMap (fun p => [p - 1, p, p + 1].map (fun d =>
      row "Vidhan.lit" [nats l, toJson d] (toJson (lit l d)))))
    ++ ribbonTheorems.map (fun (n, a, q, ends) =>
      row "Vidhan.Article.follows" [Json.str n, Json.str q.words, toJson (0 : Nat), nats ends]
        (toJson (a.follows 0 ends (fun t => hears t q))))

def dates : List Nat :=
  [0, 19000101, 20000101] ++ [19450412, 19470321, 19510227, 19530120].flatMap (fun p => [p - 1, p, p + 1])

def tenureJson (t : Tenure) : Json := nats [t.start, t.finish]

def sunsetRows : List Json :=
  let tenures := dates.flatMap (fun s => dates.map (fun f => (⟨s, f⟩ : Tenure)))
  (range 1775 1810).map (fun y => row "Vidhan.US.Sunsets.before1808" [toJson y] (toJson (decide (before1808 y))))
    ++ dates.map (fun p => row "Vidhan.US.Sunsets.sevenYearsAfter" [toJson p] (toJson (sevenYearsAfter p)))
    ++ dates.flatMap (fun p => dates.map (fun q =>
      row "Vidhan.US.Sunsets.inTime" [toJson p, toJson q] (toJson (decide (inTime p q)))))
    ++ tenures.flatMap (fun t => dates.map (fun d =>
      row "Vidhan.US.Sunsets.holds" [tenureJson t, toJson d] (toJson (decide (holds t d)))))
    ++ tenures.map (fun t => row "Vidhan.US.Sunsets.exempt" [tenureJson t] (toJson (decide (exempt t))))
    ++ tenures.map (fun t => row "Vidhan.US.Sunsets.remainderApplies" [tenureJson t] (toJson (decide (remainderApplies t))))
    ++ [0, 1014, 1015, 1016, 19330123, 19331014, 19331015, 19331016, 99999999].map (fun r =>
      row "Vidhan.US.Sunsets.octoberAfter" [toJson r] (toJson (octoberAfter r)))
    ++ [row "Vidhan.US.Sunsets.proposed22" [] (toJson proposed22),
        row "Vidhan.US.Sunsets.operative22" [] (toJson operative22),
        row "Vidhan.US.Sunsets.truman" [] (Json.mkObj [("start", toJson truman.start), ("finish", toJson truman.finish)])]

def apportionmentRows : List Json :=
  let pops := [0, 1, 29999, 30000, 30001, 59999, 60000, 60001, 1949999, 1950000, 1950001]
  let small := range 0 15 ++ [65]
  pops.flatMap (fun p => small.flatMap (fun s => small.map (fun h =>
      row "Vidhan.US.Apportionment.Allowed" [toJson p, toJson s, toJson h] (toJson (decide (Allowed p s h))))))
    ++ pops.flatMap (fun p => small.map (fun r =>
      row "Vidhan.US.Apportionment.StateAllowed" [toJson p, toJson r] (toJson (decide (StateAllowed p r)))))
    ++ [row "Vidhan.US.Apportionment.firstNumbers" [] (nats firstNumbers)]
    ++ (smallLists ++ [firstNumbers]).map (fun l => row "Vidhan.US.Apportionment.total" [nats l] (toJson (total l)))

/-! ## Elections, Succession, Entrenchment: values are encoded by stable constructor tags, not `Repr` -/

def tag (t : String) (fields : List (String × Json) := []) : Json := Json.mkObj (("tag", Json.str t) :: fields)

def outcomeJson : Elections.Outcome → Json
  | .elected i => tag "elected" [("place", toJson i)]
  | .house => tag "house"
  | .houseTie => tag "houseTie"

def atNoonJson : Elections.AtNoon → Json
  | .president => tag "president"
  | .vicePresidentElectActs => tag "vicePresidentElectActs"
  | .asCongressProvides => tag "asCongressProvides"

def voteLists : List (List Nat) :=
  smallLists ++ [[269, 269], [270, 268], [99, 84, 41, 37], [10, 9, 8, 8], [10, 10, 9, 8], [73, 73, 65, 64, 1],
    [73, 72, 65, 64, 2]]

def electionRows : List Json :=
  let ns := range 0 12 ++ [138, 261, 538]
  let cube := (range 0 12).flatMap (fun a => (range 0 12).flatMap (fun b => (range 0 12).map (fun c => (a, b, c))))
  let triples := cube ++ [(50, 33, 25), (50, 34, 25), (50, 34, 26), (50, 50, 25), (100, 66, 50), (100, 67, 50),
    (100, 67, 51), (52, 49, 33)]
  let bools := [false, true]
  voteLists.flatMap (fun l =>
      [row "Vidhan.US.Elections.top" [nats l] (toJson (Elections.top l)),
       row "Vidhan.US.Elections.leaders" [nats l] (nats (Elections.leaders l)),
       row "Vidhan.US.Elections.houseList" [nats l] (nats (Elections.houseList l))]
      ++ (range 0 (l.length + 1)).flatMap (fun i =>
        [row "Vidhan.US.Elections.nth" [nats l, toJson i] (toJson (Elections.nth l i)),
         row "Vidhan.US.Elections.above" [nats l, toJson i] (nats (Elections.above l i))])
      ++ ns.flatMap (fun n =>
        [row "Vidhan.US.Elections.majorities" [nats l, toJson n] (nats (Elections.majorities l n)),
         row "Vidhan.US.Elections.count12" [nats l, toJson n] (outcomeJson (Elections.count12 l n)),
         row "Vidhan.US.Elections.countOld" [nats l, toJson n] (outcomeJson (Elections.countOld l n))]))
    ++ triples.flatMap (fun (s, p, v) =>
      [row "Vidhan.US.Elections.houseChooses" [toJson s, toJson p, toJson v] (toJson (decide (Elections.houseChooses s p v))),
       row "Vidhan.US.Elections.senateChooses" [toJson s, toJson p, toJson v] (toJson (decide (Elections.senateChooses s p v)))])
    ++ bools.flatMap (fun a => bools.map (fun b =>
      row "Vidhan.US.Elections.atNoon" [toJson a, toJson b] (atNoonJson (Elections.atNoon a b))))

instance : (p : Succession.Phase) → Decidable (Succession.clockLegal p)
  | .normal => inferInstanceAs (Decidable True)
  | .ownDeclaration => inferInstanceAs (Decidable True)
  | .declaredByOthers => inferInstanceAs (Decidable True)
  | .fourDays d => inferInstanceAs (Decidable (d ≤ 4))
  | .congress d => inferInstanceAs (Decidable (d ≤ 21))

def officesJson (o : Succession.Offices) : Json :=
  Json.mkObj [("president", toJson o.president), ("vicePresident", toJson o.vicePresident)]

def phaseJson : Succession.Phase → Json
  | .normal => tag "normal"
  | .ownDeclaration => tag "ownDeclaration"
  | .declaredByOthers => tag "declaredByOthers"
  | .fourDays d => tag "fourDays" [("day", toJson d)]
  | .congress d => tag "congress" [("day", toJson d)]

def eventJson : Succession.Event → Json
  | .presidentUnable => tag "presidentUnable"
  | .presidentAble => tag "presidentAble"
  | .othersDeclare => tag "othersDeclare"
  | .dayPasses => tag "dayPasses"
  | .vote a b c e => tag "vote" [("houseYes", toJson a), ("houseN", toJson b), ("senateYes", toJson c), ("senateN", toJson e)]

def successionRows : List Json :=
  let bools := [false, true]
  let offices : List Succession.Offices := bools.flatMap (fun p => bools.map (fun v => ⟨p, v⟩))
  let quads (k : Nat) := (range 0 k).flatMap (fun a => (range 0 k).flatMap (fun b =>
    (range 0 k).flatMap (fun c => (range 0 k).map (fun e => (a, b, c, e)))))
  let fixed := [(217, 435, 51, 100), (218, 435, 50, 100), (218, 435, 51, 100), (289, 435, 67, 100),
    (290, 435, 66, 100), (290, 435, 67, 100)]
  let q j (t : Nat × Nat × Nat × Nat) : List Json := let (a, b, c, e) := t; [toJson a, toJson b, toJson c, toJson e] ++ j
  let phases : List Succession.Phase := [.normal, .ownDeclaration, .declaredByOthers]
    ++ (range 0 5).map .fourDays ++ (range 0 22).map .congress
  let events : List Succession.Event := [.presidentUnable, .presidentAble, .othersDeclare, .dayPasses,
    .vote 0 435 0 100, .vote 289 435 67 100, .vote 290 435 66 100, .vote 290 435 67 100]
  let lists : List (List Succession.Event) := [[]] ++ events.map (fun a => [a])
    ++ events.flatMap (fun a => events.map (fun b => [a, b]))
    ++ events.flatMap (fun a => events.flatMap (fun b => events.map (fun c => [a, b, c])))
  offices.map (fun o => row "Vidhan.US.Succession.presidentLeaves" [officesJson o] (officesJson (Succession.presidentLeaves o)))
    ++ (quads 5 ++ fixed).map (fun (a, b, c, e) =>
      row "Vidhan.US.Succession.confirmed" (q [] (a, b, c, e)) (toJson (decide (Succession.confirmed a b c e))))
    ++ offices.flatMap (fun o => (quads 5 ++ fixed).map (fun (a, b, c, e) =>
      row "Vidhan.US.Succession.fillVacancy" ([officesJson o] ++ q [] (a, b, c, e)) (officesJson (Succession.fillVacancy o a b c e))))
    ++ (quads 8 ++ fixed).map (fun (a, b, c, e) =>
      row "Vidhan.US.Succession.afterVote" (q [] (a, b, c, e)) (phaseJson (Succession.afterVote a b c e)))
    ++ (range 0 6).map (fun d => row "Vidhan.US.Succession.fourDaysTick" [toJson d] (phaseJson (Succession.fourDaysTick d)))
    ++ (range 0 23).map (fun d => row "Vidhan.US.Succession.congressTick" [toJson d] (phaseJson (Succession.congressTick d)))
    ++ phases.map (fun p => row "Vidhan.US.Succession.acting" [phaseJson p] (toJson (Succession.acting p)))
    ++ phases.map (fun p => row "Vidhan.US.Succession.clockLegal" [phaseJson p] (toJson (decide (Succession.clockLegal p))))
    ++ phases.flatMap (fun p => events.map (fun e =>
      row "Vidhan.US.Succession.step" [phaseJson p, eventJson e] (phaseJson (Succession.step p e))))
    ++ phases.flatMap (fun p => lists.map (fun es =>
      row "Vidhan.US.Succession.run" [phaseJson p, Json.arr (es.map eventJson).toArray] (phaseJson (Succession.run p es))))

def entrenchmentRows : List Json :=
  let features : List (String × Entrenchment.Feature) := [("provisos", .provisos), ("importation", .importation),
    ("capitation", .capitation), ("equalSuffrage", .equalSuffrage), ("other", .other)]
  let doctrines : List (String × Entrenchment.Doctrine Entrenchment.Feature) := [("words1788", Entrenchment.words1788),
    ("words1808", Entrenchment.words1808), ("implied", Entrenchment.implied), ("nothing", Entrenchment.nothing)]
  features.flatMap (fun (fn, f) =>
      [row "Vidhan.US.Entrenchment.whole" [Json.str fn]
        (toJson ((Entrenchment.whole : Entrenchment.Constitution Entrenchment.Feature) f)),
       row "Vidhan.US.Entrenchment.ruin" [Json.str fn]
        (toJson ((Entrenchment.ruin : Entrenchment.Constitution Entrenchment.Feature) f))]
      ++ doctrines.map (fun (dn, D) => row ("Vidhan.US.Entrenchment." ++ dn) [Json.str fn] (toJson (D f))))
    ++ [false, true].flatMap (fun b => doctrines.flatMap (fun (dn, D) => features.map (fun (fn, f) =>
      row "Vidhan.US.Entrenchment.withConsent" [toJson b, Json.str dn, Json.str fn] (toJson (Entrenchment.withConsent b D f)))))

/-! ## Presentment: Chamber, Weekday, OtherMeasureKind by stable tags; votes and attempts by fields -/

def chamberJson : Presentment.Chamber → Json
  | .house => tag "house"
  | .senate => tag "senate"

def weekdayJson : Presentment.Weekday → Json
  | .sunday => tag "sunday"
  | .monday => tag "monday"
  | .tuesday => tag "tuesday"
  | .wednesday => tag "wednesday"
  | .thursday => tag "thursday"
  | .friday => tag "friday"
  | .saturday => tag "saturday"

def kindJson : Presentment.OtherMeasureKind → Json
  | .order => tag "order"
  | .resolution => tag "resolution"
  | .vote => tag "vote"

def voteJson (v : Presentment.ChamberVote) : Json :=
  Json.mkObj [("chamber", chamberJson v.chamber), ("yes", toJson v.yes), ("denominator", toJson v.denominator),
    ("yeasAndNays", toJson v.yeasAndNays), ("namesEntered", toJson v.namesEntered)]

def attemptJson (a : Presentment.OverrideAttempt) : Json :=
  Json.mkObj [("first", voteJson a.first), ("second", voteJson a.second),
    ("objectionsEntered", toJson a.objectionsEntered), ("sentWithObjections", toJson a.sentWithObjections)]

def cvote (c : Presentment.Chamber) (yes d : Nat) : Presentment.ChamberVote :=
  { chamber := c, yes := yes, denominator := d, yeasAndNays := true, namesEntered := true }

/-- The tallies: 0 to 4 by 0 to 4 (a zero denominator, yes above the denominator) and the boundaries at 100 and 435. -/
def tallies : List (Nat × Nat) :=
  (range 0 4).flatMap (fun y => (range 0 4).map (fun d => (y, d)))
    ++ [(66, 100), (67, 100), (68, 100), (289, 435), (290, 435), (291, 435)]

/-- The curated attempts for origin `o`: a passing baseline (each vote exactly two thirds), each of the six records
false, one vote short in each House, a zero denominator and yes above the denominator in each House, and the wrong
orders. Each one has a tally outside `tallies`, so no row repeats a row of the cross-product. -/
def attempts (o : Presentment.Chamber) : List Presentment.OverrideAttempt :=
  let b : Presentment.OverrideAttempt :=
    { first := cvote o 30 45, second := cvote o.other 66 99, objectionsEntered := true, sentWithObjections := true }
  [b,
   { b with first := { b.first with yeasAndNays := false } },
   { b with first := { b.first with namesEntered := false } },
   { b with second := { b.second with yeasAndNays := false } },
   { b with second := { b.second with namesEntered := false } },
   { b with objectionsEntered := false },
   { b with sentWithObjections := false },
   { b with first := cvote o 29 45 },
   { b with second := cvote o.other 65 99 },
   { b with first := cvote o 0 0 },
   { b with first := cvote o 46 45 },
   { b with second := cvote o.other 0 0 },
   { b with second := cvote o.other 100 99 },
   { b with first := cvote o.other 30 45, second := cvote o 66 99 },
   { b with second := cvote o 66 99 },
   { b with first := cvote o.other 30 45 }]

/-- The attempts for the paths and the outcome: the pass, one vote short in each House, and the three wrong orders. -/
def pathAttempts (o : Presentment.Chamber) : List Presentment.OverrideAttempt :=
  [0, 7, 8, 13, 14, 15].filterMap (fun i => (attempts o)[i]?)

def actionJson : Presentment.PresidentialAction → Json
  | .signed n => tag "signed" [("elapsedCalendarDays", toJson n)]
  | .returnedWithObjections n => tag "returnedWithObjections" [("elapsedCalendarDays", toJson n)]
  | .noAction => tag "noAction"

def billOutcomeJson : Presentment.BillOutcome → Json
  | .lawBySignature => tag "lawBySignature"
  | .lawByOverride => tag "lawByOverride"
  | .lawByLapse => tag "lawByLapse"
  | .notLawReturned => tag "notLawReturned"
  | .notLawPreventedReturn => tag "notLawPreventedReturn"

def presentmentRows : List Json :=
  let P := "Vidhan.US.Presentment."
  let bools := [false, true]
  let chambers : List Presentment.Chamber := [.house, .senate]
  let weekdays : List Presentment.Weekday := [.sunday, .monday, .tuesday, .wednesday, .thursday, .friday, .saturday]
  let kinds : List Presentment.OtherMeasureKind := [.order, .resolution, .vote]
  let votes := tallies.map (fun (y, d) => cvote .house y d)
  let cross : List (Presentment.Chamber × Presentment.OverrideAttempt) :=
    chambers.flatMap (fun o => chambers.flatMap (fun c1 => chambers.flatMap (fun c2 =>
      tallies.flatMap (fun (y1, d1) => tallies.map (fun (y2, d2) =>
        (o, { first := cvote c1 y1 d1, second := cvote c2 y2 d2, objectionsEntered := true,
              sentWithObjections := true }))))))
  let curated := chambers.flatMap (fun o => (attempts o).map (fun a => (o, a)))
  let paths := chambers.flatMap (fun o => (pathAttempts o).map (fun a => (o, a)))
  let actions : List Presentment.PresidentialAction :=
    .noAction :: ((range 0 14).map Presentment.PresidentialAction.signed
      ++ (range 0 14).map Presentment.PresidentialAction.returnedWithObjections)
  let outcomes : List Presentment.BillOutcome :=
    [.lawBySignature, .lawByOverride, .lawByLapse, .notLawReturned, .notLawPreventedReturn]
  chambers.map (fun c => row (P ++ "Chamber.other") [chamberJson c] (chamberJson c.other))
    ++ weekdays.map (fun w => row (P ++ "Weekday.next") [weekdayJson w] (weekdayJson w.next))
    ++ bools.flatMap (fun r => chambers.map (fun o =>
      row (P ++ "revenueOriginOK") [toJson r, chamberJson o] (toJson (Presentment.revenueOriginOK r o))))
    ++ bools.flatMap (fun h => bools.map (fun s =>
      row (P ++ "billRequiresPresentment") [toJson h, toJson s] (toJson (Presentment.billRequiresPresentment h s))))
    ++ kinds.flatMap (fun k => bools.flatMap (fun c => bools.map (fun q =>
      row (P ++ "otherMeasureRequiresPresentment") [kindJson k, toJson c, toJson q]
        (toJson (Presentment.otherMeasureRequiresPresentment k c q)))))
    ++ votes.map (fun v => row (P ++ "validTally") [voteJson v] (toJson (Presentment.validTally v)))
    ++ votes.map (fun v => row (P ++ "passesTwoThirds") [voteJson v] (toJson (Presentment.passesTwoThirds v)))
    ++ (cross ++ curated).map (fun (o, a) =>
      row (P ++ "overrideApproved") [chamberJson o, attemptJson a] (toJson (Presentment.overrideApproved o a)))
    ++ curated.map (fun (o, a) =>
      row (P ++ "overrideProcedureComplies") [chamberJson o, attemptJson a]
        (toJson (Presentment.overrideProcedureComplies o a)))
    ++ kinds.flatMap (fun k => bools.flatMap (fun c => bools.flatMap (fun q => bools.flatMap (fun ap =>
      bools.flatMap (fun dis => curated.map (fun (o, a) =>
        row (P ++ "otherMeasureClearsArticleI7") [kindJson k, toJson c, toJson q, toJson ap, toJson dis, chamberJson o, attemptJson a]
          (toJson (Presentment.otherMeasureClearsArticleI7 k c q ap dis o a))))))))
    ++ weekdays.map (fun w => row (P ++ "tenDayDeadline") [weekdayJson w] (toJson (Presentment.tenDayDeadline w)))
    ++ weekdays.flatMap (fun w => (range 0 14).map (fun n =>
      row (P ++ "countedDaysAfter") [weekdayJson w, toJson n] (toJson (Presentment.countedDaysAfter w n))))
    ++ weekdays.flatMap (fun w => actions.map (fun x =>
      row (P ++ "signaturePath") [weekdayJson w, actionJson x] (toJson (Presentment.signaturePath w x))))
    ++ weekdays.flatMap (fun w => actions.map (fun x =>
      row (P ++ "timelyReturn") [weekdayJson w, actionJson x] (toJson (Presentment.timelyReturn w x))))
    ++ weekdays.flatMap (fun w => actions.flatMap (fun x => paths.map (fun (o, a) =>
      row (P ++ "overridePath") [weekdayJson w, actionJson x, chamberJson o, attemptJson a]
        (toJson (Presentment.overridePath w x o a)))))
    ++ weekdays.flatMap (fun w => actions.flatMap (fun x => bools.map (fun p =>
      row (P ++ "lapsePath") [weekdayJson w, actionJson x, toJson p] (toJson (Presentment.lapsePath w x p)))))
    ++ weekdays.flatMap (fun w => actions.flatMap (fun x => bools.flatMap (fun p => paths.map (fun (o, a) =>
      row (P ++ "outcomeOfPresentedBill") [weekdayJson w, actionJson x, toJson p, chamberJson o, attemptJson a]
        (billOutcomeJson (Presentment.outcomeOfPresentedBill w x p o a))))))
    ++ outcomes.map (fun b => row (P ++ "becomesLaw") [billOutcomeJson b] (toJson (Presentment.becomesLaw b)))

/-! ## Compensation: checkpoints and election lists are numbers -/

def compensationTimes : List Nat := range 0 8

def compensationElectionLists : List (List Nat) :=
  [[]] ++ compensationTimes.map (fun e => [e]) ++ [[1, 2], [2, 1], [1, 1], [0, 4], [2, 4, 6], [6, 4, 2]]

def compensationRows : List Json :=
  let C := "Vidhan.US.Compensation."
  let ts := compensationTimes
  let ls := compensationElectionLists
  ts.flatMap (fun a => ts.flatMap (fun b => ts.map (fun e =>
      row (C ++ "electionIntervenes") [toJson a, toJson b, toJson e] (toJson (Compensation.electionIntervenes a b e)))))
    ++ ts.flatMap (fun a => ts.flatMap (fun b => ls.map (fun l =>
      row (C ++ "hasInterveningElection") [toJson a, toJson b, nats l]
        (toJson (Compensation.hasInterveningElection a b l)))))
    ++ [false, true].flatMap (fun v => ts.flatMap (fun a => ts.flatMap (fun b => ls.map (fun l =>
      row (C ++ "clearsTwentySeventh") [toJson v, toJson a, toJson b, nats l]
        (toJson (Compensation.clearsTwentySeventh v a b l))))))

def document : Json :=
  Json.mkObj [("schema", toJson (1 : Nat)), ("grid", Json.str "model-correspondence-v1"),
    ("rows", Json.arr (thresholdRows ++ coreRows ++ ribbonRows ++ sunsetRows ++ apportionmentRows ++ electionRows
      ++ successionRows ++ entrenchmentRows ++ presentmentRows ++ compensationRows).toArray)]

end ModelOracle

def main (args : List String) : IO UInt32 := do
  match args with
  | [out] =>
    try
      IO.FS.writeFile out (ModelOracle.document.compress ++ "\n")
      return 0
    catch e =>
      IO.eprintln s!"model-oracle: cannot write {out}: {e}"
      return 1
  | _ =>
    IO.eprintln "usage: model-oracle <output.json>"
    return 1
