# IMEX stage 2: reader inputs

Written by `benchmark/imex_s2/make_inputs.py --write` from out/HARVEST.json (sha256 7194fbf68f14ff6bbb0c9c9e33b1fe097eb7a6fe35993c8c7f658b10ff336a0c) under addendum (c). No reader was run.

Graded keys: 59; by class: D 6, R 20, S 32, X 1. LIMIT 4 and OUT 11 keys listed, not read.

Julia Float64 `/` in R entries (addendum (c)(1) reads each as exact division): 141 `/` operators written in the source (each written `/` once, however many table entries use it); 146 table entries that evaluate one (each source once, b = A[end, :] defaults not counted again; the IMKG342a / IMKG343a beta tuple fills A_E and A_I, and ARK2GKC's binding a32 fills two A_E entries); summed over keys (defaults and the two keys per scheme counted): 330 entries.

Source files, read at the record commit (`git show <commit>:<path>`):

| repository | record commit | path | git blob | sha256 |
|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl | 70702b2133e965d9c78f4d082e8b16a039b4efe1 | src/solvers/imex_tableaus.jl | 55059ec3dc271b1ece0e59662d0429e2d5636e68 | ee9833343fb8129bc9d93c318e78379cbd51dadf6d07c22b13c537965806c9ad |
| mberto79/XCALibre.jl | e22f1a32f6fcf8812041c7fd0b5d740a855e6c45 | src/Discretise/Discretise_0_types.jl | 96c4b01b130dc0eb82b4c48882a74a5c3a31fb02 | 15a6a68ce463817e7b4674736fa7cae4be34752438e02bc48f9b75a1ac98456e |
| mberto79/XCALibre.jl | e22f1a32f6fcf8812041c7fd0b5d740a855e6c45 | src/Discretise/Discretise_1_schemes.jl | 557211f1268f21d7cc6fedcda0f3163c19ac396b | 9685f260d7f9d006f4282538b9a34adca12ef7080e916c9a7d13fedf90fd9b57 |

## Per key

| key | scheme | p | class | runs | literals (named / unnamed) | inlined bindings | short (D <= 4) | zero | rational-function entries | R float `/` | notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl#10 | ARS111 | 1 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 0 |  |
| CliMA/ClimaTimeSteppers.jl#11 | ARS121 | 1 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 0 |  |
| CliMA/ClimaTimeSteppers.jl#12 | ARS122 | 2 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 2 |  |
| CliMA/ClimaTimeSteppers.jl#13 | ARS222 | 2 | S | exact | - | - | - | - | - | 0 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#14 | ARS232 | 2 | S | exact | - | - | - | - | - | 0 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#15 | ARS233 | 3 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 3); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#16 | ARS343 | 3 | D | a, b | 2 (2 / 0) | a31, a43, a32, a41, b1, b2 | 0 | 0 | 0 | 0 |  |
| CliMA/ClimaTimeSteppers.jl#17 | ARS443 | 3 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 28 |  |
| CliMA/ClimaTimeSteppers.jl#18 | ARK2GKC | 2 | S | exact | - | - | - | - | - | 2 | addendum (c)(2): read at the shipped default `paper_version = false` (binding a32 = 1 / 2); the `paper_version = true` table is not read. Claim text (docstring of ARK2GKC(; paper_version = false)) states order 2 for the algorithm and does not cite the paper's table alone: no (c)(2) finding; exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#21 | DBM453 | 3 | D | a, b | 25 (1 / 24) | - | 0 | 0 | 0 | 0 |  |
| CliMA/ClimaTimeSteppers.jl#22 | HOMMEM1 | 2 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 14 |  |
| CliMA/ClimaTimeSteppers.jl#23 | IMKG232a | 2 | S | exact | - | - | - | - | - | 2 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#24 | IMKG232b | 2 | S | exact | - | - | - | - | - | 2 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#25 | IMKG242a | 2 | S | exact | - | - | - | - | - | 3 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#26 | IMKG242b | 2 | S | exact | - | - | - | - | - | 3 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#27 | IMKG243a | 2 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 3); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#28 | IMKG252a | 2 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#29 | IMKG252b | 2 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#30 | IMKG253a | 2 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 3); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#31 | IMKG253b | 2 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 3); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#32 | IMKG254a | 2 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 8 |  |
| CliMA/ClimaTimeSteppers.jl#33 | IMKG254b | 2 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 8 |  |
| CliMA/ClimaTimeSteppers.jl#34 | IMKG254c | 2 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 11 |  |
| CliMA/ClimaTimeSteppers.jl#35 | IMKG342a | 3 | S | exact | - | - | - | - | - | 13 | exact field Q(sqrt 3); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#36 | IMKG343a | 3 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 16 |  |
| CliMA/ClimaTimeSteppers.jl#37 | SSP222 | 2 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#38 | SSP322 | 2 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 9 |  |
| CliMA/ClimaTimeSteppers.jl#39 | SSP332 | 2 | S | exact | - | - | - | - | - | 8 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#41 | SSP433 | 3 | D | a, b | 3 (3 / 0) | - | 0 | 0 | 0 | 8 |  |
| CliMA/ClimaTimeSteppers.jl#47 | ARS111 | 1 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 0 |  |
| CliMA/ClimaTimeSteppers.jl#48 | ARS121 | 1 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 0 |  |
| CliMA/ClimaTimeSteppers.jl#49 | ARS122 | 2 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 2 |  |
| CliMA/ClimaTimeSteppers.jl#50 | ARS233 | 3 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 3); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#51 | ARS232 | 2 | S | exact | - | - | - | - | - | 0 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#52 | ARS222 | 2 | S | exact | - | - | - | - | - | 0 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#53 | ARS343 | 3 | D | a, b | 2 (2 / 0) | a31, a43, a32, a41, b1, b2 | 0 | 0 | 0 | 0 |  |
| CliMA/ClimaTimeSteppers.jl#54 | ARS443 | 3 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 28 |  |
| CliMA/ClimaTimeSteppers.jl#55 | IMKG232a | 2 | S | exact | - | - | - | - | - | 2 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#56 | IMKG232b | 2 | S | exact | - | - | - | - | - | 2 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#57 | IMKG242a | 2 | S | exact | - | - | - | - | - | 3 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#58 | IMKG242b | 2 | S | exact | - | - | - | - | - | 3 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#59 | IMKG243a | 2 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 3); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#60 | IMKG252a | 2 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#61 | IMKG252b | 2 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#62 | IMKG253a | 2 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 3); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#63 | IMKG253b | 2 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 3); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#64 | IMKG254a | 2 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 8 |  |
| CliMA/ClimaTimeSteppers.jl#65 | IMKG254b | 2 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 8 |  |
| CliMA/ClimaTimeSteppers.jl#66 | IMKG254c | 2 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 11 |  |
| CliMA/ClimaTimeSteppers.jl#67 | IMKG342a | 3 | S | exact | - | - | - | - | - | 13 | exact field Q(sqrt 3); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#68 | IMKG343a | 3 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 16 |  |
| CliMA/ClimaTimeSteppers.jl#69 | DBM453 | 3 | D | a, b | 25 (1 / 24) | - | 0 | 0 | 0 | 0 |  |
| CliMA/ClimaTimeSteppers.jl#70 | HOMMEM1 | 2 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 14 |  |
| CliMA/ClimaTimeSteppers.jl#73 | ARK2GKC | 2 | S | exact | - | - | - | - | - | 2 | addendum (c)(2): read at the shipped default `paper_version = false` (binding a32 = 1 / 2); the `paper_version = true` table is not read. Claim text (docstring of ARK2GKC(; paper_version = false)) states order 2 for the algorithm and does not cite the paper's table alone: no (c)(2) finding; exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#74 | SSP222 | 2 | S | exact | - | - | - | - | - | 4 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#75 | SSP322 | 2 | R | exact, a | 0 (0 / 0) | - | 0 | 0 | 0 | 9 |  |
| CliMA/ClimaTimeSteppers.jl#76 | SSP332 | 2 | S | exact | - | - | - | - | - | 8 | exact field Q(sqrt 2); never read by (a) or (b) |
| CliMA/ClimaTimeSteppers.jl#77 | SSP433 | 3 | D | a, b | 3 (3 / 0) | - | 0 | 0 | 0 | 8 |  |
| mberto79/XCALibre.jl#0 | Euler | 1 | X | refused | - | - | - | - | - | - | no coefficient table in the source (HARVEST UNRESOLVED): an unpredicted refusal (addendum (c)(4)); the runner records route 'refused' |

## Literal-variable inputs (class D)

### CliMA/ClimaTimeSteppers.jl#16 ARS343 (IMEX order 3)

Variables (reader order):

- `γ` = `0.4358665215084590` (named in the source)
- `a42` = `0.5529291480359398` (named in the source)

Inlined bindings: `a31 = (1 - 9 / 2 * γ + 3 / 2 * γ^2) * a42 + (11 / 4 - 21 / 2 * γ + 15 / 4 * γ^2) * a43 - 7 / 2 + 13 * γ - 9 / 2 * γ^2`; `a43 = a42`; `a32 = (-1 + 9 / 2 * γ - 3 / 2 * γ^2) * a42 + (-11 / 4 + 21 / 2 * γ - 15 / 4 * γ^2) * a43 + 4 - 25 / 2 * γ + 9 / 2 * γ^2`; `a41 = 1 - a42 - a43`; `b1 = -3 / 2 * γ^2 + 4 * γ - 1 / 4`; `b2 = 3 / 2 * γ^2 - 5 * γ + 5 / 4`

A_E:

- `0` \| `0` \| `0` \| `0`
- `γ` \| `0` \| `0` \| `0`
- `((1-9/2*γ+3/2*γ^2)*a42+(11/4-21/2*γ+15/4*γ^2)*(a42)-7/2+13*γ-9/2*γ^2)` \| `((-1+9/2*γ-3/2*γ^2)*a42+(-11/4+21/2*γ-15/4*γ^2)*(a42)+4-25/2*γ+9/2*γ^2)` \| `0` \| `0`
- `(1-a42-(a42))` \| `a42` \| `(a42)` \| `0`

b_E:

- `0` \| `(-3/2*γ^2+4*γ-1/4)` \| `(3/2*γ^2-5*γ+5/4)` \| `γ`

A_I:

- `0` \| `0` \| `0` \| `0`
- `0` \| `γ` \| `0` \| `0`
- `0` \| `(1-γ)/2` \| `γ` \| `0`
- `0` \| `(-3/2*γ^2+4*γ-1/4)` \| `(3/2*γ^2-5*γ+5/4)` \| `γ`

b_I:

- `0` \| `(-3/2*γ^2+4*γ-1/4)` \| `(3/2*γ^2-5*γ+5/4)` \| `γ`

### CliMA/ClimaTimeSteppers.jl#21 DBM453 (IMEX order 3)

Variables (reader order):

- `A_E_2_1` = `0.10306208811591838` (unnamed, A_E[2][1])
- `A_E_3_1` = `0.94124866143519894` (unnamed, A_E[3][1])
- `A_E_3_2` = `1.6626399742527356` (unnamed, A_E[3][2])
- `A_E_4_1` = `1.3670975201437765` (unnamed, A_E[4][1])
- `A_E_4_2` = `1.3815852911016873` (unnamed, A_E[4][2])
- `A_E_4_3` = `1.2673234025619065` (unnamed, A_E[4][3])
- `A_E_5_1` = `0.81287582068772448` (unnamed, A_E[5][1])
- `A_E_5_2` = `0.81223739060505738` (unnamed, A_E[5][2])
- `A_E_5_3` = `0.90644429603699305` (unnamed, A_E[5][3])
- `A_E_5_4` = `0.094194134045674111` (unnamed, A_E[5][4])
- `b_E_1` = `0.87795339639076675` (unnamed, b_E[1])
- `b_E_2` = `0.72692641526151547` (unnamed, b_E[2])
- `b_E_3` = `0.7520413715737272` (unnamed, b_E[3])
- `b_E_4` = `0.22898029400415088` (unnamed, b_E[4])
- `γ` = `0.32591194130117247` (named in the source)
- `A_I_2_1` = `0.2228498531852541` (unnamed, A_I[2][1])
- `A_I_3_1` = `0.46801347074080545` (unnamed, A_I[3][1])
- `A_I_3_2` = `0.86349284225716961` (unnamed, A_I[3][2])
- `A_I_4_1` = `0.46509906651927421` (unnamed, A_I[4][1])
- `A_I_4_2` = `0.81063103116959553` (unnamed, A_I[4][2])
- `A_I_4_3` = `0.61036726756832357` (unnamed, A_I[4][3])
- `A_I_5_1` = `0.87795339639076675` (unnamed, A_I[5][1])
- `A_I_5_2` = `0.72692641526151547` (unnamed, A_I[5][2])
- `A_I_5_3` = `0.7520413715737272` (unnamed, A_I[5][3])
- `A_I_5_4` = `0.22898029400415088` (unnamed, A_I[5][4])

A_E:

- `0` \| `0` \| `0` \| `0` \| `0`
- `A_E_2_1` \| `0` \| `0` \| `0` \| `0`
- `-A_E_3_1` \| `A_E_3_2` \| `0` \| `0` \| `0`
- `-A_E_4_1` \| `A_E_4_2` \| `A_E_4_3` \| `0` \| `0`
- `-A_E_5_1` \| `A_E_5_2` \| `A_E_5_3` \| `A_E_5_4` \| `0`

b_E:

- `b_E_1` \| `-b_E_2` \| `b_E_3` \| `-b_E_4` \| `γ`

A_I:

- `0` \| `0` \| `0` \| `0` \| `0`
- `-A_I_2_1` \| `γ` \| `0` \| `0` \| `0`
- `-A_I_3_1` \| `A_I_3_2` \| `γ` \| `0` \| `0`
- `-A_I_4_1` \| `A_I_4_2` \| `A_I_4_3` \| `γ` \| `0`
- `A_I_5_1` \| `-A_I_5_2` \| `A_I_5_3` \| `-A_I_5_4` \| `γ`

b_I:

- `A_I_5_1` \| `-A_I_5_2` \| `A_I_5_3` \| `-A_I_5_4` \| `γ`

### CliMA/ClimaTimeSteppers.jl#41 SSP433 (IMEX order 3)

Variables (reader order):

- `α` = `0.24169426078821` (named in the source)
- `β` = `0.06042356519705` (named in the source)
- `η` = `0.12915286960590` (named in the source)

A_E:

- `0` \| `0` \| `0` \| `0`
- `0` \| `0` \| `0` \| `0`
- `0` \| `1` \| `0` \| `0`
- `0` \| `1/4` \| `1/4` \| `0`

b_E:

- `0` \| `1/6` \| `1/6` \| `2/3`

A_I:

- `α` \| `0` \| `0` \| `0`
- `-α` \| `α` \| `0` \| `0`
- `0` \| `(1-α)` \| `α` \| `0`
- `β` \| `η` \| `(1/2-α-β-η)` \| `α`

b_I:

- `0` \| `1/6` \| `1/6` \| `2/3`

### CliMA/ClimaTimeSteppers.jl#53 ARS343 (IMEX order 3)

Variables (reader order):

- `γ` = `0.4358665215084590` (named in the source)
- `a42` = `0.5529291480359398` (named in the source)

Inlined bindings: `a31 = (1 - 9 / 2 * γ + 3 / 2 * γ^2) * a42 + (11 / 4 - 21 / 2 * γ + 15 / 4 * γ^2) * a43 - 7 / 2 + 13 * γ - 9 / 2 * γ^2`; `a43 = a42`; `a32 = (-1 + 9 / 2 * γ - 3 / 2 * γ^2) * a42 + (-11 / 4 + 21 / 2 * γ - 15 / 4 * γ^2) * a43 + 4 - 25 / 2 * γ + 9 / 2 * γ^2`; `a41 = 1 - a42 - a43`; `b1 = -3 / 2 * γ^2 + 4 * γ - 1 / 4`; `b2 = 3 / 2 * γ^2 - 5 * γ + 5 / 4`

A_E:

- `0` \| `0` \| `0` \| `0`
- `γ` \| `0` \| `0` \| `0`
- `((1-9/2*γ+3/2*γ^2)*a42+(11/4-21/2*γ+15/4*γ^2)*(a42)-7/2+13*γ-9/2*γ^2)` \| `((-1+9/2*γ-3/2*γ^2)*a42+(-11/4+21/2*γ-15/4*γ^2)*(a42)+4-25/2*γ+9/2*γ^2)` \| `0` \| `0`
- `(1-a42-(a42))` \| `a42` \| `(a42)` \| `0`

b_E:

- `0` \| `(-3/2*γ^2+4*γ-1/4)` \| `(3/2*γ^2-5*γ+5/4)` \| `γ`

A_I:

- `0` \| `0` \| `0` \| `0`
- `0` \| `γ` \| `0` \| `0`
- `0` \| `(1-γ)/2` \| `γ` \| `0`
- `0` \| `(-3/2*γ^2+4*γ-1/4)` \| `(3/2*γ^2-5*γ+5/4)` \| `γ`

b_I:

- `0` \| `(-3/2*γ^2+4*γ-1/4)` \| `(3/2*γ^2-5*γ+5/4)` \| `γ`

### CliMA/ClimaTimeSteppers.jl#69 DBM453 (IMEX order 3)

Variables (reader order):

- `A_E_2_1` = `0.10306208811591838` (unnamed, A_E[2][1])
- `A_E_3_1` = `0.94124866143519894` (unnamed, A_E[3][1])
- `A_E_3_2` = `1.6626399742527356` (unnamed, A_E[3][2])
- `A_E_4_1` = `1.3670975201437765` (unnamed, A_E[4][1])
- `A_E_4_2` = `1.3815852911016873` (unnamed, A_E[4][2])
- `A_E_4_3` = `1.2673234025619065` (unnamed, A_E[4][3])
- `A_E_5_1` = `0.81287582068772448` (unnamed, A_E[5][1])
- `A_E_5_2` = `0.81223739060505738` (unnamed, A_E[5][2])
- `A_E_5_3` = `0.90644429603699305` (unnamed, A_E[5][3])
- `A_E_5_4` = `0.094194134045674111` (unnamed, A_E[5][4])
- `b_E_1` = `0.87795339639076675` (unnamed, b_E[1])
- `b_E_2` = `0.72692641526151547` (unnamed, b_E[2])
- `b_E_3` = `0.7520413715737272` (unnamed, b_E[3])
- `b_E_4` = `0.22898029400415088` (unnamed, b_E[4])
- `γ` = `0.32591194130117247` (named in the source)
- `A_I_2_1` = `0.2228498531852541` (unnamed, A_I[2][1])
- `A_I_3_1` = `0.46801347074080545` (unnamed, A_I[3][1])
- `A_I_3_2` = `0.86349284225716961` (unnamed, A_I[3][2])
- `A_I_4_1` = `0.46509906651927421` (unnamed, A_I[4][1])
- `A_I_4_2` = `0.81063103116959553` (unnamed, A_I[4][2])
- `A_I_4_3` = `0.61036726756832357` (unnamed, A_I[4][3])
- `A_I_5_1` = `0.87795339639076675` (unnamed, A_I[5][1])
- `A_I_5_2` = `0.72692641526151547` (unnamed, A_I[5][2])
- `A_I_5_3` = `0.7520413715737272` (unnamed, A_I[5][3])
- `A_I_5_4` = `0.22898029400415088` (unnamed, A_I[5][4])

A_E:

- `0` \| `0` \| `0` \| `0` \| `0`
- `A_E_2_1` \| `0` \| `0` \| `0` \| `0`
- `-A_E_3_1` \| `A_E_3_2` \| `0` \| `0` \| `0`
- `-A_E_4_1` \| `A_E_4_2` \| `A_E_4_3` \| `0` \| `0`
- `-A_E_5_1` \| `A_E_5_2` \| `A_E_5_3` \| `A_E_5_4` \| `0`

b_E:

- `b_E_1` \| `-b_E_2` \| `b_E_3` \| `-b_E_4` \| `γ`

A_I:

- `0` \| `0` \| `0` \| `0` \| `0`
- `-A_I_2_1` \| `γ` \| `0` \| `0` \| `0`
- `-A_I_3_1` \| `A_I_3_2` \| `γ` \| `0` \| `0`
- `-A_I_4_1` \| `A_I_4_2` \| `A_I_4_3` \| `γ` \| `0`
- `A_I_5_1` \| `-A_I_5_2` \| `A_I_5_3` \| `-A_I_5_4` \| `γ`

b_I:

- `A_I_5_1` \| `-A_I_5_2` \| `A_I_5_3` \| `-A_I_5_4` \| `γ`

### CliMA/ClimaTimeSteppers.jl#77 SSP433 (IMEX order 3)

Variables (reader order):

- `α` = `0.24169426078821` (named in the source)
- `β` = `0.06042356519705` (named in the source)
- `η` = `0.12915286960590` (named in the source)

A_E:

- `0` \| `0` \| `0` \| `0`
- `0` \| `0` \| `0` \| `0`
- `0` \| `1` \| `0` \| `0`
- `0` \| `1/4` \| `1/4` \| `0`

b_E:

- `0` \| `1/6` \| `1/6` \| `2/3`

A_I:

- `α` \| `0` \| `0` \| `0`
- `-α` \| `α` \| `0` \| `0`
- `0` \| `(1-α)` \| `α` \| `0`
- `β` \| `η` \| `(1/2-α-β-η)` \| `α`

b_I:

- `0` \| `1/6` \| `1/6` \| `2/3`

## LIMIT (listed, not read)

- CliMA/ClimaTimeSteppers.jl#19: stated order 4
- CliMA/ClimaTimeSteppers.jl#20: stated order 5
- CliMA/ClimaTimeSteppers.jl#71: stated order 4
- CliMA/ClimaTimeSteppers.jl#72: stated order 5

## OUT (listed, not read)

- CliMA/ClimaTimeSteppers.jl#40: OUT: parametrised_family
- CliMA/ClimaTimeSteppers.jl#46: OUT: rosenbrock_w
- CliMA/ClimaTimeSteppers.jl#78: OUT: parametrised_family
- CliMA/ClimaTimeSteppers.jl#83: OUT: rosenbrock_w
- WIAS-PDELib/VoronoiFVM.jl#0: OUT: not_a_tableau_claim
- gimli-org/pyGIMLi#3: OUT: parametrised_family
- gimli-org/pyGIMLi#5: OUT: parametrised_family
- mberto79/XCALibre.jl#1: OUT: parametrised_family
- sintefmath/Jutul.jl#0: OUT: not_a_tableau_claim
- vavrines/Kinetic.jl#0: OUT: not_a_tableau_claim
- vavrines/Kinetic.jl#1: OUT: not_a_tableau_claim
