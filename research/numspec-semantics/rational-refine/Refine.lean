namespace NumSpec.Edge

theorem levels_subset {B D : ℕ} (h : B ≤ D) : levels B ⊆ levels D := by
  intro q hq
  obtain ⟨n, hn, rfl⟩ := List.mem_map.mp hq
  exact List.mem_map.mpr ⟨n, List.mem_range.mpr ((List.mem_range.mp hn).trans_le h), rfl⟩

private theorem refineBound_restrict {xs ys : List ℚ} {s : Claim} (sub : xs ⊆ ys)
    (h : HoldsOn s ys) : HoldsOn s xs := by
  have lift {u : Triple ℚ} (hu : OnLevels xs u) : OnLevels ys u :=
    ⟨sub hu.1, sub hu.2.1, sub hu.2.2⟩
  exact fun lam hl u v hu hv => h lam hl u v (lift hu) (lift hv)

private theorem refineBound_lt {f : Flux} {xs : List ℚ} {c : ℚ}
    (fail : ¬ HoldsOn ⟨f, c⟩ xs) :
    ∃ r w, levelOptimum f xs = some (r, w) ∧ r < c := by
  cases h : levelOptimum f xs with
  | none => exact (fail ((levelOptimum_none_iff _ _).mp h c)).elim
  | some p =>
    obtain ⟨r, w⟩ := p
    obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec h
    exact ⟨r, w, rfl, lt_of_not_ge (mt (spec c).1.mpr fail)⟩

/-- A finite optimum stays finite under inclusion. Its witness may change. -/
theorem levelOptimum_refine {f : Flux} {xs ys : List ℚ} {r : ℚ} {w : Witness}
    (sub : xs ⊆ ys) (h : levelOptimum f xs = some (r, w)) :
    ∃ t z, levelOptimum f ys = some (t, z) ∧ t ≤ r := by
  obtain ⟨_, _, _, _, old⟩ := levelOptimum_spec h
  have fail : ¬ HoldsOn ⟨f, r + 1⟩ ys :=
    fun hy => (lt_add_one r).not_ge ((old _).1.mp (refineBound_restrict sub hy))
  obtain ⟨t, z, hit, _⟩ := refineBound_lt fail
  obtain ⟨_, _, _, _, new⟩ := levelOptimum_spec hit
  exact ⟨t, z, hit, (old t).1.mp (refineBound_restrict sub ((new t).1.mpr le_rfl))⟩

-- A strict rise in imbalance eventually outweighs the gap between centers.
private theorem refineBound_imbalance {f : Flux} {xs : List ℚ}
    (all : ∀ c : ℚ, HoldsOn ⟨f, c⟩ xs) (u v : Triple ℚ)
    (hu : OnLevels xs u) (hv : OnLevels xs v) (ho : ordered u v) :
    imbalance f v ≤ imbalance f u := by
  by_contra! rise
  have hk := sub_pos.mpr rise
  let lam := (v.2.1 - u.2.1) / (imbalance f v - imbalance f u) + 1
  have hl : 0 < lam := add_pos_of_nonneg_of_pos
    (div_nonneg (sub_nonneg.mpr ho.2.1) hk.le) zero_lt_one
  have drop : H f lam v < H f lam u :=
    (drop_iff _ _ _ _).mpr ((div_lt_iff₀ hk).mp (lt_add_one _))
  have hm := m_pos drop
  obtain ⟨bu, bv⟩ := (boxes_iff (c := lam * m u v) hl hm).mpr ((le_div_iff₀ hm).mpr le_rfl)
  apply (not_holdsOn_iff ⟨f, lam * m u v⟩ xs).mpr _ (all _)
  refine ⟨⟨lam, u, v⟩, hu, hv, ?_⟩
  rw [check, decide_eq_true_eq]
  exact ⟨hl, bu, bv, ho, drop⟩

private theorem refineBound_pair {f : Flux} {xs : List ℚ}
    (all : ∀ c : ℚ, HoldsOn ⟨f, c⟩ xs) {x y : ℚ} (hx : x ∈ xs) (hy : y ∈ xs)
    (hxy : x ≤ y) :
    (eval x y f = eval x x f ∧ eval x y f = eval y y f) ∧
    (eval y x f = eval y y f ∧ eval y x f = eval x x f) := by
  have step := refineBound_imbalance all
  have xx : OnLevels xs (x, x, x) := ⟨hx, hx, hx⟩
  have yy : OnLevels xs (y, y, y) := ⟨hy, hy, hy⟩
  have xy_le_xx : eval x y f ≤ eval x x f := by
    simpa only [imbalance, sub_self, sub_nonpos] using
      step _ (x, x, y) xx ⟨hx, hx, hy⟩ ⟨le_rfl, le_rfl, hxy⟩
  have xy_le_yy : eval x y f ≤ eval y y f := by
    simpa only [imbalance, sub_self, sub_nonneg] using
      step (x, y, y) _ ⟨hx, hy, hy⟩ yy ⟨hxy, le_rfl, le_rfl⟩
  have xx_le_yx : eval x x f ≤ eval y x f := by
    simpa only [imbalance, sub_self, sub_nonpos] using
      step _ (y, x, x) xx ⟨hy, hx, hx⟩ ⟨hxy, le_rfl, le_rfl⟩
  have yy_le_yx : eval y y f ≤ eval y x f := by
    simpa only [imbalance, sub_self, sub_nonneg] using
      step (y, y, x) _ ⟨hy, hy, hx⟩ yy ⟨le_rfl, le_rfl, hxy⟩
  have center : eval y x f ≤ eval x y f := by
    simpa only [imbalance, sub_self, sub_nonpos] using
      step _ (x, y, x) xx ⟨hx, hy, hx⟩ ⟨le_rfl, hxy, le_rfl⟩
  exact ⟨⟨xy_le_xx.antisymm (xx_le_yx.trans center), xy_le_yy.antisymm (yy_le_yx.trans center)⟩,
    (center.trans xy_le_yy).antisymm yy_le_yx, (center.trans xy_le_xx).antisymm xx_le_yx⟩

theorem levelOptimum_table (f : Flux) (xs : List ℚ) :
    levelOptimum f xs = none ↔
      ∀ x ∈ xs, ∀ y ∈ xs, eval x y f = eval x x f ∧ eval x y f = eval y y f := by
  rw [levelOptimum_none_iff]
  constructor
  · intro all x hx y hy
    rcases le_total x y with h | h
    · exact (refineBound_pair all hx hy h).1
    · exact (refineBound_pair all hy hx h).2
  · intro table c
    have zero (u : Triple ℚ) (hu : OnLevels xs u) : imbalance f u = 0 :=
      sub_eq_zero.mpr ((table _ hu.2.1 _ hu.2.2).1.trans (table _ hu.1 _ hu.2.1).2.symm)
    by_contra fail
    obtain ⟨w, hu, hv, hit⟩ := (not_holdsOn_iff _ _).mp fail
    rw [check, decide_eq_true_eq] at hit
    obtain ⟨_, _, _, ho, drop⟩ := hit
    have gap := (drop_iff f w.lam w.u w.v).mp drop
    rw [zero _ hv, zero _ hu, sub_self, mul_zero] at gap
    exact (sub_nonneg.mpr ho.2.1).not_gt gap

theorem levelOptimum_eventually_lt (f : Flux) (c : ℚ) :
    (¬ (⟨f, c⟩ : Claim).holds) ↔
    ∃ N : ℕ, ∀ B ≥ N, ∃ r w, levelOptimum f (levels B) = some (r, w) ∧ r < c := by
  constructor
  · intro fail
    obtain ⟨N, hN⟩ := searchQuadratic_eventually _ fail
    refine ⟨N, fun B hB => refineBound_lt ?_⟩
    obtain ⟨w, hit⟩ := hN B hB
    intro safe
    rw [(searchQuadratic_none_iff _ _).mpr safe] at hit
    contradiction
  · rintro ⟨N, hN⟩
    obtain ⟨r, w, hit, lt⟩ := hN N le_rfl
    obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec hit
    exact sound _ _ ((spec c).2.mpr lt)

end NumSpec.Edge
