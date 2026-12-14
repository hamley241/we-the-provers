inductive AtNoon where
  | president
  | vicePresidentElectActs
  | asCongressProvides

def f : Bool → Bool → AtNoon
  | true, _ => .president
  | false, true => .asCongressProvides
  | false, false => .vicePresidentElectActs
