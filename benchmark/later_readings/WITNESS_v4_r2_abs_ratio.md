# Set 4: the witness of one REFUTED verdict (r2, shu-osher-3stage-abs-ratio-c1)

Date: 2026-12-01.

In `benchmark/later_readings/verdicts_v4_r2.json`, spec `shu-osher-3stage-abs-ratio-c1` (claim
`spiteri_ruuth_2002_ssp:05`, kind `ssp_class_preserves`) is `REFUTED` with an empty detail and no witness (the scorer
row of `docs/FAULTS.md`). This file records the counterexample the check produces, so that a reader can confirm the
refutation by hand. It is a diagnostic: it decides no label and changes no record. The procedure follows
`benchmark/later_readings/PRINTED_ROUNDING_v4.md`.

## Inputs

- `benchmark/later_readings/specs_v4_r2.json` on main (commit `b04af0a`): sha256
  `f4598cc1e6a023d4bc6b5ce5abcd92583de6f57e06bbfda35a7fb679a65f9336`.
- `benchmark/later_readings/verdicts_v4_r2.json` on main (commit `b04af0a`): sha256
  `0b29d8bfc96e29bbdae440adbcf56140aeed43d5d2d333487c3ff22a324bebc6`.
- The pin's checker commit (`benchmark/later_readings/V4_PIN.md`): `49ecde2ca192d7496d1b46e32b5c3015eda6ca0b`,
  checked out in a scratch git worktree at `/tmp/pin49` (removed afterwards).

The spec, as it stands in `specs_v4_r2.json`:

```json
{
 "name": "explicit 3-stage Shu-Osher methods, alpha_ik >= 0, rows summing to 1, abs(beta_ik) <= alpha_ik (betas of either sign): SSP under dt <= dt_FE",
 "claims": {
  "ssp_class": {
   "stages": 3,
   "c": "1",
   "families": [
    "alpha_nonneg",
    "alpha_row_sums_1",
    "abs_ratio_c"
   ]
  }
 }
}
```

## The call

At the pin, the kind `ssp_class_preserves` is decided by `physverify.schemes.ssp_class.ssp_class`
(`physverify/schemes/__init__.py`, table `CLASS_ONLY`); there is no function named `ssp_class_preserves`. The script
prints that mapping and calls the function once, on this spec only, from a fresh environment of the pin's tree
(`uv run --project /tmp/pin49 python -I /tmp/w0434_abs_ratio.py`). The specs path is this branch's worktree, whose
`specs_v4_r2.json` is the file on main (same commit, same hash).

```python
import json

import physverify
from physverify.schemes import CLASS_ONLY
from physverify.schemes.ssp_class import ssp_class

SPECS = "/home/quetictech/dev/office/worktrees/w0434/benchmark/later_readings/specs_v4_r2.json"
spec = json.load(open(SPECS))["specs"]["shu-osher-3stage-abs-ratio-c1"]
print("physverify:", physverify.__file__)
print("kind ssp_class_preserves dispatches to:", CLASS_ONLY["ssp_class_preserves"].__module__,
      CLASS_ONLY["ssp_class_preserves"].__name__, CLASS_ONLY["ssp_class_preserves"] is ssp_class)
out = ssp_class(spec)
print(json.dumps(out, indent=1, default=str))
```

Full output (stdout and stderr; the first five lines are uv creating the environment):

```
Using CPython 3.12.3 interpreter at: /usr/bin/python3
Creating virtual environment at: /tmp/pin49/.venv
   Building physverify @ file:///tmp/pin49
      Built physverify @ file:///tmp/pin49
Installed 10 packages in 99ms
physverify: /tmp/pin49/physverify/__init__.py
kind ssp_class_preserves dispatches to: physverify.schemes.ssp_class ssp_class True
{
 "check": "ssp_class",
 "status": "REFUTED",
 "guarantee": "exact (Python Fraction arithmetic; not replayed in Lean)",
 "claim": "every explicit 3-stage method in Shu-Osher form with coefficients satisfying alpha_nonneg, alpha_row_sums_1, abs_ratio_c keeps every convex property forward Euler keeps, for dt <= 1 * dt_FE",
 "detail": "a method in the class violates beta_10 >= 0, and one step at dt = 1 dt_FE leaves a convex set forward Euler keeps: u_3 = -4 < 0",
 "witness": {
  "counterexample": {
   "alpha": [
    [
     "1"
    ],
    [
     "1",
     "0"
    ],
    [
     "1",
     "0",
     "0"
    ]
   ],
   "beta": [
    [
     "-1"
    ],
    [
     "-1",
     "0"
    ],
    [
     "-1",
     "0",
     "0"
    ]
   ],
   "S": "[0, inf)",
   "F": {
    "1": "5",
    "-4": "4",
    "elsewhere": "F(x) = -x"
   },
   "forward Euler": "x + tF(x) >= 0 for every x >= 0 and t in [0, 1] (checked at the stage points; elsewhere it is (1 - t) x)",
   "u0": "1",
   "dt/dt_FE": "1",
   "stages": [
    "1",
    "-4",
    "-4",
    "-4"
   ],
   "leaves S": "u_3 = -4 < 0",
   "entry": "P_30"
  }
 },
 "assumptions": [
  "scalar counterexample; F is a function on the real line, defined pointwise"
 ]
}
```

The status is `REFUTED`, as recorded.

## The independent check

A separate script, Python `fractions.Fraction` only, no `physverify` import, with the witness typed in by hand
(`python3 -I /tmp/w0434_check.py`):

```python
from fractions import Fraction as Fr

# The witness of the pin's call, typed in by hand (no physverify import).
alpha = [[Fr(1)], [Fr(1), Fr(0)], [Fr(1), Fr(0), Fr(0)]]
beta = [[Fr(-1)], [Fr(-1), Fr(0)], [Fr(-1), Fr(0), Fr(0)]]
c = Fr(1)                       # the spec's c; the step is dt = c * dt_FE with dt_FE = 1
table = {Fr(1): Fr(5), Fr(-4): Fr(4)}


def F(x):
    return table[x] if x in table else -x


u0 = Fr(1)

print("1. The method is in the class the spec names (alpha_nonneg, alpha_row_sums_1, abs_ratio_c with c = 1):")
ok_class = True
for i, (ra, rb) in enumerate(zip(alpha, beta), 1):
    print(f"   row {i}: sum_k alpha_{i}k = {' + '.join(map(str, ra))} = {sum(ra)}")
    ok_class &= sum(ra) == 1
    for k, (a, b) in enumerate(zip(ra, rb)):
        print(f"     alpha_{i}{k} = {a} >= 0: {a >= 0};  c*|beta_{i}{k}| = {c}*|{b}| = {c * abs(b)} <= {a}: "
              f"{c * abs(b) <= a}")
        ok_class &= a >= 0 and c * abs(b) <= a
print("   in the class:", ok_class)

print("2. Forward Euler keeps S = [0, inf) for steps t in [0, 1] (dt_FE = 1):")
print("   x = 1: x + tF(x) = 1 + 5t, which is >= 1 > 0 for t in [0, 1]:",
      all(Fr(1) + t * F(Fr(1)) >= 0 for t in (Fr(0), Fr(1))))
print("   x >= 0, x != 1: F(x) = -x, x + tF(x) = (1 - t) x >= 0 for t in [0, 1]  (product of two numbers >= 0)")
print("   (F(-4) = 4 is a value at a point outside S, so it does not enter this condition.)")

print("3. One step at dt = c * dt_FE = 1 from u0 = 1 in S:")
dt = c * 1
u = [u0]
for i, (ra, rb) in enumerate(zip(alpha, beta), 1):
    terms, val = [], Fr(0)
    for k, (a, b) in enumerate(zip(ra, rb)):
        if a == 0 and b == 0:
            continue
        val += a * u[k] + dt * b * F(u[k])
        terms.append(f"{a}*u_{k} + {dt}*({b})*F(u_{k}) = {a}*{u[k]} + {dt}*({b})*{F(u[k])}")
    u.append(val)
    print(f"   u_{i} = {' + '.join(terms)} = {val}")
print("   stages:", [str(x) for x in u])
print("   u_3 = u_{n+1} =", u[3], "; in S = [0, inf):", u[3] >= 0)
print("REFUTED by hand:" , ok_class and u0 >= 0 and u[3] < 0)
```

Full output:

```
1. The method is in the class the spec names (alpha_nonneg, alpha_row_sums_1, abs_ratio_c with c = 1):
   row 1: sum_k alpha_1k = 1 = 1
     alpha_10 = 1 >= 0: True;  c*|beta_10| = 1*|-1| = 1 <= 1: True
   row 2: sum_k alpha_2k = 1 + 0 = 1
     alpha_20 = 1 >= 0: True;  c*|beta_20| = 1*|-1| = 1 <= 1: True
     alpha_21 = 0 >= 0: True;  c*|beta_21| = 1*|0| = 0 <= 0: True
   row 3: sum_k alpha_3k = 1 + 0 + 0 = 1
     alpha_30 = 1 >= 0: True;  c*|beta_30| = 1*|-1| = 1 <= 1: True
     alpha_31 = 0 >= 0: True;  c*|beta_31| = 1*|0| = 0 <= 0: True
     alpha_32 = 0 >= 0: True;  c*|beta_32| = 1*|0| = 0 <= 0: True
   in the class: True
2. Forward Euler keeps S = [0, inf) for steps t in [0, 1] (dt_FE = 1):
   x = 1: x + tF(x) = 1 + 5t, which is >= 1 > 0 for t in [0, 1]: True
   x >= 0, x != 1: F(x) = -x, x + tF(x) = (1 - t) x >= 0 for t in [0, 1]  (product of two numbers >= 0)
   (F(-4) = 4 is a value at a point outside S, so it does not enter this condition.)
3. One step at dt = c * dt_FE = 1 from u0 = 1 in S:
   u_1 = 1*u_0 + 1*(-1)*F(u_0) = 1*1 + 1*(-1)*5 = -4
   u_2 = 1*u_0 + 1*(-1)*F(u_0) = 1*1 + 1*(-1)*5 = -4
   u_3 = 1*u_0 + 1*(-1)*F(u_0) = 1*1 + 1*(-1)*5 = -4
   stages: ['1', '-4', '-4', '-4']
   u_3 = u_{n+1} = -4 ; in S = [0, inf): False
REFUTED by hand: True
```

The independent check agrees with the pin's witness.

## The counterexample in plain words

- The claim: every explicit 3-stage method in Shu-Osher form with alpha_ik >= 0, each row of alpha summing to 1, and
  |beta_ik| <= alpha_ik (c = 1, betas of either sign, all multiplying the same F) keeps every convex set S that
  forward Euler keeps, for dt <= dt_FE.
- The method: alpha_10 = alpha_20 = alpha_30 = 1, beta_10 = beta_20 = beta_30 = -1, every other coefficient 0. So
  every stage is u_i = u_0 - dt F(u_0). It is in the class: alpha >= 0, each row sums to 1, |beta_i0| = 1 <= 1 =
  alpha_i0, and beta_ik = 0 where alpha_ik = 0.
- S and F: S = [0, inf), dt_FE = 1, F(1) = 5, F(x) = -x for every other x (F(-4) = 4 is that same rule). Forward
  Euler keeps S for steps t in [0, 1]: at x = 1, 1 + 5t >= 1; at any other x >= 0, x - t x = (1 - t) x >= 0.
- The step: u_0 = 1 in S, dt = 1 = c dt_FE, so u_1 = u_2 = u_3 = 1 - 1 * 5 = -4.
- Why it is outside S: u_3 = -4 < 0, and S = [0, inf). The step at the claimed step size leaves a convex set that
  forward Euler keeps, so the class claim is false as the spec states it.

The verdict REFUTED stands as recorded; this file adds its witness only.
