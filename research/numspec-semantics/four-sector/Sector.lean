/-! Sharp Burgers CFL radius with one homogeneous quadratic on the closed shock quadrant. -/

namespace NumSpec.Rigidity.Sector

open Sharp Joint

noncomputable section

def A (a : ℝ) := (1 + a) / 2
def B (b : ℝ) := (1 + b) / 2
def C (z : ℝ) := -z / 2
def h (a b k : ℝ) := k - A a - B b
def d (a b : ℝ) := |A a - B b|
def S (a b z k : ℝ) := 1 + Four.D a b z + h a b k

def Quadratic (F : ℝ → ℝ → ℝ) : Prop :=
  ∃ α β γ : ℝ, ∀ p r : ℝ, 0 ≤ p → 0 ≤ r →
    F p (-r) = α * p ^ 2 + β * r ^ 2 + γ * p * r

def Matches (a b z k c : ℝ) : Prop :=
  ∃ F, Consistent F ∧ UnderCFL F c ∧ Values F 1 a b z ∧ F 1 (-1) = k ∧ Quadratic F

variable {a b z k c : ℝ} {F : ℝ → ℝ → ℝ}

theorem S_eq (a b z k : ℝ) :
    S a b z k = max (max (2 * A a) (2 * B b)) (A a + B b - C z) + h a b k := by
  unfold S Four.D A B C
  rw [← max_add_add_left, ← max_add_add_left]
  congr 2
  · congr 1 <;> ring
  · ring

theorem coefficients (hv : Values F 1 a b z) (hk : F 1 (-1) = k) (hq : Quadratic F) :
    ∀ p r : ℝ, 0 ≤ p → 0 ≤ r →
      F p (-r) = A a * p ^ 2 + B b * r ^ 2 + h a b k * p * r := by
  obtain ⟨α, β, γ, q⟩ := hq
  have left := q 1 0 zero_le_one le_rfl
  rw [neg_zero] at left
  have ha : α = A a := by unfold A; linarith only [left, hv.1]
  have hb : β = B b := by unfold B; linarith only [q 0 1 le_rfl zero_le_one, hv.2.1]
  have hg : γ = h a b k := by
    unfold h
    linarith only [q 1 1 zero_le_one zero_le_one, ha, hb, hk]
  rwa [← ha, ← hb, ← hg]

/-- A bound by every positive small multiple of u forces x ≤ 0. -/
private theorem small {u x : ℝ} (hu : 0 < u)
    (bound : ∀ e : ℝ, 0 < e → e ≤ 1 → x ≤ u * e) : x ≤ 0 := by
  by_contra! hx
  have pos := div_pos hx (show 0 < 2 * u by linarith)
  have cmp := (le_div_iff₀' (show 0 < 2 * u by linarith)).mp
    (min_le_right 1 (x / (2 * u)))
  linarith only [hx, cmp, bound _ (lt_min zero_lt_one pos) (min_le_left _ _)]

/-- Outer order at 0 and the center comparison ending at 1 test opposite ends
of the same quadratic slice. -/
private theorem slice {u v w : ℝ} (hc : 0 < c) (ho : UnderCFL F c) (hu : 0 < u)
    (q : ∀ p : ℝ, 0 ≤ p → F p (-1) = u * p ^ 2 + v + w * p) :
    0 ≤ w ∧ 2 * u + w ≤ 1 / c := by
  constructor
  · apply neg_nonpos.mp
    apply small hu
    intro e he _
    have cmp : F 0 (-1) ≤ F e (-1) := ho.left_mono hc (-1) he.le
    rw [q 0 le_rfl, q e he.le] at cmp
    apply le_of_mul_le_mul_right _ he
    linarith only [cmp]
  · apply sub_nonpos.mp
    apply small hu
    intro e he he1
    have hx := sub_nonneg.mpr he1
    have hxy : 1 - e ≤ 1 := sub_le_self _ he.le
    have step := (le_div_iff₀' hc).mpr (ho.center hc zero_lt_one
      (show |(0 : ℝ)| ≤ 1 by norm_num) (show |(-1 : ℝ)| ≤ 1 by norm_num)
      (show |1 - e| ≤ 1 by rwa [abs_of_nonneg hx]) (by rw [abs_one] : |(1 : ℝ)| ≤ 1) hxy)
    rw [q 1 zero_le_one, q _ hx, one_mul, ← one_mul (1 - (1 - e)), ← div_mul_eq_mul_div]
      at step
    apply le_of_mul_le_mul_right _ he
    linarith only [step, ho.right_anti hc 0 hxy]

private theorem necessary (hc : 0 < c) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (hm : Matches a b z k c) : 0 ≤ h a b k ∧ S a b z k ≤ 1 / c := by
  obtain ⟨F, _, ho, hv, hk, hq⟩ := hm
  have q := coefficients hv hk hq
  obtain ⟨hh, left⟩ := slice (v := B b) (w := h a b k) hc ho
    (show 0 < A a by unfold A; linarith) (fun p hp => by rw [q p 1 hp zero_le_one]; ring)
  have right := (slice (v := A a) (w := h a b k) hc ho.reflect
    (show 0 < B b by unfold B; linarith) (fun p hp => by
      rw [reflect, neg_neg, q 1 p zero_le_one hp]
      ring)).2
  have mixed := Fourth.upper_bound hc zero_le_one ho hv
  rw [S_eq, ← le_sub_iff_add_le]
  refine ⟨hh, max_le (max_le (by linarith only [left]) (by linarith only [right])) ?_⟩
  unfold h C
  linarith only [mixed, hk]

theorem radius_pos (ha : 0 ≤ a) (hh : 0 ≤ h a b k) : 0 < 1 / S a b z k :=
  one_div_pos.mpr (add_pos_of_pos_of_nonneg
    (one_div_pos.mp (Fourth.radius_pos (b := b) (z := z) ha)) hh)

/-- The product vanishes on the diagonal and at all three original observations. -/
theorem simultaneous (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) (hh : 0 ≤ h a b k) :
    ∃ F, Consistent F ∧ UnderCFL F (1 / S a b z k) ∧ Quadratic F ∧
      ∀ t : ℝ, 0 < t → Values F t a b z ∧ F t (-t) = k * t ^ 2 := by
  let f := flux (Four.D a b z) a b z
  have hc : 0 < Fourth.radius a b z := Fourth.radius_pos ha
  have base : UnderCFL f (Fourth.radius a b z) := by
    have feasible := (Joint.exists_iff hc zero_lt_one).mp
      (Joint.radius_isGreatest zero_lt_one ha hb hz).1
    have order := flux_underCFL hc feasible
    rw [show 1 / Fourth.radius a b z - 1 = Four.D a b z by
      rw [Fourth.radius, one_div_one_div, add_comm, add_sub_cancel_right]; rfl] at order
    exact order
  have inv : 1 / (1 / S a b z k) = 1 / Fourth.radius a b z + h a b k := by
    rw [one_div_one_div, Fourth.radius, one_div_one_div]
    rfl
  have q (p r : ℝ) (hp : 0 ≤ p) (hr : 0 ≤ r) :
      Four.addProduct f (h a b k) p (-r) =
        A a * p ^ 2 + B b * r ^ 2 + h a b k * p * r := by
    unfold Four.addProduct f
    rw [Fourth.shock hp (neg_nonpos.mpr hr), neg_neg]
    simp only [Fourth.U, P, max_eq_left hp, max_eq_left hr, A, B]
    ring
  refine ⟨_, ?_, Four.addProduct_underCFL hc (radius_pos ha hh) hh inv base,
    ⟨_, _, _, q⟩, ?_⟩
  · intro x
    rw [Four.unchanged (le_total x 0)]
    exact flux_consistent _ _ _ _ x
  · intro t ht
    constructor
    · unfold Values
      rw [Four.unchanged (.inr le_rfl), Four.unchanged (.inl le_rfl), Four.unchanged (.inr ht.le)]
      exact flux_values _ _ _ _ ht.le
    · rw [q t t ht.le ht.le]
      unfold h
      ring

private theorem le_radius (hc : 0 < c) (ha : 0 ≤ a) (hh : 0 ≤ h a b k)
    (hs : S a b z k ≤ 1 / c) : c ≤ 1 / S a b z k :=
  (le_div_iff₀' (one_div_pos.mp (radius_pos (z := z) ha hh))).mpr ((le_div_iff₀ hc).mp hs)

theorem exists_iff (hc : 0 < c) (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) :
    Matches a b z k c ↔ 0 ≤ h a b k ∧ S a b z k ≤ 1 / c := by
  refine ⟨necessary hc ha hb, ?_⟩
  rintro ⟨hh, hs⟩
  obtain ⟨F, hf, ho, hq, values⟩ := simultaneous ha hb hz hh
  obtain ⟨hv, hk⟩ := values 1 zero_lt_one
  exact ⟨F, hf, Four.restrict ho (le_radius hc ha hh hs), hv, by simpa using hk, hq⟩

theorem radius_isGreatest (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) (hh : 0 ≤ h a b k) :
    IsGreatest {c : ℝ | Matches a b z k c} (1 / S a b z k) := by
  have hp := radius_pos (z := z) ha hh
  refine ⟨(exists_iff hp ha hb hz).mpr ⟨hh, by rw [one_div_one_div]⟩, ?_⟩
  intro c hm
  rcases le_or_gt c 0 with hn | hc
  · exact hn.trans hp.le
  exact le_radius hc ha hh (necessary hc ha hb hm).2

theorem positive_iff (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) :
    (∃ c : ℝ, 0 < c ∧ Matches a b z k c) ↔ 0 ≤ h a b k := by
  constructor
  · rintro ⟨c, hc, hm⟩
    exact (necessary hc ha hb hm).1
  · intro hh
    exact ⟨_, radius_pos ha hh, (radius_isGreatest ha hb hz hh).1⟩

theorem unrestricted_isGreatest (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) (hh : 0 ≤ h a b k) :
    IsGreatest {c : ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧ Values F 1 a b z ∧
      F 1 (-1) = k} (1 / Four.M a b z k) := by
  unfold h A B at hh
  have hl : Four.L a b ≤ k := max_le (by linarith) (by linarith)
  simpa only [one_pow, mul_one] using Four.radius_isGreatest zero_lt_one ha hb hz hl

private theorem axis (a b : ℝ) : max (2 * A a) (2 * B b) = A a + B b + d a b := by
  unfold d
  rcases le_total (B b) (A a) with hle | hle
  · rw [max_eq_left (by linarith), abs_of_nonneg (sub_nonneg.mpr hle)]
    ring
  · rw [max_eq_right (by linarith), abs_of_nonpos (sub_nonpos.mpr hle)]
    ring

private theorem half_slack (a b z : ℝ) : Fourth.slack a b z / 2 = max 0 (d a b + C z) := by
  have hs := S_eq a b z 0
  rw [axis, S, add_right_cancel_iff] at hs
  change (2 * Four.D a b z - (a + b + z)) / 2 = _
  rcases le_total (d a b + C z) 0 with hw | hw
  · rw [max_eq_left hw]
    rw [max_eq_right (by linarith only [hw])] at hs
    unfold A B C at hs
    linarith only [hs]
  · rw [max_eq_right hw]
    rw [max_eq_left (by linarith only [hw])] at hs
    unfold A B at hs
    unfold C
    linarith only [hs]

/-- Difference of the two reciprocal optima whenever both classes admit a match. -/
theorem gap (a b z k : ℝ) :
    S a b z k - Four.M a b z k = min (h a b k) (min (max 0 (d a b + C z)) (1/2)) := by
  have sub_max (x y w : ℝ) : x - max y w = min (x - y) (x - w) := by
    rcases le_total y w with hle | hle
    · rw [max_eq_right hle, min_eq_right (by linarith)]
    · rw [max_eq_left hle, min_eq_left (by linarith)]
  rw [Four.M, sub_max, S, add_sub_cancel_left, ← half_slack]
  have endpoint := Four.endpoint a b z
  unfold h A B
  rcases le_total 1 (Fourth.slack a b z) with hw | hw
  · rw [min_eq_left hw] at endpoint
    rw [min_eq_right (show 1 / 2 ≤ Fourth.slack a b z / 2 by linarith)]
    congr 1
    linarith only [endpoint]
  · rw [min_eq_right hw] at endpoint
    rw [min_eq_left (show Fourth.slack a b z / 2 ≤ 1 / 2 by linarith)]
    congr 1
    linarith only [endpoint]

theorem ratio (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) (hh : 0 ≤ h a b k) :
    4 / 5 ≤ (1 / S a b z k) / (1 / Four.M a b z k) := by
  let g := S a b z k - Four.M a b z k
  have hg : g ≤ min (h a b k) (min (max 0 (d a b + C z)) (1/2)) := (gap a b z k).le
  obtain ⟨gh, rest⟩ := le_min_iff.mp hg
  obtain ⟨gd', half⟩ := le_min_iff.mp rest
  have gd : g ≤ d a b := gd'.trans (max_le (abs_nonneg _) (by unfold C; linarith))
  have low : 1 + d a b ≤ A a + B b := by
    unfold d A B
    rw [add_comm, ← le_sub_iff_add_le, abs_le]
    constructor <;> linarith
  have axisBound : A a + B b + d a b + h a b k ≤ S a b z k := by
    rw [S_eq, axis]
    exact add_le_add_left (le_max_left _ _) _
  have cost : 1 + 3 * g ≤ S a b z k := by linarith only [low, gd, gh, axisBound]
  have hp : 0 < S a b z k := one_div_pos.mp (radius_pos ha hh)
  rw [div_eq_mul_inv (1 / S a b z k) (1 / Four.M a b z k), one_div (Four.M a b z k),
    inv_inv, div_mul_eq_mul_div, one_mul]
  apply (div_le_div_iff₀ (by norm_num : (0 : ℝ) < 5) hp).mpr
  unfold g at cost half
  linarith only [cost, half]

theorem ratio_sharp :
    S 1 0 0 2 = 5/2 ∧ Four.M 1 0 0 2 = 2 ∧
      (1 / S 1 0 0 2) / (1 / Four.M 1 0 0 2) = 4/5 ∧
      IsGreatest {c : ℝ | Matches 1 0 0 2 c} (2/5) ∧
      IsGreatest {c : ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧ Values F 1 1 0 0 ∧
        F 1 (-1) = 2} (1/2) := by
  have hh : 0 ≤ h 1 0 2 := by norm_num [h, A, B]
  have hs := radius_isGreatest zero_le_one le_rfl (le_refl 0) hh
  have hm := unrestricted_isGreatest zero_le_one le_rfl (le_refl 0) hh
  norm_num [S, h, A, B, Four.M, Four.D, Four.m, max_def] at hs hm ⊢
  exact ⟨hs, hm⟩

theorem separation :
    IsGreatest {c : ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧ Values F 1 (1/2) (1/2) 1 ∧
      F 1 (-1) = 3/4} (1/2) ∧
    ¬ ∃ c : ℝ, 0 < c ∧ Matches (1/2) (1/2) 1 (3/4) c := by
  have half : (0 : ℝ) ≤ 1/2 := by norm_num
  have hm := Four.radius_isGreatest (k := 3/4) zero_lt_one half half zero_le_one
    (by norm_num [Four.L])
  norm_num [Four.M, Four.D, Four.m, max_def] at hm
  refine ⟨hm, ?_⟩
  rw [positive_iff half half zero_le_one]
  norm_num [h, A, B]

end

end NumSpec.Rigidity.Sector
