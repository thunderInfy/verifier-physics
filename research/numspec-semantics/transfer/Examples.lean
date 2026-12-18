namespace NumSpec.Transfer

open Rays (selectMax quadratic)
open Sectors (coefficients)

-- A strict choice of the first line becomes a tie after a rank-one change.
example :
    selectMax (2, 1) (0, 1) = some (2, 1) ∧
    selectMax (subLine (0, 0) (1, 3) (2, 1)) (subLine (0, 0) (1, 3) (0, 1)) =
      some (1, 3) := by decide +kernel

-- Both new generators vanish, including the arguments of abs and max.
example : quadratic (0, 0) (0, 0) Paper.localFlux = some (0, 0, 0) := by decide +kernel

-- Swapping the generators exchanges the pure coefficients and retains the mixed term.
example :
    quadratic (subLine (0, 1) (1, 0) (1, 2)) (0, 0) (.square .L) =
      some (subQuad (0, 1) (1, 0) (1, 4, 4)) ∧
    subQuad (0, 1) (1, 0) (1, 4, 4) = (4, 4, 1) := by decide +kernel

-- Axis with zero first magnitude. The right endpoint coincides with the anchor.
example :
    coefficients (.mul .L .R) false false true false = some (1, 1) ∧
    anchorP false false false = 0 ∧ qLine true false false = (1, 1) ∧
    sideQuad (.mul .L .R) false (anchorP false false false, pL false)
      (qLine true false false) = some (0, -1, -1) ∧
    sideQuad (.mul .L .R) false (anchorP false false false, pR false)
      (qLine true false false) = some (0, 0, 0) := by decide +kernel

-- Mixed signs and the reversed flux. Both endpoint q values drop to zero.
-- The diagonal slope is 1, twice the axis slope. The left ray ties throughout.
example :
    coefficients Paper.localFlux true true false true = some (1/2, 1) ∧
    qLine false true true = (-1, 0) ∧
    sideQuad Paper.localFlux true (anchorP true true true, pL true)
      (qLine false true true) = some (1/2, 0, 0) ∧
    sideQuad Paper.localFlux true (anchorP true true true, pR true)
      (qLine false true true) = some (1/2, 1, 1/4) := by decide +kernel

-- Exercise the executable difference on a negative slope and on the reversed diagonal.
#guard endpointDelta (.square .L) false false true true false == some (0, -2, -1)
#guard endpointDelta Paper.localFlux true true false true true == some (0, 1, 1/4)

end NumSpec.Transfer
