import Statement

/-!
# The bytes of problem.json, and the problem they give

Written by check.py from the file on disk. The byte table is the only input. The formula trees below were made by
check.py from the same text; `hll_reads` checks them against the reader in Statement.lean. What they say in readable
form is in Flux.lean.
-/

namespace OneStep
open BurgersGodunov.Spec (Bytes unpackAll)

/-- The file, 1683 bytes, in rows `(length, hexadecimal)`. -/
def hllBytes : Bytes := unpackAll [
  (48, 0x7b0a20227374617465223a205b0a20202268222c0a2020226d220a205d2c0a2022706172616d6574657273223a207b0a),
  (48, 0x20202267223a2022706f736974697665220a207d2c0a2022646f6d61696e223a207b0a20202268223a2022706f736974),
  (48, 0x697665220a207d2c0a2022666c7578223a205b0a2020226d222c0a2020226d5e322f68202b20672a685e322f32220a20),
  (48, 0x5d2c0a20226e756d65726963616c5f666c7578223a205b0a20202228282d6d696e286d696e282d28286d4c2f73717274),
  (48, 0x28684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202b2073717274),
  (48, 0x28672a28684c202b206852292f3229292c202d286d522f6852202b207371727428672a68522929292c203029292a6d4c),
  (48, 0x202b20282d6d696e286d696e28286d4c2f7371727428684c29202b206d522f7371727428685229292f28737172742868),
  (48, 0x4c29202b20737172742868522929202d207371727428672a28684c202b206852292f32292c206d4c2f684c202d207371),
  (48, 0x727428672a684c29292c203029292a6d52202d20282d6d696e286d696e282d28286d4c2f7371727428684c29202b206d),
  (48, 0x522f7371727428685229292f287371727428684c29202b20737172742868522929202b207371727428672a28684c202b),
  (48, 0x206852292f3229292c202d286d522f6852202b207371727428672a68522929292c203029292a282d6d696e286d696e28),
  (48, 0x286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b207371727428685229),
  (48, 0x29202d207371727428672a28684c202b206852292f32292c206d4c2f684c202d207371727428672a684c29292c203029),
  (48, 0x292a286852202d20684c29292f28282d6d696e286d696e282d28286d4c2f7371727428684c29202b206d522f73717274),
  (48, 0x28685229292f287371727428684c29202b20737172742868522929202b207371727428672a28684c202b206852292f32),
  (48, 0x29292c202d286d522f6852202b207371727428672a68522929292c20302929202b20282d6d696e286d696e28286d4c2f),
  (48, 0x7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202d20),
  (48, 0x7371727428672a28684c202b206852292f32292c206d4c2f684c202d207371727428672a684c29292c2030292929222c),
  (48, 0x0a20202228282d6d696e286d696e282d28286d4c2f7371727428684c29202b206d522f7371727428685229292f287371),
  (48, 0x727428684c29202b20737172742868522929202b207371727428672a28684c202b206852292f3229292c202d286d522f),
  (48, 0x6852202b207371727428672a68522929292c203029292a286d4c5e322f684c202b20672a684c5e322f3229202b20282d),
  (48, 0x6d696e286d696e28286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b20),
  (48, 0x737172742868522929202d207371727428672a28684c202b206852292f32292c206d4c2f684c202d207371727428672a),
  (48, 0x684c29292c203029292a286d525e322f6852202b20672a68525e322f3229202d20282d6d696e286d696e282d28286d4c),
  (48, 0x2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202b),
  (48, 0x207371727428672a28684c202b206852292f3229292c202d286d522f6852202b207371727428672a68522929292c2030),
  (48, 0x29292a282d6d696e286d696e28286d4c2f7371727428684c29202b206d522f7371727428685229292f28737172742868),
  (48, 0x4c29202b20737172742868522929202d207371727428672a28684c202b206852292f32292c206d4c2f684c202d207371),
  (48, 0x727428672a684c29292c203029292a286d52202d206d4c29292f28282d6d696e286d696e282d28286d4c2f7371727428),
  (48, 0x684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202b207371727428),
  (48, 0x672a28684c202b206852292f3229292c202d286d522f6852202b207371727428672a68522929292c20302929202b2028),
  (48, 0x2d6d696e286d696e28286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b),
  (48, 0x20737172742868522929202d207371727428672a28684c202b206852292f32292c206d4c2f684c202d20737172742867),
  (48, 0x2a684c29292c2030292929220a205d2c0a20227370656564223a2022616273286d2f6829202b207371727428672a6829),
  (48, 0x222c0a2022706169725f6879706f746865736573223a205b5d2c0a20226b6565705f706f736974697665223a20226822),
  (3, 0x0a7d0a)]

theorem hllBytes_size : hllBytes.length = 1683 := by decide +kernel

/-- The problem in the file. Places: `h m g` in `flux` and `speed`, `hL mL hR mR g` in `numericalFlux`. -/
def hll : Problem where
  flux := ((.var 1), (.add (.div (.pow (.var 1) 2) (.var 0)) (.div (.mul (.var 2) (.pow (.var 0) 2)) (.num 2))))
  numericalFlux := ((.div (.sub (.add (.mul (.neg (.min (.min (.neg (.add (.div (.add (.div (.var 1) (.sqrt (.var 0)))
    (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add
    (.var 0) (.var 2))) (.num 2))))) (.neg (.add (.div (.var 3) (.var 2)) (.sqrt (.mul (.var 4) (.var 2)))))) (.num
    0))) (.var 1)) (.mul (.neg (.min (.min (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt
    (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num
    2)))) (.sub (.div (.var 1) (.var 0)) (.sqrt (.mul (.var 4) (.var 0))))) (.num 0))) (.var 3))) (.mul (.mul (.neg
    (.min (.min (.neg (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add
    (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2))))) (.neg (.add
    (.div (.var 3) (.var 2)) (.sqrt (.mul (.var 4) (.var 2)))))) (.num 0))) (.neg (.min (.min (.sub (.div (.add (.div
    (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt
    (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.sub (.div (.var 1) (.var 0)) (.sqrt (.mul (.var 4)
    (.var 0))))) (.num 0)))) (.sub (.var 2) (.var 0)))) (.add (.neg (.min (.min (.neg (.add (.div (.add (.div (.var 1)
    (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul
    (.var 4) (.add (.var 0) (.var 2))) (.num 2))))) (.neg (.add (.div (.var 3) (.var 2)) (.sqrt (.mul (.var 4) (.var
    2)))))) (.num 0))) (.neg (.min (.min (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt
    (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num
    2)))) (.sub (.div (.var 1) (.var 0)) (.sqrt (.mul (.var 4) (.var 0))))) (.num 0))))), (.div (.sub (.add (.mul
    (.neg (.min (.min (.neg (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add
    (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2))))) (.neg (.add
    (.div (.var 3) (.var 2)) (.sqrt (.mul (.var 4) (.var 2)))))) (.num 0))) (.add (.div (.pow (.var 1) 2) (.var 0))
    (.div (.mul (.var 4) (.pow (.var 0) 2)) (.num 2)))) (.mul (.neg (.min (.min (.sub (.div (.add (.div (.var 1)
    (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul
    (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.sub (.div (.var 1) (.var 0)) (.sqrt (.mul (.var 4) (.var 0)))))
    (.num 0))) (.add (.div (.pow (.var 3) 2) (.var 2)) (.div (.mul (.var 4) (.pow (.var 2) 2)) (.num 2))))) (.mul
    (.mul (.neg (.min (.min (.neg (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2))))
    (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2))))) (.neg
    (.add (.div (.var 3) (.var 2)) (.sqrt (.mul (.var 4) (.var 2)))))) (.num 0))) (.neg (.min (.min (.sub (.div (.add
    (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2))))
    (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.sub (.div (.var 1) (.var 0)) (.sqrt (.mul
    (.var 4) (.var 0))))) (.num 0)))) (.sub (.var 3) (.var 1)))) (.add (.neg (.min (.min (.neg (.add (.div (.add (.div
    (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt
    (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2))))) (.neg (.add (.div (.var 3) (.var 2)) (.sqrt (.mul
    (.var 4) (.var 2)))))) (.num 0))) (.neg (.min (.min (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var
    3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var
    2))) (.num 2)))) (.sub (.div (.var 1) (.var 0)) (.sqrt (.mul (.var 4) (.var 0))))) (.num 0))))))
  speed := (.add (.abs (.div (.var 1) (.var 0))) (.sqrt (.mul (.var 2) (.var 0))))
  pairs := []
  positive := [0, 2]
  keep := false

/-- The reader takes `hll`, and nothing else, from the bytes. -/
theorem hll_reads : readProblem hllBytes = some hll := by decide +kernel

end OneStep
