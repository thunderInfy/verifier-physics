namespace NumSpec.QueryUpper

/-- Outside discovery, collect the local flux values in query order. -/
def localReplies (k : Fin 14) : ℚ := eval (position k).1 (position k).2 Paper.localFlux

theorem local_agrees : Agrees (fun p q => eval p q Paper.localFlux) localReplies :=
  fun k => (eval_cast (position k).1 (position k).2 Paper.localFlux).symm

theorem local_reconstructed :
    ∀ p q : ℝ, eval p q (flux localReplies) = eval p q Paper.localFlux := by
  have hq : Language.Quadratic Paper.localFlux :=
    .sub (.scale (1/4) (.add (.square (.atom .L)) (.square (.atom .R))))
      (.scale (1/2) (.mul (.atom (.max (.abs .L) (.abs .R))) (.sub (.atom .R) (.atom .L))))
  exact reconstruct (Fan.resolved_coneQuadratic hq.resolved)
    (hq.resolved.consistency_iff.mp (by decide +kernel)) local_agrees

/-- Literal replies for the consistent one-sided flux G(p,q) = p²/2. -/
def leftReplies (k : Fin 14) : ℚ :=
  (#v[1/2, 1/2, 0, 0, 1/2, 1/2, 2, 2, 2, 2, 1/2, 1/2, 1/2, 1/2] : Vector ℚ 14)[k]

theorem left_agrees : Agrees (fun p _ => p ^ 2 / 2) leftReplies := by
  have h : ∀ k, leftReplies k = (position k).1 ^ 2 / 2 := by decide +kernel
  intro k
  simp [h]

theorem left_reconstructed :
    ∀ p q : ℝ, eval p q (flux leftReplies) = p ^ 2 / 2 := by
  have hq : Language.Quadratic (.scale (1/2) (.square .L)) := .scale _ (.square (.atom .L))
  have hG : Fan.ConeQuadratic (fun p _ => p ^ 2 / 2) := by
    simpa [eval, div_eq_mul_inv, mul_comm] using Fan.resolved_coneQuadratic hq.resolved
  exact reconstruct hG (fun _ => rfl) left_agrees

def radius (r : Replies) : Option ℚ :=
  match discover r with
  | .accepted d => some d.radius
  | _ => none

theorem local_third : radius localReplies = some (1/3) := by decide +kernel
theorem left_zero : radius leftReplies = some 0 := by decide +kernel

private def display (label : String) (r : Replies) : IO Unit :=
  match discover r with
  | .accepted d => IO.println s!"{label} | radius={d.radius} checked={Center.certify (flux r) d}"
  | _ => IO.println s!"{label} | no certificate"

#eval display "Local" localReplies
#eval display "Left" leftReplies

#print axioms local_agrees
#print axioms left_agrees
#print axioms local_reconstructed
#print axioms left_reconstructed
#print axioms local_third
#print axioms left_zero

end NumSpec.QueryUpper
