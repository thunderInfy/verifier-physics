/-
What ONE particle and its two bonds can have when they share the energy. Real numbers; no program and no rounding here.

A particle has the momentum p and the bonds r, r', and p^2/2 + V(r) + V(r') <= H. For any lam > 0

    |p| + (h/2)(|D(r, s)| + |D(r', s')|) <= lam/2 + H/lam + 2 max_x [(h/2) D(x, x + T) - V(x)/lam],  |s| <= |r| + T,

because |p| <= lam/2 + p^2/(2 lam). The maximum is over ONE variable x in [0, Q]. A certificate has an upper bound for it, and
`bond_shared` needs only finitely many comparisons: D and V grow with x, so on a cell [x0, x1] the value of D at x1 and the
value of V at x0 are enough.

This file has no `import` lines: check_chain_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open Matrix

/-- Point `t` of a grid with `cells` cells on [0, Q]. -/
def node {F : Type*} [Field F] (Q : F) (cells : ℕ) (t : F) : F := Q * t / cells

/-- Every point of [0, Q] is in a cell. -/
lemma exists_cell {Q x : ℝ} {cells : ℕ} (hc : 1 ≤ cells) (h0 : 0 ≤ x) (hQ : x ≤ Q) :
    ∃ k < cells, node Q cells (k : ℝ) ≤ x ∧ x ≤ node Q cells ((k : ℝ) + 1) := by
  have key : ∀ m : ℕ, x ≤ node Q cells (m : ℝ) → 1 ≤ m →
      ∃ k < m, node Q cells (k : ℝ) ≤ x ∧ x ≤ node Q cells ((k : ℝ) + 1) := by
    intro m
    induction m with
    | zero => intro _ h; omega
    | succ m ih =>
      intro hm _
      rcases le_total (node Q cells (m : ℝ)) x with h | h
      · exact ⟨m, by omega, h, by push_cast at hm; exact hm⟩
      · rcases Nat.eq_zero_or_pos m with rfl | hp
        · exact ⟨0, by omega, by simpa [node] using h0, by simpa using hm⟩
        · obtain ⟨k, hk, r⟩ := ih h hp
          exact ⟨k, by omega, r⟩
  refine key cells ?_ hc
  have : (cells : ℝ) ≠ 0 := by exact_mod_cast (by omega : cells ≠ 0)
  unfold node
  rwa [mul_div_assoc, div_self this, mul_one]

section bonds

variable {a₁ a₂ a₃ Q T : ℝ} {cells : ℕ}

/-- The cell of |r|: its upper end bounds |r| and |s|, and V at its lower end is at most V(r). -/
lemma cell_of (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃) (hc : 1 ≤ cells) {r : ℝ} (hr : |r| ≤ Q) :
    ∃ k < cells, |r| ≤ node Q cells ((k : ℝ) + 1) ∧ famV a₁ a₂ a₃ (node Q cells (k : ℝ)) ≤ famV a₁ a₂ a₃ r := by
  have Q0 := (abs_nonneg r).trans hr
  obtain ⟨k, hk, lo, hi⟩ := exists_cell hc (abs_nonneg r) hr
  refine ⟨k, hk, hi, ?_⟩
  rw [← famV_abs a₁ a₂ a₃ r]
  exact famV_mono h₁ h₂ h₃ le_rfl le_rfl le_rfl (by unfold node; positivity) lo

/-- **One bond, its force**: finitely many comparisons bound (h/2)|D(r, s)| by V(r)/lam + W for every r and s. -/
theorem bond_shared {h lam W : ℝ} (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃) (h0 : 0 ≤ h) (hl : 0 < lam) (hc : 1 ≤ cells)
    (H : ∀ k < cells, h / 2 * famD a₁ a₂ a₃ (node Q cells ((k : ℝ) + 1)) (node Q cells ((k : ℝ) + 1) + T)
      ≤ famV a₁ a₂ a₃ (node Q cells (k : ℝ)) / lam + W)
    {r s : ℝ} (hr : |r| ≤ Q) (hs : |s| ≤ |r| + T) : h / 2 * |famD a₁ a₂ a₃ r s| ≤ famV a₁ a₂ a₃ r / lam + W := by
  obtain ⟨k, hk, up, low⟩ := cell_of h₁ h₂ h₃ hc hr
  have d := famD_le h₁ h₂ h₃ le_rfl le_rfl le_rfl up (hs.trans (by linarith : |r| + T ≤ node Q cells ((k : ℝ) + 1) + T))
  have v : famV a₁ a₂ a₃ (node Q cells (k : ℝ)) / lam ≤ famV a₁ a₂ a₃ r / lam := by gcongr
  have := mul_le_mul_of_nonneg_left d (show 0 ≤ h / 2 by linarith)
  linarith [H k hk]

/-- **One bond, its slope**: the same for K, the slope of D(r, .), with a number nu >= 0 in the place of 1/lam. -/
theorem slope_shared {nu Z : ℝ} (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃) (hn : 0 ≤ nu) (hc : 1 ≤ cells)
    (H : ∀ k < cells, famK a₁ a₂ a₃ (node Q cells ((k : ℝ) + 1)) (node Q cells ((k : ℝ) + 1) + T)
      (node Q cells ((k : ℝ) + 1) + T) ≤ nu * famV a₁ a₂ a₃ (node Q cells (k : ℝ)) + Z)
    {r s s' : ℝ} (hr : |r| ≤ Q) (hs : |s| ≤ |r| + T) (hs' : |s'| ≤ |r| + T) :
    |famK a₁ a₂ a₃ r s s'| ≤ nu * famV a₁ a₂ a₃ r + Z := by
  obtain ⟨k, hk, up, low⟩ := cell_of h₁ h₂ h₃ hc hr
  have t : |r| + T ≤ node Q cells ((k : ℝ) + 1) + T := by linarith
  have d := famK_le h₁ h₂ h₃ le_rfl le_rfl le_rfl up (hs.trans t) (hs'.trans t)
  have := mul_le_mul_of_nonneg_left low hn
  linarith [H k hk]

end bonds

/-- **One particle**: the momentum and the forces of its two bonds, from the energy that the three share. -/
theorem particle_shared {lam W H p v v' x x' : ℝ} (hl : 0 < lam) (hH : p ^ 2 / 2 + v + v' ≤ H) (hx : x ≤ v / lam + W)
    (hx' : x' ≤ v' / lam + W) : |p| + x + x' ≤ lam / 2 + H / lam + 2 * W := by
  have e : (p ^ 2 / 2 + v + v') / lam ≤ H / lam := by gcongr
  have k : |p| ≤ lam / 2 + p ^ 2 / 2 / lam := by
    rw [← sub_nonneg, show lam / 2 + p ^ 2 / 2 / lam - |p| = (|p| - lam) ^ 2 / (2 * lam) by
      field_simp; rw [← sq_abs p]; ring]
    positivity
  rw [add_div, add_div] at e
  linarith

/-- A particle and its two bonds have at most the whole energy: the two bonds are different terms of the sum. -/
lemma chainH_particle {a₁ a₂ a₃ : ℝ} (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃) {n : ℕ} (q p : Fin n → ℝ) (i : Fin n) :
    p i ^ 2 / 2 + famV a₁ a₂ a₃ ((chainB n *ᵥ q) i.castSucc) + famV a₁ a₂ a₃ ((chainB n *ᵥ q) i.succ)
      ≤ chainH a₁ a₂ a₃ (chainB n) q p := by
  have k1 : p i ^ 2 / 2 ≤ ∑ i, p i ^ 2 / 2 :=
    Finset.single_le_sum (f := fun i => p i ^ 2 / 2) (fun _ _ => by positivity) (Finset.mem_univ i)
  have k2 := Finset.add_le_sum (f := fun b => famV a₁ a₂ a₃ ((chainB n *ᵥ q) b)) (s := Finset.univ)
    (fun b _ => famV_nonneg h₁ h₂ h₃ _) (Finset.mem_univ i.castSucc) (Finset.mem_univ i.succ)
    (Fin.castSucc_lt_succ (i := i)).ne
  unfold chainH
  linarith

end PhysVerify.LagrangianToCode.StepBound
