"""Row B36 on `global` bounds (benchmark/reading_layer_b.py, global_bound_verdict; line of 2026-12-02 in
READING_POLICY_PREREG section 11). The kind max_principle_incremental_form decides the LOCAL (stencil) principle;
for a claim read as `global` a VERIFIED carries, and a REFUTED counts only if its witness's output, recomputed in
Fractions, leaves [min u0, max u0]; otherwise UNKNOWN. `stencil` claims and other rows are unchanged."""

import copy
import importlib.util
import itertools
import json
import re
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import schemes
from physverify.schemes import incremental_form as I

ROOT = Path(__file__).resolve().parent.parent
M = "max_principle_incremental_form"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "benchmark" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


B = _load("reading_layer_b")
POLICY = ROOT / "benchmark" / "READING_POLICY.md"


def _claim(bounds: str) -> dict:
    items = [json.loads(b) for b in re.findall(r"```json\n(.*?)```", POLICY.read_text(), flags=re.S)]
    c = copy.deepcopy({it["id"]: it for it in items}["mfa_oslo_notes:14"]["claims"][0])
    c.update(class_family="incremental_form_scheme", property="maximum_principle", property_params={"bounds": bounds})
    return c


# a class whose members may take a negative C at some interfaces: C in [-1/10, 0], D = 0
CFG = {"C": "c", "D": "d", "conditions": ["-1/10 <= c", "c <= 0", "0 <= d", "d <= 0"]}


def _witness(at_y: int) -> dict:
    """A member that is the identity (point x: C = D = 0) at every interface but i+1/2 = at_y (point y: C = -1/10),
    on u = (0, 2, 1, 3, 0, 0): only cell at_y moves, v = u - (u_{i+1} - u_i)/10 there."""
    u = [Fraction(q) for q in (0, 2, 1, 3, 0, 0)]
    at = ["y" if i == at_y else "x" for i in range(len(u))]
    pts = {"x": {"c": Fraction(0), "d": Fraction(0)}, "y": {"c": Fraction(-1, 10), "d": Fraction(0)}}
    Cs = [pts[a]["c"] for a in at]
    Ds = [pts[a]["d"] for a in at]
    v = I.step(Cs, Ds, u)
    i = I.stencil_violation(u, v)
    st = (u[i - 1], u[i], u[(i + 1) % len(u)])
    return {"points": {n: {k: str(q) for k, q in p.items()} for n, p in pts.items()},
            "point at interface i+1/2": at,
            "C at the points": {n: str(p["c"]) for n, p in pts.items()},
            "D at the points": {n: str(p["d"]) for n, p in pts.items()},
            "u": [str(q) for q in u], "v": [str(q) for q in v],
            "i": i, "v_i": str(v[i]), "stencil min": str(min(st)), "stencil max": str(max(st)),
            "outside [min u, max u] too": not min(u) <= v[i] <= max(u)}


def _checks(ce: dict) -> list:
    return [{"check": B.MAX_CHECK, "status": "REFUTED", "detail": "", "witness": {"counterexample": ce}}]


INSIDE = _witness(2)     # cell 2: u = 1 between 2 and 3 -> v = 1 - 2/10 = 4/5 < 1 (stencil), > 0 (global)
OUTSIDE = _witness(3)    # cell 3: u = 3 (the global max) next to 0 -> v = 3 + 3/10 > 3


def test_the_hand_built_witnesses_are_local_refutations_the_kind_accepts():
    for ce in (INSIDE, OUTSIDE):
        assert I.replay_counterexample(CFG, "max", ce)
    assert (INSIDE["i"], INSIDE["v_i"], INSIDE["outside [min u, max u] too"]) == (2, "4/5", False)
    assert (OUTSIDE["i"], OUTSIDE["v_i"], OUTSIDE["outside [min u, max u] too"]) == (3, "33/10", True)
    assert not B.leaves_global_range(INSIDE) and B.leaves_global_range(OUTSIDE)


def test_mutation_a_witness_inside_the_global_range_gives_unknown_on_the_global_claim():
    c = _claim("global")
    b = B.lookup(c)
    assert (b["rule"], b["kind"]) == ("B36", M)
    assert B.global_bound_verdict(b, c, "REFUTED", _checks(INSIDE)) == ("UNKNOWN", B.LOCAL_WITNESS_INSIDE)
    assert B.LOCAL_WITNESS_INSIDE == "the local witness stays inside the global range"


def test_a_witness_that_leaves_the_global_range_keeps_refuted():
    c = _claim("global")
    assert B.global_bound_verdict(B.lookup(c), c, "REFUTED", _checks(OUTSIDE)) == ("REFUTED", None)


def test_stencil_claims_and_other_verdicts_are_unchanged():
    c = _claim("stencil")
    b = B.lookup(c)
    assert b["rule"] == "B36"
    for ce in (INSIDE, OUTSIDE):
        assert B.global_bound_verdict(b, c, "REFUTED", _checks(ce)) == ("REFUTED", None)
    g = _claim("global")
    for v in ("VERIFIED", "UNKNOWN", "SPEC_ERROR", "MALFORMED"):        # a VERIFIED of the local principle carries
        assert B.global_bound_verdict(B.lookup(g), g, v, _checks(INSIDE)) == (v, None)
    # another row (B32: a three-point conservative class, stencil bounds only) is not touched
    other = {**B.lookup(g), "rule": "B32"}
    assert B.global_bound_verdict(other, g, "REFUTED", []) == ("REFUTED", None)


@pytest.mark.parametrize("change", [
    lambda ce: ce.update(v=[ce["v"][0], *ce["v"][1:3], "3", *ce["v"][4:]]),    # the recorded output is not the step
    lambda ce: ce["C at the points"].update(y="-1/20"),                         # coefficients do not give the output
    lambda ce: ce.pop("u"),
    lambda ce: ce.update({"point at interface i+1/2": ce["point at interface i+1/2"][:-1]}),
])
def test_an_unreadable_or_inconsistent_witness_does_not_keep_refuted(change):
    ce = copy.deepcopy(OUTSIDE)
    change(ce)
    c = _claim("global")
    assert B.global_bound_verdict(B.lookup(c), c, "REFUTED", _checks(ce)) == ("UNKNOWN", B.LOCAL_WITNESS_INSIDE)
    # no deciding check, or a check that did not refute, keeps nothing either
    assert B.global_bound_verdict(B.lookup(c), c, "REFUTED", []) == ("UNKNOWN", B.LOCAL_WITNESS_INSIDE)
    other = [{**_checks(OUTSIDE)[0], "check": "incremental_form_tvd"}]
    assert B.global_bound_verdict(B.lookup(c), c, "REFUTED", other)[0] == "UNKNOWN"


@pytest.mark.parametrize("cfg", [
    {"C": "(nu^2 - nu)/2", "D": "(nu^2 + nu)/2", "conditions": ["0 < nu", "nu <= 1"], "global": ["nu"]},
    {"C": "C", "D": "D", "conditions": ["C >= 0", "D >= 0", "C + D <= 1"]},          # alternating member
    {"Q": "Q", "nu": "nu", "conditions": ["nu <= Q", "-nu <= Q", "Q <= 1"]},
    {"C": "(1 - nu)/2", "D": "(1 + nu)/2", "conditions": ["-1 <= nu", "nu <= 1"]},  # nu per interface
])
def test_the_kinds_own_refutations_leave_the_global_range(cfg):
    """The kind's REFUTED on the textbook classes keeps REFUTED on a global claim: its witness, as the runner
    passes it (deciding_checks), leaves [min u0, max u0]."""
    rep = schemes.check({"name": "t", "named_claims": [M], "claims": {M: cfg}})
    (row,) = rep["checks"]
    (v,) = rep["claims"]
    assert v["verdict"] == "REFUTED", row["detail"]
    checks = [{"check": row["check"], "status": row["status"], "witness": row["witness"]}]
    c = _claim("global")
    assert B.global_bound_verdict(B.lookup(c), c, "REFUTED", checks) == ("REFUTED", None)


def test_the_kinds_search_data_are_two_valued_so_its_witnesses_leave_the_global_range():
    """Why the kind's own witnesses always count: every data vector of its search takes two values, so a stencil
    that is not constant spans [min u, max u] and a value outside it is outside the global range; a constant
    stencil is left as it is by every member. Checked over members built from a grid of coefficients, constant and
    alternating, as `counterexample` builds them."""
    data = I._data()
    assert all(len(set(u)) == 2 for u in data)
    vals = [Fraction(-1), Fraction(-1, 4), Fraction(0), Fraction(1, 2), Fraction(1), Fraction(3, 2)]
    seen = 0
    for (cx, dx), (cy, dy) in itertools.product(itertools.product(vals, repeat=2), repeat=2):
        for at in (["x"] * I.N_CELLS, ["x" if i % 2 == 0 else "y" for i in range(I.N_CELLS)]):
            C = {"x": cx, "y": cy}
            D = {"x": dx, "y": dy}
            for u in data:
                v = I.step([C[a] for a in at], [D[a] for a in at], u)
                if I.stencil_violation(u, v) is not None:
                    seen += 1
                    ce = {"u": [str(q) for q in u], "v": [str(q) for q in v], "point at interface i+1/2": at,
                          "C at the points": {k: str(q) for k, q in C.items()},
                          "D at the points": {k: str(q) for k, q in D.items()}}
                    assert B.leaves_global_range(ce), (cx, dx, cy, dy, at, u)
    assert seen > 1000


def test_the_runner_applies_the_rule_to_the_kinds_verdict_before_the_polarity_exchange():
    src = (ROOT / "benchmark" / "run_later.py").read_text()
    body = src.split("def pin_run(", 1)[1].split("\ndef ", 1)[0]
    call = body.index('v, why = layer_b.global_bound_verdict(b, c, g["verdict"], g.get("checks", []))')
    assert body.index('g = V[e["spec"]].get(b["kind"])') < call < body.index("row.update(named=v, special=flip(rule, v)")
    assert 'row["global_bound"] = why' in body
