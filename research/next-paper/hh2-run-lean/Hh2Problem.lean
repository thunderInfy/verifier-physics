import Statement

/-!
# The bytes of problem.json, and the problem they give

Written by check.py from the file on disk. The byte table is the only input. The formula trees below were made by
check.py from the same text; `hh2_reads` checks them against the reader in Statement.lean. What they say in readable
form is in Hh2Flux.lean.
-/

namespace OneStep
open BurgersGodunov.Spec (Bytes unpackAll)

/-- The file, 3577 bytes, in rows `(length, hexadecimal)`. -/
def hh2Bytes : Bytes := unpackAll [
  (48, 0x7b0a20227374617465223a205b0a20202268222c0a2020226d220a205d2c0a2022706172616d6574657273223a207b0a),
  (48, 0x20202267223a2022706f736974697665220a207d2c0a2022646f6d61696e223a207b0a20202268223a2022706f736974),
  (48, 0x697665220a207d2c0a2022666c7578223a205b0a2020226d222c0a2020226d5e322f68202b20672a685e322f32220a20),
  (48, 0x5d2c0a20226e756d65726963616c5f666c7578223a205b0a202022286d4c202b206d52292f32202d2028282828286d4c),
  (48, 0x2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202d),
  (48, 0x207371727428672a28684c202b206852292f3229295e322f282d6d696e286d696e282d61627328286d4c2f7371727428),
  (48, 0x684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202d207371727428),
  (48, 0x672a28684c202b206852292f3229292c206d4c2f684c202d207371727428672a684c29202d2028286d4c2f7371727428),
  (48, 0x684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202d207371727428),
  (48, 0x672a28684c202b206852292f322929292c20286d4c2f7371727428684c29202b206d522f7371727428685229292f2873),
  (48, 0x71727428684c29202b20737172742868522929202d207371727428672a28684c202b206852292f3229202d20286d522f),
  (48, 0x6852202d207371727428672a685229292929202b20282d6d696e286d696e282d61627328286d4c2f7371727428684c29),
  (48, 0x202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202d207371727428672a28),
  (48, 0x684c202b206852292f3229292c206d4c2f684c202d207371727428672a684c29202d2028286d4c2f7371727428684c29),
  (48, 0x202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202d207371727428672a28),
  (48, 0x684c202b206852292f322929292c20286d4c2f7371727428684c29202b206d522f7371727428685229292f2873717274),
  (48, 0x28684c29202b20737172742868522929202d207371727428672a28684c202b206852292f3229202d20286d522f685220),
  (48, 0x2d207371727428672a685229292929292f32292a28282d286d52202d206d4c29202b2028286d4c2f7371727428684c29),
  (48, 0x202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202b207371727428672a28),
  (48, 0x684c202b206852292f3229292a286852202d20684c29292f28322a7371727428672a28684c202b206852292f32292929),
  (48, 0x202b20282828286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b207371),
  (48, 0x72742868522929202b207371727428672a28684c202b206852292f3229295e322f282d6d696e286d696e282d61627328),
  (48, 0x286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b207371727428685229),
  (48, 0x29202b207371727428672a28684c202b206852292f3229292c206d4c2f684c202b207371727428672a684c29202d2028),
  (48, 0x286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b207371727428685229),
  (48, 0x29202b207371727428672a28684c202b206852292f322929292c20286d4c2f7371727428684c29202b206d522f737172),
  (48, 0x7428685229292f287371727428684c29202b20737172742868522929202b207371727428672a28684c202b206852292f),
  (48, 0x3229202d20286d522f6852202b207371727428672a685229292929202b20282d6d696e286d696e282d61627328286d4c),
  (48, 0x2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202b),
  (48, 0x207371727428672a28684c202b206852292f3229292c206d4c2f684c202b207371727428672a684c29202d2028286d4c),
  (48, 0x2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202b),
  (48, 0x207371727428672a28684c202b206852292f322929292c20286d4c2f7371727428684c29202b206d522f737172742868),
  (48, 0x5229292f287371727428684c29202b20737172742868522929202b207371727428672a28684c202b206852292f322920),
  (48, 0x2d20286d522f6852202b207371727428672a685229292929292f32292a28286d52202d206d4c202d2028286d4c2f7371),
  (48, 0x727428684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202d207371),
  (48, 0x727428672a28684c202b206852292f3229292a286852202d20684c29292f28322a7371727428672a28684c202b206852),
  (48, 0x292f32292929292f32222c0a202022286d4c5e322f684c202b20672a684c5e322f32202b206d525e322f6852202b2067),
  (48, 0x2a68525e322f32292f32202d2028282828286d4c2f7371727428684c29202b206d522f7371727428685229292f287371),
  (48, 0x727428684c29202b20737172742868522929202d207371727428672a28684c202b206852292f3229295e322f282d6d69),
  (48, 0x6e286d696e282d61627328286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29),
  (48, 0x202b20737172742868522929202d207371727428672a28684c202b206852292f3229292c206d4c2f684c202d20737172),
  (48, 0x7428672a684c29202d2028286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29),
  (48, 0x202b20737172742868522929202d207371727428672a28684c202b206852292f322929292c20286d4c2f737172742868),
  (48, 0x4c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202d20737172742867),
  (48, 0x2a28684c202b206852292f3229202d20286d522f6852202d207371727428672a685229292929202b20282d6d696e286d),
  (48, 0x696e282d61627328286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b20),
  (48, 0x737172742868522929202d207371727428672a28684c202b206852292f3229292c206d4c2f684c202d20737172742867),
  (48, 0x2a684c29202d2028286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b20),
  (48, 0x737172742868522929202d207371727428672a28684c202b206852292f322929292c20286d4c2f7371727428684c2920),
  (48, 0x2b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202d207371727428672a2868),
  (48, 0x4c202b206852292f3229202d20286d522f6852202d207371727428672a685229292929292f32292a28282d286d52202d),
  (48, 0x206d4c29202b2028286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b20),
  (48, 0x737172742868522929202b207371727428672a28684c202b206852292f3229292a286852202d20684c29292f28322a73),
  (48, 0x71727428672a28684c202b206852292f322929292a28286d4c2f7371727428684c29202b206d522f7371727428685229),
  (48, 0x292f287371727428684c29202b20737172742868522929202d207371727428672a28684c202b206852292f322929202b),
  (48, 0x20282828286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b2073717274),
  (48, 0x2868522929202b207371727428672a28684c202b206852292f3229295e322f282d6d696e286d696e282d61627328286d),
  (48, 0x4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b2073717274286852292920),
  (48, 0x2b207371727428672a28684c202b206852292f3229292c206d4c2f684c202b207371727428672a684c29202d2028286d),
  (48, 0x4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b2073717274286852292920),
  (48, 0x2b207371727428672a28684c202b206852292f322929292c20286d4c2f7371727428684c29202b206d522f7371727428),
  (48, 0x685229292f287371727428684c29202b20737172742868522929202b207371727428672a28684c202b206852292f3229),
  (48, 0x202d20286d522f6852202b207371727428672a685229292929202b20282d6d696e286d696e282d61627328286d4c2f73),
  (48, 0x71727428684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202b2073),
  (48, 0x71727428672a28684c202b206852292f3229292c206d4c2f684c202b207371727428672a684c29202d2028286d4c2f73),
  (48, 0x71727428684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202b2073),
  (48, 0x71727428672a28684c202b206852292f322929292c20286d4c2f7371727428684c29202b206d522f7371727428685229),
  (48, 0x292f287371727428684c29202b20737172742868522929202b207371727428672a28684c202b206852292f3229202d20),
  (48, 0x286d522f6852202b207371727428672a685229292929292f32292a28286d52202d206d4c202d2028286d4c2f73717274),
  (48, 0x28684c29202b206d522f7371727428685229292f287371727428684c29202b20737172742868522929202d2073717274),
  (48, 0x28672a28684c202b206852292f3229292a286852202d20684c29292f28322a7371727428672a28684c202b206852292f),
  (48, 0x322929292a28286d4c2f7371727428684c29202b206d522f7371727428685229292f287371727428684c29202b207371),
  (48, 0x72742868522929202b207371727428672a28684c202b206852292f322929292f32220a205d2c0a20227370656564223a),
  (48, 0x2022616273286d2f6829202b207371727428672a6829222c0a2022706169725f6879706f746865736573223a205b5d2c),
  (25, 0x0a20226b6565705f706f736974697665223a202268220a7d0a)]

theorem hh2Bytes_size : hh2Bytes.length = 3577 := by decide +kernel

/-- The problem in the file. Places: `h m g` in `flux` and `speed`, `hL mL hR mR g` in `numericalFlux`. -/
def hh2 : Problem where
  flux := ((.var 1), (.add (.div (.pow (.var 1) 2) (.var 0)) (.div (.mul (.var 2) (.pow (.var 0) 2)) (.num 2))))
  numericalFlux := ((.sub (.div (.add (.var 1) (.var 3)) (.num 2)) (.div (.add (.mul (.div (.add (.div (.pow (.sub
    (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var
    2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) 2) (.neg (.min (.min (.neg (.abs (.sub
    (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var
    2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.sub (.sub (.div (.var 1) (.var 0))
    (.sqrt (.mul (.var 4) (.var 0)))) (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var
    2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num
    2)))))) (.sub (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt
    (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.sub (.div (.var
    3) (.var 2)) (.sqrt (.mul (.var 4) (.var 2)))))))) (.neg (.min (.min (.neg (.abs (.sub (.div (.add (.div (.var 1)
    (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul
    (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.sub (.sub (.div (.var 1) (.var 0)) (.sqrt (.mul (.var 4) (.var
    0)))) (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0))
    (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.sub (.sub (.div (.add
    (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2))))
    (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.sub (.div (.var 3) (.var 2)) (.sqrt (.mul
    (.var 4) (.var 2)))))))) (.num 2)) (.div (.add (.neg (.sub (.var 3) (.var 1))) (.mul (.add (.div (.add (.div (.var
    1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div
    (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.sub (.var 2) (.var 0)))) (.mul (.num 2) (.sqrt (.div (.mul
    (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.mul (.div (.add (.div (.pow (.add (.div (.add (.div (.var 1)
    (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul
    (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) 2) (.neg (.min (.min (.neg (.abs (.add (.div (.add (.div (.var 1)
    (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul
    (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.sub (.add (.div (.var 1) (.var 0)) (.sqrt (.mul (.var 4) (.var
    0)))) (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0))
    (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.sub (.add (.div (.add
    (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2))))
    (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.add (.div (.var 3) (.var 2)) (.sqrt (.mul
    (.var 4) (.var 2)))))))) (.neg (.min (.min (.neg (.abs (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div
    (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0)
    (.var 2))) (.num 2)))))) (.sub (.add (.div (.var 1) (.var 0)) (.sqrt (.mul (.var 4) (.var 0)))) (.add (.div (.add
    (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2))))
    (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.sub (.add (.div (.add (.div (.var 1) (.sqrt
    (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4)
    (.add (.var 0) (.var 2))) (.num 2)))) (.add (.div (.var 3) (.var 2)) (.sqrt (.mul (.var 4) (.var 2)))))))) (.num
    2)) (.div (.sub (.sub (.var 3) (.var 1)) (.mul (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3)
    (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2)))
    (.num 2)))) (.sub (.var 2) (.var 0)))) (.mul (.num 2) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num
    2))))))) (.num 2))), (.sub (.div (.add (.add (.add (.div (.pow (.var 1) 2) (.var 0)) (.div (.mul (.var 4) (.pow
    (.var 0) 2)) (.num 2))) (.div (.pow (.var 3) 2) (.var 2))) (.div (.mul (.var 4) (.pow (.var 2) 2)) (.num 2)))
    (.num 2)) (.div (.add (.mul (.mul (.div (.add (.div (.pow (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div
    (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0)
    (.var 2))) (.num 2)))) 2) (.neg (.min (.min (.neg (.abs (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div
    (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0)
    (.var 2))) (.num 2)))))) (.sub (.sub (.div (.var 1) (.var 0)) (.sqrt (.mul (.var 4) (.var 0)))) (.sub (.div (.add
    (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2))))
    (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.sub (.sub (.div (.add (.div (.var 1) (.sqrt
    (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4)
    (.add (.var 0) (.var 2))) (.num 2)))) (.sub (.div (.var 3) (.var 2)) (.sqrt (.mul (.var 4) (.var 2)))))))) (.neg
    (.min (.min (.neg (.abs (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add
    (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.sub
    (.sub (.div (.var 1) (.var 0)) (.sqrt (.mul (.var 4) (.var 0)))) (.sub (.div (.add (.div (.var 1) (.sqrt (.var
    0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add
    (.var 0) (.var 2))) (.num 2)))))) (.sub (.sub (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt
    (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num
    2)))) (.sub (.div (.var 3) (.var 2)) (.sqrt (.mul (.var 4) (.var 2)))))))) (.num 2)) (.div (.add (.neg (.sub (.var
    3) (.var 1))) (.mul (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add
    (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.sub (.var
    2) (.var 0)))) (.mul (.num 2) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.sub (.div
    (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2))))
    (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2))))) (.mul (.mul (.div (.add (.div (.pow (.add (.div
    (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2))))
    (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) 2) (.neg (.min (.min (.neg (.abs (.add (.div
    (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2))))
    (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.sub (.add (.div (.var 1) (.var 0)) (.sqrt
    (.mul (.var 4) (.var 0)))) (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2))))
    (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2))))))
    (.sub (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0))
    (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.add (.div (.var 3) (.var
    2)) (.sqrt (.mul (.var 4) (.var 2)))))))) (.neg (.min (.min (.neg (.abs (.add (.div (.add (.div (.var 1) (.sqrt
    (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4)
    (.add (.var 0) (.var 2))) (.num 2)))))) (.sub (.add (.div (.var 1) (.var 0)) (.sqrt (.mul (.var 4) (.var 0))))
    (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt
    (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))))) (.sub (.add (.div (.add (.div
    (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt
    (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2)))) (.add (.div (.var 3) (.var 2)) (.sqrt (.mul (.var 4)
    (.var 2)))))))) (.num 2)) (.div (.sub (.sub (.var 3) (.var 1)) (.mul (.sub (.div (.add (.div (.var 1) (.sqrt (.var
    0))) (.div (.var 3) (.sqrt (.var 2)))) (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add
    (.var 0) (.var 2))) (.num 2)))) (.sub (.var 2) (.var 0)))) (.mul (.num 2) (.sqrt (.div (.mul (.var 4) (.add (.var
    0) (.var 2))) (.num 2)))))) (.add (.div (.add (.div (.var 1) (.sqrt (.var 0))) (.div (.var 3) (.sqrt (.var 2))))
    (.add (.sqrt (.var 0)) (.sqrt (.var 2)))) (.sqrt (.div (.mul (.var 4) (.add (.var 0) (.var 2))) (.num 2))))))
    (.num 2))))
  speed := (.add (.abs (.div (.var 1) (.var 0))) (.sqrt (.mul (.var 2) (.var 0))))
  pairs := []
  positive := [0, 2]
  keep := false

/-- The reader takes `hh2`, and nothing else, from the bytes. -/
theorem hh2_reads : readProblem hh2Bytes = some hh2 := by decide +kernel

end OneStep
