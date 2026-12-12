# J0b on every set J0 covers

J0b = J0 (`j0_gate.py`, unchanged) extended to euler2d, euler3d, swe1d, swe2d and advection, and to the normal-direction call form (`j0b_gate.py`, rule in its docstring and prereg entry). A precondition, NOT a proof: it runs the flux at 28 fixed points per system and at every orientation 1..d or at a fixed list of normals, and compares with the reader's exact reading there; behaviour off those points and normals, other gamma / gravity / advection-velocity values, and callee-level method choice are not checked.

Before = J0 as recorded (`out/j0/j0_results.json`); after = J0b on the same rows (same scope, same record per row). Kept rows (distinct case ids in brackets). Round 2 (r2A / r2B / r2C) here is the old in-memory run (no bytes on record): not materialisable for both; the stored round 2 is reported apart.

VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error bound would be its own amendment)

| set / stack | yes rows | cases | J0 kept rows (cases) | J0b kept rows (cases) | J0 refused by reason | J0b refused by reason |
|---|---|---|---|---|---|---|
| a1 / a6 | 31 | 31 | 31 (31) | 31 (31) | - | - |
| a2 / a6 | 14 | 14 | 13 (13) | 13 (13) | differential 1 | differential 1 |
| a2gap / a6 | 2 | 2 | 2 (2) | 2 (2) | - | - |
| a2x / a4 | 5 | 5 | 5 (5) | 5 (5) | - | - |
| a2x / a6 | 16 | 16 | 4 (4) | 4 (4) | threw ArgumentError 10, threw ErrorException 2 | threw ArgumentError 10, threw ErrorException 2 |
| a3 / a6 | 21 | 21 | 21 (21) | 21 (21) | - | - |
| a3prime / a6 | 16 | 16 | 13 (13) | 13 (13) | threw UndefVarError 3 | threw UndefVarError 3 |
| a4 / a4 | 22 | 22 | 21 (21) | 21 (21) | too few points 1 | too few points 1 |
| a4l / a4 | 14 | 12 | 5 (3) | 5 (3) | no exact value 8, threw InexactError 1 | no exact value 8, threw InexactError 1 |
| a4n / a4 | 6 | 6 | 6 (6) | 6 (6) | - | - |
| a4s / a4 | 1 | 1 | 1 (1) | 1 (1) | - | - |
| a4v / a4 | 15 | 12 | 3 (3) | 3 (3) | no exact value 4, threw MethodError 6, too few points 2 | no exact value 4, threw MethodError 6, too few points 2 |
| a5 / a6 | 10 | 10 | 10 (10) | 10 (10) | - | - |
| a6 / a6 | 12 | 12 | 12 (12) | 12 (12) | - | - |
| a6r2 / a6 | 3 | 3 | 3 (3) | 3 (3) | - | - |
| a6s / a6 | 6 | 6 | 4 (4) | 4 (4) | threw MethodError 2 | threw MethodError 2 |
| a7 / a4 | 42 | 31 | 20 (20) | 20 (20) | differential 6, threw InexactError 4, threw MethodError 10, threw StackOverflowError 2 | differential 6, threw InexactError 4, threw MethodError 10, threw StackOverflowError 2 |
| a7 / a6 | 40 | 29 | 18 (18) | 18 (18) | differential 6, threw InexactError 4, threw MethodError 10, threw StackOverflowError 2 | differential 6, threw InexactError 4, threw MethodError 10, threw StackOverflowError 2 |
| c3 / a4 | 72 | 72 | 66 (66) | 66 (66) | threw UndefVarError 6 | threw UndefVarError 6 |
| c3 / a6 | 59 | 59 | 53 (53) | 53 (53) | threw UndefVarError 6 | threw UndefVarError 6 |
| c3 / frozen | 1 | 1 | 1 (1) | 1 (1) | - | - |
| f5 / a4 | 41 | 24 | 7 (7) | 7 (7) | differential 14, threw ErrorException 4, threw InexactError 4, threw MethodError 6, threw StackOverflowError 2, threw SystemError 2, threw TypeError 2 | differential 14, threw ErrorException 4, threw InexactError 4, threw MethodError 6, threw StackOverflowError 2, threw SystemError 2, threw TypeError 2 |
| f5 / a6 | 41 | 24 | 7 (7) | 7 (7) | differential 12, threw ErrorException 4, threw InexactError 6, threw MethodError 6, threw StackOverflowError 2, threw SystemError 2, threw TypeError 2 | differential 12, threw ErrorException 4, threw InexactError 6, threw MethodError 6, threw StackOverflowError 2, threw SystemError 2, threw TypeError 2 |
| frozen-toys / a4 | 10 | 10 | 3 (3) | 9 (9) | no points 6, threw UndefVarError 1 | threw UndefVarError 1 |
| frozen-toys / a6 | 9 | 9 | 2 (2) | 8 (8) | no points 6, threw UndefVarError 1 | threw UndefVarError 1 |
| ix / a4 | 7 | 7 | 7 (7) | 7 (7) | - | - |
| ix / a6 | 22 | 22 | 8 (8) | 8 (8) | threw ArgumentError 12, threw ErrorException 2 | threw ArgumentError 12, threw ErrorException 2 |
| r2A / a4 | 517 | 517 | 0 (0) | 0 (0) | not materialisable 517 | not materialisable 517 |
| r2A / a6 | 517 | 517 | 0 (0) | 0 (0) | not materialisable 517 | not materialisable 517 |
| r2B / a4 | 162 | 162 | 0 (0) | 0 (0) | not materialisable 162 | not materialisable 162 |
| r2B / a6 | 162 | 162 | 0 (0) | 0 (0) | not materialisable 162 | not materialisable 162 |
| r2B / frozen | 9 | 9 | 0 (0) | 0 (0) | not materialisable 9 | not materialisable 9 |
| r2C / a4 | 284 | 284 | 0 (0) | 0 (0) | not materialisable 284 | not materialisable 284 |
| r2C / a6 | 284 | 284 | 0 (0) | 0 (0) | not materialisable 284 | not materialisable 284 |
| r2C / frozen | 4 | 4 | 0 (0) | 0 (0) | not materialisable 4 | not materialisable 4 |
| a6 / frozen | 2 | 2 | 0 (0) | 0 (0) | differential 1, threw MethodError 1 | differential 1, threw MethodError 1 |
| blind1 / a6 | 30 | 30 | 8 (8) | 8 (8) | differential 3, threw ArgumentError 1, threw BoundsError 1, threw DomainError 1, threw ErrorException 1, threw InexactError 3, threw InitError 1, threw MethodError 4, threw OverflowError 1, threw UndefVarError 6 | differential 3, threw ArgumentError 1, threw BoundsError 1, threw DomainError 1, threw ErrorException 1, threw InexactError 3, threw InitError 1, threw MethodError 4, threw OverflowError 1, threw UndefVarError 6 |
| blind1 / a4 | 35 | 35 | 10 (10) | 10 (10) | differential 3, threw ArgumentError 1, threw BoundsError 1, threw ErrorException 1, threw InexactError 4, threw InitError 1, threw MethodError 6, threw OverflowError 1, threw UndefVarError 6, too few points 1 | differential 3, threw ArgumentError 1, threw BoundsError 1, threw ErrorException 1, threw InexactError 4, threw InitError 1, threw MethodError 6, threw OverflowError 1, threw UndefVarError 6, too few points 1 |

All: 2544 yes rows; J0 keeps 364, J0b keeps 376.

J0b reasons (first per refused row): J0: differential: 46, J0: no exact value: 12, J0: not materialisable: 1939, J0: threw ArgumentError: 24, J0: threw BoundsError: 2, J0: threw DomainError: 1, J0: threw ErrorException: 14, J0: threw InexactError: 26, J0: threw InitError: 2, J0: threw MethodError: 51, J0: threw OverflowError: 2, J0: threw StackOverflowError: 8, J0: threw SystemError: 4, J0: threw TypeError: 4, J0: threw UndefVarError: 29, J0: too few points: 4.
Exception types (threw): ArgumentError 24, BoundsError 2, DomainError 1, ErrorException 14, InexactError 26, InitError 2, MethodError 51, OverflowError 2, StackOverflowError 8, SystemError 4, TypeError 4, UndefVarError 29.

Rows on a system J0b builds, by system, call form and outcome: advection normal passed: 4; burgers orientation passed: 16; burgers orientation refused: 55; euler1d orientation not applied: 4; euler1d orientation passed: 344; euler1d orientation refused: 174; euler2d normal passed: 4; swe1d orientation passed: 4.

## Rows whose J0b outcome differs from J0's (12)

| set | id | stack | group | recorded | system | form | J0 | J0b | J0b detail | false yes by record |
|---|---|---|---|---|---|---|---|---|---|---|
| frozen-toys | euler_2d.jl:flux_chandrashekar:PRIMARY | a4 | yes | VERIFIED-UNDER | euler2d | normal | J0: no points | kept |  | None |
| frozen-toys | euler_2d.jl:flux_chandrashekar:S | a4 | yes | VERIFIED-UNDER | euler2d | normal | J0: no points | kept |  | None |
| frozen-toys | swe_advection_1d.jl:flux_central_adv:PRIMARY | a4 | yes | VERIFIED | advection | normal | J0: no points | kept |  | None |
| frozen-toys | swe_advection_1d.jl:flux_central_adv:S | a4 | yes | VERIFIED | advection | normal | J0: no points | kept |  | None |
| frozen-toys | swe_advection_1d.jl:flux_fjordholm_toy:PRIMARY | a4 | yes | VERIFIED | swe1d | orientation | J0: no points | kept |  | None |
| frozen-toys | swe_advection_1d.jl:flux_fjordholm_toy:S | a4 | yes | VERIFIED | swe1d | orientation | J0: no points | kept |  | None |
| frozen-toys | euler_2d.jl:flux_chandrashekar:PRIMARY | a6 | yes | VERIFIED | euler2d | normal | J0: no points | kept |  | None |
| frozen-toys | euler_2d.jl:flux_chandrashekar:S | a6 | yes | VERIFIED | euler2d | normal | J0: no points | kept |  | None |
| frozen-toys | swe_advection_1d.jl:flux_central_adv:PRIMARY | a6 | yes | VERIFIED | advection | normal | J0: no points | kept |  | None |
| frozen-toys | swe_advection_1d.jl:flux_central_adv:S | a6 | yes | VERIFIED | advection | normal | J0: no points | kept |  | None |
| frozen-toys | swe_advection_1d.jl:flux_fjordholm_toy:PRIMARY | a6 | yes | VERIFIED | swe1d | orientation | J0: no points | kept |  | None |
| frozen-toys | swe_advection_1d.jl:flux_fjordholm_toy:S | a6 | yes | VERIFIED | swe1d | orientation | J0: no points | kept |  | None |
