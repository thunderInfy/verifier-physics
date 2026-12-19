namespace NumSpec.Edge

/-- Bounds on the reduced fields of each of the three states. -/
def TripleWidth (u : Triple ℚ) : Prop :=
  ∀ a ∈ [u.1, u.2.1, u.2.2], a.num.natAbs ≤ 4 ∧ a.den ≤ 7

/-- All three blocks of the shortlist use the same rule for the step ratio. -/
private theorem searchQuadratic_lam {s : Claim} {xs : List ℚ} {w : Witness}
    (hit : searchQuadratic s xs = some w) : w.lam = s.bound / m w.u w.v := by
  unfold searchQuadratic at hit
  obtain ⟨_, _, hit⟩ := List.exists_of_findSome?_eq_some hit
  obtain ⟨_, hit⟩ := Option.ite_none_right_eq_some.mp hit
  obtain ⟨_, mem, hit⟩ := List.exists_of_findSome?_eq_some hit
  obtain ⟨rfl, _⟩ := Option.guard_eq_some_iff.mp hit
  simp only [shortlist, List.mem_append, List.mem_map] at mem
  rcases mem with (⟨_, _, rfl⟩ | ⟨_, _, rfl⟩) | ⟨_, _, rfl⟩ <;> rfl

private theorem magnitude_mem {xs : List ℚ} {u v : Triple ℚ}
    (hu : OnLevels xs u) (hv : OnLevels xs v) : ∃ a ∈ xs, m u v = |a| := by
  have pick {x y : ℚ} (hx : ∃ a ∈ xs, x = |a|) (hy : ∃ a ∈ xs, y = |a|) :
      ∃ a ∈ xs, max x y = |a| := by
    rcases max_choice x y with h | h
    · rwa [h]
    · rwa [h]
  have triple {t : Triple ℚ} (ht : OnLevels xs t) :
      ∃ a ∈ xs, max |t.1| (max |t.2.1| |t.2.2|) = |a| :=
    pick ⟨_, ht.1, rfl⟩ (pick ⟨_, ht.2.1, rfl⟩ ⟨_, ht.2.2, rfl⟩)
  exact pick (triple hu) (triple hv)

private theorem div_abs_width (c : ℚ) {a : ℚ} (pos : 0 < |a|)
    (width : a.num.natAbs ≤ 4 ∧ a.den ≤ 7) :
    (c / |a|).num.natAbs ≤ 7 * c.num.natAbs ∧ (c / |a|).den ≤ 4 * c.den := by
  have hp : 0 < a.num.natAbs := by
    by_contra! h
    rw [abs_fraction, Nat.eq_zero_of_le_zero h, Nat.cast_zero, zero_div] at pos
    exact lt_irrefl _ pos
  have frac : abs (c / |a|) = ((c.num.natAbs * a.den : ℕ) : ℚ) / (c.den * a.num.natAbs : ℕ) := by
    rw [abs_div, abs_abs, abs_fraction c, abs_fraction a, div_div_div_eq,
      Nat.cast_mul, Nat.cast_mul]
  obtain ⟨hn, hd⟩ := reduced_bounds (Nat.mul_pos c.pos hp) frac
  rw [Nat.mul_comm 7, Nat.mul_comm 4]
  exact ⟨hn.trans (Nat.mul_le_mul_left _ width.2), hd.trans (Nat.mul_le_mul_left _ width.1)⟩

/-- Field bounds for the witness actually returned at a first failing prefix through 64. -/
theorem localDirectCenter_width {c : ℚ} {N : ℕ} {bs : List ℕ} {w : Witness}
    (out : localDirectCenter c = some (N, bs, w)) (cap : N ≤ 64) :
    TripleWidth w.u ∧ TripleWidth w.v ∧
    w.lam.num.natAbs ≤ 7 * c.num.natAbs ∧ w.lam.den ≤ 4 * c.den := by
  rw [localDirectCenter_eq] at out
  have least : localLeast c = some N := by
    rw [← localDirect_fst, ← localDirectCertificate_projection, out]
    rfl
  obtain ⟨_, _, result, _, hit, _⟩ := localDirectCertificate_spec least
  rw [out, Option.some.injEq, Prod.mk.injEq, Prod.mk.injEq] at result
  obtain ⟨_, _, rfl⟩ := result
  obtain ⟨hu, hv⟩ := searchQuadratic_onLevels hit
  have state (a : ℚ) (ha : a ∈ levels N) : a.num.natAbs ≤ 4 ∧ a.den ≤ 7 := by
    obtain ⟨p, q, hp, hq, hq', frac⟩ := rectangle_of_mem_levels (n := 2) (B := N) cap a ha
    obtain ⟨hn, hd⟩ := reduced_bounds hq frac
    exact ⟨hn.trans hp, hd.trans hq'⟩
  have triple {t : Triple ℚ} (ht : OnLevels (levels N) t) : TripleWidth t := by
    intro a ha
    apply state
    simp only [List.mem_cons, List.not_mem_nil, or_false] at ha
    rcases ha with rfl | rfl | rfl
    · exact ht.1
    · exact ht.2.1
    · exact ht.2.2
  refine ⟨triple hu, triple hv, ?_⟩
  have ok := searchQuadratic_sound hit
  simp only [check, decide_eq_true_eq] at ok
  have pos := m_pos ok.2.2.2.2
  obtain ⟨a, ha, hm⟩ := magnitude_mem hu hv
  rw [searchQuadratic_lam hit, hm]
  rw [hm] at pos
  exact div_abs_width c pos (state a ha)

theorem localDirectCenter_digits {c : ℚ} {N : ℕ} {bs : List ℕ} {w : Witness}
    (out : localDirectCenter c = some (N, bs, w)) (cap : N ≤ 64)
    (num : c.num.natAbs < 10 ^ 32) (den : c.den < 10 ^ 32) :
    w.lam.num.natAbs < 10 ^ 33 ∧ w.lam.den < 10 ^ 33 := by
  obtain ⟨_, _, hn, hd⟩ := localDirectCenter_width out cap
  omega

-- Check the candidate arithmetic independently of discovery.
example :
    let c : ℚ := 34782608695652173913043478260871 / 99999999999999999999999999999999
    let u : Triple ℚ := (3/4, -4/5, 3/4)
    let v : Triple ℚ := (3/4, -3/4, 3/4)
    let r := (candidate ⟨Paper.localFlux, c⟩ (u, v)).lam
    10 ^ 31 ≤ c.num.natAbs ∧ c.num.natAbs < 10 ^ 32 ∧
    10 ^ 31 ≤ c.den ∧ c.den < 10 ^ 32 ∧ m u v = 4/5 ∧
    r.num.natAbs = 173913043478260869565217391304355 ∧
    r.den = 399999999999999999999999999999996 ∧
    10 ^ 32 ≤ r.num.natAbs ∧ r.num.natAbs < 10 ^ 33 ∧
    10 ^ 32 ≤ r.den ∧ r.den < 10 ^ 33 := by
  decide +kernel

end NumSpec.Edge
