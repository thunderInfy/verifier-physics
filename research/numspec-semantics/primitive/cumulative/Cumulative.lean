/-! Infinite left and right cumulative sums for the discrete Burgers update. -/

namespace NumSpec.Primitive.Cumulative

noncomputable section

def P (u : ℤ → ℝ) (k : ℤ) : ℝ := ∑' j, if j ≤ k then u j else 0

def Q (u : ℤ → ℝ) (k : ℤ) : ℝ := ∑' j, if k ≤ j then u j else 0

def g (F : ℝ → ℝ → ℝ) (u : ℤ → ℝ) (j : ℤ) : ℝ := F (u j) (u (j + 1))

def S (F : ℝ → ℝ → ℝ) (lam : ℝ) (u : ℤ → ℝ) (j : ℤ) : ℝ :=
  update F lam (u (j - 1), u j, u (j + 1))

variable {u v : ℤ → ℝ} {F : ℝ → ℝ → ℝ} {lam : ℝ}

private theorem summable_left (hu : Summable u) (k : ℤ) :
    Summable (fun j => if j ≤ k then u j else 0) := by
  have h : (fun j => if j ≤ k then u j else 0) = (Set.Iic k).indicator u := by
    funext j
    simp [Set.indicator]
  rw [h]
  exact hu.indicator _

theorem D_P (hu : Summable u) : D (P u) = u := by
  funext k
  unfold D P
  rw [← (summable_left hu k).tsum_sub (summable_left hu (k - 1))]
  refine Eq.trans (tsum_congr ?_) (tsum_ite_eq k u)
  intro j
  split_ifs <;> first | omega | simp

theorem Q_eq (hu : Summable u) (k : ℤ) : Q u k = (∑' j, u j) - P u (k - 1) := by
  unfold Q P
  rw [← hu.tsum_sub (summable_left hu (k - 1))]
  apply tsum_congr
  intro j
  split_ifs <;> first | omega | simp

private theorem P_sub (hu : Summable u) (hv : Summable v) (k : ℤ) :
    P (fun j => u j - v j) k = P u k - P v k := by
  unfold P
  rw [← (summable_left hu k).tsum_sub (summable_left hv k)]
  apply tsum_congr
  intro j
  split <;> simp

private theorem P_mul (a : ℝ) (u : ℤ → ℝ) (k : ℤ) :
    P (fun j => a * u j) k = a * P u k := by
  unfold P
  rw [← tsum_mul_left]
  apply tsum_congr
  intro j
  split <;> simp

private theorem P_shift (u : ℤ → ℝ) (k : ℤ) :
    P (fun j => u (j - 1)) k = P u (k - 1) := by
  unfold P
  rw [← (Equiv.subRight (1 : ℤ)).tsum_eq (fun j => if j ≤ k - 1 then u j else 0)]
  apply tsum_congr
  intro j
  change _ = if j - 1 ≤ k - 1 then u (j - 1) else 0
  simp only [sub_le_sub_iff_right]

private theorem S_eq (F : ℝ → ℝ → ℝ) (lam : ℝ) (u : ℤ → ℝ) :
    S F lam u = fun j => u j - lam * (g F u j - g F u (j - 1)) := by
  funext j
  simp only [S, update, g, sub_add_cancel]

private theorem summable_shift (hu : Summable u) : Summable (fun j => u (j - 1)) :=
  (Equiv.subRight (1 : ℤ)).summable_iff.mpr hu

theorem summable_S (hu : Summable u) (hg : Summable (g F u)) (lam : ℝ) :
    Summable (S F lam u) := by
  rw [S_eq]
  exact hu.sub ((hg.sub (summable_shift hg)).mul_left lam)

theorem mass_S (hu : Summable u) (hg : Summable (g F u)) (lam : ℝ) :
    (∑' j, S F lam u j) = ∑' j, u j := by
  have shift : (∑' j, g F u (j - 1)) = ∑' j, g F u j :=
    (Equiv.subRight (1 : ℤ)).tsum_eq _
  rw [S_eq, hu.tsum_sub ((hg.sub (summable_shift hg)).mul_left lam), tsum_mul_left,
    hg.tsum_sub (summable_shift hg), shift, sub_self, mul_zero, sub_zero]

theorem P_S (hu : Summable u) (hg : Summable (g F u)) (lam : ℝ) :
    P (S F lam u) = T F lam (P u) := by
  funext k
  rw [S_eq, P_sub hu ((hg.sub (summable_shift hg)).mul_left lam), P_mul,
    P_sub hg (summable_shift hg), P_shift, ← D, D_P hg, T, D_P hu]
  rfl

theorem summable_g (hl : 0 < lam) (hk : Cost F lam) (hu : Summable u)
    (hb : ∀ j, lam * |u j| ≤ 1) : Summable (g F u) := by
  have hv : Summable (fun j => u (j + 1)) := (Equiv.addRight (1 : ℤ)).summable_iff.mpr hu
  apply Summable.of_norm_bounded ((hu.abs.add hv.abs).mul_left lam⁻¹)
  intro j
  obtain ⟨hn, hm⟩ := hk _ _ (hb j) (hb (j + 1))
  have bound : |lam * g F u j| ≤ |u j| + |u (j + 1)| := by
    rw [g, abs_of_nonneg hn]
    exact hm.trans (max_le (max_le
      ((le_abs_self _).trans (le_add_of_nonneg_right (abs_nonneg _)))
      ((neg_le_abs _).trans (le_add_of_nonneg_left (abs_nonneg _))))
      (add_nonneg (abs_nonneg _) (abs_nonneg _)))
  rw [abs_mul, abs_of_pos hl] at bound
  rw [Real.norm_eq_abs, ← div_eq_inv_mul, le_div_iff₀ hl, mul_comm]
  exact bound

/-- The quantitative and order conclusions at a single time level. -/
structure Evolution (F : ℝ → ℝ → ℝ) (lam : ℝ) (u : ℤ → ℝ) (n : ℕ) : Prop where
  summable : Summable ((S F lam)^[n] u)
  box : ∀ j, lam * |(S F lam)^[n] u j| ≤ 1
  interface : Summable (g F ((S F lam)^[n] u))
  mass : (∑' j, (S F lam)^[n] u j) = ∑' j, u j
  primitive : P ((S F lam)^[n] u) = (T F lam)^[n] (P u)
  lower : ∀ r : ℝ, (∀ j, r ≤ P ((S F lam)^[n] u) j) ↔ ∀ j, r ≤ P u j
  upper : ∀ r : ℝ, (∀ j, Q ((S F lam)^[n] u) j ≤ r) ↔ ∀ j, Q u j ≤ r

theorem iterate (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam)
    (hk : Cost F lam) (hu : Summable u) (hb : ∀ j, lam * |u j| ≤ 1) (n : ℕ) :
    Evolution F lam u n := by
  have hp : Admissible lam (P u) := by rwa [Admissible, D_P hu]
  have box (m : ℕ) {v : ℤ → ℝ} (hv : Summable v) (he : P v = (T F lam)^[m] (P u)) :
      ∀ j, lam * |v j| ≤ 1 := by
    have ha := admissible_iterate hl hc hm hp m
    rwa [← he, Admissible, D_P hv] at ha
  have step (m : ℕ) : Summable ((S F lam)^[m] u) ∧
      (∑' j, (S F lam)^[m] u j) = (∑' j, u j) ∧ P ((S F lam)^[m] u) = (T F lam)^[m] (P u) := by
    induction m with
    | zero => exact ⟨hu, rfl, rfl⟩
    | succ m ih =>
      obtain ⟨hv, hmass, he⟩ := ih
      have hg := summable_g hl hk hv (box m hv he)
      rw [Function.iterate_succ_apply', Function.iterate_succ_apply' (T F lam)]
      exact ⟨summable_S hv hg lam, (mass_S hv hg lam).trans hmass,
        (P_S hv hg lam).trans (congrArg (T F lam) he)⟩
  obtain ⟨hv, hmass, he⟩ := step n
  have hb' := box n hv he
  refine ⟨hv, hb', summable_g hl hk hv hb', hmass, he, ?_, ?_⟩
  · rw [he]
    exact lower_iterate hl hc hm hk hp n
  · simp only [Q_eq hv, Q_eq hu, hmass, he]
    exact upper_iterate hl hc hm hk hp n _

/-- Finite support suffices for the one-step identities even before recovering Cost. -/
private theorem finite_g (hc : Consistent F) (hf : (Function.support u).Finite) :
    Summable (g F u) := by
  have hs := hf.union (hf.preimage (Equiv.addRight (1 : ℤ)).injective.injOn)
  refine summable_of_hasFiniteSupport (hs.subset ?_)
  intro j hj
  change F (u j) (u (j + 1)) ≠ 0 at hj
  change u j ≠ 0 ∨ u (j + 1) ≠ 0
  by_contra! h
  apply hj
  rw [h.1, h.2, hc]
  norm_num

/-- The prefix chooses one additive normalization of a primitive. -/
private theorem offset {A : ℤ → ℝ} (hu : Summable (D A)) :
    ∃ c : ℝ, ∀ j, P (D A) j = A j + c := by
  let B := P (D A)
  have step (j : ℤ) : B j - A j = B (j - 1) - A (j - 1) := by
    have h : D B j = D A j := congrFun (D_P hu) j
    unfold D at h
    linarith only [h]
  refine ⟨B 0 - A 0, ?_⟩
  intro j
  rw [add_comm, ← sub_eq_iff_eq_add]
  change B j - A j = B 0 - A 0
  induction j using Int.induction_on with
  | zero => rfl
  | succ i ih => rw [step, add_sub_cancel_right, ih]
  | pred i ih => exact (step _).symm.trans ih

def PreservesPrefix (F : ℝ → ℝ → ℝ) (lam : ℝ) : Prop :=
  ∀ u : ℤ → ℝ, Summable u → (∀ j, lam * |u j| ≤ 1) → ∀ r : ℝ,
    (∀ j, r ≤ P (S F lam u) j) ↔ ∀ j, r ≤ P u j

theorem cost_iff_prefix (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam) :
    Cost F lam ↔ PreservesPrefix F lam := by
  constructor
  · intro hk u hu hb
    exact (iterate hl hc hm hk hu hb 1).lower
  · intro h
    apply (Converse.cost_iff_finite hl hc hm).mpr
    intro A ha hf r
    have hu : Summable (D A) := summable_of_hasFiniteSupport hf
    obtain ⟨c, he⟩ := offset hu
    have ht (j : ℤ) : T F lam (P (D A)) j = T F lam A j + c := by
      rw [T, D_P hu, he, T]
      ring
    simpa only [P_S hu (finite_g hc hf), ht, he, add_le_add_iff_right] using
      h (D A) hu ha (r + c)

theorem flux_iff_prefix (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam) :
    Converse.FluxConditions F lam ↔ PreservesPrefix F lam :=
  (Converse.cost_iff_flux hl hm).symm.trans (cost_iff_prefix hl hc hm)

theorem flux_iff_evolution (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam) :
    Converse.FluxConditions F lam ↔
      ∀ u : ℤ → ℝ, Summable u → (∀ j, lam * |u j| ≤ 1) → ∀ n, Evolution F lam u n := by
  constructor
  · exact fun hf _ => iterate hl hc hm ((Converse.cost_iff_flux hl hm).mpr hf)
  · intro h
    exact (flux_iff_prefix hl hc hm).mpr (fun u hu hb => (h u hu hb 1).lower)

end

#print axioms D_P
#print axioms Q_eq
#print axioms summable_S
#print axioms mass_S
#print axioms P_S
#print axioms summable_g
#print axioms iterate
#print axioms cost_iff_prefix
#print axioms flux_iff_prefix
#print axioms flux_iff_evolution

end NumSpec.Primitive.Cumulative
