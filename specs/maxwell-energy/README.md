# 1D vacuum Maxwell equations: one step does not increase the energy

Hand-written specs of one claim (`claims.em_energy.cfl` = C, see docs/schemes.md): on every periodic grid, for all data and every
dt/dx > 0 with c (dt/dx) <= C, one time step does not increase H = sum_i (E_i^2 + c^2 B_i^2)/2. c = 2, so that a lost factor c
shows. The claim fixes H.

| Spec | Numerical flux | Time stepper | C | `em_energy_nonincreasing_under_cfl` |
|---|---|---|---|---|
| `maxwell-rusanov-cfl-1.json` | Rusanov, viscosity c/2 | forward Euler | 1 | VERIFIED (`energy_iff`, `nonincreasing`) |
| `broken-maxwell-rusanov-cfl-11-10.json` | the same | forward Euler | 11/10 | REFUTED, exact replay on two cells |
| `broken-maxwell-quarter-viscosity-cfl-1.json` | viscosity c/4 | forward Euler | 1 | REFUTED, exact replay on four cells |
| `maxwell-rusanov-ssprk33-cfl-1.json` | Rusanov, viscosity c/2 | SSP-RK3 | 1 | VERIFIED (`ssp_rk3`) |
| `maxwell-rusanov-ssprk33-cfl-11-10.json` | the same | SSP-RK3 | 11/10 | UNKNOWN: the theorem gives a sufficient bound only |

VERIFIED needs the theorems of `lean/PhysVerify/MaxwellEnergy.lean` accepted in the measured Lean store, else UNKNOWN. The
result is of textbook type; we did not check where it is written down (`research/maxwell-energy/RESULT.md`). The specs are not
part of the pinned `schemes/` corpus. Tests: `tests/test_maxwell_energy_seam.py`.
