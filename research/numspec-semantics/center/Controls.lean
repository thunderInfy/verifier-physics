namespace NumSpec.Center.Controls

open Challenge (flux cert)

def localCert : Rays.Certificate :=
  ⟨1/3, (1,-1,1), (2/5,-9/10,2/5), (2/5,-7/10,2/5)⟩

theorem localAccepted : certify Paper.localFlux localCert = true := by decide +kernel

-- The same negative slope is harmless on the singleton and fatal at positive radius.
def outer : Rays.Certificate := ⟨0, (-1,0,0), (-1,0,0), (0,0,0)⟩
def positive : Rays.Certificate := ⟨1/2, (0,1,0), (0,0,0), (0,1,0)⟩

theorem zeroAccepted : certify (.square .L) outer = true := by decide +kernel

theorem wrongSign :
    Rays.check (.square .L) positive = true ∧
    lower (.square .L) positive.radius = false ∧ certify (.square .L) positive = false := by
  decide +kernel

-- Halving the anchor permits a doubled radius on the rays alone.
private def loose : Rays.Certificate := { cert with radius := 1, z := (1/2,1/2,0) }

theorem overshoot :
    Rays.check flux loose = true ∧ lower flux loose.radius = false ∧
    certify flux loose = false := by decide +kernel

-- Only the positive center at magnitude zero breaks the budget at R = 1.
private def peak : Flux :=
  let p := Challenge.pos .L
  let n := Challenge.pos (.scale (-1) .R)
  .scale (1/2) (.add (.sub (.square n) (.square (Challenge.pos (.sub n p))))
    (.square (Challenge.pos (.sub p (Challenge.pos .R)))))

theorem zeroEndpoint :
    endpoints peak false true = (1,1) ∧ endpoints peak true true = (1,0) ∧
    endpoints peak false false = (0,0) ∧ endpoints peak true false = (0,1) ∧
    lower peak (1/2) = true ∧ lower peak 1 = false ∧
    Rays.check peak { cert with radius := 1 } = true ∧
    certify peak { cert with radius := 1 } = false := by decide +kernel

-- A switch inside a cone still matters under a zero multiplier.
private def unknown : Flux :=
  .add Paper.localFlux (.scale 0 (.square (.abs (.sub .L (.scale 2 .R)))))

theorem unresolved :
    Rays.check unknown localCert = true ∧ Sectors.coefficients unknown false true true true = none ∧
    lower unknown localCert.radius = false ∧ certify unknown localCert = false := by
  decide +kernel

-- Understate the zero endpoint and the unit endpoint separately.
example : check flux true (fun _ e => if e then 2 else 0) = false := by decide +kernel
example : check flux false (fun _ e => if e then 1 else 2) = false := by decide +kernel

-- The lower check passes at a smaller radius, but the supplied rays no longer match.
example : lower flux (1/3) = true := by decide +kernel
example : certify flux { cert with radius := 1/3 } = false := by decide +kernel

#print axioms localAccepted
#print axioms zeroAccepted
#print axioms wrongSign
#print axioms overshoot
#print axioms zeroEndpoint
#print axioms unresolved

end NumSpec.Center.Controls
