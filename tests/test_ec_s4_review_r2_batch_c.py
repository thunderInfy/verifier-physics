"""Stage 4 reader, review round 2, batch C (3D compressible Euler seeds; benchmark/ec_s4/review_r2/r2c_*.py).

1. Every 3D seed comes out 'EC and consistent' from the ground truth, and the per-component 3D transcription agrees
   with the d-generic seeds of r2_seeds.py evaluated at d = 3 (two transcriptions of the same textbook formulas).
2. The 3D operators produce what they say (component swaps over 1..3, orientation-body swaps) and their mutants come
   out not EC.
3. A fixed seeded subset of batch C has 0 false VERIFIED, 0 false REFUTED, 0 crashes.
"""
import random
import sys
from pathlib import Path

import mpmath
import pytest

ROOT = Path(__file__).resolve().parents[1]
R2 = ROOT / "benchmark" / "ec_s4" / "review_r2"
sys.path.insert(0, str(R2))

import r2_run as RUN  # noqa: E402
import r2_seeds as S  # noqa: E402
import r2_truth as T  # noqa: E402
import r2c_mutate3d as M3  # noqa: E402
import r2c_seeds3d as C3  # noqa: E402
from r2_printer import print_case  # noqa: E402
from r2_tree import _mpf, eval_flux  # noqa: E402


@pytest.mark.parametrize("name", sorted(C3.all_seeds()))
def test_3d_seeds_are_ec_and_consistent(name):
    lab = T.label(C3.all_seeds()[name])
    assert lab["label"] == "EC" and lab["consistent"] is True and lab["tadmor"] is True


def test_3d_transcription_agrees_with_generic_seeds():
    gen = {"chandrashekar3d_o": S.chandrashekar(3, "orientation"), "chandrashekar3d_n": S.chandrashekar(3, "normal"),
           "ranocha3d_o": S.ranocha(3, "orientation"), "ranocha3d_n": S.ranocha(3, "normal")}
    with mpmath.workdps(60):
        for name, f in C3.all_seeds().items():
            assert set(f["branches"]) == set(gen[name]["branches"])
            for p in T.points("euler3d", f["direction"], n=3):
                for o in f["branches"]:
                    for x, y in zip(eval_flux(f, p, o), eval_flux(gen[name], p, o), strict=True):
                        assert abs(_mpf(x) - _mpf(y)) < mpmath.mpf("1e-40"), (name, o)


def test_3d_operators():
    seeds = C3.all_seeds()
    sw = M3.op_swap_orient_branches(seeds["ranocha3d_o"])
    assert len(sw) == 3 and all(T.label(m)["label"] == "not EC" for _, m in sw)
    assert M3.op_swap_orient_branches(seeds["ranocha3d_n"]) == []
    ns = M3.op_swap_n3(seeds["chandrashekar3d_n"])
    assert {d.split(" at ")[0] for d, _ in ns} >= {"n1 -> n2", "n1 -> n3", "n3 -> n2"}
    assert all(T.label(m)["label"] == "not EC" for _, m in ns[:6])
    vs = M3.op_swap_v3(seeds["ranocha3d_o"])
    assert any("v3_ll -> v1_ll" in d for d, _ in vs)
    assert "swap_n12" not in M3.MUTANT_OPS and "swap_v12" not in M3.MUTANT_OPS


def test_3d_printer_orientation_chain():
    txt = print_case(C3.all_seeds()["chandrashekar3d_o"])["files"]["case.jl"]
    assert "orientation::Integer, equations::CompressibleEulerEquations3D" in txt
    assert "elseif orientation == 2" in txt and "\n    else\n" in txt
    assert "v3_ll = u_ll[4] / rho_ll" in txt and "u_ll[5]" in txt


def test_batch_c_subset_no_false_verdicts():
    cases, rng = RUN.build_cases(per_op=1, double=2, equiv_per_op=1, surf_sites=1, batch="C")
    pick = random.Random(20261213)
    keep = [c for c in cases if c["group"] == "seed"]
    keep += pick.sample([c for c in cases if c["group"] != "seed"], 40)
    for c in keep:
        c["truth"] = T.label(c["flux"])
    cases = RUN.run_all(keep)
    bad = [(c["id"], c["desc"], c["truth"]["label"], c["reader"]["verdict"], c["reader"]["reason"])
           for c in cases if c["outcome"] in ("false_verified", "false_refuted", "crash", "recheck_failed")]
    assert bad == []
    assert all(c["outcome"] == "ok" for c in cases if c["group"] == "seed")
