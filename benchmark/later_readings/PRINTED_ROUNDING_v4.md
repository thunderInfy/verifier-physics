# Set 4: the computed value for printed rounding (r1, ssp54)

Date: 2026-12-01.

This file applies the last follow-up line of section 11 of `benchmark/READING_POLICY_PREREG.md` ("The computed value
for printed rounding in set 4, fixed before it is computed") and the printed-rounding line above it, to the one row
they name: reader `r1`, spec `ssp54-printed-coefficient`, kind `ssp_coefficient`, printed value 1.508, verdict
`REFUTED`.

## Inputs

- `benchmark/READING_POLICY_PREREG.md` on main (commit `78574f4`): sha256
  `ed880fa389b7f16af7f2c0a4367a2e36fae8e03e713afcd644fcb01ec4cfbacc`.
- `benchmark/later_readings/specs_v4_r1.json` on main: sha256
  `d324b187c44050591f54f563deca4633bd0810a331b032b3c90703776dc6ee9d`, equal to the hash in the prereg line.
- The pin's checker commit (`benchmark/later_readings/V4_PIN.md`): `49ecde2ca192d7496d1b46e32b5c3015eda6ca0b`,
  checked out in a scratch git worktree at `/tmp/pin49` (removed afterwards).

## The call

Run once, from a fresh environment of the pin's tree (`uv run --project /tmp/pin49 python -I /tmp/w0428_ssp54.py`).
No other spec of set 4 was evaluated.

```python
import json

import physverify
from physverify.schemes.ssp_class import ssp_coefficient

SPECS = "/home/quetictech/dev/office/worktrees/w0428/benchmark/later_readings/specs_v4_r1.json"
spec = json.load(open(SPECS))["specs"]["ssp54-printed-coefficient"]
print("physverify:", physverify.__file__)
out = ssp_coefficient(spec)
print(json.dumps(out, indent=1, default=str))
```

Full output (stdout and stderr; the first five lines are uv creating the environment):

```
Using CPython 3.12.3 interpreter at: /usr/bin/python3
Creating virtual environment at: /tmp/pin49/.venv
   Building physverify @ file:///tmp/pin49
      Built physverify @ file:///tmp/pin49
Installed 10 packages in 32ms
physverify: /tmp/pin49/physverify/__init__.py
{
 "check": "ssp_coefficient",
 "status": "REFUTED",
 "guarantee": "exact (Python Fraction arithmetic; not replayed in Lean)",
 "claim": "C(the stated method) = 1.508",
 "detail": "C = in [15276479155009490048931719458470601141791155039571/10129081844847217518661850253203703983563222286336, 30552958310018980098414783370904308497403864916145/20258163689694435037323700506407407967126444572672) (exact: an admissible Shu-Osher form with ratio C, and a class witness above C)",
 "witness": {
  "C": "in [15276479155009490048931719458470601141791155039571/10129081844847217518661850253203703983563222286336, 30552958310018980098414783370904308497403864916145/20258163689694435037323700506407407967126444572672)",
  "binding entries": [
   "P_30",
   "P_31",
   "P_40",
   "P_41"
  ]
 },
 "assumptions": [
  "C is the radius of absolute monotonicity of the Butcher tableau (ssp.py)"
 ]
}
```

## The value C

`C` is an enclosure, `lo <= C < hi`:

- lo = 15276479155009490048931719458470601141791155039571/10129081844847217518661850253203703983563222286336
- hi = 30552958310018980098414783370904308497403864916145/20258163689694435037323700506407407967126444572672
- width hi - lo = 551344453963106213821554837003/20258163689694435037323700506407407967126444572672 (about 2.7 x 10^-20)
- to 6 decimal digits: lo = 1.508180, hi = 1.508180, so C = 1.508180.

## The bound

Printed value 1.508, d = 3 digits after the point, bound 0.5 x 10^-3 = 1/2000 = 0.0005. Since C is an enclosure,
the bound must hold at both ends. Exact differences (Python `fractions.Fraction`):

- |lo - 1.508| = 227966622485753848706159579926941822226978972039/1266135230605902189832731281650462997945402785792000,
  about 1.800492 x 10^-4 <= 1/2000.
- |hi - 1.508| = 455933244971507766330375905242160372148312569453/2532270461211804379665462563300925995890805571584000,
  about 1.800492 x 10^-4 <= 1/2000.

So |C - 1.508| lies in an interval of width 2.7 x 10^-20 around 1.800492 x 10^-4, within the bound.

## Decision

The row `r1`, `ssp54-printed-coefficient` is labelled `printed_rounding`. Nothing else is recomputed or relabelled.

The verdict `REFUTED` stands as recorded; this file adds a label only.
