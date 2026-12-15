-- The two shapes of every committed polarity MISMATCH (C3 controls N1 and N3): F is the reference R negated
-- (N1: F = ¬ (R)), or R is F negated (N3: R = ¬ (F)). Either way F and R are not equivalent, for every
-- proposition, with no excluded middle.
theorem n1_shape (R : Prop) : ¬ ((¬ R) ↔ R) := fun h =>
  have hnr : ¬ R := fun r => h.mpr r r
  hnr (h.mp hnr)

theorem n3_shape (F : Prop) : ¬ (F ↔ (¬ F)) := fun h =>
  have hnf : ¬ F := fun f => h.mp f f
  hnf (h.mpr hnf)

#print axioms n1_shape
#print axioms n3_shape
