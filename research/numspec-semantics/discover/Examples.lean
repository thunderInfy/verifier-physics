namespace NumSpec.Discover.Examples

open Center.Challenge (flux)

private def checkedRadius (f : Flux) : Option (ℚ × Bool) :=
  match solve f with
  | .finite d => some (d.radius, Center.certify f d)
  | _ => none

theorem local_third : checkedRadius Paper.localFlux = some (1/3, true) := by decide +kernel

theorem challenge_half : checkedRadius flux = some (1/2, true) := by decide +kernel

theorem left_zero : checkedRadius (.scale (1/2) (.square .L)) = some (0, true) := by
  decide +kernel

theorem right_zero : checkedRadius (.scale (1/2) (.square .R)) = some (0, true) := by
  decide +kernel

private def isUnlimited : Result → Bool
  | .unlimited => true
  | _ => false

theorem zero_unlimited : isUnlimited (solve (.square (.sub .L .L))) = true := by
  decide +kernel

private def isUnsupported : Result → Bool
  | .unsupported => true
  | _ => false

theorem crossing_unsupported : isUnsupported (solve Language.crossing) = true := by
  decide +kernel

private def reported : BurgersResult → Option ℚ
  | .accepted d => some d.radius
  | _ => none

theorem reported_radii :
    reported (burgers Paper.localFlux) = some (1/3) ∧
    reported (burgers flux) = some (1/2) := by decide +kernel

private def isInvalid : BurgersResult → Bool
  | .invalid => true
  | _ => false

theorem signedSquare_invalid :
    checkedRadius Language.signedSquare = some (1, true) ∧
    isInvalid (burgers Language.signedSquare) = true := by decide +kernel

-- Preserve all nine discovered coordinates while changing only the radius.
private def rejectsChange (f : Flux) : Bool :=
  match solve f with
  | .finite d => !Center.certify f { d with radius := d.radius / 2 }
  | _ => false

theorem changed_radius : rejectsChange Paper.localFlux = true := by decide +kernel

private def display (label : String) (f : Flux) : IO Unit :=
  match solve f with
  | .finite d => IO.println s!"{label} | radius={d.radius} z={d.z} l={d.l} r={d.r}"
  | _ => IO.println s!"{label} | no certificate"

#eval display "Local" Paper.localFlux
#eval display "Challenge" flux

#print axioms local_third
#print axioms challenge_half
#print axioms left_zero
#print axioms right_zero
#print axioms zero_unlimited
#print axioms crossing_unsupported
#print axioms reported_radii
#print axioms signedSquare_invalid
#print axioms changed_radius

end NumSpec.Discover.Examples
