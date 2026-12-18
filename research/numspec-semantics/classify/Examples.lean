namespace NumSpec.Classify.Examples

theorem local_positive : classify Paper.localFlux = .positive := by decide +kernel

theorem zero_unlimited : classify (.square (.sub .L .L)) = .unlimited := by decide +kernel

-- The left square has negative slope on the negative half-line.
theorem left_negative :
    classify (.scale (1/2) (.square .L)) = .negative false false false false true := by
  decide +kernel

-- The reverse interface detects the positive half-line of the right square.
theorem right_negative :
    classify (.scale (1/2) (.square .R)) = .negative true true false false true := by
  decide +kernel

-- The first pair is (-1, 1), so only the axis is a valid witness there.
theorem axis_negative :
    classify (.sub (.mul .L .R) (.square .L)) = .negative false false false false false := by
  decide +kernel

-- On the first sector the maximum chooses L. On another it switches inside the triangle.
def mixed : Flux := .scale (1/2) (.square (.max .L (.scale 2 .R)))

theorem unresolved_priority :
    Sectors.coefficients mixed false false false false = some (0, -1) ∧
    Sectors.coefficients mixed false true true true = none ∧
    classify mixed = .unsupported := by decide +kernel

#print axioms local_positive
#print axioms zero_unlimited
#print axioms left_negative
#print axioms right_negative
#print axioms axis_negative
#print axioms unresolved_priority

end NumSpec.Classify.Examples
