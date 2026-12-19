/-! Minimizing sites of a Burgers primitive stabilize after the first update. -/

namespace NumSpec.Primitive.Persistence

variable {F : ℝ → ℝ → ℝ} {lam r : ℝ} {P : ℤ → ℝ}

private theorem half_bound (hl : 0 < lam) {v f : ℝ} (hb : v ^ 2 / 2 ≤ f) :
    v - lam * f ≤ (1 / lam) / 2 := by
  rw [div_right_comm, le_div_iff₀' hl]
  linarith only [mul_le_mul_of_nonneg_left hb (sq_nonneg lam), sq_nonneg (lam * v - 1)]

variable (hf : Rigidity.Consistent F) (h : Rigidity.UnderCFL F 1) (hl : 0 < lam)
include hf h hl

section Iteration

variable (hp : Admissible lam P)
include hp

/-- Both neighbors of an updated contact lie within half a box radius of it. -/
theorem neighbor_bounds (hr : ∀ i, r ≤ P i) (j : ℤ) (hj : T F lam P j = r) :
    T F lam P (j - 1) ≤ r + (1 / lam) / 2 ∧
    T F lam P (j + 1) ≤ r + (1 / lam) / 2 := by
  rcases (Transfer.eq_lower_iff hf h hl hp hr j).mp hj with old | ⟨left, right, _, _⟩
  · have bound (k : ℤ) (slope : P k - r ≤ D P k ∨ P k - r ≤ -D P (k + 1)) :
        T F lam P k ≤ r + (1 / lam) / 2 := by
      have hv := sub_nonneg.mpr (hr k)
      have hm : P k - r ≤ max (max (D P k) 0) (max (-D P (k + 1)) 0) :=
        (le_max_iff.mpr slope).trans (max_le_max (le_max_left _ _) (le_max_left _ _))
      have sqle := (sq_le_sq₀ hv (hv.trans hm)).mpr hm
      have flux := (div_le_div_of_nonneg_right sqle zero_le_two).trans
        (Shock.bounds hf h (D P k) (D P (k + 1))).1
      rw [T]
      linarith only [half_bound hl flux]
    exact ⟨bound _ (.inr (by simp [D, old])), bound _ (.inl (by simp [D, old]))⟩
  · have fixed (k : ℤ) (hk : P k = r) : T F lam P k ≤ r + (1 / lam) / 2 := by
      rw [(Transfer.eq_lower_iff hf h hl hp hr k).mpr (.inl hk)]
      exact le_add_of_nonneg_right (half_pos (div_pos zero_lt_one hl)).le
    exact ⟨fixed _ left, fixed _ right⟩

/-- After one step even a single adjacent contact excludes a full-height peak. -/
theorem eq_lower_after_one_iff (hr : ∀ i, r ≤ P i) (n : ℕ) (j : ℤ) :
    (T F lam)^[n + 1] P j = r ↔ T F lam P j = r := by
  induction n with
  | zero => rfl
  | succ n ih =>
    refine (Transfer.eq_lower_succ_iff hf h hl hp hr (n + 1) j).trans
      ((or_iff_left ?_).trans ih)
    rintro ⟨left, _, peak, _⟩
    rw [Function.iterate_succ_apply'] at left peak
    have adm := admissible_iterate hl (Transfer.consistent hf) (Transfer.monoAt h hl) hp n
    have low := (Transfer.lower_iterate hf h hl hp n r).mpr hr
    have bound := (neighbor_bounds hf h hl adm low (j - 1) left).2
    rw [sub_add_cancel, peak] at bound
    linarith only [bound, div_pos zero_lt_one hl]

/-- The initial contacts and isolated saturated peaks give every later contact. -/
theorem eq_lower_initial_iff (hr : ∀ i, r ≤ P i) (n : ℕ) (j : ℤ) :
    (T F lam)^[n + 1] P j = r ↔ P j = r ∨
      (P (j - 1) = r ∧ P (j + 1) = r ∧ P j = r + 1 / lam ∧
        F (1 / lam) (-(1 / lam)) = (1 / lam) ^ 2) :=
  (eq_lower_after_one_iff hf h hl hp hr n j).trans (Transfer.eq_lower_iff hf h hl hp hr j)

/-- Equality of the minimizing sets also covers primitives with no minimizer. -/
theorem minimizers_after_one (n : ℕ) :
    {i | ∀ j, (T F lam)^[n + 1] P i ≤ (T F lam)^[n + 1] P j} =
    {i | ∀ j, T F lam P i ≤ T F lam P j} := by
  apply Set.ext
  intro i
  have later := Transfer.lower_iterate hf h hl hp (n + 1)
  have first := lower_step (Transfer.cost hf h hl) hp
  constructor
  · intro hi
    have low := (later ((T F lam)^[n + 1] P i)).mp hi
    have eq := (eq_lower_after_one_iff hf h hl hp low n i).mp rfl
    exact fun j => eq.le.trans ((first _).mpr low j)
  · intro hi
    have low := (first (T F lam P i)).mp hi
    have eq := (eq_lower_after_one_iff hf h hl hp low n i).mpr rfl
    exact fun j => eq.le.trans ((later _).mpr low j)

end Iteration

/-- The positive step attains the neighbor bound for every such flux. -/
theorem sharp_step :
    let R := 1 / lam
    let P : ℤ → ℝ := fun i => if i ≤ 0 then 0 else R
    Admissible lam P ∧ (∀ i, 0 ≤ P i) ∧ T F lam P 0 = 0 ∧ T F lam P 1 = R / 2 := by
  let R := 1 / lam
  let P : ℤ → ℝ := fun i => if i ≤ 0 then 0 else R
  have hR : 0 < R := div_pos zero_lt_one hl
  have full : lam * R = 1 := mul_div_cancel₀ _ hl.ne'
  have hp : Admissible lam P := by
    intro j
    unfold D P
    split_ifs <;> simp [abs_of_pos hR, full]
  have low (i : ℤ) : 0 ≤ P i := by
    unfold P
    split
    · exact le_rfl
    · exact hR.le
  refine ⟨hp, low, (Transfer.eq_lower_iff hf h hl hp low 0).mpr (.inl (if_pos le_rfl)), ?_⟩
  have axis : F R 0 = R ^ 2 / 2 := by
    simpa only [Shock.quadrant, neg_zero] using (Shock.axes hf h hR.le).1
  have p : D P 1 = R := by norm_num [D, P]
  have q : D P (1 + 1) = 0 := by norm_num [D, P]
  change T F lam P 1 = R / 2
  rw [T, p, q, axis, show P 1 = R by norm_num [P], sq, ← mul_div_assoc, ← mul_assoc, full]
  ring

end NumSpec.Primitive.Persistence
