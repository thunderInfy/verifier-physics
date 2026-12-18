namespace NumSpec.Sectors.Local

open Rays.Local (cert)

-- Exercise the executable Boolean separately from the kernel proof in Local.lean.
#guard certify Paper.localFlux cert

-- Calibrate the computed maxima against the hand bounds in Check.lean.
example : ∀ i, candidate Paper.localFlux false i = forward i ∧
    candidate Paper.localFlux true i = reverse i := by decide +kernel

-- Scaling the anchor down halves the mixed term. The rays still witness
-- failure above the doubled radius, but both center budgets are exceeded.
private def loose : Rays.Certificate :=
  { cert with radius := 2 * cert.radius, z := (1/2, -1/2, 1/2) }

example : Rays.check Paper.localFlux loose = true := by decide +kernel
example : lower Paper.localFlux loose.radius = false := by decide +kernel
example : certify Paper.localFlux loose = false := by decide +kernel

-- A negative coefficient fails the forward sector check even at radius zero.
private def outer : Rays.Certificate := ⟨0, (-1,0,0), (-1,0,0), (0,0,0)⟩

example : Rays.check (.square .L) outer = true := by decide +kernel
example : check (.square .L) false (candidate (.square .L) false) = false := by decide +kernel
example : certify (.square .L) outer = false := by decide +kernel

-- This guard resolves on the rays but switches inside a same-sign cone.
private def unresolved : Flux :=
  .add Paper.localFlux (.scale 0 (.square (.abs (.sub .L (.scale 2 .R)))))

example : Rays.check unresolved cert = true := by decide +kernel
example : coefficients unresolved false true true true = none := by decide +kernel
example : certify unresolved cert = false := by decide +kernel

-- A different flux, with no dependence on the right state.
example : certify (.mul .L (.abs .L)) ⟨1/2, (0,1,0), (0,0,0), (0,1,0)⟩ = true := by
  decide +kernel

end NumSpec.Sectors.Local
