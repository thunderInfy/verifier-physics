namespace NumSpec.Edge

/-- The reduced denominator is a power of two, including one. -/
def DyadicField (q : ℚ) : Prop := ∃ k : ℕ, q.den = 2^k

def CompactDyadicStates (u : Triple ℚ) : Prop :=
  CompactStates u ∧ ∀ q ∈ [u.1, u.2.1, u.2.2], DyadicField q

def CompactDyadicStep (r : ℚ) : Prop :=
  r.num.natAbs < 10^33 ∧ r.den < 10^33 ∧ DyadicField r

def CompactDyadicWitness (w : Witness) : Prop :=
  CompactDyadicStep w.lam ∧ CompactDyadicStates w.u ∧ CompactDyadicStates w.v

/-- The grid numerator need not be reduced. -/
private def DyadicBound (k b : ℕ) (x : ℚ) : Prop :=
  |x| < 2^b ∧ ∃ n : ℤ, x * 2^k = (n : ℚ)

section Bounds

variable {k b l d p : ℕ} {x y : ℚ}

private theorem DyadicBound.round (hx : DyadicBound k b x)
    (fixed : ∀ (n : ℤ) (j : ℕ), n.natAbs < 2^p → RN p ((n : ℚ) / 2^j) = (n : ℚ) / 2^j)
    (bits : b + k ≤ p) : RN p x = x := by
  obtain ⟨size, n, repr⟩ := hx
  have pos : (0 : ℚ) < 2^k := pow_pos (by decide) _
  have small : (n.natAbs : ℚ) < 2^(b+k) := by
    rw [Nat.cast_natAbs, Int.cast_abs, ← repr, abs_mul, abs_of_pos pos, pow_add]
    exact mul_lt_mul_of_pos_right size pos
  have hn : n.natAbs < 2^(b+k) := by exact_mod_cast small
  rw [(eq_div_iff pos.ne').mpr repr]
  exact fixed n k (hn.trans_le (Nat.pow_le_pow_right (by decide) bits))

private theorem DyadicBound.widen (hx : DyadicBound k b x) (hk : k ≤ l) (hb : b ≤ d) :
    DyadicBound l d x := by
  obtain ⟨size, n, repr⟩ := hx
  refine ⟨size.trans_le (pow_le_pow_right₀ (by decide) hb), n * 2^(l-k), ?_⟩
  rw [Int.cast_mul, Int.cast_pow, Int.cast_ofNat, ← repr, mul_assoc, ← pow_add,
    Nat.add_sub_of_le hk]

private theorem DyadicBound.of_field (hd : DyadicField x)
    (num : x.num.natAbs < 2^b) (den : x.den < 2^(k+1)) : DyadicBound k b x := by
  obtain ⟨j, hj⟩ := hd
  rw [hj] at den
  have hjk : j ≤ k := Nat.le_of_lt_succ ((pow_lt_pow_iff_right₀ (by decide : 1 < 2)).mp den)
  have pos : (1 : ℚ) ≤ x.den := by exact_mod_cast x.den_pos
  have bound : DyadicBound j b x := by
    constructor
    · rw [abs_fraction]
      exact (div_le_self (Nat.cast_nonneg _) pos).trans_lt (by exact_mod_cast num)
    · have h := (eq_div_iff (zero_lt_one.trans_le pos).ne').mp (Rat.num_div_den x).symm
      rw [hj, Nat.cast_pow, Nat.cast_ofNat] at h
      exact ⟨x.num, h⟩
  exact bound.widen hjk le_rfl

private theorem DyadicBound.add (hx : DyadicBound k b x) (hy : DyadicBound k b y) :
    DyadicBound k (b+1) (x+y) := by
  obtain ⟨sx, n, hn⟩ := hx
  obtain ⟨sy, m, hm⟩ := hy
  refine ⟨?_, n + m, by rw [add_mul, hn, hm, Int.cast_add]⟩
  rw [pow_succ, mul_two]
  exact (abs_add_le x y).trans_lt (add_lt_add sx sy)

private theorem DyadicBound.sub (hx : DyadicBound k b x) (hy : DyadicBound k b y) :
    DyadicBound k (b+1) (x-y) := by
  obtain ⟨sx, n, hn⟩ := hx
  obtain ⟨sy, m, hm⟩ := hy
  refine ⟨?_, n - m, by rw [sub_mul, hn, hm, Int.cast_sub]⟩
  rw [pow_succ, mul_two]
  exact (abs_sub x y).trans_lt (add_lt_add sx sy)

private theorem DyadicBound.mul (hx : DyadicBound k b x) (hy : DyadicBound l d y) :
    DyadicBound (k+l) (b+d) (x*y) := by
  obtain ⟨sx, n, hn⟩ := hx
  obtain ⟨sy, m, hm⟩ := hy
  refine ⟨?_, n * m, by rw [pow_add, mul_mul_mul_comm, hn, hm, Int.cast_mul]⟩
  rw [abs_mul, pow_add]
  exact mul_lt_mul_of_nonneg sx sy (abs_nonneg _) (abs_nonneg _)

private theorem DyadicBound.absolute (hx : DyadicBound k b x) : DyadicBound k b |x| := by
  obtain ⟨size, n, repr⟩ := hx
  refine ⟨by rwa [abs_abs], |n|, ?_⟩
  rw [Int.cast_abs, ← repr, abs_mul, abs_of_pos (pow_pos (by decide : (0 : ℚ) < 2) k)]

private theorem DyadicBound.maximum (hx : DyadicBound k b x) (hy : DyadicBound k b y) :
    DyadicBound k b (max x y) := by
  rcases le_total x y with h | h
  · rwa [max_eq_right h]
  · rwa [max_eq_left h]

private theorem DyadicBound.shift (hx : DyadicBound k (b+d) x) :
    DyadicBound (k+d) b (1 / 2^d * x) := by
  obtain ⟨size, n, repr⟩ := hx
  have pos : (0 : ℚ) < 2^d := pow_pos (by decide) _
  rw [div_mul_eq_mul_div, one_mul]
  refine ⟨?_, n, ?_⟩
  · rw [abs_div, abs_of_pos pos, div_lt_iff₀ pos, ← pow_add]
    exact size
  · rw [pow_add, mul_comm ((2 : ℚ)^k), ← mul_assoc, div_mul_cancel₀ _ pos.ne', repr]

end Bounds

private theorem dyadic_step_bound {r : ℚ} (hr : CompactDyadicStep r) :
    DyadicBound 109 110 r :=
  DyadicBound.of_field hr.2.2 (hr.1.trans (by decide)) (hr.2.1.trans (by decide))

private theorem dyadic_state_bounds {u : Triple ℚ} (hu : CompactDyadicStates u) :
    DyadicBound 106 107 u.1 ∧ DyadicBound 106 107 u.2.1 ∧ DyadicBound 106 107 u.2.2 := by
  have each : ∀ q ∈ [u.1, u.2.1, u.2.2], DyadicBound 106 107 q := by
    intro q hq
    obtain ⟨num, den⟩ := hu.1 q hq
    exact DyadicBound.of_field (hu.2 q hq) (num.trans (by decide)) (den.trans (by decide))
  exact ⟨each _ (by simp), each _ (by simp), each _ (by simp)⟩

section Exact

variable (p : ℕ) (hp : 650 ≤ p)
  (fixed : ∀ (n : ℤ) (k : ℕ), n.natAbs < 2^p → RN p ((n : ℚ) / 2^k) = (n : ℚ) / 2^k)

include hp fixed

theorem compactDyadic_inputs {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) :
    RN p r = r ∧ RN p u.1 = u.1 ∧ RN p u.2.1 = u.2.1 ∧ RN p u.2.2 = u.2.2 := by
  obtain ⟨a, b, c⟩ := dyadic_state_bounds hu
  exact ⟨(dyadic_step_bound hr).round fixed (by omega), a.round fixed (by omega),
    b.round fixed (by omega), c.round fixed (by omega)⟩

omit hp in
private theorem dyadic_localFlux (bits : 429 ≤ p) {x y : ℚ}
    (hx : DyadicBound 106 107 x)
    (hy : DyadicBound 106 107 y) :
    evalRounded p x y Paper.localFlux = eval x y Paper.localFlux ∧
    DyadicBound 214 215 (eval x y Paper.localFlux) := by
  have unit (j : ℕ) : RN p (1 / 2^j) = 1 / 2^j := by
    have small : (1 : ℤ).natAbs < 2^p :=
      lt_of_lt_of_le (by decide : (1 : ℤ).natAbs < 2^1) (Nat.pow_le_pow_right (by decide) (by omega))
    simpa only [Int.cast_one] using fixed 1 j small
  have xx := hx.mul hx
  have yy := hy.mul hy
  have sum := xx.add yy
  have avg : DyadicBound 214 213 (1/4 * (x*x + y*y)) := by
    rw [show (4 : ℚ) = 2^2 by norm_num]
    exact DyadicBound.shift (b := 213) (d := 2) sum
  have jump := hy.sub hx
  have speed := hx.absolute.maximum hy.absolute
  have prod := speed.mul jump
  have loss : DyadicBound 213 214 (1/2 * (max |x| |y| * (y-x))) := by
    simpa only [pow_one] using DyadicBound.shift (b := 214) (d := 1) prod
  have flux := (avg.widen le_rfl (by decide : 213 ≤ 214)).sub
    (loss.widen (by decide : 213 ≤ 214) le_rfl)
  have quarter := unit 2
  have half := unit 1
  norm_num at quarter half
  simp only [Paper.localFlux, Paper.rusanov, evalRounded, eval, Rat.cast_id, pow_two]
  rw [quarter, half, xx.round fixed (by omega), yy.round fixed (by omega),
    sum.round fixed (by omega), avg.round fixed (by omega), jump.round fixed (by omega),
    prod.round fixed (by omega), loss.round fixed (by omega), flux.round fixed (by omega)]
  exact ⟨rfl, flux⟩

theorem compactDyadic_HRounded {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u) :
    HRounded p Paper.localFlux r u = H Paper.localFlux r u := by
  obtain ⟨a, b, c⟩ := dyadic_state_bounds hu
  obtain ⟨right, fr⟩ := dyadic_localFlux p fixed (by omega) b c
  obtain ⟨left, fl⟩ := dyadic_localFlux p fixed (by omega) a b
  have diff := fr.sub fl
  have change := (dyadic_step_bound hr).mul diff
  have result := (b.widen (by decide : 106 ≤ 323) (by decide : 107 ≤ 326)).sub change
  simp only [HRounded, H, right, left, diff.round fixed (by omega),
    change.round fixed (by omega), result.round fixed (by omega)]

theorem compactDyadic_checkRounded (c : ℚ) {w : Witness} (hw : CompactDyadicWitness w) :
    checkRounded p ⟨Paper.localFlux, c⟩ w = check ⟨Paper.localFlux, c⟩ w := by
  simp only [checkRounded, check, compactDyadic_HRounded p hp fixed hw.1 hw.2.1,
    compactDyadic_HRounded p hp fixed hw.1 hw.2.2]

end Exact

end NumSpec.Edge
