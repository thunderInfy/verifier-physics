# From physical cells to the first periodic PyClaw step

For either pinned Python solver, **every** padded column p at the first
Riemann call is `Q[:,p] = q[(p−2) mod N]`, for 0 ≤ p < N+4 and N ≥ 1.
Q is `self.qbc` and q[k] the original (depth, momentum) column.
For N = 1 the conclusion needs two fills.

## Path and assumptions

Take one serial 1D patch with consistent grid metadata, N cells, both
boundary flags true, and `solution.state is solution.states[0]`.
Use `ClawSolver1D`, two ghosts per side, both q boundaries `BC.periodic`,
`kernel_language='Python'`, order 1, two equations and waves, valid
limiters, `aux=None`, `index_capa=-1`, no callbacks or source. Supply
initialized (2,N) data with positive depths, arbitrary real momenta,
common `grav=g>0`, `efix=False` and either `shallow_roe_1D` or
`shallow_hll_1D`. Keep state and padded storage undisturbed between
fresh setup and the first `step_hyperbolic`. Use its dt ≥ 0 and dx > 0.

Assume ordinary Python and NumPy dispatch without interference, real
arithmetic and reductions, successful allocation of distinct writable
entries, and views for basic slices and `rollaxis(a,1,1)`. Assume each
slice assignment reads all source values before writing, even on overlap.

## Two fills by inspection

[Classic setup](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L195)
calls the [serial no-op](../../physverify/solvers/vendor/clawpack/pyclaw/state.py#L233)
`set_num_ghost`. The CFL settings check also does nothing (148).
Limiter expansion succeeds (162–171). Python in 1D skips Fortran setup
and the multidimensional error.
[Allocation](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L341)
creates a zeroed (2,N+4) Q and (0,N+4) aux storage, then calls
`_apply_bcs` once. Base setup just sets the flag (line 300).
If reached via [step](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L123),
dt selection and CFL reset precede the hyperbolic call, with no source.
[The first step](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L289)
calls `_apply_bcs` again on the same buffer. The Python branch passes
`Q[:,:-1]` and `Q[:,1:]` to `rp` at line 328 before either update.

Each [fill](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L371)
first calls [get_qbc_from_q](../../physverify/solvers/vendor/clawpack/pyclaw/state.py#L271),
which in 1D writes only `Q[:,2:N+2]` and returns Q. With zero aux rows,
dimension 0 handles only q. Both boundary guards pass. Lines 400 and
430 skip a periodic side only if the opposite flag is false. With just
one true flag both ends would stay zero. With both true, the
[lower](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L461)
and [upper](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L502)
periodic branches write both rows in this order.

    Q[:,0:2]     = Q[:,N:N+2]     # source -4:-2
    Q[:,N+2:N+4] = Q[:,2:4]

- **N ≥ 2.** Both sources are physical. They give q[N−2], q[N−1]
  and q[0], q[1] on each fill, including N = 2 where the sources coincide.
- **N = 1.** Write A = q[0] and Z = (0,0). For old inner ghosts L,R
  the interior copy leaves `[*,L,A,R,*]`. The overlapping stores copy
  columns (1,2) to (0,1) and (2,3) to (3,4), giving `[L,A,A,A,R]`.
  Setup therefore leaves **[Z,A,A,A,Z]**. The next interior copy
  preserves the inner ghosts, so the second fill gives `[A,A,A,A,A]`.

Thus all N+3 adjacent pairs have positive input depths, even the unused pair.

## Which speeds count?

Number physical faces by their left cell k, taking physical indices modulo N.
Riemann column j uses padded columns (j,j+1), hence face k = (j−2) mod N.
The source check and projection argument in [COLUMNS.md](COLUMNS.md)
give the same speeds and fluctuations as a singleton solve at that face,
with fresh outputs unaffected by subsequent Q writes.

[STEP_INDEX.md](STEP_INDEX.md) checks the source and slice bounds
with LL = 1, UL = N+3. With no capacity, every dtdx entry is λ = dt/dx
([classic lines 311–317](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L311)).
For each wave w the [local loop](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L347)
takes maxima of `dtdx[j+1] s[w,j]` and `−dtdx[j] s[w,j]` over the same
j = 0,…,N+1. Columns 2,…,N+1 cover all N faces once. Columns 0,1 add
faces −2,−1 modulo N. Column 0 updates only ghosts but counts here.
Thus N = 1 uses faces (0,0,0) and N = 2 uses (0,1,0,1).
The last solve j = N+2 (face 0) contributes to neither the reduction
nor the update.

The two signs give λ|s| since λ ≥ 0. Neither duplicates nor the initial
zero change the maximum. The [argument to `update_global_max`](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L384) is

    cfl = λ max_{0 ≤ k < N, w = 0,1} |s_w(q[k], q[k+1])|.

**Why unchanged data matter.** At N = 1, g = 1 and zero momentum,
change depth 49 to 1 after setup. The second fill gives depths
[49,1,1,1,49]. At j = 0 the [Roe mean sound speed](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py#L69)
is 5 and the [HLL minimum](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py#L126)
is −7. The local maxima of absolute speeds are 5 and 7 respectively,
although the physical self-pair gives 1 for both.

## First physical update

Order 1 skips the correction. After the local CFL is reported,
[copyback](../../physverify/solvers/vendor/clawpack/pyclaw/state.py#L245)
sets `state.q` to the interior view. For padded i = k+2 the checked
writes use apdq at j = k+1 and amdq at j = k+2, both from the old Q.
[SYMBOLIC_LINK.md](SYMBOLIC_LINK.md) gives the exact symbolic singleton
identities apdq(L,R) = f(R) − F(L,R) and amdq(L,R) = F(L,R) − f(L).
Cancelling the physical flux f(q[k]) gives the following update for both
components with the corresponding parsed numerical flux F.

    q′[k] = q[k] − λ (apdq(q[k−1],q[k]) + amdq(q[k],q[k+1]))
          = q[k] − λ (F(q[k],q[k+1]) − F(q[k−1],q[k])).

Thus q′ = q at N = 1. At N = 2 the two faces have opposite orientations.
The fill, CFL and composition arguments are by hand. They imply nothing
about user-script identification, global CFL history, acceptance, later
steps, binary64 or Lean.

## Offline sanity check

```sh
UV_OFFLINE=1 OPENBLAS_NUM_THREADS=1 uv run --frozen python -B research/milestone-sw/periodic_step.py
```

[periodic_step.py](periodic_step.py) uses the [hash-checking exact bridge](../../physverify/solvers/pyclaw_step.py)
and [roe_cfl.py](roe_cfl.py) for rational roots and parsed updates.
It checks both rows after setup and at solve entry, compares speeds and
all four signed reduction inputs with a separate solve on N physical
pairs, captures the local argument and compares h,m with [spec replay](../../physverify/schemes/replay.py#L133).
All ten cases passed with g = 1, depths drawn from {1,49}, dx = 2/3 and
rational velocities. At dt = 1/30 the local values were as follows.

| Solver | N = 1 | N = 2 | N = 3 | N = 6 |
|---|---|---|---|---|
| Roe | 1/12 | 299/960 | 201/640 | 267/560 |
| HLL | 1/12 | 17/40 | 17/40 | 23/40 |

Both N = 3 runs at dt = 0 gave zero. The replay checks only these examples.
