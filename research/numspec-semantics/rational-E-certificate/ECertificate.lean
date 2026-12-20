namespace NumSpec.Edge

/-- Update in units of 2^(-323) with the small coordinate on the left for
e = -1 and on the right for e = 1. Both speeds use the center. -/
private def eCertValue (e : ℤ) (i k : ℕ) (X : ℤ) : ℤ :=
  let B : ℤ := 2^106
  let c := B * (first428Lower - (i : ℤ))
  let Y := B * ((k : ℤ) - first428Lower)
  32 * B^2 * c - 3 * (e * (X^2 - Y^2) + 2 * c * (2*c - X - Y))

private def eCertSlope (e : ℤ) (i n : ℕ) : ℤ :=
  6 * (i * (2 : ℤ)^106 - e*n)

private def eCertOffset (e : ℤ) (i k K n : ℕ) : ℤ :=
  eCertValue e 0 K n - eCertValue e i k 0

private def eCertTest (e : ℤ) (i k K n : ℕ) : Bool :=
  let L := eCertSlope e i n
  let r := eCertOffset e i k K n % L
  decide (665 ≤ r ∧ 665 ≤ L - r)

/-- For each lower deficit and displacement, check one fixed far right
coordinate and every permitted far left coordinate. -/
private theorem eCertTable {i k K n : ℕ}
    (hi : 1 ≤ i ∧ i ≤ 2) (hk : i ≤ k ∧ 2*i+k ≤ 6)
    (hK : k ≤ K ∧ K ≤ 8) (hn : n ≤ 6) :
    eCertTest (-1) i k k n = true ∧ eCertTest 1 i k K n = true := by
  have table : (List.range' 1 2).all (fun a =>
      (List.range' a (7-3*a)).all fun b =>
        (List.range 7).all fun m =>
          eCertTest (-1) a b b m &&
            (List.range' b (9-b)).all fun j => eCertTest 1 a b j m) = true := by
    decide +kernel
  have row := List.all_eq_true.mp table i (List.mem_range'_1.mpr ⟨hi.1, by omega⟩)
  have col := List.all_eq_true.mp row k (List.mem_range'_1.mpr ⟨hk.1, by omega⟩)
  have pair := Bool.and_eq_true_iff.mp (List.all_eq_true.mp col n (List.mem_range.mpr (by omega)))
  exact ⟨pair.1, List.all_eq_true.mp pair.2 K (List.mem_range'_1.mpr ⟨hK.1, by omega⟩)⟩

/-- The remainder and its preceding translate bound the two half-lines. -/
private theorem eCertResidue (C L X : ℤ) (bounds : 665 ≤ C % L ∧ 665 ≤ L - C % L) :
    665 ≤ |C + L*X| := by
  have pos : 0 ≤ L := by omega
  have split : C + L*X = C % L + L*(C/L + X) := by
    rw [mul_add, ← add_assoc, Int.emod_add_mul_ediv]
  rw [split]
  by_cases side : 0 ≤ C/L + X
  · exact le_trans (le_add_of_le_of_nonneg bounds.1 (mul_nonneg pos side)) (le_abs_self _)
  · have step := mul_le_mul_of_nonneg_left (show C/L + X ≤ -1 by omega) pos
    refine le_trans ?_ (neg_le_abs _)
    rw [mul_neg_one] at step
    omega

private theorem eCertGap {e X : ℤ} {i k K n : ℕ}
    (test : eCertTest e i k K n = true) :
    64/2^323 < |(eCertValue e 0 K (X+n) : ℚ)/2^323 - (eCertValue e i k X : ℚ)/2^323| := by
  have linear : eCertValue e 0 K (X+n) - eCertValue e i k X =
      eCertOffset e i k K n + eCertSlope e i n * X := by
    unfold eCertOffset eCertSlope eCertValue
    push_cast
    ring
  have bound : (64 : ℤ) < |eCertValue e 0 K (X+n) - eCertValue e i k X| := by
    rw [linear]
    exact lt_of_lt_of_le (by decide : (64 : ℤ) < 665) (eCertResidue _ _ _ (of_decide_eq_true test))
  rw [← sub_div, abs_div, abs_of_pos (by decide +kernel : (0 : ℚ) < 2^323)]
  apply (div_lt_div_iff_of_pos_right (by decide +kernel : (0 : ℚ) < 2^323)).mpr
  exact_mod_cast bound

set_option exponentiation.threshold 323 in
/-- At either endpoint the bounds place both faces on the center branch,
including equality of the absolute speeds. -/
private theorem eCertFaces {i k : ℕ} {X : ℤ}
    (hi : i ≤ 2) (hk : i ≤ k) (cap : k ≤ 8) (hx : |(X : ℚ)/2^106| ≤ 4) :
    let b := (first428Lower : ℚ) - i
    let y := (k : ℚ) - first428Lower
    let x := (X : ℚ)/2^106
    let h := H Paper.localFlux first428Step
    h (x,b,y) = (eCertValue (-1) i k X : ℚ)/2^323 ∧
    h (y,b,x) = (eCertValue 1 i k X : ℚ)/2^323 := by
  have large : (10 : ℚ) ≤ first428Lower := by decide +kernel
  have h₁ : (i : ℚ) ≤ 2 := by exact_mod_cast hi
  have h₂ : (i : ℚ) ≤ k := by exact_mod_cast hk
  have h₃ : (k : ℚ) ≤ 8 := by exact_mod_cast cap
  have hb : (0 : ℚ) ≤ first428Lower - (i : ℚ) := by linarith
  have small := hx.trans (show (4 : ℚ) ≤ first428Lower - (i : ℚ) by linarith)
  have far : |(k : ℚ) - first428Lower| ≤ first428Lower - (i : ℚ) := by
    rw [abs_le]
    constructor <;> linarith
  simp only [H, local_eval, threeG, abs_of_nonneg hb, max_eq_left small, max_eq_right small,
    max_eq_left far, max_eq_right far, eCertValue, first428Step]
  push_cast
  constructor <;> ring

/-- Exact separation at the step-three boundary for the reduced integer cases. -/
theorem compactDyadic_E_certificate {i k K n : ℕ} {X : ℤ}
    (hi : 1 ≤ i ∧ i ≤ 2) (hk : i ≤ k ∧ 2*i+k ≤ 6)
    (hK : k ≤ K ∧ K ≤ 8) (hn : n ≤ 6)
    (hx : |(X : ℚ)/2^106| ≤ 4) (hx' : |((X : ℚ)+n)/2^106| ≤ 4) :
    let S : ℚ := first428Lower
    let x := (X : ℚ)/2^106
    let x' := ((X : ℚ)+n)/2^106
    let h := H Paper.localFlux first428Step
    (K = k → 64/2^323 < |h (x',S,(K : ℚ)-S) - h (x,S-i,(k : ℚ)-S)|) ∧
    64/2^323 < |h ((K : ℚ)-S,S,x') - h ((k : ℚ)-S,S-i,x)| := by
  obtain ⟨left, right⟩ := eCertTable hi hk hK hn
  have lo := eCertFaces hi.2 hk.1 (hK.1.trans hK.2) hx
  have up := eCertFaces (X := X+n) (by decide : 0 ≤ 2) (Nat.zero_le K) hK.2
    (by push_cast; exact hx')
  simp only [Nat.cast_zero, sub_zero, Int.cast_add, Int.cast_natCast] at up
  dsimp only
  rw [lo.1, lo.2, up.1, up.2]
  exact ⟨fun eq => eCertGap (eq.symm ▸ left), eCertGap right⟩

end NumSpec.Edge
