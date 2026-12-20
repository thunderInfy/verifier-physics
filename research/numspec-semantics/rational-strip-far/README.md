# Far-center correction order above one third

[StripFar.lean](StripFar.lean) proves `NumSpec.Edge.strip214_far`. Fix
neighbors `a,c` and increase the center from `s` to `t`. Each of these four
[states](../rational-verdict-margins/VerdictMargins.lean) has reduced
absolute numerator and denominator below `N = 10^32` and a power-of-two
denominator. Put `h = t − s > 0`, `B = max(|s|, |t|)` and
`M = max(B, |a|, |c|)`. For every precision `p ≥ 214` and positive
rational step `r`, the theorem gives

```text
r M ≤ 33335/100000   and   B ≤ M/2   imply   J(t) − J(s) ≤ h.
```

Here [D and J](../rational-center-bounds/CenterBounds.lean) denote the
rounded difference of the two rounded local fluxes and the rounded
product of that difference with `r`. This compares the corrections
before the final subtraction. For the auxiliary constant `C = N/(3N−2)`,
we have `1/3 < C < 33335/100000`. The lemma makes no sharpness
claim and leaves [verdict agreement](../rational-verdict-sharp/README.md)
on the wider interval open.

## Proof

Let `Δ(b) = F(b,c) − F(a,b)` for the exact [local flux](../Checker.lean).
Write `E = Δ(t) − Δ(s)`, `L = 3 M h − E`, `u = 2⁻²¹⁴` and `T = 2^106`.
[Far-center geometry](../rational-center-geometry/CenterGeometry.lean)
gives `E ≤ 5 M h / 4`, hence `L ≥ 7 M h / 4`.

**Large gap.** If `L ≥ 40 u M²`, the two `center214_error` bounds cost
at most `36 r u M²`. Thus

```text
J(t) − J(s) ≤ r (E + 0.9 L) = r (3 M h − 0.1 L) ≤ (113/40) r M h ≤ h.
```

**Small gap.** Otherwise the [grid and scale bounds](../rational-center-far/CenterFar.lean)
give `1/T ≤ h`, `0.17 ≤ m = M/T ≤ 1.234` and `B ≤ 10`. In particular
`3 B ≤ M`, so geometry improves to `E ≤ M h`. The strict gap bound
and `M < N` yield `h < 8/T`. The private lemma `stripFar_square` uses
`|t+s| ≤ 20` to get `|d|/4 ≤ 1/2000` for `d = t² − s²`.

The [width bounds](../rational-center-widths/CenterWidths.lean) supply
`U,A` with `5 U / 4 + A + 1/1000 ≤ 13 m / 8`. Apply `centerFar_endpoint`
at `r/2`, which fits the original box. Retain only its step-independent
sum and difference estimates. Each endpoint costs `(U+A)/2` after
separating the two rounded sums of squares. Both exact sums change by
`d`, so [monotonicity](../rational-round-bounds/RoundBounds.lean) gives
their rounded increments the same weak sign. By `centerFar_sums` their
difference costs at most `|d| + U` before division by four. Hence

```text
D(t) − D(s) ≤ M h + 5 U / 4 + A + 1/2000
            ≤ M h + 13 m / 8 − 1/2000
            ≤ M h + 1.6247 m.
```

The last step uses `0.0003 m ≤ 0.0003 · 1.234 < 1/2000`.
At the actual step, `centerFar_face` places both pre-fluxes in
`[−0.251 M², 0.751 M²]`. The difference error is at most `A/2`, with
`A ≤ 3` and `M ≥ 100000`, giving `|D| ≤ 1.003 M²`. Since
`1.003 · 1.234 · 0.33335 < 1/2`, the product fits `|r D| ≤ T/2`.
The [power-of-two rounding bound](../rational-round-binade/RoundBinade.lean)
via `center214_cap` costs at most `1/(16 T)` per endpoint. Using
`1/T ≤ h` gives

```text
J(t) − J(s) ≤ r (M h + 1.6247 M/T) + 1/(8 T)
            ≤ (2.6247 · 0.33335 + 1/8) h < h.
```

## Controls and trust

[replay.py](replay.py) computes Python `Fraction` traces using the
[exact flux](../rational-output-family/replay.py) and
[rounded operations](../rational-operation-rounding/replay.py).
Lean evaluates both endpoints independently and checks the two rounded
sums, exact flux difference, rounded fluxes, `D`, `J`, square increment,
box, gap, branch estimate and conclusion against the controls.
At 214 and 227 bits, each of `r M = C` and `r M = 33335/100000` is tested
with both signs of the square increment. The 32 cases include `B = M/2`,
one grid step at the adjacent integers bracketing the gap cutoff `T/5`,
and unequal neighbor magnitudes with `M = N−1`.

The [operation model](../rational-operation-rounding/OperationRounding.lean)
rounds to nearest with ties to even and unbounded binary exponents.
The theorem relies on the Lean kernel and pinned libraries. Both new
declarations must report exactly `propext`, `Classical.choice` and
`Quot.sound`. The controls supply no proof premises. Reproducing the
transcript also relies on Python, local sources and subprocess transport.

## Offline replay

From the repository root, point `LEAN_PACKAGES` at the absolute prebuilt
package directory for the [pinned toolchain](../../../lean/lean-toolchain).
For a local package tree use

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-strip-far/replay.py
```

The driver calls the [verdict replay](../rational-verdict-sharp/replay.py)
once and appends only `stage()`, the local source with `REPORTS` and
`CASES`. This keeps private helpers available in one `NumSpec.Edge`
module and supports [checked_stage](../rational-shared-precision/replay.py).
The [inventory checks](../rational-outcomes/replay.py) reject duplicate
reports and evaluations. The [verifier](../rational-diagnosis/replay.py)
runs `verify(*replay(), timeout=1800)` with
`lean -j1 -DwarningAsError=true --stdin`, requiring exit zero, exact
stdout and empty stderr.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Verdict prefix | 922 | 1,052 | 1,681,225 | 100,639 |
| Local suffix | 2 | 32 | 70,732 | 355 |
| Full replay | 924 | 1,084 | 1,751,957 | 100,994 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Verdict prefix | `6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239` | `f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878` |
| Local suffix | `c5cb47f68fb963ec0e35cb5e8015c510cfa1475857740f84e4417c2abfd4e3fd` | `a06be4e50a58b116ff2f5819e85d27cbf28f588bdd0f1e4e6aa4030b167dd199` |
| Full replay | `6a7e5963fa82d3649b0e42a907a6ea7be8846e324d24300387d5eeb303e4ed49` | `a57bf6b8ab35a3f5a0891eac9dc7430a617960d04ace3f0a8c7c938c0e66b22d` |
