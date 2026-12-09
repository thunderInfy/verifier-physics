# Reading (b), run 1: independent re-check

Script `benchmark/imex_s2/b_recheck.py`, module `physverify/identify_recheck.py`. Run `benchmark/imex_s2/out/run_1.json` (sha256 `546a6da43a7681e9`), inputs `benchmark/imex_s2/out/INPUTS.json`. main `639899c37931`, HEAD `9ad4a54ca52d`. Wall time 0.041 s.

Scope: conditional check only: IF each literal equals the claimed algebraic number, THEN the pair has (or lacks) order p; the identification (the claimed polynomial is the unique admissible one within H_max) is NOT re-checked.

| key | scheme | p | (b) verdict | re-check | reason |
|---|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl#16 | ARS343 | 3 | UNKNOWN | NOT RECHECKED | verdict 'UNKNOWN': nothing conditional to re-check |
| CliMA/ClimaTimeSteppers.jl#21 | DBM453 | 3 | UNKNOWN | NOT RECHECKED | verdict 'UNKNOWN': nothing conditional to re-check |
| CliMA/ClimaTimeSteppers.jl#41 | SSP433 | 3 | VERIFIED | RECHECKED |  |
| CliMA/ClimaTimeSteppers.jl#53 | ARS343 | 3 | UNKNOWN | NOT RECHECKED | verdict 'UNKNOWN': nothing conditional to re-check |
| CliMA/ClimaTimeSteppers.jl#69 | DBM453 | 3 | UNKNOWN | NOT RECHECKED | verdict 'UNKNOWN': nothing conditional to re-check |
| CliMA/ClimaTimeSteppers.jl#77 | SSP433 | 3 | VERIFIED | RECHECKED |  |

Counts: RECHECKED 2, FAILED 0, NOT RECHECKED 4.

## CliMA/ClimaTimeSteppers.jl#41

- entries read: 3 literal variable(s), the certificate's assumed list
- α = 0.24169426078821: [2, -9, 3] irreducible, one root in the printed box, in the claimed interval, root index 1
- β = 0.06042356519705: [1, -18, 24] irreducible, one root in the printed box, in the claimed interval, root index 1
- η = 0.12915286960590: [-7, 48, 48] irreducible, one root in the printed box, in the claimed interval, root index 2
- field: Q(sqrt 57); literals as a + b sqrt 57: α = ['3/2', '-1/6'], β = ['3/8', '-1/24'], η = ['-1/2', '1/12']
- certificate field: generator α, 2 member(s) agree
- embedded imex_order tables equal the entries evaluated here
- 20 coloured-tree conditions of order <= 3: all exactly 0

## CliMA/ClimaTimeSteppers.jl#77

- entries read: 3 literal variable(s), the certificate's assumed list
- α = 0.24169426078821: [2, -9, 3] irreducible, one root in the printed box, in the claimed interval, root index 1
- β = 0.06042356519705: [1, -18, 24] irreducible, one root in the printed box, in the claimed interval, root index 1
- η = 0.12915286960590: [-7, 48, 48] irreducible, one root in the printed box, in the claimed interval, root index 2
- field: Q(sqrt 57); literals as a + b sqrt 57: α = ['3/2', '-1/6'], β = ['3/8', '-1/24'], η = ['-1/2', '1/12']
- certificate field: generator α, 2 member(s) agree
- embedded imex_order tables equal the entries evaluated here
- 20 coloured-tree conditions of order <= 3: all exactly 0

## Stage 1 known answer (B_PRERUN)

`0.4358665215084590` identified as 6x^3 - 18x^2 + 9x - 1, root index 2: no pair verdict, so no (b) verdict to re-check. Per-literal step of the re-check: literal step passes. A pair verdict over this cubic field would be NOT RECHECKED.

Module sha256: `physverify/identify_recheck.py` `e655481507787606`, `physverify/identify.py` `da282ea14383b6fb`.
