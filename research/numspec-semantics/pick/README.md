# Common-center slope selection

From the repository root, with the pinned Lean toolchain and prebuilt dependencies, run

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/pick/replay.py
```

The script uses an external `LEAN_PATH` if set. Otherwise it joins the package
library directories under `lean/.lake/packages`. It sends one module to
`lean -j1 -DwarningAsError=true --stdin` from `lean/` and checks the axiom
reports. To compose the proofs, append `Select.lean` and optionally
`Positive.lean` after `center/Sharp.lean` in the same module.

## NumSpec.Pick

For `s := select f`, the fields `s.i` and `s.e` give the center sign and
magnitude. For signs, `true` means positive and `false` means negative.
For magnitudes, `true` means one and `false` means zero.
`s.vertex false` is `s.forward`, and `s.vertex true` is `s.reverse`.
Each vertex has fields `j`, `first`, `diag` and `slope`. The sum `s.M`
uses the two rational slopes. Ties favor the first entry in each comparison.

For `h : Good f`, all sectors resolve with nonnegative coefficients.

* `(select_valid h rev).endpoint` gives `(w.first || w.diag) = s.e` for
  `w := s.vertex rev`. Its companion `.resolved` supplies both coefficients,
  their signs and the equality of the slope with the selected coefficient.
* `select_slope h rev` identifies that slope with `Center.candidate f rev s.i s.e`.
  `dominates h i e` bounds every common-center candidate sum by `s.M`.
* `check h rev` proves acceptance of the candidate table on either interface.
  For `hp : 0 < s.M`, `lower h hp` proves `Center.lower f (1 / s.M) = true`.
  This feeds directly into `Center.lower_sound`.
* Given `hc : eval (1 : ℚ) 1 f = 1/2`, `one_le_M h hc` gives `1 ≤ s.M`
  and `positive h hc` supplies `hp`.

`Examples.lean` checks a maximum of 3 with a tie between signs for
`Paper.localFlux`, and 2 for the positive-part challenge. Selection is total
with a zero fallback for unresolved sectors. The correctness guarantees
require `Good f`. This step does not emit an upper-bound witness.
