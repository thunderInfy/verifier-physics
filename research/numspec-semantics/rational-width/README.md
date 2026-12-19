# One extra decimal digit for the Rusanov step ratio

Suppose the [local Rusanov producer](../rational-center-producer/CenterProducer.lean)
returns `some (N, bs, w)` at bound `c` and `N ≤ 64`. In
[Width.lean](Width.lean), `localDirectCenter_width` bounds the reduced
rational fields of that exact witness. Write `p = c.num.natAbs` and
`q = c.den`.

| Field | Numerator magnitude | Denominator |
| --- | ---: | ---: |
| Each coordinate of `w.u` and `w.v` | ≤ 4 | ≤ 7 |
| Step ratio `w.lam` | ≤ 7p | ≤ 4q |

If `p` and `q` are each below `10^32`, `localDirectCenter_digits` proves
that both step ratio fields are below `10^33`. Thus one decimal digit per
state field and 33 per ratio field suffice, counting signs separately.
The cap concerns the returned prefix length, regardless of the probe list.

## Why the producer matters

The [certificate specification](../rational-producer/Producer.lean) identifies
the cached witness with the [quadratic search](../rational-quadratic/Quadratic.lean)
hit at `N`. By [level membership](../rational-certificate/Certificate.lean),
all six states lie in `levels N`. The [outer rectangle](../rational-window/Window.lean)
at `n = 2` covers prefixes through `(2 · 2 + 4)² = 64`.
[Reduction](../rational-encoding/Encoding.lean) preserves its upper bounds.

Every block of the [shortlist](../rational-shortlist/Shortlist.lean) uses
the [candidate](../rational-search/Search.lean) ratio `c / m`, where
[`m`](../rational-edge/Edge.lean) is the largest absolute state.
The strict drop makes `m` positive. It equals the magnitude of a listed
state, say `A/B` with `1 ≤ A ≤ 4` and `1 ≤ B ≤ 7`. The ratio magnitude
is therefore `(p · B) / (q · A)` before reduction. This equality uses the
producer's choice of step. The theorem makes no width claim for arbitrary
witnesses accepted by the [checker](../Checker.lean).

## Boundary case

For the 32-digit fields of
`c = 34782608695652173913043478260871/99999999999999999999999999999999`,
take `u = (3/4, -4/5, 3/4)` and `v = (3/4, -3/4, 3/4)`.
The kernel example checks the input widths, the maximum `4/5` and both
33-digit fields of the reduced candidate ratio `c / (4/5)`.

| Reduced numerator magnitude | Reduced denominator |
| ---: | ---: |
| 173913043478260869565217391304355 | 399999999999999999999999999999996 |

A separate `#eval` of `localDirectCenter c` returns `N = 62` and the same
two fields. This is an evaluation of discovery. The kernel example proves
the arithmetic for the specified candidate.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
containing the [pinned packages](../../../lean/lake-manifest.json) with
their prebuilt libraries. Run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-width/replay.py
```

The [driver](replay.py) reuses the [producer replay](../rational-center-producer/replay.py)
in order, once. A single `lean -j1 -DwarningAsError=true --stdin` invocation
checks 50 source fragments with 62 examples. The driver requires exactly
259 axiom reports and 109 evaluations in order and rejects extra output.
