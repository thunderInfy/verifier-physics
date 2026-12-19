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

## Fresh run

Python 3.12.15 and NumPy 2.5.5, with explicit external package paths.
The table counts named axiom reports per invocation, including the repeated
coverage declarations.

| Lean input | Exit | Reports | Wall seconds |
|---|---:|---:|---:|
| PhysVerify.Harten | 0 | — | 96.6 |
| PhysVerify.Scheme | 0 | — | 13.8 |
| Sharp | 0 | 2 | 283.7 |
| Generated.U7Gluing | 0 | 38 | 3159.7 |
| RusanovFlagship | 0 | 1 | 33.9 |
| Coverage | 0 | 33 | 1244.3 |

All 74 reports matched the named checks and three axioms above. The only
warning was `linter.unusedSectionVars` at `PhysVerify/Harten.lean:350`
for `monotone_max_principle` and `[IsStrictOrderedRing α]`.

| Generated source | Bytes | SHA-256 |
|---|---:|---|
| Coverage | 399703 | `08696da8baaaf72661e8c618e2a8cc8507d4992f223a778bd168264259e84743` |
| Generated.U7Gluing | 532842 | `bbdf8f3c127850ddda07c313fc2f8510fc916665194b3076534712659e204d4c` |
| Sharp | 2196 | `cb16dcec1cce2601d5ef9db6f711e5e569f2b767b398db0d49f39f28cc3edaa2` |

Sharp's digest describes the new batch. Its historical comparison is
field by field. The full run exited 0 in 4862.49 s with maximum RSS
5,068,112 KiB (GNU time). The largest scratch snapshot measured after
a Lean invocation was 13,912 KiB. The runner disables core dumps and
limits each file to 80 MiB. This scratch count excludes the existing
dependency cache.
