namespace NumSpec.Edge

/-- On the finer grid the two separating boundaries are an even and an odd integer. -/
private theorem proposalIndex_two_drops {a b : ℚ} {p q : ℕ} (lt : p < q)
    (hp : proposalIndex p b < proposalIndex p a)
    (hq : proposalIndex q b < proposalIndex q a) :
    1 < 2^(q+2) * (a - b) := by
  obtain ⟨j, lo, hi⟩ := (proposalIndex_lt_iff_boundary p a b).mp hp
  obtain ⟨k, lower, upper⟩ := (proposalIndex_lt_iff_boundary q a b).mp hq
  let d := q - (p + 1)
  let m : ℤ := 2^d * (2*j + 1)
  have scale (x : ℚ) : 2^(d+1) * (2^(p+2) * x) = 2^(q+2) * x := by
    rw [← mul_assoc, ← pow_add, show d + 1 + (p + 2) = q + 2 by omega]
  have even : 2^(d+1) * (2*(j : ℚ) + 1) = 2*(m : ℚ) := by
    dsimp [m]
    push_cast
    rw [pow_succ]
    ring
  have left := mul_lt_mul_of_pos_left lo (show (0 : ℚ) < 2^(d+1) by positivity)
  have right := mul_le_mul_of_nonneg_left hi (show (0 : ℚ) ≤ 2^(d+1) by positivity)
  rw [scale, even] at left right
  rw [mul_sub]
  rcases le_or_gt m k with h | h
  · have order : (m : ℚ) ≤ k := by exact_mod_cast h
    linarith only [left, upper, order]
  · have order : (k : ℚ) + 1 ≤ m := by exact_mod_cast Int.add_one_le_iff.mpr h
    linarith only [lower, right, order]

/-- A short interval can separate indices at at most one precision through N. -/
theorem proposalIndex_lt_unique {a b : ℚ} {N p q : ℕ}
    (gap : 2^(N+2) * (a - b) < 1) (hp : p ≤ N) (hq : q ≤ N)
    (dropP : proposalIndex p b < proposalIndex p a)
    (dropQ : proposalIndex q b < proposalIndex q a) : p = q := by
  have order : b < a := lt_of_not_ge fun le => dropP.not_ge (proposalIndex_mono p le)
  have small (r : ℕ) (hr : r ≤ N) : 2^(r+2) * (a - b) < 1 :=
    lt_of_le_of_lt (mul_le_mul_of_nonneg_right
      (pow_le_pow_right₀ (by decide) (Nat.add_le_add_right hr 2)) (sub_nonneg.mpr order.le)) gap
  rcases lt_trichotomy p q with lt | eq | gt
  · exact False.elim ((small q hq).not_ge (proposalIndex_two_drops lt dropP dropQ).le)
  · exact eq
  · exact False.elim ((small p hp).not_ge (proposalIndex_two_drops gt dropQ dropP).le)

theorem checkOutput_unique {s : Claim} {w : Witness} {N p q : ℕ}
    (gap : 2^(N+2) * (H s.flux w.lam w.u - H s.flux w.lam w.v) < 1)
    (hp : p ≤ N) (hq : q ≤ N)
    (hitP : checkOutput p s w = true) (hitQ : checkOutput q s w = true) : p = q := by
  rw [checkOutput_iff_boundary, ← proposalIndex_lt_iff_boundary] at hitP hitQ
  exact proposalIndex_lt_unique gap hp hq hitP.2 hitQ.2

/-- Covering each precision from 1 through N requires at least N list positions. -/
theorem checkOutput_cover_length (s : Claim) (ws : List Witness) (N : ℕ)
    (gap : ∀ w ∈ ws, check s w = true →
      2^(N+2) * (H s.flux w.lam w.u - H s.flux w.lam w.v) < 1)
    (cover : ∀ p : ℕ, 1 ≤ p → p ≤ N → ∃ w ∈ ws, checkOutput p s w = true) :
    N ≤ ws.length := by
  have position (p : Fin N) : ∃ i : Fin ws.length, checkOutput (p.val + 1) s (ws.get i) = true := by
    obtain ⟨w, mem, hit⟩ := cover (p.val + 1) (by omega) p.isLt
    obtain ⟨i, rfl⟩ := List.mem_iff_get.mp mem
    exact ⟨i, hit⟩
  obtain ⟨f, hit⟩ := Classical.axiomOfChoice position
  have inj : Function.Injective f := by
    intro p q eq
    have hp := hit p
    rw [eq] at hp
    have small := gap _ (ws.get_mem (f q)) (checkOutput_implies_check hp)
    exact Fin.ext (Nat.succ.inj (checkOutput_unique small p.isLt q.isLt hp (hit q)))
  simpa only [Fintype.card_fin] using Fintype.card_le_of_injective f inj

end NumSpec.Edge
