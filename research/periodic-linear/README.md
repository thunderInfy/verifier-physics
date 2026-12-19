# Three-point stability on periodic rows

`Periodic.lean` proves a sharp criterion for constant real coefficients. Write

```text
A = (l − r)/2           B = (l + r)/2 − u
T = u + ν A + d B       E(v) = ∑ᵢ vᵢ²
```

Every stencil with left, center and right weights summing to one has this form.
Take ν equal to the left weight minus the right weight and d equal to their sum
(`of_coefficients`). The simultaneous step reads both neighbors modulo n from
the old row. It preserves the sum (`conservative`).

For **each real pair** ν, d, the following are equivalent
(`fourier_iff`, `contractive_iff`, `fourier_iff_contractive`).

1. For every real θ, `(1 − d + d cos θ)² + (ν sin θ)² ≤ 1`.
2. `ν² ≤ d ≤ 1`.
3. For every n ≥ 1 and every real row on `Fin n`, `E(step v) ≤ E(v)`.

The size quantifier in 3 matters. For instance, every step on a singleton is
the identity. The forward bound includes coincident neighbors at n = 1 and 2.
`iterate_le` bounds the energy after any natural number of steps with the same
parameters by its initial value. This is non-increase, with equality allowed.
It does not assert order preservation or convergence.

## Proof

`symbol_sq` applies T to the real and imaginary parts of the three mode
values at offsets −1, 0, 1. With z = cos θ, the deficit from one is
`(d − ν²)(1 − z²) + d(1 − d)(1 − z)²`. Independently, `dissipation` proves

```text
E(v) − E(step v) = (d − ν²) E(A) + d(1 − d) E(B).
```

Here A and B are evaluated on each old stencil. After expansion the remaining
local terms are a difference of neighboring interface values. They cancel
by the permutation i ↦ i − 1. Both identities give sufficiency directly.

Both converses force `(d − ν²)m + d(1 − d) ≥ 0` for every natural m.

* Choose θ = arccos((m − 1)/(m + 1)). Then `1 − z² = m(1 − z)²` and the
  common square is positive. This starts at z = −1 and approaches 1.
* Use the row of length 2(m + 1) with height at i equal to
  `min(i, 2(m + 1) − i)`. Its slopes are +1 then −1 for m + 1 edges each.
  Only the two corners contribute to E(B), giving 2. The other 2m cells
  each contribute one to E(A). The case m = 0 is the two-cell row.

Taking m = 0 gives d ≤ 1. If d < ν², a natural m larger than
`d(1 − d)/(ν² − d)` contradicts the tests. Thus the periodic criterion is
sharp even without a Fourier decomposition theorem. Outside the respective
intervals below, `signed_growth` and `up_growth` give explicit rows that
gain energy in one step. LF uses [0, 1, 2, 1] and LW and upwind use [0, 1].

## Archived verdicts

The reference revision is `d95dd93238ca7dce9dbd975f4f0ad31a95df5534`.
The table gives zero-based positions in the claims arrays of
`papers/scheme-claims/lean_measured_b2cafbe.json`. VN means
`von_neumann_stable_under_cfl`, small means `stable_for_small_cfl`.

| Unit | VN | Small | d | Exact VN interval | Lean theorems |
|---|---:|---:|---|---|---|
| `schemes/advection-lax-friedrichs.json` | 6 | 7 | 1 | [−1, 1] | `lf_iff`, `lf_small` |
| `schemes/advection-lax-wendroff.json` | 4 | 5 | ν² | [−1, 1] | `lw_iff`, `lw_small` |
| `schemes/advection-upwind.json` | 6 | 7 | ν | [0, 1] | `up_iff`, `up_small` |
| `benchmark/outside ["upwind-advection.json", {}]` | 0 | — | ν | [0, 1] | `up_iff` |

The outside input is under `benchmark/outside/specs/`. Two readings share
the same unmodified VN claim. The override with upper endpoint 2 is separate.
All seven entries retain their archived VERIFIED, exact Python labels.

The translation is manual. In each file the physical flux is `a*u` with
a = 1, so ν = a λ = λ. With x = uL and y = uR the numerical fluxes become

* `lfFlux` = (x + y)/2 − (y − x)/(2λ), for λ ≠ 0
* `lwFlux` = (x + y)/2 − λ(y − x)/2
* `upFlux` = x in both upwind inputs.

Following `physverify/schemes/checks.py`, recompute
`u − λ(F(u,r) − F(l,u))`. The three `*_update` theorems identify these
functions with T on their domains. The signed closed intervals refer to
the polynomial coefficients as in `physverify/schemes/linear.py`. LF at
zero is only the extension (l + r)/2 (`lf_extension_zero`). Its original
flux is undefined there. LW and upwind at zero return u. Each small theorem
gives a positive threshold of 1 and both bounds for every 0 < ν ≤ 1,
corresponding to positive time steps with positive mesh spacing.

## Offline replay

From the repository root run

```sh
uv run --offline --no-project python -B research/periodic-linear/replay.py
```

Use a local Git history containing the reference revision and the store's
collection and retry commits (`1d73a80`, `b2cafbe`). The script uses
`git show` on those objects, checks identical input bytes, unit options,
claim positions, strings, endpoints, guarantees and totals against
`benchmark/sign_cover/ASSURANCE_PIN.md`, then adds a Lean type check per
occurrence. The JSON checks and association to Lean are outside the proof.
There is no verified parser or replay of the Python Bernstein certificates.

Requires elan with the pinned Lean 4.30.0-rc1 installed and prebuilt
packages, including the Mathlib Git checkout at
`f369f66ea08e49c46a2fffaceb6699e6bef11555`. The default search path uses
`lean/.lake/packages/*/.lake/build/lib/lean`. To override, set `LEAN_PATH`
to a path-separated list of absolute prebuilt library directories in the
same layout. The replay trusts those compiled libraries. It checks the
toolchain and Mathlib revision, runs Lean once with
`-j1 -DwarningAsError=true` and checks named `#print axioms` reports against
`propext`, `Classical.choice` and `Quot.sound`. No build or download is needed.
