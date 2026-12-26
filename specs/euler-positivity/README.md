# 1D Euler equations: one step keeps density and pressure positive

Hand-written specs of one claim (`claims.positivity.cfl` = C, see docs/schemes.md): from data with rho > 0 and p > 0, one forward
Euler step with (dt/dx) (|u| + c) <= C in every cell gives rho > 0 and p > 0. gamma = 7/5.

| Spec | Numerical flux | C | `positive_density_pressure_under_cfl` |
|---|---|---|---|
| `euler-rusanov-cfl-1.json` | Rusanov, face speed the larger \|u\| + c of the two cells | 1 | VERIFIED (`positive_iff_real`, `sufficient`) |
| `broken-euler-rusanov-cfl-11-10.json` | the same | 11/10 | REFUTED, exact replay on two cells |
| `euler-average-speed-cfl-1.json` | the same with the mean of the two speeds | 1 | UNKNOWN: no theorem for this flux, and the replay finds no violation |

VERIFIED needs the theorems of `lean/PhysVerify/EulerPositivity.lean` accepted in the measured Lean store, else UNKNOWN. The
theorem and what was known before: `research/euler-positivity/RESULT.md`. The specs are not part of the pinned `schemes/`
corpus. Tests: `tests/test_euler_positivity_seam.py`.
