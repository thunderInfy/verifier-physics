# Neighbor motion and integer gaps at step five

[FiveNextGap.lean](FiveNextGap.lean) proves two statements in
`NumSpec.Edge` about the [exact rational update](../Checker.lean)
`h = H Paper.localFlux r`. Use the constants

```text
B = 2^106          N = 10^32          q = 2^(-323)
r = 5/2^109        T = 51922968585348276285304963292202
```

At this integer center, `5T − 2/r = 26/5` and
`5T = 3(first428Lower + 1)` with
[`first428Lower`](../rational-first-428/First428.lean) from the step-three grid.

## Motion at a fixed center

`compactDyadic_fiveNext_motion` starts with two ordered pairs of
neighbors `(a,d) ≤ (A,D)` in `[-T,T]`. Each field satisfies
[`MarginState`](../rational-verdict-margins/VerdictMargins.lean).
Its reduced numerator has magnitude below `N` and its denominator
is a power of two below `N`.

Let `1 ≤ m ≤ 2` and `m ≤ j ≤ 4` be integers. At one endpoint a small
field has magnitude below `5/4` and the far field equals `j−T`. Hold
the center at `b = T` if this endpoint is `(a,d)`, or at `b = T−m`
if it is `(A,D)`. Assume

```text
2 (h(A,b,D) − h(a,b,d)) / r ≤ 7/2.
```

The small field moves from `X/B` to `(X+n)/B`, with both magnitudes
at most four and `0 ≤ n ≤ 5`. The far field moves from `k−T` to `K−T`,
where `m ≤ k ≤ K ≤ 6`. All four indices `X,n,k,K` are integers.
A far field on the right has `K = k`.

[Monotonicity in the neighbors](../rational-high-geometry/HighGeometry.lean)
bounds the cost of any subinterval of either motion by `7/2`. For
`−b ≤ p ≤ z ≤ b` the [local flux](../rational-strict/Strict.lean)
gives cost `(z−p)(b+s(p+z)/2)`, where `s = 1` on the left and
`s = −1` on the right. If the small field moved by at least `6/B`,
a segment of that length next to the given endpoint would lie in
`[-2,2]`. Its cost would be at least `6(T−4)/B > 7/2`.
[Dyadic scaling](../rational-427-verdict/Verdict427.lean) puts both
values on the mesh `1/B` since `N < 2B`. This leaves at most five steps.

The lower far field is at most `4−T`. Crossing from `4−T` to `6−T`
would cost at least `2(5−2) = 6` on either side. Both far magnitudes
are therefore at least `T−6 > N/2`. The [reduced fraction
identity](../rational-encoding/Encoding.lean) forces denominator one.
Adding `T` gives the nonnegative indices `k,K`.

If the lower endpoint supplies the far field then `k = j ≥ m`.
Otherwise `K = j ≥ m` and `b = T−m`. An index `k < m` would force
the motion through the interval `[−b−1,−b]`. There the neighbor sets
the speed and the unit costs `2b+1/2` on the left or `4b+3/2` on the
right. Both exceed the budget. Once `k ≥ m`, any increase on the
right would contain an interior unit costing at least `b > 7/2`.

## Separation of the two updates

`compactDyadic_fiveNext_certificate` assumes the bounds on
`m,k,K,n,X` and the two magnitudes above. Write `x = X/B` and
`x' = (X+n)/B`. In each row the absolute update difference is
strictly greater than `2^(-299)`.

| Small field | Lower triple | Upper triple | Far motion |
| --- | --- | --- | --- |
| Left | `(x,T−m,k−T)` | `(x',T,K−T)` | `K = k` |
| Right | `(k−T,T−m,x)` | `(K−T,T,x')` | `k ≤ K` |

At both interfaces the center attains the maximum speed, including
the tie at `k = m`. Set `c = (T−m)B`, `Y = (k−T)B`, and take
`e = −1` for small left or `e = 1` for small right. In the
[face formula](../rational-three/Three.lean) exchanging the neighbors
reverses the difference of squares. In units of `q` the update and
its change are

```text
U(m,k,X) = 32 B² c − 5 [e(X²−Y²) + 2c(2c−X−Y)]
U(0,K,X+n) − U(m,k,X) = C + L X
C = U(0,K,n) − U(m,k,0)
L = 10(mB − e n).
```

The quadratic terms in `X` cancel. For `d = C mod L` the nested
list check in `fiveNextCertTable` proves `d > 2^24` and
`L−d > 2^24` by `decide +kernel`. In particular `L > 0`.
The integer `floor(C/L) + X` is either nonnegative or at most
`−1`. Thus `C + L X` is at least `d` or at most `d−L`.
Multiplying the absolute bound by `q` gives the claimed separation.
The six choices of `n` give `6(6+5) = 66` small-left rows and
`6(21+15) = 216` small-right rows.

## Exact diagnostics

[replay.py](replay.py) evaluates the [rational flux](../rational-output-family/replay.py)
at both `X = −floor(C/L)−1` and `X = −floor(C/L)` in all 282 rows.
It compares the two updates with their integer forms and the signed
gaps with `d−L` and `d`. The smallest absolute gaps over this integer
search are

| Small field | Gap in units of q | (m,k,K,n) |
| --- | --- | --- |
| Left | 32451855365842672678315602057553 | (1,1,1,3) |
| Right | 56790746890224677187052303600639 | (2,3,4,3) |

The right minimum lies outside the magnitude-four envelope. These
diagnostics establish no sharpness result for compact inputs.
Lean evaluates both signs at the two minimizing rows, at `(2,2,2,5)`
on each side, at `(1,1,1,0)` on the left and at `(1,1,2,0)` on the
right. It compares the scaled gap, its denominator and both the
magnitude and [compactness](../rational-state-classification/replay.py)
flags with Python. Ten of these twelve pairs satisfy the magnitude
bounds. Five have all six fields compact.

Four more evaluations group 58 motion samples by endpoint and side.
Python compares the fixed-center update difference with changes in
the potentials `s w²/2 + max(b,|w|)(w−b)`. Lean recomputes the
normalized cost and checks each expected flag. The samples exercise
both center gaps, zero and five fine steps, a rejected sixth step,
speed ties, the exterior unit and motion to and beyond `6−T`.
They include a permitted far left increase and a forbidden far right
increase. Negative controls also test compactness, order, the box,
index bounds and the endpoint condition. The shape flag checks the
supplied indices. None of these evaluations supplies a proof premise.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) with the
[locked dependencies](../../../lean/lake-manifest.json) already built.
From the repository root, set `LEAN_PATH` to the absolute package
library directories and run

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-five-next-gap/replay.py
```

The driver loads the [427-bit extension](../rational-427-extension/replay.py)
once as its sole direct parent. It appends the proof, axiom reports and
evaluations to that module so private lemmas remain available.
[`check_prefix`](../rational-outer-order/replay.py) checks both digests
and lengths and counts distinct commands. [`checked_stage`](../rational-shared-precision/replay.py)
reconstructs the suffix and compares the concatenated streams with the
assembled result.

To check reuse of a cached parent, intercept the driver's `runpy.run_path`
call with a copy of the extension whose `replay` returns the pinned byte
pair. Check that the driver requests only that path once and calls the
cached replay once per assembly. After restoring the loader, compare
`stage()` with `checked_stage(driver, "FiveNextGap.lean", *parent)` and
`replay()` with `assemble(parent, stage())`.

The [verifier](../rational-diagnosis/replay.py) invokes
`lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout.
It requires exit zero, empty stderr and byte-for-byte agreement with
the expected stdout.

All 15 private declarations and both public theorems have axiom
reports. The integer update, slope and row definitions use only
`propext`. The table proof uses `propext` and `Quot.sound`. The
other reports list `propext`, `Classical.choice` and `Quot.sound`.

| Stream pair | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1318 | 2691 | 4985343 | 148392 |
| Suffix | 17 | 16 | 44537 | 2304 |
| Combined | 1335 | 2707 | 5029880 | 150696 |

| Stream pair | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348` | `74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd` |
| Suffix | `fd59a468a9dbee6b9e0d56022aedd7748bacb7bd3f29cf67cb89ba5e96a14c55` | `66ae19d0a93114899cd52feb042abadb01b42c4b66ee7aa6bc410ce73968d9ac` |
| Combined | `280615eb616de087d89c49c05a49cfc9444374bbe7467814c51bf2e5e7705631` | `183ff696293cc4fccba0d04c7549cea91fc143d489cd3338f2f19027a8b83a64` |
