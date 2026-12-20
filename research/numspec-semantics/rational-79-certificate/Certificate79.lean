namespace NumSpec.Edge

/-- Each pair records the step numerator and the integer 2^106 T. -/
private def grid79CertSteps : List (ℤ × ℤ) :=
  [(7, 3008922619101633905654800790962043644828962645450057268739440640),
   (9, 2340273148190159704398178392970487404826794791648010741131247616)]

/-- With the small field on the left use e = -1. Moving it to the right
reverses just the difference of squares in the flux increment. -/
private def grid79CertUpdate (ℓ A e : ℤ) (m k : ℕ) (X : ℤ) : ℤ :=
  let B : ℤ := 2^106
  let c := A - m * (2 : ℤ)^105
  let Y := k * (2 : ℤ)^105 - A
  32 * B^2 * c - ℓ * (e * (X^2 - Y^2) + 2*c*(2*c - X - Y))

private def grid79CertSlope (ℓ e : ℤ) (m n : ℕ) : ℤ :=
  ℓ * (m * (2 : ℤ)^106 - 2*e*n)

private def grid79CertRow (ℓ A e : ℤ) (m k K n : ℕ) : Bool :=
  let C := grid79CertUpdate ℓ A e 0 K n - grid79CertUpdate ℓ A e m k 0
  let L := grid79CertSlope ℓ e m n
  let d := C % L
  decide (2^24 < d ∧ 2^24 < L - d)

/-- For each lower endpoint and displacement, test the unchanged far
right field once and the whole interval of possible far left fields. -/
private theorem grid79CertTable {ℓ A : ℤ} {m k K n : ℕ}
    (step : (ℓ, A) ∈ grid79CertSteps)
    (hm : 1 ≤ m ∧ m ≤ 2) (hk : m ≤ k) (hK : k ≤ K ∧ K ≤ 8) (hn : n ≤ 2) :
    grid79CertRow ℓ A (-1) m k k n = true ∧ grid79CertRow ℓ A 1 m k K n = true := by
  have all : grid79CertSteps.all (fun s =>
      [1, 2].all fun i =>
        (List.range' i (9-i)).all fun j =>
          (List.range 3).all fun a =>
            grid79CertRow s.1 s.2 (-1) i j j a &&
              (List.range' j (9-j)).all fun b => grid79CertRow s.1 s.2 1 i j b a) = true := by
    decide +kernel
  have rows := List.all_eq_true.mp all (ℓ, A) step
  have member : m ∈ [1, 2] := by
    simp only [List.mem_cons, List.not_mem_nil]
    omega
  have lower := List.all_eq_true.mp rows m member
  have far := List.all_eq_true.mp lower k (List.mem_range'_1.mpr ⟨hk, by omega⟩)
  obtain ⟨left, right⟩ := Bool.and_eq_true_iff.mp
    (List.all_eq_true.mp far n (List.mem_range.mpr (by omega)))
  exact ⟨left, List.all_eq_true.mp right K (List.mem_range'_1.mpr ⟨hK.1, by omega⟩)⟩

/-- The quotient shifts X to one of the two sides of the sign change. -/
private theorem grid79CertDistance (C L X : ℤ)
    (bounds : 2^24 < C % L ∧ 2^24 < L - C % L) : 2^24 < |C + L*X| := by
  have pos : 0 < L := by
    have : (0 : ℤ) < 2^24 := by decide
    omega
  have shift : C + L*X = C % L + L*(C/L + X) := by
    rw [mul_add, ← add_assoc, Int.emod_add_mul_ediv]
  rw [shift]
  rcases le_or_gt 0 (C/L + X) with h | h
  · exact lt_of_lt_of_le (lt_add_of_lt_of_nonneg bounds.1 (mul_nonneg pos.le h)) (le_abs_self _)
  · have upper := mul_le_mul_of_nonneg_left (show C/L + X ≤ -1 by omega) pos.le
    rw [mul_neg_one] at upper
    refine lt_of_lt_of_le ?_ (neg_le_abs _)
    omega

set_option exponentiation.threshold 323 in
private theorem grid79CertGap {ℓ A e X : ℤ} {m k K n : ℕ}
    (row : grid79CertRow ℓ A e m k K n = true) :
    1/2^299 < |(grid79CertUpdate ℓ A e 0 K (X+n) : ℚ)/2^323 -
      (grid79CertUpdate ℓ A e m k X : ℚ)/2^323| := by
  let C := grid79CertUpdate ℓ A e 0 K n - grid79CertUpdate ℓ A e m k 0
  have affine : grid79CertUpdate ℓ A e 0 K (X+n) - grid79CertUpdate ℓ A e m k X =
      C + grid79CertSlope ℓ e m n * X := by
    unfold C grid79CertSlope grid79CertUpdate
    push_cast
    ring
  have sep := grid79CertDistance C (grid79CertSlope ℓ e m n) X (of_decide_eq_true row)
  rw [← affine] at sep
  have scale : (1 : ℚ)/2^299 = 2^24/2^323 := by decide +kernel
  have pos : (0 : ℚ) < 2^323 := by decide +kernel
  rw [scale, ← sub_div, abs_div, abs_of_pos pos, div_lt_div_iff_of_pos_right pos]
  exact_mod_cast sep

set_option exponentiation.threshold 323 in
/-- Both interfaces can use the center speed even when the far field
has exactly the same magnitude as the center. -/
private theorem grid79CertFaces {ℓ A X : ℤ} {r T : ℚ} {m k : ℕ}
    (hr : r = (ℓ : ℚ)/2^109) (ht : T = (A : ℚ)/2^106) (large : 10 ≤ T)
    (hm : m ≤ 2) (hk : m ≤ k) (cap : k ≤ 8) (hx : |(X : ℚ)/2^106| ≤ 4) :
    let x := (X : ℚ)/2^106
    let b := T - (m : ℚ)/2
    let y := (k : ℚ)/2 - T
    let h := H Paper.localFlux r
    h (x,b,y) = (grid79CertUpdate ℓ A (-1) m k X : ℚ)/2^323 ∧
    h (y,b,x) = (grid79CertUpdate ℓ A 1 m k X : ℚ)/2^323 := by
  have h₁ : (m : ℚ) ≤ 2 := by exact_mod_cast hm
  have h₂ : (m : ℚ) ≤ k := by exact_mod_cast hk
  have h₃ : (k : ℚ) ≤ 8 := by exact_mod_cast cap
  have hb : 4 ≤ T - (m : ℚ)/2 := by linarith
  have pos : 0 ≤ T - (m : ℚ)/2 := by linarith
  have small := hx.trans hb
  have far : |(k : ℚ)/2 - T| ≤ T - (m : ℚ)/2 := by
    rw [abs_le]
    constructor <;> linarith
  simp only [H, local_eval, threeG, abs_of_nonneg pos, max_eq_left small, max_eq_right small,
    max_eq_left far, max_eq_right far, grid79CertUpdate]
  rw [hr, ht]
  push_cast
  constructor <;> ring

/-- Exact rational separation for the two half-grid steps with the
specified integer offsets and small fields. -/
theorem compactDyadic_79_certificate {r T : ℚ} {m k K n : ℕ} {X : ℤ}
    (step : (r = 7/2^109 ∧ T = 74175669407640394693292804703145/2) ∨
            (r = 9/2^109 ∧ T = 57692187317053640317005514769113/2))
    (hm : 1 ≤ m ∧ m ≤ 2) (hk : m ≤ k) (hK : k ≤ K ∧ K ≤ 8) (hn : n ≤ 2)
    (hx : |(X : ℚ)/2^106| ≤ 4) (hx' : |((X : ℚ)+n)/2^106| ≤ 4) :
    let x := (X : ℚ)/2^106
    let x' := ((X : ℚ)+n)/2^106
    let h := H Paper.localFlux r
    (K = k → 1/2^299 < |h (x',T,(K : ℚ)/2-T) - h (x,T-(m : ℚ)/2,(k : ℚ)/2-T)|) ∧
    1/2^299 < |h ((K : ℚ)/2-T,T,x') - h ((k : ℚ)/2-T,T-(m : ℚ)/2,x)| := by
  have params : ∃ ℓ A : ℤ, (ℓ, A) ∈ grid79CertSteps ∧
      r = (ℓ : ℚ)/2^109 ∧ T = (A : ℚ)/2^106 ∧ 10 ≤ T := by
    rcases step with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact ⟨7, grid79CertSteps[0]!.2, by decide +kernel⟩
    · exact ⟨9, grid79CertSteps[1]!.2, by decide +kernel⟩
  obtain ⟨ℓ, A, mem, hr, ht, large⟩ := params
  obtain ⟨left, right⟩ := grid79CertTable mem hm hk hK hn
  have lo := grid79CertFaces hr ht large hm.2 hk (hK.1.trans hK.2) hx
  have up := grid79CertFaces (X := X+n) hr ht large (by decide : 0 ≤ 2) (Nat.zero_le K) hK.2
    (by
      push_cast
      exact hx')
  simp only [Nat.cast_zero, zero_div, sub_zero, Int.cast_add, Int.cast_natCast] at up
  dsimp only
  rw [lo.1, lo.2, up.1, up.2]
  exact ⟨fun eq => grid79CertGap (eq.symm ▸ left), grid79CertGap right⟩

end NumSpec.Edge
