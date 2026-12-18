# Do the pinned Roe and HLL fluctuations implement the parsed fluxes?

**Yes, for both depth and momentum in real arithmetic**, conditional on the
symbolic execution and algebra below. At one interface let `L=(hL,mL)`,
`R=(hR,mR)`, with `hL,hR,g > 0` and arbitrary real momenta. Supply
`grav=g` and `efix=False`. With `f` the parsed PDE flux and `F` the parsed
numerical flux, [symbolic_link.py](symbolic_link.py) checks

    f(L) + amdq = F(L,R) = f(R) − apdq.

The two comparisons use the two returned arrays independently. This closes
the expression comparison left open in [FLUX_PROBE.md](FLUX_PROBE.md).
The step indexing below is by inspection. No CFL or wet middle state
assumption enters the identities.

## Reproduction and result

Run from the repository root. The run here used Python 3.12.15 and NumPy
2.5.5 and exited 0. Only project dependencies are needed.

```sh
UV_OFFLINE=1 OPENBLAS_NUM_THREADS=1 taskset -c 0 uv run --frozen python -B research/milestone-sw/symbolic_link.py
```

Each entry lists the components that passed. The checks use the actual
files in [specs/shallow-water](../../specs/shallow-water/).

| Spec | ΣW = R−L | ΣsW = Δf | amdq split | apdq split | amdq+apdq = Δf | left flux | right flux |
|---|---|---|---|---|---|---|---|
| broken-shallow-water-roe-order1.json | h,m | h,m | h,m | h,m | h,m | h,m | h,m |
| shallow-water-hll-order1.json | h,m | h,m | h,m | h,m | h,m | h,m | h,m |

Here Δf = f(R)−f(L). The Roe file's depth counterexample concerns a separate
positivity claim. The computation uses no sampled states, including for the
choice of extrema. The finite grid replays in `tests/test_sw_spec_fidelity.py`
exercise other parts of the implementation.

## What runs

[pyclaw_step._exec](../../physverify/solvers/pyclaw_step.py) compiles the
unedited [shallow_1D_py.py](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py)
after `vendored_source` checks the bytes against [PINS.json](../../physverify/solvers/vendor/clawpack/PINS.json)
(v5.15.0, SHA-256 `e49b57ac99af993b6aec3ae734d8d675fdfe1437fa631e38daf2bce4b89c741c`).
The functions themselves compute the speeds and waves (Roe 60–85, HLL
115–155) and both fluctuations (87–97 and 157–165). The printed formulas
play no part in the comparison. See [PRINTED.md](PRINTED.md) for differences.

- The inputs are two 2×1 NumPy object arrays and a symbolic gravity.
  A scalar operation builds an unsimplified `expr.E` tree. The sole float
  multiplier, 0.5, becomes the exact fraction 1/2. NumPy handles slicing,
  assignment and elementwise arithmetic. Empty object slots start as
  `None`, zeros as symbolic zeros. All returned shapes and scalar types
  are checked.
- The import shim provides only empty, zeros, sqrt and axis-0 min/max.
  For two or four rows in a single column it pairs adjacent rows, then
  pairs the results. This groups the real extrema exactly as in these specs.
  `expr.piecewise` writes min/max as (x+y ∓ √((x−y)²))/2. No symbolic
  comparison is evaluated. No sorting or deletion of speed candidates is needed.
- A syntax guard on each selected function restricts calls, operators and
  control flow. The only conditional tests the fixed `efix` flag. The loops
  range over equation and wave counts, both constant 2 by inspection
  (31–32 and 116–117). Scalar truth tests and comparisons raise. This guard
  is specific to the inspected source. It cannot certify arbitrary Python,
  the module environment, or all array shapes and aliasing patterns.

## Domain before cancellation

On the source path each square root must match a known tree and each
division must pass a sign check as it executes. Write a = √hL, b = √hR,
C = √(g(hL+hR)/2). The roots a, b, C and √(g hJ) for J = L,R are strictly
positive. The divisors hL, hR, a, b, a+b and C are therefore positive.
The extremum encoding adds only roots of squares and division by 2.

For each JSON input, [systems.read](../../physverify/schemes/systems.py#L56)
supplies both `flux` and `nf`. We require the shallow-water domain and state
order with `sw_flux._in_scope`, run [sw_flux._audit](../../physverify/schemes/sw_flux.py)
on the expanded trees, and require the parsed PDE trees to match
`systems.SW_FLUX` (m, m²/h + g h²/2). The audit visits all children even
under zero factors and inside extrema. It checks the allowed variables,
every radicand and every divisor, including h in the PDE, 2C in Roe and
the HLL speed difference. No value from the example data fixes g.

Both paths use `sw_flux._gap` for that difference. The minimum contains
U−C and the maximum contains U+C with identical U and positive C in each
tree pair. Here U = (mL/a + mR/b)/(a+b). Thus s₁−s₂ ≤ −2C < 0, including
at ties within either extremum. No individual speed must be nonzero.

## Equality check

1. In each component reconstruct the two accumulations from the **returned**
   waves and speeds, starting at zero in family order. Require structural
   equality to the traced amdq and apdq trees with weights min(s,0) and
   max(s,0) respectively.
2. For the other five identities in the table substitute hL = a², hR = b²
   and g = 2C²/(a²+b²). This last divisor is positive. Every admissible
   input has these coordinates. The root table identifies the two exact
   spellings of C, √((0.5g)(hL+hR)) and √(g(hL+hR)/2). The local sound
   speeds can remain independent symbols since no relation for them is needed.
3. Recognize extrema only by matching the complete `piecewise` expansion.
   Recursively normalize operands. Replace max(x,0) by x−min(x,0) and give
   each remaining (operation, ordered operand pair) a fresh symbol shared
   across both sides. Input names cannot collide with these symbols.
4. [defined._nf](../../physverify/defined.py) forms a rational function of
   the resulting symbols by exact polynomial arithmetic over fractions.
   Require a nonzero denominator polynomial and an identically zero
   numerator for each difference. The domain checks justify clearing
   denominators at every actual input. Since the identities hold formally,
   they still hold on substituting the true extrema and roots. A failed
   match alone would leave equality undecided.

## Controls in memory

- Roe uses √(g hL) in place of C. HLL uses the minimum and maximum of
  **both** local pairs uJ±√(g hJ), uJ = mJ/hJ. These variants pass the
  domain audit. For each solver both flux comparisons lose the match in
  both components. All source-only identities still pass.
- The exact HLL edit in the fidelity test drops the Roe pair, leaving
  only left candidates for the minimum and right ones for the maximum.
  The audit refuses it before algebra. Indeed with unit depths and gravity,
  mL = 1 and mR = −1, both speeds are zero. This is why the preceding
  control also tests a changed HLL flux with a guaranteed gap.
- Copy the returned apdq depth entry into just its momentum slot. For
  each solver only the momentum apdq split, balance and right flux fail.
  The left comparison still passes for both components.

## From interfaces to a cell, by inspection

[STEP_INDEX.md](STEP_INDEX.md) describes a separate conditional check of
the pinned source and slice indices for every N ≥ 1.

`symbolic_link.py` hash-checks [classic/solver.py](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py)
and [state.py](../../physverify/solvers/vendor/clawpack/pyclaw/state.py).
In the Python kernel without capacity, lines 304–328 of the former set
λ = dt/dx and solve on adjacent columns before updating any cell.
By inspection the two Riemann functions operate columnwise, including
their reductions over rows. With two ghost cells (78), each physical
column i lies in both slices at 338–344. It receives apdq from interface
index i−1 and amdq from index i. At order 1 the correction at 354–380
is skipped. Line 385 and state.py 239–247 retain the physical cells.
With no sources and the same input stencil, componentwise,

    qᵢ' = qᵢ − λ (apdq(qᵢ₋₁,qᵢ) + amdq(qᵢ,qᵢ₊₁))
        = qᵢ − λ ((f(qᵢ) − F(qᵢ₋₁,qᵢ)) + (F(qᵢ,qᵢ₊₁) − f(qᵢ)))
        = qᵢ − λ (F(qᵢ,qᵢ₊₁) − F(qᵢ₋₁,qᵢ)).

`sw_flux._interfaces` checks this final shifted form against both parsed
updates (`systems.py` 68–72). The probe trusts Python and NumPy dispatch,
the shim, parser, shared extremum encoding, sign rules and polynomial
normalizer. It neither executes the classic step nor verifies boundary
fills, run configuration, CFL acceptance, binary64 behavior or correspondence
with Lean. It changes no production verdict.
