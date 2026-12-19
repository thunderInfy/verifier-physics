# Periodic advection error rates

`Error.lean` proves the following bounds in real arithmetic for every even
n ≥ 2. The initial row samples f at i/n for i in `Fin n`. Each of the n/2
simultaneous steps uses Δx = 1/n, Δt = 1/(2n) and periodic neighbors.
For speed one, let e be the final numerical row minus f(i/n − 1/4).
The proposition `PeriodicError.Rate F f p C` gives both inequalities

```text
(∑ᵢ eᵢ²) / n   ≤ C² / n^(2p)
(∑ᵢ |eᵢ|) / n  ≤ C  / n^p.
```

Thus the normalized discrete ℓ² and L¹ orders are at least p.
For f(x) = sin(2πx) the following theorems have no hypotheses.

| Scheme | Numerical flux F(x,y) at λ = 1/2 | d | p | C | Theorem |
|---|---|---:|---:|---:|---|
| Lax–Friedrichs | (x+y)/2 − (y−x) | 1 | 1 | 2π² | `lf_sine` |
| Lax–Wendroff | (x+y)/2 − (y−x)/4 | 1/4 | 2 | 4π³/3 | `lw_sine` |
| Upwind | x | 1/2 | 1 | 2π² | `up_sine` |

## Proof and profile hypotheses

* `advance` evaluates the flux difference update at λ = 1/2. The three
  update identities in [PeriodicLinear](../periodic-linear/README.md)
  identify it with `step (1/2) d`. The LF denominator is nonzero.
  The three values satisfy 1/4 ≤ d ≤ 1, hence `contractive_of_bounds`
  applies.
* `transfer` works for any contractive `step ν d` and reference rows rⱼ.
  Starting at r₀, suppose `|step(r j) i − r (j+1) i| ≤ δ` for all i and j < k,
  with δ ≥ 0. By linearity the next error is the step of the previous
  error plus the reference defect. Finite Cauchy–Schwarz
  (`l1_of_energy`) bounds the cross term by 2δnB when the stepped
  error has energy at most nB². The new energy is at most n(B+δ)².
  Induction gives n(kδ)² and `transfer_l1` gives an absolute sum at
  most nkδ. No hypothesis estimates the numerical trajectory.
* For `lf_rate` and `up_rate` take p = 1, and for `lw_rate` take p = 2.
  Assume f is 1-periodic and `Remainder f p M` holds for M ≥ 0.
  At each real x there must be coefficients a, b such that for every
  real h, |f(x+h) − f(x) − ah − bh²| ≤ M|h|^(p+1), with b = 0 for p = 1.
  The neighbor weights L = (d+1/2)/2 and R = (d−1/2)/2 have
  R−L = −1/2 and L+R = d. The stencil reproduces the affine terms at
  offset −h/2, and also the quadratic term when d = 1/4.
  Since |L|+|R| ≤ 1, `local_defect` bounds the remaining error by
  2Mh^(p+1) for h ≥ 0.
* `wrap` and `sample_defect` apply this calculation across the periodic
  seam, including n = 2. With h = 1/n and k = n/2, `aligned` gives
  kΔt = 1/4 exactly and `profile_rate` gives C = M.
* For p ∈ {1, 2}, `smooth_remainder` uses Mathlib's Taylor theorem
  for C^(p+1) profiles with |f^(p+1)| ≤ K, giving M = K/(p+1)!.
  `smooth_rate` obtains a uniform bound by periodicity of the derivative
  and compactness of [0,1]. For the sine, `sine_remainder` proves the
  explicit choice K = (2π)^(p+1) by differentiating the scaled sine.

## Archived occurrences

At `d95dd93238ca7dce9dbd975f4f0ad31a95df5534`, the 107 units in
`papers/scheme-claims/lean_measured_b2cafbe.json` contain 278 claims.
Exactly four of the 17 `converges_order_p` occurrences are VERIFIED
with guarantee `exact` (exact Python only). Indices are zero-based
within each unit's claims array.

| Archive key | Index | Theorem |
|---|---:|---|
| `schemes/advection-lax-friedrichs.json` | 3 | `lf_sine` |
| `schemes/advection-lax-wendroff.json` | 2 | `lw_sine` |
| `benchmark/scheme-claims ["../../schemes/advection-lax-wendroff.json", {}]` | 1 | `lw_sine` |
| `benchmark/scheme-claims ["../../schemes/advection-upwind.json", {"claims": {"order": {"combined": 1}}}]` | 0 | `up_sine` |

The association is manual. Each spec has physical flux `a*u` with
a = 1 and the unit-amplitude `advection-sine` problem with speed 1.
Substitution into the numerical flux strings gives the table above.
The combined order equals the claimed consistency order, and ν = aλ = 1/2
lies inside [−1,1] for LF and LW and [0,1] for upwind. As in
`physverify/schemes/bench.py`, the upwind override replaces the whole
order dictionary. Direct upwind includes space and time studies, and
another override requests only those studies. Both have archived
NOT_REFUTED, empirical labels. The archived results remain unchanged.

The exact route in `claims.py` uses truncation order, von Neumann stability
and the scope check in `linear.py`. The Lean argument proves the bounds
directly. The separate empirical check in `convergence.py` uses a periodic
unit grid, `np.roll`, and default sizes 25, 50, 100, 200, 400.
It sets the step count to max(1, ceil(T/(λΔx) − 10⁻⁹)) and then uses
T divided by that count. In real arithmetic the four even sizes align.
At 25 the count is 13 and the effective ratio is 25/52, outside the
fixed-ratio theorem. The proof makes no claim about floating-point
execution, fitted orders, maximum norms, or sharp lower bounds.

## Offline replay

Run from the repository root with local history including the reference
revision, collection and retry commits (`1d73a80`, `b2cafbe`) and the
unchanged periodic-linear tree `165eb6c539ee118c466b88c76b2ee0238379e8ab`.

```sh
uv run --offline --no-cache --no-project python -B research/periodic-error/replay.py
```

Use an installed elan toolchain for Lean 4.30.0-rc1 and prebuilt packages,
including Mathlib at `f369f66ea08e49c46a2fffaceb6699e6bef11555`.
The default is `lean/.lake/packages/*/.lake/build/lib/lean`. Alternatively,
set `LEAN_PATH` to a path-separated list of absolute prebuilt library
directories with the same layout. The replay reuses the earlier library
checks and trusts the compiled modules.

The script checks the input bytes across the three revisions, claim
positions, overrides, options, labels, assurance counts and selected
Python source expressions. These checks and the formula mapping are
outside Lean. It assembles imports first, includes the earlier source
unchanged, and appends the new proofs and one type check per occurrence.
It runs one module with `lean -j1 -DwarningAsError=true --stdin` and checks
40 named axiom reports against `propext`, `Classical.choice` and
`Quot.sound`.
