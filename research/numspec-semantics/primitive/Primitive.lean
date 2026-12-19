/-! Discrete Burgers primitives on the whole integer grid. Append to Checker.lean. -/

namespace NumSpec.Primitive

noncomputable section

def update (F : ℝ → ℝ → ℝ) (lam : ℝ) (u : Triple ℝ) : ℝ :=
  let (a, b, d) := u
  b - lam * (F b d - F a b)

def MonoAt (F : ℝ → ℝ → ℝ) (lam : ℝ) : Prop :=
  ∀ u v : Triple ℝ, inBox lam 1 u → inBox lam 1 v → ordered u v →
    update F lam u ≤ update F lam v

def Consistent (F : ℝ → ℝ → ℝ) : Prop :=
  ∀ x, F x x = x ^ 2 / 2

def Cost (F : ℝ → ℝ → ℝ) (lam : ℝ) : Prop :=
  ∀ u v : ℝ, lam * |u| ≤ 1 → lam * |v| ≤ 1 →
    0 ≤ lam * F u v ∧ lam * F u v ≤ max (max u (-v)) 0

def D (P : ℤ → ℝ) (j : ℤ) : ℝ := P j - P (j - 1)

def T (F : ℝ → ℝ → ℝ) (lam : ℝ) (P : ℤ → ℝ) (j : ℤ) : ℝ :=
  P j - lam * F (D P j) (D P (j + 1))

def Admissible (lam : ℝ) (P : ℤ → ℝ) : Prop :=
  ∀ j, lam * |D P j| ≤ 1

variable {F : ℝ → ℝ → ℝ} {lam : ℝ} {P : ℤ → ℝ}

theorem D_T (F : ℝ → ℝ → ℝ) (lam : ℝ) (P : ℤ → ℝ) (j : ℤ) :
    D (T F lam P) j =
      update F lam (D P (j - 1), D P j, D P (j + 1)) := by
  simp only [D, T, update, sub_add_cancel]
  ring

private theorem box_interval (hl : 0 < lam) (x : ℝ) :
    lam * |x| ≤ 1 ↔ -(1 / lam) ≤ x ∧ x ≤ 1 / lam := by
  rw [mul_comm, ← le_div_iff₀ hl, abs_le]

/-- The two constant endpoint rows are fixed by the conservative update. -/
theorem admissible_step (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam)
    (hp : Admissible lam P) : Admissible lam (T F lam P) := by
  let c := 1 / lam
  have hpos : 0 ≤ c := div_nonneg zero_le_one hl.le
  have hneg : -c ≤ c := neg_le_self hpos
  have hlo := (box_interval hl (-c)).mpr ⟨le_rfl, hneg⟩
  have hhi := (box_interval hl c).mpr ⟨hneg, le_rfl⟩
  have hconst (x : ℝ) : update F lam (x, x, x) = x := by simp [update, hc x]
  have h (i : ℤ) := (box_interval hl _).mp (hp i)
  intro j
  rw [D_T, box_interval hl]
  let row := (D P (j - 1), D P j, D P (j + 1))
  have hb : inBox lam 1 row := ⟨hp _, hp _, hp _⟩
  constructor
  · exact (hconst (-c)).symm.le.trans (hm (-c, -c, -c) row ⟨hlo, hlo, hlo⟩ hb
      ⟨(h _).1, (h _).1, (h _).1⟩)
  · exact (hm row (c, c, c) hb ⟨hhi, hhi, hhi⟩
      ⟨(h _).2, (h _).2, (h _).2⟩).trans (hconst c).le

theorem admissible_iterate (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam)
    (hp : Admissible lam P) (n : ℕ) : Admissible lam ((T F lam)^[n] P) := by
  induction n with
  | zero => exact hp
  | succ n ih =>
    rw [Function.iterate_succ_apply']
    exact admissible_step hl hc hm ih

/-- The largest permitted decrement is the height of the center above the local minimum. -/
private theorem decrement (x y z c : ℝ) :
    (0 ≤ c ∧ c ≤ max (max (y - x) (-(z - y))) 0) ↔
      (min (min x y) z ≤ y - c ∧ y - c ≤ y) := by
  have h (w : ℝ) : c ≤ y - w ↔ w ≤ y - c := le_sub_comm
  have hz : c ≤ 0 ↔ y ≤ y - c := by constructor <;> intro <;> linarith
  have hn : 0 ≤ c ↔ y - c ≤ y := by constructor <;> intro <;> linarith
  rw [neg_sub, le_max_iff, le_max_iff, min_le_iff, min_le_iff, h x, h z, hz, hn,
    and_comm, or_right_comm]

theorem cost_iff_local :
    Cost F lam ↔ ∀ x y z : ℝ, lam * |y - x| ≤ 1 → lam * |z - y| ≤ 1 →
      min (min x y) z ≤ y - lam * F (y - x) (z - y) ∧
      y - lam * F (y - x) (z - y) ≤ y := by
  constructor
  · intro h x y z hx hz
    exact (decrement x y z _).mp (h _ _ hx hz)
  · intro h u v hu hv
    have h0 := (decrement (-u) 0 v _).mpr
      (h (-u) 0 v (by simpa using hu) (by simpa using hv))
    simpa using h0

theorem step_bounds (hk : Cost F lam) (hp : Admissible lam P) (j : ℤ) :
    min (min (P (j - 1)) (P j)) (P (j + 1)) ≤ T F lam P j ∧ T F lam P j ≤ P j := by
  have h := hp (j + 1)
  simp only [D, add_sub_cancel_right] at h
  simpa only [T, D, add_sub_cancel_right] using
    cost_iff_local.mp hk (P (j - 1)) (P j) (P (j + 1)) (hp j) h

theorem lower_step (hk : Cost F lam) (hp : Admissible lam P) (r : ℝ) :
    (∀ j, r ≤ T F lam P j) ↔ ∀ j, r ≤ P j := by
  constructor
  · exact fun h j => (h j).trans (step_bounds hk hp j).2
  · exact fun h j => (le_min (le_min (h _) (h _)) (h _)).trans (step_bounds hk hp j).1

section Iteration

variable (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam)
    (hk : Cost F lam) (hp : Admissible lam P)

include hl hc hm hk hp

theorem lower_iterate (n : ℕ) (r : ℝ) :
    (∀ j, r ≤ (T F lam)^[n] P j) ↔ ∀ j, r ≤ P j := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [Function.iterate_succ_apply', lower_step hk (admissible_iterate hl hc hm hp n), ih]

theorem upper_iterate (n : ℕ) (C r : ℝ) :
    (∀ j : ℤ, C - (T F lam)^[n] P (j - 1) ≤ r) ↔ ∀ j : ℤ, C - P (j - 1) ≤ r := by
  have shift (Q : ℤ → ℝ) : (∀ j : ℤ, C - Q (j - 1) ≤ r) ↔ ∀ j, C - r ≤ Q j := by
    constructor
    · intro h j
      simpa only [add_sub_cancel_right] using sub_le_comm.mp (h (j + 1))
    · exact fun h j => sub_le_comm.mpr (h _)
  rw [shift, shift, lower_iterate hl hc hm hk hp]

theorem minimum_fixed (i : ℤ) (hi : ∀ j, P i ≤ P j) (n : ℕ) :
    (T F lam)^[n] P i = P i := by
  induction n with
  | zero => rfl
  | succ n ih =>
    refine le_antisymm ?_ ((lower_iterate hl hc hm hk hp (n + 1) (P i)).mpr hi i)
    rw [Function.iterate_succ_apply']
    exact (step_bounds hk (admissible_iterate hl hc hm hp n) i).2.trans ih.le

end Iteration

/-! Lax–Friedrichs chooses its flux anew at each positive ratio. -/

def LF (lam p q : ℝ) : ℝ := (p ^ 2 + q ^ 2) / 4 - (q - p) / (2 * lam)

theorem LF_consistent (lam : ℝ) : Consistent (LF lam) := by
  intro x
  simp only [LF, sub_self, zero_div, sub_zero]
  ring

private theorem LF_difference (hl : 0 < lam) (a b d A B E : ℝ) :
    update (LF lam) lam (A, B, E) - update (LF lam) lam (a, b, d) =
      ((A - a) * (2 + lam * A + lam * a) + (E - d) * (2 - lam * E - lam * d)) / 4 := by
  simp only [update, LF]
  field_simp
  ring

theorem LF_monoAt (hl : 0 < lam) : MonoAt (LF lam) lam := by
  rintro ⟨a, b, d⟩ ⟨A, B, E⟩ ⟨ha, _, hd⟩ ⟨hA, _, hE⟩ ⟨haA, _, hdE⟩
  have bounds (x : ℝ) (hx : lam * |x| ≤ 1) : -1 ≤ lam * x ∧ lam * x ≤ 1 := by
    rw [← abs_le, abs_mul, abs_of_pos hl]
    exact hx
  rw [← sub_nonneg, LF_difference hl]
  refine div_nonneg (add_nonneg (mul_nonneg (sub_nonneg.mpr haA) ?_)
    (mul_nonneg (sub_nonneg.mpr hdE) ?_)) (by norm_num)
  · linarith only [(bounds a ha).1, (bounds A hA).1]
  · linarith only [(bounds d hd).2, (bounds E hE).2]

def dip (j : ℤ) : ℝ := if j = 0 then 0 else 1

theorem dip_admissible : Admissible 1 dip := by
  intro j
  unfold D dip
  split_ifs <;> norm_num

/-- The new minimum is attained at both neighbors of the original minimum. -/
theorem LF_dip (j : ℤ) :
    T (LF 1) 1 dip j =
      if j = 0 then 1 / 2 else if j = -1 ∨ j = 1 then 1 / 4 else 1 := by
  by_cases h : j = 0
  · subst j
    norm_num [T, LF, D, dip]
  by_cases hm : j = -1
  · subst j
    norm_num [T, LF, D, dip]
  by_cases hp : j = 1
  · subst j
    norm_num [T, LF, D, dip]
  have hleft : j - 1 ≠ 0 := by omega
  have hright : j + 1 ≠ 0 := by omega
  norm_num [T, LF, D, dip, h, hm, hp, hleft, hright]

theorem LF_lower_changed :
    (∀ j, 1 / 4 ≤ T (LF 1) 1 dip j) ∧ ¬ (∀ j, 1 / 4 ≤ dip j) := by
  constructor
  · intro j
    rw [LF_dip]
    split_ifs <;> norm_num
  · intro h
    have h0 := h 0
    norm_num [dip] at h0

theorem LF_not_cost : ¬ Cost (LF 1) 1 := by
  intro hk
  exact LF_lower_changed.2 ((lower_step hk dip_admissible _).mp LF_lower_changed.1)

end

#print axioms D_T
#print axioms admissible_step
#print axioms admissible_iterate
#print axioms cost_iff_local
#print axioms step_bounds
#print axioms lower_step
#print axioms lower_iterate
#print axioms upper_iterate
#print axioms minimum_fixed
#print axioms LF_consistent
#print axioms LF_monoAt
#print axioms dip_admissible
#print axioms LF_dip
#print axioms LF_lower_changed
#print axioms LF_not_cost

end NumSpec.Primitive
