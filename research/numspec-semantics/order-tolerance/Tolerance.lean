/-! Sharp normalized order loss in the proposed half-CFL box. -/

namespace NumSpec.Pipeline

open Rigidity
open Text.Optimal (meaning)

variable {W lam : ℝ}

private theorem nonneg_drop {a x y r : ℝ} (hw : 1 ≤ W) (hr : |r| ≤ 1)
    (hx : 0 ≤ x) (hxy : x ≤ y) (hy : y ≤ 1) :
    update (Grid.flux W) (1/2) (a, x, r) - update (Grid.flux W) (1/2) (a, y, r) ≤
      (W-2)^2 / 4 := by
  have clip : Sharp.P (-r) ≤ 1 := max_le (by linarith only [(abs_le.mp hr).1]) zero_le_one
  have slope : (x + y) / 2 + (W - 1) * Sharp.P (-r) ≤ W - (y - x) / 2 := by
    linarith only [hy, mul_le_mul_of_nonneg_left clip (sub_nonneg.mpr hw)]
  rw [← neg_sub, Grid.nonneg_step W (1/2) a r hx (hx.trans hxy)]
  -- For b = y - x the drop is at most b * (2 * (W - 2) - b) / 4.
  linarith only [mul_le_mul_of_nonneg_left slope (sub_nonneg.mpr hxy),
    sq_nonneg (y - x - (W - 2))]

private theorem unit_drop (hw : 1 ≤ W) (hb : W < 5/2) (u v : Triple ℝ)
    (hu : inBox 1 1 u) (hv : inBox 1 1 v) (ho : ordered u v) :
    update (Grid.flux W) (1/2) u - update (Grid.flux W) (1/2) v ≤ (W-2)^2 / 4 := by
  rcases u with ⟨a, x, r⟩
  rcases v with ⟨b, y, s⟩
  obtain ⟨hab, hxy, hrs⟩ := ho
  simp only [inBox, one_mul] at hu hv
  obtain ⟨ha, hx, hr⟩ := hu
  have lo := (abs_le.mp hx).1
  have hi := (abs_le.mp hv.2.1).2
  have hl : (0 : ℝ) < 1/2 := by norm_num
  have outer : update (Grid.flux W) (1/2) (a, y, r) ≤ update (Grid.flux W) (1/2) (b, y, s) := by
    simp only [update]
    exact sub_le_sub_left (mul_le_mul_of_nonneg_left
      (sub_le_sub (Grid.outer hw le_rfl hrs) (Grid.outer hw hab le_rfl)) hl.le) y
  apply (sub_le_sub_left outer _).trans
  rcases le_total 0 x with px | nx
  · exact nonneg_drop hw hr px hxy hi
  rcases le_total y 0 with ny | py
  · have step := nonneg_drop (a := -r) (r := -a) hw (by rwa [abs_neg])
      (neg_nonneg.mpr ny) (neg_le_neg hxy) (by linarith only [lo])
    rwa [Grid.reflect_step, Grid.reflect_step, neg_sub_neg] at step
  -- Crossing zero gives two nondecreasing steps, both with gap one at zero.
  have bound : (1/2 : ℝ) * (W - 1/2) ≤ 1 := by linarith only [hb]
  have gap : |(0 : ℝ)| ≤ 1 - 1 ∨ |(0 : ℝ)| = 1 := Or.inl (by norm_num)
  have cmp := (Grid.center_neg (r := r) hw hl bound ha lo nx le_rfl gap).trans
    (Grid.center_pos hw hl bound hr le_rfl py hi gap)
  exact (sub_nonpos.mpr cmp).trans (by positivity)

/-- The largest signed drop after normalization is attained at every positive ratio. -/
theorem order_max_drop (hw : 2 < W) (hb : W < 5/2) (hl : 0 < lam) :
    IsGreatest {z : ℝ | ∃ u v : Triple ℝ, inBox lam (1/2) u ∧ inBox lam (1/2) v ∧
      ordered u v ∧ z = 2*lam*(update (Grid.flux W) lam u - update (Grid.flux W) lam v)}
      ((W-2)^2 / 4) := by
  have ha : 0 < 2*lam := by positivity
  constructor
  · obtain ⟨u, v, hu, hv, ho, diff, _⟩ := order_drop hw hb hl
    refine ⟨u, v, hu, hv, ho, ?_⟩
    symm
    rw [← neg_sub, diff, neg_neg, ← div_div, mul_div_cancel₀ _ ha.ne']
  · rintro _ ⟨u, v, hu, hv, ho, rfl⟩
    rw [mul_sub, ← order_scale W hl u, ← order_scale W hl v]
    exact unit_drop (by linarith only [hw]) hb _ _ ((unit_box hl u).mpr hu)
      ((unit_box hl v).mpr hv) ⟨mul_le_mul_of_nonneg_left ho.1 ha.le,
        mul_le_mul_of_nonneg_left ho.2.1 ha.le, mul_le_mul_of_nonneg_left ho.2.2 ha.le⟩

/-- A checked file meets a uniform normalized tolerance exactly at or above its maximum. -/
theorem order_tolerance_iff {t : Text.Tree .expr} {d : Rays.Certificate}
    (file : OrderFile W t d) (hl : 0 < lam) (τ : ℝ) :
    (∀ u v : Triple ℝ, inBox lam (1/2) u → inBox lam (1/2) v → ordered u v →
      2*lam*(update (meaning t) lam u - update (meaning t) lam v) ≤ τ) ↔
    (W-2)^2 / 4 ≤ τ := by
  rw [file.flux]
  obtain ⟨⟨u, v, hu, hv, ho, eq⟩, upper⟩ := order_max_drop file.lower file.upper hl
  constructor
  · intro pass
    exact eq.trans_le (pass u v hu hv ho)
  · intro bound x y hx hy hxy
    exact le_trans (upper ⟨x, y, hx, hy, hxy, rfl⟩) bound

/-- One checked file passes the prescribed exact comparisons and stays strictly
below the given positive tolerance on the whole box, at every positive ratio. -/
theorem finite_order_tolerance {S : Set ℝ} (hs : S.Finite) (hu : ∀ x ∈ S, |x| ≤ 1)
    {ε : ℝ} (he : 0 < ε) :
    ∃ (W : ℝ) (t : Text.Tree .expr) (d : Rays.Certificate), OrderFile W t d ∧
      (∀ lam : ℝ, 0 < lam → ∀ u v : Triple ℝ,
        inBox lam (1/2) u → inBox lam (1/2) v → ordered u v →
        2*lam*u.2.1 ∈ S → 2*lam*v.2.1 ∈ S →
        update (meaning t) lam u ≤ update (meaning t) lam v) ∧
      (W-2)^2 / 4 < ε ∧
      ∀ lam : ℝ, 0 < lam → ∀ u v : Triple ℝ,
        inBox lam (1/2) u → inBox lam (1/2) v → ordered u v →
        2*lam*(update (meaning t) lam u - update (meaning t) lam v) < ε := by
  let h := min 1 ε
  have hh : 0 < h := lt_min zero_lt_one he
  have hh1 : h ≤ 1 := min_le_left _ _
  let T := insert (1 - h) (insert 1 S)
  have valid : ∀ x ∈ T, |x| ≤ 1 := by
    intro x hx
    rcases Set.mem_insert_iff.mp hx with rfl | hx
    · rw [abs_of_nonneg (sub_nonneg.mpr hh1)]
      exact sub_le_self _ hh.le
    rcases Set.mem_insert_iff.mp hx with rfl | hx
    · exact abs_one.le
    exact hu x hx
  obtain ⟨W, t, d, file, pass⟩ := finite_order ((hs.insert 1).insert (1-h)) valid
  have cmp : Grid.Pass (Grid.flux W) (1/2) T := by
    rw [← file.flux]
    intro u v
    have half := pass (1/2) (by norm_num) u v
    unfold T
    norm_num [inBox] at half ⊢
    exact half
  have bound := Grid.necessary cmp hh hh1 (Set.mem_insert _ _)
    (Set.mem_insert_of_mem _ (Set.mem_insert _ _))
  have small : (W-2)^2 / 4 < ε := by
    have sq := mul_lt_mul_of_pos_left (show W-2 < 1/2 by linarith only [file.upper])
      (sub_pos.mpr file.lower)
    linarith only [sq, bound, show h ≤ ε from min_le_right _ _, he]
  refine ⟨W, t, d, file, ?_, small, ?_⟩
  · intro lam hl u v hbox hbox' ho hx hy
    have sub : S ⊆ T := fun _ hz => Set.mem_insert_of_mem _ (Set.mem_insert_of_mem _ hz)
    exact pass lam hl u v hbox hbox' ho (sub hx) (sub hy)
  · intro lam hl u v hbox hbox' ho
    exact ((order_tolerance_iff file hl _).mpr le_rfl u v hbox hbox' ho).trans_lt small

end NumSpec.Pipeline
