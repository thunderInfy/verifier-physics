namespace NumSpec.Identify

def Promise (f : Flux) : Prop :=
  Language.Quadratic f ∧ ∀ x : ℝ, eval x x f = x ^ 2 / 2

def Positive (f : Flux) : Prop :=
  ∃ c : ℝ, 0 < c ∧ MonotoneUnderCFL f c

def Agree (S : Set (ℝ × ℝ)) (f g : Flux) : Prop :=
  ∀ p q : ℝ, (p, q) ∈ S → eval p q f = eval p q g

def Distinguishes (S : Set (ℝ × ℝ)) : Prop :=
  ∀ a b : Flux, Promise a → Promise b → Agree S a b →
    ∀ p q : ℝ, eval p q a = eval p q b

/-- The promised syntax represents every consistent function on the closed cones. -/
theorem promise_of_coneQuadratic {G : ℝ → ℝ → ℝ} (hG : Fan.ConeQuadratic G)
    (hc : ∀ x : ℝ, G x x = x ^ 2 / 2) :
    ∃ f : Flux, Promise f ∧ ∀ p q : ℝ, eval p q f = G p q := by
  obtain ⟨t, ht⟩ := Fan.represent G hG
  exact ⟨Fan.compile t, ⟨Fan.compile_mem t, fun x => (ht x x).trans (hc x)⟩, ht⟩

variable {S : Set (ℝ × ℝ)} {f g : Flux}

theorem sharp_zero_of_violations
    (bad : ∀ c : ℝ, 0 < c → ∀ lam : ℝ, 0 < lam →
      ∃ u v : Triple ℝ, ordered u v ∧ inBox lam c u ∧ inBox lam c v ∧
        H f lam v < H f lam u) : Join.Sharp f 0 := by
  rw [Join.Sharp, Rat.cast_zero]
  refine ⟨fun c hc => ⟨fun mono => le_of_not_gt fun hpos => ?_, fun hle => ?_⟩, bad⟩
  · obtain ⟨u, v, ho, hu, hv, hd⟩ := bad c hpos 1 zero_lt_one
    exact (mono 1 zero_lt_one u v hu hv ho).not_gt hd
  · rw [le_antisymm hle hc]
    exact Sectors.monotone_zero f

theorem sharp_zero_of_drop (hf : Promise f) {a b z : ℝ} (hab : a < b)
    (hdrop : eval b z f < eval a z f) : Join.Sharp f 0 :=
  sharp_zero_of_violations fun c hc lam hl =>
    QueryLower.violation hf.1.resolved hab hdrop c lam hc hl

theorem not_positive_of_sharp_zero (hz : Join.Sharp f 0) : ¬ Positive f := by
  rintro ⟨c, hc, hm⟩
  have h := (hz.1 c hc.le).mp hm
  rw [Rat.cast_zero] at h
  exact hc.not_ge h

/-- A real disagreement must show up among the rational samples. -/
theorem rational_difference (hf : Promise f) (hg : Promise g)
    (hne : ¬ ∀ p q : ℝ, eval p q f = eval p q g) :
    ∃ p q : ℚ, eval p q f ≠ eval p q g := by
  by_contra! he
  apply hne
  apply (Fan.sampleFlux_eq_iff hf.1.resolved hg.1.resolved).mp
  exact congrArg Fan.samples (funext fun p => funext (he p))

/-- A difference invisible on S can perturb any promised baseline, even one
    with different answers on S from both members of the pair. -/
theorem sharp_zero_of_ambiguity (hf : Promise f) {a b : Flux}
    (ha : Promise a) (hb : Promise b) (agree : Agree S a b)
    (hne : ¬ ∀ p q : ℝ, eval p q a = eval p q b) :
    ∃ g : Flux, Promise g ∧ Agree S g f ∧ Join.Sharp g 0 := by
  obtain ⟨p, q, hpq⟩ := rational_difference ha hb hne
  let h := Flux.sub a b
  have hd (x : ℝ) : eval x x h = 0 := by
    simp only [h, eval, ha.2 x, hb.2 x, sub_self]
  have nz : eval p q h ≠ 0 := sub_ne_zero.mpr hpq
  have hq : eval q q h = 0 := by
    have he := hd q
    rw [eval_cast] at he
    exact_mod_cast he
  have ne : p ≠ q := by
    rintro rfl
    exact nz hq
  let k := (q - p - (eval p q f - eval q q f)) / eval p q h
  let g := Flux.add f (.scale k h)
  have hg : Promise g := by
    refine ⟨.add hf.1 (.scale k (.sub ha.1 hb.1)), fun x => ?_⟩
    simp only [g, eval, hd x, mul_zero, add_zero, hf.2 x]
  refine ⟨g, hg, ?_, ?_⟩
  · intro x y hxy
    simp only [g, h, eval, agree x y hxy, sub_self, mul_zero, add_zero]
  · have diff : eval p q g - eval q q g = q - p := by
      simp only [g, eval, Rat.cast_id, hq, mul_zero, add_zero, k, div_mul_cancel₀ _ nz]
      ring
    have realDiff : eval (p : ℝ) (q : ℝ) g - eval (q : ℝ) q g = (q : ℝ) - p := by
      rw [eval_cast, eval_cast]
      exact_mod_cast diff
    have ne' : (p : ℝ) ≠ q := by exact_mod_cast ne
    rcases lt_or_gt_of_ne ne' with lt | lt
    · exact sharp_zero_of_drop hg (z := q) lt (by linarith only [realDiff, lt])
    · exact sharp_zero_of_drop hg (z := q) lt (by linarith only [realDiff, lt])

/-- Certifying existence of some positive CFL forces identification on the whole class. -/
theorem positive_iff_distinguishes (hf : Promise f) (S : Set (ℝ × ℝ)) :
    (∀ g : Flux, Promise g → Agree S g f → Positive g) ↔
      Positive f ∧ Distinguishes S := by
  constructor
  · intro cert
    refine ⟨cert f hf (fun _ _ _ => rfl), ?_⟩
    intro a b ha hb hab
    by_contra hne
    obtain ⟨g, hg, he, hz⟩ := sharp_zero_of_ambiguity hf ha hb hab hne
    exact not_positive_of_sharp_zero hz (cert g hg he)
  · rintro ⟨hp, sep⟩ g hg he
    simpa only [Positive, MonotoneUnderCFL, H, sep g f hg hf he] using hp

theorem positive_iff_unique (hf : Promise f) (S : Set (ℝ × ℝ)) :
    (∀ g : Flux, Promise g → Agree S g f → Positive g) ↔
      Positive f ∧ ∀ g : Flux, Promise g → Agree S g f →
        ∀ p q : ℝ, eval p q g = eval p q f := by
  constructor
  · intro cert
    obtain ⟨hp, sep⟩ := (positive_iff_distinguishes hf S).mp cert
    exact ⟨hp, fun g hg he => sep g f hg hf he⟩
  · rintro ⟨hp, unique⟩ g hg he
    simpa only [Positive, MonotoneUnderCFL, H, unique g hg he] using hp

#print axioms promise_of_coneQuadratic
#print axioms sharp_zero_of_violations
#print axioms sharp_zero_of_drop
#print axioms not_positive_of_sharp_zero
#print axioms rational_difference
#print axioms sharp_zero_of_ambiguity
#print axioms positive_iff_distinguishes
#print axioms positive_iff_unique

end NumSpec.Identify
