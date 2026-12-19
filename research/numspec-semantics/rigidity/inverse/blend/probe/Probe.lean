/-! One exact observation of a promised member of the real blend family. -/

namespace NumSpec.Rigidity.Blend.Probe

noncomputable def S (α : ℝ) := F α 1 (-1/2)

theorem S_eq (α : ℝ) : S α = 17/16 - α/8 := by
  have h := (mixed (p := 1) (q := 1/2) (by norm_num) (by norm_num)).1
  rw [S, neg_div, F, sub_eq_iff_eq_add.mp h]
  norm_num [L, Paper.localFlux, Paper.rusanov, eval, min_def, max_def]
  ring

theorem inverse (α : ℝ) : α = 17/2 - 8 * S α := by
  rw [S_eq]
  ring

private theorem mixed_bound {p q : ℝ} (hp : 0 ≤ p) (hq : 0 ≤ q)
    (hp' : p ≤ 1) (hq' : q ≤ 1) :
    |G p (-q) - L p (-q)| ≤ 1/8 ∧ |G (-p) q - L (-p) q| ≤ 1/8 := by
  obtain ⟨h₁, h₂⟩ := mixed hp hq
  rw [h₁, h₂, neg_div, abs_neg, and_self]
  have hm := le_min hp hq
  have hM := max_le hp' hq'
  have hle : min p q ≤ max p q := min_le_max
  rw [abs_of_nonneg (div_nonneg (mul_nonneg hm (sub_nonneg.mpr hle))
    (show (0 : ℝ) ≤ 2 by norm_num))]
  nlinarith only [mul_le_mul_of_nonneg_left hM hm, sq_nonneg (min p q - 1/2)]

private theorem gap_bound {p q : ℝ} (hp : |p| ≤ 1) (hq : |q| ≤ 1) :
    |G p q - L p q| ≤ 1/8 := by
  by_cases h : 0 ≤ p * q
  · rw [same_sign h, sub_self, abs_zero]
    norm_num
  obtain ⟨pl, pu⟩ := abs_le.mp hp
  obtain ⟨ql, qu⟩ := abs_le.mp hq
  rcases le_total 0 p with a | a
  · have b : q ≤ 0 := le_of_not_gt fun b => h (mul_nonneg a b.le)
    simpa only [neg_neg] using (mixed_bound a (neg_nonneg.mpr b) pu (neg_le.mpr ql)).1
  · have b : 0 ≤ q := le_of_not_gt fun b => h (mul_nonneg_of_nonpos_of_nonpos a b.le)
    simpa only [neg_neg] using (mixed_bound (neg_nonneg.mpr a) b (neg_le.mpr pl) qu).2

theorem separation_le (α β : ℝ) {p q : ℝ} (hp : |p| ≤ 1) (hq : |q| ≤ 1) :
    |F α p q - F β p q| ≤ |α - β| / 8 := by
  rw [show F α p q - F β p q = (α - β) * (G p q - L p q) by unfold F; ring, abs_mul]
  simpa only [mul_one_div] using mul_le_mul_of_nonneg_left (gap_bound hp hq) (abs_nonneg (α - β))

theorem separation_eq (α β : ℝ) : |S α - S β| = |α - β| / 8 := by
  rw [show S α - S β = -((α - β) / 8) by rw [S_eq, S_eq]; ring, abs_neg, abs_div]
  norm_num

theorem maximal (α β : ℝ) {p q : ℝ} (hp : |p| ≤ 1) (hq : |q| ≤ 1) :
    |F α p q - F β p q| ≤ |S α - S β| := by
  rw [separation_eq]
  exact separation_le α β hp hq

theorem radius_stability {α β : ℝ} (ha : 0 ≤ α ∧ α ≤ 1) (hb : 0 ≤ β ∧ β ≤ 1) :
    |radius α - radius β| = 8 * radius α * radius β * |S α - S β| ∧
    |radius α - radius β| ≤ 2 * |S α - S β| := by
  have bounds {x : ℝ} (h : 0 ≤ x ∧ x ≤ 1) :
      0 ≤ radius x ∧ radius x ≤ 1/2 ∧ radius x * (3 - x) = 1 := by
    rw [radius, if_pos h]
    have hx : 0 < 3 - x := by linarith [h.2]
    exact ⟨(one_div_pos.mpr hx).le, (div_le_iff₀ hx).mpr (by linarith [h.2]),
      div_mul_cancel₀ _ hx.ne'⟩
  obtain ⟨ap, au, ae⟩ := bounds ha
  obtain ⟨bp, bu, be⟩ := bounds hb
  have diff : radius α - radius β = radius α * radius β * (α - β) := by
    calc
      _ = radius α * (radius β * (3 - β)) - radius β * (radius α * (3 - α)) := by
        rw [ae, be, mul_one, mul_one]
      _ = _ := by ring
  have eq : |radius α - radius β| = 8 * radius α * radius β * |S α - S β| := by
    rw [diff, abs_mul, abs_of_nonneg (mul_nonneg ap bp), separation_eq]
    ring
  refine ⟨eq, eq.trans_le (mul_le_mul_of_nonneg_right ?_ (abs_nonneg _))⟩
  linarith only [mul_le_mul au bu bp (by norm_num)]

/-- Each positive Lipschitz constant fails at both ends of the interval. -/
theorem endpoint_jumps (K : ℝ) (hk : 0 < K) :
    ∃ t : ℝ, 0 < t ∧
      K * |S (-t) - S 0| < |radius (-t) - radius 0| ∧
      K * |S (1 + t) - S 1| < |radius (1 + t) - radius 1| := by
  let t := 1 / K
  have ht : 0 < t := one_div_pos.mpr hk
  have kt : K * t = 1 := mul_div_cancel₀ _ hk.ne'
  have hl : radius (-t) = 0 := by rw [radius, if_neg (fun h => (neg_neg_of_pos ht).not_ge h.1)]
  have hr : radius (1 + t) = 0 := by
    rw [radius, if_neg (fun h => (lt_add_of_pos_right 1 ht).not_ge h.2)]
  refine ⟨t, ht, ?_⟩
  rw [separation_eq, separation_eq, sub_zero, abs_neg, add_sub_cancel_left, abs_of_pos ht,
    ← mul_div_assoc, kt, hl, hr]
  norm_num [radius]

def parameter (y : ℚ) := 17/2 - 8 * y

def flux (y : ℚ) : Flux :=
  .add (.scale (1 - parameter y) Paper.localFlux)
    (.scale (parameter y) (Inverse.candidate (3/4) (3/4) (-1/2)))

def recover (y : ℚ) : Option (Flux × Rays.Certificate) :=
  let f := flux y
  match Discover.burgers f with
  | .accepted d => some (f, d)
  | _ => none

private theorem quadratic (y : ℚ) : Language.Quadratic (flux y) := by
  have local_mem : Language.Quadratic Paper.localFlux :=
    .sub (.scale (1/4) (.add (.square (.atom .L)) (.square (.atom .R))))
      (.scale (1/2) (.mul (.atom (.max (.abs .L) (.abs .R))) (.sub (.atom .R) (.atom .L))))
  exact .add (.scale _ local_mem) (.scale _ (Inverse.compile_quadratic _ _ _ _))

theorem eval_flux (y : ℚ) (p q : ℝ) : eval p q (flux y) = F (parameter y) p q := by
  simp only [flux, eval, Rat.cast_sub, Rat.cast_one, F, L, G]

/-- Under the family promise the reconstructed flux agrees at every real input. -/
theorem identify {α : ℝ} {y : ℚ} (h : S α = y) (p q : ℝ) :
    eval p q (flux y) = F α p q := by
  have ha : α = (parameter y : ℝ) := by simpa [parameter, h] using inverse α
  rw [eval_flux, ha]

private theorem sample (y : ℚ) : eval (1 : ℚ) (-1/2) (flux y) = y := by
  apply Rat.cast_injective (α := ℝ)
  rw [← eval_cast, eval_flux]
  push_cast
  change S (parameter y) = (y : ℝ)
  rw [S_eq]
  simp only [parameter]
  push_cast
  ring

private theorem radius_cast (y : ℚ) :
    radius (parameter y) =
      ((if 15/16 ≤ y ∧ y ≤ 17/16 then 1/(8*y - 11/2) else 0 : ℚ) : ℝ) := by
  have iff : (0 ≤ (parameter y : ℝ) ∧ (parameter y : ℝ) ≤ 1) ↔
      15/16 ≤ y ∧ y ≤ 17/16 := by
    norm_cast
    unfold parameter
    constructor <;> rintro ⟨h, k⟩ <;> constructor <;> linarith
  by_cases h : 15/16 ≤ y ∧ y ≤ 17/16
  · rw [radius, if_pos (iff.mpr h), if_pos h]
    unfold parameter
    push_cast
    ring
  · rw [radius, if_neg (mt iff.mp h), if_neg h, Rat.cast_zero]

/-- The certificate checks the reconstructed expression for every observation,
including extrapolations. Identifying an unknown flux requires family membership. -/
theorem recover_complete (y : ℚ) :
    ∃ d, recover y = some (flux y, d) ∧ Discover.burgers (flux y) = .accepted d ∧
      Center.certify (flux y) d = true ∧
      (∀ p q : ℝ, eval p q (flux y) = F (parameter y) p q) ∧
      eval (1 : ℚ) (-1/2) (flux y) = y ∧
      d.radius = if 15/16 ≤ y ∧ y ≤ 17/16 then 1/(8*y - 11/2) else 0 := by
  have hf : (fun p q : ℝ => eval p q (flux y)) = F (parameter y) :=
    funext fun p => funext (eval_flux y p)
  have hc : Consistent (fun p q : ℝ => eval p q (flux y)) := hf.symm ▸ consistent _
  obtain ⟨d, he, _, hs⟩ := Discover.of_quadratic (quadratic y) hc
  have accept := Discover.accepted_iff.mpr ⟨he, hc⟩
  refine ⟨d, by simp [recover, accept], accept, hs.certified, eval_flux y, sample y, ?_⟩
  have compare (c : ℝ) (hn : 0 ≤ c) : c ≤ (d.radius : ℝ) ↔ c ≤ radius (parameter y) := by
    rw [← hs.sharp.1 c hn, ← underCFL_eval_iff, hf, underCFL_iff _ hn]
  have hr : 0 ≤ radius (parameter y) := by
    unfold radius
    split
    next h => exact (one_div_pos.mpr (by linarith [h.2])).le
    next => exact le_rfl
  apply Rat.cast_injective (α := ℝ)
  rw [← radius_cast]
  exact le_antisymm ((compare d.radius (by exact_mod_cast hs.nonneg)).mp le_rfl)
    ((compare _ hr).mpr le_rfl)

private def exampleResult (y : ℚ) : Option (ℚ × ℚ × ℚ × Bool) := do
  let (f, d) ← recover y
  return (parameter y, eval 1 (-1/2) f, d.radius, Center.certify f d)

#guard exampleResult (31/32) == some (3/4, 31/32, 4/9, true)
#guard exampleResult (15/16) == some (1, 15/16, 1/2, true)
#guard exampleResult (17/16) == some (0, 17/16, 1/3, true)
#guard exampleResult (7/8) == some (3/2, 7/8, 0, true)

end NumSpec.Rigidity.Blend.Probe
