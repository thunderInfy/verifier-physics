import LimitCert

/-! Written by limit_tool.py: the limiter `jump, not attained`, its exact step limit and the proof. Do not edit.

The limit is 8/9.
-/

set_option linter.all false

namespace LimitTool.JumpNotAttained

open OrderTwoLimit PhysVerify.Harten PhysVerify.BurgersOrder2

/-- The limiter, as in the input. -/
def phi {α : Type*} [Field α] [LinearOrder α] (r : α) : α :=
  if r ≤ 0 then 0
  else if r < 1 / 2 then 3 * r ^ 2
  else 1 / 4

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]

/-! ### Piece 1: (0, 1/2) -/

def n1 : List ℤ := [0, 0, 3]
def d1 : List ℤ := [1]

theorem common_1 : Cert.checkPos [1] ⟨[1], 0, 0, 1, 2, 0, 1, false, [1], [1]⟩ = true := by decide +kernel

theorem phi_1 {r : α} (h1 : 0 < r) (h2 : r < 1 / 2) : phi r = pe n1 r / pe d1 r := by
  unfold phi
  rw [if_neg (show ¬ r ≤ 0 from not_le.mpr (by linarith)),
    if_pos h2]
  exact (div_one _).symm.trans (quot_eq (k := (1 : α)) (top := [0, 0, 3]) (bottom := [1])
    (by norm_num) (by simp only [pe] <;> push_cast <;> ring) (by simp only [pe] <;> push_cast <;> ring)
    (by decide +kernel) (Cert.pos common_1 (r := r)
      ⟨show ((0 : ℤ) : α) ≤ ((2 : ℤ) : α) * r by push_cast <;> linarith, fun _ => show ((2 : ℤ) : α) * r ≤ ((1 : ℤ) : α) by push_cast <;> linarith⟩
      (.inl rfl) (.inl rfl)))

theorem class_1 : classCheck n1 d1 2 2 0 1 false
    ⟨[1], 0, 0, 1, 2, 0, 1, false, [1], [1]⟩
    ⟨[1], 2, 0, 4, 2, 0, 1, false, [1], [3]⟩
    ⟨[1], 0, 0, 1, 2, 0, 1, false, [1], [2, 0, -3]⟩
    ⟨[1], 1, 0, 2, 2, 0, 1, false, [1], [2, -3]⟩ = true := by decide +kernel

theorem loss_1 : lossCheck n1 d1 1 9 2 0 1 false
    [(true, ⟨[1], 3, 1, 8, 2, 0, 1, false, [1], [24, 111, 162]⟩)] = true := by decide +kernel

theorem good_1 {r : α} (h1 : 0 < r) (h2 : r < 1 / 2) :
    Good phi 2 (((1 : ℤ) : α) / ((9 : ℤ) : α)) r := by
  have hc := classAt_of_check class_1 (r := r) (by push_cast <;> linarith) (fun _ => by push_cast <;> linarith)
  refine ⟨_, _, phi_1 h1 h2, hc, ?_⟩
  exact loss_of_check loss_1 (by push_cast <;> linarith) (fun _ => by push_cast <;> linarith)

/-! ### Piece 2: [1/2, inf) -/

def n2 : List ℤ := [1]
def d2 : List ℤ := [4]

theorem common_2 : Cert.checkPos [1] ⟨[1], 0, 0, 1, 2, 1, 0, true, [], [1]⟩ = true := by decide +kernel

theorem phi_2 {r : α} (h1 : 1 / 2 ≤ r) : phi r = pe n2 r / pe d2 r := by
  unfold phi
  rw [if_neg (show ¬ r ≤ 0 from not_le.mpr (by linarith)),
    if_neg (show ¬ r < 1 / 2 from not_lt.mpr (by linarith))]
  exact (div_one _).symm.trans (quot_eq (k := (4 : α)) (top := [1]) (bottom := [4])
    (by norm_num) (by simp only [pe] <;> push_cast <;> ring) (by simp only [pe] <;> push_cast <;> ring)
    (by decide +kernel) (Cert.pos common_2 (r := r)
      ⟨show ((1 : ℤ) : α) ≤ ((2 : ℤ) : α) * r by push_cast <;> linarith, fun h => absurd h (by decide)⟩
      (.inl rfl) (.inl rfl)))

theorem class_2 : classCheck n2 d2 2 2 1 0 true
    ⟨[1], 0, 0, 1, 2, 1, 0, true, [], [4]⟩
    ⟨[1], 0, 0, 1, 2, 1, 0, true, [], [1]⟩
    ⟨[1], 0, 0, 1, 2, 1, 0, true, [], [7]⟩
    ⟨[1], 0, 0, 1, 2, 1, 0, true, [], [-1, 8]⟩ = true := by decide +kernel

theorem loss_2 : lossCheck n2 d2 1 9 2 1 0 true
    [(false, ⟨[1], 1, 0, 1, 2, 1, 0, true, [], [1, 4]⟩)] = true := by decide +kernel

theorem good_2 {r : α} (h1 : 1 / 2 ≤ r) :
    Good phi 2 (((1 : ℤ) : α) / ((9 : ℤ) : α)) r := by
  have hc := classAt_of_check class_2 (r := r) (by push_cast <;> linarith) (fun h => absurd h (by decide))
  refine ⟨_, _, phi_2 h1, hc, ?_⟩
  exact loss_of_check loss_2 (by push_cast <;> linarith) (fun h => absurd h (by decide))

theorem sup : limitCheck n1 d1 1 9 4 1 2 1 false
    ⟨[1], 0, 0, 1, 4, 1, 2, false, [2], [1]⟩
    ⟨[1], 0, 0, 1, 4, 1, 2, false, [2], [0, 0, 1, 6]⟩
    ⟨[1], 0, 0, 1, 4, 1, 2, false, [2], [0, 0, 0, 24, 72, 48]⟩
    ⟨[1], 0, 1, 2, 4, 1, 2, false, [2], [0, 0, 0, 24, 33, -66]⟩ = true := by decide +kernel

theorem near : Near (phi : α → α) (((1 : ℤ) : α) / ((9 : ℤ) : α)) :=
  near_of_limit sup fun r x y => by
    push_cast at x y
    exact phi_1 (by linarith) (by linarith)

/-! ### The theorems -/

theorem good {r : α} (hr : 0 < r) : Good phi 2 (((1 : ℤ) : α) / ((9 : ℤ) : α)) r := by
  rcases lt_or_ge r (1 / 2) with g | g
  · exact good_1 hr g
  have h := g
  exact good_2 h

theorem phi_inClass : LimiterClass (phi : α → α) 2 := by
  exact_mod_cast inClass_of_good (P := 2) (by norm_num) (by norm_num) (fun r hr => if_pos hr)
    (fun r hr => good hr)

theorem phi_condition_iff (lam : α) : StepCondition (phi : α → α) lam ↔ lam ≤ 8 / 9 := by
  have h := condition_iff (P := 2) (L := ((1 : ℤ) : α) / ((9 : ℤ) : α)) (by exact_mod_cast phi_inClass)
    (by norm_num) (fun r hr => good hr) (.inr near) lam
  rwa [show (1 - ((1 : ℤ) : α) / ((9 : ℤ) : α) : α) = 8 / 9 by norm_num] at h

theorem phi_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep phi efix nu u)) ↔ lam ≤ 8 / 9 :=
  range_iff phi_inClass phi_condition_iff efix lam

theorem phi_tv_kept (efix : Bool) {lam : α} (hl : lam ≤ 7 / 8) :
    ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep phi efix nu u) ≤ TV u := by
  exact tv_kept phi_inClass phi_condition_iff (by norm_num) efix hl

theorem phi_tv_fails (efix : Bool) {lam : α} (hl : 8 / 9 < lam) :
    ∃ (nu : α) (u : ZMod 6 → α), 0 < nu ∧ (∀ j, nu * |u j| ≤ lam) ∧ ¬ TV (classStep phi efix nu u) ≤ TV u :=
  tv_fails phi_inClass phi_condition_iff efix hl

end LimitTool.JumpNotAttained

#print axioms LimitTool.JumpNotAttained.phi_inClass
#print axioms LimitTool.JumpNotAttained.phi_condition_iff
#print axioms LimitTool.JumpNotAttained.phi_range_iff
#print axioms LimitTool.JumpNotAttained.phi_tv_kept
#print axioms LimitTool.JumpNotAttained.phi_tv_fails
