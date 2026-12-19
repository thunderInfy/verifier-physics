namespace NumSpec.Edge

open Encodable

private theorem abs_fraction (a : ℚ) : |a| = (a.num.natAbs : ℚ) / a.den := by
  rw [Rat.abs_def, Rat.divInt_eq_div, Int.cast_natCast, Int.cast_natCast]

private theorem reduced_bounds {a : ℚ} {p q : ℕ} (hq : 0 < q)
    (h : |a| = (p : ℚ) / q) : a.num.natAbs ≤ p ∧ a.den ≤ q := by
  rw [abs_fraction, div_eq_div_iff (by exact_mod_cast a.den_ne_zero)
    (by exact_mod_cast hq.ne')] at h
  have cross : a.num.natAbs * q = p * a.den := by exact_mod_cast h
  have hd : a.den ≤ q := by
    apply Nat.le_of_dvd hq
    apply a.reduced.symm.dvd_of_dvd_mul_left
    rw [cross]
    exact dvd_mul_left _ _
  exact ⟨Nat.le_of_mul_le_mul_right (cross.le.trans (Nat.mul_le_mul_left p hd)) hq, hd⟩

private theorem int_code_bounds (z : ℤ) :
    z.natAbs ≤ Equiv.intEquivNat z ∧ Equiv.intEquivNat z ≤ 2 * z.natAbs := by
  cases z with
  | ofNat n =>
    change n ≤ 2 * n ∧ 2 * n ≤ 2 * n
    omega
  | negSucc n =>
    change n + 1 ≤ 2 * n + 1 ∧ 2 * n + 1 ≤ 2 * (n + 1)
    omega

/-- A successful rational decode uses both coordinates of the original pair. -/
private theorem encode_of_decode {n : ℕ} {a : ℚ} (h : decode n = some a) :
    encode a = n := by
  let z := Equiv.intEquivNat.symm n.unpair.1
  let D (i : ℤ) := { d : ℕ // 0 < d ∧ i.natAbs.Coprime d }
  change ((decodeSubtype n.unpair.2 : Option (D z)).map (Sigma.mk (β := D) z)).bind
    (fun t => some (match t with
      | ⟨i, d, hp, hr⟩ => (⟨i, d, hp.ne', hr⟩ : ℚ))) = some a at h
  rw [decodeSubtype, decode_nat, Option.bind_some] at h
  split at h
  · rename_i hd
    rcases hd with ⟨hp, hr⟩
    simp only [Option.map_some, Option.bind_some, Option.some.injEq] at h
    subst a
    change Nat.pair (Equiv.intEquivNat (Equiv.intEquivNat.symm n.unpair.1)) n.unpair.2 = n
    rw [Equiv.apply_symm_apply, Nat.pair_unpair]
  · contradiction

/-- Failed decodes can add only zero to the prefix. -/
theorem mem_levels_iff_encode_lt {a : ℚ} {B : ℕ} (ha : a ≠ 0) :
    a ∈ levels B ↔ encode a < B := by
  refine ⟨?_, mem_levels⟩
  intro h
  obtain ⟨n, hn, he⟩ := List.mem_map.mp h
  cases hd : decode (α := ℚ) n with
  | none => simp [hd, Ne.symm ha] at he
  | some b =>
    simp only [hd, Option.getD_some] at he
    rw [← he, encode_of_decode hd]
    exact List.mem_range.mp hn

/-- The input fraction need not be reduced. -/
theorem mem_levels_of_height {H B : ℕ} {a : ℚ}
    (ha : ∃ p q : ℕ, p ≤ H ∧ 0 < q ∧ q ≤ H ∧ |a| = (p : ℚ) / q)
    (hB : (2 * H + 1) ^ 2 ≤ B) : a ∈ levels B := by
  obtain ⟨p, q, hp, hq, hqH, he⟩ := ha
  obtain ⟨hn, hd⟩ := reduced_bounds hq he
  have hi := (int_code_bounds a.num).2
  have hm : max (Equiv.intEquivNat a.num) a.den ≤ 2 * H := by omega
  apply mem_levels
  change Nat.pair (Equiv.intEquivNat a.num) a.den < B
  exact (Nat.pair_lt_max_add_one_sq _ _).trans_le
    ((Nat.pow_le_pow_left (Nat.succ_le_succ hm) 2).trans hB)

/-- The default zero has the representation 0/1 whenever the height is positive. -/
theorem height_of_mem_levels {H B : ℕ} {a : ℚ} (hH : 1 ≤ H)
    (hB : B ≤ (H + 1) ^ 2) (ha : a ∈ levels B) :
    ∃ p q : ℕ, p ≤ H ∧ 0 < q ∧ q ≤ H ∧ |a| = (p : ℚ) / q := by
  by_cases hz : a = 0
  · exact ⟨0, 1, Nat.zero_le _, Nat.one_pos, hH, by simp [hz]⟩
  have hc := ((mem_levels_iff_encode_lt hz).mp ha).trans_le hB
  change Nat.pair (Equiv.intEquivNat a.num) a.den < (H + 1) ^ 2 at hc
  have hm : max (Equiv.intEquivNat a.num) a.den ≤ H := by
    by_contra! h
    exact hc.not_ge ((Nat.pow_le_pow_left h 2).trans
      ((Nat.le_add_right _ _).trans (Nat.max_sq_add_min_le_pair _ _)))
  obtain ⟨hi, hd⟩ := max_le_iff.mp hm
  exact ⟨a.num.natAbs, a.den, (int_code_bounds a.num).1.trans hi, a.pos, hd, abs_fraction a⟩

example : ([0, -1, 1, -1/2, 1/2, -2, 2] : List ℚ).map encode =
    [1, 3, 7, 5, 8, 13, 21] := by decide +kernel

example : decode (α := ℚ) 0 = none ∧ levels 1 = [0] := by decide +kernel

example : levels 9 = [0, 0, 0, -1, 0, -1/2, 0, 1, 1/2] := by decide +kernel

end NumSpec.Edge
