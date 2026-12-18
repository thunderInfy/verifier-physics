# Which interfaces reach each order-1 cell?

For every integer N ≥ 1, let i be a **padded** physical column, 2 ≤ i < N+2.
Write Q for the two rows of input after ghost preparation and λ = dt/dx.
[step_index.py](step_index.py) checks that output column i−2 receives, in each row,

    Qᵢ − λ apdq(Qᵢ₋₁,Qᵢ) − λ amdq(Qᵢ,Qᵢ₊₁).

Both pairs use the old Q. The result is conditional on the path, shapes and
array semantics below. It supplies the indexing argument in
[SYMBOLIC_LINK.md](SYMBOLIC_LINK.md) independently of that probe.

Run from the repository root with the locked development dependencies.

```sh
UV_OFFLINE=1 uv run --frozen python -B research/milestone-sw/step_index.py
```

The run exited 0 with Python 3.12.15 and Z3 5.4.1. All index obligations
passed and the six in-memory controls were rejected for the expected reasons.

## What binds the check to the source

[`vendored_source`](../../physverify/solvers/clawpack.py#L97) checks both files
against [PINS.json](../../physverify/solvers/vendor/clawpack/PINS.json).
The script matches the parsed methods apart from docstrings and suites
skipped under the stated assumptions. The patterns fix
statement order, call arguments, bindings, guards, operators and loop rows.
The placeholders capture actual AST nodes, including both fluctuation names,
the allocation size, LL, UL and each column slice. Extra statements on the
selected path fail the match.

- [ClawSolver1D.step_hyperbolic](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L279)
  binds `state` to `solution.states[0]`, `grid` to its grid and `q` to
  `self.qbc`. The zero vector `dtdx` gets one scalar addition of
  `self.dt / grid.delta[0]`. The two overlapping views of q go to one
  `self.rp` call before either subtraction. Its third and fourth returns
  bind `amdq` and `apdq`. In `range(num_eqn)` both writes use the same m
  for destination and fluctuation. The second subtraction sees the first
  result wherever they overlap. The order-2 correction is skipped.
- The same state receives `num_ghost` and `self.qbc` in
  [State.set_q_from_qbc](../../physverify/solvers/vendor/clawpack/pyclaw/state.py#L239).
  It assigns the physical slice to `self.q`, a view under basic slicing.
  For optional auxiliary data the script checks both input slices and the
  corresponding 1D setter as well.

## Index argument

Column ranges are half-open. On an axis of length D, a unit-stride slice
defaults to start 0 and stop D. A negative endpoint b becomes D+b. Python then
clips to [0,D]. The script checks that clipping changes no adjusted bound,
that every slice is nonempty and in bounds, and that paired lengths agree
without broadcasting. In particular `:-1` on Q stops at N+3 and
`num_ghost:-num_ghost` stops at N+2. The fluctuation and speed arrays have
only N+3 columns, one per Riemann pair.

| Use | Storage length | Columns | Count |
|---|---|---|---|
| Left and right Riemann inputs | N+4 | [0,N+3) and [1,N+4) | N+3 each |
| First q and dtdx slices | N+4 | [1,N+3) | N+2 |
| Second q and dtdx slices | N+4 | [0,N+2) | N+2 |
| apdq and amdq, also both speed slices | N+3 | [0,N+2) | N+2 each |
| Physical copyback | N+4 | [2,N+2) | N |

The extracted limits give LL = 1 and UL = N+3. For each write separately,
the checker requires its target to contain every physical i. At relative
position i−target.start, the scale index must be i. Adding that position
to the fluctuation start gives j. The two input columns at j must be
(i−1,i) for apdq and (i,i+1) for amdq. Alignment and bounds also hold
across each entire target. Ghost 0 receives only amdq, 1 receives both,
N+2 only apdq and N+3 neither. The last Riemann column N+2 goes unused.
The CFL loop pairs the same dtdx slices with the speed slices in the table.

The checker translates the captured integer expressions to linear integer
arithmetic with conditionals. For each obligation it asks Z3 for a violating
length and, where relevant, column. Only unsatisfiability passes, separately
for N = 1, N = 2 and the unbounded range N ≥ 3. At N = 1 the targets are
[1,4) and [0,3), so the sole physical column 2 uses interfaces (1,2).
At N = 2 they are [1,5) and [0,4), so columns 2 and 3 use (1,2) and (2,3).
The N = 1 result assumes an already filled array with two ghost cells per
side. Setup alone does not establish that the ghosts have been filled.

## Assumptions and composition

Assume ordinary Python and NumPy dispatch on this 1D Python path, order 1,
two ghost cells per side, no capacity or source, matching grid metadata,
dx > 0 and real arithmetic. Assume two equations, two waves, ordinary
writable storage with distinct entries, Q of shape (2,N+4), and either
no auxiliary data or separate matching padded rows. For J input pairs
assume wave shape (2,2,J), speed and both fluctuations (2,J), and row
and wave counts matching the loop bounds. The Riemann solve must act
columnwise, leave its inputs unchanged and return results independent
of later writes to Q. Other calls must have no interfering side effects.
[COLUMNS.md](COLUMNS.md) checks these Riemann shape, column and storage
assumptions for both pinned shallow-water solves for every J ≥ 1 (here J = N+3).

Assume positive depth in every input column, including all prepared ghosts.
With common positive gravity and `efix=False`, the separate Roe or HLL
identities require no assumption on exact middle states. Substituting
`f(L) + amdq = F(L,R) = f(R) − apdq` cancels the two f(Qᵢ) terms, leaving
`Qᵢ − λ (F(Qᵢ,Qᵢ₊₁) − F(Qᵢ₋₁,Qᵢ))` componentwise. This script checks
neither those identities nor an actual execution. It trusts the AST and
slice interpretation and Z3. Run setup, boundary fills, CFL acceptance,
binary64 behavior and Lean correspondence are outside the check.

## Negative controls

Only edited strings in memory bypass the digest step. Swapping the two
fluctuation uses or shifting the apdq slice right by one preserves lengths
but fails interface alignment at N = 1, i = 2. Shortening all three slices
in the second write by one misses that same physical column. Copying `1:-3` keeps
N columns but starts in a ghost. These are index counterexamples. Inserting
a write to `q[0,2]` between view creation and the solve is instead refused
as unsupported syntax by the exact statement sequence check.

Changing only the first write target to `q[m,LL:9-5*grid.num_cells[0]]`
passes both small cases. Python’s `slice.indices` independently confirms
that the stop is 4 at N = 1 and that −1 on six columns gives 5 at N = 2.
At N = 3 the adjusted stop is 1, so the slice is empty. At N = 4 it is
−3, which Python clips to 0. The checker tests clipping before nonemptiness,
so the N ≥ 3 branch fails the no-clipping check regardless of which
counterexample Z3 returns.
