namespace NumSpec.Edge

/-- At the half-box boundary the two flux budgets give a correction of at most
    3*M/2. Use 2*M for both the center and the correction before the last round. -/
private theorem r424ErrorBound {k p : ℕ} (hk : 219 ≤ k) (hp : k ≤ p)
    {a b c r M : ℚ} (ha : |a| ≤ M) (hb : |b| ≤ M) (hc : |c| ≤ M)
    (hr : 0 < r) (box : r*M ≤ 1/2) :
    |HRounded p Paper.localFlux r (a,b,c) - H Paper.localFlux r (a,b,c)| ≤
      18 * (1/(2:ℚ)^k) * M := by
  have rel := RN_relative p (by omega)
  have right := verdict_flux_bound hk hp rel hb hc
  have left := verdict_flux_bound hk hp rel ha hb
  have diff := (right.sub left).round hk hp rel (by decide)
  have step := (diff.scale (abs_of_pos hr).le).round hk hp rel (by decide)
  have nn := (abs_nonneg b).trans hb
  have size : r * (3 * M^2 / 2 + 3 * M^2 / 2) ≤ 2*M := calc
    _ = r*M * (3*M) := by ring
    _ ≤ 1/2 * (3*M) := mul_le_mul_of_nonneg_right box (by positivity)
    _ ≤ 2*M := by linarith only [nn]
  have pre := step.center (hb.trans (by linarith only [nn] : M ≤ 2*M)) size
  exact (pre.round hk hp rel (by decide)).2.trans_eq (by push_cast; ring)

theorem compactDyadic_422_error {p : ℕ} (hp : 422 ≤ p) {r : ℚ} {u : Triple ℚ}
    (hu : CompactDyadicStates u) (hr : 0 < r) (box : inBox r (1/2) u) :
    |HRounded p Paper.localFlux r u - H Paper.localFlux r u| ≤ 1/2^300 := by
  let M := max |u.1| (max |u.2.1| |u.2.2|)
  have ha : |u.1| ≤ M := le_max_left _ _
  have hb : |u.2.1| ≤ M := le_max_of_le_right (le_max_left _ _)
  have hc : |u.2.2| ≤ M := le_max_of_le_right (le_max_right _ _)
  have small : r*M ≤ 1/2 := by
    unfold M
    simp only [mul_max_of_nonneg _ _ hr.le, max_le_iff]
    exact box
  have bound : M ≤ ((10^32 - 1 : ℕ) : ℚ) :=
    max_le (sharp_state (hu.1 _ (by simp)).1)
      (max_le (sharp_state (hu.1 _ (by simp)).1) (sharp_state (hu.1 _ (by simp)).1))
  apply (r424ErrorBound (by decide) hp ha hb hc hr small).trans
  exact (mul_le_mul_of_nonneg_left bound (by positivity)).trans (by decide +kernel)

theorem compactDyadic_422_reflect {p : ℕ} (hp : 422 ≤ p) (r : ℚ) (u : Triple ℚ) :
    HRounded p Paper.localFlux r (-u.2.2,-u.2.1,-u.1) =
      -HRounded p Paper.localFlux r u := by
  change RN p (-u.2.1 - center214J p r (-u.2.2) (-u.2.1) (-u.1)) =
    -RN p (u.2.1 - center214J p r u.1 u.2.1 u.2.2)
  rw [verdict214_reflect (by omega), neg_sub_neg, ← neg_sub, (RN_roundLaw p (by omega)).1]

theorem compactDyadic_423_error {p : ℕ} (hp : 423 ≤ p) {r : ℚ} {u : Triple ℚ}
    (hu : CompactDyadicStates u) (hr : 0 < r) (box : inBox r (1/2) u) :
    |HRounded p Paper.localFlux r u - H Paper.localFlux r u| ≤ 1/2^300 :=
  compactDyadic_422_error (by omega) hu hr box

theorem compactDyadic_423_reflect {p : ℕ} (hp : 423 ≤ p) (r : ℚ) (u : Triple ℚ) :
    HRounded p Paper.localFlux r (-u.2.2,-u.2.1,-u.1) =
      -HRounded p Paper.localFlux r u :=
  compactDyadic_422_reflect (by omega) r u

theorem compactDyadic_424_error {p : ℕ} (hp : 424 ≤ p) {r : ℚ} {u : Triple ℚ}
    (hu : CompactDyadicStates u) (hr : 0 < r) (box : inBox r (1/2) u) :
    |HRounded p Paper.localFlux r u - H Paper.localFlux r u| ≤ 1/2^300 :=
  compactDyadic_423_error (by omega) hu hr box

theorem compactDyadic_424_reflect {p : ℕ} (hp : 424 ≤ p) (r : ℚ) (u : Triple ℚ) :
    HRounded p Paper.localFlux r (-u.2.2,-u.2.1,-u.1) =
      -HRounded p Paper.localFlux r u :=
  compactDyadic_423_reflect (by omega) r u

end NumSpec.Edge
