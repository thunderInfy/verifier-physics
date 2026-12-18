# Sector classification for CFL optimization

`NumSpec.Classify.classify f` takes a single `Flux`. It checks all 16 sectors
for resolution before searching the 32 axis and diagonal coefficients.
Only a complete table with no negative entries reaches `Pick.select`.

## Proof API

`spec f` proves `Spec f (classify f)`. After `cases he : classify f`,
use `spec_of_eq he` in each branch. With `M := (Pick.select f).M`, the
evidence reduces as follows.

| Result | Evidence |
| --- | --- |
| `.unsupported` | `¬ Resolved f`. At least one sector failed to resolve, so no radius is claimed. |
| `.negative rev i j first diag` | `Resolved f` and `NegativeAt f rev i j first diag`. The returned bits locate a strictly negative coefficient for the zero-radius construction. |
| `.positive` | `Pick.Good f` and `0 < M`. Apply `Pick.lower` for the rational bound `1 / M`. |
| `.unlimited` | `Pick.Good f`, `M ≤ 0` and `MonotoneUnderCFL f c` for every nonnegative real `c`. |

For example, in the negative branch the following line recovers the
coefficient equation and strict inequality.

```lean
obtain ⟨hr, u, v, hc, hlt⟩ := spec_of_eq he
```

Here `hc` identifies the pair `(u, v)` at `rev i j first`. The inequality
`hlt` uses the axis coefficient `u` when `diag = false` and the diagonal
coefficient `v` otherwise. The search takes the first match in tuple order,
with `false` before `true`.

* `unsupported_iff`, `negative_iff`, `positive_iff` and `unlimited_iff` characterize
  the four outcomes. The negative equivalence quantifies over witnesses
  on each side because several coefficients can be negative.
* `lower_of_nonpos` proves acceptance at every positive rational radius
  under the unlimited branch hypotheses. `monotone_of_nonpos` chooses a
  natural number above each real CFL value and applies `Center.lower_sound`.
* `positive_or_negative` excludes the other two outcomes given `Resolved f`
  and `eval (1 : ℚ) 1 f = 1/2`, using `Pick.one_le_M`. This sample alone
  does not establish Burgers consistency on both signs.

This step supplies inputs for the separate finite-radius certificate proofs.
It does not construct rays, prove finite upper bounds or parse formulas.

## Replay

From the repository root with the pinned toolchain and prebuilt packages, run

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/classify/replay.py
```

The script honors `LEAN_PATH` and defaults to the library directories under
`lean/.lake/packages`. It runs `lean -j1 -DwarningAsError=true --stdin` from
`lean/` and checks the exact axiom reports. For integration, import
`Mathlib.Data.Real.Archimedean` alongside the selector imports and append
`Classify.lean` after `pick/Positive.lean`. The replay closes the earlier
noncomputable section before checking the classifier.

`Examples.lean` uses kernel reduction to check the local flux, an identically
zero quadratic, negative slopes on opposite signs and interfaces, and a
partially resolved maximum whose first sector already has a negative slope.
