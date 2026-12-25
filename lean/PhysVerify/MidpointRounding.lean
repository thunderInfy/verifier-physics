import PhysVerify.Rounded
import PhysVerify.MidpointProgram

/-!
# Energy drift of the implicit-midpoint oscillator in binary64

`midpointProg` keeps `H = (p² + w² q²)/2` exactly in real arithmetic. Here the same program runs
with every operation rounded to a nearest binary64 number (`RExec`), and `H`, evaluated exactly on
the computed states, drifts by at most `N * 2^-47 * H₀` in `N` steps:

* `midpoint_energy_drift`: the bound, no overflow and no zero divisor, for `N ≤ 2^45`;
* `midpoint_energy_drift_million`: at most `1e-8 * H₀` for every `N ≤ 10^6`;
* `midpoint_run_exists`: from every such start there is a rounded run (of every length).

Range: `h ∈ [2^-10, 1]`, `w ∈ [1/4, 4]`, `2^-20 ≤ H₀ ≤ 2^20`, with `h` and `w` doubles.

How the proof goes. With `u = 2^-53`, `s = h²w²`, and `T = √(2H)/w`, `R = √(2H)` (so `|q| ≤ T`,
`|p| ≤ R`), each lemma `eval_*` bounds the absolute error of one subexpression by a multiple of `u`.
`4 - s` cancels near `s = 4`, so its error is kept absolute. One step then moves `q` by at most
`11.25 u T` and `p` by at most `12.75 u R` from the exact step, which is a rotation of `(w q, p)`;
hence `H` moves by at most `49 u H` (`step_energy`). Subnormal results are covered by the additive
`2^-1075` of `IsNearest.abs_sub_le`, which is far below `u T` and `u R`.
-/

namespace PhysVerify
open Expr

/-- The oscillator energy `(p² + w² q²)/2`, evaluated exactly. -/
noncomputable def oscEnergy (env : ℕ → ℝ) : ℝ := (env 1 ^ 2 + env 3 ^ 2 * env 0 ^ 2) / 2

/-- The bound on the relative energy drift after `N` steps: `N * 2^-47 = 64 N 2^-53`. -/
noncomputable def driftBound (N : ℕ) : ℝ := N * (2 : ℝ) ^ (-47 : ℤ)

namespace MidpointRounding

/-- Unit roundoff of binary64. -/
noncomputable def u : ℝ := (2 : ℝ) ^ (-53 : ℤ)

lemma u_pos : 0 < u := by unfold u; positivity

lemma u_le : u ≤ 1 / 10 ^ 15 := by unfold u; norm_num [zpow_neg]

lemma eta_le : (2 : ℝ) ^ (-1075 : ℤ) ≤ u * (1 / 10 ^ 12) := by
  have h : (2 : ℝ) ^ (-1075 : ℤ) = u * 2 ^ (-1022 : ℤ) := by
    unfold u; rw [← zpow_add₀ two_ne_zero]; norm_num
  rw [h]
  refine mul_le_mul_of_nonneg_left ?_ u_pos.le
  calc (2 : ℝ) ^ (-1022 : ℤ) ≤ 2 ^ (-40 : ℤ) := zpow_le_zpow_right₀ (by norm_num) (by norm_num)
    _ ≤ 1 / 10 ^ 12 := by norm_num [zpow_neg]

/-! ### Error bookkeeping: `|computed - exact| ≤ E * u` -/

lemma weaken {d E E' : ℝ} (h : |d| ≤ E * u) (hE : E ≤ E') : |d| ≤ E' * u :=
  h.trans (mul_le_mul_of_nonneg_right hE u_pos.le)

lemma noOverflow_of_le {x : ℝ} (h : |x| ≤ 10 ^ 9) : NoOverflow x :=
  h.trans_lt <| by
    have e : (2 : ℝ) ^ 1024 = 2 ^ 54 * 2 ^ 970 := by rw [← pow_add]
    have h1 : (1 : ℝ) ≤ 2 ^ 970 := one_le_pow₀ (by norm_num)
    rw [e]
    generalize (2 : ℝ) ^ 970 = P at h1
    norm_num
    linarith

/-- One rounding, on top of an error `E * u` already there. `S` is the size of the quantity, used
to absorb the underflow term and the second-order terms. -/
lemma rnd {x y x₀ E M S : ℝ} (hn : IsNearest x y) (hx : |x - x₀| ≤ E * u) (hM : |x₀| ≤ M)
    (hS : 1 / 10 ^ 4 ≤ S) (hE : E ≤ 10 ^ 5 * S) (hF : M + S ≤ 10 ^ 9) :
    |y - x₀| ≤ (E + M + S / 10 ^ 6) * u ∧ NoOverflow x := by
  have hu := u_pos
  have hEu : E * u ≤ S / 10 ^ 10 := by
    calc E * u ≤ 10 ^ 5 * S * u := mul_le_mul_of_nonneg_right hE hu.le
      _ ≤ 10 ^ 5 * S * (1 / 10 ^ 15) := mul_le_mul_of_nonneg_left u_le (by linarith)
      _ = S / 10 ^ 10 := by ring
  have hxa : |x| ≤ M + S / 10 ^ 10 := by
    have := abs_add_le (x - x₀) x₀
    rw [sub_add_cancel] at this; linarith
  have h1 : |y - x| ≤ u * (|x| + 1 / 10 ^ 12) := by
    have h : |y - x| ≤ u * |x| + (2 : ℝ) ^ (-1075 : ℤ) := hn.abs_sub_le
    have h' := eta_le
    generalize (2 : ℝ) ^ (-1075 : ℤ) = η at h h'
    linarith
  have h2 : u * (|x| + 1 / 10 ^ 12) ≤ u * (M + S / 10 ^ 6) :=
    mul_le_mul_of_nonneg_left (by linarith) hu.le
  refine ⟨?_, noOverflow_of_le (by linarith)⟩
  have := abs_sub_le y x x₀
  calc |y - x₀| ≤ u * (M + S / 10 ^ 6) + E * u := by linarith
    _ = _ := by ring

lemma mul_err {a a₀ b b₀ Ea Eb Ma Mb : ℝ} (ha : |a - a₀| ≤ Ea * u) (hb : |b - b₀| ≤ Eb * u)
    (hMa : |a₀| ≤ Ma) (hMb : |b₀| ≤ Mb) (hEa : 0 ≤ Ea) (hEb : 0 ≤ Eb) :
    |a * b - a₀ * b₀| ≤ (Ea * Mb + Ma * Eb + Ea * Eb / 10 ^ 15) * u := by
  have hu := u_pos
  have e : a * b - a₀ * b₀ = (a - a₀) * b₀ + a₀ * (b - b₀) + (a - a₀) * (b - b₀) := by ring
  have h1 : |(a - a₀) * b₀| ≤ Ea * u * Mb := by
    rw [abs_mul]; exact mul_le_mul ha hMb (abs_nonneg _) (by positivity)
  have h2 : |a₀ * (b - b₀)| ≤ Ma * (Eb * u) := by
    rw [abs_mul]; exact mul_le_mul hMa hb (abs_nonneg _) ((abs_nonneg _).trans hMa)
  have h3 : |(a - a₀) * (b - b₀)| ≤ Ea * u * (Eb * u) := by
    rw [abs_mul]; exact mul_le_mul ha hb (abs_nonneg _) (by positivity)
  have h4 : Ea * u * (Eb * u) ≤ Ea * Eb * u * (1 / 10 ^ 15) := by
    rw [show Ea * u * (Eb * u) = Ea * Eb * u * u by ring]
    exact mul_le_mul_of_nonneg_left u_le (by positivity)
  rw [e]
  have h5 := abs_add_three ((a - a₀) * b₀) (a₀ * (b - b₀)) ((a - a₀) * (b - b₀))
  calc _ ≤ Ea * u * Mb + Ma * (Eb * u) + Ea * Eb * u * (1 / 10 ^ 15) := by linarith
    _ = _ := by ring

/-- A quotient whose exact value is `v₀` (`n₀ = d₀ v₀`), before its own rounding. -/
lemma div_err {n d d₀ v₀ En Ed K S : ℝ} (hn : |n - d₀ * v₀| ≤ En * u) (hd : |d - d₀| ≤ Ed * u)
    (hd₀ : 4 ≤ d₀) (hv : |v₀| ≤ S) (hS : 0 < S) (hEd : Ed ≤ 1000)
    (hK : En + Ed * S ≤ K * d₀) (hK0 : 0 ≤ K) (hKS : K ≤ 10 ^ 5 * S) :
    0 < d ∧ |n / d - v₀| ≤ (K + S / 1000) * u := by
  have hu := u_pos
  have hdu : Ed * u ≤ 1 / 10 ^ 12 := by
    calc Ed * u ≤ 1000 * (1 / 10 ^ 15) := mul_le_mul hEd u_le hu.le (by norm_num)
      _ = _ := by norm_num
  have hd1 : d₀ - 1 / 10 ^ 12 ≤ d := by have := (abs_le.mp hd).1; linarith
  have hd0 : 0 < d := by linarith
  refine ⟨hd0, ?_⟩
  have e : n / d - v₀ = ((n - d₀ * v₀) - v₀ * (d - d₀)) / d := by field_simp; ring
  rw [e, abs_div, abs_of_pos hd0, div_le_iff₀ hd0]
  have h1 : |v₀ * (d - d₀)| ≤ S * (Ed * u) := by
    rw [abs_mul]; exact mul_le_mul hv hd (abs_nonneg _) hS.le
  have h2 := abs_sub (n - d₀ * v₀) (v₀ * (d - d₀))
  have h3 : En + Ed * S ≤ (K + S / 1000) * d := by
    have : K * d₀ - K * (1 / 10 ^ 12) ≤ K * d := by
      rw [← mul_sub]; exact mul_le_mul_of_nonneg_left hd1 hK0
    have : S / 1000 * 3 ≤ S / 1000 * d := mul_le_mul_of_nonneg_left (by linarith) (by linarith)
    nlinarith
  calc _ ≤ En * u + S * (Ed * u) := by linarith
    _ = (En + Ed * S) * u := by ring
    _ ≤ (K + S / 1000) * d * u := mul_le_mul_of_nonneg_right h3 hu.le
    _ = _ := by ring

/-! ### The subexpressions of the program -/

/-- All conditions of a trace hold. -/
def AllOk (t : List Check) : Prop := ∀ c ∈ t, c.Ok

lemma allOk_nil : AllOk [] := by simp [AllOk]

lemma allOk_append {s t : List Check} (hs : AllOk s) (ht : AllOk t) : AllOk (s ++ t) :=
  List.forall_mem_append.mpr ⟨hs, ht⟩

lemma allOk_fits {x : ℝ} (h : NoOverflow x) : AllOk [.fits x] := by
  simpa [AllOk, Check.Ok] using h

lemma allOk_div {b x : ℝ} (hb : b ≠ 0) (h : NoOverflow x) : AllOk [.divisor b, .fits x] := by
  simpa [AllOk, Check.Ok] using ⟨hb, h⟩

lemma eval_four {env : ℕ → ℝ} {y : ℝ} {t : List Check} (h : REval env (.lit 4) y t) :
    y = 4 ∧ AllOk t := by
  obtain ⟨-, -, hn, rfl⟩ := h
  have h4 : (((4 : ℚ).num : ℝ) / ((4 : ℚ).den : ℝ)) = 4 := by norm_num
  rw [h4] at hn ⊢
  exact ⟨hn.eq_of_mem (by simpa using intCast_mem_F64 (m := 4) (by norm_num)),
    allOk_div (by norm_num) (noOverflow_of_le (by norm_num))⟩

lemma eval_sq {env : ℕ → ℝ} {i : ℕ} {x y : ℝ} {t : List Check} (hi : env i = x) (hx : x ∈ F64)
    (h0 : 0 ≤ x) (h4 : x ≤ 4) (h : REval env (.powi (.var i) 2) y t) :
    |y - x ^ 2| ≤ (x ^ 2 + 1 / 10 ^ 6) * u ∧ AllOk t := by
  obtain ⟨-, x', t₁, t₂, ⟨rfl, rfl⟩, hp, rfl⟩ := h
  rw [hi] at hp
  obtain ⟨r, tr, ⟨r0, tr0, ⟨rfl, rfl⟩, h1, rfl⟩, h2, rfl⟩ := (hp : RPow x (0 + 1 + 1) y _)
  rw [one_mul] at h1 ⊢
  obtain rfl := h1.eq_of_mem hx
  have hsq : r ^ 2 ≤ 16 := by nlinarith
  obtain ⟨hy, ho⟩ := rnd (x₀ := r ^ 2) (E := 0) (M := r ^ 2) (S := 1) h2
    (by rw [show r * r - r ^ 2 = 0 by ring]; simp) (abs_of_nonneg (by positivity)).le
    (by norm_num) (by norm_num) (by linarith)
  refine ⟨weaken hy (by linarith), ?_⟩
  have hr : NoOverflow r := noOverflow_of_le (by rw [abs_of_nonneg h0]; linarith)
  simpa using allOk_append (allOk_fits hr) (allOk_fits ho)

/-- The worst case over the step size, `x = h w`, of the coefficient of `u T` in the new `q`,
before its last rounding. -/
lemma key_q {x : ℝ} (h4 : x ≤ 4) :
    8 * x ^ 2 + 8 + 2 * |4 - x ^ 2| + 8 * x + 2 / 10 ^ 3 ≤ 101 / 10 * (4 + x ^ 2) := by
  rcases abs_cases (4 - x ^ 2) with ⟨e, _⟩ | ⟨e, _⟩ <;> rw [e]
  · nlinarith [sq_nonneg (x - 1)]
  · nlinarith

/-- The same for the new `p`. -/
lemma key_p (x : ℝ) :
    8 * x ^ 2 + 8 + 2 * |4 - x ^ 2| + 16 * x + 2 / 10 ^ 3 ≤ 23 / 2 * (4 + x ^ 2) := by
  rcases abs_cases (4 - x ^ 2) with ⟨e, _⟩ | ⟨e, _⟩ <;> rw [e]
  · nlinarith [sq_nonneg (x - 3 / 2)]
  · nlinarith [sq_nonneg (x - 16 / 3)]

/-- Both assignments end in `(x₁ + x₂) / d`, with exact value `v = (a₁ + a₂) / (4 + s)`. -/
lemma quotient {s A X K S x₁ x₂ a₁ a₂ n d v y : ℝ} (s0 : 0 ≤ s) (s16 : s ≤ 16)
    (A12 : A ≤ 12) (X64 : X ≤ 64)
    (e₁ : |x₁ - a₁| ≤ ((3 * s + 2 * A + 3 / 10 ^ 4) * S) * u)
    (e₂ : |x₂ - a₂| ≤ ((X + 1 / 10 ^ 3) * S) * u)
    (e₃ : |d - (4 + s)| ≤ (4 * s + 4 + 2 / 10 ^ 4) * u) (hv : |v| ≤ S)
    (hex : a₁ + a₂ = (4 + s) * v) (key : 8 * s + 8 + 2 * A + X + 2 / 10 ^ 3 ≤ K * (4 + s))
    (K0 : 0 ≤ K) (K12 : K ≤ 12) (hS : 1 / 10 ^ 4 ≤ S) (hS' : S ≤ 10 ^ 5)
    (hn : IsNearest (x₁ + x₂) n) (hy : IsNearest (n / d) y) :
    |y - v| ≤ ((K + 11 / 10) * S) * u ∧ NoOverflow (x₁ + x₂) ∧ d ≠ 0 ∧ NoOverflow (n / d) := by
  have S0 : 0 ≤ S := by linarith
  have hsS : s * S ≤ 16 * S := mul_le_mul_of_nonneg_right s16 S0
  have hAS : A * S ≤ 12 * S := mul_le_mul_of_nonneg_right A12 S0
  have hXS : X * S ≤ 64 * S := mul_le_mul_of_nonneg_right X64 S0
  have hKS : K * S ≤ 12 * S := mul_le_mul_of_nonneg_right K12 S0
  have hKS0 : 0 ≤ K * S := mul_nonneg K0 S0
  have hkey := mul_le_mul_of_nonneg_right key S0
  have es : |x₁ + x₂ - (4 + s) * v| ≤ ((3 * s + 2 * A + X + 13 / 10 ^ 4) * S) * u := by
    rw [← hex, show x₁ + x₂ - (a₁ + a₂) = (x₁ - a₁) + (x₂ - a₂) by ring]
    have := abs_add_le (x₁ - a₁) (x₂ - a₂)
    linarith
  obtain ⟨en, on⟩ := rnd (M := (4 + s) * S) (S := S) hn es
    (by rw [abs_mul, abs_of_nonneg (by linarith : (0 : ℝ) ≤ 4 + s)]
        exact mul_le_mul_of_nonneg_left hv (by linarith)) hS (by linarith) (by linarith)
  obtain ⟨hd, ed⟩ := div_err (K := K * S) (S := S) en e₃ (by linarith) hv (by linarith)
    (by linarith) (by linarith) hKS0 (by linarith)
  obtain ⟨ey, oy⟩ := rnd (S := S) hy ed hv hS (by linarith) (by linarith)
  exact ⟨weaken ey (by linarith), on, hd.ne', oy⟩

/-- The step size and frequency hypotheses, as they are used. -/
structure Par (env : ℕ → ℝ) (h w : ℝ) : Prop where
  eh : env 2 = h
  ew : env 3 = w
  hF : h ∈ F64
  wF : w ∈ F64
  h0 : 0 < h
  h1 : h ≤ 1
  w0 : 1 / 4 ≤ w
  w4 : w ≤ 4

namespace Par
variable {env : ℕ → ℝ} {h w : ℝ} (P : Par env h w)
include P

lemma a1 : h ^ 2 ≤ 1 := by have := P.h0; have := P.h1; nlinarith
lemma b16 : w ^ 2 ≤ 16 := by have := P.w0; have := P.w4; nlinarith
lemma s16 : h ^ 2 * w ^ 2 ≤ 16 := by
  have := P.a1; have := P.b16; nlinarith [sq_nonneg h, sq_nonneg w]

lemma s0 : 0 ≤ h ^ 2 * w ^ 2 := by have := P.h0; positivity
lemma sx : (h * w) ^ 2 = h ^ 2 * w ^ 2 := by have := P.h0; ring
lemma x4 : h * w ≤ 4 := by have := P.h0; have := P.h1; have := P.w0; have := P.w4; nlinarith
lemma A12 : |4 - h ^ 2 * w ^ 2| ≤ 12 := by
  have := P.s0; have := P.s16
  exact abs_le.mpr ⟨by linarith, by linarith⟩

/-- `h^2*w^2` -/
lemma eval_s {y : ℝ} {t : List Check}
    (H : REval env (.mul (.powi (.var 2) 2) (.powi (.var 3) 2)) y t) :
    |y - h ^ 2 * w ^ 2| ≤ (3 * (h ^ 2 * w ^ 2) + 1 / 10 ^ 4) * u ∧ AllOk t := by
  obtain ⟨x₁, t₁, x₂, t₂, H₁, H₂, hn, rfl⟩ := H
  have := P.h0; have := P.h1; have := P.w0; have := P.w4
  have a0 := sq_nonneg h; have b0 := sq_nonneg w
  have a1 := P.a1; have b16 := P.b16; have s16 := P.s16; have s0 : 0 ≤ h ^ 2 * w ^ 2 := by positivity
  obtain ⟨e₁, o₁⟩ := eval_sq P.eh P.hF (by linarith) (by linarith) H₁
  obtain ⟨e₂, o₂⟩ := eval_sq P.ew P.wF (by linarith) (by linarith) H₂
  have em := mul_err e₁ e₂ (abs_of_nonneg a0).le (abs_of_nonneg b0).le (by linarith) (by linarith)
  obtain ⟨hy, ho⟩ := rnd (E := 2 * (h ^ 2 * w ^ 2) + 5 / 10 ^ 5) (S := 1) hn
    (weaken em (by nlinarith)) (abs_of_nonneg s0).le (by norm_num) (by linarith) (by linarith)
  exact ⟨weaken hy (by linarith), allOk_append (allOk_append o₁ o₂) (allOk_fits ho)⟩

/-- `4 - h^2*w^2`: an absolute bound, since this difference cancels near `h w = 2` -/
lemma eval_A {y : ℝ} {t : List Check}
    (H : REval env (.sub (.lit 4) (.mul (.powi (.var 2) 2) (.powi (.var 3) 2))) y t) :
    |y - (4 - h ^ 2 * w ^ 2)| ≤
      (3 * (h ^ 2 * w ^ 2) + |4 - h ^ 2 * w ^ 2| + 2 / 10 ^ 4) * u ∧ AllOk t := by
  obtain ⟨x₁, t₁, x₂, t₂, H₁, H₂, hn, rfl⟩ := H
  obtain ⟨rfl, o₁⟩ := eval_four H₁
  obtain ⟨e₂, o₂⟩ := P.eval_s H₂
  have s16 := P.s16; have s0 : 0 ≤ h ^ 2 * w ^ 2 := by positivity
  have hA : |4 - h ^ 2 * w ^ 2| ≤ 12 := abs_le.mpr ⟨by linarith, by linarith⟩
  obtain ⟨hy, ho⟩ := rnd (x₀ := 4 - h ^ 2 * w ^ 2) (S := 1) hn
    (by rw [show 4 - x₂ - (4 - h ^ 2 * w ^ 2) = -(x₂ - h ^ 2 * w ^ 2) by ring, abs_neg]; exact e₂)
    le_rfl (by norm_num) (by linarith) (by linarith)
  exact ⟨weaken hy (by linarith), allOk_append (allOk_append o₁ o₂) (allOk_fits ho)⟩

/-- `4 + h^2*w^2` -/
lemma eval_D {y : ℝ} {t : List Check}
    (H : REval env (.add (.lit 4) (.mul (.powi (.var 2) 2) (.powi (.var 3) 2))) y t) :
    |y - (4 + h ^ 2 * w ^ 2)| ≤ (4 * (h ^ 2 * w ^ 2) + 4 + 2 / 10 ^ 4) * u ∧ AllOk t := by
  obtain ⟨x₁, t₁, x₂, t₂, H₁, H₂, hn, rfl⟩ := H
  obtain ⟨rfl, o₁⟩ := eval_four H₁
  obtain ⟨e₂, o₂⟩ := P.eval_s H₂
  have s16 := P.s16; have s0 : 0 ≤ h ^ 2 * w ^ 2 := by positivity
  obtain ⟨hy, ho⟩ := rnd (x₀ := 4 + h ^ 2 * w ^ 2) (S := 1) hn
    (by rw [show 4 + x₂ - (4 + h ^ 2 * w ^ 2) = x₂ - h ^ 2 * w ^ 2 by ring]; exact e₂)
    (abs_of_nonneg (by linarith)).le (by norm_num) (by linarith) (by linarith)
  exact ⟨weaken hy (by linarith), allOk_append (allOk_append o₁ o₂) (allOk_fits ho)⟩

/-- `(4 - h^2*w^2)*x` for a state variable `x` with `|x| ≤ S` -/
lemma eval_Ax {i : ℕ} {S y : ℝ} {t : List Check} (hx : |env i| ≤ S) (hS : 1 / 10 ^ 4 ≤ S)
    (hS' : S ≤ 10 ^ 5)
    (H : REval env
      (.mul (.sub (.lit 4) (.mul (.powi (.var 2) 2) (.powi (.var 3) 2))) (.var i)) y t) :
    |y - (4 - h ^ 2 * w ^ 2) * env i| ≤
      ((3 * (h ^ 2 * w ^ 2) + 2 * |4 - h ^ 2 * w ^ 2| + 3 / 10 ^ 4) * S) * u ∧ AllOk t := by
  obtain ⟨x₁, t₁, x₂, t₂, H₁, ⟨rfl, rfl⟩, hn, rfl⟩ := H
  obtain ⟨e₁, o₁⟩ := P.eval_A H₁
  have s16 := P.s16; have s0 : 0 ≤ h ^ 2 * w ^ 2 := by positivity
  have hA : |4 - h ^ 2 * w ^ 2| ≤ 12 := abs_le.mpr ⟨by linarith, by linarith⟩
  have hA0 := abs_nonneg (4 - h ^ 2 * w ^ 2)
  have em := mul_err e₁ (show |env i - env i| ≤ 0 * u by simp) le_rfl hx (by linarith) le_rfl
  have hAS : |4 - h ^ 2 * w ^ 2| * S ≤ 12 * S := mul_le_mul_of_nonneg_right hA (by linarith)
  have hsS : h ^ 2 * w ^ 2 * S ≤ 16 * S := mul_le_mul_of_nonneg_right s16 (by linarith)
  obtain ⟨hy, ho⟩ := rnd (M := |4 - h ^ 2 * w ^ 2| * S) (S := S) hn em
    (by rw [abs_mul]; exact mul_le_mul_of_nonneg_left hx hA0) hS (by nlinarith) (by linarith)
  exact ⟨weaken hy (by nlinarith), allOk_append (allOk_append o₁ allOk_nil) (allOk_fits ho)⟩

/-- `4*h` -/
lemma eval_4h {y : ℝ} {t : List Check} (H : REval env (.mul (.lit 4) (.var 2)) y t) :
    |y - 4 * h| ≤ (4 * h + 1 / 10 ^ 6) * u ∧ AllOk t := by
  obtain ⟨x₁, t₁, x₂, t₂, H₁, ⟨rfl, rfl⟩, hn, rfl⟩ := H
  obtain ⟨rfl, o₁⟩ := eval_four H₁
  rw [P.eh] at hn ⊢
  have := P.h0; have := P.h1
  obtain ⟨hy, ho⟩ := rnd (x₀ := 4 * h) (E := 0) (S := 1) hn (by simp)
    (abs_of_nonneg (by linarith)).le (by norm_num) (by norm_num) (by linarith)
  exact ⟨weaken hy (by linarith), allOk_append (allOk_append o₁ allOk_nil) (allOk_fits ho)⟩

/-- `4*h*p`, with `|p| ≤ w T` -/
lemma eval_4hp {T y : ℝ} {t : List Check} (hp : |env 1| ≤ w * T) (hT : 1 / 10 ^ 4 ≤ T)
    (hT' : T ≤ 10 ^ 4) (H : REval env (.mul (.mul (.lit 4) (.var 2)) (.var 1)) y t) :
    |y - 4 * h * env 1| ≤ ((8 * (h * w) + 1 / 10 ^ 5) * T) * u ∧ AllOk t := by
  obtain ⟨x₁, t₁, x₂, t₂, H₁, ⟨rfl, rfl⟩, hn, rfl⟩ := H
  obtain ⟨e₁, o₁⟩ := P.eval_4h H₁
  have h0 := P.h0; have h1 := P.h1; have w0 := P.w0; have w4 := P.w4
  have hR : w * T ≤ 4 * T := mul_le_mul_of_nonneg_right w4 (by linarith)
  have hR0 : 0 ≤ w * T := by positivity
  have hhR : h * (w * T) ≤ 4 * T := by nlinarith
  have em := mul_err e₁ (show |env 1 - env 1| ≤ 0 * u by simp)
    (abs_of_nonneg (by linarith : (0 : ℝ) ≤ 4 * h)).le hp (by linarith) le_rfl
  obtain ⟨hy, ho⟩ := rnd (M := 4 * h * (w * T)) (S := T) hn em
    (by rw [abs_mul, abs_of_nonneg (by linarith : (0 : ℝ) ≤ 4 * h)]
        exact mul_le_mul_of_nonneg_left hp (by linarith)) hT (by nlinarith) (by nlinarith)
  exact ⟨weaken hy (by nlinarith), allOk_append (allOk_append o₁ allOk_nil) (allOk_fits ho)⟩

/-- `4*h*w^2` -/
lemma eval_4hw2 {y : ℝ} {t : List Check}
    (H : REval env (.mul (.mul (.lit 4) (.var 2)) (.powi (.var 3) 2)) y t) :
    |y - 4 * h * w ^ 2| ≤ (12 * (h * w ^ 2) + 1 / 10 ^ 4) * u ∧ AllOk t := by
  obtain ⟨x₁, t₁, x₂, t₂, H₁, H₂, hn, rfl⟩ := H
  have h0 := P.h0; have h1 := P.h1; have w0 := P.w0; have w4 := P.w4
  have b0 := sq_nonneg w; have b16 := P.b16
  obtain ⟨e₁, o₁⟩ := P.eval_4h H₁
  obtain ⟨e₂, o₂⟩ := eval_sq P.ew P.wF (by linarith) (by linarith) H₂
  have c0 : 0 ≤ h * w ^ 2 := by positivity
  have c16 : h * w ^ 2 ≤ 16 := by nlinarith
  have em := mul_err e₁ e₂ (abs_of_nonneg (by linarith : (0 : ℝ) ≤ 4 * h)).le
    (abs_of_nonneg b0).le (by linarith) (by linarith)
  obtain ⟨hy, ho⟩ := rnd (E := 8 * (h * w ^ 2) + 5 / 10 ^ 5) (M := 4 * (h * w ^ 2)) (S := 1) hn
    (weaken em (by nlinarith)) (by rw [abs_of_nonneg (by positivity)]; linarith)
    (by norm_num) (by linarith) (by linarith)
  exact ⟨weaken hy (by linarith), allOk_append (allOk_append o₁ o₂) (allOk_fits ho)⟩

/-- `4*h*w^2*q`, with `|q| ≤ T` -/
lemma eval_4hw2q {T y : ℝ} {t : List Check} (hq : |env 0| ≤ T) (hT : 1 / 10 ^ 4 ≤ w * T)
    (hT' : T ≤ 10 ^ 4) (H : REval env
      (.mul (.mul (.mul (.lit 4) (.var 2)) (.powi (.var 3) 2)) (.var 0)) y t) :
    |y - 4 * h * w ^ 2 * env 0| ≤ ((16 * (h * w) + 1 / 10 ^ 3) * (w * T)) * u ∧ AllOk t := by
  obtain ⟨x₁, t₁, x₂, t₂, H₁, ⟨rfl, rfl⟩, hn, rfl⟩ := H
  obtain ⟨e₁, o₁⟩ := P.eval_4hw2 H₁
  have h0 := P.h0; have h1 := P.h1; have w0 := P.w0; have w4 := P.w4
  have hT0 : 0 ≤ T := (abs_nonneg _).trans hq
  have hR : T ≤ 4 * (w * T) := by nlinarith
  have hR4 : w * T ≤ 4 * T := mul_le_mul_of_nonneg_right w4 hT0
  have c0 : 0 ≤ h * w ^ 2 := by positivity
  have hx4 : h * w ≤ 4 := by nlinarith
  have hx0 : 0 ≤ h * w := by positivity
  have hc : h * w ^ 2 * T = h * w * (w * T) := by ring
  have hcR : h * w * (w * T) ≤ 4 * (w * T) := mul_le_mul_of_nonneg_right hx4 (by linarith)
  have em := mul_err e₁ (show |env 0 - env 0| ≤ 0 * u by simp)
    (abs_of_nonneg (by positivity : (0 : ℝ) ≤ 4 * h * w ^ 2)).le hq (by linarith) le_rfl
  obtain ⟨hy, ho⟩ := rnd (E := 12 * (h * w * (w * T)) + 1 / 10 ^ 4 * T)
    (M := 4 * (h * w * (w * T))) (S := w * T) hn
    (weaken em (by rw [← hc]; linarith))
    (by rw [abs_mul, abs_of_nonneg (by positivity : (0 : ℝ) ≤ 4 * h * w ^ 2), ← hc]
        have := mul_le_mul_of_nonneg_left hq (by positivity : (0 : ℝ) ≤ 4 * h * w ^ 2)
        linarith) hT (by linarith) (by linarith)
  exact ⟨weaken hy (by linarith), allOk_append (allOk_append o₁ allOk_nil) (allOk_fits ho)⟩

/-- The assignment to `qn`: `q₁` is the exact new `q`. -/
lemma eval_q {T q₁ y : ℝ} {t : List Check} (hq : |env 0| ≤ T) (hp : |env 1| ≤ w * T)
    (hT : 1 / 10 ^ 4 ≤ T) (hT' : T ≤ 10 ^ 4) (hq₁ : |q₁| ≤ T)
    (hex : (4 - h ^ 2 * w ^ 2) * env 0 + 4 * h * env 1 = (4 + h ^ 2 * w ^ 2) * q₁)
    (H : REval env (.div (.add (.mul (.sub (.lit 4) (.mul (.powi (.var 2) 2) (.powi (.var 3) 2)))
        (.var 0)) (.mul (.mul (.lit 4) (.var 2)) (.var 1)))
      (.add (.lit 4) (.mul (.powi (.var 2) 2) (.powi (.var 3) 2)))) y t) :
    |y - q₁| ≤ (45 / 4 * T) * u ∧ AllOk t := by
  obtain ⟨n, t₁, d, t₂, ⟨x₁, t₃, x₂, t₄, H₁, H₂, hn, rfl⟩, H₃, hy, rfl⟩ := H
  obtain ⟨e₁, o₁⟩ := P.eval_Ax hq hT (by linarith) H₁
  obtain ⟨e₂, o₂⟩ := P.eval_4hp hp hT hT' H₂
  obtain ⟨e₃, o₃⟩ := P.eval_D H₃
  have hx4 := P.x4
  obtain ⟨ey, on, hd, oy⟩ := quotient (X := 8 * (h * w)) (K := 101 / 10) P.s0 P.s16
    P.A12 (by linarith) e₁
    (weaken e₂ (mul_le_mul_of_nonneg_right (by linarith) (by linarith))) e₃ hq₁ hex
    (P.sx ▸ key_q hx4) (by norm_num) (by norm_num) hT (by linarith) hn hy
  exact ⟨weaken ey (by linarith), allOk_append (allOk_append
    (allOk_append (allOk_append o₁ o₂) (allOk_fits on)) o₃) (allOk_div hd oy)⟩

/-- The assignment to `p`: `p₁` is the exact new `p`. -/
lemma eval_p {T p₁ y : ℝ} {t : List Check} (hq : |env 0| ≤ T) (hp : |env 1| ≤ w * T)
    (hT : 1 / 10 ^ 4 ≤ w * T) (hT' : T ≤ 10 ^ 4) (hp₁ : |p₁| ≤ w * T)
    (hex : (4 - h ^ 2 * w ^ 2) * env 1 - 4 * h * w ^ 2 * env 0 = (4 + h ^ 2 * w ^ 2) * p₁)
    (H : REval env (.div (.sub (.mul (.sub (.lit 4) (.mul (.powi (.var 2) 2) (.powi (.var 3) 2)))
        (.var 1)) (.mul (.mul (.mul (.lit 4) (.var 2)) (.powi (.var 3) 2)) (.var 0)))
      (.add (.lit 4) (.mul (.powi (.var 2) 2) (.powi (.var 3) 2)))) y t) :
    |y - p₁| ≤ (51 / 4 * (w * T)) * u ∧ AllOk t := by
  obtain ⟨n, t₁, d, t₂, ⟨x₁, t₃, x₂, t₄, H₁, H₂, hn, rfl⟩, H₃, hy, rfl⟩ := H
  have hR4 : w * T ≤ 4 * T := mul_le_mul_of_nonneg_right P.w4 ((abs_nonneg _).trans hq)
  obtain ⟨e₁, o₁⟩ := P.eval_Ax hp hT (by linarith) H₁
  obtain ⟨e₂, o₂⟩ := P.eval_4hw2q hq hT hT' H₂
  obtain ⟨e₃, o₃⟩ := P.eval_D H₃
  have hx4 := P.x4
  have e₂' : |-x₂ - -(4 * h * w ^ 2 * env 0)| ≤
      ((16 * (h * w) + 1 / 10 ^ 3) * (w * T)) * u := by
    rw [neg_sub_neg, abs_sub_comm]; exact e₂
  rw [sub_eq_add_neg] at hn hex
  obtain ⟨ey, on, hd, oy⟩ := quotient (X := 16 * (h * w)) (K := 23 / 2) P.s0 P.s16
    P.A12 (by linarith) e₁ e₂' e₃ hp₁ hex
    (P.sx ▸ key_p (h * w)) (by norm_num) (by norm_num) hT (by linarith) hn hy
  rw [← sub_eq_add_neg] at on
  exact ⟨weaken ey (by linarith), allOk_append (allOk_append
    (allOk_append (allOk_append o₁ o₂) (allOk_fits on)) o₃) (allOk_div hd oy)⟩

end Par

/-! ### One step -/

/-- Errors of `12.75 u R` in `p` and `11.25 u R` in `w q` move the energy by at most `49 u H`. -/
lemma energy_perturb {R H p₁ Q₁ a b : ℝ} (hR0 : 0 ≤ R) (hR2 : R ^ 2 = 2 * H)
    (hrot : p₁ ^ 2 + Q₁ ^ 2 = 2 * H) (hp : |p₁| ≤ R) (hQ : |Q₁| ≤ R)
    (ea : |a - p₁| ≤ 51 / 4 * R * u) (eb : |b - Q₁| ≤ 45 / 4 * R * u) :
    |(a ^ 2 + b ^ 2) / 2 - H| ≤ 49 * u * H := by
  have hu := u_pos
  have e : (a ^ 2 + b ^ 2) / 2 - H = p₁ * (a - p₁) + Q₁ * (b - Q₁) +
      ((a - p₁) ^ 2 + (b - Q₁) ^ 2) / 2 := by
    linear_combination (1 / 2 : ℝ) * hrot
  have b1 : |p₁ * (a - p₁)| ≤ R * (51 / 4 * R * u) := by
    rw [abs_mul]; exact mul_le_mul hp ea (abs_nonneg _) hR0
  have b2 : |Q₁ * (b - Q₁)| ≤ R * (45 / 4 * R * u) := by
    rw [abs_mul]; exact mul_le_mul hQ eb (abs_nonneg _) hR0
  have b3 : (a - p₁) ^ 2 ≤ (51 / 4 * R * u) ^ 2 := sq_le_sq' (abs_le.mp ea).1 (abs_le.mp ea).2
  have b4 : (b - Q₁) ^ 2 ≤ (45 / 4 * R * u) ^ 2 := sq_le_sq' (abs_le.mp eb).1 (abs_le.mp eb).2
  have b5 : R ^ 2 * u * u ≤ R ^ 2 * u * (1 / 10 ^ 15) :=
    mul_le_mul_of_nonneg_left u_le (by positivity)
  have b6 : 0 ≤ R ^ 2 * u := by positivity
  have b7 : 49 * u * H = 49 / 2 * (R ^ 2 * u) := by rw [hR2]; ring
  have b8 := abs_add_three (p₁ * (a - p₁)) (Q₁ * (b - Q₁)) (((a - p₁) ^ 2 + (b - Q₁) ^ 2) / 2)
  rw [abs_of_nonneg (by positivity : 0 ≤ ((a - p₁) ^ 2 + (b - Q₁) ^ 2) / 2)] at b8
  rw [e, b7]
  linarith

/-- **One rounded step** changes the exactly evaluated energy by at most `49 u H`, without overflow
or a zero divisor. -/
lemma step_energy {env env' : ℕ → ℝ} {t : List Check} {h w : ℝ} (P : Par env h w)
    (hlo : (2 : ℝ) ^ (-21 : ℤ) ≤ oscEnergy env) (hhi : oscEnergy env ≤ 2 ^ (21 : ℕ))
    (hrun : RExec midpointProg env env' t) :
    |oscEnergy env' - oscEnergy env| ≤ 49 * u * oscEnergy env ∧ AllOk t := by
  have h0 := P.h0; have w0 := P.w0; have w4 := P.w4
  have hwpos : 0 < w := by linarith
  -- the scales R = √(2H) and T = R/w
  obtain ⟨H, hH⟩ : ∃ H, H = oscEnergy env := ⟨_, rfl⟩
  rw [← hH] at hlo hhi ⊢
  have hHval : env 1 ^ 2 + w ^ 2 * env 0 ^ 2 = 2 * H := by rw [hH, oscEnergy, P.ew]; ring
  norm_num [zpow_neg] at hlo hhi
  obtain ⟨T, hT0, hT2⟩ : ∃ T : ℝ, 0 ≤ T ∧ (w * T) ^ 2 = 2 * H :=
    ⟨√(2 * H) / w, by positivity, by
      rw [mul_div_cancel₀ _ hwpos.ne', Real.sq_sqrt (by linarith)]⟩
  have hR0 : 0 ≤ w * T := by positivity
  have hRlo : 9 / 10 ^ 4 ≤ w * T := by
    refine le_of_sq_le_sq ?_ hR0
    rw [hT2]; norm_num; linarith
  have hRhi : w * T ≤ 2100 := by
    refine le_of_sq_le_sq ?_ (by norm_num)
    rw [hT2]; norm_num; linarith
  have hTlo : 1 / 10 ^ 4 ≤ T := by nlinarith
  have hThi : T ≤ 10 ^ 4 := by nlinarith
  have hq : |env 0| ≤ T := by
    refine abs_le_of_sq_le_sq ?_ hT0
    have : w ^ 2 * env 0 ^ 2 ≤ w ^ 2 * T ^ 2 := by nlinarith [sq_nonneg (env 1)]
    exact le_of_mul_le_mul_left this (by positivity)
  have hp : |env 1| ≤ w * T := by
    refine abs_le_of_sq_le_sq ?_ hR0
    nlinarith [sq_nonneg (w * env 0)]
  -- the exact step, a rotation of (w q, p)
  have hD : 4 + h ^ 2 * w ^ 2 ≠ 0 := by positivity
  obtain ⟨q₁, hq₁⟩ : ∃ q₁, (4 - h ^ 2 * w ^ 2) * env 0 + 4 * h * env 1 =
      (4 + h ^ 2 * w ^ 2) * q₁ := ⟨_, (mul_div_cancel₀ _ hD).symm⟩
  obtain ⟨p₁, hp₁⟩ : ∃ p₁, (4 - h ^ 2 * w ^ 2) * env 1 - 4 * h * w ^ 2 * env 0 =
      (4 + h ^ 2 * w ^ 2) * p₁ := ⟨_, (mul_div_cancel₀ _ hD).symm⟩
  have hrot : p₁ ^ 2 + w ^ 2 * q₁ ^ 2 = 2 * H := by
    have hD2 : (4 + h ^ 2 * w ^ 2) ^ 2 ≠ 0 := pow_ne_zero 2 hD
    refine mul_left_cancel₀ hD2 ?_
    calc (4 + h ^ 2 * w ^ 2) ^ 2 * (p₁ ^ 2 + w ^ 2 * q₁ ^ 2)
        = ((4 + h ^ 2 * w ^ 2) * p₁) ^ 2 + w ^ 2 * ((4 + h ^ 2 * w ^ 2) * q₁) ^ 2 := by ring
      _ = (4 + h ^ 2 * w ^ 2) ^ 2 * (env 1 ^ 2 + w ^ 2 * env 0 ^ 2) := by
          rw [← hq₁, ← hp₁]; ring
      _ = _ := by rw [hHval]
  have hq₁T : |q₁| ≤ T := by
    refine abs_le_of_sq_le_sq ?_ hT0
    have : w ^ 2 * q₁ ^ 2 ≤ w ^ 2 * T ^ 2 := by nlinarith [sq_nonneg p₁]
    exact le_of_mul_le_mul_left this (by positivity)
  have hp₁T : |p₁| ≤ w * T := by
    refine abs_le_of_sq_le_sq ?_ hR0
    nlinarith [sq_nonneg (w * q₁)]
  -- the rounded step
  obtain ⟨y₁, t₁, _, H₁, ⟨y₂, t₂, _, H₂, ⟨y₃, t₃, _, ⟨hy₃, rfl⟩, ⟨rfl, rfl⟩, rfl⟩, rfl⟩, rfl⟩ := hrun
  have P₂ : Par (Function.update env 4 y₁) h w :=
    { P with eh := by simpa using P.eh, ew := by simpa using P.ew }
  obtain ⟨eq, oq⟩ := P.eval_q hq hp hTlo hThi hq₁T hq₁ H₁
  obtain ⟨ep, op⟩ := P₂.eval_p (T := T) (p₁ := p₁) (by simpa using hq) (by simpa using hp)
    (by linarith) hThi hp₁T (by simpa using hp₁) H₂
  have hy₃' : y₃ = y₁ := by simpa using hy₃
  subst hy₃'
  refine ⟨?_, allOk_append oq (allOk_append op (allOk_append allOk_nil allOk_nil))⟩
  have hH' : oscEnergy (Function.update (Function.update (Function.update env 4 y₃) 1 y₂) 0 y₃) =
      (y₂ ^ 2 + w ^ 2 * y₃ ^ 2) / 2 := by
    simp [oscEnergy, P.ew]
  rw [hH']
  rw [show w ^ 2 * y₃ ^ 2 = (w * y₃) ^ 2 by ring]
  refine energy_perturb hR0 hT2 (Q₁ := w * q₁) (by rw [mul_pow]; exact hrot) hp₁T ?_
    (ep.trans_eq (by ring)) ?_
  · rw [abs_mul, abs_of_pos hwpos]; exact mul_le_mul_of_nonneg_left hq₁T hwpos.le
  · rw [← mul_sub, abs_mul, abs_of_pos hwpos]
    exact (mul_le_mul_of_nonneg_left eq hwpos.le).trans_eq (by ring)

lemma driftBound_eq (N : ℕ) : driftBound N = 64 * N * u := by
  unfold driftBound u
  rw [show (-47 : ℤ) = 6 + -53 by norm_num, zpow_add₀ two_ne_zero]; norm_num; ring

end MidpointRounding

open MidpointRounding

/-! ### Many steps -/

/-- **Energy drift of the binary64 midpoint oscillator.** Let `z 0, z 1, …` be states of
`midpointProg` run with every operation rounded to a nearest binary64 number (`tr k` lists the
conditions on the operations of step `k`), where the step size `h = z 0 2` and the frequency
`w = z 0 3` are doubles, `h ∈ [2^-10, 1]`, `w ∈ [1/4, 4]`, and the initial energy is in
`[2^-20, 2^20]`. Then for every `N ≤ 2^45`:

* the exactly evaluated energy satisfies `|H(z_N) - H(z_0)| ≤ N 2^-47 H(z_0)`;
* in all `N` steps no operation overflows and no divisor is zero.

The initial `q` and `p` may be any reals; doubles are a special case. -/
theorem midpoint_energy_drift (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (N : ℕ)
    (hhF : z 0 2 ∈ F64) (hwF : z 0 3 ∈ F64)
    (hh : z 0 2 ∈ Set.Icc ((2 : ℝ) ^ (-10 : ℤ)) 1) (hw : z 0 3 ∈ Set.Icc (1 / 4 : ℝ) 4)
    (hH : oscEnergy (z 0) ∈ Set.Icc ((2 : ℝ) ^ (-20 : ℤ)) (2 ^ 20))
    (hrun : ∀ k < N, RExec midpointProg (z k) (z (k + 1)) (tr k)) (hN : N ≤ 2 ^ 45) :
    |oscEnergy (z N) - oscEnergy (z 0)| ≤ driftBound N * oscEnergy (z 0) ∧
      ∀ k < N, ∀ c ∈ tr k, c.Ok := by
  suffices h : (z N 2 = z 0 2 ∧ z N 3 = z 0 3) ∧
      |oscEnergy (z N) - oscEnergy (z 0)| ≤ driftBound N * oscEnergy (z 0) ∧
      ∀ k < N, ∀ c ∈ tr k, c.Ok from h.2
  have hh0 : 0 < z 0 2 := lt_of_lt_of_le (by positivity) hh.1
  obtain ⟨hHlo, hHhi⟩ := hH
  induction N with
  | zero => simp [driftBound]
  | succ N ih =>
    obtain ⟨⟨e2, e3⟩, hd, hok⟩ := ih (fun k hk => hrun k (by omega)) (by omega)
    have hstep := hrun N (by omega)
    have P : Par (z N) (z 0 2) (z 0 3) := ⟨e2, e3, hhF, hwF, hh0, hh.2, hw.1, hw.2⟩
    have hu := u_pos
    have hH0 : 0 < oscEnergy (z 0) := lt_of_lt_of_le (by positivity) hHlo
    -- the drift so far is at most H₀/4
    have hquart : driftBound N ≤ 1 / 4 := by
      have h' : (N : ℝ) ≤ 2 ^ 45 := by exact_mod_cast (by omega : N ≤ 2 ^ 45)
      calc driftBound N ≤ 2 ^ 45 * (2 : ℝ) ^ (-47 : ℤ) := by unfold driftBound; gcongr
        _ = 1 / 4 := by norm_num [zpow_neg]
    have hq : driftBound N * oscEnergy (z 0) ≤ 1 / 4 * oscEnergy (z 0) :=
      mul_le_mul_of_nonneg_right hquart hH0.le
    obtain ⟨hl, hr⟩ := abs_le.mp (hd.trans hq)
    have hlo : (2 : ℝ) ^ (-21 : ℤ) ≤ oscEnergy (z N) := by
      have : (2 : ℝ) ^ (-20 : ℤ) = 2 * 2 ^ (-21 : ℤ) := by norm_num [zpow_neg]
      have : (0 : ℝ) < 2 ^ (-21 : ℤ) := by positivity
      linarith
    have hhi : oscEnergy (z N) ≤ 2 ^ (21 : ℕ) := by
      have : (2 : ℝ) ^ 21 = 2 * 2 ^ 20 := by norm_num
      linarith
    obtain ⟨hs, ho⟩ := step_energy P hlo hhi hstep
    refine ⟨⟨?_, ?_⟩, ?_, ?_⟩
    · rw [hstep.of_not_mem (by simp [midpointProg]), e2]
    · rw [hstep.of_not_mem (by simp [midpointProg]), e3]
    · have h1 : 49 * u * oscEnergy (z N) ≤ 64 * u * oscEnergy (z 0) := by
        have : 49 * u * oscEnergy (z N) ≤ 49 * u * (5 / 4 * oscEnergy (z 0)) :=
          mul_le_mul_of_nonneg_left (by linarith) (by positivity)
        have : 0 < u * oscEnergy (z 0) := by positivity
        linarith
      have h2 := abs_sub_le (oscEnergy (z (N + 1))) (oscEnergy (z N)) (oscEnergy (z 0))
      rw [driftBound_eq] at hd ⊢
      push_cast
      calc _ ≤ 64 * u * oscEnergy (z 0) + 64 * N * u * oscEnergy (z 0) := by linarith
        _ = _ := by ring
    · intro k hk
      rcases Nat.lt_succ_iff_lt_or_eq.mp hk with h | rfl
      · exact hok k h
      · exact ho

/-- `eps(10^6) = 10^6 * 2^-47 ≤ 1e-8` (it is about `7.1e-9`). -/
theorem driftBound_million : driftBound (10 ^ 6) ≤ 1 / 10 ^ 8 := by
  norm_num [driftBound, zpow_neg]

/-- **A million steps**: under the hypotheses of `midpoint_energy_drift`, the energy stays within
`1e-8 H(z_0)` of its initial value for every `N ≤ 10^6`. -/
theorem midpoint_energy_drift_million (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (N : ℕ)
    (hhF : z 0 2 ∈ F64) (hwF : z 0 3 ∈ F64)
    (hh : z 0 2 ∈ Set.Icc ((2 : ℝ) ^ (-10 : ℤ)) 1) (hw : z 0 3 ∈ Set.Icc (1 / 4 : ℝ) 4)
    (hH : oscEnergy (z 0) ∈ Set.Icc ((2 : ℝ) ^ (-20 : ℤ)) (2 ^ 20))
    (hrun : ∀ k < N, RExec midpointProg (z k) (z (k + 1)) (tr k)) (hN : N ≤ 10 ^ 6) :
    |oscEnergy (z N) - oscEnergy (z 0)| ≤ 1 / 10 ^ 8 * oscEnergy (z 0) ∧
      ∀ k < N, ∀ c ∈ tr k, c.Ok := by
  obtain ⟨h, hok⟩ := midpoint_energy_drift z tr N hhF hwF hh hw hH hrun (hN.trans (by norm_num))
  refine ⟨h.trans (mul_le_mul_of_nonneg_right ?_ (le_trans (by positivity) hH.1)), hok⟩
  refine le_trans ?_ driftBound_million
  unfold driftBound
  have : (N : ℝ) ≤ ((10 ^ 6 : ℕ) : ℝ) := by exact_mod_cast hN
  gcongr

/-- **Runs exist**: from every environment there is an endless rounded run of `midpointProg`, so
the theorems above are about something. (Its first `2^45` steps pass every check, by
`midpoint_energy_drift`, if the start is in range.) -/
theorem midpoint_run_exists (env : ℕ → ℝ) :
    ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧
      ∀ k, RExec midpointProg (z k) (z (k + 1)) (tr k) := by
  have h4 : (((4 : ℚ).num : ℝ) ∈ F64) ∧ (((4 : ℚ).den : ℝ) ∈ F64) :=
    ⟨by simpa using intCast_mem_F64 (m := 4) (by norm_num),
      by simpa using intCast_mem_F64 (m := 1) (by norm_num)⟩
  refine RExec.exists_run midpointProg ?_ env
  simp only [midpointProg, List.mem_cons, List.not_mem_nil, or_false, forall_eq_or_imp, forall_eq,
    Expr.Roundable]
  exact ⟨by simpa using h4, by simpa using h4, trivial⟩

end PhysVerify
