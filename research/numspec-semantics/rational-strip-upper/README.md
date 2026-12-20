# Rounded verdict safety through the compact-state CFL endpoint

Let `N = 10^32` and `C = N/(3N−2)`. At every precision `p ≥ 214` and
every rational bound `c ≤ C`, the rounded refutation check for
[`Paper.localFlux`](../Checker.lean) returns **false** on
[compact dyadic states](../rational-dyadic-exact/DyadicExact.lean).
Each coordinate has a power-of-two reduced denominator. Both the
denominator and the absolute reduced numerator are strictly below `N`.
The step can be any rational.

[StripUpper.lean](StripUpper.lean) proves two theorems in `NumSpec.Edge`.

| Theorem | Conclusion |
| --- | --- |
| `compactDyadic_strip_rounded_mono` | At positive step `r`, componentwise ordered triples with `r abs(x) ≤ C` on every coordinate give ordered rounded updates. |
| `compactDyadic_strip_rounded_false` | With both state conditions and `c ≤ C`, `checkRounded p ⟨Paper.localFlux,c⟩ w = false` even when guards fail. |

The [operation model](../rational-operation-rounding/OperationRounding.lean)
uses binary nearest rounding with ties to even and unbounded exponents.
Inputs are rational and guards are exact. Since `C > 1/3`, the
[previous verdict agreement proof](../rational-verdict-sharp/README.md)
stops short of `C`. The [classification](../rational-state-classification/README.md)
combines this rounded bound with [exact safety](../rational-state-limit/README.md)
and [counterexamples above `C`](../rational-state-miss/README.md) to
characterize uniform agreement for arbitrary rational steps.

## Proof

For fixed neighbors `a,d` let `G` be the operation-rounded local flux and
write [the correction](../rational-center-bounds/CenterBounds.lean) as
`J(b) = RN(r RN(G(b,d) − G(a,b)))`. For centers `s < t`, put
`B = max(|s|, |t|)` and `M = max(B, |a|, |d|)`. We need
`J(t) − J(s) ≤ t−s` when `r M ≤ C`.

1. Suppose `s+t ≥ 0`. When `B ≤ M/2`, including equality,
   [strip214_far](../rational-strip-far/StripFar.lean) applies because
   `C ≤ 33335/100000`.
2. When `B > M/2`, [strip214_near](../rational-strip-near/StripNear.lean)
   reduces the remaining obligation to correction order on an integer
   grid. Supply [strip214_integer](../rational-strip-integer/StripInteger.lean)
   with the scaled bounds and spacing from that obligation. Its only
   additional premise concerns scaled centers with `t−s = 1` and
   `(a+s)+(d+s) < 4`. Under precisely those hypotheses,
   [strip214_quarters](../rational-strip-quarters/StripQuarters.lean)
   bounds the increase of the grid's rounded flux difference by `3t−2`.
   This discharges both conditional premises.
3. For `s+t < 0`, use centers `−t < −s` with neighbors `−d,−a`.
   Negation preserves the state bounds and reversing the order preserves
   both maxima. [verdict214_reflect](../rational-verdict-sharp/VerdictSharp.lean)
   negates each correction, so their reversed difference is unchanged.
4. Rearrange to get `s−J(s) ≤ t−J(t)` and use
   [RN_monotone](../rational-round-bounds/RoundBounds.lean). Equal
   centers give equality with fixed neighbors. For general `u ≤ v`,
   first replace the center of `u` by that of `v`. The two boxes give
   all four bounds for `r M ≤ C`. Increasing both neighbors next can
   only increase the left flux and decrease the right flux by
   [compactDyadic_flux_order](../rational-outer-order/OuterOrder.lean).
   Rounding and positive scaling preserve this order, so the correction
   cannot increase and the rounded update cannot decrease.
5. A rounded hit supplies a positive step, both boxes, order and a
   strict drop. Widen the two boxes from `c` to `C`. The monotonicity
   theorem contradicts the drop. Any failed guard already excludes a hit.

## Controls

[replay.py](replay.py) uses the independent Python
[Fraction evaluator](../rational-operation-rounding/replay.py). For
each input, intermediate triple and output, Lean compares all 23
rounding results in order. Each face contributes ten values including
both rounded constants, the squares, their sum, the scaled sum, the
jump, its product with the maximum speed, the scaled product and the
flux. The remaining three are the flux difference, correction and
final update. The controls also compare `B`, `M`, `r M`, the split,
orientation, step sign, order, strict drop, boxes and rounded verdicts.
The three bounds are `1/3`, `(1/3+C)/2` and `C`.

At 214, 215 and 239 bits the cases use both `r M = (1/3+C)/2` and
`r M = C`, including both orientations, `B = M/2`, a strict far case
and mixed triples with zero center sum. The near case has
`s = (N−1)/2`, `t = N/2` and both neighbors equal to `−s`. Scaling
by two gives integer centers `N−1,N`, unit gap and zero combined
offset while the original states satisfy the strict compact bounds.
At the endpoint the correction increases by exactly `1/2`, so the two
rounded updates coincide at all three tested precisions. At the interior
ratio the rounded update increases strictly in this example.

Other cases include equal centers, identical triples, the noncompact
step `1/(10^45+3)`, zero and negative steps, failed order and each box
failing alone. The negative step, reversed order and two single-box
failures each give a strict rounded drop that the guards exclude.
These computations supply no proof premises.

## Pinned offline replay

From the repository root, point `LEAN_PACKAGES` at the absolute
directory of prebuilt packages for the
[pinned toolchain](../../../lean/lean-toolchain). With local packages use

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-strip-upper/replay.py
```

The sole parent loaded at import is [VERDICT](../rational-verdict-sharp/replay.py).
Each `replay()` runs that parent once. A local copy returns the same byte
pair to each sibling loaded by [load_driver](../rational-mixed-precision/replay.py).
[checked_stage](../rational-shared-precision/replay.py) compares each
sibling replay to the common parent plus its own stage on both streams.
Only the four suffixes enter the joint prefix, in the order below.
`stage()` adds the local declarations, `REPORTS` and `CASES`.
[Inventory checks](../rational-outcomes/replay.py) reject duplicate
commands. [Prefix checks](../rational-outer-order/replay.py) enforce
counts, lengths and SHA-256 hashes.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Verdict | 922 | 1,052 | 1,681,225 | 100,639 |
| [Far](../rational-strip-far/replay.py) suffix | 2 | 32 | 70,732 | 355 |
| [Quarters](../rational-strip-quarters/replay.py) suffix | 11 | 54 | 88,667 | 1,310 |
| [Integer](../rational-strip-integer/replay.py) suffix | 5 | 45 | 98,920 | 753 |
| [Near](../rational-strip-near/replay.py) suffix | 3 | 24 | 67,903 | 425 |
| Joint prefix | 943 | 1,207 | 2,007,447 | 103,482 |
| Upper suffix | 4 | 62 | 201,621 | 747 |
| Full replay | 947 | 1,269 | 2,209,068 | 104,229 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Verdict | `6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239` | `f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878` |
| Far suffix | `c5cb47f68fb963ec0e35cb5e8015c510cfa1475857740f84e4417c2abfd4e3fd` | `a06be4e50a58b116ff2f5819e85d27cbf28f588bdd0f1e4e6aa4030b167dd199` |
| Quarters suffix | `6ed2f6e6c697d736e8ad22935abb7beeca8f90d4525c4990cf9b0b88d39adfb3` | `0200fbf04df2b62f0b06e5a680a81f67bdfa4613dab3b195994fa0a215c7f392` |
| Integer suffix | `ca76f0fea9ff88c13a79c4a2ec54bbc4f0774653a142df83d2fb6d98d65ab2bc` | `3f3d295ce17554cb5a5568c671fed5e2867f2306c9fce9c4b4e4293aa823492c` |
| Near suffix | `44624097e703d4ced5c0b7930d0c33c3ac2715b46a9c8ea28da889d759aba048` | `47942c276cbdc8e4c6e4b0861537abcd020dab66bede6021d7287b5ae26a5372` |
| Joint prefix | `70f20ceeb8081a09aad3266b2d19ca77cc5eb73e164052ecb7cf165fcdb18cfe` | `d28d3e7f40dba2e8b845bed5e42739e1caf96c0eb9a5177ba5b0584363398450` |
| Upper suffix | `778d4cfd01ed9d7c2b46326810009929ff1e779855f141b57def24fba1d58985` | `032156f55a17fbe738c7f22148011abb6e5bc4019f407d188649d3c9e5c2ffb3` |
| Full replay | `dcaab791e306cf3a2025e491043aa820fb8bd91cf14ac409b34602dc8d904591` | `d186b85f9159cd8721e4e4bdb7604e47add05e1e73dce691dc33c01688a3d4a6` |

The inherited [verifier](../rational-diagnosis/replay.py) calls
`lean -j1 -DwarningAsError=true --stdin` via
`verify(*replay(), timeout=1800)`. It requires exit zero, exact stdout
and empty stderr. The four local declarations must each report only
`propext`, `Classical.choice` and `Quot.sound`. Proof checking relies
on the Lean kernel and pinned libraries. The replay comparisons also
rely on Python, local source contents and subprocess transport.

## Reusing the assembled streams

A later join at the verdict stage can reuse the cached parent on both
streams. Compare the complete replay byte for byte, then check the
local suffix against the joint prefix containing all four siblings.
This check runs without invoking Lean.

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PY'
import runpy
from pathlib import Path

base = Path("research/numspec-semantics")
original = runpy.run_path
driver = original(str(base / "rational-strip-upper/replay.py"))
standalone = driver["replay"]()
V = original(str(base / "rational-verdict-sharp/replay.py"))
parent_replay = V["replay"]
prefix = V["replay"]()
saved = dict(V, replay=lambda: prefix)
joined = V["SHARP"]["load_driver"]("rational-strip-upper", saved)
assert joined["VERDICT"] is saved
assert runpy.run_path is original
assert joined["replay"]() == standalone
joint = joined["parents"]()
local = V["SHARP"]["MINIMUM"]["checked_stage"](joined, "StripUpper.lean", *joint)
assert local == driver["stage"]()
assert driver["assemble"](joint, local) == standalone
assert runpy.run_path is original and V["replay"] is parent_replay
PY
```
