namespace NumSpec.Fan

open Rays (Quad blend form)
open Sectors (generators sign)

private def axisSample (g : ℚ → ℚ → ℚ) (first s : Bool) : ℚ :=
  g (if first then sign s else 0) (if first then 0 else sign s)

/-- The four signed axes, four diagonals and eight sums of incident generators.
    An entry of B subtracts the two shared ray values from the value at the sum. -/
def samples (g : ℚ → ℚ → ℚ) : Table where
  A := axisSample g
  D i j := g (sign i) (sign j)
  B i j first :=
    let (p, q) := generators i j first
    g (p.1 + p.2) (q.1 + q.2) - axisSample g first (if first then i else j) - g (sign i) (sign j)

def sampleFlux (f : Flux) : Table := samples fun p q => eval p q f

theorem Table.ext {t u : Table}
    (ha : ∀ first s, t.A first s = u.A first s)
    (hd : ∀ i j, t.D i j = u.D i j)
    (hb : ∀ i j first, t.B i j first = u.B i j first) : t = u := by
  cases t
  cases u
  simp only [Table.mk.injEq]
  exact ⟨funext fun a => funext (ha a), funext fun i => funext (hd i),
    funext fun i => funext fun j => funext (hb i j)⟩

private theorem cast_inj {a b : ℚ} (h : (a : ℝ) = (b : ℝ)) : a = b := by
  exact_mod_cast h

/-- Recover the coefficients using weights (1,0), (0,1) and (1,1), respectively. -/
theorem sampleFlux_compile (t : Table) : sampleFlux (compile t) = t := by
  let g := fun p q : ℚ => eval p q (compile t)
  have ha (first s : Bool) : axisSample g first s = t.A first s := by
    apply cast_inj
    unfold axisSample g
    rw [← eval_cast]
    simpa [blend, generators] using eval_compile t s s first (x := 1) (y := 0) zero_le_one le_rfl
  have hd (i j : Bool) : g (sign i) (sign j) = t.D i j := by
    apply cast_inj
    unfold g
    rw [← eval_cast]
    simpa [blend, generators] using eval_compile t i j true (x := 0) (y := 1) le_rfl zero_le_one
  refine Table.ext ha hd ?_
  intro i j first
  let p := (generators i j first).1
  let q := (generators i j first).2
  have hsum : g (p.1 + p.2) (q.1 + q.2) =
      t.A first (if first then i else j) + t.B i j first + t.D i j := by
    apply cast_inj
    unfold g
    rw [← eval_cast]
    simpa [blend, p, q] using eval_compile t i j first (x := 1) (y := 1) zero_le_one zero_le_one
  change g (p.1 + p.2) (q.1 + q.2) - axisSample g first (if first then i else j) -
    g (sign i) (sign j) = _
  rw [hsum, ha, hd]
  ring

/-- Agreement on rational inputs transfers to the executable sampler. -/
theorem samples_eq_sampleFlux {g : ℚ → ℚ → ℚ} {f : Flux}
    (h : ∀ p q : ℚ, (g p q : ℝ) = eval (p : ℝ) (q : ℝ) f) :
    samples g = sampleFlux f := by
  unfold sampleFlux
  apply congrArg samples
  funext p q
  exact cast_inj ((h p q).trans (eval_cast p q f))

theorem sampleFlux_congr {f k : Flux} (h : ∀ p q : ℝ, eval p q f = eval p q k) :
    sampleFlux f = sampleFlux k := by
  apply samples_eq_sampleFlux
  intro p q
  rw [← eval_cast, h]

theorem eval_compile_iff (t u : Table) :
    (∀ p q : ℝ, eval p q (compile t) = eval p q (compile u)) ↔ t = u := by
  constructor
  · intro h
    simpa only [sampleFlux_compile] using sampleFlux_congr h
  · rintro rfl p q
    rfl

/-- The hypothesis of represent, including both boundary rays of every cone. -/
def ConeQuadratic (G : ℝ → ℝ → ℝ) : Prop :=
  ∀ i j first : Bool, ∃ c : Quad, ∀ x y : ℝ, 0 ≤ x → 0 ≤ y →
    G (blend x y (generators i j first).1) (blend x y (generators i j first).2) = form x y c

/-- Membership is an independent assumption. The sampler needs no coefficient witnesses. -/
theorem eval_compile_samples {G : ℝ → ℝ → ℝ} {g : ℚ → ℚ → ℚ}
    (hG : ConeQuadratic G) (hg : ∀ p q : ℚ, (g p q : ℝ) = G p q) :
    ∀ p q : ℝ, eval p q (compile (samples g)) = G p q := by
  obtain ⟨t, ht⟩ := represent G hG
  have he : samples g = sampleFlux (compile t) :=
    samples_eq_sampleFlux fun p q => (hg p q).trans (ht p q).symm
  rw [he, sampleFlux_compile]
  exact ht

#print axioms Table.ext
#print axioms sampleFlux_compile
#print axioms samples_eq_sampleFlux
#print axioms sampleFlux_congr
#print axioms eval_compile_iff
#print axioms eval_compile_samples

end NumSpec.Fan
