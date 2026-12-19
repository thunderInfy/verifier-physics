# Periodic advection with the adjusted time step

[Adjusted.lean](Adjusted.lean) proves the same normalized error bounds as
[the even-grid result](README.md) for **every n ≥ 2**. At speed one, let
h = 1/n and T = 1/4. The nominal ratio 1/2 sets the proposed time step.
In real arithmetic the combined study then uses

```text
k  = max(1, ceil(T / ((1/2) h) − 10⁻⁹)) = (n+1) div 2
Δt = T/k                 k Δt = T
ν  = Δt/h = n/(4k)       1/3 ≤ ν ≤ 1/2.
```

In namespace `PeriodicAdjusted`, `steps_eq` follows by bounding n/2 between
k − 1/2 and k for the proposed integer k. Subtracting 10⁻⁹ leaves the
argument strictly above k − 1 and at most k. Theorems `steps_pos`,
`dt_pos`, `final_time`, `ratio_eq`, `displacement` and `grid_bounds` certify
the remaining arithmetic.
At n = 25, `grid25` gives 13 steps and ν = 25/52. On every even grid
`even_grid` gives n/2 steps and ν = 1/2, including 50, 100, 200 and 400.

## What the rate measures

`Rate F f p C` starts at f(i/n) and iterates `advance` k times with
periodic neighbors. Each step recomputes u − ν(F(u,r) − F(l,u)) with
the flux evaluated at ν. For the final row minus f(i/n − 1/4),
`Accuracy` gives both inequalities

```text
(∑ᵢ eᵢ²) / n  ≤ C² / n^(2p)
(∑ᵢ |eᵢ|) / n ≤ C  / n^p.
```

For f(x) = sin(2πx), the following theorems have no hypotheses.

| Scheme | Flux at ν for inputs x, y | d | p | C | Theorem |
|---|---|---:|---:|---:|---|
| Lax–Friedrichs | (x+y)/2 − (y−x)/(2ν) | 1 | 1 | 2π² | `lf_sine` |
| Lax–Wendroff | (x+y)/2 − ν(y−x)/2 | ν² | 2 | 4π³/3 | `lw_sine` |
| Upwind | x | ν | 1 | 2π² | `up_sine` |

`lf_scheme`, `lw_scheme` and `up_scheme` identify each flux update with
`PeriodicLinear.T ν d` and establish ν² ≤ d ≤ 1. The LF flux takes
an explicit proof that ν ≠ 0, supplied by `ratio_pos`.

For a 1-periodic profile with `PeriodicError.Remainder f p M` and M ≥ 0,
`profile_rate` gives C = M. The neighbor weights L = (d+ν)/2 and
R = (d−ν)/2 satisfy |L|+|R| ≤ 1. Their moments match translation by
−νh through degree one, and through degree two when d = ν².
The translation remainder costs at most M h^(p+1)/2 since ν^(p+1) ≤ 1/2.
Thus `local_defect` bounds the total defect by (3/2) M h^(p+1).
`sample_defect` uses `PeriodicError.wrap` even when the neighbors coincide.

`grid_rate` works at time kνh for any 0 ≤ ν ≤ 1/2 and 3k ≤ 2n under
the update, stability and moment conditions. By `PeriodicError.transfer`
and `l1_of_energy`, the accumulated bound uses k times the defect,
at most M/n^p. Only translated samples enter the defect estimate.
`profile_rate` substitutes the actual ν and k, giving time 1/4 exactly.
`smooth_rate` uses periodicity and compactness to bound the derivative
of order p+1 for a C^(p+1) profile, then applies `smooth_remainder`.
`sine_rate` uses `sine_remainder` with its explicit constant.

## Archive boundary and offline replay

At `d95dd93238ca7dce9dbd975f4f0ad31a95df5534` the four VERIFIED
`converges_order_p` occurrences in [the archive table](README.md#archived-occurrences)
are theoretical claims at fixed ratio 1/2, with guarantee exact Python only.
The adjusted theorems address a separate question about the real-arithmetic
version of `physverify/schemes/convergence.py`. In `combined`, `_grid`
samples i/n, `_steps` returns the count and adjusted Δt, and the periodic
stencil receives Δt/h. The initial and comparison rows use `exact` at
times 0 and T. The association of these expressions and the flux strings
to Lean is manual. No archived label changes. The proof gives no guarantee
about floating-point execution, Python output, maximum norms or fitted orders.

Run from the repository root with the [existing offline prerequisites](README.md#offline-replay).

```sh
uv run --offline --no-cache --no-project python -B research/periodic-error/adjusted.py
```

The script checks the original files against periodic-error tree
`7e45139b04415bfc54799eeda7fabfcf4ec01e3f` and reuses the unchanged
`replay.py` checks for periodic-linear, historical sources, rows and libraries.
The default prebuilt package directories and absolute `LEAN_PATH` override
are unchanged. Each checked example also gets an explicit adjusted type check,
including both Lax–Wendroff occurrences. One pinned Lean module runs with
`-j1 -DwarningAsError=true`. All 40 earlier and 22 new named axiom reports
must use only `propext`, `Classical.choice` and `Quot.sound`.
