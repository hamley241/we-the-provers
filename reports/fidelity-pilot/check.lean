import USC.Model
import USC.Model.Elections
import USC.Model.Presentment
open Vidhan.US
example : twoThirds 0 0 := by unfold twoThirds; decide  -- 2 * 0 ≤ 3 * 0
example : twoThirds 2 1 := by unfold twoThirds; decide  -- 2 * 1 ≤ 3 * 2
example : threeFourths 2 1 := by unfold threeFourths; decide  -- 3 * 1 ≤ 4 * 2
example : threeFourths 0 0 := by unfold threeFourths; decide  -- 3 * 0 ≤ 4 * 0
#eval electors 8 2 6
#eval repr (Elections.count12 [6, 7] 10)
#eval repr (Elections.count12 [] 0)
open Presentment in
#eval [Weekday.sunday, .monday, .tuesday, .wednesday, .thursday, .friday, .saturday].map
  (fun w => (repr w, tenDayDeadline w, countedDaysAfter w (tenDayDeadline w), countedDaysAfter w (tenDayDeadline w - 1)))
