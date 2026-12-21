namespace NumSpec.Edge

def range424Next : ℚ :=
  (↑(96*(first428Lower+1027001)+8070558 : ℕ) : ℚ)/2^114

-- In units of 2^(-114) the closed guard is A + 3/5.
private def r424ContactA : ℤ := ↑(96*(first428Lower+1027001)+8070553 : ℕ)
private def r424ContactN : ℤ := ↑(96*(first428Lower+1027001)+8070558 : ℕ)

private theorem r424ContactGap {k M i : ℤ} (kl : 3 ≤ k) (ku : k ≤ 102)
    (mesh : M = range424Mesh k) (lo : r424ContactA*M < 32*k*i) :
    r424ContactN*M ≤ 32*k*i := by
  have checked : (List.range 100).all (fun j =>
      let s := (j : ℤ) + 3
      let m := range424Mesh s
      decide (r424ContactN*m ≤ 32*s*(r424ContactA*m/(32*s)+1))) = true := by
    decide +kernel
  have row := List.all_eq_true.mp checked (k-3).toNat (List.mem_range.mpr (by omega))
  simp only [show (↑(k-3).toNat : ℤ) + 3 = k by omega, ← mesh, decide_eq_true_eq] at row
  have pos : 0 < 32*k := by omega
  have lt : r424ContactA*M/(32*k) < i :=
    (Int.ediv_lt_iff_lt_mul pos).mpr (by rwa [mul_comm i])
  exact row.trans (mul_le_mul_of_nonneg_left (Int.add_one_le_of_lt lt) pos.le)

private theorem r424ContactCoord {k : ℤ} (kl : 3 ≤ k) (ku : k ≤ 102)
    {x : ℚ} (hx : MarginState x) (hi : (k : ℚ)/2^109 * |x| < range424Next) :
    (k : ℚ)/2^109 * |x| ≤ (16*2^106/5 + 3333210)/2^109 := by
  by_contra! above
  have kp : 0 < (k : ℚ) := by exact_mod_cast (show 0 < k by omega)
  have large : 16*2^106/(5*(k : ℚ)) < |x| := by
    rw [div_lt_iff₀ (by positivity)]
    linarith only [above]
  let M := range424Mesh k
  have mp : 0 < (M : ℚ) := by
    have h : 1 ≤ M := (compactDyadic_424_scale kl ku rfl).1
    exact_mod_cast (show 0 < M by omega)
  obtain ⟨i, eq⟩ := compactDyadic_424_mesh kl ku (M := M) rfl rfl hx
    (le_trans (sub_le_self _ (by norm_num)) large.le)
  have scale : (k : ℚ)/2^109 * |x| = (32*(k : ℚ)*↑|i|/M)/2^114 := by
    rw [eq, abs_div, abs_of_pos mp, Int.cast_abs]
    ring
  have guard : (16*2^106/5 + 3333210 : ℚ)/2^109 =
      (r424ContactA + (3/5 : ℚ))/2^114 := by decide +kernel
  have next : range424Next = (r424ContactN : ℚ)/2^114 := by
    rw [range424Next, r424ContactN, Int.cast_natCast]
  rw [guard, scale, div_lt_div_iff_of_pos_right (by positivity)] at above
  rw [next, scale, div_lt_div_iff_of_pos_right (by positivity), div_lt_iff₀ mp] at hi
  have lo : (r424ContactA : ℚ)*M < 32*(k : ℚ)*↑|i| :=
    (lt_div_iff₀ mp).mp ((lt_add_of_pos_right _ (by norm_num : (0 : ℚ) < 3/5)).trans above)
  have gap := r424ContactGap kl ku (M := M) (i := |i|) rfl (by exact_mod_cast lo)
  exact hi.not_ge (by exact_mod_cast gap)

theorem compactDyadic_424_contact {p : ℕ} (hp : 424 ≤ p)
    (agree : ∀ d : ℚ, d ≤ (16*2^106/5 + 3333210)/2^109 → compactDyadicAgrees p d)
    {c : ℚ} (hi : c < range424Next) : compactDyadicAgrees p c := by
  let guard : ℚ := (16*2^106/5 + 3333210)/2^109
  by_cases low : c ≤ guard
  · exact agree c low
  intro w hw
  rw [Bool.eq_iff_iff]
  simp only [checkRounded, check, decide_eq_true_iff]
  by_contra bad
  obtain ⟨pos, h⟩ := threeLocAnd bad
  obtain ⟨bu, h⟩ := threeLocAnd h
  obtain ⟨bv, h⟩ := threeLocAnd h
  obtain ⟨ord, diff⟩ := threeLocAnd h
  have cap : c ≤ movingLowB := hi.le.trans (by decide +kernel)
  obtain ⟨k, kl, ku, step⟩ := r424GridStep hp cap hw pos bu bv ord diff
  have shrink {z : Triple ℚ} (hz : CompactDyadicStates z) (box : inBox w.lam c z) :
      inBox w.lam guard z := by
    have coord (x : ℚ) (mem : x ∈ [z.1, z.2.1, z.2.2]) (h : w.lam * |x| ≤ c) :
        w.lam * |x| ≤ guard := by
      rw [step, ← Int.cast_natCast] at h ⊢
      exact r424ContactCoord (by exact_mod_cast kl) (by exact_mod_cast ku)
        (r57A hz mem) (h.trans_lt hi)
    exact ⟨coord _ (by simp) box.1, coord _ (by simp) box.2.1, coord _ (by simp) box.2.2⟩
  have du := shrink hw.2.1 bu
  have dv := shrink hw.2.2 bv
  have same := agree guard le_rfl w hw
  rw [Bool.eq_iff_iff] at same
  simp only [checkRounded, check, decide_eq_true_iff] at same
  exact diff ⟨fun drop => (same.mp ⟨pos, du, dv, ord, drop⟩).2.2.2.2,
    fun drop => (same.mpr ⟨pos, du, dv, ord, drop⟩).2.2.2.2⟩

end NumSpec.Edge
