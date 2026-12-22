"""The certificate checker for the largest positive time step: the faults of the original, and the repair.

`original/derive_bound.py` accepts five false certificates (A to E).  We repaired `check` after that run and
after seeing them.  The repaired `check` still has a known fault, which we have not repaired: it prints a false
upper number for certificate F.  These tests run `check` only, never the search."""
import copy
import hashlib
import importlib.util
import itertools
import json
import pathlib
import re
import subprocess
import sys
from fractions import Fraction

import pytest

HERE = pathlib.Path(__file__).resolve().parents[1] / "research" / "next-paper" / "derived-cfl"
FIX = HERE / "fixtures"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    old, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    limit = sys.getrecursionlimit()             # both scripts raise it at import
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.dont_write_bytecode = old
        sys.setrecursionlimit(limit)
    return mod


SCRIPTS = {"derived_cfl_original": HERE / "original" / "derive_bound.py",
           "derived_cfl_repaired": HERE / "derive_bound_repaired.py"}
OLD, NEW = (_load(name, path) for name, path in SCRIPTS.items())


@pytest.fixture(autouse=True)
def recursion_limit():
    """the limit that the scripts set for themselves, for the tests of this file only"""
    old = sys.getrecursionlimit()
    sys.setrecursionlimit(20000)
    yield
    sys.setrecursionlimit(old)


def test_loading_the_scripts_keeps_the_recursion_limit():
    sys.setrecursionlimit(5000)                 # not the scripts' own 20000; the fixture restores the old limit
    for name, path in SCRIPTS.items():
        _load(name, path)
        assert sys.getrecursionlimit() == 5000, name


def run(mod, problem, cert):
    lines = []
    return mod.check_data(problem, cert, lines.append), lines


def pair(key):
    d = json.loads((FIX / f"false_{key}.json").read_text())
    return d["problem"], d["certificate"]


@pytest.fixture(scope="module")
def good():
    return json.loads((FIX / "problem.json").read_text()), json.loads((FIX / "certificate.json").read_text())


# ---------------------------------------------------------------- the original and the five false pairs

def test_original_is_unchanged():
    assert hashlib.sha256((HERE / "original" / "derive_bound.py").read_bytes()).hexdigest() == \
        "00afaf9c44eaad835bb7d23ea9dab72bc0d4474edcacc6c0576ddfbdf8e5adc4"


@pytest.mark.parametrize("key", "ABCDE")
def test_original_accepts_the_false_pairs(key):
    rc, lines = run(OLD, *pair(key))
    assert rc == 0 and lines[-1] == "CHECK PASSED"


@pytest.mark.parametrize("key, code, reason", [
    ("A", 1, "outer cell is not excluded in every sign case"),
    ("B", 1, 'only certificates of kind "cells" are accepted'),
    ("C", 1, "the flux does not scale like speed times the kept component"),
    ("E", 4, "CHECK INCOMPLETE: no upper number"),
])
def test_repaired_refuses(key, code, reason):
    rc, lines = run(NEW, *pair(key))
    assert rc == code and reason in lines[-1]
    assert "CHECK PASSED" not in "\n".join(lines)


def test_repaired_prints_the_condition_of_D():
    rc, lines = run(NEW, *pair("D"))
    text = "\n".join(lines)
    assert rc == 6 and "conditional: domain regularity not shown" in lines
    assert "radicand in pair_hypotheses: ((-xL^(2)) * hL)" in text
    assert "CHECK PASSED" not in text and "lower = 2   certified" not in text


# ---------------------------------------------------------------- a known fault that we have not repaired
# `check_upper` never evaluates the physical flux or the entry of `numerical_flux` that is not kept.  At the
# witness of false_F.json that entry is sqrt(-1), so the witness is not admissible and the upper number is false.
# The next test records the WRONG verdict.  If it fails because the checker got better, change the text of
# README.md, ARGUMENT.md and this file.  It does not say that the verdict is right.

def test_known_unrepaired_fault_false_upper_number_of_F():
    problem, cert = pair("F")
    rc, lines = run(NEW, problem, cert)
    assert rc == NEW.CONDITIONAL == 6
    assert "upper = 2   certified by the failing case" in lines                                 # false
    assert "  radicand in numerical_flux: (hL + (-hR))" in lines
    rc, lines = run(NEW, problem, {"upper": cert["upper"]})
    assert rc == NEW.NO_LOWER == 5
    assert "upper = 2   certified by the failing case" in lines                                 # false
    assert not any("radicand" in line for line in lines)            # at exit 5 there is not even a warning


def test_unused_flux_entry_of_F_is_undefined_at_the_witness():
    problem, cert = pair("F")
    assert problem["numerical_flux"] == ["hL", "sqrt(hL-hR)"] and problem["keep_positive"] == problem["state"][0] == "h"
    h1, h2, h3 = (Fraction(s["h"]) for s in cert["upper"]["states"])
    lam = Fraction(cert["upper"]["lam"])
    assert h1 - h2 == -1                                            # the radicand on face (1, 2): no real root
    assert h2 - lam * (h2 - h1) == 0                                # the "failure" that the check sees
    # Where both roots are real, h1 >= h2 >= h3 > 0, so h2 - lam*(h2 - h1) >= h2 > 0 for every lam > 0:
    # this problem has no failing case at all, and every finite upper number is false.


def test_exit_codes_differ():
    codes = [NEW.PASSED, NEW.FAILED, NEW.NO_UPPER, NEW.NO_LOWER, NEW.CONDITIONAL]
    assert len(set(codes) | {2, 3}) == 7            # 2: argparse, 3: an unfinished derive


def test_command_line_good_pair():
    p = subprocess.run([sys.executable, "-B", str(HERE / "derive_bound_repaired.py"), "check",
                        str(FIX / "problem.json"), str(FIX / "certificate.json")], capture_output=True, text=True)
    assert p.returncode == 0
    assert p.stdout.splitlines() == ["lower = 333/400   certified (3905 leaf cells)",
                                     "upper = 442853/500000   certified by the failing case",
                                     "upper - lower = 26603/500000", "CHECK PASSED"]


def test_missing_lower_is_incomplete(good):
    problem, cert = good
    rc, lines = run(NEW, problem, {"lower": None, "upper": cert["upper"]})
    assert rc == 5 and "CHECK INCOMPLETE: no lower number" in lines[-1]
    assert run(NEW, problem, {})[0] == 5


# ---------------------------------------------------------------- mutants of the good certificate

def first_m(t):
    """(list, index) of the first multiplier leaf"""
    for i, x in enumerate(t):
        r = None
        if isinstance(x, list):
            if x and x[0] == "m":
                return t, i
            r = first_m(x)
        elif isinstance(x, dict):
            r = first_m(x["trees"])
        if r:
            return r
    return None


def m_raised(p, c): c["lower"]["proved_for"] = "84/100"
def m_no_gap(p, c): c["lower"]["value"] = c["lower"]["proved_for"]
def m_above_upper(p, c): c["lower"].update(value="9/10", proved_for="91/100")
def m_outer_removed(p, c): c["lower"]["outer"][0].pop()
def m_orthant_removed(p, c): c["lower"]["outer"].pop()
def m_weight(p, c): c["lower"]["chart"]["weights"][0][2] = c["lower"]["chart"]["weights"][0][5] = "2"
def m_weight_one_cell(p, c): c["lower"]["chart"]["weights"][0][2] = "2"
def m_normalised(p, c): c["lower"]["chart"]["normalised"] = [0, 1, 2]
def m_x0(p, c): c["lower"]["chart"]["x0"] = False
def m_float(p, c): c["lower"]["value"] = 0.8325
# (cell 3 may be replaced by cell 2: the flow there is supersonic, so F23 does not depend on cell 3)
def m_state(p, c): c["upper"]["states"][0] = dict(c["upper"]["states"][1])
def m_upper(p, c): c["upper"]["value"] = "88/100"
def m_speed(p, c): p["speed"] = p["speed"].replace("abs", "9/10*abs")
def m_hypothesis(p, c): p["pair_hypotheses"] = [h.replace("2*", "3*", 1) for h in p["pair_hypotheses"]]


def m_leaf_p(p, c):
    t, i = first_m(c["lower"]["outer"])
    t[i] = "p"


def m_leaf_den(p, c):
    t, i = first_m(c["lower"]["outer"])
    t[i][1] = t[i][1] * 3 // 2 + 1


def m_leaf_negative(p, c):
    t, i = first_m(c["lower"]["outer"])
    e = t[i][2][0][1][0][1][0]
    e[1] = -1000 * abs(e[1]) - 1


def m_case_removed(p, c):
    next(t for t in c["lower"]["outer"][0] if isinstance(t, dict))["trees"].pop()


def m_wrong_index(p, c):
    o = c["lower"]["outer"][0]
    i = next(i for i, t in enumerate(o) if isinstance(t, int))
    o[i] = 1 - o[i]


def m_leaf_to_exclusion(p, c):
    o = c["lower"]["outer"][0]
    o[next(i for i, t in enumerate(o) if isinstance(t, dict))] = 0


MUTANTS = [
    (m_raised, "leaf: "),
    (m_no_gap, "lower must be smaller than the number for which the inequality is proved"),
    (m_above_upper, "leaf: "),
    (m_outer_removed, "outer tree incomplete"),
    (m_orthant_removed, "wrong number of outer orthants"),
    (m_weight, "scaling: "),
    (m_weight_one_cell, "chart: weights"),
    (m_normalised, "chart: "),
    (m_x0, "homogenis"),
    (m_float, "0.8325 is not allowed here"),
    (m_state, "failing case: the updated component is not shown <= 0"),
    (m_upper, "failing case: lam*S <= upper does not hold"),
    (m_speed, "outer cell is not excluded"),
    (m_hypothesis, "leaf: "),
    (m_leaf_p, "leaf: a coefficient is negative"),
    (m_leaf_den, "leaf: multiplier identity fails"),
    (m_leaf_negative, "leaf: multiplier identity fails"),
    (m_case_removed, "a sign case is missing"),
    (m_wrong_index, "outer cell is not excluded"),
    (m_leaf_to_exclusion, "outer cell is not excluded"),
]


@pytest.mark.parametrize("change, reason", MUTANTS, ids=[m[0].__name__ for m in MUTANTS])
def test_mutant_is_rejected(good, change, reason):
    problem, cert = copy.deepcopy(good)
    change(problem, cert)
    assert (problem, cert) != good
    rc, lines = run(NEW, problem, cert)
    assert rc == 1 and lines[-1].startswith("CHECK FAILED") and reason in lines[-1], lines


# ---------------------------------------------------------------- our own attacks on the repaired check
# Upwind transport to the right: K2' = h2 - lam*(h2 - h1), speed 1, so the largest number is exactly 1.
# Every lower number above 1 and every upper number below 1 is false.

def upwind(**kw):
    p = {"state": ["h", "x"], "domain": {"h": "positive"}, "flux": ["h", "0"], "numerical_flux": ["hL", "0"],
         "speed": "1", "keep_positive": "h"}
    return {**p, **kw}


STATES = [{"h": 1, "x": 0}, {"h": 2, "x": 0}, {"h": 1, "x": 0}]


def claim(outer, value=2, proved=3, chart=None, **lower):
    ch = {"state_power": 1, "shear": 0, "param": {}, "normalised": [], "weights": [], "x0": True, **(chart or {})}
    return {"lower": {"value": value, "proved_for": proved, "chart": ch, "outer": outer, **lower},
            "upper": {"value": 3, "lam": 2, "states": STATES}}


def low_upper(states=STATES):
    """the false claim that lam*S = 1/2 already fails"""
    return {"lower": None, "upper": {"value": "1/2", "lam": "1/2", "states": states}}


def leaf(*trees, phi=(0, 0, 0, 0), den=1):
    return {"phi": list(phi), "den": den, "trees": [list(t) for t in trees]}


def same(t, **kw):
    """one outer leaf in both orthants, with the same one-leaf tree in all four cases"""
    return [[leaf([t], [t], [t], [t], **kw)]] * 2


def with_param(coefficient):
    p = upwind(parameters={"g": "positive"}, numerical_flux=["g*hL", "0"], speed="g")
    c = claim(same("p", phi=(0,) * 5), chart={"param": {"g": coefficient}})
    c["upper"]["parameters"] = {"g": 1}
    return p, c


ATTACKS = {
    "drop every outer cell, negative index": (upwind(), claim([[-1], [-1]]), "not excluded"),
    "drop every outer cell, boolean index": (upwind(), claim([[False], [False]]), "not allowed here"),
    "drop a cell that is empty in the first case only":
        (upwind(pair_hypotheses=["xR < 0", "xR < 1"]), claim([[2], [2]]), "not excluded in every sign case"),
    "drop a cell by a hypothesis on the left neighbour":
        (upwind(pair_hypotheses=["xL < 0"]), claim([[2], [2]]), "not excluded"),
    "empty outer trees": (upwind(), claim([[], []]), "outer tree incomplete"),
    "direct leaves with a zero splitting function": (upwind(), claim(same("p")), "a coefficient is negative"),
    "exclude inner cells by a constraint that can hold": (upwind(), claim(same(0)), "cell is not excluded"),
    "multiplier with denominator 0": (upwind(), claim(same(["m", 0, []])), "multiplier identity fails"),
    "multiplier with a negative denominator": (upwind(), claim(same(["m", -1, []])), "multiplier identity fails"),
    "negative denominator of the splitting function": (upwind(), claim(same("p", den=-1)), "bad splitting function"),
    "kind zero with another spelling": (upwind(), claim([[], []], value=0, kind="Zero"), "only certificates"),
    "infinite value, finite proof": (upwind(), claim(same("p"), value="infinity"), "infinite bound"),
    "parameter mapped to 0": (*with_param([0, 1]), "chart: parameter"),
    "parameter mapped to a negative number": (*with_param([-1, 1]), "chart: parameter"),
    "kept component normalised with a false weight":
        (upwind(), claim(same("p", phi=(0, 0, 0)), chart={"normalised": [0], "weights": [[1, 0, 1, 1, 0]]}),
         "not homogeneous"),
    "weights that differ between centre and neighbour":
        (upwind(), claim(same("p"), chart={"normalised": [0], "weights": [[1, 0, 0, 0, 0]]}), "chart: weights"),
    "domain contradicted by parameters":
        (upwind(domain={"h": "positive", "g": "positive"}, parameters={"g": "real"}), claim(same("p")), "declared twice"),
    "restriction under an unknown key": (upwind(restriction=["hL < hR"]), claim(same("p")), "unknown entry"),
    "upper number below the true one": (upwind(), low_upper(), "not shown <= 0"),
    "upper number at a state outside the domain":
        (upwind(), low_upper([{"h": -2, "x": 0}, {"h": 1, "x": 0}, {"h": 1, "x": 0}]), "is not positive"),
    "upper number against a hypothesis":
        (upwind(pair_hypotheses=["hR < hL"]), {"lower": None, "upper": claim([])["upper"]}, "hypothesis"),
}


@pytest.mark.parametrize("name", ATTACKS)
def test_attack_fails(name):
    problem, cert, reason = ATTACKS[name]
    rc, lines = run(NEW, problem, cert)
    assert rc == NEW.FAILED and reason in lines[-1], lines


@pytest.mark.parametrize("hypothesis, offender", [
    ("0 < 1 + abs(1/xL)", "divisor in pair_hypotheses: xL"),
    ("0 < 1 + abs(xL^(-1))", "divisor in pair_hypotheses: xL"),
    ("0 < 1 + abs(xL)^(1/2)", "radicand in pair_hypotheses: abs(xL)"),
    ("0 < 1 + 1/(hL + hR - hR)", "divisor in pair_hypotheses: ((hL + hR) + (-hR))"),
    ("0 < 1 + sqrt(xL^2)", "radicand in pair_hypotheses: xL^(2)"),
])
def test_unproved_regularity_is_listed(hypothesis, offender):
    pb = NEW.Problem(upwind(pair_hypotheses=[hypothesis]))
    assert offender in NEW.irregular(pb)


def test_regular_problems_are_recognised(good):
    assert NEW.irregular(NEW.Problem(good[0])) == []
    assert NEW.irregular(NEW.Problem(upwind(numerical_flux=["hL", "1/xL"]))) == ["divisor in numerical_flux: xL"]


@pytest.mark.parametrize("text, reason", [
    ('{"lower": null, "lower": null}', "same key twice"),
    ('{"lower": {"value": NaN, "chart": {"x0": true}}}', "nan is not allowed"),
    ('{"lower": ', "JSONDecodeError"),
])
def test_bad_files_fail(tmp_path, text, reason):
    (tmp_path / "c.json").write_text(text)
    lines = []
    assert NEW.check(FIX / "problem.json", tmp_path / "c.json", lines.append) == 1
    assert reason in lines[-1]


def one_leaf_proof(chart, V, case, phi, proved):
    """is there a one-leaf tree for this case: direct, an exclusion, or a constraint times one generator?"""
    n = range(len(case.cons))
    for t in ["p", *n] + [["m", 1, [[i, [[0, [[j, 1]]]]]]] for i in n for j in range(chart.m)]:
        try:
            NEW.check_outer_leaf(chart, (V, [case]), leaf([t], phi=phi), proved)
            return True
        except NEW.Bad:
            pass
    return False


def search_family(problem, proved):
    """tries every splitting function with coefficients 0..3 (denominator 1), without splitting a cell"""
    chart = NEW.Chart(NEW.Problem(problem), claim([])["lower"]["chart"])
    V = NEW.unit(chart.m)
    return all(any(all(one_leaf_proof(chart, V, case, phi, proved) for case in cases)
                   for phi in itertools.product(range(4), repeat=chart.mo))
               for _, cases in NEW.build_all(chart))


def test_family_search_proves_the_true_number_and_nothing_above():
    assert search_family(upwind(), "1")             # the control: the family does contain proofs
    assert not search_family(upwind(), "1001/1000")
    assert not search_family(upwind(), "3")


def test_identities_of_the_roe_argument():
    p = subprocess.run([sys.executable, "-B", str(HERE / "roe_identities.py")], capture_output=True, text=True)
    assert p.returncode == 0 and p.stdout.splitlines()[-1] == "ALL IDENTITIES HOLD", p.stdout + p.stderr
    assert "sign cases: 24, 12 for each sign of v2" in p.stdout and p.stdout.count("dropped: ") == 6


def test_replay_of_the_second_reader():
    """independent_audit.py reads only certificate.json in the current folder.  Its checks are `assert`
    statements: -I ignores PYTHONOPTIMIZE, which would switch them off."""
    p = subprocess.run([sys.executable, "-I", "-B", str(HERE / "independent_audit.py")], cwd=FIX,
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    last = {k: int(n) for k, n in re.findall(r"'(\w+)': (\d+)", p.stdout.splitlines()[-1])}
    assert last == {"outer": 12, "drop": 6, "p": 919, "excl": 2070, "m": 916}
    assert last["p"] + last["excl"] + last["m"] == 3905
