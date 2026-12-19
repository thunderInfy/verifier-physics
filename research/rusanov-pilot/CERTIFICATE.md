# Rusanov certificate replay

From the repository root, with [pinned Lean](../../lean/lean-toolchain) and
its packages already built, run

```sh
python3 -B -S research/rusanov-pilot/certificate.py
```

The driver uses absolute library directories in `LEAN_PATH` if supplied,
otherwise the package libraries under `lean/.lake/packages`. It runs
`lean -j1 -DwarningAsError=true --stdin` in `lean/`.

This compares three known real statements in [Goals.lean](Goals.lean).
[certificate.py](certificate.py) pins SHA-256 digests for the submitted
[local.json](../../papers/sclit-2027/local.json), the independent target,
the whole goals file and its pilot fragment. It checks the exact split and
appends only the fragment starting at `namespace RusanovPilot` and
[Certificate.lean](Certificate.lean) to the [pipeline](../numspec-semantics/pipeline/check.py)
regression module, which already contains the target.

* `sharp` uses `Input.paper` and `Spec.sharp` at each λ > 0 and c ≥ 0,
  including zero. The parsed tree compiles to `Paper.localFlux`.
  `File.update_eq` and `Paper.update_eq` identify its update with the
  independent formula. The certified radius is 1/3, giving `positive` at
  equality. The submitted 1/2 proposal is false. Certified deletion of
  the proposal preserves the same certificate and removes the verdict.
* `pair` checks the supplied `Paper.witness` at λ = 1 and c = 1/2.
  Neither the radius solver nor `target_ii` selects this pair. Separately,
  `check_iff` transports `Paper.accepted` to both real box memberships,
  componentwise order and a strict drop. Cast normalization and the
  `Paper.update_eq` formula bridge give the exact frozen statement.

The decoder accepts two fixed layouts with exact whitespace and final LF.
The arithmetic slot must parse and reproduce its safe ASCII spelling.
Python transports the file bytes as a list literal. Lean checks the displayed
result against the computation on that list in the kernel. The driver checks
the expected result and axiom reports, allowing only `propext`,
`Classical.choice` and `Quot.sound`. Trust covers file selection and I/O,
source assembly and transport, the toolchain, dependencies, kernel and
output rendering. This is a known-case comparison only.
