import USC.Model.Entrenchment
import USC.Model.Sunsets
open Vidhan.US.Entrenchment Vidhan.US.Sunsets
-- E23 calls 1 and 2 (the same call): false
example : ¬ Lawful (F := Bool) false (fun x => x) (fun _ => true) (fun x => !x) := by
  intro h; exact absurd (h rfl true rfl rfl) (by decide)
-- E23 call 3: true
example : Lawful (F := Unit) () (fun _ => true) (fun _ => true) (fun _ => true) := by
  intro _ _ _ _; rfl
-- E35 calls 1, 2, 3: false, true, false
example : ¬ holds ({ start := 20210120, finish := 20250120 } : Tenure) 20250120 := by simp only [holds]; decide
example : holds ({ start := 20210120, finish := 20250120 } : Tenure) 20210120 := by simp only [holds]; decide
example : ¬ holds ({ start := 20020713, finish := 20020713 } : Tenure) 20020713 := by simp only [holds]; decide
