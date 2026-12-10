Of 7 planted faults that change identify.py's verdict, the re-check catches 6.

# Planted faults: identify.py's conditional check (reading (b)) against physverify/identify_recheck.py

Every case is a test in `tests/test_identify_recheck_planted.py`. Each fault is planted by monkeypatch; identify.py,
irk.py, irk_imex.py and identify_recheck.py are unchanged. For each fault we first show that
`identify.decide_imex_b` gives a different verdict or failing tree, then run `identify_recheck.recheck` (on
unpatched code) on that faulty output. "Check" is the numbered check in identify_recheck.py's docstring that fired.

## Inputs

- **real**: `CliMA/ClimaTimeSteppers.jl#41` (SSP433, p = 3), read from `benchmark/imex_s2/out/INPUTS.json`. Its (b)
  verdict is VERIFIED in Q(sqrt 57), with α, β, η all quadratic (`#77` is the same input). This is the only
  decided (b) input on record: the other run-1 keys and every stage 3 L4 row are UNKNOWN or need a cubic field,
  which the re-check does not cover.
- **derived**: the real input with A_E[4][2] = 1/5, the `refuted` fixture of tests/test_identify_recheck.py.
  No recorded (b) input is REFUTED, so the faults that need a failing tree use this one. Its correct verdict is
  REFUTED, first failing tree E[E].

## The primary's own guard

`irk_imex.imex_order` sends every VERIFIED / REFUTED through `irk_recheck.recheck` (via `irk._verdict`) and
turns a failure into UNKNOWN. That guard runs inside the primary, before identify_recheck sees anything. It stops
all three tree-residual faults below: with the guard on, the primary prints UNKNOWN ("certificate failed re-check:
residual of ...") and identify_recheck says NOT RECHECKED. To test identify_recheck on these faults anyway, we
also ran them with the guard switched off ("guard off" in the table), which models the internal check having the
same bug. Faults planted before `imex_order` (entry evaluation, field membership, identification) produce tables
that agree with their certificate, so the internal guard passes them and they need no switch.

## Faults that change the verdict

| # | fault planted | input | guard | correct | faulty primary | re-check | check that fired | caught |
|---|---|---|---|---|---|---|---|---|
| 1 | tree residuals: gamma of I[I,I] doubled (3 -> 6) in `irk_imex.coloured_trees` | real | off | VERIFIED | REFUTED, failing I[I,I] | FAILED: "recomputed VERIFIED, certificate says REFUTED" | 5 (our own trees and gamma) | yes |
| 2 | tree residuals: the first nonzero residual forced to 0 | derived | off | REFUTED, E[E] | REFUTED, failing I[E] | FAILED: "certificate names failing tree 'I[E]', first nonzero here E[E]" | 5 (failing-tree comparison) | yes |
| 3 | tree residuals: every residual forced to 0 | derived | off | REFUTED, E[E] | VERIFIED | FAILED: "recomputed REFUTED (first nonzero tree E[E]), certificate says VERIFIED" | 5 | yes |
| 4 | failing tree label: E and I swapped in `imex_order`'s reported failing tree (after its internal check) | derived | on | REFUTED, E[E] | REFUTED, failing I[I] | FAILED: "certificate names failing tree 'I[I]', first nonzero here E[E]" | 5 (failing-tree comparison) | yes |
| 5 | entry evaluation: binary "-" evaluated as "+" in `identify._ev` | real | on | VERIFIED | REFUTED, failing E[I] | FAILED: "embedded A_I[3][2] differs from the entry evaluated here" | 4 (embedded tables vs our reading); without embedded tables, 5 | yes |
| 6 | wrong conjugate: every non-generator quadratic literal (β, η) gets its conjugate's coordinates in Q(g) | real | on | VERIFIED | REFUTED, failing E[I[E]] | FAILED: "member β: coordinates ['3/4', '-1/4'] are not its value" | 3 (certificate members vs our closed-form roots) | yes |
| 7 | identification: η = 0.12915286960590 identified as that rational itself (degree 1, height 10^13) | real | on | VERIFIED | REFUTED, failing E[I[E]] | RECHECKED | none | **no** |

## Why each catch happens

- **1-4** fire at check 5. The re-check builds its own coloured trees (grafting, counts against A038055), its own
  gamma and residuals from the input, and compares the verdict and the first failing tree with the certificate.
  None of that code is shared with irk_imex, so these are direct catches.
- **5** fires at check 4: the certificate's embedded imex_order tables are the faulty evaluation, and the re-check's
  own reader of the entries (Python's ast) gives different tables. To make sure check 4 is not the only thing
  standing there, the test also strips the embedded tables: check 5 then fails it ("recomputed VERIFIED").
- **6** fires at check 3: the re-check takes each quadratic literal as (-B +- k sqrt d)/(2A), picks the sign whose
  value is in the printed box (exact), and the certificate's member coordinates do not give that value. A
  narrower variant records the TRUE member coordinates in the certificate but evaluates the tables with the
  conjugates. Check 3 then passes, check 4 fires ("embedded A_I[4][1] differs"), and with the embedded tables
  removed check 5 fires ("recomputed VERIFIED"). None of these catches is incidental: each check that fired is
  the one designed for that part, and the next check down also catches it.
- **7 is a miss, and it follows from the re-check's design.** identify_recheck's docstring says it does not
  re-check the identification. The faulty certificate claims "if η is exactly 12915286960590/10^14 then
  REFUTED", and that conditional statement is true, so every check passes. One cheap check would catch this
  case: the claimed polynomial's height (1.3 x 10^13) is far above the H_max the certificate records for degree 1
  (100). The re-check never compares the two. That catches only an out-of-bound height; a wrong polynomial within
  H_max would still need the full candidate search, which stays trusted. We report this and do not change
  identify_recheck.py here.

## Faults that do not give a wrong verdict (not counted above)

| fault | input | primary | why it is not counted |
|---|---|---|---|
| 1-3 with the internal guard on | real / derived | UNKNOWN ("certificate failed re-check") | stopped inside the primary by irk_recheck; identify_recheck: NOT RECHECKED |
| `irk.Field.sign` negated | real | VERIFIED (unchanged) | imex_order tests residuals with is_zero, not sign; the Sturm counts do use sign, but negating every sign leaves the number of sign changes, and so every count, unchanged. A one-sided sign lie would need a narrower plant; we did not find one on the decision path that changes the verdict rather than the identification (see the Sturm row) |
| `irk.p_count` + 1 (Sturm root count off by one) | real | UNKNOWN (122-124 candidates per literal) | the identification fails safe |
| field multiplication loses the m_0 term of the reduction (both factors irrational) | real | UNKNOWN ("not shown to lie in Q(g)") | identify's own membership check q(e) = 0 fails |
| the same multiplication bug inside the tree residuals only | real | VERIFIED (unchanged) | on this input the affected products do not change any residual; probed, not kept as a test |
| generator conjugate (the field built on the other root of α's polynomial) | real | UNKNOWN ("not shown to lie in Q(g)") | identify's membership enclosure check fails |
| consistent conjugation of every quadratic literal | (argument) | unchanged | the residuals are then the Galois conjugates of the true ones, zero iff the true ones are zero: no wrong verdict is possible |
| `identify._root_index` + 1 | real | VERIFIED (unchanged) | the field is built from the interval, not the index. The re-check still rejects the certificate at check 2 ("claimed root index 2, recomputed 1") |

## Scope

Seven faults on one recorded input and one input derived from it. The rows show which check stops which kind of
bug on SSP433 in Q(sqrt 57). They do not show that the re-check catches every fault on every input. Cubic and
quartic literals, composita and p > 3 are NOT RECHECKED by design, so no fault there can be caught.
