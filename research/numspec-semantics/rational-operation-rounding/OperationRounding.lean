namespace NumSpec.Edge

open Paper

/-- For nonzero t the two integer logarithms locate the binade to within one. -/
private def binaryExponent (t : ℚ) : ℤ :=
  let e := (t.num.natAbs.log2 : ℤ) - (t.den.log2 : ℤ)
  if |t| < (2 : ℚ) ^ e then e - 1 else e

private def nearestEvenInt (t : ℚ) : ℤ :=
  let n := t.floor
  let r := t - n
  if r < 1/2 ∨ (r = 1/2 ∧ n % 2 = 0) then n else n + 1

/-- Binary rounding with p significant bits, ties to even and unbounded exponents. -/
def RN (p : ℕ) (t : ℚ) : ℚ :=
  if t = 0 then 0 else
    let spacing := (2 : ℚ) ^ (binaryExponent t + 1 - (p : ℤ))
    nearestEvenInt (t / spacing) * spacing

def evalRounded (p : ℕ) (a b : ℚ) : Flux → ℚ
  | .lit r => RN p r
  | .L => a
  | .R => b
  | .add x y => RN p (evalRounded p a b x + evalRounded p a b y)
  | .sub x y => RN p (evalRounded p a b x - evalRounded p a b y)
  | .mul x y => RN p (evalRounded p a b x * evalRounded p a b y)
  | .square x =>
    let z := evalRounded p a b x
    RN p (z * z)
  | .scale r x => RN p (RN p r * evalRounded p a b x)
  | .abs x => |evalRounded p a b x|
  | .max x y => max (evalRounded p a b x) (evalRounded p a b y)

def HRounded (p : ℕ) (f : Flux) (lam : ℚ) (u : Triple ℚ) : ℚ :=
  let (a, b, c) := u
  let diff := RN p (evalRounded p b c f - evalRounded p a b f)
  RN p (b - RN p (lam * diff))

def checkRounded (p : ℕ) (s : Claim) (w : Witness) : Bool :=
  decide (0 < w.lam ∧ inBox w.lam s.bound w.u ∧ inBox w.lam s.bound w.v ∧
    ordered w.u w.v ∧ HRounded p s.flux w.lam w.v < HRounded p s.flux w.lam w.u)

def operationClaim : Claim := ⟨localFlux, 1/4⟩

def operationDelta (p : ℕ) : ℚ := 1 / 2 ^ (p + 2)

def operationWitness (p : ℕ) : Witness :=
  let x := fun k : ℚ => -1/4 + k * operationDelta p
  ⟨1/4, (1, x 4, 1), (1, x 5, 1)⟩

theorem operation_inputs {p : ℕ} (hp : p = 11 ∨ p = 24 ∨ p = 53 ∨ p = 113) :
    let w := operationWitness p
    RN p w.lam = w.lam ∧ Prod.map (RN p) (Prod.map (RN p) (RN p)) w.u = w.u ∧
    Prod.map (RN p) (Prod.map (RN p) (RN p)) w.v = w.v ∧
    0 < w.lam ∧ inBox w.lam operationClaim.bound w.u ∧
    inBox w.lam operationClaim.bound w.v ∧ ordered w.u w.v := by
  rcases hp with rfl | rfl | rfl | rfl <;> decide +kernel

theorem operation_exact {p : ℕ} (hp : p = 11 ∨ p = 24 ∨ p = 53 ∨ p = 113) :
    let w := operationWitness p
    let d := operationDelta p
    let h := H localFlux w.lam
    h w.u = 1/16 + 3*d ∧ h w.v = 1/16 + 15*d/4 ∧
    RN p (h w.u) < RN p (h w.v) ∧ check operationClaim w = false := by
  rcases hp with rfl | rfl | rfl | rfl <;> decide +kernel

theorem operation_jump {p : ℕ} (hp : p = 11 ∨ p = 24 ∨ p = 53 ∨ p = 113) :
    let w := operationWitness p
    RN p (1 - w.u.2.1) = 5/4 ∧ RN p (1 - w.v.2.1) = 5/4 - 8 * operationDelta p := by
  rcases hp with rfl | rfl | rfl | rfl <;> decide +kernel

theorem operation_rounded {p : ℕ} (hp : p = 11 ∨ p = 24 ∨ p = 53 ∨ p = 113) :
    let w := operationWitness p
    let d := operationDelta p
    let h := HRounded p localFlux w.lam
    h w.u = 1/16 + 4*d ∧ h w.v = 1/16 + 3*d ∧ checkRounded p operationClaim w = true := by
  rcases hp with rfl | rfl | rfl | rfl <;> decide +kernel

theorem operation_false_refutation {p : ℕ} (hp : p = 11 ∨ p = 24 ∨ p = 53 ∨ p = 113) :
    checkRounded p operationClaim (operationWitness p) = true ∧
    check operationClaim (operationWitness p) = false ∧ operationClaim.holds :=
  ⟨(operation_rounded hp).2.2, (operation_exact hp).2.2.2,
    (local_holds_iff (1/4)).mpr (by decide +kernel)⟩

end NumSpec.Edge
