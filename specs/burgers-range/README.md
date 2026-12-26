# Burgers with half-minmod faces and the Rusanov flux: the values stay in an interval

Hand-written specs of one claim (`claims.ssp.state_range`, see docs/schemes.md): data in [-1/2, 1] stay in [-1/2, 1] while
(dt/dx) max|u| <= cfl.

| Spec | Time stepper | cfl | `ssp_preserves` |
|---|---|---|---|
| `burgers-range-euler.json` | forward Euler | 2/3 | VERIFIED (`euler_range`) |
| `burgers-range-ssprk33.json` | SSP-RK3 | 2/3 | VERIFIED (`rk3_range_written`), every stage and the new time level |
| `burgers-range-ssprk22.json` | SSP-RK2 | 2/3 | VERIFIED (`rk2_range_written`), every stage and the new time level |
| `broken-burgers-range-euler-cfl-1.json` | forward Euler | 1 | REFUTED, exact replay on five cells |
| `broken-burgers-range-ssprk33-cfl-1.json` | SSP-RK3 | 1 | REFUTED, exact replay on nine cells; row `ssp_stage_violation` refutes "every stage" by the first stage |
| `broken-burgers-range-ssprk22-just-above.json` | SSP-RK2 | 2/3 + 1/10^6 | REFUTED, exact replay on five cells |
| `broken-burgers-range-ssprk33-just-above.json` | SSP-RK3 | 2/3 + 1/10^6 | REFUTED, exact replay on seven cells |

In the last two the overshoot is far below the rounding of double precision; the exact replay shows it, a run in doubles does not. They
refute the step limit, not any particular run.

VERIFIED needs the theorems of `lean/PhysVerify/BurgersRange.lean` accepted in the measured Lean store, else UNKNOWN. The scheme is
that of `research/burgers-muscl-range/RESULT.md`, which also says what was known before. The specs are not part of the pinned
`schemes/` corpus. Tests: `tests/test_burgers_range_seam.py`.
