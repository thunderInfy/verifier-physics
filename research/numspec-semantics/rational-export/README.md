# Export one local Rusanov first-prefix certificate

Run this offline research demo from the repository root with the
[pinned Lean toolchain](../../../lean/lean-toolchain) and
[prebuilt packages](../../../lean/lake-manifest.json) already installed.
The command uses the package libraries under `lean/.lake/packages` by
default. To use a different cache, set `LEAN_PATH` to the absolute library
directories separated by the system path separator.

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-export/export.py 1/2
```

```json
[12,[1,1],[[1,3],[-1,2],[1,3]],[[1,3],[-1,3],[1,3]]]
```

Supply exactly one positive reduced ASCII fraction `p/q`. Use `1/1` or
`2/1` for whole numbers. Each component allows up to 32 decimal digits.
Signs, leading zeros and whitespace are invalid. The exporter checks the
grammar and lengths before integer conversion and inserts only freshly
formatted integers into Lean.

On success, exit 0 writes one compact ASCII JSON array `[N,lam,u,v]` with
a final newline. The entire output fits in 4096 bytes. The integer `N`
is the first failing decoded prefix length, between 1 and 64 inclusive.
The step ratio `lam` and each entry of the state triples `u` and `v` use a
reduced pair `[numerator,denominator]` with positive denominator and at
most 32 digits per magnitude. Keep the proposal separately. The array
omits the proposal, probes and counts.

All failures leave stdout empty and report the reason on stderr.

- Exit 1 means no certificate exists for the supplied `c ≤ 1/3`.
  Python follows the [producer's cutoff](../rational-center-producer/CenterProducer.lean)
  directly, skipping both the bracket calculation and Lean.
- Exit 2 covers invalid input, unsupported bounds or sizes, tool errors
  and unexpected output, including `none` above the cutoff.

## Search and export limits

For `c > 1/3`, Python computes the [square bracket](../rational-bracket/Bracket.lean)
using integer arithmetic before starting Lean.

```text
r = (1 + isqrt(1 + 16*p // (3*p - q))) // 4
(2r)² < N − 1 < N < (2r + 4)²
```

The [strict bounds](../rational-interior/Interior.lean) put the first
failure beyond 64 whenever `r ≥ 4`. This rules out `14/41` and all smaller
proposals above the cutoff without a search. For `r = 0, 1, 2, 3` the
upper endpoints are 16, 36, 64 and 100. Allowing the last bracket keeps
every possible result through 64 in scope. A search can still return
65 through 99, which the exporter rejects. These limits give no runtime
guarantee.

## What the replay checks

The exporter uses the [center replay](../rational-center-producer/replay.py)
inventory of 49 sources and 61 kernel examples. It requires all 253 axiom
reports in order, treats warnings as errors and omits the inherited
evaluations. One `#eval` calls `localDirectCenter` once and prints only the
length and the saved witness fields using `Rat.num` and `Rat.den`.
No second search or independent verifier runs.

[The center equality](../rational-center-producer/CenterProducer.lean)
connects discovery to the [direct producer](../rational-producer/Producer.lean).
The kernel theorems establish acceptance by the
[first-prefix checker](../rational-certificate/Certificate.lean) for the
returned witness. Minimality concerns decoded prefix length. The concrete
computation relies on Lean's evaluator. The printer, Python I/O and
validation remain trusted. Python checks the transcript, strict bracket,
shape, sizes, reduced pairs and exact encoding. The kernel does not
certify the exported bytes.

Run the [focused tests](test_export.py) with the same offline setup.
They include real Lean replays with a ten-minute timeout per invocation.

```sh
uv run --no-project --offline --no-cache python3 -B -O research/numspec-semantics/rational-export/test_export.py
```
