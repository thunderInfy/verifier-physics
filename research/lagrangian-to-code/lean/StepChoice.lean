/-!
# A step size for a tolerance

The midpoint oscillator `midpointProg` starts at `(q0, p0)` with step `h` and frequency `w`. The step `h` and the number
of steps `N` come from an untrusted search. `accuracy_of_choice` says what the search has to get right: some facts about
rational numbers. If they hold, every rounded run stays within `tol * ‖(q0, p0)‖` of the true solution at every time
`n h ≤ T`, in the norm `‖(q, p)‖ = √((w q)² + p²)` (`oscNorm`).

* `accuracy_of_choice`: the facts give the accuracy. It follows from `trajectory_error_le` in MidpointAccuracy.lean.
* `exists_run_and_solution`: there is a rounded run and there is a true solution, so the statement is about something.
* `tolerance_98_false`: for `h = 51/512`, `w = 1`, `T = 12`, from `(1, 0)`, the tolerance 0.98 % is false.

The statement speaks of the times `n h` only, and not of the times between them.
-/

namespace PhysVerify.LagrangianToCode.StepChoice

open PhysVerify PhysVerify.MidpointRounding PhysVerify.LagrangianToCode.MidpointAccuracy

/-- **The facts about the numbers give the accuracy.** `N` is the number of steps up to `T`. -/
theorem accuracy_of_choice {h w q0 p0 T tol : ℝ} {N : ℕ} (hhF : h ∈ F64) (hwF : w ∈ F64)
    (hc : (1 / 1024 ≤ h ∧ h ≤ 1) ∧ (1 / 4 ≤ w ∧ w ≤ 4) ∧
      (1 / 2 ^ 20 ≤ (p0 ^ 2 + w ^ 2 * q0 ^ 2) / 2 ∧ (p0 ^ 2 + w ^ 2 * q0 ^ 2) / 2 ≤ 2 ^ 20) ∧
      (N * h ≤ T ∧ T < (N + 1) * h) ∧ N ≤ 2 ^ 45 ∧ N * ((h * w) ^ 3 / 12 + 20 / 2 ^ 53) ≤ tol) :
    ∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (n : ℕ), z 0 0 = q0 → z 0 1 = p0 → z 0 2 = h → z 0 3 = w →
      n * h ≤ T → (∀ k < n, RExec midpointProg (z k) (z (k + 1)) (tr k)) →
      ∀ x v : ℝ → ℝ, IsOscillation w x v → x 0 = q0 → v 0 = p0 →
        oscNorm w (z n 0 - x (n * h)) (z n 1 - v (n * h)) ≤ tol * oscNorm w q0 p0 := by
  obtain ⟨⟨hh1, hh2⟩, hw, ⟨hH1, hH2⟩, ⟨-, hT⟩, hN, htol⟩ := hc
  intro z tr n h0 h1 h2 h3 hn hrun x v hsol hx hv
  have hh0 : 0 < h := lt_of_lt_of_le (by norm_num) hh1
  have hw0 : 0 < w := lt_of_lt_of_le (by norm_num) hw.1
  have hnN : n ≤ N := by
    have h4 : (n : ℝ) < N + 1 := lt_of_mul_lt_mul_right (hn.trans_lt hT) hh0.le
    exact Nat.lt_succ_iff.mp (by exact_mod_cast h4)
  have hE : oscEnergy (z 0) = (p0 ^ 2 + w ^ 2 * q0 ^ 2) / 2 := by rw [oscEnergy, h0, h1, h3]
  have key := trajectory_error_le z tr n (h2 ▸ hhF) (h3 ▸ hwF)
    (by rw [h2]; exact ⟨le_trans (by norm_num [zpow_neg]) hh1, hh2⟩) (by rw [h3]; exact hw)
    (by rw [hE]; exact ⟨le_trans (by norm_num [zpow_neg]) hH1, hH2⟩) hrun (hnN.trans hN) x v
    (h3 ▸ hsol) (by rw [hx, h0]) (by rw [hv, h1])
  rw [h0, h1, h2, h3, show 20 * u = 20 / 2 ^ 53 by rw [u, zpow_neg]; norm_num] at key
  refine key.trans (mul_le_mul_of_nonneg_right (le_trans ?_ htol) (oscNorm_nonneg w q0 p0))
  have h5 : (n : ℝ) ≤ N := by exact_mod_cast hnN
  gcongr

/-- `accuracy_of_choice` is about something: from every start there is a rounded run with `n` steps, and there is a true
solution. -/
theorem exists_run_and_solution (h w q0 p0 T : ℝ) (hw : w ≠ 0) :
    (∀ n : ℕ, n * h ≤ T → ∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check),
      z 0 0 = q0 ∧ z 0 1 = p0 ∧ z 0 2 = h ∧ z 0 3 = w ∧ ∀ k < n, RExec midpointProg (z k) (z (k + 1)) (tr k)) ∧
    ∃ x v : ℝ → ℝ, IsOscillation w x v ∧ x 0 = q0 ∧ v 0 = p0 := by
  refine ⟨fun n _ => ?_, oscillation_exists hw q0 p0⟩
  obtain ⟨z, tr, hz, hrun⟩ := midpoint_run_exists
    (fun i => if i = 0 then q0 else if i = 1 then p0 else if i = 2 then h else w)
  exact ⟨z, tr, by simp [hz], by simp [hz], by simp [hz], by simp [hz], fun k _ => hrun k⟩

/-- **The accuracy is false for the tolerance 0.98 %**, with `h = 51/512`, `w = 1`, `T = 12`, from `q = 1`, `p = 0`. At
step 120 every rounded run is further away than that. -/
theorem tolerance_98_false : ¬ ∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check) (n : ℕ),
    z 0 0 = 1 → z 0 1 = 0 → z 0 2 = 51 / 512 → z 0 3 = 1 →
    n * (51 / 512 : ℝ) ≤ 12 → (∀ k < n, RExec midpointProg (z k) (z (k + 1)) (tr k)) →
    ∀ x v : ℝ → ℝ, IsOscillation 1 x v → x 0 = 1 → v 0 = 0 →
      oscNorm 1 (z n 0 - x (n * (51 / 512))) (z n 1 - v (n * (51 / 512))) ≤ 98 / 10000 * oscNorm 1 1 0 := by
  intro H
  obtain ⟨hruns, x, v, hsol, hx, hv⟩ := exists_run_and_solution (51 / 512) 1 1 0 12 one_ne_zero
  obtain ⟨z, tr, h0, h1, h2, h3, hrun⟩ := hruns 120 (by norm_num)
  have hle := H z tr 120 h0 h1 h2 h3 (by norm_num) hrun x v hsol hx hv
  have hE : oscEnergy (z 0) = 1 / 2 := by rw [oscEnergy, h0, h1, h3]; norm_num
  have hone : (1 : ℝ) ∈ F64 := by simpa using intCast_mem_F64 (m := 1) (by norm_num)
  have hF : (51 / 512 : ℝ) ∈ F64 := ⟨51, -9, by norm_num, by norm_num, by norm_num [zpow_neg]⟩
  have h := (abs_le.mp (midpoint_trajectory_error z tr 120 (h2 ▸ hF) (h3 ▸ hone)
    (by rw [h2]; constructor <;> norm_num [zpow_neg]) (by rw [h3]; constructor <;> norm_num)
    (by rw [hE]; constructor <;> norm_num [zpow_neg]) hrun (by norm_num) x v
    (h3 ▸ hsol) (by rw [hx, h0]) (by rw [hv, h1]))).1
  rw [h0, h1, h2, h3, oscNorm_demo] at h
  rw [oscNorm_demo] at hle
  push_cast at h hle
  have ht : (0 : ℝ) ≤ 51 / 512 * 1 := by norm_num
  have hlo : (51 / 512 * 1 : ℝ) ^ 3 / 12 - (51 / 512 * 1) ^ 5 / 80 ≤ phaseLag (51 / 512) 1 := (phaseLag_bounds ht).1
  have hhi : phaseLag (51 / 512) 1 ≤ (51 / 512 * 1 : ℝ) ^ 3 / 12 := (phaseLag_bounds ht).2.2
  norm_num at hlo hhi
  obtain ⟨y, hy⟩ : ∃ y, y = 120 * phaseLag (51 / 512) 1 / 2 := ⟨_, rfl⟩
  rw [← hy] at h
  have y1 : 493 / 10 ^ 5 ≤ y := by rw [hy]; linarith
  have y2 : y ≤ 495 / 10 ^ 5 := by rw [hy]; linarith
  have h4 := Real.sin_gt_sub_cube (x := y) (by linarith) (by linarith)
  have h5 : y ^ 3 ≤ (495 / 10 ^ 5) ^ 3 := by gcongr
  have h6 := le_abs_self (Real.sin y)
  have h7 := u_le
  linarith

end PhysVerify.LagrangianToCode.StepChoice
