namespace NumSpec.Edge

private theorem r405IntervalScan {m a b L : Nat} {k : Nat → Bool}
    (ok : scan405 m a b L k = true)
    {i : Nat} (hi : i ≤ L) (hit : (a*i+b)%m < 36000001) :
    k i = true := by
  unfold scan405 at ok
  replace hi : i < L.succ := Nat.lt_succ_of_le hi
  generalize L.succ = count at ok hi
  induction count with
  | zero => exact absurd hi (Nat.not_lt_zero _)
  | succ n ih =>
    dsimp only at ok
    rw [Bool.and_eq_true, Bool.or_eq_true, Nat.ble_eq] at ok
    rcases Nat.eq_or_lt_of_le (Nat.le_of_lt_succ hi) with rfl | h
    · exact ok.1.resolve_left (Nat.not_le_of_lt hit)
    · exact ih ok.2 h

private theorem r405IntervalReverse {m a b L i : Nat} (ha : a < m) (hi : i ≤ L) :
    ((m-a)*(L-i) + (a*L+b)%m)%m = (a*i+b)%m := by
  have h₁ : (m-a)*(L-i) + a*(L-i) = m*(L-i) := by
    rw [← Nat.add_mul, Nat.sub_add_cancel ha.le]
  have h₂ : a*(L-i) + a*i = a*L := by
    rw [← Nat.mul_add, Nat.sub_add_cancel hi]
  rw [Nat.add_mod_mod, show (m-a)*(L-i) + (a*L+b) = m*(L-i) + (a*i+b) by omega,
    Nat.mul_add_mod]

private theorem r405IntervalResidue {m a b i u r : Nat}
    (hx : (u+1)*m + r = a*i+b) (hr : r < a) :
    ((a-m%a)%a * u + (b+a-m%a)%a)%a = r := by
  let d := m%a
  have hd : d < a := Nat.mod_lt _ (by omega)
  have h : a-d + m = a*(m/a+1) := by
    rw [Nat.mul_add, Nat.mul_one]
    have := Nat.div_add_mod m a
    unfold d
    omega
  -- Adding back the crossing leaves the offset plus a multiple of a.
  have cross : (a-d)*u + (b+a-d) + (u+1)*m = a*((m/a+1)*(u+1)) + b := by
    rw [← Nat.mul_assoc, ← h, Nat.mul_add, Nat.mul_one, Nat.add_mul u 1,
      Nat.one_mul, Nat.mul_comm u m, Nat.add_mul]
    omega
  have eq : (a-d)*u + (b+a-d) + a*i = a*((m/a+1)*(u+1)) + r := by omega
  rw [Nat.add_mod_mod, ← Nat.mod_add_mod, Nat.mod_mul_mod, Nat.mod_add_mod,
    ← Nat.add_mul_mod_self_left _ a i, eq, Nat.mul_add_mod, Nat.mod_eq_of_lt hr]

private theorem r405IntervalCeiling {m a b i u r : Nat} (hb : b < m)
    (hx : (u+1)*m + r = a*i+b) (hr : r < a) :
    ((u+1)*m-b+a-1)/a = i := by
  have hm : m ≤ (u+1)*m := by rw [Nat.add_mul, Nat.one_mul]; omega
  apply Nat.div_eq_of_lt_le
  · rw [Nat.mul_comm i a]
    omega
  · rw [Nat.add_mul i 1 a, Nat.one_mul, Nat.mul_comm i a]
    omega

private theorem r405IntervalDown
    {next : Nat → Nat → Nat → Nat → (Nat → Bool) → Bool}
    (sound : ∀ {m a b L : Nat} {k : Nat → Bool}, a < m → b < m →
      next m a b L k = true → ∀ {i : Nat}, i ≤ L → (a*i+b)%m < 36000001 → k i = true)
    {m a b L : Nat} {k : Nat → Bool} (hb : b < m)
    (ok : down405 next m a b L k = true)
    {i : Nat} (hi : i ≤ L) (hit : (a*i+b)%m < 36000001) :
    k i = true := by
  have bound : a*i+b ≤ a*L+b := Nat.add_le_add_right (Nat.mul_le_mul_left a hi) _
  simp only [down405, Bool.cond_eq_ite, Nat.blt_eq] at ok
  split at ok
  · rw [Bool.or_eq_true, Bool.and_eq_true, Nat.ble_eq, Nat.blt_eq] at ok
    rcases ok with ⟨h₁, h₂⟩ | scan
    · rw [Nat.mod_eq_of_lt (lt_of_le_of_lt bound h₂)] at hit
      omega
    · exact r405IntervalScan scan hi hit
  · rename_i large
    rw [Bool.and_eq_true, Bool.or_eq_true, Nat.ble_eq, Bool.or_eq_true, Nat.blt_eq] at ok
    have hr : (a*i+b)%m < a := by omega
    have hx := Nat.div_add_mod' (a*i+b) m
    cases hj : (a*i+b)/m with
    | zero =>
      rw [hj, Nat.zero_mul, Nat.zero_add] at hx
      have hzero : i = 0 := by
        by_contra h
        have : a ≤ a*i := Nat.le_mul_of_pos_right a (by omega)
        omega
      subst i
      simp only [Nat.mul_zero, Nat.zero_add] at hx hit
      exact ok.1.resolve_left (Nat.not_le_of_lt (hx ▸ hit))
    | succ u =>
      rw [hj] at hx
      have hu : u+1 ≤ (a*L+b)/m := hj ▸ Nat.div_le_div_right bound
      have hz : ¬ a*L+b < m := by
        intro h
        rw [Nat.div_eq_of_lt h] at hu
        omega
      have pos : 0 < a := by omega
      have index : u ≤ (a*L+b)/m-1 := by omega
      have small := lt_of_eq_of_lt (r405IntervalResidue hx hr) hit
      have step := sound (Nat.mod_lt _ pos) (Nat.mod_lt _ pos) (ok.2.resolve_left hz)
        index small
      rwa [r405IntervalCeiling hb hx hr] at step

theorem compactDyadic_405_interval {fuel m a b L : Nat} {k : Nat → Bool}
    (ha : a < m) (hb : b < m)
    (ok : interval405 fuel m a b L k = true)
    {i : Nat} (hi : i ≤ L) (hit : (a*i+b)%m < 36000001) :
    k i = true := by
  induction fuel generalizing m a b L k i with
  | zero => contradiction
  | succ fuel ih =>
    change (bif Nat.blt m (2*a) then
      down405 (interval405 fuel) m (m-a) ((a*L+b)%m) L (fun j => k (L-j))
      else down405 (interval405 fuel) m a b L k) = true at ok
    rw [Bool.cond_eq_ite] at ok
    split at ok
    · have rev := r405IntervalDown (next := interval405 fuel) @ih
        (Nat.mod_lt _ (Nat.zero_lt_of_lt ha)) ok (Nat.sub_le L i) (by
          rw [r405IntervalReverse ha hi]
          exact hit)
      rwa [Nat.sub_sub_self hi] at rev
    · exact r405IntervalDown (next := interval405 fuel) @ih hb ok hi hit

end NumSpec.Edge
