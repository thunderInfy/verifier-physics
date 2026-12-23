import SpecToBound

/-! # Controls: small files with known answers -/

namespace SpecToBound.Controls
open BurgersGodunov.Spec SpecToBound


private def file (top pde scheme : String) : Bytes :=
  ["{", top, "\"pde\": {", pde, "}, \"scheme\": {", scheme, "}}"].flatMap ascii

private def answer (pde flux : String) : Result :=
  run none (["{\"pde\": {\"flux\": \"", pde, "\"}, \"scheme\": {\"numerical_flux\": \"", flux, "\"}}"].flatMap ascii)

private def b := "u^2/2"
private def upwind := "max(uL, 0)^2/2 + min(uR, 0)^2/2"

example : answer b upwind = .certified 1 := by decide +kernel
-- a changed flux: another radius, no agreement with the PDE, or a radius of 0
example : answer b "(uL^2 + uR^2)/4 - max(abs(uL), abs(uR))*(uR - uL)/2" = .certified (1/3) := by decide +kernel
example : answer b "max(uL, 0)^2/2 + min(uR, 0)^2/3" = .inconsistent := by decide +kernel
example : answer b "(uL^2 + uR^2)/4" = .certified 0 := by decide +kernel
-- a changed PDE flux
example : ["u^2", "u^2/3", "u", "u^3/3", "u^2/2 + 1"].all (fun p => answer p upwind = .pdeNotBurgers) = true := by
  decide +kernel
-- an extra `update` key, in the scheme and at the top
example : run none (file "" "\"flux\": \"u^2/2\"" "\"numerical_flux\": \"uL^2/2\", \"update\": \"u0\"") =
    .outside (.extraKey (ascii "update")) := by decide +kernel
example : run none (file "\"update\": \"u0\", " "\"flux\": \"u^2/2\"" "\"numerical_flux\": \"uL^2/2\"") =
    .outside (.extraKey (ascii "update")) := by decide +kernel
example : run none (file "" "\"flux\": \"u^2/2\"" "\"update\": \"u0\"") =
    .outside (.extraKey (ascii "update")) := by decide +kernel
-- a square root that is not of a square
example : answer b "uL^2/2 + sqrt(uL)" = .outside .bareSqrt := by decide +kernel
example : answer b "uL^2/2 + sqrt(uL*uR)" = .outside .bareSqrt := by decide +kernel
-- refused by name
example : answer b "uL^2/(2*lam)" = .outside (.unknownName (ascii "lam")) := by decide +kernel
example : answer b "uL^2/(uR - uL)" = .outside .divisionByFormula := by decide +kernel
example : answer b "uL^2/0" = .outside .divisionByZero := by decide +kernel
example : answer b "1.01*uL^2/2" = .outside .decimal := by decide +kernel
example : answer b "uL^2/2.5" = .outside .decimal := by decide +kernel
example : answer b "minmod(uL, uR)^2/2" = .outside (.unknownFunction (ascii "minmod")) := by decide +kernel
example : answer b "uL^2/2 +" = .notReadable .syntax := by decide +kernel
example : answer b "uL^2^2" = .notReadable .syntax := by decide +kernel
example : answer b "uL/2^2" = .notReadable .syntax := by decide +kernel
example : run none (ascii "{") = .notReadable .json := by decide +kernel
example : run none (file "" "\"flux\": \"u^2/2\"" "") = .notReadable (.field (ascii "numerical_flux")) := by decide +kernel
-- `max a b` and `min a b` are read as the same trees as the formulas with `sqrt` and `abs` written out
example : ["a", "a^2/2", "max(a, 0)^2/2"].all (fun p => ["b", "b^2/2", "min(b, 0)^2/2"].all fun q =>
    let read (l : List String) := (formula ["a", "b"] (l.flatMap ascii)).toOption
    (read ["max(", p, ", ", q, ")"]).isSome &&
    read ["max(", p, ", ", q, ")"] == read ["(", p, " + ", q, " + sqrt((", p, " - ", q, ")^2))/2"] &&
    read ["min(", p, ", ", q, ")"] == read ["(", p, " + ", q, " - abs(", p, " - ", q, "))/2"]) = true := by
  decide +kernel
-- the maximum of two squares with the same scale, wherever the scale is written
example : ["max(max(uL, 0)^2/2, min(uR, 0)^2/2)", "max(max(uL, 0)^2, min(uR, 0)^2)/2",
    "max(1/2*max(uL, 0)^2, min(uR, 0)^2*(1/2))", "max(min(uR, 0)^2/2, max(uL, 0)^2/2)",
    "max(3*max(uL, 0)^2/2, 3*min(uR, 0)^2/2)/3"].all (fun f => answer b f = .certified 1) = true := by decide +kernel
example : answer b "min(max(uL, 0)^2/2, min(uR, 0)^2/2)" = .inconsistent := by decide +kernel
-- a negative scale: the maximum becomes a minimum
example : answer b "max(-max(uL, 0)^2/2, -min(uR, 0)^2/2)" = .inconsistent := by decide +kernel
example : answer b "-max(-max(uL, 0)^2/2, -min(uR, 0)^2/2)" = .inconsistent := by decide +kernel
example : answer b "-min(-max(uL, 0)^2/2, -min(uR, 0)^2/2)" = .certified 1 := by decide +kernel
-- unequal scales, a sign on one side only, or a third square: not rewritten
example : ["max(max(uL, 0)^2/2, min(uR, 0)^2/3)", "max(max(uL, 0)^2/2, -min(uR, 0)^2/2)",
    "max(max(uL, 0)^2, min(uR, 0)^2/2)", "max(max(max(uL, 0)^2/2, min(uR, 0)^2/2), uL^2/2)"].all
    (fun f => answer b f = .unsupported) = true := by decide +kernel
-- a division by zero is not dropped with the scale
example : ["max(uL^2/0, uR^2/0)", "max((1/0)*uL^2, (1/0)*uR^2)"].all
    (fun f => answer b f = .outside .divisionByZero) = true := by decide +kernel
-- the wider parser: a leading minus takes the whole product, and `-` associates to the left
example : (formula ["x"] (ascii "-x^2 - x - 1")).toOption =
    some (.sub (.sub (negE (.pow (.var 0) 2)) (.var 0)) (.num 1)) := by decide +kernel
example : (formula ["x", "y"] (ascii "2*max(-x, y)/3")).toOption =
    some (.divNum (.mul (.num 2) (maxE (negE (.var 0)) (.var 1))) 3) := by decide +kernel

end SpecToBound.Controls
