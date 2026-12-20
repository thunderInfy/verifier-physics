# Integer gaps at steps seven and nine

[Certificate79.lean](Certificate79.lean) proves
`NumSpec.Edge.compactDyadic_79_certificate` for the exact rational update
`H Paper.localFlux r` in [Checker.lean](../Checker.lean). Write
`B = 2^106`, `N = 10^32`, `q = 2^(-323)` and `r = ℓ/2^109`.
The two values of `T` are the next half-grid points after the corresponding
[extension grids](../rational-427-extension/README.md).

| ℓ | 2T |
| --- | --- |
| 7 | 74175669407640394693292804703145 |
| 9 | 57692187317053640317005514769113 |

Take integers `1 ≤ m ≤ 2`, `m ≤ k ≤ K ≤ 8`, `0 ≤ n ≤ 2` and any integer
`X` for which `x = X/B` and `x' = (X+n)/B` both have magnitude at most 4.
In each row below the two updates differ in absolute value by **more than
2^(-299)**.

| Small field | Lower triple | Upper triple | Far field |
| --- | --- | --- | --- |
| Left | `(x, T-m/2, k/2-T)` | `(x', T, K/2-T)` | `K = k` |
| Right | `(k/2-T, T-m/2, x)` | `(K/2-T, T, x')` | `k ≤ K` |

The theorem starts with these discrete data. For context, a compact dyadic
field has reduced numerator of magnitude below `N` and a power-of-two
denominator below `N`. Its denominator divides `B` since `B < N < 2B`.
At magnitude at least `T-10` the denominator is at most two because
`4(T-10) > N`. The driver also checks `N > 2T` and `3(T-3) > B`.

The [motion theorem](../rational-79-motion/README.md) supplies these
indices in the [verdict proof](../rational-79-verdict/README.md).
Only the small-left case uses equality of the far indices.

## Proof

At the lower endpoint, `T-m/2 ≥ 4` and `|k/2-T| ≤ T-m/2`. At the upper
endpoint the same estimates use zero in place of `m` and `K` in place
of `k`. Thus both maxima in the [face formula](../rational-three/Three.lean)
use the center speed, even at equality when `k = m`.

Let `A = BT`, `c = A-m(B/2)` and `Y = k(B/2)-A`. Use `e = -1` for a
small left field and `e = 1` for a small right field. The center squares
cancel in the flux difference. Swapping the neighbors changes the sign
of the other square terms and leaves the speed terms unchanged.
In units of `q` the update is the integer

```text
U(m,k,X) = 32 B² c − ℓ [e(X²−Y²) + 2c(2c−X−Y)].
```

Lean checks the two integer constants `A` against the stated rational
values of `T`. Subtracting the updates also cancels the two `X²` terms.

```text
U(0,K,X+n) − U(m,k,X) = C + L X
C = U(0,K,n) − U(m,k,0)
L = ℓ(mB − 2e n)
```

For each positive slope `L`, write `C = d + L floor(C/L)` with
`d = C mod L`. When `floor(C/L) + X ≥ 0` the gap is at least `d`.
Otherwise it is at most `d-L`. A single nested list check with
`decide +kernel` proves `d > 2^24` and `L-d > 2^24` throughout the table.
These inequalities also give `L > 0`. The integer argument covers every
`X`. The face identities use the field bounds to transfer it to the
rational updates, where `2^24 q = 2^(-299)`.

For each step there are `3(8+7) = 45` left rows. Summing the `9-k`
choices of `K` for the right rows gives `3(36+28) = 192`. Together the
two steps give 474 rows.

## Exact diagnostics

[replay.py](replay.py) computes both triples at the two integers
`-floor(C/L)-1` and `-floor(C/L)` for every row. It checks center
dominance there and uses the [direct rational flux](../rational-output-family/replay.py)
with the maximum recomputed on each face. All 948 pairs are checked
against both integer updates, the affine difference and the signed
residues `d-L < 0 < d`.

| Small field | Minimum absolute integer gap at each step | Example row (m, k, K, n) |
| --- | --- | --- |
| Left | 81129638414606681695789005144064 | (1, 1, 1, 0) |
| Right | 52734264969494343102262853343701 | (2, 5, 6, 1) at seven and (2, 4, 5, 1) at nine |

These minima describe the enlarged integer search. The minimizing right
fields have magnitude above `5/4` at both steps and above 4 at step seven.
They give no sharpness statement for compact examples.

Lean evaluates both signs at five rows per step. The left row
`(1,1,1,0)` and right row `(1,1,2,0)` give compact examples with a
lower speed tie and include a moving far left field. Both orientations
also use `(2,2,2,2)`. The fifth row gives the right minimum above.
Each evaluation returns the signed numerator of the scaled gap and
checks its denominator, the two bounds by 4 and the
[compactness flags](../rational-state-classification/replay.py) against
Python. Of the 20 pairs, 18 satisfy the small-field bounds and 12 have
all six fields compact. These evaluations supply no proof premises.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) with the
[locked packages](../../../lean/lake-manifest.json) already built. Set
`LEAN_PATH` to their absolute library directories and run from the
repository root.

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-79-certificate/replay.py
```

The driver loads the [extension](../rational-427-extension/replay.py)
once as its sole direct parent. It appends one suffix to keep private
declarations in scope. A caller can inject the cached parent streams
through `PARENT["replay"]`. The driver checks the suffix against
[checked_stage](../rational-shared-precision/replay.py) using the assembled
pair. The driver checks distinct commands, byte lengths and SHA-256
digests for each stream pair.

The nine axiom reports cover every declaration. `grid79CertSteps`
uses no axioms. The update, slope and row definitions use only
`propext`. The table proof uses `propext` and `Quot.sound`. The
remaining four proofs use `propext`, `Classical.choice` and
`Quot.sound`.

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout.
It requires exit zero, empty stderr and byte-exact stdout.

| Stream pair | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1318 | 2691 | 4985343 | 148392 |
| Suffix | 9 | 20 | 24758 | 1678 |
| Combined | 1327 | 2711 | 5010101 | 150070 |

| Stream pair | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348` | `74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd` |
| Suffix | `28152e6671684972291a3ae8a6f3711566b9f2b285325804c5d8bce2f9e2e5d2` | `4ab2e7c23070ce123ca0e7aad1b3e7c383f4fd8ce1bbf0a49244d10d3a5b6ccf` |
| Combined | `ff556ee85492274298b7a86afd9a0c5e899f537b88cfab4db9127c35dccb4aab` | `5b432e92538e2facc795a0ab34bc50e9530ee22a0adc26ecd8bcefa8838d3430` |
