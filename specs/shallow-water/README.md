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

Roe is REFUTED (exact). The checker replays the supplied R3 witness through the spec's own update
and recovers the negative depth above.

For a smaller bound, change only `claims.riemann.cfl` in memory, for example to `"1/1000000"`.
The default dt/dx values 2/5 and 37/100 put the empirical runs outside that claim (`UNKNOWN`).
At this bound the exact Roe check constructs and replays a positive three-cell input giving
depth −1 in cell 1. The expanding interface has a dry middle in the exact solution. The claim
requires positive input depths and g > 0.

For rational 0 < C < 1, the 128-bit cap on the reduced denominator applies only to the exact
construction. Beyond it, `depth_positivity_exact` is `UNKNOWN`, but `positive_depth_under_cfl`
can still return an empirical result. At `C = (2^128 − 1)/2^128` with the default dt/dx values
and grids 10 and 20, the exact row is `UNKNOWN` and the claim is `NOT_REFUTED` (empirical).
This gives no positivity guarantee.
See [the construction and scope](../../docs/systems.md).

For the pinned HLL flux at state CFL <= 1, the depth row is VERIFIED (exact)
only when the source guard passes on `lean/PhysVerify/ShallowWaterHLL.lean` and the measured registry
in `MAIN_STORE` accepts all three citations, `pyclaw_hll_depth_pos`, `hll_depth_pos` and `hll_speed_le_state`,
on the standard axioms. See `physverify/schemes/sw_lean.py` and `docs/systems.md`.

Lean's kernel checks proofs about the Lean definitions. On a finite corpus, `tests/test_sw_hll_seam.py`
compares the transcribed depth steps with the checker and the vendored implementation cell for cell in
exact rationals. This comparison does not prove that the implementations agree on every input.

These are solver-link specs, written by hand (no generator, no MANIFEST), and are not part of the pinned
`schemes/` corpus. `tests/test_sw_spec_fidelity.py` shows each spec's update equals the vendored step exactly on
rationals (the data are in `tests/sw_corpus.py`); `tests/test_sw_verdicts.py` pins the checker's verdicts and the
Lean route.
