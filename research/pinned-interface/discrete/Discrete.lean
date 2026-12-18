/-! Append to Interface.lean and LF.lean. One simultaneous periodic LF step. -/

noncomputable section
namespace PinnedInterface

variable {n : ℕ} [NeZero n]

/-- Indices in Fin n wrap modulo n, including when the two neighbors coincide. -/
def lfStep (lam : ℝ) (u : Fin n → ℝ) (i : Fin n) : ℝ :=
  u i - lam * (lf (u i) (u (i + 1)) lam - lf (u (i - 1)) (u i) lam)

/-- The state bound is imposed solely on the input row. -/
def LFDecay (η : ℝ → ℝ) (lam c : ℝ) : Prop :=
  ∀ (n : ℕ) [NeZero n] (u : Fin n → ℝ), (∀ i, lam * |u i| ≤ c) →
    ∑ i, η (lfStep lam u i) ≤ ∑ i, η (u i)

theorem lfStep_eq (lam : ℝ) (hl : 0 < lam) (u : Fin n → ℝ) (i : Fin n) :
    lfStep lam u i = (u (i - 1) + u (i + 1))/2 +
      lam * (u (i - 1)^2 - u (i + 1)^2)/4 := by
  unfold lfStep lf
  field_simp
  ring

/-- In the scaled state z = λu the reduced formula is independent of λ. -/
theorem lfStep_scaled (lam : ℝ) (hl : 0 < lam) (u : Fin n → ℝ) (i : Fin n) :
    let z := fun j => lam * u j
    lam * lfStep lam u i = (z (i - 1) + z (i + 1))/2 + (z (i - 1)^2 - z (i + 1)^2)/4 := by
  intro z
  rw [lfStep_eq _ hl]
  unfold z
  ring

theorem lfStep_one (lam : ℝ) (u : Fin 1 → ℝ) (i : Fin 1) :
    lfStep lam u i = u i := by
  simp [lfStep]

theorem lfStep_two (lam : ℝ) (hl : 0 < lam) (u : Fin 2 → ℝ) (i : Fin 2) :
    lfStep lam u i = u (i + 1) := by
  rw [lfStep_eq _ hl, sub_eq_add_neg i, show -(1 : Fin 2) = 1 by rfl]
  ring

theorem lfStep_sum (lam : ℝ) (u : Fin n → ℝ) :
    ∑ i, lfStep lam u i = ∑ i, u i := by
  let F := fun i => lf (u i) (u (i + 1)) lam
  have h : (∑ i, F (i - 1)) = ∑ i, F i := (Equiv.subRight (1 : Fin n)).sum_comp F
  simp only [F, sub_add_cancel] at h
  unfold lfStep
  rw [Finset.sum_sub_distrib, ← Finset.mul_sum, Finset.sum_sub_distrib, h,
    sub_self, mul_zero, sub_zero]

private theorem stepMono {lam : ℝ} (hl : 0 < lam) {u v : Fin n → ℝ}
    (hu : ∀ i, |u i| ≤ 1/lam) (hv : ∀ i, |v i| ≤ 1/lam)
    (h : ∀ i, u i ≤ v i) (i : Fin n) : lfStep lam u i ≤ lfStep lam v i := by
  have low (j) : -1 ≤ lam * u j := by
    have := mul_le_mul_of_nonneg_left (abs_le.mp (hu j)).1 hl.le
    rwa [mul_neg, mul_div_cancel₀ _ hl.ne'] at this
  have high (j) : lam * v j ≤ 1 := by
    have := mul_le_mul_of_nonneg_left (abs_le.mp (hv j)).2 hl.le
    rwa [mul_div_cancel₀ _ hl.ne'] at this
  have left (j) : 0 ≤ (v j - u j) * (2 + lam * u j + lam * v j) :=
    mul_nonneg (sub_nonneg.mpr (h j)) (by
      linarith [low j, mul_le_mul_of_nonneg_left (h j) hl.le])
  have right (j) : 0 ≤ (v j - u j) * (2 - lam * u j - lam * v j) :=
    mul_nonneg (sub_nonneg.mpr (h j)) (by
      linarith [high j, mul_le_mul_of_nonneg_left (h j) hl.le])
  rw [lfStep_eq _ hl, lfStep_eq _ hl]
  linarith only [left (i - 1), right (i + 1)]

private theorem stepConst (lam k : ℝ) (i : Fin n) :
    lfStep lam (fun _ => k) i = k := by simp [lfStep]

/-- A secant extended beyond its right endpoint lies below the graph. -/
private theorem extendSecant {η : ℝ → ℝ} (hη : ConvexOn ℝ Set.univ η)
    {x y t : ℝ} (hxy : x < y) (hyt : y ≤ t) :
    η y + (η y - η x)/(y - x) * (t - y) ≤ η t := by
  have htx : 0 < t - x := sub_pos.mpr (hxy.trans_le hyt)
  have hyx : 0 < y - x := sub_pos.mpr hxy
  have h := hη.2 (Set.mem_univ x) (Set.mem_univ t)
    (div_nonneg (sub_nonneg.mpr hyt) htx.le) (div_nonneg hyx.le htx.le)
    (by field_simp; ring)
  simp only [smul_eq_mul] at h
  rw [show (t - y)/(t - x) * x + (y - x)/(t - x) * t = y by field_simp; ring] at h
  field_simp at h ⊢
  linarith only [h]

/-- Interpolate on the knots in s and a further point y. The affine tail from y
stays below η, so the next slope correction will be nonnegative. -/
private theorem interpolate {m : ℕ} {η : ℝ → ℝ} (hη : ConvexOn ℝ Set.univ η)
    {u v : Fin m → ℝ} (hsum : ∑ i, v i = ∑ i, u i)
    (s : Finset ℝ) (hmax : ∀ k ∈ s, ∑ i, max (v i) k ≤ ∑ i, max (u i) k)
    (y : ℝ) (hy : ∀ x ∈ s, x < y) :
    ∃ (g : ℝ → ℝ) (b : ℝ), (∑ i, g (v i) ≤ ∑ i, g (u i)) ∧
      (∀ x ∈ s, g x = η x) ∧
      ∀ t, y ≤ t → g t = η y + b * (t - y) ∧ g t ≤ η t := by
  induction s using Finset.induction_on_max generalizing y with
  | empty =>
    let b := (η y - η (y - 1))/(y - (y - 1))
    refine ⟨fun t => η y + b * (t - y), b, ?_, by simp, ?_⟩
    · simp only [Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_sub_distrib, hsum,
        le_refl]
    · intro t ht
      exact ⟨rfl, extendSecant hη (by linarith : y - 1 < y) ht⟩
  | insert x s hx ih =>
    have hxy := hy x (Finset.mem_insert_self ..)
    obtain ⟨g, b, hsumg, hg, htail⟩ :=
      ih (fun k hk => hmax k (Finset.mem_insert_of_mem hk)) x hx
    let a := (η y - η x)/(y - x)
    have hsec : a * (y - x) = η y - η x :=
      div_mul_cancel₀ _ (sub_pos.mpr hxy).ne'
    have hba : b ≤ a := by
      apply le_of_mul_le_mul_right _ (sub_pos.mpr hxy)
      linarith only [hsec, (htail y hxy.le).1, (htail y hxy.le).2]
    let f := fun t => g t + (a - b) * (max t x - x)
    refine ⟨f, a, ?_, ?_, ?_⟩
    · simp only [f, Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_sub_distrib]
      exact add_le_add hsumg (mul_le_mul_of_nonneg_left
        (sub_le_sub (hmax x (Finset.mem_insert_self ..)) le_rfl) (sub_nonneg.mpr hba))
    · intro t ht
      rcases Finset.mem_insert.mp ht with rfl | ht
      · simp [f, (htail t le_rfl).1]
      · simp [f, max_eq_right (hx t ht).le, hg t ht]
    · intro t ht
      have he : f t = η y + a * (t - y) := by
        have hxt := hxy.le.trans ht
        unfold f
        rw [(htail t hxt).1, max_eq_left hxt]
        linarith only [hsec]
      exact ⟨he, he.trans_le (extendSecant hη hxy ht)⟩

/-- Sufficiency uses only convexity. The output bound follows from monotonicity. -/
theorem lfConvexDecay (η : ℝ → ℝ) (hη : ConvexOn ℝ Set.univ η)
    (lam c : ℝ) (hl : 0 < lam) (hc : c ≤ 1) : LFDecay η lam c := by
  intro m hm u hu
  let v := lfStep lam u
  let r := 1/lam
  have hr : 0 ≤ r := by unfold r; positivity
  have h : ∀ i, |u i| ≤ r := fun i =>
    (le_div_iff₀ hl).mpr ((mul_comm _ _).trans_le ((hu i).trans hc))
  have hv (i) : |v i| ≤ r := by
    apply abs_le.mpr
    constructor
    · have lo := stepMono hl (u := fun _ => -r) (fun _ => by rw [abs_neg, abs_of_nonneg hr])
        h (fun j => (abs_le.mp (h j)).1) i
      rwa [stepConst] at lo
    · have hi := stepMono hl (v := fun _ => r) h (fun _ => by rw [abs_of_nonneg hr])
        (fun j => (abs_le.mp (h j)).2) i
      rwa [stepConst] at hi
  let s := Finset.univ.image u ∪ Finset.univ.image v
  have hs (k) (hk : k ∈ s) : |k| ≤ r := by
    rcases Finset.mem_union.mp hk with hk | hk
    · obtain ⟨i, _, rfl⟩ := Finset.mem_image.mp hk
      exact h i
    · obtain ⟨i, _, rfl⟩ := Finset.mem_image.mp hk
      exact hv i
  have hmax (k) (hk : k ∈ s) : ∑ i, max (v i) k ≤ ∑ i, max (u i) k := by
    let w := fun i => max (u i) k
    have hw (i) : |w i| ≤ r := by
      unfold w
      rcases max_choice (u i) k with e | e <;> rw [e]
      · exact h i
      · exact hs k hk
    refine le_trans ?_ (lfStep_sum lam w).le
    apply Finset.sum_le_sum
    intro i _
    apply max_le (stepMono hl h hw (fun j => le_max_left _ _) i)
    have lo := stepMono hl (u := fun _ => k) (fun _ => hs k hk) hw
      (fun j => le_max_right _ _) i
    rwa [stepConst] at lo
  obtain ⟨g, _, hg, he, _⟩ := interpolate hη (lfStep_sum lam u) s hmax (r + 1)
    (fun k hk => lt_of_le_of_lt ((le_abs_self k).trans (hs k hk)) (by linarith))
  calc
    ∑ i, η (v i) = ∑ i, g (v i) := Finset.sum_congr rfl fun i hi =>
      (he _ (Finset.mem_union_right _ (Finset.mem_image_of_mem v hi))).symm
    _ ≤ ∑ i, g (u i) := hg
    _ = ∑ i, η (u i) := Finset.sum_congr rfl fun i hi =>
      he _ (Finset.mem_union_left _ (Finset.mem_image_of_mem u hi))

/-- Moving two values strictly inside a pair of endpoints at fixed sum. -/
private theorem strictPair {η : ℝ → ℝ} (hη : StrictConvexOn ℝ Set.univ η)
    {x y p q : ℝ} (hxp : x < p) (hpy : p < y) (hs : x + y = p + q) :
    η p + η q < η x + η y := by
  have hxy := hxp.trans hpy
  have hd := sub_pos.mpr hxy
  let a := (y - p)/(y - x)
  let b := (p - x)/(y - x)
  have ha : 0 < a := div_pos (sub_pos.mpr hpy) hd
  have hb : 0 < b := div_pos (sub_pos.mpr hxp) hd
  have hab : a + b = 1 := by unfold a b; field_simp; ring
  have hp : a * x + b * y = p := by unfold a b; field_simp; ring
  have hq : b * x + a * y = q := by
    linarith only [hs, hp, congrArg (fun r => r * (x + y)) hab]
  have h := hη.2 (Set.mem_univ x) (Set.mem_univ y) hxy.ne
  have h₁ := h ha hb hab
  have h₂ := h hb ha ((add_comm ..).trans hab)
  simp only [smul_eq_mul, hp, hq] at h₁ h₂
  linarith only [h₁, h₂, congrArg (fun r => r * (η x + η y)) hab]

/-- The scaled row is (c,c,1,1). -/
def lfFour (lam c : ℝ) (i : Fin 4) : ℝ :=
  if i.val < 2 then c/lam else 1/lam

theorem lfFourGrowth (η : ℝ → ℝ) (hη : StrictConvexOn ℝ Set.univ η)
    (lam c : ℝ) (hl : 0 < lam) (hc : 1 < c) :
    (∀ i, lam * |lfFour lam c i| ≤ c) ∧
    ∑ i, η (lfFour lam c i) < ∑ i, η (lfStep lam (lfFour lam c) i) := by
  have hc0 : 0 < c := by linarith
  constructor
  · intro i
    unfold lfFour
    split
    · rw [abs_of_pos (div_pos hc0 hl), mul_div_cancel₀ _ hl.ne']
    · rw [abs_of_pos (div_pos one_pos hl), mul_div_cancel₀ _ hl.ne']
      exact hc.le
  let p := 1/lam
  let q := c/lam
  let x := (p + q)/2 + lam * (p^2 - q^2)/4
  let y := (q + p)/2 + lam * (q^2 - p^2)/4
  have hxp : x < p := by
    unfold x p q
    field_simp
    nlinarith only [sq_pos_of_ne_zero (sub_pos.mpr hc).ne']
  have hpq : p < q := div_lt_div_of_pos_right hc hl
  have hs : x + y = p + q := by unfold x y; ring
  have hg := strictPair hη hxp (by linarith only [hs, hxp, hpq] : p < y) hs
  rw [Fin.sum_univ_four, Fin.sum_univ_four]
  simp only [lfStep_eq _ hl]
  change η q + η q + η p + η p < η x + η y + η y + η x
  linarith only [hg]

/-- Sharp universal one-step threshold for each fixed strictly convex entropy. -/
theorem lfDiscreteThreshold (η : ℝ → ℝ) (hη : StrictConvexOn ℝ Set.univ η)
    (lam c : ℝ) (hl : 0 < lam) : LFDecay η lam c ↔ c ≤ 1 := by
  constructor
  · intro h
    by_contra! hc
    obtain ⟨hin, hg⟩ := lfFourGrowth η hη lam c hl hc
    exact hg.not_ge (h 4 (lfFour lam c) hin)
  exact lfConvexDecay η hη.convexOn lam c hl

theorem lfQuadraticThreshold (lam c : ℝ) (hl : 0 < lam) :
    LFDecay (fun u => u^2/2) lam c ↔ c ≤ 1 := by
  refine lfDiscreteThreshold _ ?_ lam c hl
  refine ⟨convex_univ, ?_⟩
  intro x _ y _ hxy a b ha hb hab
  simp only [smul_eq_mul]
  nlinarith only [mul_pos (mul_pos ha hb) (sq_pos_of_ne_zero (sub_ne_zero.mpr hxy)),
    congrArg (fun t => t * (a * x^2 + b * y^2)) hab]

/-- Same flux, parameter and quadratic entropy, with different quantifiers. -/
theorem lfComparison (lam c : ℝ) (hl : 0 < lam) (hc : 0 ≤ c) :
    (LFDecay (fun u => u^2/2) lam c ↔ c ≤ 1) ∧
    ((∀ x y : ℝ, lam * |x| ≤ c → lam * |y| ≤ c →
      Interface (fun u => u^2/2) (fun u => u^2/2) (fun u => u^3/3) (fun u => u)
        x y (lf x y lam)) ↔ c ≤ 3) :=
  ⟨lfQuadraticThreshold lam c hl, lfThreshold lam c hl hc⟩

#print axioms lfStep_eq
#print axioms lfStep_scaled
#print axioms lfStep_one
#print axioms lfStep_two
#print axioms lfStep_sum
#print axioms lfConvexDecay
#print axioms lfFourGrowth
#print axioms lfDiscreteThreshold
#print axioms lfQuadraticThreshold
#print axioms lfComparison

end PinnedInterface
end
