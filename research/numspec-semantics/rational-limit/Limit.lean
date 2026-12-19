namespace NumSpec.Edge

/-- Finite optima from the nested enumeration, viewed in the reals. -/
def finiteRadii (f : Flux) : Set ℝ :=
  {r | ∃ (B : ℕ) (t : ℚ) (w : Witness),
    levelOptimum f (levels B) = some (t, w) ∧ r = (t : ℝ)}

private theorem eventually_below_failure {f : Flux} {c : ℝ} (fail : ¬ MonotoneUnderCFL f c) :
    ∃ N : ℕ, ∀ B ≥ N, ∃ t w, levelOptimum f (levels B) = some (t, w) ∧ (t : ℝ) < c := by
  obtain ⟨q, hq, w, hit⟩ := (real_failure_iff f c).mp fail
  obtain ⟨N, hN⟩ := (levelOptimum_eventually_lt f q).mp (sound _ w hit)
  refine ⟨N, fun B hB => ?_⟩
  obtain ⟨t, z, opt, lt⟩ := hN B hB
  exact ⟨t, z, opt, (Rat.cast_lt.mpr lt).trans hq⟩

/-- Real admissibility is equivalent to being a lower bound on all finite optima. -/
theorem real_lower_bounds_iff (f : Flux) (c : ℝ) :
    MonotoneUnderCFL f c ↔ ∀ r ∈ finiteRadii f, c ≤ r := by
  constructor
  · rintro h _ ⟨B, t, w, opt, rfl⟩
    by_contra! lt
    obtain ⟨q, htq, hqc⟩ := exists_rat_btwn lt
    obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec opt
    have hit := (spec q).2.mpr (Rat.cast_lt.mp htq)
    exact sound _ _ hit ((real_holds_iff f c).mp h q hqc)
  · intro lower
    by_contra fail
    obtain ⟨N, hN⟩ := eventually_below_failure fail
    obtain ⟨t, w, opt, lt⟩ := hN N le_rfl
    exact lt.not_ge (lower _ ⟨N, t, w, opt, rfl⟩)

theorem finiteRadii_empty_iff (f : Flux) :
    finiteRadii f = ∅ ↔ ∀ p q : ℝ, eval p q f = eval (0 : ℝ) 0 f := by
  rw [← unbounded_iff_constant]
  constructor
  · intro empty c
    rw [real_lower_bounds_iff, empty]
    simp
  · intro all
    apply Set.eq_empty_of_forall_notMem
    intro r hr
    exact (lt_add_one r).not_ge ((real_lower_bounds_iff f _).mp (all (r + 1)) r hr)

private theorem finiteRadii_nonneg (f : Flux) : ∀ r ∈ finiteRadii f, 0 ≤ r := by
  rintro _ ⟨_, t, _, opt, rfl⟩
  exact Rat.cast_nonneg.mpr (levelOptimum_spec opt).1

theorem real_radius_nonneg {f : Flux} (hne : (finiteRadii f).Nonempty) :
    0 ≤ sInf (finiteRadii f) :=
  le_csInf hne (finiteRadii_nonneg f)

theorem real_radius_iff {f : Flux} (hne : (finiteRadii f).Nonempty) (c : ℝ) :
    MonotoneUnderCFL f c ↔ c ≤ sInf (finiteRadii f) := by
  rw [real_lower_bounds_iff]
  exact ⟨le_csInf hne, fun h _ hr => h.trans (csInf_le ⟨0, finiteRadii_nonneg f⟩ hr)⟩

/-- Every sufficiently long prefix has a finite optimum within ε of the sharp radius. -/
theorem finiteRadii_converge {f : Flux} (hne : (finiteRadii f).Nonempty)
    (ε : ℝ) (hε : 0 < ε) :
    ∃ N : ℕ, ∀ B ≥ N, ∃ t w, levelOptimum f (levels B) = some (t, w) ∧
      sInf (finiteRadii f) ≤ (t : ℝ) ∧ (t : ℝ) < sInf (finiteRadii f) + ε := by
  have fail : ¬ MonotoneUnderCFL f (sInf (finiteRadii f) + ε) :=
    mt (real_radius_iff hne _).mp (lt_add_of_pos_right _ hε).not_ge
  obtain ⟨N, hN⟩ := eventually_below_failure fail
  refine ⟨N, fun B hB => ?_⟩
  obtain ⟨t, w, opt, lt⟩ := hN B hB
  exact ⟨t, w, opt, csInf_le ⟨0, finiteRadii_nonneg f⟩ ⟨B, t, w, opt, rfl⟩, lt⟩

/-- Attainment is equivalent to stabilization of the value. Witnesses may vary. -/
theorem finiteRadii_stabilize_iff {f : Flux} (hne : (finiteRadii f).Nonempty) :
    sInf (finiteRadii f) ∈ finiteRadii f ↔
      ∃ (N : ℕ) (t : ℚ), ∀ B ≥ N, ∃ w, levelOptimum f (levels B) = some (t, w) := by
  constructor
  · rintro ⟨N, t, w, opt, eq⟩
    refine ⟨N, t, fun B hB => ?_⟩
    obtain ⟨u, z, hit, le⟩ := levelOptimum_refine (levels_subset hB) opt
    have lower : sInf (finiteRadii f) ≤ (u : ℝ) :=
      csInf_le ⟨0, finiteRadii_nonneg f⟩ ⟨B, u, z, hit, rfl⟩
    rw [eq] at lower
    exact ⟨z, le.antisymm (Rat.cast_le.mp lower) ▸ hit⟩
  · rintro ⟨N, t, stable⟩
    obtain ⟨w, opt⟩ := stable N le_rfl
    refine ⟨N, t, w, opt, ?_⟩
    have lower : sInf (finiteRadii f) ≤ (t : ℝ) :=
      csInf_le ⟨0, finiteRadii_nonneg f⟩ ⟨N, t, w, opt, rfl⟩
    refine lower.eq_or_lt.resolve_right fun lt => ?_
    obtain ⟨M, hM⟩ := finiteRadii_converge hne _ (sub_pos.mpr lt)
    obtain ⟨u, z, hit, _, upper⟩ := hM (max M N) (le_max_left _ _)
    obtain ⟨v, same⟩ := stable (max M N) (le_max_right _ _)
    have eq : u = t := congrArg Prod.fst (Option.some.inj (hit.symm.trans same))
    rw [eq, add_sub_cancel] at upper
    exact lt_irrefl _ upper

end NumSpec.Edge
