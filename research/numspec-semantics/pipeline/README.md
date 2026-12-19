# Sharp CFL certificates from file bytes

Run from the repository root with the [pinned Lean](../../../lean/lean-toolchain)
installed and its dependencies prebuilt. Give the command one path to
check that file, or omit the path for the focused paper replay.

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/pipeline/check.py papers/sclit-2027/local.json
uv run --offline --no-project --no-cache python -B research/numspec-semantics/pipeline/check.py
```

The [driver](check.py) uses an existing `LEAN_PATH` of absolute library
directories if set. Otherwise it joins the package library directories
under `lean/.lake/packages`. It assembles one module using
[the discovery sources](../discover/replay.py), the grammar and parser,
the complete [File.lean](../file/File.lean), the decoder and these
fragments. Lean runs in `lean/` with `-j1 -DwarningAsError=true --stdin`.
There is no Lake build.

For the paper the result is

```text
certified radius=1/3 z=(1, (-1, 1)) l=(0, (-1, 0)) r=(0, (0, 0)) proposal=1/2 refuted
```

A checked status also exits successfully. File I/O errors, Lean failures
(including resource limits on large inputs) and report failures are
command errors.

## Scope and guarantees

[NumSpec.Pipeline.run](Pipeline.lean) takes only a `List ℕ`. It calls
[Decode.decode](../decode/Decode.lean), then
[Discover.burgers](../discover/Burgers.lean) on the compilation of the
returned tree. Only the last comparison uses the proposal flag.

| Result | Meaning |
| --- | --- |
| `malformed` | Decoding failed. |
| `unsupported` | The tree decoded but its compilation failed sector resolution. |
| `inconsistent` | Resolution succeeded but the real diagonal identity fails. |
| `certified d v` | The certificate has sharp radius `d.radius`, possibly zero. The optional Boolean reports the proposal verdict. |

The decoder recognizes exactly two fixed layouts with one arithmetic
hole. They retain the named claim, exact whitespace and final LF. In the
second layout the claims block is replaced by `  "claims": {}`.
Only safe printable ASCII that parses and reproduces the same spelling
can fill the hole. See the [grammar](../text/Grammar.lean) for the two
variables, arithmetic, digit division, squaring, parentheses, absolute
value and maximum. There is no general JSON or grammar completeness claim.
Resolution depends on syntax. Unsupported input carries no conclusion
about monotonicity.

* `success_iff` characterizes existence of a certified result by decoding,
  resolution and `t.meaning x x = x ^ 2 / 2` for all real x. The three
  failure cases have separate iff theorems.
* `certified_iff` identifies the exact optimizer result and comparison.
  Given `h : run bytes = .certified d v`, `sound h` gives a flag, tree
  and `Spec`. This includes the exact layout, safe spelling and parse,
  consistency, solver equality, rational bounds 0 ≤ R ≤ 1, all nine
  ternary coordinates and `Center.certify t.compile d = true`.
* `Spec.sharp` gives `File.step t c lam ↔ c ≤ R` for every fixed real
  λ > 0 and c ≥ 0. For each c > R and λ > 0, `Spec.counterexample`
  supplies ordered triples in that CFL box with strictly reversed
  `File.update` values. Both use the direct real meaning of the tree.
* `Spec.verdict` identifies a present Boolean with `File.proposed t` and
  requires absence otherwise. For either Boolean, `delete h` proves
  that `Decode.deleteProposal` on the submitted input returns the very
  same certificate with no verdict, using `Decode.decode_delete`.
  `delete_layout` takes the submitted layout equality and any success
  without requiring the caller to identify the verdict.

[Regression.lean](Regression.lean) checks 1/3 for the paper and its
proposal-free version. `Input.paper` proves the original 1/2 fails.
`Input.target_i` and `Input.target_ii` transfer the pipeline guarantees
through `File.update_eq` and [Paper.update_eq](../Bridge.lean) to the
[independent statements](../../next-paper/independent-target/full/target.lean).
The comparison to `Paper.localFlux` only serves that identification.
The replay also checks a bound-free asymmetric extension at 4/15,
a proposal that holds exactly at the 1/2 endpoint, a consistent
zero-radius flux, an unresolved absolute value, a wrong negative
diagonal sample, a syntax error and a trailing byte.

## What the kernel checks

One binary read supplies the snapshot. Python inserts only its decimal
byte values into a list literal. It does no file parsing or optimization.
[Display.lean](Display.lean) uses Lean evaluation and `ToExpr` to quote
the computed result as data. `Input.checked` proves
`run bytes = displayed` by `decide +kernel`, covering the constructor,
exact rational radius, three triples and optional verdict. The only
display evaluation formats that same constant. The driver releases the
line after Lean succeeds and the named axiom reports pass. The allowed
axioms are `propext`, `Classical.choice` and `Quot.sound`.

The theorem concerns the exact natural number list in the assembled
module. Trust file selection, binary I/O, source assembly and transport,
execution of the pinned toolchain and its dependencies, the kernel,
and the rendering and delivery of the output. The chosen layouts and
real update semantics define the scope. Floating-point execution and
convergence of a full scheme are outside it.
