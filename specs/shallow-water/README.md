# Order-1 shallow-water specs (hand-written)

PyClaw's classic order-1 step for the shallow-water equations q = (h, m), f = (m, m^2/h + g h^2/2), with the two
Python Riemann solvers of `riemann/shallow_1D_py.py` (efix off), written as `scheme.numerical_flux` in hL, mL, hR, mR:
F = f(qL) + sum_p min(s_p, 0) W_p, with W_p and s_p the solver's waves and speeds.

- `shallow-water-hll-order1.json`: `shallow_hll_1D`, HLL with Einfeldt's speeds
  s1 = min(ubar - cbar, uL - cL), s2 = max(ubar + cbar, uR + cR) (Roe averages ubar, cbar = sqrt(g (hL + hR)/2)).
- `broken-shallow-water-roe-order1.json`: `shallow_roe_1D`, Roe's linearised solver. Its `name` states the
  witness R3 of `research/milestone-sw/SCOPE.md`: h = (49, 289, 961, 289), u = (-155/2, -155/2, 31/2, 0) on a
  periodic grid, dt/dx = 2/189 (state CFL 1), gives h_1 = -121/400 after one step.

Both claim `positive_depth_under_cfl` with `claims.riemann.cfl = "1"`. For lam = dt/dx, the verifier uses
the state CFL, `lam * max_j (|u_j| + sqrt(g h_j))`. On N ≥ 1 physical periodic faces the wave CFL is
`nu = lam * max_{0 ≤ k < N, p} |s_p(q[k], q[k+1])|` over both waves p, with indices modulo N
(SCOPE.md gap 4). In real arithmetic with positive input depths, g > 0 and lam > 0, the HLL
wave CFL equals the state CFL and the Roe wave CFL is at most the state CFL.
On a three-cell stencil, the HLL wave CFL over the central cell's two faces is
at most the three-state CFL and can be strictly smaller. For both schemes, state CFL ≤ 1 implies
wave CFL ≤ 1. The specs allow any positive g (`pde.parameters.g = "positive"`). The Riemann data
and the exact grid cases use g = 1 (`claims.riemann.g = "1"`).

On the first serial order-1 periodic Python step with two ghosts per side, PyClaw solves N+3
Riemann pairs numbered from j = 0. The local CFL passed to `update_global_max` uses j = 0,…,N+1.
Pair j = 0 updates only ghosts. Both the reduction and the order-1 update omit j = N+2.
[PERIODIC_STEP.md](../../research/milestone-sw/PERIODIC_STEP.md) shows by hand that under
its other assumptions, keeping the data and buffer undisturbed after fresh setup suffices
for the local CFL to equal nu. The two fills make j = 0,1 duplicates of physical faces.
The mathematical HLL equality needs no setup assumption.

Roe is REFUTED (exact). The checker replays the supplied R3 witness through the spec's own update
and recovers the negative depth above.

For a smaller bound, change only `claims.riemann.cfl` in memory, for example to `"1/1000000"`.
The default dt/dx values 2/5 and 37/100 put the empirical runs outside that claim (`UNKNOWN`).
At this bound the exact Roe check constructs and replays a three-cell input giving depth −1 in cell 1.
Throughout this family all three input depths are positive and g > 0, as the claim requires.
The exact Riemann solution at the expanding interface has a dry middle.

For rational 0 < C < 1 the exact Roe search tries up to 52 pairs starting with (7,5).
It stops at the first pair within the bound and replays the spec update once. If all 52
miss, `depth_positivity_exact` reports `UNKNOWN` due to the candidate budget. This gives
no positivity guarantee. The checker's general input and printing limits still apply.

For example, set only `claims.riemann.cfl` to the rational string for `C = (2^128 − 1)/2^128`.
With the default dt/dx values and grids 10 and 20, the empirical `depth_positivity` row
remains `NOT_REFUTED`. The exact row now replays (7,5) at dt/dx = 1/360 and finds depth −1.
The named claim `positive_depth_under_cfl` is therefore `REFUTED` (exact). At `C = 1/2^128`
the 52nd pair gives an exact refutation. At `C = 1/10^600` the search exhausts its budget.
See [the construction and scope](../../docs/systems.md).

For the pinned HLL flux, VERIFIED (exact) covers one step in real arithmetic. With positive input depths,
g > 0, lam > 0 and state CFL ≤ 1, every updated depth is strictly positive. This theorem does not guarantee
strict positivity of the rounded binary64 update. In [one binary64 replay](../../research/milestone-sw/HLL_FLOAT.md)
on the documented build, PyClaw accepted an HLL step at extreme velocity and depth ratio
and returned zero depth in a cell whose depth stayed positive in real arithmetic.

The depth row is VERIFIED only when the source guard passes on `lean/PhysVerify/ShallowWaterHLL.lean`
and the measured registry in `MAIN_STORE` accepts all three citations, `pyclaw_hll_depth_pos`,
`hll_depth_pos` and `hll_speed_le_state`, on the standard axioms.
See `physverify/schemes/sw_lean.py` and `docs/systems.md`.

Lean's kernel checks proofs about the Lean definitions. On a finite corpus, `tests/test_sw_hll_seam.py`
compares the transcribed depth steps with the checker and the vendored implementation cell for cell in
exact rationals. `tests/test_sw_spec_fidelity.py` compares each spec's update with the vendored step
on exact inputs from `tests/sw_corpus.py` and constructed stencils. These tests support correspondence
with the solver only on the cases checked. `tests/test_sw_verdicts.py` pins the checker's verdicts and
the Lean route.

These are solver-link specs, written by hand (no generator, no MANIFEST), and are not part of the pinned
`schemes/` corpus.

## Check one Riemann interface

From the repository root, run either command.

```sh
uv run python -m physverify.solvers.sw_interface specs/shallow-water/broken-shallow-water-roe-order1.json
uv run python -m physverify.solvers.sw_interface specs/shallow-water/shallow-water-hll-order1.json
```

The Python API is `physverify.solvers.sw_interface.check(spec_bytes)`. Supply the original file bytes.
The wheel includes the vendored Clawpack 5.15.0 source and manifest. You supply the spec. Its SHA-256
selects the solver, so even whitespace edits give `UNRESOLVED`. The CLI prints JSON and exits 0 for
`PASS`, 3 for `UNRESOLVED` or 2 for a usage error. An unmatched identity leaves the question open.

For one symbolic column with real hL, hR, g > 0, arbitrary real momenta, grav=g and efix=False,
`PASS` requires seven matches for **each** of h and m. The waves sum to R−L, speed-weighted waves
sum to f(R)−f(L), and returned amdq and apdq match their respective negative and positive speed
splits. Their sum must equal f(R)−f(L). The checker independently compares f(L)+amdq and f(R)−apdq
with the parsed numerical flux F. It trusts Python execution, NumPy object operations, the symbolic
shim and exact algebra. It checks no whole step, indexing, boundaries, run coverage, CFL, binary64
behavior, depth positivity or Lean correspondence. The separate Roe depth refutation still applies.
