import Statement
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.NormNum

/-!
# The bytes of research/next-paper/derived-cfl/fixtures/problem.json, and the statement they give

Written by check.py from Problem.lean.in and the file on disk. The byte table is the only input. Every formula tree below
was guessed by check.py from the same text; `reads` checks the guess against the reader in Statement.lean.
-/

namespace OneStep
open BurgersGodunov.Spec (Bytes unpackAll)

/-- The file, 1309 bytes, in rows `(length, hexadecimal)`. -/
def bytes : Bytes := unpackAll [
  (64, 0x7b0a20227374617465223a205b0a20202268222c0a2020226d220a205d2c0a2022706172616d6574657273223a207b0a20202267223a2022706f736974697665),
  (64, 0x220a207d2c0a2022646f6d61696e223a207b0a20202268223a2022706f736974697665220a207d2c0a2022666c7578223a205b0a2020226d222c0a2020226d5e),
  (64, 0x322f68202b20672a685e322f32220a205d2c0a20226e756d65726963616c5f666c7578223a205b0a2020226d4c202b206d696e2828286d4c2f7371727428684c),
  (64, 0x29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202d207371727428672a28684c202b206852292f3229292c2030),
  (64, 0x292a282d286d52202d206d4c29202b2028286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b2073717274286852),
  (64, 0x2929202b207371727428672a28684c202b206852292f3229292a286852202d20684c29292f28322a7371727428672a28684c202b206852292f322929202b206d),
  (64, 0x696e2828286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202b207371727428672a28),
  (64, 0x684c202b206852292f3229292c2030292a28286d52202d206d4c29202d2028286d4c2f7371727428684c29202b206d522f7371727428685229292f2873717274),
  (64, 0x28684c29202b20737172742868522929202d207371727428672a28684c202b206852292f3229292a286852202d20684c29292f28322a7371727428672a28684c),
  (64, 0x202b206852292f322929222c0a2020226d4c5e322f684c202b20672a684c5e322f32202b206d696e2828286d4c2f7371727428684c29202b206d522f73717274),
  (64, 0x28685229292f287371727428684c29202b20737172742868522929202d207371727428672a28684c202b206852292f3229292c2030292a282d286d52202d206d),
  (64, 0x4c29202b2028286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202b20737172742867),
  (64, 0x2a28684c202b206852292f3229292a286852202d20684c29292f28322a7371727428672a28684c202b206852292f3229292a28286d4c2f7371727428684c2920),
  (64, 0x2b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202d207371727428672a28684c202b206852292f322929202b206d69),
  (64, 0x6e2828286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202b207371727428672a2868),
  (64, 0x4c202b206852292f3229292c2030292a28286d52202d206d4c29202d2028286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428),
  (64, 0x684c29202b20737172742868522929202d207371727428672a28684c202b206852292f3229292a286852202d20684c29292f28322a7371727428672a28684c20),
  (64, 0x2b206852292f3229292a28286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202b2073),
  (64, 0x71727428672a28684c202b206852292f322929220a205d2c0a20227370656564223a2022616273286d2f6829202b207371727428672a6829222c0a2022706169),
  (64, 0x725f6879706f746865736573223a205b0a2020226d522f6852202d206d4c2f684c203c20322a287371727428672a684c29202b207371727428672a6852292922),
  (29, 0x0a205d2c0a20226b6565705f706f736974697665223a202268220a7d0a)]

theorem size : bytes.length = 1309 := by decide +kernel

/-- The problem in the file. Places: `h m g` in `flux` and `speed`, `hL mL hR mR g` in the other formulas. -/
def p : Problem where
  flux := ((.var 1),
    (.add (.div (.pow (.var 1) 2) (.var 0)) (.div (.mul (.var 2) (.pow (.var 0) 2)) (.num 2))))
  numericalFlux := ((.add (.add (.var 1) (.div (.mul (.min (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.num 0)) (.add (.neg (.sub (.var 3) (.var 1))) (.mul (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.sub (.var 2) (.var 0))))) (.mul (.num 2) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.div (.mul (.min (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.num 0)) (.sub (.sub (.var 3) (.var 1)) (.mul (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.sub (.var 2) (.var 0))))) (.mul (.num 2) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))),
    (.add (.add (.add (.div (.pow (.var 1) 2) (.var 0)) (.div (.mul (.var 4) (.pow (.var 0) 2)) (.num 2))) (.mul (.div (.mul (.min (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.num 0)) (.add (.neg (.sub (.var 3) (.var 1))) (.mul (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.sub (.var 2) (.var 0))))) (.mul (.num 2) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2))))) (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.mul (.div (.mul (.min (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.num 0)) (.sub (.sub (.var 3) (.var 1)) (.mul (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.sub (.var 2) (.var 0))))) (.mul (.num 2) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2))))) (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))))
  speed := (.add (.abs (.div (.var 1) (.var 0))) (.sqrt (.mul (.var 2) (.var 0))))
  pairs := [((.sub (.div (.var 3) (.var 2)) (.div (.var 1) (.var 0))), (.mul (.num 2) (.add (.sqrt (.mul (.var 4) (.var 0))) (.sqrt (.mul (.var 4) (.var 2))))))]
  positive := [0, 2]
  keep := false

/-- The reader takes `p`, and nothing else, from the bytes. -/
theorem reads : readProblem bytes = some p := by decide +kernel

/-! ## What `p` says, in ordinary notation -/

/-- The velocity `ũ` in the numerical flux. -/
noncomputable def uRoe (hL mL hR mR : ℝ) : ℝ := (mL / √hL + mR / √hR) / (√hL + √hR)

/-- The wave speed `c` in the numerical flux. -/
noncomputable def cRoe (g hL hR : ℝ) : ℝ := √(g * (hL + hR) / 2)

/-- The flux of the depth is the formula at the start of section 1 of ROE_BOUND.md. -/
theorem depth_flux (g hL mL hR mR : ℝ) : p.F g (hL, mL) (hR, mR) =
    mL + min (uRoe hL mL hR mR - cRoe g hL hR) 0 *
          (-(mR - mL) + (uRoe hL mL hR mR + cRoe g hL hR) * (hR - hL)) / (2 * cRoe g hL hR)
       + min (uRoe hL mL hR mR + cRoe g hL hR) 0 *
          ((mR - mL) - (uRoe hL mL hR mR - cRoe g hL hR) * (hR - hL)) / (2 * cRoe g hL hR) := by
  simp [Problem.F, Problem.kept, p, Formula.value, pairEnv, uRoe, cRoe]

theorem speed_eq (g h m : ℝ) : p.speedAt g (h, m) = |m / h| + √(g * h) := by
  simp [Problem.speedAt, p, Formula.value, cellEnv]

theorem positive_iff (g h m : ℝ) : p.Positive g (h, m) ↔ 0 < h ∧ 0 < g := by
  simp [Problem.Positive, p, cellEnv]

theorem pair_iff (g hL mL hR mR : ℝ) : p.Pair g (hL, mL) (hR, mR) ↔
    mR / hR - mL / hL < 2 * (√(g * hL) + √(g * hR)) := by
  simp [Problem.Pair, p, Formula.value, pairEnv]

theorem step_eq (g lam h1 m1 h2 m2 h3 m3 : ℝ) : p.step g lam (h1, m1) (h2, m2) (h3, m3) =
    h2 - lam * (p.F g (h2, m2) (h3, m3) - p.F g (h1, m1) (h2, m2)) := by
  simp [Problem.step, Problem.kept, p]

/-! ## Positive depths and gravity are enough for every formula to be defined -/

theorem defined_cell {g : ℝ} {U : State} (h : 0 < U.1) (hg : 0 < g) : p.DefinedCell g U := by
  simp only [Problem.DefinedCell, p, Formula.Defined, Formula.value, cellEnv]
  refine ⟨?_, ?_, ?_⟩ <;> norm_num <;> first | positivity | (refine ⟨?_, ?_⟩ <;> positivity)

theorem defined_pair {g : ℝ} {U V : State} (hU : 0 < U.1) (hV : 0 < V.1) (hg : 0 < g) : p.DefinedPair g U V := by
  have e1 : √U.1 ≠ 0 := by positivity
  have e2 : √V.1 ≠ 0 := by positivity
  have e3 : √U.1 + √V.1 ≠ 0 := by positivity
  have e4 : 0 ≤ g * (U.1 + V.1) / 2 := by positivity
  have e5 : 2 * √(g * (U.1 + V.1) / 2) ≠ 0 := by positivity
  have e6 : 0 ≤ g * U.1 := by positivity
  have e7 : 0 ≤ g * V.1 := by positivity
  simp only [Problem.DefinedPair, p, Formula.Defined, Formula.value, pairEnv, List.mem_singleton, forall_eq,
    Nat.cast_ofNat, true_and, and_true]
  simp only [e1, e2, e3, e4, e5, e6, e7, hU.le, hV.le, hU.ne', hV.ne', ne_eq, not_false_eq_true, OfNat.ofNat_ne_zero,
    and_self]

/-- **Admissible data are always defined**, so for this file the condition `Defined` in the two statements costs
nothing. -/
theorem defined {g : ℝ} {U1 U2 U3 : State} (h : p.Admissible g U1 U2 U3) : p.Defined g U1 U2 U3 := by
  obtain ⟨h1, h2, h3, -, -⟩ := h
  obtain ⟨h1, hg⟩ := (positive_iff g U1.1 U1.2).1 h1
  obtain ⟨h2, -⟩ := (positive_iff g U2.1 U2.2).1 h2
  obtain ⟨h3, -⟩ := (positive_iff g U3.1 U3.2).1 h3
  exact ⟨defined_cell h1 hg, defined_cell h2 hg, defined_cell h3 hg, defined_pair h1 h2 hg, defined_pair h2 h3 hg⟩

/-! ## The target -/

/-- This is a definition of a statement, not a theorem. Whether it is proved is recorded in RESULTS.md. The statement: one
step of the scheme in the file keeps the depth positive up to the CFL number 333/400. -/
def BoundStatement : Prop := p.LowerBound (333 / 400)

#print axioms reads
#print axioms depth_flux
#print axioms defined
end OneStep
