# A6 single-method toys: expected vs got (v4+A6), with main's v4 and the frozen reader beside

Entry 20261211T223154Z. v4+A6 = tripwire_v4.py + dispatch_unique.py as in this tree; main v4 = tripwire_v4.py + evalpoly_sum.py (without A6); frozen = a3prime/tripwire_a3.py + a3prime/reader. Checks: run_toys_a6r2.checks (verdicts, reason codes, tags, absent tags, scope, A6 state, the reader's reason text). 'main (entry)' is the verdict the entry expects of v4+A6 before the code change. Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_a6s.py [--out DIR]`.

| toy | entry | expected | v4+A6 counted | v4+A6 reader reason | a6 | single-method yes | main (entry) | main v4 | frozen | pass |
|---|---|---|---|---|---|---|---|---|---|---|
| key_abstract_state | S13 | UNKNOWN (external call) | UNKNOWN [overload:package-math] | UNKNOWN: external call: cons2prim (ambiguous dispatch: 1 method may apply: cons2prim(u::SVector, equations::CompressibleEulerEquations1D) at src/equations.jl:5) | refused: cons2prim(AbstractVector, CompressibleEulerEquations1D) [scan] -> refused (ambiguous) |  | UNKNOWN | UNKNOWN (external call: cons2prim) | UNKNOWN (as expected) | yes |
| shadowed_tabled_name | S14 | UNKNOWN (external call) | UNKNOWN [overload:package-math] | UNKNOWN: external call: axis_weight (A6: no applicable method shown: the only method axis_weight(o::OrientationKind) at src/equations.jl:14 is no: Integer and OrientationKind are disjoint) | refused: axis_weight(Integer) [scan] -> refused (single) | cons2prim(None, CompressibleEulerEquations1D) [scan] | UNKNOWN | UNKNOWN (external call: axis_weight) | UNKNOWN (as expected) | yes |

2 / 2 as expected (v4+A6). Frozen reader: 2 of 2 fixed frozen verdicts as expected.
v4+A6 counted verdict equal to the entry's 'main' verdict on 2 of 2.

v4+A6 crashes: 0.

