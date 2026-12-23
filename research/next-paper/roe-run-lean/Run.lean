import Faces

/-!
# No CFL limit protects a whole run

Theorems 1 and 2 of research/milestone-sw/ROE_RUN.md, about the flux read from the bytes of the problem file. The
definitions are in `RunStatement.lean` and in ../roe-lean/Statement.lean.
-/

namespace OneStep

/-- Depth and momentum of cell 1 (the momentum with its sign changed) when every step has the CFL number `c`. -/
noncomputable def path (c : ℝ) : ℕ → ℝ × ℝ
  | 0 => (1 / 4, 7 / 10)
  | k + 1 =>
    let x := (path c k).1
    let m := (path c k).2
    let lam := c / (m / x + √x)
    (x - lam * (m + 1 / 10), m - lam * (m ^ 2 / x + x ^ 2 / 2 - 51 / 100))

/-- The step sizes of `path`. -/
noncomputable def pathStep (c : ℝ) (k : ℕ) : ℝ := c / ((path c k).2 / (path c k).1 + √(path c k).1)

section path
variable {c : ℝ} (hc : 0 < c) (hc2 : c ≤ 1 / 2)
include hc

theorem pathStep_spec {k : ℕ} (h : Region (path c k).1 (path c k).2) : 0 < pathStep c k ∧
    pathStep c k * ((path c k).2 / (path c k).1 + √(path c k).1) = c := by
  have : 0 < (path c k).2 / (path c k).1 + √(path c k).1 := by linarith [h.velocity_gt, h.root.1]
  exact ⟨div_pos hc this, div_mul_cancel₀ _ this.ne'⟩

include hc2

/-- The path stays in the region as long as the depth is positive. -/
theorem path_region {n : ℕ} (hn : ∀ k ≤ n, 0 < (path c k).1) : Region (path c n).1 (path c n).2 := by
  induction n with
  | zero => exact region_start
  | succ n ih =>
    have h := ih fun k hk => hn k (hk.trans n.le_succ)
    obtain ⟨h1, h2⟩ := pathStep_spec hc h
    exact h.next h1 (h2.le.trans hc2) (hn (n + 1) le_rfl)

/-- The path empties cell 1. -/
theorem path_ends : ∃ k, (path c k).1 ≤ 0 := by
  by_contra hn
  simp only [not_exists, not_le] at hn
  have reg := fun k => path_region hc hc2 (n := k) fun j _ => hn j
  have spec := fun k => pathStep_spec hc (reg k)
  obtain ⟨k, hk⟩ := recurrence_ends (x := fun k => (path c k).1) (p := fun k => (path c k).2) (lam := pathStep c)
    (N := 0) (reg 0) (fun k => (spec k).1) (fun _ => rfl) (fun _ _ => rfl) (fun k => (spec k).2.le.trans hc2) hc
    (fun k _ => (spec k).2.ge)
  exact absurd hk (not_le.2 (hn k))

end path

/-- **Theorem 2**: any run from our start empties cell 1, if every step has a CFL number in `(0, 1 / 2]` on its own
input, and at least `c > 0` from step `N` on. This is asked only of steps before which no depth of cell 1 was `≤ 0`. -/
theorem run_ends {lam : ℕ → ℝ} {c : ℝ} {N : ℕ} (hc : 0 < c)
    (h : ∀ k, (∀ j ≤ k, 0 < (p.run 1 lam ((1 / 4, -7 / 10), (1, 1 / 10)) j).1.1) →
      0 < lam k ∧ lam k * p.gridSpeed 1 (p.run 1 lam ((1 / 4, -7 / 10), (1, 1 / 10)) k) ≤ 1 / 2 ∧
      (N ≤ k → c ≤ lam k * p.gridSpeed 1 (p.run 1 lam ((1 / 4, -7 / 10), (1, 1 / 10)) k))) :
    ∃ k, (p.run 1 lam ((1 / 4, -7 / 10), (1, 1 / 10)) k).1.1 ≤ 0 := by
  by_contra hn
  simp only [not_exists, not_le] at hn
  have H := fun k => h k fun j _ => hn j
  have reg : ∀ k, ∃ x m, p.run 1 lam ((1 / 4, -7 / 10), (1, 1 / 10)) k = state x m ∧ Region x m := by
    intro k
    induction k with
    | zero => exact ⟨1 / 4, 7 / 10, by simp only [Problem.run, state, neg_div], region_start⟩
    | succ k ih =>
      obtain ⟨x, m, e, r⟩ := ih
      obtain ⟨h1, h2, -⟩ := H k
      have h3 := hn (k + 1)
      rw [e, gridSpeed_state r] at h2
      rw [Problem.run, e, gridStep_state r] at h3
      exact ⟨_, _, by rw [Problem.run, e, gridStep_state r], r.next h1 h2 h3⟩
  choose x m e r using reg
  have next : ∀ k, state (x (k + 1)) (m (k + 1)) = state (x k - lam k * (m k + 1 / 10))
      (m k - lam k * (m k ^ 2 / x k + x k ^ 2 / 2 - 51 / 100)) := fun k => by
    rw [← e (k + 1), Problem.run, e k, gridStep_state (r k)]
  have speed : ∀ k, p.gridSpeed 1 (p.run 1 lam ((1 / 4, -7 / 10), (1, 1 / 10)) k) = m k / x k + √(x k) := fun k => by
    rw [e k, gridSpeed_state (r k)]
  simp only [speed] at H
  obtain ⟨k, hk⟩ := recurrence_ends (r 0) (fun k => (H k).1) (fun k => congrArg (fun W : Grid => W.1.1) (next k))
    (fun k _ => neg_injective (congrArg (fun W : Grid => W.1.2) (next k))) (fun k => (H k).2.1) hc
    (fun k hk => (H k).2.2 hk)
  exact absurd hk (not_le.2 (r k).1)

/-- **No CFL limit protects a whole run.** The start `W` is chosen before `C`. Every step has a CFL number of at most
`C` on its own input, every input has positive depths and is defined, and the last step makes the depth of cell 1
negative. -/
theorem no_cfl_limit_for_a_run : ∃ (p : Problem) (W : Grid), readProblem bytes = some p ∧
    W = ((1 / 4, -7 / 10), (1, 1 / 10)) ∧ p.PositiveGrid 1 W ∧ p.DefinedGrid 1 W ∧ p.PairGrid 1 W ∧
    ∀ C : ℝ, 0 < C → ∃ (n : ℕ) (lam : ℕ → ℝ),
      (∀ k ≤ n, 0 < lam k ∧ lam k * p.gridSpeed 1 (p.run 1 lam W k) ≤ C ∧
        0 < (p.run 1 lam W k).1.1 ∧ 0 < (p.run 1 lam W k).2.1 ∧ p.DefinedGrid 1 (p.run 1 lam W k)) ∧
      (p.run 1 lam W (n + 1)).1.1 < 0 := by
  refine ⟨p, state (1 / 4) (7 / 10), reads, ?_, positive_state _ (by norm_num), defined_state _ (by norm_num), ?_, ?_⟩
  · simp only [state, neg_div]
  · have e : √(1 / 4 : ℝ) = 1 / 2 := by
      rw [Real.sqrt_eq_iff_mul_self_eq (by norm_num) (by norm_num)]
      norm_num
    simp only [Problem.PairGrid, state, pair_iff, one_mul, Real.sqrt_one, e]
    norm_num
  intro C hC
  -- half of the allowed CFL number; the last step takes all of it
  obtain ⟨c, hc, hc2, hcC⟩ : ∃ c : ℝ, 0 < c ∧ c ≤ 1 / 2 ∧ 2 * c ≤ C :=
    ⟨min C (1 / 2) / 2, by positivity, by linarith [min_le_right C (1 / 2)], by linarith [min_le_left C (1 / 2)]⟩
  -- the step that empties cell 1
  classical
  obtain ⟨n, hn, last⟩ : ∃ n, (∀ k ≤ n, 0 < (path c k).1) ∧ (path c (n + 1)).1 ≤ 0 := by
    have ends := path_ends hc hc2
    obtain ⟨n, e⟩ : ∃ n, Nat.find ends = n + 1 := by
      refine Nat.exists_eq_succ_of_ne_zero fun h0 => ?_
      have := Nat.find_spec ends
      rw [h0, path] at this
      norm_num at this
    refine ⟨n, fun k hk => not_le.1 (Nat.find_min ends (by omega)), ?_⟩
    rw [← e]
    exact Nat.find_spec ends
  have reg := fun k (hk : k ≤ n) => path_region hc hc2 (n := k) fun j hj => hn j (hj.trans hk)
  obtain ⟨lam, hlam⟩ : ∃ lam : ℕ → ℝ, lam = fun k => if k = n then 2 * pathStep c n else pathStep c k := ⟨_, rfl⟩
  have lam_n : lam n = 2 * pathStep c n := by simp [hlam]
  have lam_lt : ∀ k < n, lam k = pathStep c k := fun k hk => by simp [hlam, hk.ne]
  have run : ∀ k ≤ n, p.run 1 lam (state (1 / 4) (7 / 10)) k = state (path c k).1 (path c k).2 := by
    intro k
    induction k with
    | zero => exact fun _ => rfl
    | succ k ih =>
      intro hk
      rw [Problem.run, ih (by omega), gridStep_state (reg k (by omega)), lam_lt k (by omega)]
      rfl
  refine ⟨n, lam, fun k hk => ?_, ?_⟩
  · obtain ⟨h1, h2⟩ := pathStep_spec hc (reg k hk)
    rw [run k hk, gridSpeed_state (reg k hk)]
    refine ⟨?_, ?_, hn k hk, one_pos, defined_state _ (hn k hk)⟩ <;>
      rcases hk.eq_or_lt with rfl | hk
    · rw [lam_n]
      linarith
    · rwa [lam_lt k hk]
    · rw [lam_n]
      linarith
    · rw [lam_lt k hk]
      linarith
  · have h := reg n le_rfl
    have h1 := (pathStep_spec hc h).1
    have last : (path c n).1 - pathStep c n * ((path c n).2 + 1 / 10) ≤ 0 := last
    rw [Problem.run, run n le_rfl, gridStep_state h, lam_n]
    change (path c n).1 - 2 * pathStep c n * ((path c n).2 + 1 / 10) < 0
    linarith [mul_pos h1 (by linarith [h.p_pos] : 0 < (path c n).2 + 1 / 10)]

#print axioms run_ends
#print axioms no_cfl_limit_for_a_run
end OneStep
