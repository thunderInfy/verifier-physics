namespace NumSpec.Edge

def rescaleTriple (t : ℚ) (u : Triple ℚ) : Triple ℚ :=
  (t * u.1, t * u.2.1, t * u.2.2)

def rescaleWitness (t : ℚ) (w : Witness) : Witness :=
  ⟨w.lam / t, rescaleTriple t w.u, rescaleTriple t w.v⟩

theorem localFlux_rescale {t : ℚ} (ht : 0 < t) (p q : ℚ) :
    eval (t * p) (t * q) Paper.localFlux = t^2 * eval p q Paper.localFlux := by
  rw [local_eval, local_eval, threeG, threeG, abs_mul, abs_mul, abs_of_pos ht,
    ← mul_max_of_nonneg _ _ ht.le]
  ring

theorem H_rescale {t : ℚ} (ht : 0 < t) (lam : ℚ) (u : Triple ℚ) :
    H Paper.localFlux (lam / t) (rescaleTriple t u) = t * H Paper.localFlux lam u := by
  rcases u with ⟨a, b, d⟩
  simp only [rescaleTriple, H, localFlux_rescale ht]
  rw [← mul_sub, pow_two, mul_assoc t t, ← mul_assoc (lam / t), div_mul_cancel₀ _ ht.ne']
  ring

theorem drop_rescale {t : ℚ} (ht : 0 < t) (w : Witness) :
    let scaled := rescaleWitness t w
    H Paper.localFlux scaled.lam scaled.u - H Paper.localFlux scaled.lam scaled.v =
      t * (H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v) := by
  simp only [rescaleWitness, H_rescale ht, mul_sub]

theorem check_rescale {t : ℚ} (ht : 0 < t) (c : ℚ) (w : Witness) :
    check ⟨Paper.localFlux, c⟩ (rescaleWitness t w) = check ⟨Paper.localFlux, c⟩ w := by
  have cfl (x : ℚ) : w.lam / t * |t * x| = w.lam * |x| := by
    rw [abs_mul, abs_of_pos ht, ← mul_assoc, div_mul_cancel₀ _ ht.ne']
  simp only [check, rescaleWitness, H_rescale ht, mul_lt_mul_iff_right₀ ht,
    div_pos_iff_of_pos_right ht]
  simp only [inBox, ordered, rescaleTriple, cfl, mul_le_mul_iff_right₀ ht]

/-- A passing physical check at the claimed depth leaves only the predecessor search. -/
theorem checkFirstCenter_of_valid {c : ℚ} {N : ℕ} {w : Witness}
    (ok : check ⟨Paper.localFlux, c⟩ w = true) (depth : witnessDepth w = N) :
    checkFirstCenter c N w =
      ((searchCenter c (levels (N - 1))).1.isNone, 1 + (searchCenter c (levels (N - 1))).2) := by
  simp [checkFirstCenter, ok, depth]

theorem checkFirstCenter_eq_of_valid {c : ℚ} {N : ℕ} {w v : Witness}
    (hw : check ⟨Paper.localFlux, c⟩ w = true) (dw : witnessDepth w = N)
    (hv : check ⟨Paper.localFlux, c⟩ v = true) (dv : witnessDepth v = N) :
    checkFirstCenter c N w = checkFirstCenter c N v := by
  rw [checkFirstCenter_of_valid hw dw, checkFirstCenter_of_valid hv dv]

def lateWitness : Witness := rescaleWitness 2 halfWitness

theorem halfWitness_check : check Paper.spec halfWitness = true := by
  have ok := congrArg Prod.fst halfWitness_replay
  rw [checkFirstCenter_fst] at ok
  exact ((checkFirstPrefix_iff Paper.spec 12 halfWitness).mp ok).1

theorem lateWitness_check : check Paper.spec lateWitness = true :=
  (check_rescale (t := 2) (by decide) (1/2) halfWitness).trans halfWitness_check

theorem lateWitness_depth : witnessDepth lateWitness = 24 := by decide +kernel

theorem lateWitness_values :
    H Paper.localFlux lateWitness.lam lateWitness.u = -1/6 ∧
    H Paper.localFlux lateWitness.lam lateWitness.v = -2/9 := by decide +kernel

theorem lateWitness_drop :
    H Paper.localFlux lateWitness.lam lateWitness.u -
      H Paper.localFlux lateWitness.lam lateWitness.v = 1/18 := by
  refine (drop_rescale (t := 2) (by decide) halfWitness).trans ?_
  exact (congrArg (2 * ·) halfWitness_drop).trans (by decide +kernel)

theorem lateFile_bytes : lateFileBytes = certificateBytes 24 lateWitness := by decide +kernel

theorem lateFile_replayPair :
    ∃ calls, replayPair [49, 47, 50] lateFileBytes = some (1/2, 24, false, calls) := by
  have rejected : (checkFirstCenter (1/2) 24 lateWitness).1 = false := by
    rw [checkFirstCenter_fst, Bool.eq_false_iff, Ne, checkFirstPrefix_iff]
    rintro ⟨_, _, _, least⟩
    exact (by decide : (12 : ℕ) ≠ 24) (halfFile_pair_refutation.2.unique least)
  refine ⟨(checkFirstCenter (1/2) 24 lateWitness).2, ?_⟩
  rw [replayPair_eq_some, replayCompact_iff]
  exact ⟨halfProposal_unpacked, ⟨by decide +kernel, lateWitness, lateFile_bytes,
    by decide +kernel, Prod.ext rejected rfl⟩⟩

theorem latePredecessor_cost : (searchCenter (1/2) (levels 23)).2 = 13 := by
  have ys : (levels 23).mergeSort =
      [-2, -1, -2/3, -1/2, -1/3, -1/4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1/4, 1/3, 1/2, 1, 2] := by
    rw [List.mergeSort_eq_insertionSort (· ≤ ·)]
    decide +kernel
  have zs : collapseRuns ((levels 23).mergeSort (fun a b => |b| ≤ |a|)) =
      [-2, 2, -1, 1, -2/3, -1/2, 1/2, -1/3, 1/3, -1/4, 1/4, 0] := by
    rw [show levels 23 =
      [0, 0, 0, -1, 0, -1/2, 0, 1, 1/2, 0, -1/3, 1/3, 0, -2, 0, -2/3, 0, -1/4, 1/4, 0, 0, 2, 0]
      by decide +kernel]
    norm_num [List.mergeSort, List.MergeSort.Internal.splitInTwo, List.merge, collapseRuns]
  simp only [searchCenter, ys, zs]
  decide +kernel

theorem lateFile_replayPair_exact :
    replayPair [49, 47, 50] lateFileBytes = some (1/2, 24, false, 14) := by
  obtain ⟨calls, replay⟩ := lateFile_replayPair
  obtain ⟨_, w, bytes, _, result⟩ :=
    (replayCompact_iff _ _ _ _ _).mp ((replayPair_eq_some _ _ _ _ _ _).mp replay).2
  have eq := (certificateBytes_injective (bytes.symm.trans lateFile_bytes)).2
  rw [eq, checkFirstCenter_of_valid (c := 1/2) lateWitness_check lateWitness_depth] at result
  have cost : 1 + (searchCenter (1/2) (levels 23)).2 = calls := congrArg Prod.snd result
  rw [latePredecessor_cost] at cost
  rw [replay, ← cost]

theorem rescaling_file_comparison :
    check Paper.spec halfWitness = true ∧ check Paper.spec lateWitness = true ∧
    replayPair [49, 47, 50] halfFileBytes = some (1/2, 12, true, 31) ∧
    ∃ calls, replayPair [49, 47, 50] lateFileBytes = some (1/2, 24, false, calls) :=
  ⟨halfWitness_check, lateWitness_check, halfFile_replayPair, lateFile_replayPair⟩

end NumSpec.Edge
