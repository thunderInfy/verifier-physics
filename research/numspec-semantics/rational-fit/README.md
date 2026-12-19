# When a local Rusanov certificate fits

For rational `c` with reduced numerator magnitude and denominator each below
`10^32`, [`localDirectCenter_fit_iff`](Fit.lean) proves that the producer
returns an independently accepted witness meeting all these bounds exactly
when **`8/23 < c`**.

| Returned value | Bound |
| --- | --- |
| First failing prefix length `N` | `1 ≤ N ≤ 64` |
| Each of the six states | Numerator magnitude ≤ 4 and denominator ≤ 7 |
| Step ratio `w.lam` | Numerator magnitude and denominator each below `10^33` |

[Export and independently replay the 1/2 example](../rational-export/README.md)
or [check the supplied file](../rational-check/README.md). The 64-slot cap
applies to `N` alone. The theorem covers Lean values. Running the commands
also relies on `#eval` and Python's JSON, file and process handling.

## Proof

For any supplied witness, [`checkFirstCenter_cap_lt`](Fit.lean) needs only
acceptance and `N ≤ 64`. [Center validation](../rational-center-validation/CenterValidation.lean)
and the [prefix specification](../rational-certificate/Certificate.lean)
give failure at `N`. If `c ≤ 8/23`, [`local_cap_iff`](../rational-cap/Cap.lean)
gives safety at 64, which [restricts to the shorter prefix](../rational-refine/Refine.lean).

Conversely, [`localLeast_cap_iff`](../rational-cap/Cap.lean) supplies a first
failure through 64 and [`localLeast_interior`](../rational-interior/Interior.lean)
gives positivity. The [certificate specification](../rational-producer/Producer.lean)
and [producer equality](../rational-center-producer/CenterProducer.lean) identify
the returned witness and establish prefix acceptance. [The width and digit
bounds](../rational-width/Width.lean) apply to that same witness.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of the [pinned prebuilt packages](../../../lean/lake-manifest.json) and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-fit/replay.py
```

The [driver](replay.py) checks 52 sources with 62 examples in one Lean run
and requires exact ordered output for 272 axiom reports and 115 evaluations.
These `#eval` results put the first failure beyond the export limit at
`8/23` and within it at `15/43`.

| `c` | `N` | `checkFirstCenter` | `1 ≤ N ≤ 64` |
| --- | ---: | --- | --- |
| `8/23` | 80 | `(true, 1893)` | false |
| `15/43` | 62 | `(true, 1191)` | true |
