import PhysVerify.Kernel
import Mathlib.Algebra.Order.Round
import Mathlib.Data.Int.Log

/-!
# Rounded (binary64) execution of straight-line kernels

A small definition of what a program does in binary64 with rounding to nearest, as a relation on
real numbers. No floating-point library is used. Signed zeros, infinities and NaNs are not
modelled: the relation speaks of the real values only, and says separately (`Check`) whether an
operation left the range in which that is the whole story.

* `F64`: the reals `m * 2^e` with integers `|m| < 2^53`, `e ≥ -1074` (normal and subnormal
  numbers, and zero). It has NO largest element.
* `IsNearest x y`: `y` is an element of `F64` nearest to `x`. At a tie either neighbour is allowed,
  so a theorem about the relation holds for every tie rule.
* `NoOverflow x`: the exact result `x` rounds to a finite double. This is a condition of its own
  because the nearest element of a format that stops at the largest double would silently
  saturate there, where IEEE 754 gives an infinity: a theorem about that format would describe
  the wrong arithmetic.
* `REval`, `RExec`: `Expr.eval` and `exec` with one rounding per operation, in the order of the C
  that `physverify/kernel_c.py` prints (`kernel.fvalue` mirrors it). They return, with the value,
  the list of conditions (`Check`) the operations need. A run in which a condition fails is still
  a run, so "every check of every run holds" is a statement with content.

Proved here: `exists_isNearest`, `IsNearest.eq_of_mem`, `IsNearest.abs_sub_le`
(`|y - x| ≤ 2^-53 |x| + 2^-1075`), and `RExec.exists_run` (runs of any length exist).
-/

namespace PhysVerify

/-! ### The format and rounding to nearest -/

/-- `{ m * 2^e : |m| < 2^53, e ≥ -1074 }`: the finite binary64 numbers, with no upper limit on the
exponent (see `NoOverflow`). -/
def F64 : Set ℝ := {x | ∃ m e : ℤ, |m| < 2 ^ 53 ∧ -1074 ≤ e ∧ x = m * (2 : ℝ) ^ e}

/-- `y` is a nearest element of `F64` to `x` (any tie rule). -/
def IsNearest (x y : ℝ) : Prop := y ∈ F64 ∧ ∀ z ∈ F64, |y - x| ≤ |z - x|

/-- The exact result `x` does not overflow: it is below the midpoint `2^1024 - 2^970` between the
largest double and `2^1024`, from which on IEEE 754 rounding to nearest gives an infinity. It is
separate from `F64`, which has no largest element: otherwise "nearest" would saturate at the
largest double, which is not what the hardware does. -/
def NoOverflow (x : ℝ) : Prop := |x| < 2 ^ 1024 - 2 ^ 970

lemma intCast_mem_F64 {m : ℤ} (hm : |m| < 2 ^ 53) : (m : ℝ) ∈ F64 :=
  ⟨m, 0, hm, by norm_num, by simp⟩

lemma zero_mem_F64 : (0 : ℝ) ∈ F64 := by
  simpa using intCast_mem_F64 (m := 0) (by norm_num)

/-- Rounding an element of the format gives that element. -/
theorem IsNearest.eq_of_mem {x y : ℝ} (h : IsNearest x y) (hx : x ∈ F64) : y = x := by
  have := h.2 x hx
  simp only [sub_self, abs_zero] at this
  exact sub_eq_zero.mp (abs_nonpos_iff.mp this)

/-- Every real has a nearest element, and that one satisfies the error bound. -/
lemma exists_isNearest_bound (x : ℝ) :
    ∃ y, IsNearest x y ∧ |y - x| ≤ (2 : ℝ) ^ (-53 : ℤ) * |x| + (2 : ℝ) ^ (-1075 : ℤ) := by
  rcases eq_or_ne x 0 with rfl | hx
  · refine ⟨0, ⟨zero_mem_F64, fun z _ => by simp⟩, ?_⟩
    simp only [sub_self, abs_zero, mul_zero, zero_add]
    positivity
  have h2 : (2 : ℝ) ≠ 0 := two_ne_zero
  have hx' : 0 < |x| := abs_pos.mpr hx
  -- 2^L ≤ |x| < 2^(L+1)
  obtain ⟨L, hL1, hL2⟩ : ∃ L : ℤ, (2 : ℝ) ^ L ≤ |x| ∧ |x| < (2 : ℝ) ^ (L + 1) :=
    ⟨Int.log 2 |x|, by exact_mod_cast Int.zpow_log_le_self (b := 2) (by norm_num) hx',
      by exact_mod_cast Int.lt_zpow_succ_log_self (b := 2) (by norm_num) |x|⟩
  -- the exponent of the grid around x
  obtain ⟨e, he1, he2, he3⟩ : ∃ e : ℤ, -1074 ≤ e ∧ L - 52 ≤ e ∧ (e = -1074 ∨ e = L - 52) := by
    rcases le_total (L - 52) (-1074) with h | h
    · exact ⟨-1074, le_rfl, h, .inl rfl⟩
    · exact ⟨L - 52, h, le_rfl, .inr rfl⟩
  have hc : (0 : ℝ) < 2 ^ e := by positivity
  set c : ℝ := 2 ^ e with hcdef
  have hxc : x = x / c * c := by field_simp
  have hdist : ∀ m : ℤ, |(m : ℝ) * c - x| = |x / c - m| * c := fun m => by
    rw [abs_sub_comm, ← abs_of_pos hc, ← abs_mul, abs_of_pos hc, sub_mul, ← hxc]
  have hround : ∀ m : ℤ, |(round (x / c) : ℝ) * c - x| ≤ |(m : ℝ) * c - x| := fun m => by
    rw [hdist, hdist]
    exact mul_le_mul_of_nonneg_right (round_le _ _) hc.le
  have h53 : (2 : ℝ) ^ (e + 53) = 2 ^ (53 : ℕ) * c := by
    rw [zpow_add₀ h2, mul_comm]; norm_cast
  have h52 : (2 : ℝ) ^ (e + 52) = 2 ^ (52 : ℕ) * c := by
    rw [zpow_add₀ h2, mul_comm]; norm_cast
  have hxlt : |x / c| < 2 ^ 53 := by
    rw [abs_div, abs_of_pos hc, div_lt_iff₀ hc, ← h53]
    exact hL2.trans_le (zpow_le_zpow_right₀ (by norm_num) (by omega))
  -- the rounded mantissa is at most 2^53, and 2^53 itself is representable one exponent up
  have hmem : (round (x / c) : ℝ) * c ∈ F64 := by
    obtain ⟨hlo, hhi⟩ := abs_lt.mp hxlt
    have h1 : round (x / c) ≤ 2 ^ 53 := by
      have := round_le_add_half (x / c)
      have h' : (round (x / c) : ℝ) < ((2 ^ 53 + 1 : ℤ) : ℝ) := by push_cast; linarith
      have := Int.cast_lt.mp h'; omega
    have h1' : -2 ^ 53 ≤ round (x / c) := by
      have := sub_half_lt_round (x / c)
      have h' : ((-2 ^ 53 - 1 : ℤ) : ℝ) < (round (x / c) : ℝ) := by push_cast; linarith
      have := Int.cast_lt.mp h'; omega
    have hsucc : (2 : ℝ) ^ (e + 1) = c * 2 := by rw [zpow_add₀ h2, zpow_one]
    rcases h1.lt_or_eq with h | h
    · rcases h1'.lt_or_eq with h' | h'
      · exact ⟨_, e, abs_lt.mpr ⟨h', h⟩, he1, rfl⟩
      · refine ⟨-2 ^ 52, e + 1, by norm_num, by omega, ?_⟩
        rw [← h', hsucc]; push_cast; ring
    · refine ⟨2 ^ 52, e + 1, by norm_num, by omega, ?_⟩
      rw [h, hsucc]; push_cast; ring
  refine ⟨round (x / c) * c, ⟨hmem, ?_⟩, ?_⟩
  · rintro z ⟨m, f, hm, hf, rfl⟩
    rcases le_or_gt e f with hef | hef
    · -- z is on the grid of x
      have : (m : ℝ) * 2 ^ f = ((m * 2 ^ (f - e).toNat : ℤ) : ℝ) * c := by
        push_cast
        rw [mul_assoc, ← zpow_natCast (2 : ℝ), Int.toNat_of_nonneg (by omega), hcdef,
          ← zpow_add₀ h2]
        congr 2; ring
      rw [this]; exact hround _
    · -- z is finer than the grid, hence below 2^(e+52) ≤ |x|, which is on the grid
      have heL : e = L - 52 := by omega
      have hz : |(m : ℝ) * 2 ^ f| ≤ 2 ^ (52 : ℕ) * c := by
        rw [← h52, abs_mul, abs_of_pos (by positivity : (0 : ℝ) < 2 ^ f)]
        have h' : |(m : ℝ)| ≤ 2 ^ (53 : ℕ) := by exact_mod_cast hm.le
        calc |(m : ℝ)| * 2 ^ f ≤ 2 ^ (53 : ℕ) * 2 ^ f := by gcongr
          _ = (2 : ℝ) ^ (f + 53) := by rw [zpow_add₀ h2, mul_comm]; norm_cast
          _ ≤ 2 ^ (e + 52) := zpow_le_zpow_right₀ (by norm_num) (by omega)
      have hxb : 2 ^ (52 : ℕ) * c ≤ |x| := by
        rw [← h52, show e + 52 = L by omega]; exact hL1
      have htri : |x| - |(m : ℝ) * 2 ^ f| ≤ |(m : ℝ) * 2 ^ f - x| := by
        rw [abs_sub_comm]; exact abs_sub_abs_le_abs_sub _ _
      rcases le_total 0 x with h0 | h0
      · refine (hround (2 ^ 52)).trans ?_
        rw [abs_of_nonneg h0] at hxb htri
        push_cast
        rw [abs_of_nonpos (by linarith)]
        linarith
      · refine (hround (-2 ^ 52)).trans ?_
        rw [abs_of_nonpos h0] at hxb htri
        push_cast
        rw [abs_of_nonneg (by linarith)]
        linarith
  · -- half a grid step
    rw [hdist]
    have h1 : |x / c - round (x / c)| * c ≤ 1 / 2 * c :=
      mul_le_mul_of_nonneg_right (abs_sub_round _) hc.le
    refine h1.trans ?_
    have hhalf : 1 / 2 * c = (2 : ℝ) ^ (e - 1) := by rw [zpow_sub₀ h2, zpow_one]; ring
    rw [hhalf]
    rcases he3 with h | h
    · have : (0 : ℝ) ≤ 2 ^ (-53 : ℤ) * |x| := by positivity
      rw [show e - 1 = -1075 by omega]; linarith
    · have : (2 : ℝ) ^ (e - 1) = 2 ^ (-53 : ℤ) * 2 ^ L := by
        rw [← zpow_add₀ h2]; congr 1; omega
      have h3 : (2 : ℝ) ^ (-53 : ℤ) * 2 ^ L ≤ 2 ^ (-53 : ℤ) * |x| := by gcongr
      have h4 : (0 : ℝ) < 2 ^ (-1075 : ℤ) := by positivity
      linarith

/-- Every real has a nearest element of the format. -/
theorem exists_isNearest (x : ℝ) : ∃ y, IsNearest x y :=
  let ⟨y, h, _⟩ := exists_isNearest_bound x
  ⟨y, h⟩

/-- The error of one rounding: relative `2^-53`, plus `2^-1075` for subnormal results. -/
theorem IsNearest.abs_sub_le {x y : ℝ} (h : IsNearest x y) :
    |y - x| ≤ (2 : ℝ) ^ (-53 : ℤ) * |x| + (2 : ℝ) ^ (-1075 : ℤ) :=
  let ⟨y₀, h₀, hb⟩ := exists_isNearest_bound x
  (h.2 y₀ h₀.1).trans hb

/-! ### Rounded evaluation -/

/-- What one operation needs for the real-number model to describe binary64. -/
inductive Check
  /-- the exact result `x`, about to be rounded, does not overflow -/
  | fits (x : ℝ)
  /-- the (rounded) divisor `b` is not zero -/
  | divisor (b : ℝ)

/-- The condition holds. -/
def Check.Ok : Check → Prop
  | .fits x => NoOverflow x
  | .divisor b => b ≠ 0

/-- `r = 1; repeat n times: r = round(r * a)`, the loop `kp_ipow` of the C prelude. The first
product `1 * a` is rounded like the others. -/
def RPow (a : ℝ) : ℕ → ℝ → List Check → Prop
  | 0, y, t => y = 1 ∧ t = []
  | n + 1, y, t => ∃ r tr, RPow a n r tr ∧ IsNearest (r * a) y ∧ t = tr ++ [.fits (r * a)]

/-- `REval env e y t`: evaluating `e` with one rounding per operation can give `y`, and `t` lists
the conditions its operations need. Negation is exact. A literal `n/d` is the rounded quotient of
the doubles `n` and `d`. A zero divisor does not block the relation; it shows as a failed check
(the value is then meaningless). Anything the C printer refuses, or prints differently, has no
rule here: `π`, `sqrt`, real powers, transcendental functions, and negative integer powers. -/
def REval (env : ℕ → ℝ) : Expr → ℝ → List Check → Prop
  | .var i, y, t => y = env i ∧ t = []
  | .lit q, y, t => (q.num : ℝ) ∈ F64 ∧ (q.den : ℝ) ∈ F64 ∧ IsNearest ((q.num : ℝ) / q.den) y ∧
      t = [.divisor q.den, .fits ((q.num : ℝ) / q.den)]
  | .neg a, y, t => ∃ x, REval env a x t ∧ y = -x
  | .add a b, y, t => ∃ x₁ t₁ x₂ t₂, REval env a x₁ t₁ ∧ REval env b x₂ t₂ ∧
      IsNearest (x₁ + x₂) y ∧ t = t₁ ++ t₂ ++ [.fits (x₁ + x₂)]
  | .sub a b, y, t => ∃ x₁ t₁ x₂ t₂, REval env a x₁ t₁ ∧ REval env b x₂ t₂ ∧
      IsNearest (x₁ - x₂) y ∧ t = t₁ ++ t₂ ++ [.fits (x₁ - x₂)]
  | .mul a b, y, t => ∃ x₁ t₁ x₂ t₂, REval env a x₁ t₁ ∧ REval env b x₂ t₂ ∧
      IsNearest (x₁ * x₂) y ∧ t = t₁ ++ t₂ ++ [.fits (x₁ * x₂)]
  | .div a b, y, t => ∃ x₁ t₁ x₂ t₂, REval env a x₁ t₁ ∧ REval env b x₂ t₂ ∧
      IsNearest (x₁ / x₂) y ∧ t = t₁ ++ t₂ ++ [.divisor x₂, .fits (x₁ / x₂)]
  | .powi a n, y, t => 0 ≤ n ∧ ∃ x t₁ t₂, REval env a x t₁ ∧ RPow x n.toNat y t₂ ∧ t = t₁ ++ t₂
  | .pi, _, _ | .sqrt _, _, _ | .rpow _ _, _, _ | .app _ _, _, _ => False

/-- `RExec prog env env' t`: running the assignments in order, each evaluated with rounding in the
current environment, can end in `env'`; `t` lists the conditions of all operations. -/
def RExec : Prog → (ℕ → ℝ) → (ℕ → ℝ) → List Check → Prop
  | [], env, env', t => env' = env ∧ t = []
  | (x, e) :: ps, env, env', t => ∃ y t₁ t₂, REval env e y t₁ ∧
      RExec ps (Function.update env x y) env' t₂ ∧ t = t₁ ++ t₂

/-! ### Runs exist -/

/-- The expressions `REval` has rules for. -/
def Expr.Roundable : Expr → Prop
  | .var _ => True
  | .lit q => (q.num : ℝ) ∈ F64 ∧ (q.den : ℝ) ∈ F64
  | .neg a => a.Roundable
  | .add a b | .sub a b | .mul a b | .div a b => a.Roundable ∧ b.Roundable
  | .powi a n => 0 ≤ n ∧ a.Roundable
  | .pi | .sqrt _ | .rpow _ _ | .app _ _ => False

lemma RPow.exists (a : ℝ) : ∀ n, ∃ y t, RPow a n y t
  | 0 => ⟨1, [], rfl, rfl⟩
  | n + 1 =>
    let ⟨r, tr, h⟩ := RPow.exists a n
    let ⟨y, hy⟩ := exists_isNearest (r * a)
    ⟨y, _, r, tr, h, hy, rfl⟩

lemma REval.exists (env : ℕ → ℝ) : ∀ e : Expr, e.Roundable → ∃ y t, REval env e y t
  | .var i, _ => ⟨env i, [], rfl, rfl⟩
  | .lit q, h =>
    let ⟨y, hy⟩ := exists_isNearest ((q.num : ℝ) / q.den)
    ⟨y, _, h.1, h.2, hy, rfl⟩
  | .neg a, h =>
    let ⟨x, t, hx⟩ := REval.exists env a h
    ⟨-x, t, x, hx, rfl⟩
  | .add a b, h =>
    let ⟨x₁, t₁, h₁⟩ := REval.exists env a h.1
    let ⟨x₂, t₂, h₂⟩ := REval.exists env b h.2
    let ⟨y, hy⟩ := exists_isNearest (x₁ + x₂)
    ⟨y, _, x₁, t₁, x₂, t₂, h₁, h₂, hy, rfl⟩
  | .sub a b, h =>
    let ⟨x₁, t₁, h₁⟩ := REval.exists env a h.1
    let ⟨x₂, t₂, h₂⟩ := REval.exists env b h.2
    let ⟨y, hy⟩ := exists_isNearest (x₁ - x₂)
    ⟨y, _, x₁, t₁, x₂, t₂, h₁, h₂, hy, rfl⟩
  | .mul a b, h =>
    let ⟨x₁, t₁, h₁⟩ := REval.exists env a h.1
    let ⟨x₂, t₂, h₂⟩ := REval.exists env b h.2
    let ⟨y, hy⟩ := exists_isNearest (x₁ * x₂)
    ⟨y, _, x₁, t₁, x₂, t₂, h₁, h₂, hy, rfl⟩
  | .div a b, h =>
    let ⟨x₁, t₁, h₁⟩ := REval.exists env a h.1
    let ⟨x₂, t₂, h₂⟩ := REval.exists env b h.2
    let ⟨y, hy⟩ := exists_isNearest (x₁ / x₂)
    ⟨y, _, x₁, t₁, x₂, t₂, h₁, h₂, hy, rfl⟩
  | .powi a n, h =>
    let ⟨x, t₁, h₁⟩ := REval.exists env a h.2
    let ⟨y, t₂, h₂⟩ := RPow.exists x n.toNat
    ⟨y, _, h.1, x, t₁, t₂, h₁, h₂, rfl⟩

lemma RExec.exists : ∀ (prog : Prog) (env : ℕ → ℝ), (∀ a ∈ prog, a.2.Roundable) →
    ∃ env' t, RExec prog env env' t
  | [], env, _ => ⟨env, [], rfl, rfl⟩
  | (x, e) :: ps, env, h =>
    let ⟨y, t₁, h₁⟩ := REval.exists env e (h (x, e) (by simp))
    let ⟨env', t₂, h₂⟩ := RExec.exists ps (Function.update env x y)
      fun a ha => h a (List.mem_cons_of_mem _ ha)
    ⟨env', _, y, t₁, t₂, h₁, h₂, rfl⟩

/-- From every start there is an endless rounded run (so one of any length). -/
theorem RExec.exists_run (prog : Prog) (h : ∀ a ∈ prog, a.2.Roundable) (env : ℕ → ℝ) :
    ∃ (z : ℕ → ℕ → ℝ) (t : ℕ → List Check), z 0 = env ∧
      ∀ k, RExec prog (z k) (z (k + 1)) (t k) := by
  choose next tr hnext using fun env => RExec.exists prog env h
  exact ⟨fun k => next^[k] env, fun k => tr (next^[k] env), rfl, fun k => by
    simpa only [Function.iterate_succ_apply'] using hnext _⟩

/-- A variable that no assignment writes keeps its value. -/
theorem RExec.of_not_mem : ∀ {prog : Prog} {env env' : ℕ → ℝ} {t : List Check} {j : ℕ},
    RExec prog env env' t → j ∉ prog.map Prod.fst → env' j = env j
  | [], _, _, _, _, h, _ => by rw [h.1]
  | (x, e) :: ps, env, env', t, j, ⟨y, t₁, t₂, _, h₂, _⟩, hj => by
      simp only [List.map_cons, List.mem_cons, not_or] at hj
      rw [RExec.of_not_mem h₂ hj.2, Function.update_of_ne hj.1]

end PhysVerify
