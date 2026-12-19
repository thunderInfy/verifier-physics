# A unit change of the center on the quarter grid

[`NumSpec.Edge.strip214_quarters`](StripQuarters.lean) proves
`D(t) − D(s) ≤ 3t − 2` at every precision `p ≥ 214`. For center `b`
write `R = eval b c Paper.localFlux`, `L = eval a b Paper.localFlux`
and `D(b) = RN p (RN p R − RN p L)`. Each
[flux](../Checker.lean) is evaluated exactly before rounding.
[RN](../rational-operation-rounding/OperationRounding.lean) uses binary
nearest rounding with ties to even and unbounded exponents.

The four rational states are integers. The center increases by one,
`10^28 < t ≤ (102/100) · 10^32`, and `s > 99t/100`. Both neighbors
are strictly below `−99t/100` and have magnitude at most `s`.
Their combined slack `(a+s)+(c+s)` is strictly below four.
This local comparison stops at the rounded flux difference. It gives
no product or CFL comparison and makes no verdict claim.

## Proof

Set `i = a+s`, `k = c+s` and `j = b−s`. The magnitude bounds make
`i,k` nonnegative. At either endpoint, the maximum in each flux equals
`b`, so the quarter counts are integers

```text
X = 4R = (2b−j−k)² + 2b²
Y = 4L = (i+j)² − 2b²
```

The [integer endpoint lemmas](../rational-center-integer/CenterInteger.lean)
give exact left rounding via `grid214_left` and a right error of at most
one half via `grid214_cost`. Since `−L ≥ b²/4` and
`R ≤ 3t²/2`, the second input `A = RN p R − L` satisfies
`0 < R ≤ A < 2^214`, using `2t²+1 < 2^214`.

For a positive input with binary exponent `d`, the mesh in quarters is
`2^(d+3−p)`. If it is at most one, the integer quarter count
is strictly below `2^p` and
[`RN_fixed_scaled_int`](../rational-scaled-integer/ScaledInteger.lean)
gives exact rounding. Use mesh one in that case. The cap leaves only
two other meshes, two and four. Since `R ≤ A`, their effective meshes
satisfy `u ≤ v`. Each mesh uses the input binade, including at an exact
power of two. Rounding up across a binade boundary needs no new case.

Let `e(g,n)` be the signed error in quarters. An eight-quarter shift
adds an even number of mesh steps, preserving the tie rule by
[`nearestEvenInt_add_even`](../rational-round-binade/RoundBinade.lean).
The proof checks the eight residues against nearest-even rounding.
The first output has integer quarter count `X+d₁` with `d₁ = e(u,X)`.
Thus the combined error is

```text
Eⱼ = 4(D(b) − (R−L)) = d₁ + e(v,X+d₁−Y).
```

Changing `b` by two preserves both counts modulo eight. For the ten
allowed pairs `(i,k)`, both parities, and all six ordered mesh pairs,
`stripQuarterTable` checks two bounds with `decide +kernel`

```text
E₀ ≥ B(k)       E₁ ≤ B(k) + 2(i+k)
B(0) = 0        B(1) = B(3) = −1       B(2) = −4
```

These bounds allow independent mesh choices at the endpoints.
Subtracting the exact quarter counts gives `12t−8−2(i+k)`.
The error increase costs at most `2(i+k)`, proving the result.

## Controls and replay

[The driver](replay.py) uses Python `Fraction` arithmetic, the
[exact flux formula](../rational-output-family/replay.py) and nearest-even
integer rounding on each input's binary mesh. Lean checks both endpoint
traces against these values, including the two fluxes, their rounded
values, the subtraction input, rounded difference, error in quarters,
mesh widths and final increase. The controls supply no proof premises.

At each of 214, 215 and 239 bits, ten cases cover the allowed slack pairs
at the upper limit. Eight more use `(i,k) = (0,0)` and `(0,2)` at
`10^28+1`, `2^106`, `2^106+1` and `⌊√(2^214/3)⌋+1`. These probe
changes of binade in both inputs. The driver requires ties in both
directions and checks that the chosen indices are even.

From the repository root, point `LEAN_PACKAGES` at the absolute directory
of prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).
With local packages run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-strip-quarters/replay.py
```

`replay()` appends `stage()` directly to one
[reviewed replay](../rational-verdict-sharp/replay.py). The suffix contains
the Lean fragment, `REPORTS` and `CASES`. It shares a module with the
prefix so private helpers remain available. The inherited
[`checked_stage`](../rational-shared-precision/replay.py) can reconstruct
the suffix and compare both streams. [Inventory checks](../rational-outcomes/replay.py)
reject repeated axiom reports and evaluations.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Verdict prefix | 922 | 1,052 | 1,681,225 | 100,639 |
| Quarter suffix | 11 | 54 | 88,667 | 1,310 |
| Full replay | 933 | 1,106 | 1,769,892 | 101,949 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Verdict prefix | `6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239` | `f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878` |
| Quarter suffix | `6ed2f6e6c697d736e8ad22935abb7beeca8f90d4525c4990cf9b0b88d39adfb3` | `0200fbf04df2b62f0b06e5a680a81f67bdfa4613dab3b195994fa0a215c7f392` |
| Full replay | `abfde61ddd5e4d3d84fd14107b2b860a75ab997d287075c7b86d819758ee1060` | `02b1ebc1d3dec64790aaa2aeb8cd6640c845f23bfc05ca078783d4c0714a723e` |

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` via `verify(*replay(), timeout=1800)`.
It requires exit zero, exact stdout and empty stderr. The four private
definitions use no axioms. The period and table proofs use `propext` and
`Quot.sound`. The other four private proofs and the public theorem also
use `Classical.choice`. The proof relies on the Lean kernel and pinned
libraries. The replay checks additionally depend on Python, local
source contents and subprocess transport.
