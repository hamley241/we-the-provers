inductive AtNoon where
  | president
  | vicePresidentElectActs
  | asCongressProvides

def f : Bool → Bool → AtNoon
  | true, _ => .president
  | false, true => .vicePresidentElectActs
  | false, false => .asCongressProvides
