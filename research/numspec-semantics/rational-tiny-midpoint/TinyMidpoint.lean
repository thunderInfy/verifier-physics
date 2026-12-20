namespace NumSpec.Edge

private def tinyMidLeft (p : ℕ) : ℚ :=
  if p = 1 then -4 else if p = 2 then -5 else -2^p - 5

private def tinyMidStates (x b M : ℚ) : Bool :=
  decide (CompactStates (x,b,b) ∧ x.den = 1 ∧ b.den = 1 ∧ |x| ≤ M ∧ |b| ≤ M)

-- Check the flux computations independently of the step. Only a zero correction
-- needs the parity of the target index on the grid of spacing two.
private def tinyMidTest (p : ℕ) : Bool :=
  let m : ℚ := 2^p
  let b := -m - 1
  let a := tinyMidLeft p
  let D := center214D p a b b
  let E := center214D p (a+1) b b
  let i := -(2 : ℤ)^(p-1)
  decide (2 ≤ m ∧ tinyMidStates a b (4*m) = true ∧ tinyMidStates (a+1) b (4*m) = true ∧
    eval a b Paper.localFlux < eval (a+1) b Paper.localFlux ∧
    -4*m ≤ D ∧ D ≤ 0 ∧ 0 ≤ E ∧ E ≤ 4*m ∧ RN p D = D ∧ RN p E = E ∧
    (i : ℚ)*2 = -m ∧ (D = 0 → i % 2 = 0) ∧ (E = 0 → (i-1) % 2 = 0))

set_option maxHeartbeats 800000 in
private theorem tinyMidRange {p : ℕ} (hp : 1 ≤ p) (cap : p ≤ 106) : tinyMidTest p = true := by
  have block (i : ℕ) (hi : i ≤ 3) :
      (List.range' (1+32*i) (min 32 (106-32*i))).all tinyMidTest = true := by
    have cases : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 := by omega
    rcases cases with rfl | rfl | rfl | rfl <;> decide +kernel
  apply List.all_eq_true.mp (block ((p-1)/32) (by omega))
  exact List.mem_range'.mpr ⟨(p-1)%32, by omega, by omega⟩

private theorem tinyMidBox {x b M r c : ℚ} (data : tinyMidStates x b M = true)
    (pos : 0 < r) (small : r*M < c) :
    CompactDyadicStates (x,b,b) ∧ inBox r c (x,b,b) := by
  unfold tinyMidStates at data
  obtain ⟨size, dx, db, hx, hb⟩ := of_decide_eq_true data
  have box {y : ℚ} (hy : |y| ≤ M) := (mul_le_mul_of_nonneg_left hy pos.le).trans small.le
  refine ⟨⟨size, ?_⟩, box hx, box hb, box hb⟩
  intro q hq
  simp only [List.mem_cons, List.not_mem_nil, or_false, or_self] at hq
  rcases hq with rfl | rfl
  · exact ⟨0, dx⟩
  · exact ⟨0, db⟩

-- Stay in the binade of -m and select the indicated neighbor of -m-1.
private theorem tinyMidRound {p : ℕ} {m t : ℚ} (hm : m = 2^p) (size : 2 ≤ m)
    (small : -1 < t ∧ t < 1) (i : ℤ)
    (side : ((i : ℚ)*2 = -m ∧ t ≤ 0) ∨ ((i : ℚ)*2 = -m-2 ∧ 0 ≤ t))
    (tie : t = 0 → i % 2 = 0) :
    RN p (-m-1-t) = (i : ℚ)*2 := by
  let z := -m-1-t
  have neg : z < 0 := by dsimp [z]; linarith
  have exp : binaryExponent z = (p : ℤ) := by
    apply binaryExponent_eq _ neg.ne
    · rw [zpow_natCast, ← hm, abs_of_neg neg]
      dsimp [z]
      linarith
    · rw [zpow_add_one₀ (by norm_num : (2 : ℚ) ≠ 0), zpow_natCast, ← hm, abs_of_neg neg]
      dsimp [z]
      linarith
  have near : nearestEvenInt (z/2) = i := by
    apply nearestEvenInt_eq
    dsimp [z]
    by_cases h : t = 0
    · right
      refine ⟨?_, Int.even_iff.mpr (tie h)⟩
      rcases side with ⟨eq, _⟩ | ⟨eq, _⟩
      · rw [abs_of_neg (by linarith)]
        linarith
      · rw [abs_of_pos (by linarith)]
        linarith
    · left
      rw [abs_lt]
      rcases side with ⟨eq, le⟩ | ⟨eq, le⟩
      · constructor <;> linarith [le.lt_of_ne h]
      · constructor <;> linarith [le.lt_of_ne (Ne.symm h)]
  change RN p z = _
  simp only [RN, if_neg neg.ne, exp, show (p : ℤ)+1-p = 1 by omega, zpow_one, near]

private theorem tinyMidScale {p n : ℕ} {D : ℚ} (fixed : RN p D = D) :
    RN p ((1 / 2^n) * D) = (1 / 2^n) * D := by
  rw [mul_comm, one_div, ← zpow_natCast, ← zpow_neg, fluxGrid_scale, fixed]

/-- For any positive bound and tolerance, only the left neighbor needs to move. -/
theorem compactDyadic_tiny_spurious {p : ℕ} (hp : 1 ≤ p) (cap : p ≤ 106)
    (c : ℚ) (hc : 0 < c) (ε : ℚ) (hε : 0 < ε) :
    ∃ w : Witness, 0 < w.lam ∧ w.lam < ε ∧
      CompactDyadicStates w.u ∧ CompactDyadicStates w.v ∧
      H Paper.localFlux w.lam w.u < H Paper.localFlux w.lam w.v ∧
      check ⟨Paper.localFlux,c⟩ w = false ∧ checkRounded p ⟨Paper.localFlux,c⟩ w = true := by
  let m : ℚ := 2^p
  let b := -m - 1
  let a := tinyMidLeft p
  let i := -(2 : ℤ)^(p-1)
  let D := center214D p a b b
  let E := center214D p (a+1) b b
  have test := tinyMidRange hp cap
  unfold tinyMidTest at test
  obtain ⟨size, u, v, flux, dmin, dmax, emin, emax, df, ef, idx, dtie, etie⟩ :=
    of_decide_eq_true test
  have scale : 0 < 4*m := by positivity
  let δ := min ε (min c 1 / (4*m))
  have hδ : 0 < δ := by unfold δ; positivity
  obtain ⟨n, hn⟩ := pow_unbounded_of_one_lt (1/δ) (by decide : (1 : ℚ) < 2)
  let r : ℚ := 1/2^n
  have pos : 0 < r := by positivity
  have small : r < δ := by
    rw [div_lt_iff₀ hδ, mul_comm] at hn
    exact (div_lt_iff₀ (by positivity : (0 : ℚ) < 2^n)).mpr hn
  obtain ⟨tol, step⟩ := lt_min_iff.mp small
  obtain ⟨box, gap⟩ := lt_min_iff.mp ((lt_div_iff₀ scale).mp step)
  obtain ⟨cu, bu⟩ := tinyMidBox u pos box
  obtain ⟨cv, bv⟩ := tinyMidBox v pos box
  have up : H Paper.localFlux r (a,b,b) < H Paper.localFlux r (a+1,b,b) :=
    sub_lt_sub_left (mul_lt_mul_of_pos_left (sub_lt_sub_left flux _) pos) _
  have left : HRounded p Paper.localFlux r (a,b,b) = -m := by
    change RN p (-m-1-RN p ((1/2^n)*D)) = -m
    rw [tinyMidScale df]
    have nonpos : r*D ≤ 0 := mul_nonpos_of_nonneg_of_nonpos pos.le dmax
    have lo : -1 < r*D := by
      have h : -(4*m) ≤ D := by rw [← neg_mul]; exact dmin
      exact (neg_lt_neg gap).trans_le (by rw [← mul_neg]; exact mul_le_mul_of_nonneg_left h pos.le)
    exact (tinyMidRound rfl size ⟨lo, nonpos.trans_lt (by decide)⟩ i (.inl ⟨idx, nonpos⟩)
      (fun h => dtie ((mul_eq_zero.mp h).resolve_left pos.ne'))).trans idx
  have right : HRounded p Paper.localFlux r (a+1,b,b) = -m-2 := by
    change RN p (-m-1-RN p ((1/2^n)*E)) = -m-2
    rw [tinyMidScale ef]
    have nonneg : 0 ≤ r*E := mul_nonneg pos.le emin
    have hi : r*E < 1 := (mul_le_mul_of_nonneg_left emax pos.le).trans_lt gap
    have j : ((i-1 : ℤ) : ℚ)*2 = -m-2 := by
      rw [Int.cast_sub, Int.cast_one, sub_mul, one_mul, idx]
    exact (tinyMidRound rfl size ⟨lt_of_lt_of_le (by decide) nonneg, hi⟩ (i-1) (.inr ⟨j, nonneg⟩)
      (fun h => etie ((mul_eq_zero.mp h).resolve_left pos.ne'))).trans j
  refine ⟨⟨r, (a,b,b), (a+1,b,b)⟩, pos, tol, cu, cv, up, ?_, ?_⟩
  · rw [check, decide_eq_false_iff_not]
    exact fun h => up.not_ge h.2.2.2.2.le
  · rw [checkRounded, decide_eq_true_eq]
    refine ⟨pos, bu, bv, ⟨le_add_of_nonneg_right zero_le_one, le_rfl, le_rfl⟩, ?_⟩
    exact right.trans_lt ((sub_lt_self _ (by decide : (0 : ℚ) < 2)).trans_eq left.symm)

/-- Agreement for all rational steps at a positive CFL bound requires at least 107 bits. -/
theorem compactDyadic_tiny_lower {p : ℕ} (hp : 1 ≤ p) (c : ℚ) (hc : 0 < c)
    (agree : ∀ w : Witness, CompactDyadicStates w.u → CompactDyadicStates w.v →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) : 107 ≤ p := by
  by_contra! low
  obtain ⟨w, _, _, u, v, _, miss, hit⟩ :=
    compactDyadic_tiny_spurious hp (by omega) c hc 1 one_pos
  exact Bool.noConfusion (hit.symm.trans ((agree w u v).trans miss))

end NumSpec.Edge
