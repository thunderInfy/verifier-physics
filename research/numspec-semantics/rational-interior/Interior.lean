namespace NumSpec.Edge

/-- The slot at a positive square adds no new level. -/
private theorem interior_square_subset {m : ℕ} (hm : 0 < m) :
    levels (m ^ 2 + 1) ⊆ levels (m ^ 2) := by
  intro a ha
  by_cases hz : a = 0
  · subst a
    exact levels_subset (show 1 ≤ m ^ 2 from Nat.pow_pos hm)
      (show (0 : ℚ) ∈ levels 1 by decide +kernel)
  rw [mem_levels_iff_encode_lt hz] at ha ⊢
  refine lt_of_le_of_ne (Nat.le_of_lt_succ ha) ?_
  intro eq
  have square : Nat.pair 0 m = m ^ 2 := by simp [Nat.pair, hm, sq]
  have pair : Nat.pair (Equiv.intEquivNat a.num) a.den = Nat.pair 0 m :=
    eq.trans square.symm
  exact Rat.num_ne_zero.mpr hz (Equiv.intEquivNat.injective (Nat.pair_eq_pair.mp pair).1)

/-- The window fits as soon as the slot with coordinates (2n, 2n + 1) is included. -/
private theorem interior_window_subset {n : ℕ} (hn : 2 ≤ n) :
    [-windowX n, windowX n, windowY n] ⊆ levels ((2 * n + 1) ^ 2 + (2 * n + 1)) := by
  have mem {a : ℚ} {p q : ℕ} (hp : p ≤ n) (hq : 0 < q) (hqn : q ≤ 2 * n + 1)
      (he : |a| = (p : ℚ) / q) : a ∈ levels ((2 * n + 1) ^ 2 + (2 * n + 1)) := by
    obtain ⟨num, den⟩ := reduced_bounds hq he
    have code := (int_code_bounds a.num).2
    have lt : Equiv.intEquivNat a.num < 2 * n + 1 := by omega
    have mono : StrictMono (Nat.pair (Equiv.intEquivNat a.num)) :=
      fun _ _ h => Nat.pair_lt_pair_right _ h
    apply mem_levels
    apply lt_of_le_of_lt (mono.monotone (den.trans hqn))
    rw [Nat.pair, if_pos lt, sq]
    exact Nat.add_lt_add_left lt _
  have hx : |windowX n| = ((n - 1 : ℕ) : ℚ) / ((2 * n - 1 : ℕ) : ℚ) := by
    rw [abs_of_pos (windowX_pos hn)]
    simp [windowX, Nat.cast_sub (show 1 ≤ n by omega), Nat.cast_sub (show 1 ≤ 2 * n by omega)]
  have hy : |windowY n| = (n : ℚ) / ((2 * n + 1 : ℕ) : ℚ) := by
    rw [abs_of_pos ((windowX_pos hn).trans (windowX_lt_windowY hn))]
    simp [windowY]
  simp only [List.cons_subset, List.nil_subset, and_true]
  exact ⟨mem (by omega) (by omega) (by omega) ((abs_neg _).trans hx),
    mem (by omega) (by omega) (by omega) hx, mem le_rfl (by omega) le_rfl hy⟩

private theorem interior_prefix_cutoff {c : ℚ} {n : ℕ} (hn : 1 ≤ n)
    (safe : HoldsOn ⟨Paper.localFlux, c⟩ (levels ((2 * n + 1) ^ 2 + (2 * n + 1)))) :
    let D := (n : ℚ) * (2 * n - 1)
    c ≤ D / (3 * D - 2) := by
  rcases hn.eq_or_lt with eq | large
  · subst n
    have sub : ([-1, 1] : List ℚ) ⊆ levels 8 := by decide +kernel
    norm_num
    exact (local_two_iff zero_lt_one c).mp
      (refineBound_restrict (sub.trans (levels_subset (by decide))) safe)
  intro D
  have hx := windowX_pos large
  have hxy := windowX_lt_windowY large
  have bound := (local_three_iff hx hxy c).mp
    (refineBound_restrict (interior_window_subset large) safe)
  have hn' : (2 : ℚ) ≤ n := by exact_mod_cast show 2 ≤ n from large
  have hD : 0 < D := mul_pos (by linarith only [hn']) (by linarith only [hn'])
  exact bound.trans_eq (prefix_cutoff (hx.trans hxy) hD (window_ratio large))

/-- Both the last safe prefix and the first hit are strictly between the squares. -/
theorem localLeast_interior {c : ℚ} {N : ℕ} (least : localLeast c = some N) :
    let r := localBracketIndex c
    (2 * r) ^ 2 < N - 1 ∧ N < (2 * r + 4) ^ 2 := by
  intro r
  have hc : 1/3 < c := lt_of_not_ge fun h => by
    rw [(localLeast_none_iff c).mpr h] at least
    contradiction
  obtain ⟨K, result, _, hit⟩ := localLeast_spec hc
  have eq := Option.some.inj (result.symm.trans least)
  subst K
  have safe (B : ℕ) : HoldsOn ⟨Paper.localFlux, c⟩ (levels B) ↔ B < N := by
    rw [← searchQuadratic_none_iff, ← not_le, ← hit]
    constructor
    · rintro miss ⟨w, found, _⟩
      rw [miss] at found
      contradiction
    · intro nohit
      by_contra found
      obtain ⟨w, hw⟩ := Option.ne_none_iff_exists'.mp found
      exact nohit ⟨w, hw, searchQuadratic_sound hw⟩
  constructor
  · rw [Nat.lt_sub_iff_add_lt, ← safe]
    by_cases zero : r = 0
    · rw [zero, show levels ((2 * 0) ^ 2 + 1) = [0] by decide +kernel]
      intro lam _ u v hu hv _ _ _
      simp only [OnLevels, List.mem_singleton] at hu hv
      have eq : u = v := by ext <;> simp [hu, hv]
      rw [eq]
    exact refineBound_restrict (interior_square_subset (by omega))
      ((searchQuadratic_none_iff _ _).mp (searchQuadratic_local_bracket_lower hc))
  · have above := mt (le_localBracketIndex_iff hc (Nat.succ_pos r)).mpr (Nat.not_succ_le_self r)
    have le : N ≤ (2 * (r + 1) + 1) ^ 2 + (2 * (r + 1) + 1) :=
      le_of_not_gt fun lt => above (interior_prefix_cutoff (Nat.succ_pos r) ((safe _).mpr lt))
    exact le.trans_lt (by nlinarith)

example : (2 * localBracketIndex 2) ^ 2 < 1 ∧ 8 < (2 * localBracketIndex 2 + 4) ^ 2 :=
  by decide +kernel

example : [-windowX 2, windowX 2, windowY 2] ⊆ levels 30 :=
  interior_window_subset (by decide)

example : (2 * localBracketIndex (1/2)) ^ 2 < 12 - 1 ∧
    12 < (2 * localBracketIndex (1/2) + 4) ^ 2 :=
  localLeast_interior localLeast_half

end NumSpec.Edge
