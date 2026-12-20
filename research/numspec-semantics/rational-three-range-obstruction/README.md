# Integer obstruction for a one-unit step-three drop

[ThreeRangeObstruction.lean](ThreeRangeObstruction.lean) proves
`NumSpec.Edge.compactDyadic_three_range_obstruction` over the integers.
Write the signed gap in units of `2^-323` as `G`. The theorem excludes
`5G = -5` under the following hypotheses.

```text
B = 2^106
h = b-a > 0
m = d-c
n > 0
e = -1 or e = 1
m = 0 when e = -1
Q = hB-en
A = 30h(c-2(a+b))-110h+15m(2b+c+d)+32n
R = 5h²+n²(A+eh(22+15(a+b)))
|R| < Q
5G = AB²+2n(11+15b)B-15en²+30QX
```

The theorem accepts any integer `X`. Applying it to a physical pair
requires a separate reduction to these parameters and a proof of the
strict size bound. This theorem alone gives no new bound on the first index.

## Proof

Set `D = 22+15(a+b)`. The sign condition and `h = b-a` give

```text
h²(5G+5)-R = Q(A(hB+en)+2nh(11+15b)+30h²X).
```

If `5G = -5`, then `Q` divides `R`. The bound forces `R = 0`.
Write `5h² = n²t`. Since `n²` divides `(5h)²`, write `5h = nz`.
Canceling `n²` gives `z² = 5t`. Checking the five residues shows
that `z = 5w` for an integer `w`. Thus `h = nw` with `w > 0`, and
`A = -ehD-5w²`. Factoring the gap and canceling first `Q`, then `w`, gives

```text
h(5G+5) = Q(30hX+AB-5w(e-3n²))
30nX = B(enD+5w)+5(e-3n²).
```

Modulo 3, the original gap has `B ≡ 1`, `A ≡ h+2n` and `5G ≡ h`.
So `nw ≡ 1`. This forces equal residues for `n` and `w`. For `e = 1`
the last equation gives `0 ≡ n+2w+2 ≡ 2`, a contradiction for every `m`.

For `e = -1`, the first factorization gives `AB ≡ 0` modulo 5.
Since `B ≡ 4` and `A ≡ 32n`, we have `5 ∣ n`. Now `m = 0`, so
`n ∣ A` and `n ∣ 5w²`. The equation for `30nX` gives `n ∣ 5(wB-1)`.
The identity `5 = 5w²B²-5(wB-1)(wB+1)` forces `n ∣ 5`, hence `n = 5`.

Comparing the expressions for `A` modulo `w` gives `w ∣ 160`.
Dividing the last equation by 5 yields `30X = B(-D+w)-76`, so
`w ≡ 1` modulo 5. Also `5w ≡ 1` modulo 3. Together these give
`w ≡ 11` modulo 15. Write `160 = wy`. Then `1 ≤ y ≤ 14` and
`11y ≡ 10` modulo 15. This forces `y = 5` and `w = 32`, which
violates the required residue.

## Controls

[replay.py](replay.py) compares Python integers with Lean evaluations.
Each row below contributes the two adjacent integers `X` bracketing
the target `G = -1`. Increasing `X` by one raises `G` by `6Q`.

| a | b | c | d | n | e | R |
| --- | --- | --- | --- | --- | --- | --- |
| -20 | 20 | 4 | 4 | 5 | -1 | 0 |
| -1 | 3 | 2 | 4 | 1 | 1 | 0 |
| -3 | 1 | 2 | -1 | 5 | 1 | 6905 |
| 2 | 7 | -3 | -3 | 3 | -1 | -39376 |

The comparisons include Euclidean quotient and remainder for `R` by
`Q` and for `G+1` by `6Q`. The early left example gives `G = -85`
and `R = -420`. With `15S = 16B+11`, the exterior control `pairOne`
gives `G = -1` and `R/Q = -10155576232` exactly. It satisfies all
the other hypotheses and shows why the size condition matters.

## Replay and trust

Use the [pinned toolchain](../../../lean/lean-toolchain) and set
`LEAN_PACKAGES` to the absolute path to the prebuilt packages directory.
Run the full replay from the repository root.

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-three-range-obstruction/replay.py
```

The driver appends this stage to the [parent](../rational-next-verdict/replay.py).
It checks unique commands, counts and SHA-256 pins for both streams at
each stage. The [stage check](../rational-shared-precision/replay.py)
reconstructs the suffix. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` with a 5400-second timeout.
It requires exit zero, empty stderr and byte-exact stdout.

The kernel checks the proof. The private lemmas `threeRangeObsZero` and
`threeRangeObsRight` use only `propext` and `Quot.sound`. The other four
lemmas and the public theorem also use `Classical.choice`. The executable
controls supply no proof premises.

| Stage | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 7 | 10 | 15187 | 793 |
| Full | 1493 | 3503 | 6898832 | 172088 |

| Stage | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `0c2915f9222c7a3c3f94ef199e6fb7d4f61047929b07841053c000f1ebb0c30b` | `9aece91b1eeb447c84608d949f7140b31ece3819c2ff2e5bdde7edea92a50de3` |
| Full | `8d34b6c521c2feb843a515b00299b48800e55808ca65672254148ed5384deb97` | `4fb74feda31742dda8e752754e3ed48e265e22a7f155e0d325baca555945a5ee` |
