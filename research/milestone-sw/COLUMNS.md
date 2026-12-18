# Does a batch give the same result column by column?

Yes, for the real formulas of the pinned `shallow_roe_1D` with `efix=False`
and `shallow_hll_1D`. Let L and R be initialized (2,J) arrays of positive
depths and arbitrary real momenta, with one common scalar gravity g > 0.
Fix any integer J ≥ 1 and 0 ≤ k < J. Write P for `x[..., k:k+1]`, applied
to each array in a tuple. For either solve S with the same problem data,

    P S(L,R) = S(P L,P R).

The equality is entrywise and keeps the last axis. The four returns in
order are `wave` (2,2,J), `s` (2,J), `amdq` (2,J) and `apdq` (2,J).

Separately, every read sees initialized entries and all four returns are
fully initialized. Neither input is written. L and R may be overlapping
views of Q, including `Q[:,:-1]` and `Q[:,1:]`. Each output has fresh
storage disjoint from Q and the other outputs. Later writes to Q therefore
cannot change the saved fluctuations.

## Reproduce the structural check

Run [columns.py](columns.py) at the repository root with the locked dependencies.

```sh
UV_OFFLINE=1 OPENBLAS_NUM_THREADS=1 uv run --frozen python -B research/milestone-sw/columns.py
```

The run with Python 3.12.15 exited 0 for both solves and rejected all 13
in-memory controls as expected. [vendored_source](../../physverify/solvers/clawpack.py#L97)
checks [shallow_1D_py.py](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py)
against [PINS.json](../../physverify/solvers/vendor/clawpack/PINS.json#L37)
before parsing (SHA-256 `e49b57ac99af993b6aec3ae734d8d675fdfe1437fa631e38daf2bce4b89c741c`).

The module AST must match the NumPy import, both counts of 2 and the four
plain function headers in order. Only the two selected bodies matter.
After docstrings, the checker accounts for each statement. It fixes
`num_rp = q_l.shape[1]`, HLL's local counts of 2, Roe's exact guard
and raising arm, the shared split block and the return tuple. Roe takes
the else arm. Neither solve consults auxiliary arrays. The intervening
assignments are checked in sequence under the rules below.

## Why the assignments commute with P

Compare the width J and singleton computations after each statement.
Each array has the same leading dimensions in both computations. For
every initialized row (a tuple of leading indices), entry k in the first
equals entry 0 in the second. The inputs satisfy this by definition.
Only the allocation widths differ. No loop bound, data value, branch or
row choice can use `num_rp`.

- The checker stores just the leading dimensions. An empty tuple is a
  vector of J entries, distinct from a scalar. A fresh `empty` starts
  with no ready rows and `zeros` with every row ready and equal to zero.
- A read requires every selected row to be ready. Fixed in-range indices
  and full slices on leading axes pick the same rows in both runs. The
  last axis always survives intact. Negation, arithmetic and square root
  apply to the same operands at the two entries. Binary operands have
  equal shapes or a common scalar operand. A row extremum on axis 0
  sees the same ordered candidates at those entries, including at ties.
- A new array name requires an allocation or a fresh operation result.
  Slice views and bare array references cannot be bound as temporaries.
  A slice assignment requires the exact selected shape, excludes the
  destination from its right side and cannot target either input. Thus
  it establishes the invariant for the entire selection, even on an
  overwrite, and leaves every other row unchanged.

In [Roe](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py#L59)
the whole difference `delta` has two rows. Four separate stores fill the
wave array. In [HLL](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py#L115)
the checker records the four-row `s_index` writes and reductions in order.
Rows 0 and 1 hold the Roe pair, 2 and 3 the left pair at the minimum.
The next two stores replace 2 and 3 with the right pair before the maximum.
The minimum has already been stored in `s[0,:]`. Both speed rows are ready
before either middle-state formula. Both `q_hat` rows are ready before the
whole-array differences fill `wave[:,0,:]` and `wave[:,1,:]`.

## The fixed speed split

The checker requires all four arrays to be ready with their stated shapes
on entry and matches the entire [Roe](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py#L87)
and [HLL](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py#L157)
blocks to `SPLIT`. The following argument covers that literal loop.

A fresh (2,J) zero array binds `s_index`, replacing HLL's earlier scratch
array. The loop visits (m,mw) = (0,0), (0,1), (1,0), (1,1). Each time it
copies speed row mw into row 0. Row 1 stays zero. Thus both axis-0 reductions
read two initialized rows at each column. The minimum and maximum multiply
the same initialized wave row (m,mw). Each `+=` reads a ready fluctuation
row m and adds a pointwise product of width J. The targets are separate
and neither occurs in its product. This preserves the invariant at every
iteration, leaves shapes and storage unchanged and proves the return claim.

## Scope and controls

This argument trusts the pin, Python AST and checker, ordinary Python
bindings and NumPy array semantics interpreted over reals. It assumes
successful allocation, pure scalar operations, fresh results for array
arithmetic and reductions, ordinary basic views and value-copying stores,
with no dispatch overrides or outside interference. Arithmetic definedness
and the singleton flux identities are separate results in
[SYMBOLIC_LINK.md](SYMBOLIC_LINK.md). [STEP_INDEX.md](STEP_INDEX.md) uses
the shapes, projection and storage conclusions with J = N+3.

Only edited strings passed directly to the analyzer bypass the digest.
Each control must fail with its expected class and reason.

- `Violation` reports a failed structural obligation. Reversing R in Roe's
  difference preserves width and is invisible at J = 1. In a batch it
  reads J−1−k instead of k. For example, take g = 1, both left states
  (1,0) and right states (1,0), (1,2). At k = 0 the mean velocity is
  zero and the mean sound speed is one. The altered difference is (0,2),
  giving first-wave depth −1, versus zero in the singleton solve.
  Other edits reduce across columns, use the width as a multiplier,
  omit an initial HLL candidate or a Roe wave row,
  enlarge the speed array, write L or return a view of L.
- `Unsupported` reports a mismatch with the proof's restricted syntax or
  fixed blocks. Controls swap the fluctuation returns, omit an HLL
  replacement, change the split allocation to `empty`, alter a module
  count or introduce `np.copy`. Refusal alone gives no counterexample
  to the projection equality.
