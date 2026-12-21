# Compact misses with two moving neighbours

For each precision from 424 through 428 bits, one of two compact dyadic
witnesses passes the [exact local Rusanov check](../Checker.lean) and fails
the [rounded check](../rational-operation-rounding/OperationRounding.lean)
at every rational guard $c\ge\mathtt{movingThreeB}$. At 424, 427 and 428
bits the smaller guard $c\ge\mathtt{movingOneB}$ suffices.

[MovingPair.lean](MovingPair.lean) uses $B=2^{106}$, $U=2^{-109}$,
$r=\mathtt{first428Step}=3U$ and $q=2^{-323}$. Both neighbours and the
centre increase strictly from $u$ to $v$. The left and centre fields are
integers. Each right field has the form $-d/B$. After reduction, its
denominator is $2^k$ with the exponents below. The step and all six
fields satisfy the [compact dyadic bounds](../rational-dyadic-exact/DyadicExact.lean).

| Witness | $k_u$ | $k_v$ | Admission guard | Offset in steps from $E$ |
| --- | ---: | ---: | --- | ---: |
| `movingOne` | 106 | 105 | $259614842926741382344493190971046U$ | 305989458170013 |
| `movingThree` | 104 | 106 | $259614842926741388058584580835635U$ | 2210686588124876 |

Here $E=\mathtt{first428E}$ from [First428.lean](../rational-first-428/First428.lean).
The two offset identities and `compactDyadic_moving_guard_order` give

$$
E+1027001r < \mathtt{movingOneB} < \mathtt{movingThreeB} < \mathtt{pairOneB}.
$$

For each witness $w$, the product $r|v_{\rm centre}|$ attains its admission
guard. Both triples fit at equality. A smaller guard excludes $v$.
The `_admission` lemmas state the equivalence for arbitrary rational $c$.
The `_exact` lemmas include attainment, both boxes, the exact gap and the
true Boolean verdict at equality.

## Where a strict drop becomes a tie

Each entry is the update at $u$ minus the update at $v$, in units of $q$.
A positive gap passes the strict comparison. A zero gap fails it.

| Witness | Exact | 424 | 425 | 426 | 427 | 428 | 429 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `movingOne` | 1 | 0 | 16 | 8 | 0 | 0 | 1 |
| `movingThree` | 3 | 0 | 0 | 0 | 4 | 4 | 3 |

The proof uses `movingThree` at 425 and 426 bits and `movingOne` at
424, 427 and 428 bits. [`pair_verdicts`](../rational-pair-verdict/PairVerdict.lean)
widens the boxes while preserving the exact hit and the rounded miss.
These are sufficient guards for the displayed witnesses. The 429-bit
column is a control for these two inputs. The argument neither locates
the first possible miss nor extends the table to other precisions.

The [Low witness](../rational-moving-low/README.md) has the same gap
row as `movingThree` and fits before $\mathtt{movingOneB}$. Together
with `movingOne` it gives the full 424 through 428 exclusion already at
$\mathtt{movingOneB}$, preserving the earlier result at $\mathtt{movingThreeB}$.

## Public theorems in `NumSpec.Edge`

```lean
theorem compactDyadic_moving_one_miss {p : ℕ} (hp : p = 424 ∨ p = 427 ∨ p = 428)
    (c : ℚ) (hc : movingOneB ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded p ⟨Paper.localFlux,c⟩ w = false

theorem compactDyadic_moving_tail {p : ℕ} (lo : 424 ≤ p) (hi : p ≤ 428)
    (c : ℚ) (hc : movingThreeB ≤ c) :
    ∃ w : Witness, CompactDyadicWitness w ∧ check ⟨Paper.localFlux,c⟩ w = true ∧
      checkRounded p ⟨Paper.localFlux,c⟩ w = false
```

## Reproducing the diagnostics

[replay.py](replay.py) uses exact Python `Fraction` inputs and the
[operation trace](../rational-operation-rounding/replay.py). The trace
locates the binary exponent by repeated scaling and rounds to the nearest
multiple of the spacing, breaking ties toward an even index. It rounds
each operation in both interface fluxes, the difference, the step product
and the final subtraction. Exponents are unbounded.

Reflection sends $(a,b,d)$ to $(-d,-b,-a)$ and exchanges the endpoints.
For each witness, orientation and precision, one Lean evaluation checks
the trace's distinct nonzero operands against `binaryExponent` and `RN`.
A second starts from the actual witness and checks the fields, reduced
limits, order, guard products, both exact and rounded endpoints and both
signed gaps. All 24 combinations probe both boxes and both Boolean
verdicts at each of six guards, including the following controls.

* The lower comparison guard is $E+1027001r$.
* Each admission appears at equality and one $2^{-215}$ cell below it.
* The last guard is `pairOneB`. At every guard, swapping the endpoints
  alone and repeating either endpoint must each give two false verdicts.

To reproduce the gap rows with Python alone, run from the repository root.

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PY'
from runpy import run_path
d = run_path("research/numspec-semantics/rational-moving-pair/replay.py")
r, q, rnd = d["R"], d["Q"], d["ROUNDING"]
for name, _, _, _, _, _, u, v in d["SAMPLES"]:
    h, k = (d["FAMILY"]["update"](r, z) for z in (u, v))
    row = [(h-k)/q]
    for p in range(424, 430):
        a, b = (rnd["update"](rnd["Trace"](p).rn, r, z)[-1] for z in (u, v))
        row.append((a-b)/q)
    print(name, *row)
PY
```

## Pinned replay

For the full replay, use the [pinned toolchain](../../../lean/lean-toolchain)
and set `LEAN_PACKAGES` to the absolute directory of prebuilt packages.

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-moving-pair/replay.py
```

The driver calls the [direct parent](../rational-three-427-verdict/replay.py)
once. It checks inventories, lengths and SHA-256 digests on both streams
at every stage and checks the concatenation with `checked_stage`.
The inherited verifier runs Lean with `-j1 -DwarningAsError=true --stdin`
and a 5400-second timeout. It requires exit zero, empty standard error
and byte-exact standard output. The report for `moving_states` lists
`propext` and `Quot.sound`. The other 19 reports also list
`Classical.choice`. The kernel checks the proofs. The executable
comparisons also depend on Python and Lean evaluation.

| Stage | Reports | Evaluations | Source bytes | Expected output bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1614 | 4130 | 8647718 | 188232 |
| Suffix | 20 | 48 | 313681 | 2100 |
| Assembled | 1634 | 4178 | 8961399 | 190332 |

| Stage | Source SHA-256 | Expected output SHA-256 |
| --- | --- | --- |
| Parent | `499d8cc5bb2924f69df67b70c2e8f6c3bd7c1ade22096ae419adc8f90effd301` | `0335dd4fb0c5593a637b4c6c2dbc2ee5bba7bd28c82a4abd02c086fc8a8cbdb4` |
| Suffix | `b652c0c93675aa06fd1d3b69616b78ef65c48ed130084a3418cfc4dc4e8f6db8` | `6a940bcc19645b00678932710c10ac68389b69659fbfb71b9275452c952a38e3` |
| Assembled | `cbb3d41ea77de5e701d758e4ef5f90ef488b5be5ae688bb39822b244caedf863` | `5c75a2763646d76567c642e9bd9cf98e9ba7544b881f0e1c8dc40df9fef91c9c` |
