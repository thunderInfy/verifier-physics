namespace NumSpec.Center.Challenge

private def pos (t : Flux) : Flux := .max t (.sub .L .L)

def flux : Flux :=
  .scale (1/2) (.add (.add (.square (pos .L)) (.square (pos (.scale (-1) .R))))
    (.square (pos (.sub .L (pos .R)))))

theorem formula (p q : ℝ) :
    eval p q flux = (max p 0 ^ 2 + max (-q) 0 ^ 2 + max (p - max q 0) 0 ^ 2) / 2 := by
  simp [flux, pos, eval]
  ring

theorem consistent (p : ℝ) : eval p p flux = p ^ 2 / 2 := by
  rw [formula, max_eq_right (sub_nonpos.mpr (le_max_left p 0))]
  rcases le_total 0 p with h | h
  · simp [max_eq_left h, max_eq_right (neg_nonpos.mpr h)]
  · simp [max_eq_right h, max_eq_left (neg_nonneg.mpr h)]

theorem mixed {p q : ℝ} (hp : 0 < p) (hq : q < 0) :
    eval p q flux = p ^ 2 + q ^ 2 / 2 := by
  rw [formula]
  simp [max_eq_left hp.le, max_eq_right hq.le, max_eq_left (neg_nonneg.mpr hq.le)]
  ring

def cert : Rays.Certificate :=
  ⟨1/2, (1,1,0), (3/4,3/8,1/4), (3/4,5/8,1/4)⟩

/-- Each pair gives the values at zero and one in that order. -/
theorem computed :
    endpoints flux false true = (0,2) ∧ endpoints flux true true = (1,0) ∧
    endpoints flux false false = (0,0) ∧ endpoints flux true false = (0,1) := by
  decide +kernel

theorem separate :
    Sectors.lower flux (1/3) = true ∧ Sectors.lower flux (1/2) = false := by
  decide +kernel

#eval IO.println s!"Positive center | forward {endpoints flux false true}, reverse {endpoints flux true true}"
#eval IO.println s!"Negative center | forward {endpoints flux false false}, reverse {endpoints flux true false}"

#guard certify flux cert

theorem accepted : certify flux cert = true := by decide +kernel

theorem sharp_half :
    (∀ c : ℝ, 0 ≤ c → (MonotoneUnderCFL flux c ↔ c ≤ 1/2)) ∧
    (∀ c : ℝ, 1/2 < c → ∀ lam : ℝ, 0 < lam →
      ∃ u v : Triple ℝ, ordered u v ∧ inBox lam c u ∧ inBox lam c v ∧
        H flux lam v < H flux lam u) := by
  have radius : (cert.radius : ℝ) = 1/2 := by norm_num [cert]
  simpa only [radius] using sharp accepted

theorem step_half {c lam : ℝ} (hc : 0 ≤ c) (hl : 0 < lam) :
    (∀ u v : Triple ℝ, inBox lam c u → inBox lam c v → ordered u v →
      H flux lam u ≤ H flux lam v) ↔ c ≤ 1/2 := by
  have radius : (cert.radius : ℝ) = 1/2 := by norm_num [cert]
  simpa only [radius] using step_iff accepted hc hl

#print axioms formula
#print axioms consistent
#print axioms mixed
#print axioms computed
#print axioms separate
#print axioms accepted
#print axioms sharp_half
#print axioms step_half

end NumSpec.Center.Challenge
