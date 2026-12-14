inductive OtherMeasureKind where
  | order
  | resolution
  | vote

def f
    (kind : OtherMeasureKind)
    (concurrenceNecessary questionOfAdjournment : Bool) : Bool :=
  match kind with
  | .order | .resolution | .vote =>
      concurrenceNecessary && !questionOfAdjournment
