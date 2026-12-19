# Export and check a local Rusanov first-prefix certificate

Run from the repository root with the [pinned Lean toolchain](../../../lean/lean-toolchain)
and [prebuilt packages](../../../lean/lake-manifest.json) already installed.
Both commands use the package libraries under `lean/.lake/packages` by
default. For another cache, set `LEAN_PATH` to the absolute library
directories separated by the system path separator.

Supply the expected proposal independently to the [checker](../rational-check/README.md).
This example checks the original bytes only if export succeeds.

```sh
(
  cert=$(mktemp) || exit 2
  trap 'rm -f -- "$cert"' EXIT
  base=research/numspec-semantics
  uv run --no-project --offline --no-cache python3 -B "$base/rational-export/export.py" 1/2 >"$cert" &&
    uv run --no-project --offline --no-cache python3 -B "$base/rational-check/check.py" 1/2 "$cert"
)
```

On success at `1/2`, export writes the 53 bytes in
[half.json](../rational-check/half.json) and the independent checker prints

```text
accepted c=1/2 N=12 checker_calls=31
```

## Export limits

Use one positive reduced ASCII fraction `c = p/q` with at most 32 digits
per component. Write whole numbers as `1/1` or `2/1`. Signs, leading
zeros and whitespace are invalid.

| Proposal | Export behavior |
| --- | --- |
| `c ≤ 1/3` | No certificate exists. Exit 1 without Lean. |
| `1/3 < c ≤ 8/23` | The first failure lies beyond 64 decoded slots. Exit 2 without Lean. |
| `c > 8/23` | Search in Lean for the least failing prefix. Exit 0 on successful export. |

At `c = 8/23` the [first 64 slots are safe](../rational-cap/README.md),
but [evaluation gives the first failure at 80](../rational-fit/README.md#offline-replay).
Only `c ≤ 1/3` is [safe on all real states](../README.md#why-the-bound-is-sharp).
For valid inputs with `c > 8/23`, the [fit theorem](../rational-fit/README.md)
covers both the prefix length and the field widths below.

Python compares `3p` with `q` and `23p` with `8q` exactly before assembling
Lean source.
For eligible proposals it computes the [integer bracket](../rational-bracket/Bracket.lean)
and checks the returned depth against the [strict bounds](../rational-interior/Interior.lean).

```text
r = (1 + isqrt(1 + 16*p // (3*p - q))) // 4
(2r)² < N − 1 < N < (2r + 4)²
```

Success writes one compact ASCII JSON array `[N,lam,u,v]` with a final
LF, at most 4096 bytes total. The proposal is absent. Depth `N` must be
between 1 and 64 inclusive. Each rational is a reduced pair with positive
denominator. The numerator and denominator each allow 33 digits for
`lam` and 32 for every state in the triples `u` and `v`, excluding signs.
Invalid input, unsupported sizes, tool failures and unexpected results
exit 2. Export failures report a reason on stderr and leave stdout empty.

## What the replay checks

The [center replay](../rational-center-producer/replay.py) supplies 49 sources
and 61 kernel examples. Export requires all 253 axiom reports in order,
treats warnings as errors and omits inherited evaluations. One `#eval`
calls `localDirectCenter` once and prints the depth and witness fields.

[Center equality](../rational-center-producer/CenterProducer.lean) connects
discovery to the [direct producer](../rational-producer/Producer.lean).
The kernel theorems establish [first-prefix acceptance](../rational-certificate/Certificate.lean)
for the returned Lean values. Concrete runs trust `#eval` and Python's
JSON parsing, formatting, file and process handling. The kernel does not
verify the bytes or guarantee that either command succeeds. The
[focused tests](test_export.py) exercise export and independent replay.

```sh
uv run --no-project --offline --no-cache python3 -B -O research/numspec-semantics/rational-export/test_export.py
```
