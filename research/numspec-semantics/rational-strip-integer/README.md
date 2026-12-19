# Scaled integer center products at the compact CFL limit

[StripInteger.lean](StripInteger.lean) proves `NumSpec.Edge.strip214_integer`.
For precision `p ≥ 214`, set `N = 10^32` and `C = N/(3N−2)`.
At a positive rational step `r` with **`r t ≤ C`**, the rounded center
product increases by at most `t−s`, conditional on the unit-gap premise
below. The bound includes `t = N`, `t−s = 1` and `r t = C` simultaneously.

The states `a,s,t,c` are rational casts of integers. They satisfy
`10^28 < t ≤ 1.02 N`, `0.99 t < s < t`, `a,c < −0.99 t`,
`max(|a|,|c|) ≤ s` and `t ≤ N (t−s)`. These scaled states have no
additional compactness requirement. All decimals here are exact.

## Quantities and premise

Write `R(b)` for [the exact local flux](../Checker.lean) at `(b,c)`
and `L(b)` for the same flux at `(a,b)`. Suppress the precision in
[binary nearest rounding with ties to even](../rational-operation-rounding/OperationRounding.lean).
The exponents are unbounded. Each exact flux is rounded once.

- `F(b) = R(b) − L(b)`
- `D(b) = RN(RN(R(b)) − RN(L(b)))`
- `J(b) = RN(r D(b))` is [`center214GridStep p r a b c`](../rational-center-integer/CenterInteger.lean).

Put `h = t−s`, `m = (a+s)+(c+s)`, `x = t/N` and `ΔD = D(t)−D(s)`.
The premise `quarters` supplies `ΔD ≤ 3t−2` **only when `h = 1` and
`m < 4`**. The conclusion is `J(t)−J(s) ≤ h`. The small-offset premise
remains a separate proof obligation. This local result makes no claim
of verdict agreement above the [previous interval](../rational-verdict-sharp/README.md).

## Proof

At either center `b` the maximum speed on both faces is `b`.
Expanding [the flux identity](../rational-three/Three.lean) gives
`F(b) = (c²−a²)/4 + b² − b(a+c)/2`. Hence `stripInt_increment` obtains

```text
F(t) − F(s) = h (t+s − (a+c)/2) = 3th − 2h² − hm/2.
```

[The grid estimates](../rational-center-integer/CenterInteger.lean)
`grid214_cost` with [`RN_abs_pow`](../rational-round-binade/RoundBinade.lean)
and `grid214_endpoint` give `|D(b)−F(b)| ≤ 2q` with `q ≤ 1/2`
and `1.90 t² ≤ D(b) ≤ 2.01 t²`. Thus

```text
ΔD ≤ 3th − 2h² − hm/2 + 2.
```

The neighbor bounds imply `m ≥ 0`. At `h = 1` the last display gives
`ΔD ≤ 3t−2` for `m ≥ 4`. The other unit gaps use `quarters`.

Set `B = (3t−2x)h`. The closed CFL bound gives `r B ≤ h`.
By [`RN_relative`](../rational-round-bounds/RoundBounds.lean) each
product error is at most `r (2.01 t²)/2^214 ≤ 0.8 r x²`.
This yields `J(t)−J(s) ≤ r (ΔD + 1.6 x²)` without any lower bound
on the positive step or any shared exponent requirement.

1. Integrality gives either `h ≥ 2` or `h = 1`. For `h ≥ 2` we have
   `2h(h−x) ≥ 4(2−1.02) > 2 + 1.6 (1.02)²`, so `ΔD + 1.6 x² ≤ B`.
2. For `h = 1` the spacing assumption gives `x ≤ 1`.
   If `x ≤ 0.65`, then `2x + 1.6 x² ≤ 1.976`, again enough for `B`.
   If `3tr ≤ 0.99`, then `ΔD + 1.6 x² ≤ 3t` suffices.
3. Otherwise `0.65 N < t ≤ N` and `0.33 < rt ≤ C < 0.34`.
   The two size bounds put both inputs `r D(b)` in `[2^105, 2^106)`
   since `0.33 · 1.90 · 0.65 N > 2^105` and `0.34 · 2.01 N < 2^106`.
   Now `r ΔD ≤ r (3t−2) ≤ r B ≤ 1`.
   [`RN_binade_gap_105`](../rational-round-binade/RoundBinade.lean)
   preserves this integer upper bound through rounding, including equality.

## Controls and trust

[replay.py](replay.py) uses Python `Fraction` and the independent
[nearest-even trace](../rational-operation-rounding/replay.py).
It computes the two exact faces from `((b−c)²+2b²)/4` and
`((a+b)²−2b²)/4`, checks the exact increment and compares the rounded
rise with `h`. Lean evaluates the original flux expressions, both rounded
faces, the rounded difference, the product before and after rounding,
the increment and the step and spacing bounds against these controls.

Each of 214, 215 and 239 bits has 15 cases. They cover the closed endpoint
with offset sums 0, 3, 4 and 13, larger gaps up to the upper state limit,
the first integer above the lower limit, the three integers around
`0.65 N`, `3tr = 0.99` and `r = 1/(10^100+3)`. Three more placements
set the lower product, the midpoint or the upper product exactly at
`2^105`. The midpoint placement straddles the binade change.

The evaluations supply no proof premises. The proofs rely on Lean's
kernel and the pinned libraries. All four private helpers and the public
theorem must report exactly `propext`, `Classical.choice` and `Quot.sound`.
Transcript checks also depend on Python, the local sources and subprocess
transport.

## Offline replay

From the repository root use an absolute directory of prebuilt packages
for the [pinned toolchain](../../../lean/lean-toolchain). For a local
package tree run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-strip-integer/replay.py
```

`replay()` calls the [verdict replay](../rational-verdict-sharp/replay.py)
once and appends `stage()` in one Lean module so the private helpers
remain available. The standalone suffix consists of the Lean fragment,
`REPORTS` and `CASES`, in the format of
[`checked_stage`](../rational-shared-precision/replay.py).
[Inventory checks](../rational-outcomes/replay.py) reject duplicate
commands. [Prefix checks](../rational-outer-order/replay.py) pin both
byte streams for all three rows. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` via
`verify(*replay(), timeout=1800)` and requires exit zero, exact stdout
and empty stderr.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Verdict prefix | 922 | 1,052 | 1,681,225 | 100,639 |
| Integer suffix | 5 | 45 | 98,920 | 753 |
| Full module | 927 | 1,097 | 1,780,145 | 101,392 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Verdict prefix | `6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239` | `f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878` |
| Integer suffix | `ca76f0fea9ff88c13a79c4a2ec54bbc4f0774653a142df83d2fb6d98d65ab2bc` | `3f3d295ce17554cb5a5568c671fed5e2867f2306c9fce9c4b4e4293aa823492c` |
| Full module | `dd228330c5b1aef8d38dde00e6c741f6dd24dd7cd9813fe0a68eb8059b8f5626` | `3adf48cfb25d7bcb8ebd80ce26de33641369e56b46571d898d9e6d84711c7131` |
