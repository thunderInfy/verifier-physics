# Primitive lower bounds from certified file bytes

From the repository root, run the four examples or pass a file to check.

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/primitive/decision/replay.py
uv run --offline --no-project --no-cache python -B research/numspec-semantics/primitive/decision/replay.py papers/sclit-2027/local.json
```

```text
Local Rusanov | radius=1/3 corner=-1/2 valley gains a lower bound
Endpoint | radius=1/2 corner=0 preserved
Zero radius | no decision
Malformed | no decision
```

[NumSpec.Primitive.Decision.run](Decision.lean) takes a `List ℕ`.
It returns `some (R, z, b)` exactly when [Pipeline.run](../../pipeline/Pipeline.lean)
certifies a positive radius `R`. On the decoded tree `t` it computes
`z = eval (-1) 1 t.compile` over ℚ and tests `z = 0`. Theorems
`success_iff` and `none_iff` cover all inputs. Malformed, unsupported,
inconsistent and zero-radius files yield `none`. The half-proposal has its
own verdict. Theorem `delete` proves that removing it from a certified
submission leaves this decision unchanged.

## What the bit decides

`sound` supplies `Pipeline.Spec` for the actual decode, identifies the
cast of `z` with `F (-1) 1` for `F p q = t.meaning p q`, and gives
`Guarantees` at **each** real `0 < c ≤ R` and `λ > 0`. Admissible
primitives satisfy `λ |D P j| ≤ c` for every integer site.

* `step` and `iterates` each characterize `b = true`. Every admissible
  primitive has exactly the same real lower bounds after one step, or
  equivalently after every finite number of steps of `T F λ`.
* For `b = false`, `failure` gives the admissible `Converse.valley (λ / c)`
  with finitely supported slopes. With `s = c / λ`, one step **gains**
  the strictly positive lower bound `min (−λ F (−s) s) (s / 2)`.
  The initial valley is zero at the center.

The proof uses sharpness and consistency from the certificate, derives
quadratic scaling from resolution, and applies the [corner criterion](../corner/Corner.lean).
It covers the pipeline's two fixed layouts and discrete real semantics.

## Replay

Use the pinned Lean toolchain with prebuilt dependencies in
`lean/.lake/packages` or set `LEAN_PATH` to absolute library directories.
The [driver](replay.py) reads bytes once and inserts their decimal values
into one module. [Input.checked](Input.lean) checks the displayed data by
kernel reduction. The default run also compares the repository file with
the local example. Lean runs serially with warnings as errors. The driver
checks report names, count, uniqueness and the axiom allowlist
(`propext`, `Classical.choice`, `Quot.sound`). File I/O, source assembly
and display are outside the proof. Resource or replay failures are command errors.
