namespace NumSpec.RealProbes

open Identify (Promise Distinguishes)
open Fan (sampleFlux)
open Sectors (generators)

abbrev Sector := Bool × Bool × Bool

/-- One point strictly inside each sector, with axis weight 1 and diagonal weight √2. -/
noncomputable def probe (s : Sector) : ℝ × ℝ :=
  let g := generators s.1 s.2.1 s.2.2
  (Rays.blend 1 (Real.sqrt 2) g.1, Rays.blend 1 (Real.sqrt 2) g.2)

/-- Unit diagonal samples determine Burgers consistency in the resolved class. -/
theorem consistency_iff_diagonal {f : Flux} (hf : Language.Resolved f) :
    (∀ x : ℝ, eval x x f = x ^ 2 / 2) ↔ ∀ i, (sampleFlux f).D i i = 1/2 := by
  rw [← hf.consistency_iff]
  constructor
  · intro h i
    cases i
    · exact h.2
    · exact h.1
  · exact fun h => ⟨h true, h false⟩

/-- An exact answer uniquely specifies both rational coordinates in the basis 1, √2. -/
theorem split_answer {a b c d : ℚ}
    (h : (a : ℝ) + b * Real.sqrt 2 = (c : ℝ) + d * Real.sqrt 2) :
    a = c ∧ b = d := by
  have hb : b = d := by
    by_contra ne
    apply (irrational_sqrt_two.ratCast_mul (sub_ne_zero.mpr ne)).ne_rat (c - a)
    push_cast
    rw [sub_mul]
    linarith only [h]
  rw [hb] at h
  exact ⟨by exact_mod_cast add_right_cancel h, hb⟩

theorem eval_probe {f : Flux} (hf : Language.Resolved f) (i j first : Bool) :
    let z := probe (i, j, first)
    let t := sampleFlux f
    eval z.1 z.2 f = ((t.A first (if first then i else j) + 2 * t.D i j : ℚ) : ℝ) +
      t.B i j first * Real.sqrt 2 := by
  dsimp only [probe]
  rw [← Fan.eval_normalize hf, Fan.normalize,
    Fan.eval_compile _ i j first zero_le_one (Real.sqrt_nonneg 2),
    Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 2)]
  push_cast
  ring

/-- Same-sign sectors fix the four axis values. These in turn fix every diagonal. -/
theorem probe_distinguishes : Distinguishes (Set.range probe) := by
  intro f g hf hg agree
  apply (Fan.sampleFlux_eq_iff hf.1.resolved hg.1.resolved).mp
  have parts (i j first : Bool) :
      (sampleFlux f).A first (if first then i else j) + 2 * (sampleFlux f).D i j =
        (sampleFlux g).A first (if first then i else j) + 2 * (sampleFlux g).D i j ∧
      (sampleFlux f).B i j first = (sampleFlux g).B i j first := by
    let z := probe (i, j, first)
    apply split_answer
    exact (eval_probe hf.1.resolved i j first).symm.trans
      ((agree z.1 z.2 ⟨(i, j, first), rfl⟩).trans (eval_probe hg.1.resolved i j first))
  have axes (first i : Bool) : (sampleFlux f).A first i = (sampleFlux g).A first i := by
    have h := (parts i i first).1
    rw [ite_self, (consistency_iff_diagonal hf.1.resolved).mp hf.2 i,
      (consistency_iff_diagonal hg.1.resolved).mp hg.2 i] at h
    exact add_right_cancel h
  refine Fan.Table.ext axes ?_ (fun i j first => (parts i j first).2)
  intro i j
  have h := (parts i j true).1
  rw [axes] at h
  exact mul_left_cancel₀ (by norm_num : (2 : ℚ) ≠ 0) (add_left_cancel h)

#print axioms consistency_iff_diagonal
#print axioms split_answer
#print axioms eval_probe
#print axioms probe_distinguishes

end NumSpec.RealProbes
