import RoeProblem
import RunStatement
import Recurrence

/-!
# One step of the two cells is the recurrence

The faces of the grid, computed from the flux in the problem file: between two equal states the numerical flux is the
flux of that state, and where both Roe speeds are at most 0 it is the flux of the state on the right. This gives
`gridStep_state`, step 1 of "Proof for two cells" in research/milestone-sw/ROE_RUN.md.
-/

namespace OneStep

theorem flux_fst (g hL mL hR mR : ℝ) : p.numericalFlux.1.value (pairEnv g (hL, mL) (hR, mR)) =
    mL + min (uRoe hL mL hR mR - cRoe g hL hR) 0 *
          (-(mR - mL) + (uRoe hL mL hR mR + cRoe g hL hR) * (hR - hL)) / (2 * cRoe g hL hR)
       + min (uRoe hL mL hR mR + cRoe g hL hR) 0 *
          ((mR - mL) - (uRoe hL mL hR mR - cRoe g hL hR) * (hR - hL)) / (2 * cRoe g hL hR) :=
  depth_flux g hL mL hR mR

/-- The flux of the momentum in the problem file. -/
theorem flux_snd (g hL mL hR mR : ℝ) : p.numericalFlux.2.value (pairEnv g (hL, mL) (hR, mR)) =
    mL ^ 2 / hL + g * hL ^ 2 / 2 + min (uRoe hL mL hR mR - cRoe g hL hR) 0 *
          (-(mR - mL) + (uRoe hL mL hR mR + cRoe g hL hR) * (hR - hL)) / (2 * cRoe g hL hR) *
          (uRoe hL mL hR mR - cRoe g hL hR)
       + min (uRoe hL mL hR mR + cRoe g hL hR) 0 *
          ((mR - mL) - (uRoe hL mL hR mR - cRoe g hL hR) * (hR - hL)) / (2 * cRoe g hL hR) *
          (uRoe hL mL hR mR + cRoe g hL hR) := by
  simp [p, Formula.value, pairEnv, uRoe, cRoe]

/-- A face between two equal states. -/
theorem flux_self (g h m : ℝ) : p.numericalFlux.1.value (pairEnv g (h, m) (h, m)) = m ∧
    p.numericalFlux.2.value (pairEnv g (h, m) (h, m)) = m ^ 2 / h + g * h ^ 2 / 2 := by
  rw [flux_fst, flux_snd]
  simp

/-- A face where both Roe speeds are at most 0: the flux is that of the state on the right. -/
theorem flux_upwind {g hL mL hR mR : ℝ} (hg : 0 < g) (h1 : 0 < hL) (h2 : 0 < hR)
    (h : uRoe hL mL hR mR + cRoe g hL hR ≤ 0) : p.numericalFlux.1.value (pairEnv g (hL, mL) (hR, mR)) = mR ∧
    p.numericalFlux.2.value (pairEnv g (hL, mL) (hR, mR)) = mR ^ 2 / hR + g * hR ^ 2 / 2 := by
  have hc : 0 < cRoe g hL hR := Real.sqrt_pos.2 (by positivity)
  have ec : cRoe g hL hR ^ 2 = g * (hL + hR) / 2 := Real.sq_sqrt (by positivity)
  have eu : uRoe hL mL hR mR * (√hL + √hR) = mL / √hL + mR / √hR := by
    have : 0 < √hL + √hR := add_pos (Real.sqrt_pos.2 h1) (Real.sqrt_pos.2 h2)
    rw [uRoe]
    field_simp
  rw [flux_fst, flux_snd, min_eq_left h, min_eq_left (by linarith)]
  generalize uRoe hL mL hR mR = u at *
  generalize cRoe g hL hR = c at *
  constructor
  · field_simp
    ring
  · -- in the square roots `a`, `b` of the depths and the velocities `v`, `w`
    obtain ⟨a, ha, rfl⟩ : ∃ a, 0 < a ∧ hL = a ^ 2 := ⟨√hL, Real.sqrt_pos.2 h1, (Real.sq_sqrt h1.le).symm⟩
    obtain ⟨b, hb, rfl⟩ : ∃ b, 0 < b ∧ hR = b ^ 2 := ⟨√hR, Real.sqrt_pos.2 h2, (Real.sq_sqrt h2.le).symm⟩
    obtain ⟨v, rfl⟩ : ∃ v, mL = a ^ 2 * v := ⟨mL / a ^ 2, by field_simp⟩
    obtain ⟨w, rfl⟩ : ∃ w, mR = b ^ 2 * w := ⟨mR / b ^ 2, by field_simp⟩
    rw [Real.sqrt_sq ha.le, Real.sqrt_sq hb.le] at eu
    have eu' : u * (a + b) = a * v + b * w := by
      rw [eu]
      field_simp
    have e1 : (a ^ 2 * v) ^ 2 / a ^ 2 = a ^ 2 * v ^ 2 := by field_simp
    have e2 : (b ^ 2 * w) ^ 2 / b ^ 2 = b ^ 2 * w ^ 2 := by field_simp
    have e3 : (u - c) * (-(b ^ 2 * w - a ^ 2 * v) + (u + c) * (b ^ 2 - a ^ 2)) / (2 * c) * (u - c) +
        (u + c) * ((b ^ 2 * w - a ^ 2 * v) - (u - c) * (b ^ 2 - a ^ 2)) / (2 * c) * (u + c) =
        2 * u * (b ^ 2 * w - a ^ 2 * v) - (b ^ 2 - a ^ 2) * (u ^ 2 - c ^ 2) := by
      field_simp
      ring
    rw [e1, e2, add_assoc, e3, ec]
    -- Roe's average: the difference is a multiple of `u * (a + b) - (a * v + b * w)`
    linear_combination (-(b - a) * u + (b * w - a * v)) * eu'

/-- The states of our run: cell 1 has depth `x` and momentum `-m`, cell 2 has depth 1 and momentum `1 / 10`. -/
noncomputable def state (x m : ℝ) : Grid := ((x, -m), (1, 1 / 10))

/-- Both Roe speeds at the middle face are at most 0 in the region. -/
theorem middle_face {x m : ℝ} (h : Region x m) : uRoe x (-m) 1 (1 / 10) + cRoe 1 x 1 ≤ 0 := by
  obtain ⟨hs, -, es⟩ := h.root
  have ec : cRoe 1 x 1 = bRoe √x := by rw [cRoe, bRoe, es, one_mul, add_comm]
  have eu : uRoe x (-m) 1 (1 / 10) + bRoe √x = (P √x - m) / (√x * (1 + √x)) := by
    rw [uRoe, P, Real.sqrt_one]
    field_simp
    ring
  rw [ec, eu]
  exact div_nonpos_of_nonpos_of_nonneg (sub_nonpos.2 h.2.2) (by positivity)

/-- **One step of the scheme, all three faces**, while `P(x) ≤ m`: cell 2 does not change. -/
theorem gridStep_state {x m : ℝ} (h : Region x m) (lam : ℝ) : p.gridStep 1 lam (state x m) =
    state (x - lam * (m + 1 / 10)) (m - lam * (m ^ 2 / x + x ^ 2 / 2 - 51 / 100)) := by
  obtain ⟨a1, a2⟩ := flux_self 1 x (-m)
  obtain ⟨b1, b2⟩ := flux_upwind one_pos h.1 one_pos (middle_face h)
  obtain ⟨c1, c2⟩ := flux_self 1 1 (1 / 10)
  simp only [Problem.gridStep, Problem.update, state, a1, a2, b1, b2, c1, c2, Prod.mk.injEq]
  refine ⟨⟨?_, ?_⟩, ?_, ?_⟩ <;> ring

/-- Cell 1 is the faster one (step 6). -/
theorem gridSpeed_state {x m : ℝ} (h : Region x m) : p.gridSpeed 1 (state x m) = m / x + √x := by
  have hv := h.velocity_gt
  simp only [Problem.gridSpeed, state, speed_eq, one_mul, Real.sqrt_one, neg_div, abs_neg]
  rw [abs_of_pos (by linarith : 0 < m / x), abs_of_pos (by norm_num : (0 : ℝ) < 1 / 10 / 1), max_eq_left]
  linarith [h.root.1]

theorem positive_state {x : ℝ} (m : ℝ) (hx : 0 < x) : p.PositiveGrid 1 (state x m) :=
  ⟨(positive_iff _ _ _).2 ⟨hx, one_pos⟩, (positive_iff _ _ _).2 ⟨one_pos, one_pos⟩⟩

theorem defined_state {x : ℝ} (m : ℝ) (hx : 0 < x) : p.DefinedGrid 1 (state x m) := by
  have h1 : 0 < (state x m).1.1 := hx
  have h2 : 0 < (state x m).2.1 := one_pos
  have d1 := defined_cell h1 one_pos
  have d2 := defined_cell h2 one_pos
  have d12 := defined_pair h1 h2 one_pos
  exact ⟨⟨d1, d1, d2, defined_pair h1 h1 one_pos, d12⟩, d1, d2, d2, d12, defined_pair h2 h2 one_pos⟩

end OneStep
