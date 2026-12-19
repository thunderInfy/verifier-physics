namespace NumSpec.Edge.Attainment

/-- Add a product supported where q > 0 and p > Kq. -/
def G_K (K : ℚ) : Flux :=
  .add F (.mul (.max .R (.lit 0)) (.max (.sub .L (.scale K .R)) (.lit 0)))

variable {K : ℚ}

theorem eval_G_K (K : ℚ) (p q : ℝ) :
    eval p q (G_K K) = eval p q F + P q * P (p - K * q) := by
  simp only [G_K, eval, Rat.cast_zero, P]

private theorem outside {p q : ℝ} (bound : 0 < q → p ≤ K * q) :
    eval p q (G_K K) = eval p q F := by
  rw [eval_G_K]
  rcases le_or_gt q 0 with h | h
  · rw [P, max_eq_right h, zero_mul, add_zero]
  · simp only [P, max_eq_right (sub_nonpos.mpr (bound h)), mul_zero, add_zero]

theorem consistent_G_K (hK : 1 ≤ K) (x : ℝ) : eval x x (G_K K) = x^2 / 2 := by
  have hk : 1 ≤ (K : ℝ) := by exact_mod_cast hK
  exact (outside fun hx => le_mul_of_one_le_left hx.le hk).trans (consistent x)

theorem homogeneous_G_K (K : ℚ) {t : ℝ} (ht : 0 ≤ t) (p q : ℝ) :
    eval (t * p) (t * q) (G_K K) = t^2 * eval p q (G_K K) := by
  have scale (x : ℝ) : P (t * x) = t * P x := by
    rw [P, P, mul_max_of_nonneg _ _ ht, mul_zero]
  rw [eval_G_K, eval_G_K, homogeneous ht, mul_left_comm (K : ℝ) t q,
    ← mul_sub, scale, scale, mul_add, mul_mul_mul_comm t (P q) t, ← pow_two]

theorem agree_ray {p q : ℝ} (same : eval p q (G_K K) = eval p q F)
    {t : ℝ} (ht : 0 ≤ t) :
    eval (t * p) (t * q) (G_K K) = eval (t * p) (t * q) F := by
  rw [homogeneous_G_K K ht, homogeneous ht, same]

-- Changing only the right neighbor leaves the incoming flux fixed.
private theorem update_drop (K : ℚ) (lam : ℝ) :
    H (G_K K) lam (0, (K : ℝ) + 1, 1) =
      H (G_K K) lam (0, (K : ℝ) + 1, 0) - lam := by
  have same : eval ((K : ℝ) + 1) 1 F = eval ((K : ℝ) + 1) 0 F := by
    norm_num [eval_F, P]
  simp only [H, eval_G_K, same, mul_one, add_sub_cancel_left]
  norm_num [P]
  ring

private theorem move (hK : 1 ≤ K) {c : ℝ} (hc : 0 < c) :
    ∃ lam : ℝ, 0 < lam ∧
      inBox lam c (0, (K : ℝ) + 1, 0) ∧ inBox lam c (0, (K : ℝ) + 1, 1) ∧
      ordered ((0, (K : ℝ) + 1, 0) : Triple ℝ) (0, (K : ℝ) + 1, 1) ∧
      H (G_K K) lam (0, (K : ℝ) + 1, 1) < H (G_K K) lam (0, (K : ℝ) + 1, 0) := by
  have hk : 0 ≤ (K : ℝ) := by exact_mod_cast (zero_le_one.trans hK)
  have hp := add_pos_of_nonneg_of_pos hk zero_lt_one
  let lam := c / ((K : ℝ) + 1)
  have hl : 0 < lam := div_pos hc hp
  have top : lam * ((K : ℝ) + 1) = c := div_mul_cancel₀ _ hp.ne'
  have low : lam ≤ c := (le_mul_of_one_le_right hl.le (le_add_of_nonneg_left hk)).trans_eq top
  refine ⟨lam, hl, ?_, ?_, ⟨le_rfl, le_rfl, zero_le_one⟩, ?_⟩
  · simp [inBox, abs_of_pos hp, top, hc.le]
  · simp [inBox, abs_of_pos hp, top, hc.le, low]
  · rw [update_drop]
    exact sub_lt_self _ hl

theorem monotoneUnderCFL_G_K_iff (hK : 1 ≤ K) (c : ℝ) :
    MonotoneUnderCFL (G_K K) c ↔ c ≤ 0 := by
  refine ⟨fun mono => le_of_not_gt fun hc => ?_, Plateau.nonpositive _⟩
  obtain ⟨lam, hl, hu, hv, ho, drop⟩ := move hK hc
  exact drop.not_ge (mono lam hl _ _ hu hv ho)

theorem history_radii (hK : 1 ≤ K) :
    (finiteRadii F).Nonempty ∧ sInf (finiteRadii F) = 1 ∧
    (finiteRadii (G_K K)).Nonempty ∧ sInf (finiteRadii (G_K K)) = 0 := by
  obtain ⟨ne, eq⟩ := Plateau.radius_of_iff monotoneUnderCFL_iff
  exact ⟨ne, eq, Plateau.radius_of_iff (monotoneUnderCFL_G_K_iff hK)⟩

variable {xs : List ℚ}

theorem holdsOn_G_K_iff (hK : 1 ≤ K) (hz : 0 ∈ xs) (hs : K + 1 ∈ xs) (ho : 1 ∈ xs)
    (c : ℚ) : HoldsOn ⟨G_K K, c⟩ xs ↔ c ≤ 0 := by
  rw [← Rat.cast_le (K := ℝ), Rat.cast_zero]
  constructor
  · intro mono
    apply le_of_not_gt
    intro hc
    obtain ⟨lam, hl, hu, hv, order, drop⟩ := move hK hc
    have test := mono lam hl (0, K + 1, 0) (0, K + 1, 1) ⟨hz, hs, hz⟩ ⟨hz, hs, ho⟩
    simp only [toReal, Rat.cast_zero, Rat.cast_add, Rat.cast_one] at test
    exact drop.not_ge (test hu hv order)
  · intro hc lam hl u v _ _ hu hv order
    exact Plateau.nonpositive _ hc lam hl _ _ hu hv order

theorem levelOptimum_eq_zero (hK : 1 ≤ K) (hz : 0 ∈ xs) (hs : K + 1 ∈ xs) (ho : 1 ∈ xs) :
    (levelOptimum (G_K K) xs).map Prod.fst = some 0 := by
  have sharp := holdsOn_G_K_iff hK hz hs ho
  cases h : levelOptimum (G_K K) xs with
  | none =>
    exact absurd ((sharp 1).mp ((levelOptimum_none_iff _ _).mp h 1)) zero_lt_one.not_ge
  | some pair =>
    obtain ⟨r, w⟩ := pair
    obtain ⟨nonneg, _, _, _, spec⟩ := levelOptimum_spec h
    have hr := le_antisymm ((sharp r).mp ((spec r).1.mpr le_rfl)) nonneg
    simp only [Option.map_some, hr]

private theorem ratios (S : List (ℝ × ℝ)) :
    ∃ K : ℚ, 1 ≤ K ∧ ∀ s ∈ S, 0 < s.2 → s.1 / s.2 ≤ K := by
  induction S with
  | nil => exact ⟨1, le_rfl, by simp⟩
  | cons a S ih =>
    obtain ⟨K, hK, bound⟩ := ih
    obtain ⟨r, hr⟩ := exists_rat_gt (a.1 / a.2)
    refine ⟨max r K, hK.trans (le_max_right _ _), fun s hs hq => ?_⟩
    rcases List.mem_cons.mp hs with rfl | hs
    · exact hr.le.trans (Rat.cast_le.mpr (le_max_left _ _))
    · exact (bound s hs hq).trans (Rat.cast_le.mpr (le_max_right _ _))

theorem finite_agreement (S : List (ℝ × ℝ)) :
    ∃ K : ℚ, 1 ≤ K ∧ ∀ s ∈ S, eval s.1 s.2 (G_K K) = eval s.1 s.2 F := by
  obtain ⟨K, hK, bound⟩ := ratios S
  exact ⟨K, hK, fun s hs => outside fun hq => (div_le_iff₀ hq).mp (bound s hs hq)⟩

/-- One threshold matches the extra probes and the entire prefix, including early unbounded values. -/
theorem finite_history :
    ∃ A : ℕ, (∀ B ≥ A, Plateau.value F B = some 1) ∧
      ∀ L : ℕ, ∀ S : List (ℝ × ℝ), ∃ K : ℚ, 1 ≤ K ∧
        (∀ s ∈ S, eval s.1 s.2 (G_K K) = eval s.1 s.2 F) ∧
        (∀ p ∈ levels (A + L), ∀ q ∈ levels (A + L),
          eval (p : ℝ) q (G_K K) = eval (p : ℝ) q F) ∧
        (∀ B ≤ A + L, Plateau.value (G_K K) B = Plateau.value F B) ∧
        ∃ N > A + L, ∀ B ≥ N, Plateau.value (G_K K) B = some 0 := by
  obtain ⟨M, anchors⟩ := Plateau.eventually_three 0 1 (-1)
  let A := max M (Encodable.encode (1/2 : ℚ) + 1)
  refine ⟨A, ?_, fun L S => ?_⟩
  · intro B hB
    obtain ⟨hz, ho, hn⟩ := anchors B ((le_max_left _ _).trans hB)
    have hh : (1/2 : ℚ) ∈ levels B := mem_levels (Nat.lt_of_succ_le
      ((le_max_right _ _).trans hB))
    obtain ⟨w, hit⟩ := levelOptimum_eq_one hz hh ho hn
    simp only [Plateau.value, hit, Option.map_some]
  · let xs := levels (A + L)
    let pairs : List (ℝ × ℝ) := xs.flatMap fun (p : ℚ) => xs.map fun (q : ℚ) => (p, q)
    obtain ⟨K, hK, agree⟩ := finite_agreement (S ++ pairs)
    have table : ∀ p ∈ xs, ∀ q ∈ xs, eval (p : ℝ) q (G_K K) = eval (p : ℝ) q F := by
      intro p hp q hq
      exact agree ((p : ℝ), (q : ℝ)) (List.mem_append.mpr (.inr
        (List.mem_flatMap.mpr ⟨p, hp, List.mem_map.mpr ⟨q, hq, rfl⟩⟩)))
    obtain ⟨D, outer⟩ := Plateau.eventually_three 0 (K + 1) 1
    refine ⟨K, hK, fun s hs => agree s (List.mem_append.mpr (.inl hs)), table, ?_,
      max (A + L + 1) D, Nat.lt_of_succ_le (le_max_left _ _), ?_⟩
    · intro B hB
      exact Plateau.table_value fun p hp q hq =>
        table p (levels_subset hB hp) q (levels_subset hB hq)
    · intro B hB
      obtain ⟨hz, hs, ho⟩ := outer B ((le_max_right _ _).trans hB)
      exact levelOptimum_eq_zero hK hz hs ho

theorem no_sound_signal :
    ¬ ∃ T : (ℕ → Option ℚ) → ℕ → Prop,
      (∀ (x y : ℕ → Option ℚ) (n : ℕ), (∀ i ≤ n, x i = y i) → (T x n ↔ T y n)) ∧
      (∃ n, T (Plateau.value F) n) ∧
      (∀ f : Flux, (∀ x : ℝ, eval x x f = x^2 / 2) →
        (∀ t : ℝ, 0 ≤ t → ∀ p q : ℝ, eval (t * p) (t * q) f = t^2 * eval p q f) →
        ∀ n : ℕ, T (Plateau.value f) n → MonotoneUnderCFL f 1) := by
  rintro ⟨T, invariant, ⟨n, signal⟩, sound⟩
  obtain ⟨A, _, matchHistory⟩ := finite_history
  obtain ⟨K, hK, _, _, same, _⟩ := matchHistory n []
  have agree : ∀ i ≤ n, Plateau.value (G_K K) i = Plateau.value F i :=
    fun i hi => same i (hi.trans (Nat.le_add_left n A))
  have safe := sound _ (consistent_G_K hK) (fun _ => homogeneous_G_K K) n
    ((invariant _ _ n agree).mpr signal)
  exact zero_lt_one.not_ge ((monotoneUnderCFL_G_K_iff hK 1).mp safe)

end NumSpec.Edge.Attainment
