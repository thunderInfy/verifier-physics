# Replay a local Rusanov first-prefix certificate

Run this research demo from the repository root with the
[pinned Lean toolchain](../../../lean/lean-toolchain) and prebuilt packages.
The command uses the absolute directories in `LEAN_PATH` when set. Otherwise
it looks under `lean/.lake/packages/*/.lake/build/lib/lean`.

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-check/check.py 1/2 research/numspec-semantics/rational-check/half.json
```

```text
accepted c=1/2 N=12 checker_calls=31
```

## Inputs

The verifier supplies the expected CFL bound `c` as the first argument.
Use a positive reduced ASCII fraction `p/q` without signs or leading zeros.
Write one as `1/1`. The certificate cannot select the bound.

The second argument names a UTF-8 JSON file of at most 4096 bytes. Supply
exactly `[N,lam,u,v]` as in [half.json](half.json).

- `N` is an integer from 1 through 64. It claims the least failing prefix
  length in the [rational enumeration](../rational-encoding/Encoding.lean).
- `lam` is the step ratio. Each of `u` and `v` is an array of three states.
  Encode every ratio and state as a reduced pair of JSON integers
  `[numerator,denominator]` with a positive denominator. Use `[0,1]` for zero.
- The numerator and denominator of `c` and of each state are limited to 32
  decimal digits each. Only `lam` allows 33 digits per component. A minus
  sign does not count. Negative zero, floats, nonfinite values, booleans,
  strings and extra fields are unsupported.

## Verdicts and checker calls

[The command](check.py) evaluates
[`checkFirstCenter c N w`](../rational-center-validation/CenterValidation.lean)
once. Any supplied witness can qualify, including one that changes multiple
coordinates. A failed witness check or incorrect depth costs one checker
call. Otherwise the checker probes only `levels (N - 1)` to establish
minimality. It needs no discovery trace and never searches at `N`.

| Exit | Meaning |
| --- | --- |
| 0 | The witness refutes real monotonicity at this bound and `N` is the least failing prefix length. |
| 1 | The supplied certificate fails. This gives no positive safety guarantee, even on the claimed prefix. |
| 2 | The input is malformed or unsupported, or replay failed. There is no verdict. |

The counts below measure calls to [`check`](../Checker.lean). For acceptance
the count is `1 + d * (d - 1)` for `d` distinct predecessor states.

| Bound | Certificate | Verdict | Checker calls |
| --- | --- | --- | ---: |
| 1/2 | Supplied example at 12 | Accepted | 31 |
| 1/2 | Same witness at 11 | Rejected | 1 |
| 1/3 | Supplied example at 12 | Rejected | 1 |
| 1/2 | Valid violation at 24, already preceded by a failure | Rejected | 14 |

The depth-24 [control](../rational-center-validation/replay.py) uses

```json
[24,[1,2],[[2,3],[-1,1],[2,3]],[[2,3],[-2,3],[2,3]]]
```

### One step ratio at two bounds

Use the same certificate file for both bounds below.

```json
[62,[173913043478260869565217391304315,399999999999999999999999999999924],[[3,4],[-4,5],[3,4]],[[3,4],[-3,4],[3,4]]]
```

| Bound | `p/q` | `23p - 8q` | Verdict | Checker calls |
| --- | --- | ---: | --- | ---: |
| `c_hi` | `34782608695652173913043478260863/99999999999999999999999999999981` | 1 | Accepted | 1191 |
| `c_lo` | `34782608695652173913043478260865/99999999999999999999999999999987` | -1 | Rejected | 1 |

Here `lam = 5 * c_hi / 4` has two 33-digit components. At the middle
state of `u`, the product `lam * 4/5 = c_hi` reaches the box boundary.
It exceeds `c_lo`, so the same witness fails the box check there.

## What Lean proves

The kernel checks the generic implication `replay_sound`. For
`s = ⟨Paper.localFlux, c⟩`, a true result implies both `¬ s.holds` and
`IsLeast {B | ¬ HoldsOn s (levels B)} N`. The proof uses
`checkFirstCenter_fst`, [`checkFirstPrefix_iff`](../rational-certificate/Certificate.lean)
and [`sound`](../Checker.lean). [`HoldsOn`](../rational-levels/Levels.lean)
ranges over all positive real step ratios for states in the given prefix.

The concrete result comes from Lean's `#eval`. Applying the implication to
this run relies on that computation and on Python's parsing, integer
formatting, process I/O and transcript checks. The command requires all
111 ordered validation axiom reports plus the report for `replay_sound`
with exactly `propext`, `Classical.choice` and `Quot.sound`. It expects a
single result line. Extra output, warnings, errors and timeouts fail replay.

Run the [focused tests](test_check.py) without starting Lean.

```sh
uv run --no-project --offline --no-cache python3 -B -O research/numspec-semantics/rational-check/test_check.py
```
