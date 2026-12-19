/-! Exact Burgers order comparisons on a prescribed set of center levels. -/

namespace NumSpec.Rigidity.Grid

open Sharp

noncomputable section

def flux (W p q : ℝ) :=
  (P p ^ 2 + P (-q) ^ 2) / 2 + (W - 1) * (P p * P (-q))

def Pass (F : ℝ → ℝ → ℝ) (lam : ℝ) (S : Set ℝ) : Prop :=
  ∀ u v : Triple ℝ, inBox 1 1 u → inBox 1 1 v → ordered u v →
    u.2.1 ∈ S → v.2.1 ∈ S → update F lam u ≤ update F lam v

def Gap (h : ℝ) (S : Set ℝ) : Prop :=
  ∀ x ∈ S, |x| ≤ 1 - h ∨ |x| = 1

variable {W lam h a r x y : ℝ} {S : Set ℝ}

theorem flux_consistent (W : ℝ) : Consistent (flux W) := by
  intro z
  rcases le_total 0 z with hz | hz
  · simp [flux, P, max_eq_left hz, max_eq_right (neg_nonpos.mpr hz)]
  · simp [flux, P, max_eq_right hz, max_eq_left (neg_nonneg.mpr hz)]

private theorem outer (hW : 1 ≤ W) {p q p' q' : ℝ} (hp : p ≤ p') (hq : q' ≤ q) :
    flux W p q ≤ flux W p' q' := by
  have left : P p ≤ P p' := max_le_max hp le_rfl
  have right : P (-q) ≤ P (-q') := max_le_max (neg_le_neg hq) le_rfl
  have pos (z : ℝ) : 0 ≤ P z := le_max_right _ _
  exact add_le_add (div_le_div_of_nonneg_right
    (add_le_add (pow_le_pow_left₀ (pos _) left 2) (pow_le_pow_left₀ (pos _) right 2))
    (by norm_num)) (mul_le_mul_of_nonneg_left
      (mul_le_mul left right (pos _) (pos _)) (sub_nonneg.mpr hW))

private theorem nonneg_step (W lam a r : ℝ) (hx : 0 ≤ x) (hy : 0 ≤ y) :
    update (flux W) lam (a, y, r) - update (flux W) lam (a, x, r) =
      (y - x) * (1 - lam * ((x + y) / 2 + (W - 1) * P (-r))) := by
  simp only [update, flux, P, max_eq_left hx, max_eq_left hy,
    max_eq_right (neg_nonpos.mpr hx), max_eq_right (neg_nonpos.mpr hy)]
  ring

theorem endpoint_step (W lam : ℝ) (hh : h ≤ 1) :
    update (flux W) lam (-1, 1, -1) - update (flux W) lam (-1, 1 - h, -1) =
      h * (1 - lam * (W - h / 2)) := by
  rw [nonneg_step W lam (-1) (-1) (sub_nonneg.mpr hh) zero_le_one]
  rw [neg_neg, show P 1 = 1 from max_eq_left zero_le_one]
  ring

private theorem center_pos (hW : 1 ≤ W) (hl : 0 < lam)
    (bound : lam * (W - h / 2) ≤ 1) (hr : |r| ≤ 1)
    (hx : 0 ≤ x) (hxy : x ≤ y) (hy : y ≤ 1) (gap : |x| ≤ 1 - h ∨ |x| = 1) :
    update (flux W) lam (a, x, r) ≤ update (flux W) lam (a, y, r) := by
  rcases hxy.eq_or_lt with rfl | hlt
  · exact le_rfl
  rw [abs_of_nonneg hx] at gap
  have small : x ≤ 1 - h := gap.resolve_right (hlt.trans_le hy).ne
  have clip : P (-r) ≤ 1 := max_le (by linarith only [(abs_le.mp hr).1]) zero_le_one
  have slope : (x + y) / 2 + (W - 1) * P (-r) ≤ W - h / 2 := by
    linarith only [small, hy, mul_le_mul_of_nonneg_left clip (sub_nonneg.mpr hW)]
  rw [← sub_nonneg, nonneg_step W lam a r hx (hx.trans hxy)]
  exact mul_nonneg (sub_nonneg.mpr hxy)
    (sub_nonneg.mpr ((mul_le_mul_of_nonneg_left slope hl.le).trans bound))

private theorem reflect_step (W lam a x r : ℝ) :
    update (flux W) lam (-r, -x, -a) = -update (flux W) lam (a, x, r) := by
  simp only [update, flux, neg_neg]
  ring

private theorem center_neg (hW : 1 ≤ W) (hl : 0 < lam)
    (bound : lam * (W - h / 2) ≤ 1) (ha : |a| ≤ 1)
    (hx : -1 ≤ x) (hxy : x ≤ y) (hy : y ≤ 0) (gap : |y| ≤ 1 - h ∨ |y| = 1) :
    update (flux W) lam (a, x, r) ≤ update (flux W) lam (a, y, r) := by
  rw [← neg_le_neg_iff, ← reflect_step, ← reflect_step]
  apply center_pos hW hl bound (by rwa [abs_neg]) (neg_nonneg.mpr hy) (neg_le_neg hxy)
  · linarith only [hx]
  · rwa [abs_neg]

/-- Allow zero gap here to include the continuum estimate. -/
private theorem pass_of_gap (hW : 1 ≤ W) (hl : 0 < lam) (hh : h ≤ 1)
    (gap : Gap h S) (bound : lam * (W - h / 2) ≤ 1) : Pass (flux W) lam S := by
  rintro ⟨a, x, r⟩ ⟨b, y, u⟩ box box' ⟨hab, hxy, hru⟩ xs ys
  simp only [inBox, one_mul] at box box'
  obtain ⟨ha, hx, hr⟩ := box
  have lo := (abs_le.mp hx).1
  have hi := (abs_le.mp box'.2.1).2
  apply le_trans (b := update (flux W) lam (a, y, r))
  · rcases le_total 0 x with px | nx
    · exact center_pos hW hl bound hr px hxy hi (gap x xs)
    rcases le_total y 0 with ny | py
    · exact center_neg hW hl bound ha lo hxy ny (gap y ys)
    -- Zero is only an intermediate value and need not belong to S.
    have gz : |(0 : ℝ)| ≤ 1 - h ∨ |(0 : ℝ)| = 1 :=
      Or.inl (by rw [abs_zero]; exact sub_nonneg.mpr hh)
    exact (center_neg hW hl bound ha lo nx le_rfl gz).trans
      (center_pos hW hl bound hr le_rfl py hi gz)
  · simp only [update]
    exact sub_le_sub_left (mul_le_mul_of_nonneg_left
      (sub_le_sub (outer hW le_rfl hru) (outer hW hab le_rfl)) hl.le) y

theorem pass : 1 ≤ W → 0 < lam → 0 < h → h ≤ 1 → Gap h S →
    lam * (W - h / 2) ≤ 1 → Pass (flux W) lam S :=
  fun hW hl _ hh => pass_of_gap hW hl hh

private theorem necessary (hp : Pass (flux W) lam S) (hh : 0 < h) (hh1 : h ≤ 1)
    (hs : 1 - h ∈ S) (one : 1 ∈ S) : lam * (W - h / 2) ≤ 1 := by
  have cmp := hp (-1, 1 - h, -1) (-1, 1, -1)
    (by norm_num [inBox, abs_of_nonneg (sub_nonneg.mpr hh1)]; linarith)
    (by norm_num [inBox]) ⟨le_rfl, sub_le_self _ hh.le, le_rfl⟩ hs one
  have step := sub_nonneg.mpr cmp
  rw [endpoint_step W lam hh1] at step
  exact sub_nonneg.mp ((mul_nonneg_iff_of_pos_left hh).mp step)

theorem pass_iff (hW : 1 ≤ W) (hl : 0 < lam) (hh : 0 < h) (hh1 : h ≤ 1)
    (gap : Gap h S) (hs : 1 - h ∈ S) (one : 1 ∈ S) :
    Pass (flux W) lam S ↔ lam * (W - h / 2) ≤ 1 :=
  ⟨fun hp => necessary hp hh hh1 hs one, pass hW hl hh hh1 gap⟩

theorem continuum_iff (hW : 1 ≤ W) (hl : 0 < lam) :
    Pass (flux W) lam (Set.Icc (-1) 1) ↔ lam * W ≤ 1 := by
  constructor
  · intro hp
    by_contra! bad
    let h := min 1 ((lam * W - 1) / lam)
    have hh : 0 < h := lt_min zero_lt_one (div_pos (sub_pos.mpr bad) hl)
    have hh1 : h ≤ 1 := min_le_left _ _
    have small : lam * h ≤ lam * W - 1 := (le_div_iff₀' hl).mp (min_le_right _ _)
    have hs : 1 - h ∈ Set.Icc (-1 : ℝ) 1 := ⟨by linarith, sub_le_self _ hh.le⟩
    linarith only [bad, small, necessary hp hh hh1 hs (by norm_num)]
  · intro bound
    apply pass_of_gap hW hl zero_le_one
    · exact fun _ hx => Or.inl (by rw [sub_zero]; exact abs_le.mpr hx)
    · simpa using bound

theorem finite_gap (hs : S.Finite) (hu : ∀ x ∈ S, |x| ≤ 1) :
    ∃ h : ℝ, 0 < h ∧ h ≤ 1 ∧ Gap h S := by
  induction S, hs using Set.Finite.induction_on with
  | empty => exact ⟨1, zero_lt_one, le_rfl, by simp [Gap]⟩
  | @insert a S _ _ ih =>
    obtain ⟨h, hh, hh1, gap⟩ := ih (fun x hx => hu x (Set.mem_insert_of_mem a hx))
    rcases (hu a (Set.mem_insert a S)).eq_or_lt with ha | ha
    · refine ⟨h, hh, hh1, ?_⟩
      intro x hx
      rcases Set.mem_insert_iff.mp hx with rfl | hx
      · exact Or.inr ha
      · exact gap x hx
    · let k := min h (1 - |a|)
      have kh : k ≤ h := min_le_left _ _
      refine ⟨k, lt_min hh (sub_pos.mpr ha), kh.trans hh1, ?_⟩
      intro x hx
      rcases Set.mem_insert_iff.mp hx with rfl | hx
      · exact Or.inl (by linarith only [show k ≤ 1 - |x| from min_le_right _ _])
      · exact (gap x hx).imp_left (fun b => b.trans (sub_le_sub_left kh 1))

theorem threshold_iff (hh : 0 < h) (hh1 : h ≤ 1) (gap : Gap h S)
    (hs : 1 - h ∈ S) (one : 1 ∈ S) :
    Pass (flux (17 / 8)) (1 / 2) S ↔ 1 / 4 ≤ h := by
  rw [pass_iff (by norm_num) (by norm_num) hh hh1 gap hs one]
  constructor <;> intro hbound <;> linarith only [hbound]

theorem quarter_pass : Pass (flux (17 / 8)) (1 / 2)
    {-1, -3 / 4, -1 / 2, -1 / 4, 0, 1 / 4, 1 / 2, 3 / 4, 1} := by
  apply pass (h := 1 / 4) (by norm_num) (by norm_num) (by norm_num) (by norm_num) _ (by norm_num)
  intro x hx
  simp only [Set.mem_insert_iff, Set.mem_singleton_iff] at hx
  rcases hx with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> norm_num

theorem eighth_drop :
    update (flux (17 / 8)) (1 / 2) (-1, 1, -1) -
      update (flux (17 / 8)) (1 / 2) (-1, 7 / 8, -1) = -(1 / 256) := by
  norm_num [update, flux, P]

end

end NumSpec.Rigidity.Grid
