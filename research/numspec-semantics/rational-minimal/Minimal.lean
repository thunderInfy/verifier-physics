namespace NumSpec.Edge

open Paper

private def localHeightRoot (c : ℚ) : ℕ :=
  Nat.sqrt ⌊2 * c / (3 * c - 1)⌋₊

/-- Least state height admitting a failure for the local flux, if any. -/
def localMinHeight (c : ℚ) : Option ℕ :=
  if c ≤ 1/3 then none
  else if 1 < c then some 1
  else if 1/2 < c then some 2
  else some (localHeightRoot c + 2)

def localHeightLevels : ℕ → List ℚ
  | 0 => []
  | 1 => [-1, 0, 1]
  | 2 => [-1/2, 1/2, 1]
  | k + 3 =>
    let n : ℚ := ↑(k + 2 : ℕ)
    let x := (n - 1) / n
    [-x, x, n / (n + 1)]

def localHeightWitness (c : ℚ) : Option Witness :=
  (localMinHeight c).bind fun h => searchQuadratic ⟨localFlux, c⟩ (localHeightLevels h)

theorem localMinHeight_none_iff (c : ℚ) : localMinHeight c = none ↔ c ≤ 1/3 := by
  unfold localMinHeight
  split_ifs <;> simp_all

private theorem localHeightRoot_pos {c : ℚ} (hc : 1/3 < c) (half : c ≤ 1/2) :
    0 < localHeightRoot c := by
  rw [localHeightRoot, Nat.sqrt_pos, Nat.floor_pos, le_div_iff₀ (by linarith : 0 < 3 * c - 1)]
  linarith

-- Equality at a square still gives safety. The first failure needs the next integer.
private theorem localHeightRoot_lt {c : ℚ} (hc : 1/3 < c) {n : ℕ} (hn : 2 ≤ n) :
    localHeightRoot c < n ↔ (n : ℚ) ^ 2 / (3 * n ^ 2 - 2) < c := by
  have hd : 0 < 3 * c - 1 := by linarith
  have ht : 0 ≤ 2 * c / (3 * c - 1) := div_nonneg (by linarith) hd.le
  have hn₁ : (1 : ℚ) ≤ n := by exact_mod_cast (show 1 ≤ n by omega)
  have hden : 0 < 3 * (n : ℚ) ^ 2 - 2 := by linarith only [one_le_pow₀ hn₁ (n := 2)]
  rw [localHeightRoot, Nat.sqrt_lt, Nat.floor_lt ht, Nat.cast_mul, ← sq,
    div_lt_iff₀ hd, div_lt_iff₀ hden]
  constructor <;> intro h <;> linarith only [h]

private theorem minimal_levels_large {c : ℚ} (hc : 1/3 < c) {n : ℕ} (hn : 2 ≤ n)
    (hlt : localHeightRoot c < n) :
    HeightBound (localHeightLevels (n + 1)) (n + 1) ∧
      ¬ HoldsOn ⟨localFlux, c⟩ (localHeightLevels (n + 1)) := by
  have levels_eq : localHeightLevels (n + 1) =
      [-(((n : ℚ) - 1) / n), ((n : ℚ) - 1) / n, (n : ℚ) / (n + 1)] := by
    obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le' hn
    rfl
  rw [levels_eq]
  have height := height_three hn
  refine ⟨height, ?_⟩
  rw [local_height_iff hn height (by simp) (by simp) (by simp)]
  exact ((localHeightRoot_lt hc hn).mp hlt).not_ge

private theorem minimal_levels_fail {c : ℚ} {h : ℕ} (hm : localMinHeight c = some h) :
    HeightBound (localHeightLevels h) h ∧ ¬ HoldsOn ⟨localFlux, c⟩ (localHeightLevels h) := by
  unfold localMinHeight at hm
  split_ifs at hm with third one half <;> obtain rfl := Option.some.inj hm
  · have height : HeightBound [-1, 0, 1] 1 := by
      simp only [HeightBound, List.forall_mem_cons]
      refine ⟨⟨1, 1, ?_⟩, ⟨0, 1, ?_⟩, ⟨1, 1, ?_⟩, by simp⟩ <;> norm_num
    exact ⟨height, mt (local_height_one_iff height (by simp) (by simp) c).mp one.not_ge⟩
  · have height : HeightBound [-1/2, 1/2, 1] 2 := by
      simp only [HeightBound, List.forall_mem_cons]
      refine ⟨⟨1, 2, ?_⟩, ⟨1, 2, ?_⟩, ⟨1, 1, ?_⟩, by simp⟩ <;> norm_num
    exact ⟨height, mt (local_height_two_iff height (by simp) (by simp) (by simp) c).mp half.not_ge⟩
  · have hc := lt_of_not_ge third
    have hp := localHeightRoot_pos hc (le_of_not_gt half)
    exact minimal_levels_large hc (by omega) (Nat.lt_succ_self _)

theorem localMinHeight_iff (c : ℚ) (H : ℕ) :
    (∃ xs : List ℚ, HeightBound xs H ∧ ¬ HoldsOn ⟨localFlux, c⟩ xs) ↔
      ∃ h, localMinHeight c = some h ∧ h ≤ H := by
  constructor
  · rintro ⟨xs, height, fail⟩
    have hc : 1/3 < c := by
      apply lt_of_not_ge
      intro h
      exact fail fun lam hl u v _ _ => (local_holds_iff c).mpr h lam hl (toReal u) (toReal v)
    have hpos : 0 < H := by
      cases xs with
      | nil => exact False.elim (fail (by simp [HoldsOn, OnLevels]))
      | cons a xs =>
        obtain ⟨_, _, _, hq, hqH, _⟩ := height a (by simp)
        exact hq.trans_le hqH
    rw [localMinHeight, if_neg hc.not_ge]
    split_ifs with one half
    · exact ⟨1, rfl, hpos⟩
    · exact ⟨2, rfl, by
        by_contra! small
        exact fail (local_height_one_safe (height.mono (by omega)) (le_of_not_gt one))⟩
    · have large : 2 < H := by
        apply lt_of_not_ge
        exact fun small => fail (local_height_two_safe (height.mono small) (le_of_not_gt half))
      obtain ⟨n, rfl⟩ := Nat.exists_eq_succ_of_ne_zero hpos.ne'
      have hn : 2 ≤ n := by omega
      have hlt := (localHeightRoot_lt hc hn).mpr
        (lt_of_not_ge fun safe => fail (local_height_safe hn height safe))
      exact ⟨_, rfl, by omega⟩
  · rintro ⟨h, hm, hH⟩
    obtain ⟨height, fail⟩ := minimal_levels_fail hm
    exact ⟨_, height.mono hH, fail⟩

theorem localHeightWitness_sound {c : ℚ} {w : Witness} (hit : localHeightWitness c = some w) :
    check ⟨localFlux, c⟩ w = true := by
  obtain ⟨_, _, found⟩ := Option.bind_eq_some_iff.mp hit
  exact searchQuadratic_sound found

theorem localHeightWitness_spec {c : ℚ} {h : ℕ} (hm : localMinHeight c = some h) :
    (localHeightLevels h).length ≤ 3 ∧ HeightBound (localHeightLevels h) h ∧
      ∃ w, searchQuadratic ⟨localFlux, c⟩ (localHeightLevels h) = some w ∧
        localHeightWitness c = some w ∧ check ⟨localFlux, c⟩ w = true := by
  obtain ⟨height, fail⟩ := minimal_levels_fail hm
  obtain ⟨w, hit⟩ := Option.ne_none_iff_exists'.mp (mt (searchQuadratic_none_iff _ _).mp fail)
  refine ⟨?_, height, w, hit, ?_, searchQuadratic_sound hit⟩
  · unfold localHeightLevels
    split <;> simp
  · rw [localHeightWitness, hm]
    exact hit

theorem localHeightWitness_none_iff (c : ℚ) : localHeightWitness c = none ↔ c ≤ 1/3 := by
  rw [← localMinHeight_none_iff]
  cases hm : localMinHeight c with
  | none => simp [localHeightWitness, hm]
  | some h =>
    obtain ⟨_, _, _, _, hit, _⟩ := localHeightWitness_spec hm
    simp [hit]

end NumSpec.Edge
