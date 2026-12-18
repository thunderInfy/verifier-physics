# Order-1 shallow-water specs (hand-written)

PyClaw's classic order-1 step for the shallow-water equations q = (h, m), f = (m, m^2/h + g h^2/2), with the two
Python Riemann solvers of `riemann/shallow_1D_py.py` (efix off), written as `scheme.numerical_flux` in hL, mL, hR, mR:
F = f(qL) + sum_p min(s_p, 0) W_p, with W_p and s_p the solver's waves and speeds.

- `shallow-water-hll-order1.json`: `shallow_hll_1D`, HLL with Einfeldt's speeds
  s1 = min(ubar - cbar, uL - cL), s2 = max(ubar + cbar, uR + cR) (Roe averages ubar, cbar = sqrt(g (hL + hR)/2)).
- `broken-shallow-water-roe-order1.json`: `shallow_roe_1D`, Roe's linearised solver. Its `name` states the
  witness R3 of `research/milestone-sw/SCOPE.md`: h = (49, 289, 961, 289), u = (-155/2, -155/2, 31/2, 0) on a
  periodic grid, dt/dx = 2/189 (state CFL 1), gives h_1 = -121/400 after one step.

Both claim `positive_depth_under_cfl` with `claims.riemann.cfl = "1"`. The CFL number is the verifier's state CFL,
lam * max_j (|u_j| + sqrt(g h_j)), not PyClaw's Courant number nu = lam * max |s_p| over the waves (SCOPE.md gap 4).
For HLL the two coincide on every state; for Roe nu is at most the state CFL, so PyClaw accepts every step the
claim covers. g is a parameter (`pde.parameters.g = "positive"`); the Riemann data, and every exact case in the
tests, use g = 1 (`claims.riemann.g = "1"`).

Verdicts (`physverify/schemes/sw_lean.py`, docs/systems.md): Roe is REFUTED by replaying R3 through the spec's own
update (labelled "supplied (SCOPE.md R3)"); HLL stays UNKNOWN until `lean/PhysVerify/ShallowWaterHLL.lean` proves
`pyclaw_hll_depth_pos` (with `hll_depth_pos` and `hll_speed_le_state`).

They are solver-link specs, written by hand (no generator, no MANIFEST), and are not part of the pinned
`schemes/` corpus. `tests/test_sw_spec_fidelity.py` shows each spec's update equals the vendored step exactly on
rationals (the data are in `tests/sw_corpus.py`); `tests/test_sw_verdicts.py` pins the checker's verdicts and the
Lean route.
