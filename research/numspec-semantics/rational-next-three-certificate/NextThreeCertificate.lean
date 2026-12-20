namespace NumSpec.Edge

/-- Update in units of 2^(-323) when the center sets both speeds.
The small neighbor is on the left for e = -1 and on the right for e = 1. -/
private def nextThreeCertValue (e : ℤ) (i j : ℕ) (X : ℤ) : ℤ :=
  let B : ℤ := 2^106
  let T : ℤ := first428Lower + 1
  let c := B * (T - i)
  let Y := B * (j - T)
  32 * B^2 * c - 3 * (e * (X^2 - Y^2) + 2 * c * (2*c - X - Y))

private def nextThreeCertSlope (e : ℤ) (i u n : ℕ) : ℤ :=
  6 * (((i : ℤ) - u) * 2^106 - e*n)

private def nextThreeCertOffset (e : ℤ) (i u j J n : ℕ) : ℤ :=
  nextThreeCertValue e u J n - nextThreeCertValue e i j 0

private def nextThreeCertTest (e : ℤ) (i u j J n : ℕ) : Bool :=
  let L := nextThreeCertSlope e i u n
  let C := nextThreeCertOffset e i u j J n
  let r := C % L
  decide ((64 < r ∧ 64 < L - r) ∨
    (64 < L ∧ r = 0 ∧ e = 1 ∧ i = 3 ∧ u = 0 ∧ j = 3 ∧ n = 0 ∧
      ((J = 4 ∧ -(C/L) = -3*2^105) ∨ (J = 5 ∧ -(C/L) = -3*2^106))))

/-- Each displacement contributes one left row and all admissible right rows. -/
private theorem nextThreeCertTable {i u j J n : ℕ}
    (hu : u < i) (hj : i ≤ j) (hJ : j ≤ J ∧ 2*(i+u)+J ≤ 11) (hn : n ≤ 9) :
    nextThreeCertTest (-1) i u j j n = true ∧ nextThreeCertTest 1 i u j J n = true := by
  have table : (List.range' 1 3).all (fun a =>
      (List.range a).all fun b =>
        (List.range' a (12-2*(a+b)-a)).all fun k =>
          (List.range 10).all fun m =>
            nextThreeCertTest (-1) a b k k m &&
              (List.range' k (12-2*(a+b)-k)).all fun l =>
                nextThreeCertTest 1 a b k l m) = true := by
    decide +kernel
  have lower := List.all_eq_true.mp table i (List.mem_range'_1.mpr ⟨by omega, by omega⟩)
  have upper := List.all_eq_true.mp lower u (List.mem_range.mpr hu)
  have row := List.all_eq_true.mp upper j (List.mem_range'_1.mpr ⟨hj, by omega⟩)
  have pair := Bool.and_eq_true_iff.mp (List.all_eq_true.mp row n (List.mem_range.mpr (by omega)))
  exact ⟨pair.1, List.all_eq_true.mp pair.2 J (List.mem_range'_1.mpr ⟨hJ.1, by omega⟩)⟩

/-- Only a zero remainder at the exact root can avoid the strict bound. -/
private theorem nextThreeCertResidue (C L X : ℤ)
    (bounds : (64 < C % L ∧ 64 < L - C % L) ∨ (64 < L ∧ C % L = 0)) :
    64 < |C + L*X| ∨ (C % L = 0 ∧ X = -(C/L) ∧ C + L*X = 0) := by
  have pos : 0 ≤ L := by omega
  have split : C + L*X = C % L + L*(C/L + X) := by
    rw [mul_add, ← add_assoc, Int.emod_add_mul_ediv]
  rw [split]
  rcases lt_trichotomy (C/L + X) 0 with neg | zero | pos'
  · have step := mul_le_mul_of_nonneg_left (show C/L + X ≤ -1 by omega) pos
    rw [mul_neg_one] at step
    left
    exact lt_of_lt_of_le (by omega) (neg_le_abs _)
  · rw [zero, mul_zero, add_zero]
    rcases bounds with h | h
    · exact Or.inl (lt_of_lt_of_le h.1 (le_abs_self _))
    · exact Or.inr ⟨h.2, by omega, h.2⟩
  · have step := mul_le_mul_of_nonneg_left (show 1 ≤ C/L + X by omega) pos
    rw [mul_one] at step
    left
    exact lt_of_lt_of_le (by omega) (le_abs_self _)

private theorem nextThreeCertGap {e X : ℤ} {i u j J n : ℕ}
    (test : nextThreeCertTest e i u j J n = true) :
    let hi := (nextThreeCertValue e u J (X+n) : ℚ)/2^323
    let lo := (nextThreeCertValue e i j X : ℚ)/2^323
    64/2^323 < |hi - lo| ∨
      (e = 1 ∧ hi = lo ∧ i = 3 ∧ u = 0 ∧ j = 3 ∧ n = 0 ∧
       ((J = 4 ∧ (X : ℚ)/2^106 = -3/2) ∨ (J = 5 ∧ (X : ℚ)/2^106 = -3))) := by
  let C := nextThreeCertOffset e i u j J n
  let L := nextThreeCertSlope e i u n
  have linear : nextThreeCertValue e u J (X+n) - nextThreeCertValue e i j X = C + L*X := by
    unfold C L nextThreeCertOffset nextThreeCertSlope nextThreeCertValue
    push_cast
    ring
  unfold nextThreeCertTest at test
  dsimp only at test ⊢
  have row := of_decide_eq_true test
  have bounds : (64 < C % L ∧ 64 < L - C % L) ∨ (64 < L ∧ C % L = 0) :=
    row.imp_right fun h => ⟨h.1, h.2.1⟩
  rcases nextThreeCertResidue C L X bounds with gap | ⟨rem, root, eq⟩
  · left
    rw [← linear] at gap
    have positive : (0 : ℚ) < 2^323 := by decide +kernel
    rw [← sub_div, abs_div, abs_of_pos positive]
    apply (div_lt_div_iff_of_pos_right positive).mpr
    exact_mod_cast gap
  · right
    rcases row with ordinary | ⟨_, _, he, hi, hu, hj, hn, cases⟩
    · exact absurd ordinary.1 (by change ¬64 < C % L; omega)
    refine ⟨he, ?_, hi, hu, hj, hn, ?_⟩
    · rw [sub_eq_zero.mp (linear.trans eq)]
    · rcases cases with ⟨hJ, hx⟩ | ⟨hJ, hx⟩
      · exact Or.inl ⟨hJ, by rw [root.trans hx]; decide +kernel⟩
      · exact Or.inr ⟨hJ, by rw [root.trans hx]; decide +kernel⟩

set_option exponentiation.threshold 323 in
/-- The center dominates both absolute neighbors even at a speed tie. -/
private theorem nextThreeCertFaces {i j : ℕ} {X : ℤ}
    (hi : i ≤ 3) (hj : i ≤ j) (cap : j ≤ 11) (hx : |(X : ℚ)/2^106| ≤ 4) :
    let T := (first428Lower : ℚ) + 1
    let b := T - i
    let y := (j : ℚ) - T
    let x := (X : ℚ)/2^106
    let h := H Paper.localFlux first428Step
    h (x,b,y) = (nextThreeCertValue (-1) i j X : ℚ)/2^323 ∧
    h (y,b,x) = (nextThreeCertValue 1 i j X : ℚ)/2^323 := by
  have large : (10 : ℚ) ≤ first428Lower := by decide +kernel
  have h₁ : (i : ℚ) ≤ 3 := by exact_mod_cast hi
  have h₂ : (i : ℚ) ≤ j := by exact_mod_cast hj
  have h₃ : (j : ℚ) ≤ 11 := by exact_mod_cast cap
  have hb : (0 : ℚ) ≤ first428Lower + 1 - (i : ℚ) := by linarith
  have small := hx.trans (show (4 : ℚ) ≤ first428Lower + 1 - (i : ℚ) by linarith)
  have far : |(j : ℚ) - (first428Lower + 1)| ≤ first428Lower + 1 - (i : ℚ) := by
    rw [abs_le]
    constructor <;> linarith
  simp only [H, local_eval, threeG, abs_of_nonneg hb, max_eq_left small, max_eq_right small,
    max_eq_left far, max_eq_right far, nextThreeCertValue, first428Step]
  push_cast
  constructor <;> ring

/-- Both exceptional rows really attain equality in the original update. -/
private theorem nextThreeCertTies :
    let T := (first428Lower : ℚ) + 1
    let h := H Paper.localFlux first428Step
    h (4-T,T,-3/2) = h (3-T,T-3,-3/2) ∧
    h (5-T,T,-3) = h (3-T,T-3,-3) := by
  decide +kernel

/-- Exact gaps and the two possible equalities on the next step-three grid. -/
theorem compactDyadic_next_three_certificate {i u j J n : ℕ} {X : ℤ}
    (hu : u < i) (hj : i ≤ j) (hJ : j ≤ J ∧ 2*(i+u)+J ≤ 11) (hn : n ≤ 9)
    (hx : |(X : ℚ)/2^106| ≤ 4) (hx' : |((X : ℚ)+n)/2^106| ≤ 4) :
    let T := (first428Lower : ℚ) + 1
    let x := (X : ℚ)/2^106
    let x' := ((X : ℚ)+n)/2^106
    let h := H Paper.localFlux first428Step
    (J = j → 64/2^323 < |h (x',T-u,(J : ℚ)-T) - h (x,T-i,(j : ℚ)-T)|) ∧
    (64/2^323 < |h ((J : ℚ)-T,T-u,x') - h ((j : ℚ)-T,T-i,x)| ∨
      (h ((J : ℚ)-T,T-u,x') = h ((j : ℚ)-T,T-i,x) ∧
       i = 3 ∧ u = 0 ∧ j = 3 ∧ n = 0 ∧
       ((J = 4 ∧ x = -3/2) ∨ (J = 5 ∧ x = -3)))) := by
  obtain ⟨left, right⟩ := nextThreeCertTable hu hj hJ hn
  have lo := nextThreeCertFaces (by omega : i ≤ 3) hj (by omega) hx
  have up := nextThreeCertFaces (X := X+n) (by omega : u ≤ 3) (by omega : u ≤ J)
    (by omega) (by push_cast; exact hx')
  simp only [Int.cast_add, Int.cast_natCast] at up
  dsimp only
  rw [lo.1, lo.2, up.1, up.2]
  constructor
  · intro eq
    subst J
    exact (nextThreeCertGap left).resolve_right fun h => absurd h.1 (by decide)
  · exact (nextThreeCertGap right).imp_right fun h => h.2

end NumSpec.Edge
