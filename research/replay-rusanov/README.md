# Offline replay of the Burgers–Rusanov bound

This checks one scheme at public revision `d95dd93238ca7dce9dbd975f4f0ad31a95df5534`.
It covers two statements about the three-point update H. Write M(λ,c) for
componentwise monotonicity on triples with λ|u| ≤ c for each coordinate.

* `u7_monotone3` proves M(λ,1/3) for every λ > 0. The independent bridge
  `flagship_independent` derives the version with max(|uL|, |uR|) in the flux
  and explicit inequalities for both triples.
* `s0_monotonicity_sharp` proves ∀ c > 1/3, ¬(∀ λ > 0, M(λ,c)).
  The proof uses λ = 1 and increases the middle entry of (−a,a,−a) to c,
  with a = (3c+1)/6. Failure at **every** positive λ is a stronger statement
  outside this replay. The independent bridge covers only the lower direction.

## Run

From the root of a public checkout with the revision available locally, use
Linux, Git, an existing Python 3.12 environment with NumPy and mpmath, the
installed Lean release below and the pinned dependency checkouts with their
prebuilt Lean libraries. Allow a long uninterrupted run.

```sh
uv run --offline --no-sync python -uIBS research/replay-rusanov/replay.py
```

The default package root is `lean/.lake/packages`. Append
`--packages /path/to/packages` for a separate read-only cache with the same
layout. Use `--lean /path/to/bin/lean` for the actual binary outside the default
elan toolchain directory. Python uses the interpreter's adjacent
`lib/python3.12/site-packages` by default. Repeat `--python-lib DIR` to supply
specific installed package directories instead. The script skips site startup,
editable-install hooks, user paths and bytecode writes. Set `TMPDIR` to choose
scratch storage. A temporary directory holds the snapshot and build products.

## What gets checked

* `git archive` extracts only the two Lean modules, pins, Python package, two
  producers, spec, claim and bridge. The script reads comparison records with
  `git show`. Stored Lean verdicts and logs never supply check results.
* `tools/sign_cover.py` regenerates only the `u7` unit from
  `schemes/burgers-rusanov.json`. The script checks full SHA-256 values and
  looks up their first 20 hex digits in `benchmark/sign_cover/`.
  `lean_results.json` identifies 32 leaves plus `u7_monotonicity_whole`.
  `lean_gluing_results.json` identifies a second **positive proof**. It
  repeats those 33 declarations, adds three axis results and `u7_monotone`,
  then proves `u7_monotone3`. The producer's dropped-cell controls use other
  specs. Both files resolve square roots inside the leaf proofs.
* `tools/parametric_record.py` regenerates the sharpness pair from
  `parametric/burgers-rusanov-monotone-sharp.json`. Names, propositions,
  proofs and the Python row (excluding Lean fields) must match the companion
  `.record.json`. The batch uses the original preamble and theorem formatter.
  `s0_monotonicity_sharp_sqrt` proves nonnegativity of all five distinct
  radicands for arbitrary stencil values and positive λ.
* Each invocation runs serially with `lean -j1`. Only freshly compiled
  `PhysVerify.Harten`, `PhysVerify.Scheme` and `Generated.U7Gluing` use
  `-o`. The bridge imports that new gluing module. The only other import
  roots are manifest packages' `.lake/build/lib/lean` and Lean's own library.
  The replay requires exit zero and the exact sequence of named
  `#print axioms` reports, each with exactly `propext`, `Classical.choice`
  and `Quot.sound`. The generated options stay intact.

## Trust and scope

The runner verifies Lean 4.30.0-rc1
(`714601baf118066cbf3f282361339c6d06665b2a`) and all nine package HEADs
against the archived manifest, including Mathlib
`f369f66ea08e49c46a2fffaceb6699e6bef11555`. The installed compiler,
standard library and prebuilt dependency artifacts are trusted. Checking
Git revisions cannot authenticate those binaries. The run used eight
available library directories. `Cli` lacked a build and was unnecessary.
The replay concerns these specific formal statements only. It does not
establish novelty, validate every translation from the spec, or rerun
the paper's suite.
