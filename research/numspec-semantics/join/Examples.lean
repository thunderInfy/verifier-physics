namespace NumSpec.Join.Examples

open Sectors (coefficients)
open Center.Challenge (flux)

-- Both interfaces tie in magnitude at the anchor (1,-1,1).
theorem local_third : Sharp Paper.localFlux (1/3) := by
  have hf : coefficients Paper.localFlux false false true true = some (1/2, 1) := by
    decide +kernel
  have hr : coefficients Paper.localFlux true false true true = some (3/2, 2) := by
    decide +kernel
  exact positive_sharp (M := 3) (diagF := true) (diagR := true) (e := true)
    hf rfl hr rfl (by decide +kernel) (by decide +kernel) (by decide +kernel)

-- The forward diagonal and reverse axis share a unit center magnitude.
theorem challenge_half : Sharp flux (1/2) := by
  have hf : coefficients flux false true false true = some (2, 2) := by decide +kernel
  have hr : coefficients flux true true true true = some (0, 0) := by decide +kernel
  exact positive_sharp (M := 2) (diagF := true) (diagR := false) (e := true)
    hf rfl hr rfl (by decide +kernel) (by decide +kernel) (by decide +kernel)

#guard Center.certify Paper.localFlux (positive false true true true true true true true 3)
#guard Center.certify flux (positive true true false true true true true false 2)

-- Two axis vertices at center zero. The ray obstruction alone gives no lower bound.
example :
    let d := positive true false true false false false false false 2
    Rays.check (.mul .L .R) d = true ∧ Center.certify (.mul .L .R) d = false := by
  decide +kernel

-- Vanishing stationary line on the right.
theorem left_zero : Sharp (.square .L) 0 := by
  have all : Resolved (.square .L) := by
    intro rev i j first
    cases rev <;> exact ⟨_, _, rfl⟩
  have h : coefficients (.square .L) false false true true = some (-2, -2) := by
    decide +kernel
  exact zero_sharp (diag := false) all h (by decide +kernel)

-- The right argument varies, with a nonzero center on both rays.
theorem right_zero : Sharp (.square .R) 0 := by
  have all : Resolved (.square .R) := by
    intro rev i j first
    cases rev <;> exact ⟨_, _, rfl⟩
  have h : coefficients (.square .R) true true false false = some (0, -2) := by
    decide +kernel
  exact zero_sharp (diag := true) all h (by decide +kernel)

#guard Center.certify (.square .L) (zero false false true true false)
#guard Center.certify (.square .R) (zero true true false false true)
#guard !Center.certify (.square .R) (zero true true false false false)

#print axioms local_third
#print axioms challenge_half
#print axioms left_zero
#print axioms right_zero

end NumSpec.Join.Examples
