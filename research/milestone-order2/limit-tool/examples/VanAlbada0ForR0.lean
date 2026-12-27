import LimitCert

/-! Written by limit_tool.py: the limiter `van Albada, 0 for r ?? 0`, its exact step limit and the proof. Do not edit.

The limit is 7/8.
-/

set_option linter.all false

namespace LimitTool.VanAlbada0ForR0

open OrderTwoLimit PhysVerify.Harten PhysVerify.BurgersOrder2

/-- The limiter, as in the input. -/
def phi {α : Type*} [Field α] [LinearOrder α] (r : α) : α :=
  if r ≤ 0 then 0
  else (r + r ^ 2) / (1 + r ^ 2)

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]

/-! ### Piece 1: (0, inf) -/

def n1 : List ℤ := [0, 1, 1]
def d1 : List ℤ := [1, 0, 1]

theorem common_1 : Cert.checkPos [1] ⟨[1], 0, 0, 1, 1, 0, 0, true, [], [1]⟩ = true := by decide +kernel

theorem phi_1 {r : α} (h1 : 0 < r) : phi r = pe n1 r / pe d1 r := by
  unfold phi
  rw [if_neg (show ¬ r ≤ 0 from not_le.mpr (by linarith))]
  exact (quot_eq (k := (1 : α)) (top := [0, 1, 1]) (bottom := [1, 0, 1])
    (by norm_num) (by simp only [pe] <;> push_cast <;> ring) (by simp only [pe] <;> push_cast <;> ring)
    (by decide +kernel) (Cert.pos common_1 (r := r)
      ⟨show ((0 : ℤ) : α) ≤ ((1 : ℤ) : α) * r by push_cast <;> linarith, fun h => absurd h (by decide)⟩
      (.inl rfl) (.inl rfl)))

theorem class_1 : classCheck n1 d1 2 1 0 0 true
    ⟨[1], 0, 0, 1, 1, 0, 0, true, [], [1, 0, 1]⟩
    ⟨[1], 1, 0, 1, 1, 0, 0, true, [], [1, 1]⟩
    ⟨[1], 0, 0, 1, 1, 0, 0, true, [1], [2, -1, 1]⟩
    ⟨[1], 1, 0, 1, 1, 0, 0, true, [1], [1, -1, 2]⟩ = true := by decide +kernel

theorem loss_1 : lossCheck n1 d1 1 8 1 0 0 true
    [(true, ⟨[1], 3, 0, 1, 1, 0, 2, false, [2], [16, 8, 48, 40, 80, -32]⟩),
     (false, ⟨[1], 0, 0, 1, 1, 2, 0, true, [], [0, -1, -1, -2, 2]⟩)] = true := by decide +kernel

theorem good_1 {r : α} (h1 : 0 < r) :
    Good phi 2 (((1 : ℤ) : α) / ((8 : ℤ) : α)) r := by
  have hc := classAt_of_check class_1 (r := r) (by push_cast <;> linarith) (fun h => absurd h (by decide))
  refine ⟨_, _, phi_1 h1, hc, ?_⟩
  exact loss_of_check loss_1 (by push_cast <;> linarith) (fun h => absurd h (by decide))

theorem sup : limitCheck n1 d1 1 8 1 0 1 2 true
    ⟨[1], 0, 0, 1, 1, 0, 1, false, [1], [1, 0, 1]⟩
    ⟨[1], 1, 0, 1, 1, 0, 1, false, [1], [1, 1, 2, -2]⟩
    ⟨[1], 2, 0, 1, 1, 0, 1, false, [1], [8, 32, 48, 48, 40, 16]⟩
    ⟨[1], 4, 0, 1, 1, 0, 1, false, [1], [56, 48, 56, 0, 64]⟩ = true := by decide +kernel

theorem near : Near (phi : α → α) (((1 : ℤ) : α) / ((8 : ℤ) : α)) :=
  near_of_limit sup fun r x y => by
    push_cast at x y
    exact phi_1 (by linarith)

/-! ### The theorems -/

theorem good {r : α} (hr : 0 < r) : Good phi 2 (((1 : ℤ) : α) / ((8 : ℤ) : α)) r := by
  exact good_1 hr

theorem phi_inClass : LimiterClass (phi : α → α) 2 := by
  exact_mod_cast inClass_of_good (P := 2) (by norm_num) (by norm_num) (fun r hr => if_pos hr)
    (fun r hr => good hr)

theorem phi_condition_iff (lam : α) : StepCondition (phi : α → α) lam ↔ lam ≤ 7 / 8 := by
  have h := condition_iff (P := 2) (L := ((1 : ℤ) : α) / ((8 : ℤ) : α)) (by exact_mod_cast phi_inClass)
    (by norm_num) (fun r hr => good hr) (.inr near) lam
  rwa [show (1 - ((1 : ℤ) : α) / ((8 : ℤ) : α) : α) = 7 / 8 by norm_num] at h

theorem phi_range_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep phi efix nu u)) ↔ lam ≤ 7 / 8 :=
  range_iff phi_inClass phi_condition_iff efix lam

theorem phi_tv_iff (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep phi efix nu u) ≤ TV u) ↔ lam ≤ 7 / 8 :=
  tv_iff phi_inClass phi_condition_iff (by norm_num) efix lam

end LimitTool.VanAlbada0ForR0

#print axioms LimitTool.VanAlbada0ForR0.phi_inClass
#print axioms LimitTool.VanAlbada0ForR0.phi_condition_iff
#print axioms LimitTool.VanAlbada0ForR0.phi_range_iff
#print axioms LimitTool.VanAlbada0ForR0.phi_tv_iff
