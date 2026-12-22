import Links
import Outer

/-!
# The lower bound 333/400, if the leaves pass

`lower_of_leaves` and `lower_of_used_leaves` are **conditional**. Their hypothesis is that the checker accepts a tree for every
shared cell, in each of the 24 sign cases or in each of the 20 that are not crossed. `Lower.lean` supplies the trees of these 20.
-/

namespace OneStep
open Cone

/-- The shared cells for a sign of the velocity of the middle cell. Those of `false` are written in `|U|`. -/
def cellsOf : Bool → List Cell
  | true => cells
  | false => negCells

/-- **Coverage.** Every velocity `U` and speed bound `T > 1 + |U|` is in one of the shared cells of a sign of `U`. -/
theorem covered {mid : Bool} {U T : ℝ} (hU : 0 ≤ sg mid * U) (hT : 1 + |U| < T) :
    ∃ C ∈ cellsOf mid, ∃ φ, C.Holds (sg mid * U) T φ := by
  have : (sg mid : ℝ) * U = |U| := by
    cases mid
    · have h : U ≤ 0 := by simpa [sg] using hU
      rw [abs_of_nonpos h]; simp [sg]
    · have h : 0 ≤ U := by simpa [sg] using hU
      rw [abs_of_nonneg h]; simp [sg]
  rw [this]
  cases mid
  · exact Cut.covers negCut_ok (abs_nonneg U) hT
  · exact Cut.covers cut_ok (abs_nonneg U) hT

theorem sign_of (x : ℝ) : ∃ s : Bool, 0 ≤ sg s * x := by
  rcases le_total 0 x with h | h
  · exact ⟨true, by simpa [sg] using h⟩
  · exact ⟨false, by simpa [sg] using h⟩

/-- **Both faces with one `φ`**, in normalised coordinates. The order of choices: the sign of `U`, the cell, `φ`, and only then
the two neighbours. Neighbours at rest and zero wave speeds are filled in by Face.lean. Conditional on the leaves of the 20
cases that are not crossed. -/
theorem faces (H : ∀ k ∈ cases, k.wave ≠ .crossed → ∀ C ∈ cellsOf k.mid, Passes k.system C.root) {U T : ℝ}
    (hT : 1 + |U| < T) : ∃ φ : ℝ,
      (∀ d m : ℝ, 0 < d → p.Pair 1 (1, U) (d, m) → p.speedAt 1 (d, m) < T → 0 ≤ φ - p.F 1 (1, U) (d, m)) ∧
      (∀ d m : ℝ, 0 < d → p.Pair 1 (d, m) (1, U) → p.speedAt 1 (d, m) < T →
        0 ≤ T / (832563 / 1000000) - φ + p.F 1 (d, m) (1, U)) := by
  obtain ⟨mid, hU⟩ := sign_of U
  obtain ⟨C, hC, φ, hφ⟩ := covered hU hT
  have hs2 : p.speedAt 1 (1, U) < T := by
    rw [speed_eq]
    simp only [one_mul, div_one, Real.sqrt_one]
    linarith
  refine ⟨φ, fun d m hd => right_face (U2 := (1, U)) one_pos hd (fun m hp hs _ h1 h2 => ?_) m,
    fun d m hd => left_face (U2 := (1, U)) one_pos hd (fun m hp hs _ h1 h2 => ?_) m⟩
  · obtain ⟨nb, hm⟩ := sign_of m
    obtain ⟨w, hw, hx, hk⟩ := wave_cases hd true hU hm h1 h2
    exact right_of_passes rfl (H _ hk hx C hC) hφ hd hp hs hs2 hm hw
  · obtain ⟨nb, hm⟩ := sign_of m
    simp only [] at h1 h2
    have h1' := h1
    have h2' := h2
    rw [uRoe_swap, cRoe_swap] at h1' h2'
    obtain ⟨w, hw, hx, hk⟩ := wave_cases hd false hU hm h1' h2'
    rw [uRoe_swap, cRoe_swap] at hw
    exact left_of_passes rfl (H _ hk hx C hC) hφ hd hp hs hs2 hm hw

/-! ## Scaling

`h` is the depth of the middle cell and `c = √(g h)` its sound speed. Depths are multiples of `h`, momenta of `h c`. -/

section scaling
variable {g h c : ℝ}

theorem uRoe_scale (hh : 0 < h) {a b : ℝ} (ha : 0 < a) (hb : 0 < b) (m n : ℝ) :
    uRoe (h * a) (h * c * m) (h * b) (h * c * n) = c * uRoe a m b n := by
  have h0 := Real.sqrt_pos.2 hh
  have ha' := Real.sqrt_pos.2 ha
  have hb' := Real.sqrt_pos.2 hb
  have e := Real.sq_sqrt hh.le
  rw [uRoe, uRoe, Real.sqrt_mul hh.le, Real.sqrt_mul hh.le]
  generalize √h = x at *
  subst e
  field_simp

theorem sqrt_scale (hh : 0 < h) (hg : 0 < g) (hc : c = √(g * h)) (a : ℝ) : √(g * (h * a)) = c * √a := by
  rw [← mul_assoc, Real.sqrt_mul (mul_pos hg hh).le, hc]

theorem cRoe_scale (hh : 0 < h) (hg : 0 < g) (hc : c = √(g * h)) (a b : ℝ) :
    cRoe g (h * a) (h * b) = c * cRoe 1 a b := by
  rw [cRoe, cRoe, ← sqrt_scale hh hg hc]
  congr 1
  ring

theorem min_scale (hc : 0 < c) (x : ℝ) : min (c * x) 0 = c * min x 0 := by
  rw [mul_min_of_nonneg _ _ hc.le, mul_zero]

/-- The depth flux scales like a momentum. -/
theorem flux_scale (hh : 0 < h) (hg : 0 < g) (hc : c = √(g * h)) {a b : ℝ} (ha : 0 < a) (hb : 0 < b) (m n : ℝ) :
    p.F g (h * a, h * c * m) (h * b, h * c * n) = h * c * p.F 1 (a, m) (b, n) := by
  have hc0 : 0 < c := hc ▸ Real.sqrt_pos.2 (mul_pos hg hh)
  have hk : 0 < cRoe 1 a b := Real.sqrt_pos.2 (by linarith)
  rw [depth_flux, depth_flux, uRoe_scale hh ha hb, cRoe_scale hh hg hc, ← mul_sub, ← mul_add, min_scale hc0, min_scale hc0]
  field_simp

theorem speed_scale (hh : 0 < h) (hg : 0 < g) (hc : c = √(g * h)) (a m : ℝ) :
    p.speedAt g (h * a, h * c * m) = c * p.speedAt 1 (a, m) := by
  have hc0 : 0 < c := hc ▸ Real.sqrt_pos.2 (mul_pos hg hh)
  rw [speed_eq, speed_eq, sqrt_scale hh hg hc, one_mul, mul_assoc, mul_div_mul_left _ _ hh.ne', mul_div_assoc, abs_mul,
    abs_of_pos hc0]
  ring

theorem pair_scale (hh : 0 < h) (hg : 0 < g) (hc : c = √(g * h)) {a m b n : ℝ} :
    p.Pair g (h * a, h * c * m) (h * b, h * c * n) ↔ p.Pair 1 (a, m) (b, n) := by
  have hc0 : 0 < c := hc ▸ Real.sqrt_pos.2 (mul_pos hg hh)
  rw [pair_iff, pair_iff, sqrt_scale hh hg hc, sqrt_scale hh hg hc, one_mul, one_mul, mul_assoc h c n, mul_assoc h c m,
    mul_div_mul_left _ _ hh.ne', mul_div_mul_left _ _ hh.ne', mul_div_assoc, mul_div_assoc, ← mul_sub, ← mul_add,
    mul_left_comm 2 c, mul_lt_mul_iff_right₀ hc0]

end scaling

/-- **The sum of both faces, at any scale.** `T` is above the three speeds and `C1 = 832563/1000000`. Only the sum is scaled. -/
theorem flux_difference (H : ∀ k ∈ cases, k.wave ≠ .crossed → ∀ C ∈ cellsOf k.mid, Passes k.system C.root) {g T : ℝ}
    {U1 U2 U3 : State} (hA : p.Admissible g U1 U2 U3) (h1 : p.speedAt g U1 < T) (h2 : p.speedAt g U2 < T)
    (h3 : p.speedAt g U3 < T) : p.F g U2 U3 - p.F g U1 U2 ≤ U2.1 * (T / (832563 / 1000000)) := by
  obtain ⟨a, m⟩ := U1
  obtain ⟨h, n⟩ := U2
  obtain ⟨b, l⟩ := U3
  obtain ⟨hp1, hp2, hp3, hp12, hp23⟩ := hA
  rw [positive_iff] at hp1 hp2 hp3
  obtain ⟨ha, hg⟩ := hp1
  obtain ⟨hh, -⟩ := hp2
  obtain ⟨hb, -⟩ := hp3
  obtain ⟨c, hc⟩ : ∃ c, c = √(g * h) := ⟨_, rfl⟩
  have hc0 : 0 < c := hc ▸ Real.sqrt_pos.2 (mul_pos hg hh)
  have hhc := mul_pos hh hc0
  obtain ⟨a, rfl⟩ : ∃ a', a = h * a' := ⟨a / h, by field_simp⟩
  obtain ⟨b, rfl⟩ : ∃ b', b = h * b' := ⟨b / h, by field_simp⟩
  obtain ⟨m, rfl⟩ : ∃ m', m = h * c * m' := ⟨m / (h * c), by field_simp⟩
  obtain ⟨n, rfl⟩ : ∃ n', n = h * c * n' := ⟨n / (h * c), by field_simp⟩
  obtain ⟨l, rfl⟩ : ∃ l', l = h * c * l' := ⟨l / (h * c), by field_simp⟩
  obtain ⟨T, rfl⟩ : ∃ T', T = c * T' := ⟨T / c, by field_simp⟩
  have ha := pos_of_mul_pos_right ha hh.le
  have hb := pos_of_mul_pos_right hb hh.le
  have key : ∀ x : ℝ, (h, x) = ((h * 1, x) : State) := fun x => by rw [mul_one]
  rw [key] at hp12 hp23 h2 ⊢
  rw [speed_scale hh hg hc, mul_lt_mul_iff_right₀ hc0] at h1 h2 h3
  rw [pair_scale hh hg hc] at hp12 hp23
  rw [flux_scale hh hg hc one_pos hb, flux_scale hh hg hc ha one_pos]
  have hT : 1 + |n| < T := by
    rw [speed_eq] at h2
    simp only [one_mul, div_one, Real.sqrt_one] at h2
    linarith
  obtain ⟨φ, right, left⟩ := faces H hT
  have r := right b l hb hp23 h3
  have s := left a m ha hp12 h1
  have : p.F 1 (1, n) (b, l) - p.F 1 (a, m) (1, n) ≤ T / (832563 / 1000000) := by linarith
  calc _ = h * c * (p.F 1 (1, n) (b, l) - p.F 1 (a, m) (1, n)) := by ring
    _ ≤ h * c * (T / (832563 / 1000000)) := mul_le_mul_of_nonneg_left this hhc.le
    _ = _ := by simp only []; ring

/-- The same as `lower_of_leaves`, from the leaves of the 20 cases that are not crossed. Conditional. -/
theorem lower_of_used_leaves (H : ∀ k ∈ cases, k.wave ≠ .crossed → ∀ C ∈ cellsOf k.mid, Passes k.system C.root) :
    p.LowerBound (333 / 400) := by
  intro g lam U1 U2 U3 hA _ hlam hS
  -- `T` halfway between the largest speed `S` and `C1 / lam`
  obtain ⟨T, hST, hT⟩ : ∃ T, p.S g U1 U2 U3 < T ∧ lam * T < 832563 / 1000000 := by
    have : p.S g U1 U2 U3 < 832563 / 1000000 / lam := by
      rw [lt_div_iff₀ hlam, mul_comm]
      exact hS.trans_lt (by norm_num)
    obtain ⟨T, h1, h2⟩ := exists_between this
    exact ⟨T, h1, by rwa [lt_div_iff₀ hlam, mul_comm] at h2⟩
  have s1 : p.speedAt g U1 ≤ p.S g U1 U2 U3 := (le_max_left _ _).trans (le_max_left _ _)
  have s2 : p.speedAt g U2 ≤ p.S g U1 U2 U3 := (le_max_right _ _).trans (le_max_left _ _)
  have s3 : p.speedAt g U3 ≤ p.S g U1 U2 U3 := le_max_right _ _
  have D := flux_difference H hA (s1.trans_lt hST) (s2.trans_lt hST) (s3.trans_lt hST)
  have hh : 0 < U2.1 := ((positive_iff g U2.1 U2.2).1 hA.2.1).1
  have e : p.step g lam U1 U2 U3 = U2.1 - lam * (p.F g U2 U3 - p.F g U1 U2) := step_eq g lam _ _ _ _ _ _
  rw [e]
  have h1 := mul_le_mul_of_nonneg_left D hlam.le
  have h2 : lam * (U2.1 * (T / (832563 / 1000000))) < U2.1 := by
    calc _ = U2.1 * (lam * T / (832563 / 1000000)) := by ring
      _ < U2.1 * 1 := mul_lt_mul_of_pos_left ((div_lt_one (by norm_num)).2 hT) hh
      _ = U2.1 := mul_one _
  linarith

/-- **Conditional lower bound.** If the checker accepts a tree for every shared cell in each of the 24 sign cases, Roe's scheme
keeps the depth positive for `lam * S ≤ 333/400`. -/
theorem lower_of_leaves (H : ∀ k ∈ cases, ∀ C ∈ cellsOf k.mid, Passes k.system C.root) : p.LowerBound (333 / 400) :=
  lower_of_used_leaves fun k hk _ => H k hk

#print axioms covered
#print axioms faces
#print axioms flux_scale
#print axioms flux_difference
#print axioms lower_of_used_leaves
#print axioms lower_of_leaves
end OneStep
