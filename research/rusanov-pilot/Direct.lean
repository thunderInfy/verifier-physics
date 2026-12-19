import Goals
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

namespace RusanovPilot.Direct
open IndependentTargetFull

-- On either side of q, the change in speed contributes with the right sign.
-- For a crossing, compare both fluxes to f q.
private theorem left_mono {x y : ℝ} (h : x ≤ y) (q : ℝ) : F x q ≤ F y q := by
  have hx := abs_le.mp (show |x| ≤ M x q from le_max_left _ _)
  have hy := abs_le.mp (show |y| ≤ M y q from le_max_left _ _)
  have hq := abs_le.mp (show |q| ≤ M x q from le_max_right _ _)
  have hq' := abs_le.mp (show |q| ≤ M y q from le_max_right _ _)
  unfold F f
  have base := mul_nonneg (sub_nonneg.mpr h) (show 0 ≤ x + y + 2 * M x q by linarith)
  rcases le_total y q with hyq | hqy
  · have hm : M y q ≤ M x q :=
      max_le (abs_le.mpr ⟨hx.1.trans h, hyq.trans hq.2⟩) (le_max_right _ _)
    linarith only [base, mul_nonneg (sub_nonneg.mpr hm) (sub_nonneg.mpr hyq)]
  rcases le_total q x with hqx | hxq
  · have hm : M x q ≤ M y q :=
      max_le (abs_le.mpr ⟨hq'.1.trans hqx, h.trans hy.2⟩) (le_max_right _ _)
    linarith only [base, mul_nonneg (sub_nonneg.mpr hm) (sub_nonneg.mpr hqy)]
  have lo := mul_nonneg (sub_nonneg.mpr hxq) (show 0 ≤ x + q + 2 * M x q by linarith)
  have hi := mul_nonneg (sub_nonneg.mpr hqy) (show 0 ≤ y + q + 2 * M y q by linarith)
  linarith only [lo, hi]

private theorem reflect_flux (p q : ℝ) : F p q = F (-q) (-p) := by
  simp only [F, f, M, abs_neg, max_comm |q| |p|]
  ring

-- Bound the dissipative increment by separating the speed and jump changes.
private theorem dissipation {x y q R : ℝ} (hx : |x| ≤ R) (hy : |y| ≤ R)
    (hq : |q| ≤ R) (h : x ≤ y) :
    M y q * (y - q) - M x q * (x - q) ≤ 3 * R * (y - x) := by
  have hd := sub_nonneg.mpr h
  have hm : |M y q - M x q| ≤ y - x := calc
    _ ≤ |y - x| := (abs_max_sub_max_le_abs |y| |x| |q|).trans
      (abs_abs_sub_abs_le_abs_sub y x)
    _ = _ := abs_of_nonneg hd
  have hj : |x - q| ≤ R + R := (abs_sub x q).trans (add_le_add hx hq)
  have err := mul_le_mul hm hj (abs_nonneg _) hd
  rw [← abs_mul] at err
  have speed : M y q ≤ R := max_le hy hq
  linarith only [(le_abs_self _).trans err, mul_le_mul_of_nonneg_right speed hd]

private theorem step_of_bound {lam c : ℝ} (hl : 0 < lam) (hc : c ≤ 1 / 3) : Step lam c := by
  rintro ⟨a, x, d⟩ ⟨b, y, e⟩ ⟨ha, hx, hd⟩ ⟨_, hy, _⟩ ⟨hab, hxy, hde⟩
  let R := c / lam
  have bound {z : ℝ} (hz : lam * |z| ≤ c) : |z| ≤ R := (le_div_iff₀' hl).mpr hz
  -- At fixed neighbors the two differences of centered squares cancel.
  have center : F y d - F a y - (F x d - F a x) ≤ 3 * R * (y - x) := by
    unfold F
    rw [show M a y = M y a from max_comm _ _, show M a x = M x a from max_comm _ _]
    linarith only [dissipation (bound hx) (bound hy) (bound ha) hxy,
      dissipation (bound hx) (bound hy) (bound hd) hxy]
  have right : F y e ≤ F y d := by
    rw [reflect_flux y e, reflect_flux y d]
    exact left_mono (neg_le_neg hde) _
  have flux : F y e - F b y - (F x d - F a x) ≤ 3 * R * (y - x) := by
    linarith only [center, right, left_mono hab y]
  have cfl : lam * (3 * R) ≤ 1 := by
    rw [mul_left_comm, show lam * R = c from mul_div_cancel₀ c hl.ne']
    linarith only [hc]
  change x - lam * (F x d - F a x) ≤ y - lam * (F y e - F b y)
  linarith only [mul_le_mul_of_nonneg_left flux hl.le,
    mul_le_mul_of_nonneg_right cfl (sub_nonneg.mpr hxy)]

theorem positive : Positive := by
  intro lam hl
  exact step_of_bound hl le_rfl

-- This family works for every positive lam and every c strictly above 1 / 3.
private theorem violation {lam c : ℝ} (hl : 0 < lam) (hc : 1 / 3 < c) : ¬ Step lam c := by
  let a := ((3 * c + 1) / 6) / lam
  let b := c / lam
  have ha : 0 < a := div_pos (by linarith) hl
  have hab : a < b := div_lt_div_of_pos_right (by linarith) hl
  have hla : lam * a = (3 * c + 1) / 6 := mul_div_cancel₀ _ hl.ne'
  have hlb : lam * b = c := mul_div_cancel₀ _ hl.ne'
  have ha' : lam * |-a| ≤ c := by rw [abs_neg, abs_of_pos ha, hla]; linarith
  have hb := ha.trans hab
  have hdiff : H lam (-a, b, -a) - H lam (-a, a, -a) =
      (b - a) * (1 - lam * (b + 2 * a)) := by
    simp only [H, F, M, abs_neg, abs_of_pos ha, abs_of_pos hb, max_self,
      max_eq_left hab.le, max_eq_right hab.le]
    ring
  have hneg : 1 - lam * (b + 2 * a) < 0 := by linarith only [hla, hlb, hc]
  intro hs
  have hu : (-a, a, -a) ∈ cflBox lam c :=
    ⟨ha', by rw [abs_of_pos ha, hla]; linarith, ha'⟩
  have hv : (-a, b, -a) ∈ cflBox lam c :=
    ⟨ha', by rw [abs_of_pos hb, hlb], ha'⟩
  have hle := hs _ _ hu hv ⟨le_rfl, hab.le, le_rfl⟩
  apply not_lt_of_ge (sub_nonneg.mpr hle)
  rw [hdiff]
  exact mul_neg_of_pos_of_neg (sub_pos.mpr hab) hneg

theorem sharp : Sharp := by
  intro c _ lam hl
  exact ⟨fun hs => le_of_not_gt (fun hc => violation hl hc hs), step_of_bound hl⟩

-- Evaluate the prescribed rational pair independently of the family above.
theorem pair : Pair := by
  norm_num [Pair, cflBox, componentwiseLE, H, F, f, M, max_def, abs_of_nonneg,
    abs_of_nonpos]

end RusanovPilot.Direct

#check RusanovPilot.Direct.positive
#check RusanovPilot.Direct.sharp
#check RusanovPilot.Direct.pair
#print axioms RusanovPilot.Direct.positive
#print axioms RusanovPilot.Direct.sharp
#print axioms RusanovPilot.Direct.pair
