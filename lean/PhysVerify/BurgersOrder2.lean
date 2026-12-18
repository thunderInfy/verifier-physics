import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Tactic.FieldSimp
import PhysVerify.Harten

/-!
# Order-2 Burgers in PyClaw's wave-propagation form is TVD (minmod `ν ≤ 7/8`, MC `ν ≤ 3/4`)

One classic step of PyClaw (`order = 2`, Roe speeds, entropy fix off) for Burgers'
equation `u_t + (u²/2)_x = 0` on the periodic grid `ZMod N`, written as a Harten incremental form
and shown TVD for every limiter of a class. Notation (with `ν = Δt/Δx`):

* `s_j = (u_j + u_{j+1})/2` (`bSpeed`), `σ_j = [s_j > 0]`, `Δ_j = u_{j+1} - u_j`;
* `c_j = ν|s_j|` (`bCour`), `k(c) = c(1-c)/2` (`bk`);
* `r_j = Δ_{j-1}/Δ_j` if `σ_j`, else `Δ_{j+1}/Δ_j` (`bRatio`); `φ_j = φ(r_j)`, `p_j = φ_j / r_j`
  (`bP`);
* the step `v_i = u_i - ν(max(s_{i-1},0) Δ_{i-1} + min(s_i,0) Δ_i) - (T_i - T_{i-1})` with the
  correction `T_j = k(c_j) φ_j Δ_j` (`bCorr`, `burgersStep`);
* `C_j = (1-σ_j)(c_j - k_j φ_j) + (1-σ_{j-1}) k_{j-1} p_{j-1}`,
  `D_j = σ_j (c_j - k_j φ_j) + σ_{j+1} k_{j+1} p_{j+1}` (`burgersC`, `burgersD`).

**Division by zero.** Lean's `x / 0 = 0` gives `r_j = 0` when `Δ_j = 0`. PyClaw's `tvd.limit`
(physverify/solvers/vendor/clawpack/pyclaw/limiters/tvd.py l.118-126) masks `r` where the wave is
zero and fills it with 0, so the two agree; when the upwind jump is zero and `Δ_j ≠ 0` both compute
`r_j = 0` directly. Both limiters below have `φ(0) = 0`, so `T_j = 0` in those cases
(`burgersStep_form` needs only `φ 0 = 0`). `0 < bSpeed u j` is tvd.py's `spos = s > 0`.

The class: `φ = 0` on `r ≤ 0`, `0 ≤ φ ≤ P` on `r > 0` with `P ≤ 2`, and the symmetry
`φ(r)/r = φ(1/r)`. Then `0 ≤ C_j`, `0 ≤ D_j`, `C_j + D_j ≤ 1` whenever every
`ν|s_j| ≤ νmax ≤ 1 - P/8` (`burgers_coeff_bounds`), so the step does not raise TV
(`tvd_burgers_limiter_meaning`, through `harten_tvd`). Minmod (`P = 1`) and MC (`P = 2`) are in the
class: `tvd_burgers_minmod` (`ν max|s| ≤ 7/8`), `tvd_burgers_mc` (`ν max|s| ≤ 3/4`). At
`ν max|s| = 9/10` a minmod step can raise TV (`minmod_above_bound_raises_tv`, on `ZMod 4`).
-/

namespace PhysVerify.BurgersOrder2

open PhysVerify.Harten

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]
variable {N : ℕ} [NeZero N]

/-- Roe speed of Burgers' flux at j + 1/2. -/
def bSpeed (u : ZMod N → α) (j : ZMod N) : α := (u j + u (j + 1)) / 2

/-- Upwind ratio as PyClaw's tvd.limit computes it (x / 0 = 0 plays the masked r = 0). -/
def bRatio (u : ZMod N → α) (j : ZMod N) : α :=
  if 0 < bSpeed u j then (u j - u (j - 1)) / (u (j + 1) - u j)
  else (u (j + 1 + 1) - u (j + 1)) / (u (j + 1) - u j)

/-- nu times PyClaw's limited correction flux at j + 1/2. -/
def bCorr (φ : α → α) (ν : α) (u : ZMod N → α) (j : ZMod N) : α :=
  ν * |bSpeed u j| * (1 - ν * |bSpeed u j|) / 2 * (φ (bRatio u j) * (u (j + 1) - u j))

/-- One PyClaw classic step for Burgers, efix off, Roe speeds, order 2. -/
def burgersStep (φ : α → α) (ν : α) (u : ZMod N → α) (i : ZMod N) : α :=
  u i - ν * (max (bSpeed u (i - 1)) 0 * (u i - u (i - 1)) + min (bSpeed u i) 0 * (u (i + 1) - u i))
    - (bCorr φ ν u i - bCorr φ ν u (i - 1))

/-- `k(c) = c(1 - c)/2`. -/
def bk (c : α) : α := c * (1 - c) / 2

/-- Courant number `c_j = ν |s_j|`. -/
def bCour (ν : α) (u : ZMod N → α) (j : ZMod N) : α := ν * |bSpeed u j|

/-- `p_j = φ_j / r_j` (`= φ_j Δ_j / Δ_up(j)`, with `x / 0 = 0`). -/
def bP (φ : α → α) (u : ZMod N → α) (j : ZMod N) : α := φ (bRatio u j) / bRatio u j

/-- `C_j = (1-σ_j)(c_j - k_j φ_j) + (1-σ_{j-1}) k_{j-1} p_{j-1}`. -/
def burgersC (φ : α → α) (ν : α) (u : ZMod N → α) (j : ZMod N) : α :=
  (if 0 < bSpeed u j then 0 else bCour ν u j - bk (bCour ν u j) * φ (bRatio u j))
    + (if 0 < bSpeed u (j - 1) then 0 else bk (bCour ν u (j - 1)) * bP φ u (j - 1))

/-- `D_j = σ_j (c_j - k_j φ_j) + σ_{j+1} k_{j+1} p_{j+1}`. -/
def burgersD (φ : α → α) (ν : α) (u : ZMod N → α) (j : ZMod N) : α :=
  (if 0 < bSpeed u j then bCour ν u j - bk (bCour ν u j) * φ (bRatio u j) else 0)
    + (if 0 < bSpeed u (j + 1) then bk (bCour ν u (j + 1)) * bP φ u (j + 1) else 0)

/-! ### The incremental form -/

omit [NeZero N] [IsStrictOrderedRing α] in
lemma bCorr_eq (φ : α → α) (ν : α) (u : ZMod N → α) (j : ZMod N) :
    bCorr φ ν u j = bk (bCour ν u j) * (φ (bRatio u j) * (u (j + 1) - u j)) := rfl

omit [NeZero N] in
lemma bCour_pos (ν : α) (u : ZMod N → α) (j : ZMod N) (h : 0 < bSpeed u j) :
    bCour ν u j = ν * bSpeed u j := by
  rw [bCour, abs_of_pos h]

omit [NeZero N] in
lemma bCour_npos (ν : α) (u : ZMod N → α) (j : ZMod N) (h : ¬ 0 < bSpeed u j) :
    bCour ν u j = -(ν * bSpeed u j) := by
  rw [bCour, abs_of_nonpos (not_lt.mp h)]
  ring

omit [IsStrictOrderedRing α] in
/-- `φ(x/d)/(x/d) · x = φ(x/d) · d`, also when `x = 0` or `d = 0` (then `φ 0 = 0` is used). -/
lemma pdiv {φ : α → α} (hφ0 : φ 0 = 0) (x d : α) : φ (x / d) / (x / d) * x = φ (x / d) * d := by
  by_cases hx : x = 0
  · simp [hx, hφ0]
  by_cases hd : d = 0
  · simp [hd, hφ0]
  rw [div_div_eq_mul_div, div_mul_cancel₀ _ hx]

omit [NeZero N] [IsStrictOrderedRing α] in
lemma bP_mul_left {φ : α → α} (hφ0 : φ 0 = 0) (u : ZMod N → α) (j : ZMod N)
    (h : 0 < bSpeed u j) : bP φ u j * (u j - u (j - 1)) = φ (bRatio u j) * (u (j + 1) - u j) := by
  have hr : bRatio u j = (u j - u (j - 1)) / (u (j + 1) - u j) := by
    unfold bRatio; rw [if_pos h]
  rw [bP, hr]
  exact pdiv hφ0 _ _

omit [NeZero N] [IsStrictOrderedRing α] in
lemma bP_mul_right {φ : α → α} (hφ0 : φ 0 = 0) (u : ZMod N → α) (j : ZMod N)
    (h : ¬ 0 < bSpeed u j) :
    bP φ u j * (u (j + 1 + 1) - u (j + 1)) = φ (bRatio u j) * (u (j + 1) - u j) := by
  have hr : bRatio u j = (u (j + 1 + 1) - u (j + 1)) / (u (j + 1) - u j) := by
    unfold bRatio; rw [if_neg h]
  rw [bP, hr]
  exact pdiv hφ0 _ _

omit [NeZero N] in
/-- The PyClaw step is Harten's incremental form with `C = burgersC`, `D = burgersD`. -/
lemma burgersStep_form (φ : α → α) (hφ0 : φ 0 = 0) (ν : α) (u : ZMod N → α) (i : ZMod N) :
    burgersStep φ ν u i = hartenStep u (burgersC φ ν u) (burgersD φ ν u) i := by
  have hR := bP_mul_right hφ0 u (i - 1)
  simp only [sub_add_cancel] at hR
  simp only [burgersStep, hartenStep, burgersC, burgersD, bCorr_eq, sub_add_cancel]
  generalize bk (bCour ν u i) = K1
  generalize bk (bCour ν u (i - 1)) = K0
  by_cases h1 : 0 < bSpeed u i <;> by_cases h0 : 0 < bSpeed u (i - 1)
  · have hL := bP_mul_left hφ0 u i h1
    simp only [h1, h0, ↓reduceIte]
    rw [max_eq_left h0.le, min_eq_right h1.le, bCour_pos ν u (i - 1) h0]
    linear_combination K1 * hL
  · have hL := bP_mul_left hφ0 u i h1
    have hR' := hR h0
    simp only [h1, h0, ↓reduceIte]
    rw [max_eq_right (not_lt.mp h0), min_eq_right h1.le]
    linear_combination K1 * hL - K0 * hR'
  · simp only [h1, h0, ↓reduceIte]
    rw [max_eq_left h0.le, min_eq_left (not_lt.mp h1), bCour_pos ν u (i - 1) h0,
      bCour_npos ν u i h1]
    ring
  · have hR' := hR h0
    simp only [h1, h0, ↓reduceIte]
    rw [max_eq_right (not_lt.mp h0), min_eq_left (not_lt.mp h1), bCour_npos ν u i h1]
    linear_combination (-K0) * hR'

/-! ### The coefficient bounds -/

omit [IsStrictOrderedRing α] in
lemma phi_bounds {φ : α → α} {P : α} (hP0 : 0 ≤ P) (hneg : ∀ r ≤ 0, φ r = 0)
    (hpos : ∀ r, 0 < r → 0 ≤ φ r ∧ φ r ≤ P) (r : α) : 0 ≤ φ r ∧ φ r ≤ P := by
  rcases le_or_gt r 0 with h | h
  · rw [hneg r h]; exact ⟨le_rfl, hP0⟩
  · exact hpos r h

/-- With the symmetry, `p = φ(r)/r` lies in `[0, P]` for every `r`. -/
lemma p_bounds {φ : α → α} {P : α} (hP0 : 0 ≤ P) (hneg : ∀ r ≤ 0, φ r = 0)
    (hpos : ∀ r, 0 < r → 0 ≤ φ r ∧ φ r ≤ P) (hsym : ∀ r, 0 < r → φ r / r = φ r⁻¹) (r : α) :
    0 ≤ φ r / r ∧ φ r / r ≤ P := by
  rcases le_or_gt r 0 with h | h
  · rw [hneg r h, zero_div]; exact ⟨le_rfl, hP0⟩
  · rw [hsym r h]; exact hpos _ (inv_pos.mpr h)

lemma bk_bounds {c : α} (h0 : 0 ≤ c) (h1 : c ≤ 1) : 0 ≤ bk c ∧ bk c ≤ 1 / 8 := by
  unfold bk
  constructor
  · have := mul_nonneg h0 (sub_nonneg.mpr h1); linarith
  · nlinarith [sq_nonneg (2 * c - 1)]

/-- The algebraic core of the case where both neighbours' corrections land on one interface:
`x - k(x) f + k(w) f + k(y) q ≤ 1` for `0 ≤ x ≤ y ≤ νmax`, `0 ≤ w ≤ νmax`, `f, q ∈ [0, P]`,
`νmax ≤ 1 - P/8`, `0 ≤ P ≤ 2`. -/
lemma core_bound {P νmax x y w f q : α} (hP0 : 0 ≤ P) (hP : P ≤ 2) (hm : νmax ≤ 1 - P / 8)
    (hx0 : 0 ≤ x) (hxy : x ≤ y) (hy : y ≤ νmax) (hw0 : 0 ≤ w) (hw : w ≤ νmax)
    (hf0 : 0 ≤ f) (hf : f ≤ P) (hq0 : 0 ≤ q) (hq : q ≤ P) :
    x - bk x * f + bk w * f + bk y * q ≤ 1 := by
  have hν1 : νmax ≤ 1 := by linarith
  have hx1 : x ≤ 1 := by linarith
  obtain ⟨kx0, kx8⟩ := bk_bounds hx0 hx1
  obtain ⟨ky0, ky8⟩ := bk_bounds (hx0.trans hxy) (by linarith)
  obtain ⟨kw0, kw8⟩ := bk_bounds hw0 (by linarith)
  by_cases hx : x ≤ 1 / 2
  · have h1 : bk w * f ≤ 1 / 8 * f := mul_le_mul_of_nonneg_right kw8 hf0
    have h2 : bk y * q ≤ 1 / 8 * P := mul_le_mul ky8 hq hq0 (by norm_num)
    have h3 : (1 / 8 - bk x) * f ≤ (1 / 8 - bk x) * P :=
      mul_le_mul_of_nonneg_left hf (by linarith)
    have h4 : x + (1 / 8 - bk x) * P + 1 / 8 * P ≤ 1 := by
      have e1 := mul_nonneg (sub_nonneg.mpr hx1) (show (0 : α) ≤ 1 - P / 4 by linarith)
      have e2 := mul_nonneg hP0 (mul_nonneg hx0 (show (0 : α) ≤ 1 / 2 - x by linarith))
      unfold bk
      nlinarith [e1, e2]
    nlinarith [h1, h2, h3, h4]
  · have hx' : 1 / 2 < x := not_le.mp hx
    -- `k` decreases on `[1/2, 1]`: `k(x) - k(y) = (y - x)(x + y - 1)/2`.
    have kyx : bk y ≤ bk x := by
      have e := mul_nonneg (sub_nonneg.mpr hxy) (show (0 : α) ≤ x + y - 1 by linarith)
      unfold bk
      linarith [e]
    have h2 : bk y * q ≤ bk x * P := mul_le_mul kyx hq hq0 kx0
    by_cases hwx : bk w ≤ bk x
    · have h1 := mul_nonneg (sub_nonneg.mpr hwx) hf0
      -- `1 - x - k(x) P = (1 - x)(2 - P x)/2`.
      have h4 : x + bk x * P ≤ 1 := by
        have hPx : P * x ≤ P * 1 := mul_le_mul_of_nonneg_left hx1 hP0
        have e := mul_nonneg (sub_nonneg.mpr hx1) (show (0 : α) ≤ 2 - P * x by linarith)
        unfold bk
        linarith [e]
      linarith [h1, h2, h4]
    · have hwx' : bk x < bk w := not_le.mp hwx
      have h1 : (bk w - bk x) * f ≤ (bk w - bk x) * P :=
        mul_le_mul_of_nonneg_left hf (by linarith)
      have h4 : P * bk w ≤ P * (1 / 8) := mul_le_mul_of_nonneg_left kw8 hP0
      linarith [h1, h2, h4]

omit [NeZero N] in
/-- The sign-change case `s_{j-1} ≤ 0 < s_{j+1}`: the correction from `j-1` and the one from
`j+1` both land on interface `j`, and still `C_j + D_j ≤ 1`. -/
lemma burgers_two_sided {φ : α → α} {P νmax ν : α} (hP0 : 0 ≤ P) (hP : P ≤ 2)
    (hm : νmax ≤ 1 - P / 8) (hneg : ∀ r ≤ 0, φ r = 0) (hpos : ∀ r, 0 < r → 0 ≤ φ r ∧ φ r ≤ P)
    (hsym : ∀ r, 0 < r → φ r / r = φ r⁻¹) (h0 : 0 ≤ ν) (u : ZMod N → α)
    (hcfl : ∀ j, ν * |bSpeed u j| ≤ νmax) (j : ZMod N)
    (hm1 : ¬ 0 < bSpeed u (j - 1)) (hp1 : 0 < bSpeed u (j + 1)) :
    bCour ν u j - bk (bCour ν u j) * φ (bRatio u j) + bk (bCour ν u (j - 1)) * bP φ u (j - 1)
      + bk (bCour ν u (j + 1)) * bP φ u (j + 1) ≤ 1 := by
  have hν1 : νmax ≤ 1 := by linarith
  have hc : ∀ i, 0 ≤ bCour ν u i ∧ bCour ν u i ≤ νmax :=
    fun i => ⟨mul_nonneg h0 (abs_nonneg _), hcfl i⟩
  have hk : ∀ i, 0 ≤ bk (bCour ν u i) ∧ bk (bCour ν u i) ≤ 1 / 8 :=
    fun i => bk_bounds (hc i).1 (by linarith [(hc i).2])
  have hφb := phi_bounds hP0 hneg hpos
  have hpb : ∀ i, 0 ≤ bP φ u i ∧ bP φ u i ≤ P := fun i => p_bounds hP0 hneg hpos hsym _
  have hT : ∀ i, 0 ≤ bk (bCour ν u i) * bP φ u i ∧ bk (bCour ν u i) * bP φ u i ≤ P / 8 := by
    intro i
    refine ⟨mul_nonneg (hk i).1 (hpb i).1, ?_⟩
    have := mul_le_mul (hk i).2 (hpb i).2 (hpb i).1 (by norm_num)
    linarith
  have hA : bCour ν u j - bk (bCour ν u j) * φ (bRatio u j) ≤ bCour ν u j := by
    linarith [mul_nonneg (hk j).1 (hφb (bRatio u j)).1]
  -- If either neighbour's `p` vanishes, only one correction lands here.
  rcases le_or_gt (bRatio u (j - 1)) 0 with hr0 | hr0
  · have : bP φ u (j - 1) = 0 := by unfold bP; rw [hneg _ hr0, zero_div]
    rw [this, mul_zero]
    linarith [(hc j).2, (hT (j + 1)).2]
  rcases le_or_gt (bRatio u (j + 1)) 0 with hr2 | hr2
  · have : bP φ u (j + 1) = 0 := by unfold bP; rw [hneg _ hr2, zero_div]
    rw [this, mul_zero]
    linarith [(hc j).2, (hT (j - 1)).2]
  have er0 : bRatio u (j - 1) = (u (j + 1) - u j) / (u j - u (j - 1)) := by
    unfold bRatio; rw [if_neg hm1]; simp only [sub_add_cancel]
  have er2 : bRatio u (j + 1) = (u (j + 1) - u j) / (u (j + 1 + 1) - u (j + 1)) := by
    unfold bRatio; rw [if_pos hp1]; simp only [add_sub_cancel_right]
  rw [er0] at hr0
  rw [er2] at hr2
  have hs : bSpeed u (j + 1) - bSpeed u (j - 1) =
      ((u j - u (j - 1)) + 2 * (u (j + 1) - u j) + (u (j + 1 + 1) - u (j + 1))) / 2 := by
    unfold bSpeed; simp only [sub_add_cancel]; ring
  -- Both ratios positive and `s_{j+1} > s_{j-1}`: the three jumps are positive.
  have hpos3 : 0 < u (j + 1) - u j ∧ 0 < u j - u (j - 1) ∧ 0 < u (j + 1 + 1) - u (j + 1) := by
    have hle := not_lt.mp hm1
    rcases div_pos_iff.mp hr0 with ⟨h1, h2⟩ | ⟨h1, h2⟩
    · rcases div_pos_iff.mp hr2 with ⟨_, h4⟩ | ⟨h3, _⟩
      · exact ⟨h1, h2, h4⟩
      · linarith
    · rcases div_pos_iff.mp hr2 with ⟨h3, _⟩ | ⟨_, h4⟩
      · linarith
      · linarith
  obtain ⟨hb, ha, hd⟩ := hpos3
  by_cases h1 : 0 < bSpeed u j
  · -- `p_{j-1} = φ_j`, and `c_j ≤ c_{j+1}`.
    have erj : bRatio u j = (u j - u (j - 1)) / (u (j + 1) - u j) := by
      unfold bRatio; rw [if_pos h1]
    have hpL : bP φ u (j - 1) = φ (bRatio u j) := by
      unfold bP; rw [er0, hsym _ hr0, inv_div, erj]
    have hs2 : bSpeed u (j + 1) - bSpeed u j = ((u (j + 1) - u j) + (u (j + 1 + 1) - u (j + 1))) / 2 := by
      unfold bSpeed; ring
    have hxy : bCour ν u j ≤ bCour ν u (j + 1) := by
      rw [bCour_pos ν u j h1, bCour_pos ν u (j + 1) hp1]
      exact mul_le_mul_of_nonneg_left (by linarith) h0
    have := core_bound hP0 hP hm (hc j).1 hxy (hc (j + 1)).2 (hc (j - 1)).1 (hc (j - 1)).2
      (hφb (bRatio u j)).1 (hφb (bRatio u j)).2 (hpb (j + 1)).1 (hpb (j + 1)).2
    rw [hpL]
    linarith
  · -- `p_{j+1} = φ_j`, and `c_j ≤ c_{j-1}`.
    have erj : bRatio u j = (u (j + 1 + 1) - u (j + 1)) / (u (j + 1) - u j) := by
      unfold bRatio; rw [if_neg h1]
    have hpR : bP φ u (j + 1) = φ (bRatio u j) := by
      unfold bP; rw [er2, hsym _ hr2, inv_div, erj]
    have hs3 : bSpeed u j - bSpeed u (j - 1) = ((u j - u (j - 1)) + (u (j + 1) - u j)) / 2 := by
      unfold bSpeed; simp only [sub_add_cancel]; ring
    have hxy : bCour ν u j ≤ bCour ν u (j - 1) := by
      rw [bCour_npos ν u j h1, bCour_npos ν u (j - 1) hm1]
      have := mul_le_mul_of_nonneg_left (show bSpeed u (j - 1) ≤ bSpeed u j by linarith) h0
      linarith
    have := core_bound hP0 hP hm (hc j).1 hxy (hc (j - 1)).2 (hc (j + 1)).1 (hc (j + 1)).2
      (hφb (bRatio u j)).1 (hφb (bRatio u j)).2 (hpb (j - 1)).1 (hpb (j - 1)).2
    rw [hpR]
    linarith

omit [NeZero N] in
/-- **Harten's bounds for order-2 Burgers.** For a limiter with `φ = 0` on `r ≤ 0`,
`0 ≤ φ ≤ P` on `r > 0` and `φ(r)/r = φ(1/r)`, and `ν |s_j| ≤ νmax ≤ 1 - P/8` at every
interface: `0 ≤ C_j`, `0 ≤ D_j`, `C_j + D_j ≤ 1`. -/
lemma burgers_coeff_bounds {φ : α → α} {P νmax ν : α} (hP0 : 0 ≤ P) (hP : P ≤ 2)
    (hm : νmax ≤ 1 - P / 8)
    (hneg : ∀ r ≤ 0, φ r = 0) (hpos : ∀ r, 0 < r → 0 ≤ φ r ∧ φ r ≤ P)
    (hsym : ∀ r, 0 < r → φ r / r = φ r⁻¹) (h0 : 0 ≤ ν) (u : ZMod N → α)
    (hcfl : ∀ j, ν * |bSpeed u j| ≤ νmax) (j : ZMod N) :
    0 ≤ burgersC φ ν u j ∧ 0 ≤ burgersD φ ν u j ∧ burgersC φ ν u j + burgersD φ ν u j ≤ 1 := by
  have hν1 : νmax ≤ 1 := by linarith
  have hc : ∀ i, 0 ≤ bCour ν u i ∧ bCour ν u i ≤ νmax :=
    fun i => ⟨mul_nonneg h0 (abs_nonneg _), hcfl i⟩
  have hk : ∀ i, 0 ≤ bk (bCour ν u i) ∧ bk (bCour ν u i) ≤ 1 / 8 :=
    fun i => bk_bounds (hc i).1 (by linarith [(hc i).2])
  have hφb := phi_bounds hP0 hneg hpos
  have hpb : ∀ i, 0 ≤ bP φ u i ∧ bP φ u i ≤ P := fun i => p_bounds hP0 hneg hpos hsym _
  have hT : ∀ i, 0 ≤ bk (bCour ν u i) * bP φ u i ∧ bk (bCour ν u i) * bP φ u i ≤ P / 8 := by
    intro i
    refine ⟨mul_nonneg (hk i).1 (hpb i).1, ?_⟩
    have := mul_le_mul (hk i).2 (hpb i).2 (hpb i).1 (by norm_num)
    linarith
  -- `c - k(c) φ ≥ c² ≥ 0` (as `φ ≤ 2`) and `≤ c`.
  have hA : 0 ≤ bCour ν u j - bk (bCour ν u j) * φ (bRatio u j) ∧
      bCour ν u j - bk (bCour ν u j) * φ (bRatio u j) ≤ bCour ν u j := by
    obtain ⟨c0, c1⟩ := hc j
    obtain ⟨f0, f1⟩ := hφb (bRatio u j)
    constructor
    · have e := mul_nonneg (mul_nonneg c0 (show 0 ≤ 1 - bCour ν u j by linarith))
        (show 0 ≤ 2 - φ (bRatio u j) by linarith)
      unfold bk
      nlinarith [e, sq_nonneg (bCour ν u j)]
    · linarith [mul_nonneg (hk j).1 f0]
  unfold burgersC burgersD
  refine ⟨?_, ?_, ?_⟩
  · split_ifs <;> linarith [hA.1, (hT (j - 1)).1]
  · split_ifs <;> linarith [hA.1, (hT (j + 1)).1]
  · by_cases hm1 : 0 < bSpeed u (j - 1)
    · split_ifs <;> linarith [hA.1, hA.2, (hc j).2, (hT (j + 1)).1, (hT (j + 1)).2]
    · by_cases hp1 : 0 < bSpeed u (j + 1)
      · have key := burgers_two_sided hP0 hP hm hneg hpos hsym h0 u hcfl j hm1 hp1
        split_ifs <;> linarith [hA.1, (hT (j - 1)).1, (hT (j + 1)).1]
      · split_ifs <;> linarith [hA.1, hA.2, (hc j).2, (hT (j - 1)).1, (hT (j - 1)).2]

/-- **Every order-2 Burgers step with a limiter of the class is TVD.** If the conditions `K` on the
limiter imply `φ = 0` on `r ≤ 0`, `0 ≤ φ ≤ P` on `r > 0` and `φ(r)/r = φ(1/r)`, with
`0 ≤ P ≤ 2` and `νmax ≤ 1 - P/8`, then one PyClaw step with `ν |s_j| ≤ νmax` at every interface
does not raise TV (Harten's lemma, `harten_tvd`, on `burgersStep_form`). -/
theorem tvd_burgers_limiter_meaning {K : (α → α) → Prop} {P νmax : α} (hP0 : 0 ≤ P) (hP : P ≤ 2)
    (hm : νmax ≤ 1 - P / 8)
    (hK : ∀ φ, K φ → (∀ r ≤ 0, φ r = 0) ∧ (∀ r, 0 < r → 0 ≤ φ r ∧ φ r ≤ P) ∧
      ∀ r, 0 < r → φ r / r = φ r⁻¹)
    {φ : α → α} (hφ : K φ) {ν : α} (h0 : 0 ≤ ν) (u : ZMod N → α)
    (hcfl : ∀ j, ν * |bSpeed u j| ≤ νmax) :
    TV (burgersStep φ ν u) ≤ TV u := by
  obtain ⟨hneg, hpos, hsym⟩ := hK φ hφ
  have hb := burgers_coeff_bounds hP0 hP hm hneg hpos hsym h0 u hcfl
  have hform : burgersStep φ ν u = hartenStep u (burgersC φ ν u) (burgersD φ ν u) :=
    funext (burgersStep_form φ (hneg 0 le_rfl) ν u)
  rw [hform]
  exact harten_tvd u _ _ (fun j => (hb j).1) (fun j => (hb j).2.1) (fun j => (hb j).2.2)

/-! ### Minmod and MC -/

/-- Minmod, `max(0, min(1, r))` (tvd.py `minmod_limiter`). -/
def minmod (r : α) : α := max 0 (min 1 r)

/-- MC, `max(0, min(2r, (1+r)/2, 2))` (tvd.py `mc_limiter`). -/
def mc (r : α) : α := max 0 (min (min (2 * r) ((1 + r) / 2)) 2)

/-- Minmod is in the class with `P = 1`. -/
theorem minmod_class :
    (∀ r : α, r ≤ 0 → minmod r = 0) ∧ (∀ r : α, 0 < r → 0 ≤ minmod r ∧ minmod r ≤ 1) ∧
      ∀ r : α, 0 < r → minmod r / r = minmod r⁻¹ := by
  have e : ∀ s : α, 0 < s → minmod s = min 1 s :=
    fun s hs => max_eq_right (le_min zero_le_one hs.le)
  refine ⟨fun r h => max_eq_left (min_le_of_right_le h),
    fun r _ => ⟨le_max_left _ _, max_le zero_le_one (min_le_left _ _)⟩, fun r h => ?_⟩
  rw [e r h, e r⁻¹ (inv_pos.mpr h), ← min_div_div_right h.le, div_self h.ne', one_div, min_comm]

/-- MC is in the class with `P = 2`. -/
theorem mc_class :
    (∀ r : α, r ≤ 0 → mc r = 0) ∧ (∀ r : α, 0 < r → 0 ≤ mc r ∧ mc r ≤ 2) ∧
      ∀ r : α, 0 < r → mc r / r = mc r⁻¹ := by
  have e : ∀ s : α, 0 < s → mc s = min (min (2 * s) ((1 + s) / 2)) 2 :=
    fun s hs => max_eq_right (le_min (le_min (by linarith) (by linarith)) (by norm_num))
  refine ⟨fun r h => max_eq_left (min_le_of_left_le (min_le_of_left_le (by linarith))),
    fun r _ => ⟨le_max_left _ _, max_le (by norm_num) (min_le_right _ _)⟩, fun r h => ?_⟩
  have hr : r ≠ 0 := h.ne'
  have h1 : 2 * r / r = 2 := by field_simp
  have h2 : (1 + r) / 2 / r = (1 + r⁻¹) / 2 := by field_simp; ring
  have h3 : (2 : α) / r = 2 * r⁻¹ := div_eq_mul_inv _ _
  rw [e r h, e r⁻¹ (inv_pos.mpr h), ← min_div_div_right h.le, ← min_div_div_right h.le, h1, h2,
    h3, min_comm (min (2 : α) _), min_comm (2 : α), ← min_assoc]

/-- **Order-2 Burgers with minmod is TVD for `ν max_j |s_j| ≤ 7/8`.** -/
theorem tvd_burgers_minmod {ν : α} (h0 : 0 ≤ ν) (u : ZMod N → α)
    (hcfl : ∀ j, ν * |bSpeed u j| ≤ 7 / 8) : TV (burgersStep minmod ν u) ≤ TV u :=
  tvd_burgers_limiter_meaning (K := fun φ => φ = minmod) (P := 1) (by norm_num) (by norm_num)
    (by norm_num) (fun φ h => by subst h; exact minmod_class) rfl h0 u hcfl

/-- **Order-2 Burgers with MC is TVD for `ν max_j |s_j| ≤ 3/4`.** -/
theorem tvd_burgers_mc {ν : α} (h0 : 0 ≤ ν) (u : ZMod N → α)
    (hcfl : ∀ j, ν * |bSpeed u j| ≤ 3 / 4) : TV (burgersStep mc ν u) ≤ TV u :=
  tvd_burgers_limiter_meaning (K := fun φ => φ = mc) (P := 2) (by norm_num) (by norm_num)
    (by norm_num) (fun φ h => by subst h; exact mc_class) rfl h0 u hcfl

/-! ### Above the minmod bound: a step that raises TV

On `ZMod 4` over `ℚ`, `u = [-1/2, -1/2, -3/2, -2]` has `max |s_j| = 7/4`, so `ν = 18/35` gives
`ν max |s_j| = 9/10 > 7/8`, and one minmod step raises TV from 3 to 7411/2450. -/

/-- The data of the example. -/
def cexU (i : ZMod 4) : ℚ :=
  match i.val with
  | 0 => -1/2
  | 1 => -1/2
  | 2 => -3/2
  | _ => -2

lemma tv_zmod4 (u : ZMod 4 → ℚ) :
    TV u = |u (0 + 1) - u 0| + |u (1 + 1) - u 1| + |u (2 + 1) - u 2| + |u (3 + 1) - u 3| :=
  Fin.sum_univ_four (M := ℚ) (fun i : ZMod 4 => |u (i + 1) - u i|)

theorem minmod_above_bound_raises_tv :
    TV cexU = 3 ∧ TV (burgersStep minmod (18 / 35) cexU) = 7411 / 2450 := by
  have i01 : (0 : ZMod 4) - 1 = 3 := rfl
  have i11 : (1 : ZMod 4) - 1 = 0 := rfl
  have i21 : (2 : ZMod 4) - 1 = 1 := rfl
  have i31 : (3 : ZMod 4) - 1 = 2 := rfl
  have i0p : (0 : ZMod 4) + 1 = 1 := rfl
  have i1p : (1 : ZMod 4) + 1 = 2 := rfl
  have i2p : (2 : ZMod 4) + 1 = 3 := rfl
  have i3p : (3 : ZMod 4) + 1 = 0 := rfl
  have u0 : cexU 0 = -1/2 := rfl
  have u1 : cexU 1 = -1/2 := rfl
  have u2 : cexU 2 = -3/2 := rfl
  have u3 : cexU 3 = -2 := rfl
  constructor
  · rw [tv_zmod4, i0p, i1p, i2p, i3p, u0, u1, u2, u3]
    norm_num
  · rw [tv_zmod4, i0p, i1p, i2p, i3p]
    simp only [burgersStep, bCorr, bRatio, bSpeed, minmod, i01, i11, i21, i31, i0p, i1p, i2p, i3p,
      u0, u1, u2, u3]
    norm_num

end PhysVerify.BurgersOrder2
