/-
An evaluator that bounds the rounding error of an expression, and its soundness against `REval` and `RExec`.

A bound `Bd` is an interval [lo, hi] for the exact value and a bound err of |rounded - exact|. The three numbers are
integers that count units of 2^-80. One common power of two, because the kernel then only adds, multiplies and divides
integers: a rational would be brought to lowest terms, with a gcd, after every operation. Every division rounds outward,
which costs one unit, about 1e-8 of one rounding error at size 1.

* `evalB_range`: the exact value `Expr.eval` lies in the interval.
* `evalB_sound`: every result of `REval` is within err of `Expr.eval`, and every `Check` of the run holds. So "no overflow"
  is a conclusion.
* `execB_sound`: the same for a list of assignments, `RExec` against `exec`.

A variable without a bound has no answer, so an old value that is still in the state cannot be read unseen. The evaluator
has no answer (`none`) either for a literal that is not a short dyadic rational, for a value above 10^9 and for
anything but + - * and negation. A literal it accepts is a double, so its rounded quotient is the literal (`literal_mem`).

This file has no `import` lines: check_step_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding

/-! ### Integers that count units of 2^-80 -/

/-- The number that the integer `n` stands for. -/
noncomputable def val (n : ℤ) : ℝ := (n : ℝ) / 2 ^ 80

lemma val_add (a b : ℤ) : val (a + b) = val a + val b := by unfold val; push_cast; ring

lemma val_neg (a : ℤ) : val (-a) = -val a := by unfold val; push_cast; ring

lemma val_mono {a b : ℤ} (h : a ≤ b) : val a ≤ val b := by
  unfold val
  have : (a : ℝ) ≤ b := by exact_mod_cast h
  gcongr

lemma val_mul (a b : ℤ) : val a * val b = ((a * b : ℤ) : ℝ) / 2 ^ 80 / 2 ^ 80 := by unfold val; push_cast; ring

/-- Integer division rounds down. -/
lemma div_le (n : ℤ) {d : ℤ} (hd : 0 < d) : ((n / d : ℤ) : ℝ) ≤ (n : ℝ) / d := by
  rw [le_div_iff₀ (by exact_mod_cast hd)]
  exact_mod_cast Int.ediv_mul_le n hd.ne'

lemma le_div_add_one (n : ℤ) {d : ℤ} (hd : 0 < d) : (n : ℝ) / d ≤ ((n / d + 1 : ℤ) : ℝ) := by
  rw [div_le_iff₀ (by exact_mod_cast hd)]
  exact_mod_cast (Int.lt_ediv_add_one_mul_self n hd).le

lemma two_pow_80 : (2 : ℝ) ^ 80 = 1208925819614629174706176 := by norm_num

/-- A product, rounded down and up. -/
def mulDn (a b : ℤ) : ℤ := a * b / 2 ^ 80
def mulUp (a b : ℤ) : ℤ := a * b / 2 ^ 80 + 1

lemma mulDn_le (a b : ℤ) : val (mulDn a b) ≤ val a * val b := by
  rw [val_mul]
  have := div_le (a * b) (d := 2 ^ 80) (by norm_num)
  unfold val mulDn
  push_cast at this ⊢
  rw [two_pow_80]
  gcongr

lemma le_mulUp (a b : ℤ) : val a * val b ≤ val (mulUp a b) := by
  rw [val_mul]
  have := le_div_add_one (a * b) (d := 2 ^ 80) (by norm_num)
  unfold val mulUp
  push_cast at this ⊢
  rw [two_pow_80]
  gcongr

/-! ### Bounds -/

/-- An interval for the exact value and a bound of the error of the rounded one, in units of 2^-80. -/
structure Bd where
  lo : ℤ
  hi : ℤ
  err : ℤ

/-- The exact value `x` lies in the interval, and `x'` is within the error of it. -/
def Bd.Holds (b : Bd) (x x' : ℝ) : Prop := val b.lo ≤ x ∧ x ≤ val b.hi ∧ |x' - x| ≤ val b.err

/-- A bound of the absolute value. -/
def Bd.size (b : Bd) : ℤ := max (-b.lo) b.hi

lemma Bd.abs_le {b : Bd} {x : ℝ} (h₁ : val b.lo ≤ x) (h₂ : x ≤ val b.hi) : |x| ≤ val b.size := by
  have a₁ := val_mono (le_max_left (-b.lo) b.hi)
  have a₂ := val_mono (le_max_right (-b.lo) b.hi)
  rw [val_neg] at a₁
  exact _root_.abs_le.mpr ⟨by unfold Bd.size; linarith, by unfold Bd.size; linarith⟩

/-- One rounding of a number of size `n`: 2^-53 n + 2^-1075, rounded outward. -/
def rnd (n : ℤ) : ℤ := n / 2 ^ 53 + 2

lemma le_rnd (n : ℤ) : (2 : ℝ) ^ (-53 : ℤ) * val n + (2 : ℝ) ^ (-1075 : ℤ) ≤ val (rnd n) := by
  have h := le_div_add_one n (d := 2 ^ 53) (by norm_num)
  have e : (2 : ℝ) ^ (-1075 : ℤ) ≤ 1 / 2 ^ 80 := by
    calc (2 : ℝ) ^ (-1075 : ℤ) ≤ 2 ^ (-80 : ℤ) := zpow_le_zpow_right₀ (by norm_num) (by norm_num)
      _ = 1 / 2 ^ 80 := by norm_num [zpow_neg]
  have s : val (rnd n) = ((n / 2 ^ 53 + 1 : ℤ) : ℝ) / 2 ^ 80 + 1 / 2 ^ 80 := by unfold val rnd; push_cast; ring
  have m : (2 : ℝ) ^ (-53 : ℤ) * val n = (n : ℝ) / ((2 ^ 53 : ℤ) : ℝ) / 2 ^ 80 := by
    unfold val; push_cast; rw [zpow_neg]; norm_num; ring
  rw [s, m]
  gcongr

/-- The bound after one more rounding, if the number to round is at most 10^9. -/
def finish (lo hi err : ℤ) : Option Bd :=
  if max (-lo) hi + err ≤ 10 ^ 9 * 2 ^ 80 then some ⟨lo, hi, err + rnd (max (-lo) hi + err)⟩ else none

def addB (a b : Bd) : Option Bd := finish (a.lo + b.lo) (a.hi + b.hi) (a.err + b.err)

def negB (a : Bd) : Bd := ⟨-a.hi, -a.lo, a.err⟩

def mulB (a b : Bd) : Option Bd :=
  finish (min (min (mulDn a.lo b.lo) (mulDn a.lo b.hi)) (min (mulDn a.hi b.lo) (mulDn a.hi b.hi)))
    (max (max (mulUp a.lo b.lo) (mulUp a.lo b.hi)) (max (mulUp a.hi b.lo) (mulUp a.hi b.hi)))
    (mulUp a.size b.err + mulUp b.size a.err + mulUp a.err b.err)

/-- **The evaluator.** -/
def evalB (B : ℕ → Option Bd) : Expr → Option Bd
  | .var i => B i
  | .lit q =>
    if q.num.natAbs ≤ 10 ^ 9 ∧ 2 ^ 80 % q.den = 0 then
      some ⟨q.num * (2 ^ 80 / q.den : ℕ), q.num * (2 ^ 80 / q.den : ℕ), 0⟩
    else none
  | .neg a => (evalB B a).map negB
  | .add a b => (evalB B a).bind fun x => (evalB B b).bind fun y => addB x y
  | .sub a b => (evalB B a).bind fun x => (evalB B b).bind fun y => addB x (negB y)
  | .mul a b => (evalB B a).bind fun x => (evalB B b).bind fun y => mulB x y
  | _ => none

/-- The evaluator on a list of assignments. -/
def execB : Prog → (ℕ → Option Bd) → Option (ℕ → Option Bd)
  | [], B => some B
  | (x, e) :: ps, B => (evalB B e).bind fun b => execB ps (Function.update B x (some b))

/-! ### Soundness of one operation -/

lemma finish_eq {lo hi err : ℤ} {b : Bd} (h : finish lo hi err = some b) :
    max (-lo) hi + err ≤ 10 ^ 9 * 2 ^ 80 ∧ b = ⟨lo, hi, err + rnd (max (-lo) hi + err)⟩ := by
  unfold finish at h
  split_ifs at h with c
  exact ⟨c, (Option.some.inj h).symm⟩

lemma finish_sound {lo hi err : ℤ} {b : Bd} {x x' y : ℝ} (h : finish lo hi err = some b) (h₁ : val lo ≤ x)
    (h₂ : x ≤ val hi) (h₃ : |x' - x| ≤ val err) (hn : IsNearest x' y) :
    |y - x| ≤ val b.err ∧ NoOverflow x' := by
  obtain ⟨c, rfl⟩ := finish_eq h
  have hx : |x| ≤ val (max (-lo) hi) := Bd.abs_le (b := ⟨lo, hi, err⟩) h₁ h₂
  have hx' : |x'| ≤ val (max (-lo) hi + err) := by
    have := abs_add_le (x' - x) x
    rw [sub_add_cancel] at this
    rw [val_add]; linarith
  constructor
  · have r := hn.abs_sub_le
    have s := le_rnd (max (-lo) hi + err)
    have p : (2 : ℝ) ^ (-53 : ℤ) * |x'| ≤ (2 : ℝ) ^ (-53 : ℤ) * val (max (-lo) hi + err) := by gcongr
    have := abs_sub_le y x' x
    show |y - x| ≤ val (err + rnd (max (-lo) hi + err))
    rw [val_add err]
    linarith
  · refine noOverflow_of_le (hx'.trans ((val_mono c).trans (le_of_eq ?_)))
    unfold val; push_cast; norm_num

lemma mul_le_of_corners {a b c d x y M : ℝ} (h₁ : a ≤ x) (h₂ : x ≤ b) (h₃ : c ≤ y) (h₄ : y ≤ d)
    (ac : a * c ≤ M) (ad : a * d ≤ M) (bc : b * c ≤ M) (bd : b * d ≤ M) : x * y ≤ M := by
  have edge : ∀ s, s * c ≤ M → s * d ≤ M → s * y ≤ M := fun s hc hd => by
    rcases le_total 0 s with h | h
    · exact (mul_le_mul_of_nonneg_left h₄ h).trans hd
    · exact (mul_le_mul_of_nonpos_left h₃ h).trans hc
  rcases le_total 0 y with h | h
  · exact (mul_le_mul_of_nonneg_right h₂ h).trans (edge b bc bd)
  · exact (mul_le_mul_of_nonpos_right h₁ h).trans (edge a ac ad)

lemma mul_range {a b : Bd} {x y : ℝ} (h₁ : val a.lo ≤ x) (h₂ : x ≤ val a.hi) (h₃ : val b.lo ≤ y)
    (h₄ : y ≤ val b.hi) :
    val (min (min (mulDn a.lo b.lo) (mulDn a.lo b.hi)) (min (mulDn a.hi b.lo) (mulDn a.hi b.hi))) ≤ x * y ∧
      x * y ≤ val (max (max (mulUp a.lo b.lo) (mulUp a.lo b.hi)) (max (mulUp a.hi b.lo) (mulUp a.hi b.hi))) := by
  constructor
  · have k := mul_le_of_corners (M := -val (min (min (mulDn a.lo b.lo) (mulDn a.lo b.hi))
      (min (mulDn a.hi b.lo) (mulDn a.hi b.hi)))) h₁ h₂ (neg_le_neg h₄) (neg_le_neg h₃) ?_ ?_ ?_ ?_
    · linarith
    all_goals rw [mul_neg]; refine neg_le_neg ((val_mono ?_).trans (mulDn_le _ _)); simp
  · refine mul_le_of_corners h₁ h₂ h₃ h₄ ?_ ?_ ?_ ?_ <;> exact (le_mulUp _ _).trans (val_mono (by simp))

lemma mul_error {x x' y y' X Y ex ey : ℝ} (hx : |x| ≤ X) (hy : |y| ≤ Y) (ex' : |x' - x| ≤ ex)
    (ey' : |y' - y| ≤ ey) : |x' * y' - x * y| ≤ X * ey + Y * ex + ex * ey := by
  rw [show x' * y' - x * y = x * (y' - y) + y * (x' - x) + (x' - x) * (y' - y) by ring]
  refine (abs_add_three _ _ _).trans ?_
  rw [abs_mul, abs_mul, abs_mul]
  have := abs_nonneg x; have := abs_nonneg y; have := abs_nonneg (x' - x); have := abs_nonneg (y' - y)
  gcongr <;> linarith

/-! ### Literals -/

/-- What an accepted literal is: a double. -/
lemma literal_mem {q : ℚ} (h : q.num.natAbs ≤ 10 ^ 9 ∧ 2 ^ 80 % q.den = 0) : (q.num : ℝ) / q.den ∈ F64 := by
  obtain ⟨k, hk, hd⟩ := (Nat.dvd_prime_pow Nat.prime_two).mp (Nat.dvd_of_mod_eq_zero h.2)
  refine ⟨q.num, -k, ?_, by omega, ?_⟩
  · have := h.1
    rw [Int.abs_eq_natAbs]
    omega
  · rw [hd, zpow_neg, zpow_natCast]; push_cast; ring

lemma literal_val {q : ℚ} (h : 2 ^ 80 % q.den = 0) : val (q.num * (2 ^ 80 / q.den : ℕ)) = (q : ℝ) := by
  obtain ⟨k, hk⟩ := Nat.dvd_of_mod_eq_zero h
  have hr : (2 : ℝ) ^ 80 = q.den * k := by exact_mod_cast hk
  have hd : (q.den : ℝ) ≠ 0 := by exact_mod_cast q.den_ne_zero
  have h0 : (k : ℝ) ≠ 0 := by
    rintro h0
    rw [h0, mul_zero] at hr
    exact absurd hr (by positivity)
  rw [hk, Nat.mul_div_cancel_left _ q.den_pos]
  unfold val
  rw [hr, Rat.cast_def]
  push_cast
  field_simp

/-- 1/6 is not a double. So a program that writes it computes with another number. -/
theorem sixth_not_mem_F64 : (1 / 6 : ℝ) ∉ F64 := by
  rintro ⟨m, e, -, -, h⟩
  have key : ∀ k : ℕ, (2 : ℝ) ^ k ≠ 6 * m := fun k hk => by
    have h' : (2 : ℤ) ^ k = 6 * m := by exact_mod_cast hk
    have : (3 : ℤ) ∣ 2 ^ k := ⟨2 * m, by rw [h']; ring⟩
    have : (3 : ℕ) ∣ 2 := Nat.prime_three.dvd_of_dvd_pow (by exact_mod_cast this : 3 ∣ 2 ^ k)
    omega
  rcases le_total 0 e with he | he
  · lift e to ℕ using he
    have h' : (1 : ℤ) = 6 * (m * 2 ^ e) := by
      rw [zpow_natCast] at h
      have : (1 : ℝ) = 6 * (m * 2 ^ e) := by linarith
      exact_mod_cast this
    omega
  · obtain ⟨k, rfl⟩ : ∃ k : ℕ, e = -k := ⟨e.natAbs, by omega⟩
    refine key k ?_
    rw [zpow_neg, zpow_natCast] at h
    have : (2 : ℝ) ^ k ≠ 0 := by positivity
    field_simp at h
    linarith

/-- The evaluator refuses 1/6. -/
theorem evalB_sixth (B : ℕ → Option Bd) : evalB B (.lit ((1 : ℚ) / 6)) = none := by
  have : ¬ (((1 : ℚ) / 6).num.natAbs ≤ 10 ^ 9 ∧ 2 ^ 80 % ((1 : ℚ) / 6).den = 0) := by decide +kernel
  simp only [evalB, if_neg this]

/-! ### Soundness of the evaluator -/

lemma negB_range {a : Bd} {x : ℝ} (h : val a.lo ≤ x ∧ x ≤ val a.hi) :
    val (negB a).lo ≤ -x ∧ -x ≤ val (negB a).hi := by
  simp only [negB, val_neg]; constructor <;> linarith [h.1, h.2]

/-- The exact inputs `env` are in the intervals, and the inputs `env'` of the rounded evaluation within the errors. -/
def Within (B : ℕ → Option Bd) (env env' : ℕ → ℝ) : Prop := ∀ i b, B i = some b → b.Holds (env i) (env' i)

/-- **The exact value lies in the interval.** -/
theorem evalB_range {B : ℕ → Option Bd} {env : ℕ → ℝ}
    (hB : ∀ i b, B i = some b → val b.lo ≤ env i ∧ env i ≤ val b.hi) :
    ∀ (e : Expr) {b : Bd}, evalB B e = some b → val b.lo ≤ e.eval env ∧ e.eval env ≤ val b.hi
  | .var i, b, h => hB i b h
  | .lit q, b, h => by
    simp only [evalB] at h
    split_ifs at h with c
    cases Option.some.inj h
    simp only [literal_val c.2, Expr.eval, le_refl, and_self]
  | .neg a, b, h => by
    obtain ⟨x, hx, rfl⟩ := Option.map_eq_some_iff.mp h
    exact negB_range (evalB_range hB a hx)
  | .add a c, b, h => by
    obtain ⟨x, hx, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨y, hy, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨-, rfl⟩ := finish_eq h
    have hx := evalB_range hB a hx; have hy := evalB_range hB c hy
    simp only [val_add, Expr.eval]
    constructor <;> linarith [hx.1, hx.2, hy.1, hy.2]
  | .sub a c, b, h => by
    obtain ⟨x, hx, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨y, hy, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨-, rfl⟩ := finish_eq h
    have hx := evalB_range hB a hx; have hy := negB_range (evalB_range hB c hy)
    simp only [val_add, Expr.eval]
    constructor <;> linarith [hx.1, hx.2, hy.1, hy.2]
  | .mul a c, b, h => by
    obtain ⟨x, hx, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨y, hy, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨-, rfl⟩ := finish_eq h
    have hx := evalB_range hB a hx; have hy := evalB_range hB c hy
    exact mul_range hx.1 hx.2 hy.1 hy.2

lemma allOk_op {t₁ t₂ : List Check} {x : ℝ} (h₁ : AllOk t₁) (h₂ : AllOk t₂) (h : NoOverflow x) :
    AllOk (t₁ ++ t₂ ++ [.fits x]) := allOk_append (allOk_append h₁ h₂) (allOk_fits h)

/-- **Soundness.** If the exact inputs `env` are in the intervals and the inputs `env'` of the rounded evaluation within the
errors, then every rounded result is within the returned error of the exact value, and every check holds. -/
theorem evalB_sound {B : ℕ → Option Bd} {env env' : ℕ → ℝ} (hB : Within B env env') :
    ∀ (e : Expr) {b : Bd} {y : ℝ} {t : List Check}, evalB B e = some b → REval env' e y t →
      b.Holds (e.eval env) y ∧ AllOk t := by
  have hR : ∀ i b, B i = some b → val b.lo ≤ env i ∧ env i ≤ val b.hi := fun i b h => ⟨(hB i b h).1, (hB i b h).2.1⟩
  suffices H : ∀ (e : Expr) {b : Bd} {y : ℝ} {t : List Check}, evalB B e = some b → REval env' e y t →
      |y - e.eval env| ≤ val b.err ∧ AllOk t from fun e b y t h r =>
    ⟨⟨(evalB_range hR e h).1, (evalB_range hR e h).2, (H e h r).1⟩, (H e h r).2⟩
  intro e
  induction e with
  | var i => rintro b y t h ⟨rfl, rfl⟩; exact ⟨(hB i b h).2.2, allOk_nil⟩
  | lit q =>
    rintro b y t h ⟨-, -, hn, rfl⟩
    simp only [evalB] at h
    split_ifs at h with c
    cases Option.some.inj h
    have hd : (q.den : ℝ) ≠ 0 := by exact_mod_cast q.den_ne_zero
    have h1 : (1 : ℝ) ≤ q.den := by exact_mod_cast q.den_pos
    refine ⟨?_, allOk_div hd (noOverflow_of_le ?_)⟩
    · rw [hn.eq_of_mem (literal_mem c), Expr.eval, Rat.cast_def]; simp [val]
    · have hq : |(q.num : ℝ)| ≤ 10 ^ 9 := by
        rw [← Int.cast_abs, Int.abs_eq_natAbs]; exact_mod_cast c.1
      rw [abs_div, abs_of_pos (by linarith : (0 : ℝ) < q.den)]
      exact (div_le_self (abs_nonneg _) h1).trans hq
  | neg a ih =>
    rintro b y t h ⟨x, hr, rfl⟩
    obtain ⟨c, hc, rfl⟩ := Option.map_eq_some_iff.mp h
    obtain ⟨h₁, o⟩ := ih hc hr
    refine ⟨?_, o⟩
    rw [Expr.eval, show -x - -a.eval env = -(x - a.eval env) by ring, abs_neg]
    exact h₁
  | add a c iha ihc =>
    rintro b y t h ⟨x₁, t₁, x₂, t₂, r₁, r₂, hn, rfl⟩
    obtain ⟨p, hp, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨q, hq, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨e₁, o₁⟩ := iha hp r₁
    obtain ⟨e₂, o₂⟩ := ihc hq r₂
    have g₁ := evalB_range hR a hp; have g₂ := evalB_range hR c hq
    obtain ⟨k, o⟩ := finish_sound (x := a.eval env + c.eval env) h (by rw [val_add]; linarith [g₁.1, g₂.1])
      (by rw [val_add]; linarith [g₁.2, g₂.2])
      (by rw [val_add, show x₁ + x₂ - (a.eval env + c.eval env) = (x₁ - a.eval env) + (x₂ - c.eval env) by ring]
          exact (abs_add_le _ _).trans (add_le_add e₁ e₂)) hn
    exact ⟨k, allOk_op o₁ o₂ o⟩
  | sub a c iha ihc =>
    rintro b y t h ⟨x₁, t₁, x₂, t₂, r₁, r₂, hn, rfl⟩
    obtain ⟨p, hp, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨q, hq, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨e₁, o₁⟩ := iha hp r₁
    obtain ⟨e₂, o₂⟩ := ihc hq r₂
    have g₁ := evalB_range hR a hp; have g₂ := negB_range (evalB_range hR c hq)
    obtain ⟨k, o⟩ := finish_sound (x := a.eval env - c.eval env) h (by rw [val_add]; linarith [g₁.1, g₂.1])
      (by rw [val_add]; linarith [g₁.2, g₂.2])
      (by rw [val_add, show x₁ - x₂ - (a.eval env - c.eval env) = (x₁ - a.eval env) - (x₂ - c.eval env) by ring]
          exact (abs_sub _ _).trans (add_le_add e₁ e₂)) hn
    exact ⟨k, allOk_op o₁ o₂ o⟩
  | mul a c iha ihc =>
    rintro b y t h ⟨x₁, t₁, x₂, t₂, r₁, r₂, hn, rfl⟩
    obtain ⟨p, hp, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨q, hq, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨e₁, o₁⟩ := iha hp r₁
    obtain ⟨e₂, o₂⟩ := ihc hq r₂
    have g₁ := evalB_range hR a hp; have g₂ := evalB_range hR c hq
    have m := mul_range g₁.1 g₁.2 g₂.1 g₂.2
    obtain ⟨k, o⟩ := finish_sound h m.1 m.2
      ((mul_error (Bd.abs_le g₁.1 g₁.2) (Bd.abs_le g₂.1 g₂.2) e₁ e₂).trans (by
        rw [val_add, val_add]
        exact add_le_add (add_le_add (le_mulUp _ _) (le_mulUp _ _)) (le_mulUp _ _))) hn
    exact ⟨k, allOk_op o₁ o₂ o⟩
  | _ => intros; simp_all [evalB]

/-- The value depends only on the variables that have a bound. -/
theorem evalB_congr {B : ℕ → Option Bd} {env env' : ℕ → ℝ} (hB : ∀ i, B i ≠ none → env i = env' i) :
    ∀ (e : Expr) {b : Bd}, evalB B e = some b → e.eval env = e.eval env' := by
  intro e
  induction e with
  | var i => intro b h; exact hB i (by simp only [evalB] at h; simp [h])
  | lit q => intros; rfl
  | neg a ih =>
    intro b h
    obtain ⟨x, hx, -⟩ := Option.map_eq_some_iff.mp h
    simp only [Expr.eval, ih hx]
  | add a c iha ihc | sub a c iha ihc | mul a c iha ihc =>
    intro b h
    obtain ⟨x, hx, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨y, hy, -⟩ := Option.bind_eq_some_iff.mp h
    simp only [Expr.eval, iha hx, ihc hy]
  | _ => intros; simp_all [evalB]

/-- **Soundness for a list of assignments.** -/
theorem execB_sound : ∀ (ps : Prog) {B B' : ℕ → Option Bd} {env env' out : ℕ → ℝ} {t : List Check},
    Within B env env' → execB ps B = some B' → RExec ps env' out t → Within B' (exec ps env) out ∧ AllOk t
  | [], B, B', env, env', out, t, hB, h, ⟨h₁, h₂⟩ => by
    cases Option.some.inj h; subst h₁ h₂; exact ⟨hB, allOk_nil⟩
  | (x, e) :: ps, B, B', env, env', out, t, hB, h, ⟨y, t₁, t₂, r₁, r₂, ht⟩ => by
    obtain ⟨b, hb, h⟩ := Option.bind_eq_some_iff.mp h
    obtain ⟨k, o⟩ := evalB_sound hB e hb r₁
    obtain ⟨k', o'⟩ := execB_sound ps (env := Function.update env x (e.eval env)) (fun i c hc => by
      rcases eq_or_ne i x with rfl | hi
      · rw [Function.update_self] at hc ⊢
        cases Option.some.inj hc
        rwa [Function.update_self]
      · rw [Function.update_of_ne hi] at hc ⊢
        rw [Function.update_of_ne hi]
        exact hB i c hc) h r₂
    subst ht
    exact ⟨k', allOk_append o o'⟩

end PhysVerify.LagrangianToCode.StepBound
