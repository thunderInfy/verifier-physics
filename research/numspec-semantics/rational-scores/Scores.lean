namespace NumSpec.Edge

def leftScore (s : Claim) (x y a : ℚ) : ℚ :=
  eval a x s.flux - eval a y s.flux

def rightScore (s : Claim) (x y b : ℚ) : ℚ :=
  eval y b s.flux - eval x b s.flux

/-- Clear the maximal ratio's denominator in the strict drop test. -/
private theorem candidate_iff (s : Claim) {u v : Triple ℚ} (he : OneCoord u v) :
    check s (candidate s (u, v)) = true ↔
      0 < s.bound ∧ (v.2.1 - u.2.1) * m u v <
        s.bound * (imbalance s.flux v - imbalance s.flux u) := by
  have hm : 0 < m u v := by
    by_contra! h
    simp only [m, max_le_iff, abs_nonpos_iff] at h
    obtain ⟨⟨ha, hb, hc⟩, ⟨hd, hf, hg⟩⟩ := h
    simp [OneCoord, ha, hb, hc, hd, hf, hg] at he
  simp only [check, decide_eq_true_eq, candidate]
  rw [← lt_div_iff₀ hm, ← div_mul_eq_mul_div, ← drop_iff]
  constructor
  · rintro ⟨hr, _, _, _, hd⟩
    exact ⟨(div_pos_iff_of_pos_right hm).mp hr, hd⟩
  · rintro ⟨hs, hd⟩
    have hr := div_pos hs hm
    obtain ⟨hu, hv⟩ := (boxes_iff hr hm).mpr le_rfl
    exact ⟨hr, hu, hv, ordered_of_one he, hd⟩

theorem center_iff (s : Claim) {x y : ℚ} (a b : ℚ) (hxy : x < y) :
    check s (candidate s ((a, x, b), (a, y, b))) = true ↔
      0 < s.bound ∧ (y - x) * max (max |x| |y|) (max |a| |b|) <
        s.bound * (leftScore s x y a + rightScore s x y b) := by
  have hm : m (a, x, b) (a, y, b) = max (max |x| |y|) (max |a| |b|) := by
    apply eq_of_forall_ge_iff
    intro t
    simp only [m, max_le_iff]
    exact ⟨fun ⟨⟨ha, hx, hb⟩, _, hy, _⟩ => ⟨⟨hx, hy⟩, ha, hb⟩,
      fun ⟨⟨hx, hy⟩, ha, hb⟩ => ⟨⟨ha, hx, hb⟩, ha, hy, hb⟩⟩
  have scores : imbalance s.flux (a, y, b) - imbalance s.flux (a, x, b) =
      leftScore s x y a + rightScore s x y b := by
    simp only [imbalance, leftScore, rightScore]
    ring
  have he : OneCoord (a, x, b) (a, y, b) := .inr (.inl ⟨rfl, hxy, rfl⟩)
  rw [candidate_iff s he, hm, scores]

theorem left_iff (s : Claim) {x y : ℚ} (a b : ℚ) (hxy : x < y) :
    check s (candidate s ((x, a, b), (y, a, b))) = true ↔
      0 < s.bound ∧ eval y a s.flux < eval x a s.flux := by
  have he : OneCoord (x, a, b) (y, a, b) := .inl ⟨hxy, rfl, rfl⟩
  rw [candidate_iff s he]
  apply and_congr_right
  intro hs
  simp only [sub_self, zero_mul, mul_pos_iff_of_pos_left hs, sub_pos, imbalance,
    sub_lt_sub_iff_left]

theorem right_iff (s : Claim) {x y : ℚ} (a b : ℚ) (hxy : x < y) :
    check s (candidate s ((a, b, x), (a, b, y))) = true ↔
      0 < s.bound ∧ eval b x s.flux < eval b y s.flux := by
  have he : OneCoord (a, b, x) (a, b, y) := .inr (.inr ⟨rfl, rfl, hxy⟩)
  rw [candidate_iff s he]
  apply and_congr_right
  intro hs
  simp only [sub_self, zero_mul, mul_pos_iff_of_pos_left hs, sub_pos, imbalance,
    sub_lt_sub_iff_right]

theorem center_dominates {s : Claim} {x y a b p q : ℚ} (hxy : x < y)
    (hl : leftScore s x y a ≤ leftScore s x y p)
    (hr : rightScore s x y b ≤ rightScore s x y q)
    (hm : max |p| |q| ≤ max |a| |b|)
    (h : check s (candidate s ((a, x, b), (a, y, b))) = true) :
    check s (candidate s ((p, x, q), (p, y, q))) = true := by
  obtain ⟨hs, hd⟩ := (center_iff s a b hxy).mp h
  refine (center_iff s p q hxy).mpr ⟨hs, ?_⟩
  exact lt_of_le_of_lt (mul_le_mul_of_nonneg_left (max_le_max le_rfl hm) (sub_pos.mpr hxy).le)
    (hd.trans_le (mul_le_mul_of_nonneg_left (add_le_add hl hr) hs.le))

-- For F(p,q) = p*q the center scores are 2 and 1. A right score of 0 gives a tie.
example :
    let s : Claim := ⟨.mul .L .R, 1⟩
    leftScore s 0 1 (-2) = 2 ∧ rightScore s 0 1 1 = 1 ∧
      check s (candidate s ((-2, 0, 1), (-2, 1, 1))) = true ∧
      check s (candidate s ((-2, 0, 0), (-2, 1, 0))) = false := by decide +kernel

-- The two outer placements require opposite signs at the fixed center.
example :
    let s : Claim := ⟨.mul .L .R, 1⟩
    check s (candidate s ((0, -1, 3), (1, -1, 3))) = true ∧
      check s (candidate s ((0, 1, 3), (1, 1, 3))) = false := by decide +kernel

example :
    let s : Claim := ⟨.mul .L .R, 1⟩
    check s (candidate s ((3, 1, 0), (3, 1, 1))) = true ∧
      check s (candidate s ((3, -1, 0), (3, -1, 1))) = false := by decide +kernel

example :
    let s : Claim := ⟨.R, 0⟩
    check s (candidate s ((0, 0, 0), (0, 0, 1))) = false := by decide +kernel

end NumSpec.Edge
