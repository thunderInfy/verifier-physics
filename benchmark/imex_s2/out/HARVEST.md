# IMEX stage 2, (d) part 1: coefficient harvest

Written by `benchmark/imex_s2/harvest.py --write`; `--check` re-extracts it from the clones. Expression strings from the shipped source at the record commit; no verdict computed, nothing evaluated. Classes: R exact integer/ratio expressions, D any decimal literal, S closed-form square roots, X unresolved.

## Sources read

| repository | record commit | tree sha256 (R1, checked) | file | sha256 |
|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl | 70702b2133e965d9c78f4d082e8b16a039b4efe1 | fd7470d8450e677fc8b1096f6ae1fbb6da34c639e9577416362e8ccc1119c582 | src/solvers/imex_tableaus.jl | ee9833343fb8129bc9d93c318e78379cbd51dadf6d07c22b13c537965806c9ad |
| mberto79/XCALibre.jl | e22f1a32f6fcf8812041c7fd0b5d740a855e6c45 | 2302d0d70aac120a042f57926f92133afaecd9e85b94a112b12bfad34c6403dd | src/Discretise/Discretise_0_types.jl | 15a6a68ce463817e7b4674736fa7cae4be34752438e02bc48f9b75a1ac98456e |
| mberto79/XCALibre.jl | e22f1a32f6fcf8812041c7fd0b5d740a855e6c45 | 2302d0d70aac120a042f57926f92133afaecd9e85b94a112b12bfad34c6403dd | src/Discretise/Discretise_1_schemes.jl | 9685f260d7f9d006f4282538b9a34adca12ef7080e916c9a7d13fedf90fd9b57 |

## Counts

In-scope keys (not LIMIT, not OUT): 59; harvested 56, UNRESOLVED 3. Excluded: LIMIT 4, OUT 11.

Harvested keys by class: R 20, D 6, S 30, X 0.
Distinct source tables (pairs): 30, harvested by class: R 10, D 3, S 15, X 0.
Entries written in the source (defaults not counted again), by class: R 1107, D 53, S 64, X 0; of the non-D entries, 208 use Julia `/` (Float64 division at run time).

| repository | keys | R | D | S | X | UNRESOLVED |
|---|---|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl | 58 | 20 | 6 | 30 | 0 | 2 |
| mberto79/XCALibre.jl | 1 | 0 | 0 | 0 | 0 | 1 |

## Per key

| key | scheme | status | class | A_E | b_E | A_I | b_I | source lines |
|---|---|---|---|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl#10 | ARS111 | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:193-195 |
| CliMA/ClimaTimeSteppers.jl#11 | ARS121 | HARVESTED | R | R | R | R | R (default) | src/solvers/imex_tableaus.jl:205-211 |
| CliMA/ClimaTimeSteppers.jl#12 | ARS122 | HARVESTED | R | R | R | R | R | src/solvers/imex_tableaus.jl:220-227 |
| CliMA/ClimaTimeSteppers.jl#13 | ARS222 | HARVESTED | S | S | S (default) | S | S (default) | src/solvers/imex_tableaus.jl:286-301 |
| CliMA/ClimaTimeSteppers.jl#14 | ARS232 | HARVESTED | S | S | S | S | S (default) | src/solvers/imex_tableaus.jl:261-277 |
| CliMA/ClimaTimeSteppers.jl#15 | ARS233 | HARVESTED | S | S | R | S | R | src/solvers/imex_tableaus.jl:236-252 |
| CliMA/ClimaTimeSteppers.jl#16 | ARS343 | HARVESTED | D | D | D | D | D (default) | src/solvers/imex_tableaus.jl:310-339 |
| CliMA/ClimaTimeSteppers.jl#17 | ARS443 | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:348-369 |
| CliMA/ClimaTimeSteppers.jl#18 | ARK2GKC | UNRESOLVED | - | - | - | - | - | src/solvers/imex_tableaus.jl:880-895 |
| CliMA/ClimaTimeSteppers.jl#21 | DBM453 | HARVESTED | D | D | D | D | D (default) | src/solvers/imex_tableaus.jl:806-835 |
| CliMA/ClimaTimeSteppers.jl#22 | HOMMEM1 | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:844-867 |
| CliMA/ClimaTimeSteppers.jl#23 | IMKG232a | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:416-418 |
| CliMA/ClimaTimeSteppers.jl#24 | IMKG232b | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:427-429 |
| CliMA/ClimaTimeSteppers.jl#25 | IMKG242a | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:438-444 |
| CliMA/ClimaTimeSteppers.jl#26 | IMKG242b | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:453-459 |
| CliMA/ClimaTimeSteppers.jl#27 | IMKG243a | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:468-474 |
| CliMA/ClimaTimeSteppers.jl#28 | IMKG252a | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:484-490 |
| CliMA/ClimaTimeSteppers.jl#29 | IMKG252b | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:499-505 |
| CliMA/ClimaTimeSteppers.jl#30 | IMKG253a | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:514-520 |
| CliMA/ClimaTimeSteppers.jl#31 | IMKG253b | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:530-536 |
| CliMA/ClimaTimeSteppers.jl#32 | IMKG254a | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:546-552 |
| CliMA/ClimaTimeSteppers.jl#33 | IMKG254b | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:561-567 |
| CliMA/ClimaTimeSteppers.jl#34 | IMKG254c | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:576-582 |
| CliMA/ClimaTimeSteppers.jl#35 | IMKG342a | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:591-598 |
| CliMA/ClimaTimeSteppers.jl#36 | IMKG343a | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:616-623 |
| CliMA/ClimaTimeSteppers.jl#37 | SSP222 | HARVESTED | S | R | R | S | R | src/solvers/imex_tableaus.jl:671-685 |
| CliMA/ClimaTimeSteppers.jl#38 | SSP322 | HARVESTED | R | R | R | R | R | src/solvers/imex_tableaus.jl:694-709 |
| CliMA/ClimaTimeSteppers.jl#39 | SSP332 | HARVESTED | S | R | R | S | R | src/solvers/imex_tableaus.jl:718-734 |
| CliMA/ClimaTimeSteppers.jl#41 | SSP433 | HARVESTED | D | R | R | D | R | src/solvers/imex_tableaus.jl:773-793 |
| CliMA/ClimaTimeSteppers.jl#47 | ARS111 | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:193-195 |
| CliMA/ClimaTimeSteppers.jl#48 | ARS121 | HARVESTED | R | R | R | R | R (default) | src/solvers/imex_tableaus.jl:205-211 |
| CliMA/ClimaTimeSteppers.jl#49 | ARS122 | HARVESTED | R | R | R | R | R | src/solvers/imex_tableaus.jl:220-227 |
| CliMA/ClimaTimeSteppers.jl#50 | ARS233 | HARVESTED | S | S | R | S | R | src/solvers/imex_tableaus.jl:236-252 |
| CliMA/ClimaTimeSteppers.jl#51 | ARS232 | HARVESTED | S | S | S | S | S (default) | src/solvers/imex_tableaus.jl:261-277 |
| CliMA/ClimaTimeSteppers.jl#52 | ARS222 | HARVESTED | S | S | S (default) | S | S (default) | src/solvers/imex_tableaus.jl:286-301 |
| CliMA/ClimaTimeSteppers.jl#53 | ARS343 | HARVESTED | D | D | D | D | D (default) | src/solvers/imex_tableaus.jl:310-339 |
| CliMA/ClimaTimeSteppers.jl#54 | ARS443 | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:348-369 |
| CliMA/ClimaTimeSteppers.jl#55 | IMKG232a | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:416-418 |
| CliMA/ClimaTimeSteppers.jl#56 | IMKG232b | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:427-429 |
| CliMA/ClimaTimeSteppers.jl#57 | IMKG242a | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:438-444 |
| CliMA/ClimaTimeSteppers.jl#58 | IMKG242b | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:453-459 |
| CliMA/ClimaTimeSteppers.jl#59 | IMKG243a | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:468-474 |
| CliMA/ClimaTimeSteppers.jl#60 | IMKG252a | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:484-490 |
| CliMA/ClimaTimeSteppers.jl#61 | IMKG252b | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:499-505 |
| CliMA/ClimaTimeSteppers.jl#62 | IMKG253a | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:514-520 |
| CliMA/ClimaTimeSteppers.jl#63 | IMKG253b | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:530-536 |
| CliMA/ClimaTimeSteppers.jl#64 | IMKG254a | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:546-552 |
| CliMA/ClimaTimeSteppers.jl#65 | IMKG254b | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:561-567 |
| CliMA/ClimaTimeSteppers.jl#66 | IMKG254c | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:576-582 |
| CliMA/ClimaTimeSteppers.jl#67 | IMKG342a | HARVESTED | S | R | R (default) | S | R (default) | src/solvers/imex_tableaus.jl:591-598 |
| CliMA/ClimaTimeSteppers.jl#68 | IMKG343a | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:616-623 |
| CliMA/ClimaTimeSteppers.jl#69 | DBM453 | HARVESTED | D | D | D | D | D (default) | src/solvers/imex_tableaus.jl:806-835 |
| CliMA/ClimaTimeSteppers.jl#70 | HOMMEM1 | HARVESTED | R | R | R (default) | R | R (default) | src/solvers/imex_tableaus.jl:844-867 |
| CliMA/ClimaTimeSteppers.jl#73 | ARK2GKC | UNRESOLVED | - | - | - | - | - | src/solvers/imex_tableaus.jl:880-895 |
| CliMA/ClimaTimeSteppers.jl#74 | SSP222 | HARVESTED | S | R | R | S | R | src/solvers/imex_tableaus.jl:671-685 |
| CliMA/ClimaTimeSteppers.jl#75 | SSP322 | HARVESTED | R | R | R | R | R | src/solvers/imex_tableaus.jl:694-709 |
| CliMA/ClimaTimeSteppers.jl#76 | SSP332 | HARVESTED | S | R | R | S | R | src/solvers/imex_tableaus.jl:718-734 |
| CliMA/ClimaTimeSteppers.jl#77 | SSP433 | HARVESTED | D | R | R | D | R | src/solvers/imex_tableaus.jl:773-793 |
| mberto79/XCALibre.jl#0 | Euler | UNRESOLVED | - | - | - | - | - | src/Discretise/Discretise_0_types.jl:92; src/Discretise/Discretise_1_schemes.jl:27; src/Discretise/Discretise_1_schemes.jl:33; src/Discretise/Discretise_1_schemes.jl:43 |

## UNRESOLVED

- ARK2GKC (CliMA/ClimaTimeSteppers.jl#18, CliMA/ClimaTimeSteppers.jl#73): the table depends on `paper_version` (binding `a32` at line 881): two candidate tables, both harvested; we do not pick one.
  - candidate `paper_version = false`: class S (A_E S, b_E S, A_I S, b_I S); bindings `a32 = 1 / 2`
  - candidate `paper_version = true`: class S (A_E S, b_E S, A_I S, b_I S); bindings `a32 = 1 / 2 + √2 / 3`
- Euler (mberto79/XCALibre.jl#0): no coefficient table in the source: `Euler` is an empty marker type (struct Euler <: AbstractScheme) and its time term is assembled directly as rho*V/dt on the diagonal and rho_prev*prev*V/dt in the source vector (scheme_source! methods dispatched on Time{Euler}); there is no Butcher array, weight vector or abscissa to harvest, so no table and no class.
  - src/Discretise/Discretise_0_types.jl:92: `struct Euler <: AbstractScheme end`
  - src/Discretise/Discretise_1_schemes.jl:27: `term::Operator{F,P,I,<:Time{Euler}},`
  - src/Discretise/Discretise_1_schemes.jl:33: `term::Operator{F,P,I,<:Time{Euler}}, cells, cID, cIndex, prev, runtime, rho_prev) where {F,P<:ScalarField,I} = begin`
  - src/Discretise/Discretise_1_schemes.jl:43: `term::Operator{F,P,I,<:Time{Euler}}, cells, cID, cIndex, prev, runtime, rho_prev) where {F,P<:VectorField,I} = begin # Special case for U_eqn (rho)`

## Representation case against the predictions entry

The predictions entry (benchmark/prereg/20261209T141930Z-prereg-imex-s2-predictions.md, column 'entry type expected') is read as a letter: 'exact rational' -> R, 'decimal' -> D, 'irrational' -> S (a closed form; the entry treats an irrational table evaluated and printed as decimals as case D). Differences are reported here, not fixed in either file.

| key | scheme | predicted entry type | predicted | harvested | compare |
|---|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl#10 | ARS111 | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#11 | ARS121 | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#12 | ARS122 | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#13 | ARS222 | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#14 | ARS232 | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#15 | ARS233 | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#16 | ARS343 | irrational | S | D | differ |
| CliMA/ClimaTimeSteppers.jl#17 | ARS443 | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#18 | ARK2GKC | irrational | S | UNRESOLVED (candidates S, S) | n/a (UNRESOLVED) |
| CliMA/ClimaTimeSteppers.jl#21 | DBM453 | decimal | D | D | agree |
| CliMA/ClimaTimeSteppers.jl#22 | HOMMEM1 | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#23 | IMKG232a | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#24 | IMKG232b | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#25 | IMKG242a | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#26 | IMKG242b | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#27 | IMKG243a | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#28 | IMKG252a | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#29 | IMKG252b | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#30 | IMKG253a | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#31 | IMKG253b | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#32 | IMKG254a | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#33 | IMKG254b | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#34 | IMKG254c | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#35 | IMKG342a | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#36 | IMKG343a | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#37 | SSP222 | irrational in A_I only | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#38 | SSP322 | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#39 | SSP332 | exact rational | R | S | differ |
| CliMA/ClimaTimeSteppers.jl#41 | SSP433 | decimal | D | D | agree |
| CliMA/ClimaTimeSteppers.jl#47 | ARS111 | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#48 | ARS121 | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#49 | ARS122 | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#50 | ARS233 | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#51 | ARS232 | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#52 | ARS222 | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#53 | ARS343 | irrational | S | D | differ |
| CliMA/ClimaTimeSteppers.jl#54 | ARS443 | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#55 | IMKG232a | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#56 | IMKG232b | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#57 | IMKG242a | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#58 | IMKG242b | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#59 | IMKG243a | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#60 | IMKG252a | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#61 | IMKG252b | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#62 | IMKG253a | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#63 | IMKG253b | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#64 | IMKG254a | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#65 | IMKG254b | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#66 | IMKG254c | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#67 | IMKG342a | irrational | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#68 | IMKG343a | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#69 | DBM453 | decimal | D | D | agree |
| CliMA/ClimaTimeSteppers.jl#70 | HOMMEM1 | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#73 | ARK2GKC | irrational | S | UNRESOLVED (candidates S, S) | n/a (UNRESOLVED) |
| CliMA/ClimaTimeSteppers.jl#74 | SSP222 | irrational in A_I only | S | S | agree |
| CliMA/ClimaTimeSteppers.jl#75 | SSP322 | exact rational | R | R | agree |
| CliMA/ClimaTimeSteppers.jl#76 | SSP332 | exact rational | R | S | differ |
| CliMA/ClimaTimeSteppers.jl#77 | SSP433 | decimal | D | D | agree |
| mberto79/XCALibre.jl#0 | Euler | exact rational | R | UNRESOLVED (no table) | n/a (UNRESOLVED) |

agree 52, differ 4, n/a (UNRESOLVED) 3.

## Source notes (possible different table from the one the claim names)

- ARK2GKC (src/solvers/imex_tableaus.jl:881): a32 depends on the keyword paper_version (default false, line 878): the default table uses a32 = 1 / 2, the paper's uses 1 / 2 + √2 / 3; the docstring says the default is 'more stable but less accurate'.
- IMKG243a (src/solvers/imex_tableaus.jl:475): a comment after the method says the paper uses √3/6 for alpha_hat[3]; the source uses -√3 / 6.
- IMKG253a (src/solvers/imex_tableaus.jl:521): a comment says the paper uses the decimal 0.08931639747704086 for alpha_hat[3]; the source uses a closed form in √3.
- IMKG253b (src/solvers/imex_tableaus.jl:537): a comment says the paper uses the decimal 1.2440169358562922 for alpha_hat[3]; the source uses a closed form in √3.
- IMKG342a (src/solvers/imex_tableaus.jl:599): a comment says the paper's IMKG342a and the HOMME version 'completely disagree' and that the HOMME version is the one shipped (the paper's table is quoted in a comment, lines 602-607): the shipped table is not the paper's Table 4 entry.

## Tables

Each entry is the source expression; where local bindings were substituted, the resolved text follows after '=>'. Class letter in brackets.

### ARK2GKC [candidate paper_version = false]

- binding line 881: `a32 = paper_version ? 1 / 2 + √2 / 3 : 1 / 2`
- A_E [S] (lines 883-887):
  - `0` [R] | `0` [R] | `0` [R]
  - `(2-√2)` [S] | `0` [R] | `0` [R]
  - `(1-a32)` [R] | `a32` [R] | `0` [R]
- b_E [S] (lines 888-888):
  - `√2 / 4` [S] | `√2 / 4` [S] | `1 - √2 / 2` [S]
- A_I [S] (lines 889-893):
  - `0` [R] | `0` [R] | `0` [R]
  - `(1-√2 / 2)` [S] | `(1-√2 / 2)` [S] | `0` [R]
  - `√2/4` [S] | `√2/4` [S] | `(1-√2 / 2)` [S]
- b_I [S] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `√2/4` [S] | `√2/4` [S] | `(1-√2 / 2)` [S]

### ARK2GKC [candidate paper_version = true]

- binding line 881: `a32 = paper_version ? 1 / 2 + √2 / 3 : 1 / 2`
- A_E [S] (lines 883-887):
  - `0` [R] | `0` [R] | `0` [R]
  - `(2-√2)` [S] | `0` [R] | `0` [R]
  - `(1-a32)` => `(1-(1 / 2 + √2 / 3))` [S] | `a32` => `(1 / 2 + √2 / 3)` [S] | `0` [R]
- b_E [S] (lines 888-888):
  - `√2 / 4` [S] | `√2 / 4` [S] | `1 - √2 / 2` [S]
- A_I [S] (lines 889-893):
  - `0` [R] | `0` [R] | `0` [R]
  - `(1-√2 / 2)` [S] | `(1-√2 / 2)` [S] | `0` [R]
  - `√2/4` [S] | `√2/4` [S] | `(1-√2 / 2)` [S]
- b_I [S] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `√2/4` [S] | `√2/4` [S] | `(1-√2 / 2)` [S]

### ARS111

- A_E [R] (lines 194-194):
  - `0` [R] | `0` [R]
  - `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `1` [R] | `0` [R]
- A_I [R] (lines 194-194):
  - `0` [R] | `0` [R]
  - `0` [R] | `1` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `1` [R]

### ARS121

- A_E [R] (lines 207-207):
  - `0` [R] | `0` [R]
  - `1` [R] | `0` [R]
- b_E [R] (lines 208-208):
  - `0` [R] | `1` [R]
- A_I [R] (lines 209-209):
  - `0` [R] | `0` [R]
  - `0` [R] | `1` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `1` [R]

### ARS122

- A_E [R] (lines 222-222):
  - `0` [R] | `0` [R]
  - `1/2` [R] | `0` [R]
- b_E [R] (lines 223-223):
  - `0` [R] | `1` [R]
- A_I [R] (lines 224-224):
  - `0` [R] | `0` [R]
  - `0` [R] | `1/2` [R]
- b_I [R] (lines 225-225):
  - `0` [R] | `1` [R]

### ARS222

- binding line 287: `γ = 1 - √2 / 2`
- binding line 288: `δ = 1 - 1 / 2γ`
- A_E [S] (lines 290-294):
  - `0` [R] | `0` [R] | `0` [R]
  - `γ` => `(1 - √2 / 2)` [S] | `0` [R] | `0` [R]
  - `δ` => `(1 - 1 / 2(1 - √2 / 2))` [S] | `(1-δ)` => `(1-(1 - 1 / 2(1 - √2 / 2)))` [S] | `0` [R]
- b_E [S] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `δ` => `(1 - 1 / 2(1 - √2 / 2))` [S] | `(1-δ)` => `(1-(1 - 1 / 2(1 - √2 / 2)))` [S] | `0` [R]
- A_I [S] (lines 295-299):
  - `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `γ` => `(1 - √2 / 2)` [S] | `0` [R]
  - `0` [R] | `(1-γ)` => `(1-(1 - √2 / 2))` [S] | `γ` => `(1 - √2 / 2)` [S]
- b_I [S] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `(1-γ)` => `(1-(1 - √2 / 2))` [S] | `γ` => `(1 - √2 / 2)` [S]

### ARS232

- binding line 262: `γ = 1 - √2 / 2`
- binding line 263: `δ = -2√2 / 3`
- A_E [S] (lines 265-269):
  - `0` [R] | `0` [R] | `0` [R]
  - `γ` => `(1 - √2 / 2)` [S] | `0` [R] | `0` [R]
  - `δ` => `(-2√2 / 3)` [S] | `(1-δ)` => `(1-(-2√2 / 3))` [S] | `0` [R]
- b_E [S] (lines 270-270):
  - `0` [R] | `1 - γ` => `1 - (1 - √2 / 2)` [S] | `γ` => `(1 - √2 / 2)` [S]
- A_I [S] (lines 271-275):
  - `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `γ` => `(1 - √2 / 2)` [S] | `0` [R]
  - `0` [R] | `(1-γ)` => `(1-(1 - √2 / 2))` [S] | `γ` => `(1 - √2 / 2)` [S]
- b_I [S] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `(1-γ)` => `(1-(1 - √2 / 2))` [S] | `γ` => `(1 - √2 / 2)` [S]

### ARS233

- binding line 237: `γ = 1 / 2 + √3 / 6`
- A_E [S] (lines 239-243):
  - `0` [R] | `0` [R] | `0` [R]
  - `γ` => `(1 / 2 + √3 / 6)` [S] | `0` [R] | `0` [R]
  - `(γ-1)` => `((1 / 2 + √3 / 6)-1)` [S] | `(2-2γ)` => `(2-2(1 / 2 + √3 / 6))` [S] | `0` [R]
- b_E [R] (lines 244-244):
  - `0` [R] | `1 / 2` [R] | `1 / 2` [R]
- A_I [S] (lines 245-249):
  - `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `γ` => `(1 / 2 + √3 / 6)` [S] | `0` [R]
  - `0` [R] | `(1-2γ)` => `(1-2(1 / 2 + √3 / 6))` [S] | `γ` => `(1 / 2 + √3 / 6)` [S]
- b_I [R] (lines 250-250):
  - `0` [R] | `1 / 2` [R] | `1 / 2` [R]

### ARS343

- binding line 311: `γ = 0.4358665215084590`
- binding line 312: `a42 = 0.5529291480359398`
- binding line 313: `a43 = a42`
- binding line 314: `b1 = -3 / 2 * γ^2 + 4 * γ - 1 / 4`
- binding line 315: `b2 = 3 / 2 * γ^2 - 5 * γ + 5 / 4`
- binding line 316: `a31 = (1 - 9 / 2 * γ + 3 / 2 * γ^2) * a42 + (11 / 4 - 21 / 2 * γ + 15 / 4 * γ^2) * a43 - 7 / 2 + 13 * γ - 9 / 2 * γ^2`
- binding line 319: `a32 = (-1 + 9 / 2 * γ - 3 / 2 * γ^2) * a42 + (-11 / 4 + 21 / 2 * γ - 15 / 4 * γ^2) * a43 + 4 - 25 / 2 * γ + 9 / 2 * γ^2`
- binding line 323: `a41 = 1 - a42 - a43`
- A_E [D] (lines 325-330):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `γ` => `(0.4358665215084590)` [D] | `0` [R] | `0` [R] | `0` [R]
  - `a31` [D] | `a32` [D] | `0` [R] | `0` [R]
  - `a41` => `(1 - (0.5529291480359398) - ((0.5529291480359398)))` [D] | `a42` => `(0.5529291480359398)` [D] | `a43` => `((0.5529291480359398))` [D] | `0` [R]
- b_E [D] (lines 331-331):
  - `0` [R] | `b1` => `(-3 / 2 * (0.4358665215084590)^2 + 4 * (0.4358665215084590) - 1 / 4)` [D] | `b2` => `(3 / 2 * (0.4358665215084590)^2 - 5 * (0.4358665215084590) + 5 / 4)` [D] | `γ` => `(0.4358665215084590)` [D]
- A_I [D] (lines 332-337):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `γ` => `(0.4358665215084590)` [D] | `0` [R] | `0` [R]
  - `0` [R] | `(1 - γ)/2` => `(1 - (0.4358665215084590))/2` [D] | `γ` => `(0.4358665215084590)` [D] | `0` [R]
  - `0` [R] | `b1` => `(-3 / 2 * (0.4358665215084590)^2 + 4 * (0.4358665215084590) - 1 / 4)` [D] | `b2` => `(3 / 2 * (0.4358665215084590)^2 - 5 * (0.4358665215084590) + 5 / 4)` [D] | `γ` => `(0.4358665215084590)` [D]
- b_I [D] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `b1` => `(-3 / 2 * (0.4358665215084590)^2 + 4 * (0.4358665215084590) - 1 / 4)` [D] | `b2` => `(3 / 2 * (0.4358665215084590)^2 - 5 * (0.4358665215084590) + 5 / 4)` [D] | `γ` => `(0.4358665215084590)` [D]

### ARS443

- A_E [R] (lines 350-358):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1/2` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `11/18` [R] | `1/18` [R] | `0` [R] | `0` [R] | `0` [R]
  - `5/6` [R] | `-5/6` [R] | `1/2` [R] | `0` [R] | `0` [R]
  - `1/4` [R] | `7/4` [R] | `3/4` [R] | `-7/4` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `1/4` [R] | `7/4` [R] | `3/4` [R] | `-7/4` [R] | `0` [R]
- A_I [R] (lines 359-367):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1/2` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1/6` [R] | `1/2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `-1/2` [R] | `1/2` [R] | `1/2` [R] | `0` [R]
  - `0` [R] | `3/2` [R] | `-3/2` [R] | `1/2` [R] | `1/2` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `3/2` [R] | `-3/2` [R] | `1/2` [R] | `1/2` [R]

### DBM453

- binding line 807: `γ = 0.32591194130117247`
- A_E [D] (lines 809-817):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0.10306208811591838` [D] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `-0.94124866143519894` [D] | `1.6626399742527356` [D] | `0` [R] | `0` [R] | `0` [R]
  - `-1.3670975201437765` [D] | `1.3815852911016873` [D] | `1.2673234025619065` [D] | `0` [R] | `0` [R]
  - `-0.81287582068772448` [D] | `0.81223739060505738` [D] | `0.90644429603699305` [D] | `0.094194134045674111` [D] | `0` [R]
- b_E [D] (lines 818-824):
  - `0.87795339639076675` [D] | `-0.72692641526151547` [D] | `0.7520413715737272` [D] | `-0.22898029400415088` [D] | `γ` => `(0.32591194130117247)` [D]
- A_I [D] (lines 825-833):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `-0.2228498531852541` [D] | `γ` => `(0.32591194130117247)` [D] | `0` [R] | `0` [R] | `0` [R]
  - `-0.46801347074080545` [D] | `0.86349284225716961` [D] | `γ` => `(0.32591194130117247)` [D] | `0` [R] | `0` [R]
  - `-0.46509906651927421` [D] | `0.81063103116959553` [D] | `0.61036726756832357` [D] | `γ` => `(0.32591194130117247)` [D] | `0` [R]
  - `0.87795339639076675` [D] | `-0.72692641526151547` [D] | `0.7520413715737272` [D] | `-0.22898029400415088` [D] | `γ` => `(0.32591194130117247)` [D]
- b_I [D] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0.87795339639076675` [D] | `-0.72692641526151547` [D] | `0.7520413715737272` [D] | `-0.22898029400415088` [D] | `γ` => `(0.32591194130117247)` [D]

### HOMMEM1

- A_E [R] (lines 846-855):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1/5` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1/5` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `1/3` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1/2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- A_I [R] (lines 856-865):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1/5` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `1/5` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1/3` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1/2` [R] | `0` [R]
  - `5/18` [R] | `5/18` [R] | `0` [R] | `0` [R] | `0` [R] | `8/18` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `5/18` [R] | `5/18` [R] | `0` [R] | `0` [R] | `0` [R] | `8/18` [R]

### IMKG232a

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 2` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `0` [R] | `0` [R] | `1` [R] | `0` [R]
- A_I [S] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 - √2 / 2` [S] | `0` [R] | `0` [R]
  - `0` [R] | `-1 / 2 + √2 / 2` [S] | `1 - √2 / 2` [S] | `0` [R]
  - `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `0` [R] | `1` [R] | `0` [R]

### IMKG232b

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 2` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `0` [R] | `0` [R] | `1` [R] | `0` [R]
- A_I [S] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 + √2 / 2` [S] | `0` [R] | `0` [R]
  - `0` [R] | `-1 / 2 - √2 / 2` [S] | `1 + √2 / 2` [S] | `0` [R]
  - `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `0` [R] | `1` [R] | `0` [R]

### IMKG242a

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 3` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `1 / 2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- A_I [S] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `1 - √2 / 2` [S] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `-1 / 2 + √2 / 2` [S] | `1 - √2 / 2` [S] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]

### IMKG242b

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 3` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `1 / 2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- A_I [S] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `1 + √2 / 2` [S] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `-1 / 2 - √2 / 2` [S] | `1 + √2 / 2` [S] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]

### IMKG243a

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 3` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `1 / 2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- A_I [S] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 2 + √3 / 6` [S] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 6` [R] | `1 / 2 + √3 / 6` [S] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `-√3 / 6` [S] | `1 / 2 + √3 / 6` [S] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]

### IMKG252a

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 6` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `3 / 8` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1 / 2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- A_I [S] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1 - √2 / 2` [S] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `-1 / 2 + √2 / 2` [S] | `1 - √2 / 2` [S] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]

### IMKG252b

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 6` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `3 / 8` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1 / 2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- A_I [S] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1 + √2 / 2` [S] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `-1 / 2 - √2 / 2` [S] | `1 + √2 / 2` [S] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]

### IMKG253a

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 6` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `3 / 8` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1 / 2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- A_I [S] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `1 / 2 - √3 / 6` [S] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `√3 / 4 * (1 - √3 / 3) * ((1 + √3 / 3)^2 - 2)` [S] | `1 / 2 - √3 / 6` [S] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `√3 / 6` [S] | `1 / 2 - √3 / 6` [S] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]

### IMKG253b

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 6` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `3 / 8` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1 / 2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- A_I [S] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `1 / 2 + √3 / 6` [S] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `√3 / 4 * (1 + √3 / 3) * ((1 - √3 / 3)^2 - 2)` [S] | `1 / 2 + √3 / 6` [S] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `-√3 / 6` [S] | `1 / 2 + √3 / 6` [S] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]

### IMKG254a

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 6` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `3 / 8` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1 / 2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- A_I [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `-1 / 2` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `-3 / 10` [R] | `1` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `5 / 6` [R] | `1` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `-3 / 2` [R] | `2` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]

### IMKG254b

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 6` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `3 / 8` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1 / 2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- A_I [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `-1 / 2` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `-1 / 20` [R] | `1` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `5 / 4` [R] | `1` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `-1 / 2` [R] | `1` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]

### IMKG254c

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 6` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `3 / 8` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1 / 2` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- A_I [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 6` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 20` [R] | `1 / 6` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `5 / 36` [R] | `1 / 6` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `1 / 3` [R] | `1 / 6` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `1` [R] | `0` [R]

### IMKG342a

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `2 / 3` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 3` [R] | `0` [R] | `1 / 3` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `3 / 4` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `1 / 4` [R] | `0` [R] | `0` [R] | `3 / 4` [R] | `0` [R]
- A_I [S] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1 / 6 - √3 / 6` [S] | `1 / 2 + √3 / 6` [S] | `0` [R] | `0` [R]
  - `1 / 3` [R] | `0` [R] | `-1 / 6 - √3 / 6` [S] | `1 / 2 + √3 / 6` [S] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `3 / 4` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `1 / 4` [R] | `0` [R] | `0` [R] | `3 / 4` [R] | `0` [R]

### IMKG343a

- A_E [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `2 / 3` [R] | `0` [R] | `0` [R] | `0` [R]
  - `1 / 3` [R] | `0` [R] | `1 / 3` [R] | `0` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `3 / 4` [R] | `0` [R]
- b_E [R] (default b_exp = a_exp[end, :] (constructor line 66): the last row of the matrix above):
  - `1 / 4` [R] | `0` [R] | `0` [R] | `3 / 4` [R] | `0` [R]
- A_I [R] (IMKGTableau(alpha, alpha_hat, delta_hat[, beta]) expanded by the builder rule (module docstring)):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `-1 / 3` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `-1 / 3` [R] | `1` [R] | `0` [R] | `0` [R]
  - `1 / 3` [R] | `0` [R] | `-2 / 3` [R] | `1` [R] | `0` [R]
  - `1 / 4` [R] | `0` [R] | `0` [R] | `3 / 4` [R] | `0` [R]
- b_I [R] (default b_imp = a_imp[end, :] (constructor line 69): the last row of the matrix above):
  - `1 / 4` [R] | `0` [R] | `0` [R] | `3 / 4` [R] | `0` [R]

### SSP222

- binding line 672: `γ = 1 - √2 / 2`
- A_E [R] (lines 674-677):
  - `0` [R] | `0` [R]
  - `1` [R] | `0` [R]
- b_E [R] (lines 678-678):
  - `1 / 2` [R] | `1 / 2` [R]
- A_I [S] (lines 679-682):
  - `γ` => `(1 - √2 / 2)` [S] | `0` [R]
  - `(1-2γ)` => `(1-2(1 - √2 / 2))` [S] | `γ` => `(1 - √2 / 2)` [S]
- b_I [R] (lines 683-683):
  - `1 / 2` [R] | `1 / 2` [R]

### SSP322

- A_E [R] (lines 696-700):
  - `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1` [R] | `0` [R]
- b_E [R] (lines 701-701):
  - `0` [R] | `1 / 2` [R] | `1 / 2` [R]
- A_I [R] (lines 702-706):
  - `1/2` [R] | `0` [R] | `0` [R]
  - `-1/2` [R] | `1/2` [R] | `0` [R]
  - `0` [R] | `1/2` [R] | `1/2` [R]
- b_I [R] (lines 707-707):
  - `0` [R] | `1 / 2` [R] | `1 / 2` [R]

### SSP332

- binding line 719: `γ = 1 - √2 / 2`
- A_E [R] (lines 721-725):
  - `0` [R] | `0` [R] | `0` [R]
  - `1` [R] | `0` [R] | `0` [R]
  - `1/4` [R] | `1/4` [R] | `0` [R]
- b_E [R] (lines 726-726):
  - `1 / 6` [R] | `1 / 6` [R] | `2 / 3` [R]
- A_I [S] (lines 727-731):
  - `γ` => `(1 - √2 / 2)` [S] | `0` [R] | `0` [R]
  - `(1-2γ)` => `(1-2(1 - √2 / 2))` [S] | `γ` => `(1 - √2 / 2)` [S] | `0` [R]
  - `(1 / 2-γ)` => `(1 / 2-(1 - √2 / 2))` [S] | `0` [R] | `γ` => `(1 - √2 / 2)` [S]
- b_I [R] (lines 732-732):
  - `1 / 6` [R] | `1 / 6` [R] | `2 / 3` [R]

### SSP433

- binding line 774: `α = 0.24169426078821`
- binding line 775: `β = 0.06042356519705`
- binding line 776: `η = 0.12915286960590`
- A_E [R] (lines 778-783):
  - `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `0` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1` [R] | `0` [R] | `0` [R]
  - `0` [R] | `1/4` [R] | `1/4` [R] | `0` [R]
- b_E [R] (lines 784-784):
  - `0` [R] | `1 / 6` [R] | `1 / 6` [R] | `2 / 3` [R]
- A_I [D] (lines 785-790):
  - `α` => `(0.24169426078821)` [D] | `0` [R] | `0` [R] | `0` [R]
  - `-α` => `-(0.24169426078821)` [D] | `α` => `(0.24169426078821)` [D] | `0` [R] | `0` [R]
  - `0` [R] | `(1-α)` => `(1-(0.24169426078821))` [D] | `α` => `(0.24169426078821)` [D] | `0` [R]
  - `β` => `(0.06042356519705)` [D] | `η` => `(0.12915286960590)` [D] | `(1 / 2 - α - β-η)` => `(1 / 2 - (0.24169426078821) - (0.06042356519705)-(0.12915286960590))` [D] | `α` => `(0.24169426078821)` [D]
- b_I [R] (lines 791-791):
  - `0` [R] | `1 / 6` [R] | `1 / 6` [R] | `2 / 3` [R]
