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
example : answer b "uL^2/2 - delta*(uR - uL)" = .outside (.unknownName (ascii "delta")) := by decide +kernel
example : answer b "uL^2/2 - theta*(uR - uL)/2" = .outside (.unknownName (ascii "theta")) := by decide +kernel
example : answer b "uL^2/2/delta" = .outside (.unknownName (ascii "delta")) := by decide +kernel
example : answer b "uL^2/(uL - uR)" = .outside .divisionByFormula := by decide +kernel
example : answer b "minmod(uL, uR)^2/2" = .outside (.unknownFunction (ascii "minmod")) := by decide +kernel
example : answer b "uL^2/2 +" = .notReadable .syntax := by decide +kernel
example : answer b "uL^2^2" = .notReadable .syntax := by decide +kernel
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

/-! ## Decimals and constant divisors -/

private def tree (s : String) : Option Expr := (formula ["x", "y"] (ascii s)).toOption
private def refusal (s : String) : Option Reason := match formula ["x", "y"] (ascii s) with
  | .ok _ => none
  | .error e => some e

-- the digits after the point count
example : (tree "0.05", tree "0.5", tree ".5", tree "2.", tree "12.340") =
    (some (decE 5 2), some (decE 5 1), some (decE 5 1), some (decE 2 0), some (decE 12340 3)) := by decide +kernel
example : (["0.05", "0.5", ".5", "2.", "12.340"].map fun s => (tree s).bind constant) =
    [some (1/20), some (1/2), some (1/2), some 2, some (617/50)] := by decide +kernel
-- a decimal is no name and no call, and it has no second point and no space inside
example : (refusal "sqrt.5", refusal "max.5, x)") =
    (some (.unknownName (ascii "sqrt")), some (.unknownName (ascii "max"))) := by decide +kernel
example : ["1.2.3", "0 . 5", "0. 5", "0 .5", ".", "x.", "x.5", "2.x", "..5", "2..5"].all
    (fun s => refusal s = some .syntax) = true := by decide +kernel
-- an exponent is a numeral without a point
example : ["x^0.5", "x^2.0", "x^2.", "x^.5", "x/2^0.5"].all (fun s => refusal s = some .syntax) = true := by decide +kernel
-- a number with an exponent
example : ["1e-3", "1E3", "1.5e+3", "2.e1", ".5e1", "x/1e3", "x + 1e3*y"].all
    (fun s => refusal s = some .exponentNotation) = true := by decide +kernel
example : ["1e", "1e+", "1.5e-x"].all (fun s => refusal s = some .syntax) = true := by decide +kernel
-- constant divisors: `x/d` is `x` divided by the value of `d`
example : ([("x/(2)", 2), ("x/(2*2)", 4), ("x/0.5", 1/2), ("x/.5", 1/2), ("x/2.", 2), ("x/(1-3)", -2), ("x/2^2", 4),
    ("x/(2^2)", 4), ("x/(1/3)", 1/3), ("x/(-0.75)", -3/4), ("x/2^0", 1), ("x/(1+2)^2", 9)] : List (String × ℚ)).all
    (fun p => tree p.1 = some (divE (.var 0) p.2)) = true := by decide +kernel
example : divE (.var 0) (-3/4) = negE (.divNum (.mul (.num 4) (.var 0)) 3) := by decide +kernel
-- `/` takes one factor, from left to right
example : (tree "x/2.*y", tree "x/(2)/3", tree "x/2^2*y") =
    (some (.mul (.divNum (.var 0) 2) (.var 1)), some (.divNum (.divNum (.var 0) 2) 3),
      some (.mul (.divNum (.var 0) 4) (.var 1))) := by decide +kernel
example : ["x/(1-1)", "x/0.0", "x/0.", "x/0^2", "x/(1/0)", "x/(2*0)", "0/(1-1)"].all
    (fun s => refusal s = some .divisionByZero) = true := by decide +kernel
example : ["x/(x-y)", "x/x", "x/(x-x)", "x/(0*x)", "x/(0.5*y)", "x/sqrt(4)", "x/abs(2)", "x/max(1, 2)", "x/2^33"].all
    (fun s => refusal s = some .divisionByFormula) = true := by decide +kernel

/-! ## `**`, and `max` and `min` of more than two -/

-- two adjacent `*` are one power sign, and give the tree of `^`
example : ([("x**2", "x^2"), ("x ** 2", "x^2"), ("-x**2*y", "-x^2*y"), ("(x**2 + y^2)/2**2", "(x^2 + y^2)/2^2"),
    ("max(x**2, y)**2", "max(x^2, y)^2")] : List (String × String)).all
    (fun p => (tree p.1).isSome && tree p.1 == tree p.2) = true := by decide +kernel
example : ["x* *2", "x***2", "x****2", "x**", "x**y", "x**2**3", "x^*2", "x*^2", "**2", "x**-2", "x**0.5", "x**(2)"].all
    (fun s => refusal s = some .syntax) = true := by decide +kernel
-- the fold is from the left, and the order counts
example : tree "max(x, y, 0)" = some (maxE (maxE (.var 0) (.var 1)) (.num 0)) := by decide +kernel
example : ([("min(x, y, 1)", "min(min(x, y), 1)"), ("max(x,y,1,2)", "max(max(max(x,y),1),2)"),
    ("min(x,y,1,2,3)", "min(min(min(min(x,y),1),2),3)"), ("max(x, min(y, 1, 2), -x)", "max(max(x, min(min(y, 1), 2)), -x)"),
    ("max(max(x, y, 1), y)", "max(max(max(x, y), 1), y)")] : List (String × String)).all
    (fun p => (tree p.1).isSome && tree p.1 == tree p.2) = true := by decide +kernel
example : (tree "max(x, y, 0)" == tree "max(x, max(y, 0))") = false := by decide +kernel
example : ["max()", "max(x)", "min(x)", "max(x,)", "max(,x)", "max(x,y,)", "max(x,,y)", "max(x,y,0", "max(x y, 0)",
    "abs(x,y)", "sqrt(x,y,0)"].all (fun s => refusal s = some .syntax) = true := by decide +kernel
example : (refusal "max(x, y, lam)", refusal "minmod(x, y, 0)") =
    (some (.unknownName (ascii "lam")), some (.unknownFunction (ascii "minmod"))) := by decide +kernel

/-! ## In a full file -/

example : answer b "(uL**2 + uR**2)/4 - max(abs(uL), abs(uR))*(uR - uL)/2" = .certified (1/3) := by decide +kernel
example : answer b "(uL^2 + uR^2)/4 - max(abs(uL), abs(uR), 0)*(uR - uL)/2" = .certified (1/3) := by decide +kernel
example : ["0.5*uL^2", "uL^2/(1+1)", "2*uL^2/2^2", "-uL^2/(1-3)", "uL^2/2.0"].all
    (fun f => answer b f = answer b "uL^2/2") = true := by decide +kernel
example : answer b "uL^2/2" = .certified 0 := by decide +kernel
example : answer "0.5*u^2" "0.5*max(uL, 0.)^2 + min(uR, 0)^2/(4*0.5)" = .certified 1 := by decide +kernel
example : answer b "0.25*(uL^2 + uR^2) - .5*max(abs(uL), abs(uR))*(uR - uL)" = .certified (1/3) := by decide +kernel
-- a decimal is not rounded: 0.333 is not 1/3
example : answer b "(uL^2 + uL*uR + uR^2)/6" = answer b "0.5*(1/3)*(uL^2 + uL*uR + uR^2)" := by decide +kernel
example : answer b "0.5*(1/3)*(uL^2 + uL*uR + uR^2)" ≠ .inconsistent := by decide +kernel
example : answer b "0.5*0.333*(uL^2 + uL*uR + uR^2)" = .inconsistent := by decide +kernel
example : answer b "0.05*uL^2" = .inconsistent := by decide +kernel

end SpecToBound.Controls
