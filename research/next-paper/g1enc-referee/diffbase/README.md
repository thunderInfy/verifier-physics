# Diff baseline: format examples

`examples/` holds five statement files (`statements/<tag>.lean`) with their specs (`specs/<kernels|variational>/`)
and `examples.json` (tag, spec, claim_index, kind), one per claim kind of the benchmark: `update_conserves` (a
kernel), `update_conserves_order_p` (an update map), `discrete_momentum_conserved` and `del_equations`, plus a second
`discrete_momentum_conserved` file with one deliberately wrong constant (its `"planted"` entry says which), so a
script can be tested on a mismatch. None of them is one of the 24 benchmark units, and no formula in them (Ld, J,
P, Phi, cs, R) equals a piece of any benchmark statement. Two specs come from the benchmark's store
(`anharmonic-trapezoid`, `isotropic-oscillator-mixed-quadrature`, both outside the 24). Three were written for these
examples (`sources/`; their claims are true, checked with exact arithmetic and never run in Lean). The files are
printed by the same code as the referee bundle v2 (writer statement, `build_v2.render`, specs through
`build_v2.redact_spec`), so the format is the benchmark's. `make_examples.py` writes them deterministically; `uv run
python research/next-paper/g1enc-referee/diffbase/make_examples.py --check` checks that the files are up to date and
that no example is a benchmark unit or shares a formula with one.

`diffbase.py` is the checker written blind from these examples (frozen, never edited); its run on b0-b4 and its score
are in `../results/diffbase/DIFFBASE.md` (not preregistered).
