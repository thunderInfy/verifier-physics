namespace NumSpec.Edge

local notation "Dₛ" => 99999999999999999999999999999998

/-- The box and strict width leave four numerators before the congruence check. -/
private theorem stepDen_candidates {b n X k : ℤ}
    (small : b < 3799999999999999999999999999999945)
    (rel : b - 3*n*X = k) (pos : 0 < k)
    (box : (3*n-k)*Dₛ ≤ b) (wide : b < 2^108*(n-k)) :
    k = 1 ∧ (n = 10 ∨ n = 11 ∨ n = 12) := by
  have cap : 3*n-k ≤ 38 := by omega
  have one : k = 1 := by omega
  have range : 10 ≤ n ∧ n ≤ 13 := by omega
  have skip : n ≠ 13 := by
    intro eq
    subst n
    omega
  omega

private theorem stepDen_reduce {x r : ℚ} (integral : x = (x.num.natAbs : ℚ))
    (below : 3*r*x < 1) (box : r*(x+1) ≤ heightProposal)
    (wide : 1 < 2^108 * (r*(3*x+1) - 1))
    (small : r.den < 3799999999999999999999999999999945) :
    (r.den : ℚ) = 3*r.num*x + 1 ∧ (3*(r.num : ℚ)-1)*Dₛ ≤ r.den ∧
      (r.num = 10 ∨ r.num = 11 ∨ r.num = 12) := by
  let k : ℤ := r.den - 3*r.num*(x.num.natAbs : ℤ)
  have hb : 0 < (r.den : ℚ) := by exact_mod_cast r.pos
  have repr : r * (r.den : ℚ) = r.num := (eq_div_iff hb.ne').mp (Rat.num_div_den r).symm
  have balance : (r.den : ℚ) - k = 3*r.num*x := by
    dsimp [k]
    simp only [Int.cast_sub, Int.cast_mul, Int.cast_ofNat, Int.cast_natCast]
    rw [← integral]
    ring
  have pos : 0 < (k : ℚ) := by
    rw [← repr] at balance
    linarith only [balance, mul_lt_mul_of_pos_right below hb]
  have lower : (3*(r.num : ℚ)-k)*Dₛ ≤ r.den := by
    rw [heightProposal, le_div_iff₀ (by decide +kernel)] at box
    rw [← repr] at balance ⊢
    linarith only [balance, mul_le_mul_of_nonneg_right box hb.le]
  have upper : (r.den : ℚ) < 2^108*((r.num : ℚ)-k) := by
    rw [← repr] at balance ⊢
    linarith only [balance, mul_lt_mul_of_pos_right wide hb]
  obtain ⟨one, cases⟩ := stepDen_candidates (b := r.den) (n := r.num) (X := x.num.natAbs)
    (k := k) (by exact_mod_cast small) rfl (by exact_mod_cast pos)
    (by exact_mod_cast lower) (by exact_mod_cast upper)
  rw [one, Int.cast_one] at balance lower
  exact ⟨by linarith only [balance], lower, cases⟩

/-- Retain both boundaries on the fine scale, including their distinct parities. -/
private theorem stepDen_boundaries {a b : ℚ} {p : ℕ} (lt : p < 106)
    (hp : proposalIndex p b < proposalIndex p a)
    (hq : proposalIndex 106 b < proposalIndex 106 a) :
    ∃ j k : ℤ, j ≠ k ∧
      (2^108*b ≤ j ∧ (j : ℚ) ≤ 2^108*a) ∧ (2^108*b ≤ k ∧ (k : ℚ) ≤ 2^108*a) := by
  obtain ⟨j, lo, hi⟩ := (proposalIndex_lt_iff_boundary p a b).mp hp
  obtain ⟨k, lower, upper⟩ := (proposalIndex_lt_iff_boundary 106 a b).mp hq
  let d := 106 - (p + 1)
  let m : ℤ := 2^d * (2*j + 1)
  have scale (z : ℚ) : 2^(d+1) * (2^(p+2) * z) = 2^108 * z := by
    rw [← mul_assoc, ← pow_add, show d + 1 + (p + 2) = 108 by omega]
  have even : 2^(d+1) * (2*(j : ℚ) + 1) = 2*(m : ℚ) := by
    dsimp [m]
    push_cast
    rw [pow_succ]
    ring
  have left := mul_lt_mul_of_pos_left lo (show (0 : ℚ) < 2^(d+1) by positivity)
  have right := mul_le_mul_of_nonneg_left hi (show (0 : ℚ) ≤ 2^(d+1) by positivity)
  rw [scale, even] at left right
  refine ⟨2*m, 2*k+1, by omega, ?_, ?_⟩
  · push_cast
    exact ⟨left.le, right⟩
  · push_cast
    exact ⟨lower.le, upper⟩

private theorem stepDen_outputs {x r n b : ℚ} (hx : 0 < x) (hb : 0 < b)
    (hn : 0 < n) (repr : r*b = n) (rel : b = 3*n*x+1) :
    let C := 2/(9*n)
    let A := x/3+C-C/b
    let B := A-(n-1)/b
    H Paper.localFlux r (-x,x,-x) = A ∧ H Paper.localFlux r (-x,x+1,-x) = B ∧
      H Paper.localFlux r (x,-x-1,x) = -B ∧ H Paper.localFlux r (x,-x,x) = -A := by
  intro C A B
  have coeff : C*(9*n) = 2 := div_mul_cancel₀ _ (by positivity)
  have top : x-2*r*x^2 = A := by
    apply mul_right_cancel₀ hb.ne'
    dsimp only [A]
    rw [sub_mul (x/3+C), div_mul_cancel₀ _ hb.ne']
    calc
      _ = x*b - 2*n*x^2 := by rw [← repr]; ring
      _ = (x/3+C)*b-C := by
        rw [rel]
        linarith only [congrArg (fun t => t*x) coeff]
  have bot : x+1-r*(x+1)*(2*x+1) = B := by
    apply mul_right_cancel₀ hb.ne'
    dsimp only [B]
    rw [sub_mul A, div_mul_cancel₀ _ hb.ne', ← top]
    rw [← repr] at rel ⊢
    linarith only [rel]
  have h : x ≤ x+1 := by linarith
  rw [show -x-1 = -(x+1) by ring]
  simp only [H, local_eval, threeG, abs_neg, abs_of_pos hx, abs_of_pos (hx.trans_le h),
    max_eq_right h, max_eq_left h, max_self]
  rw [← bot, ← top]
  exact ⟨by ring, by ring, by ring, by ring⟩

private theorem stepDen_window {n : ℚ} (cases : n = 10 ∨ n = 11 ∨ n = 12) :
    let C := 2/(9*n)
    let L := (3*n-1)*Dₛ
    ∃ F : ℤ, (F : ℚ) < 3*2^108*(C-(C+n-1)/L) ∧ 3*2^108*C < (F : ℚ)+4 := by
  rcases cases with rfl | rfl | rfl
  · exact ⟨21634570243895115118877068038414, by decide +kernel⟩
  · exact ⟨19667791130813741017160970944012, by decide +kernel⟩
  · exact ⟨18028808536579262599064223365344, by decide +kernel⟩

/-- Tripling the fine boundaries and subtracting the same integer preserves a gap of
at least three. The open enclosure contains just three consecutive integers. -/
private theorem stepDen_unique {x n b : ℚ} (integral : x = (x.num.natAbs : ℚ))
    (cases : n = 10 ∨ n = 11 ∨ n = 12) (lower : (3*n-1)*Dₛ ≤ b) :
    let C := 2/(9*n)
    let A := x/3+C-C/b
    let B := A-(n-1)/b
    ∀ j k : ℤ, (2^108*B ≤ j ∧ (j : ℚ) ≤ 2^108*A) →
      (2^108*B ≤ k ∧ (k : ℚ) ≤ 2^108*A) → j = k := by
  intro C A B j k hj hk
  obtain ⟨F, lo, hi⟩ := stepDen_window cases
  let L := (3*n-1)*Dₛ
  have hn : 1 < n := by rcases cases with rfl | rfl | rfl <;> norm_num
  have hL : 0 < L := mul_pos (by linarith) (by decide +kernel)
  have hC : 0 < C := div_pos (by norm_num) (by linarith)
  have small : (C+n-1)/b ≤ (C+n-1)/L :=
    div_le_div_of_nonneg_left (by linarith) hL lower
  have pos := div_pos hC (hL.trans_le lower)
  have bot : B = x/3+C-(C+n-1)/b := by dsimp only [B, A]; ring
  let X : ℤ := x.num.natAbs
  have cast : x = (X : ℚ) := by simpa only [X, Int.cast_natCast] using integral
  have bounds (z : ℤ) (hz : 2^108*B ≤ z ∧ (z : ℚ) ≤ 2^108*A) :
      F < 3*z-2^108*X ∧ 3*z-2^108*X < F+4 := by
    change (F : ℚ) < 3*2^108*(C-(C+n-1)/L) at lo
    change 3*2^108*C < (F : ℚ)+4 at hi
    rw [bot] at hz
    dsimp only [A] at hz
    have left : (F : ℚ) < 3*z-2^108*(X : ℚ) := by
      linarith only [lo, small, hz.1, cast]
    have right : 3*(z : ℚ)-2^108*(X : ℚ) < F+4 := by
      linarith only [hi, pos, hz.2, cast]
    exact ⟨by exact_mod_cast left, by exact_mod_cast right⟩
  have bj := bounds j hj
  have bk := bounds k hk
  omega

/-- Conditional step denominator bound for the two integral one-unit center pairs. -/
theorem denominator_obstruction {x r : ℚ} {p : ℕ} (lt : p < 106)
    (hr : 0 < r) (hx : 0 < x) (integral : x = (x.num.natAbs : ℚ))
    (below : 3*r*x < 1) (box : r*(x+1) ≤ heightProposal)
    (wide : 1 < 2^108 * (r*(3*x+1) - 1))
    (hits :
      let drops := fun u v : Triple ℚ =>
        proposalIndex p (H Paper.localFlux r v) < proposalIndex p (H Paper.localFlux r u) ∧
        proposalIndex 106 (H Paper.localFlux r v) < proposalIndex 106 (H Paper.localFlux r u)
      drops (-x,x,-x) (-x,x+1,-x) ∨ drops (x,-x-1,x) (x,-x,x)) :
    3799999999999999999999999999999945 ≤ r.den := by
  by_contra! small
  obtain ⟨rel, lower, candidates⟩ := stepDen_reduce integral below box wide small
  have hb : 0 < (r.den : ℚ) := by exact_mod_cast r.pos
  have repr : r * (r.den : ℚ) = r.num := (eq_div_iff hb.ne').mp (Rat.num_div_den r).symm
  have cases : (r.num : ℚ) = 10 ∨ (r.num : ℚ) = 11 ∨ (r.num : ℚ) = 12 := by
    exact_mod_cast candidates
  obtain ⟨u, v, u', v'⟩ := stepDen_outputs hx hb ((mul_pos hr hb).trans_eq repr) repr rel
  have unique := stepDen_unique integral cases lower
  rcases hits with ⟨hp, hq⟩ | ⟨hp, hq⟩
  · rw [u, v] at hp hq
    obtain ⟨j, k, ne, hj, hk⟩ := stepDen_boundaries lt hp hq
    exact ne (unique j k hj hk)
  · rw [u', v'] at hp hq
    obtain ⟨j, k, ne, hj, hk⟩ := stepDen_boundaries lt hp hq
    have eq := unique (-j) (-k)
    simp only [mul_neg] at hj hk
    simp only [Int.cast_neg] at eq
    exact ne (neg_injective (eq
      ⟨le_neg.mpr hj.2, neg_le.mpr hj.1⟩ ⟨le_neg.mpr hk.2, neg_le.mpr hk.1⟩))

end NumSpec.Edge
