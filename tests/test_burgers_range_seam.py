"""claims.ssp.state_range (physverify/schemes/state_range.py) and its seam with lean/PhysVerify/BurgersRange.lean.

Seam. `lean_euler` and `lean_rk3` transcribe the definitions of the Lean file in Fractions on a periodic grid (Python's
index % n plays ZMod n). They must equal, cell for cell and exactly, what the checker computes from the pinned spec:
replay.scalar_step and every stage of ssp.rk_stages. The definition lines are also quoted here and must be in the Lean
file, so an edit there fails this test.

The rows. VERIFIED needs the measured Lean store; the stores here are fake ones (conftest.fake_lean_store), so these
tests say what the checker does with an accepted theorem, not that the theorem is accepted. tests/test_lean_cite.py
and the store itself cover that. The refutations need no store.
"""
from __future__ import annotations

import copy
import itertools
import json
import random
from fractions import Fraction as Fr
from pathlib import Path

import pytest

from physverify import all_n, schemes
from physverify.expr import intern
from physverify.schemes import checks, replay, ssp, state_range as R

from conftest import accepted, fake_lean_store

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "specs" / "burgers-range"
TWO_THIRDS = Fr(2, 3)
METHODS = ("forward_euler", "ssprk33")
# both signs of M, wide and narrow, one end 0
INTERVALS = [("-1/2", "1"), ("-1", "1/2"), ("-1", "1"), ("999/1000", "1"), ("-1", "-999/1000"), ("-3", "-2"), ("2", "3"),
             ("0", "5"), ("-5", "0"), ("-1000", "1/7")]


def load(name: str) -> dict:
    return json.loads((D / f"{name}.json").read_text())


def spec_of(method="forward_euler", cfl="2/3", interval=("-1/2", "1"), flux=None, **more) -> dict:
    s = load("burgers-range-euler")
    s["claims"]["ssp"] = {"method": method, "property": "max_principle", "cfl": str(cfl),
                          "state_range": [str(x) for x in interval], **more}
    if flux:
        s["scheme"]["numerical_flux"] = flux
    return s


def report(spec: dict) -> tuple[dict, str]:
    r = schemes.check(spec)
    return ({c["check"]: c for c in r["checks"] if c["check"].startswith("ssp")},
            next(v["verdict"] for v in r["claims"] if v["claim"] == "ssp_preserves"))


@pytest.fixture
def accepted_store(monkeypatch, tmp_path):
    return fake_lean_store(monkeypatch, tmp_path, accepted(*R.CITED, full="BurgersRange.{}".format))


# ---------------------------------------------------------------- the Lean side

LEAN_LINES = (
    "def minmod (p q : K) : K := if p * q ≤ 0 then 0 else if 0 < p then min p q else max p q",
    "def rightFace (ul u ur : K) : K := u + minmod (u - ul) (ur - u) / 2",
    "def leftFace (ul u ur : K) : K := u - minmod (u - ul) (ur - u) / 2",
    "def flux (a b : K) : K := (a ^ 2 + b ^ 2) / 4 - max |a| |b| * (b - a) / 2",
    "  u - lam * (flux (rightFace ul u ur) (leftFace u ur urr) - flux (rightFace ull ul u) (leftFace ul u ur))",
    "  step lam (v (j - 2)) (v (j - 1)) (v j) (v (j + 1)) (v (j + 2))",
    "(e1 : ∀ j, u1 j = euler lam v j)",
    "(e2 : ∀ j, u2 j = 3 / 4 * v j + 1 / 4 * euler lam u1 j) (e3 : ∀ j, u3 j = 1 / 3 * v j + 2 / 3 * euler lam u2 j)",
)


def minmod(p, q):
    return Fr(0) if p * q <= 0 else min(p, q) if 0 < p else max(p, q)


def right_face(ul, u, ur):
    return u + minmod(u - ul, ur - u) / 2


def left_face(ul, u, ur):
    return u - minmod(u - ul, ur - u) / 2


def flux(a, b):
    return (a ** 2 + b ** 2) / 4 - max(abs(a), abs(b)) * (b - a) / 2


def lean_step(lam, ull, ul, u, ur, urr):
    return u - lam * (flux(right_face(ul, u, ur), left_face(u, ur, urr)) - flux(right_face(ull, ul, u), left_face(ul, u, ur)))


def lean_euler(lam, v: list) -> list:
    n = len(v)
    return [lean_step(lam, *(v[(j + k) % n] for k in (-2, -1, 0, 1, 2))) for j in range(n)]


def lean_rk3(lam, v: list) -> tuple:
    u1 = lean_euler(lam, v)
    u2 = [Fr(3, 4) * a + Fr(1, 4) * b for a, b in zip(v, lean_euler(lam, u1))]
    return u1, u2, [Fr(1, 3) * a + Fr(2, 3) * b for a, b in zip(v, lean_euler(lam, u2))]


def test_the_transcribed_lines_are_in_the_lean_file():
    text = R.LEAN_FILE.read_text()
    for line in LEAN_LINES:
        assert text.count(line) == 1, line


def seam_states() -> list:
    rng = random.Random(2766)
    small = [Fr(x, 2) for x in range(-4, 5)]
    out = [[Fr(x) for x in v] for v in itertools.product((-1, 0, 1), repeat=5)]           # ties, zeros, sign changes
    out += [[Fr(0)] * 5, [Fr(3)] * 6, [Fr(1), Fr(-1)] * 3, [Fr(2), Fr(2), Fr(-2), Fr(-2), Fr(0), Fr(0)]]
    out += [[rng.choice(small) for _ in range(rng.randint(1, 9))] for _ in range(60)]
    out += [[Fr(rng.randint(-99, 99), rng.randint(1, 30)) for _ in range(rng.randint(3, 9))] for _ in range(60)]
    return out


def test_the_states_reach_every_case():
    seen = set()
    for v in seam_states():
        n = len(v)
        for j in range(n):
            ul, u, ur, urr = (v[(j + k) % n] for k in (-1, 0, 1, 2))
            a, b = right_face(ul, u, ur), left_face(u, ur, urr)
            p, q = u - ul, ur - u
            seen |= {("|a| ? |b|", (abs(a) > abs(b)) - (abs(a) < abs(b)), a == b), ("signs", a > 0, b > 0),
                     ("slopes", (p > 0) - (p < 0), (q > 0) - (q < 0), (abs(p) > abs(q)) - (abs(p) < abs(q)))}
    assert {("|a| ? |b|", 0, False), ("|a| ? |b|", 1, False), ("|a| ? |b|", -1, False), ("|a| ? |b|", 0, True)} <= seen
    assert {("signs", x, y) for x in (True, False) for y in (True, False)} <= seen
    assert {("slopes", s, t, 0) for s in (1, -1) for t in (1, -1)} | {("slopes", 0, 0, 0)} <= seen
    assert {("slopes", s, t, c) for s in (1, -1) for t in (1, -1) for c in (1, -1)} <= seen


def test_seam_euler_and_every_stage_of_rk3():
    spec = load("burgers-range-ssprk33")
    assert R.pinned(spec)
    H = intern(checks.update(spec))
    K, K1 = ssp.method_K("ssprk33")[0], ssp.method_K("forward_euler")[0]
    for i, v in enumerate(seam_states()):
        lam = (Fr(1, 3), Fr(2, 3), Fr(7, 5))[i % 3]
        want = lean_euler(lam, v)
        assert replay.scalar_step(H, v, lam) == want == replay.rk_step(H, K1, v, lam), (v, lam)
        if i % 4 == 0:
            assert replay.rk_step(H, K, v, lam) == lean_rk3(lam, v)[2], (v, lam)
    for v in seam_states()[-6:]:
        stages = [list(s) for s in ssp.rk_stages(spec, K, v, Fr(1, 3))]
        assert stages[-3:] == [list(s) for s in lean_rk3(Fr(1, 3), v)]


# ---------------------------------------------------------------- the committed specs

@pytest.mark.parametrize("name,theorem", [("burgers-range-euler", "euler_range"), ("burgers-range-ssprk33", "rk3_range_written")])
def test_verified_at_two_thirds(name, theorem, accepted_store):
    rows, verdict = report(load(name))
    r = rows["ssp"]
    assert r["status"] == verdict == "VERIFIED", r["detail"]
    assert r["witness"]["lean theorem"] == theorem and r["witness"]["measured store"] == accepted_store.name
    assert "every stage and the new time level" in r["claim"]
    assert ("euler_range_iff" in r["detail"]) == (theorem == "euler_range")
    assert ("not proved" in r["detail"]) == (theorem != "euler_range")
    assert all(rows[c]["status"] == "UNKNOWN" for c in rows if c != "ssp")


@pytest.mark.parametrize("name", ["burgers-range-euler", "burgers-range-ssprk33"])
def test_no_verified_without_an_accepted_theorem(name, monkeypatch, tmp_path):
    full = accepted(*R.CITED, full="BurgersRange.{}".format)
    assert "euler_range_iff" in R.CITED
    if name == "burgers-range-euler":                 # the Euler row also quotes the iff
        fake_lean_store(monkeypatch, tmp_path, {k: v for k, v in full.items() if k != "euler_range_iff"})
        assert report(load(name))[1] == "UNKNOWN"
    for citations in (None, {k: v for k, v in full.items() if k != "euler_range"},
                      {**full, "euler_range": {**full["euler_range"], "status": "rejected"}}):
        fake_lean_store(monkeypatch, tmp_path, citations)
        rows, verdict = report(load(name))
        assert rows["ssp"]["status"] == verdict == "UNKNOWN"
    fake_lean_store(monkeypatch, tmp_path, full)
    monkeypatch.setattr(R, "LEAN_FILE", tmp_path / "BurgersRange.lean")
    assert report(load(name))[1] == "UNKNOWN"


def replayed(row: dict, method: str, interval) -> None:
    """The witness of a REFUTED row, recomputed with the Lean step: data in the interval, the cell outside it."""
    lo, hi = map(Fr, interval)
    w = row["witness"]
    u, lam, j = [Fr(x) for x in w["periodic state u^n"]], Fr(w["lam"]), w["cell"]
    assert lam >= 0 and Fr(w["lam*M"]) == lam * max(abs(lo), abs(hi)) and all(lo <= x <= hi for x in u)
    v = lean_euler(lam, u) if method == "forward_euler" else lean_rk3(lam, u)[2]
    assert [str(x) for x in v] == w["values after the step"]
    assert not lo <= v[j] <= hi and not min(u) <= v[j] <= max(u)          # both readings of "range"


def test_euler_above_is_refuted():
    rows, verdict = report(load("broken-burgers-range-euler-cfl-1"))
    assert verdict == rows["ssp_violation"]["status"] == "REFUTED" and set(rows) == {"ssp", "ssp_violation"}
    assert "every stage" in rows["ssp_violation"]["detail"] and "the new time level" in rows["ssp_violation"]["detail"]
    replayed(rows["ssp_violation"], "forward_euler", ("-1/2", "1"))


def test_rk3_above_is_refuted_in_both_readings():
    rows, verdict = report(load("broken-burgers-range-ssprk33-cfl-1"))
    assert verdict == "REFUTED"
    new, stage = rows["ssp_violation"], rows["ssp_stage_violation"]
    assert new["status"] == stage["status"] == "REFUTED"
    assert ", the new time level:" in new["claim"] and ", every stage:" in stage["claim"]
    replayed(new, "ssprk33", ("-1/2", "1"))
    replayed(stage, "forward_euler", ("-1/2", "1"))


def test_rk3_just_above_two_thirds_refutes_the_stages_only(accepted_store):
    rows, verdict = report(spec_of("ssprk33", TWO_THIRDS + Fr(1, 10 ** 6)))
    assert rows["ssp_stage_violation"]["status"] == "REFUTED"
    assert rows["ssp"]["status"] == rows["ssp_violation"]["status"] == verdict == "UNKNOWN"


# ---------------------------------------------------------------- what must not be VERIFIED

A, B = R.FACE_R, R.FACE_L
P = "(uL^2 + uR^2)/4"
MC = "minmod(minmod(2*({p}), 2*({q})), (({p}) + ({q}))/2)"
FULL_R, FULL_L = "(uL + minmod(uL - uLL, uR - uL))", "(uR - minmod(uR - uL, uRR - uR))"
MC_R = "(uL + " + MC.format(p="uL - uLL", q="uR - uL") + "/2)"
MC_L = "(uR - " + MC.format(p="uR - uL", q="uRR - uR") + "/2)"
# each cell's two face values, both moved by the half step -lam/2*(f(right face) - f(left face))
HALF_L = "lam/4*((uL + minmod(uL - uLL, uR - uL)/2)^2 - (uL - minmod(uL - uLL, uR - uL)/2)^2)"
HALF_R = "lam/4*((uR + minmod(uR - uL, uRR - uR)/2)^2 - (uR - minmod(uR - uL, uRR - uR)/2)^2)"


def rusanov(a, b, speed=None, half="/2") -> str:
    return f"({a}^2 + {b}^2)/4 - {speed or f'max(abs({a}), abs({b}))'}*({b} - {a}){half}"


OTHER_FLUX = {
    "speed from the cell values": rusanov(A, B, "max(abs(uL), abs(uR))"),
    "full slopes": rusanov(FULL_R, FULL_L),
    "no 1/2 on the viscosity": rusanov(A, B, half=""),
    "MUSCL-Hancock half step": rusanov(f"({A} - {HALF_L})", f"({B} - {HALF_R})"),
    "another limiter (MC)": rusanov(MC_R, MC_L),
}


def test_the_helper_writes_the_pinned_flux():
    assert R.pinned(spec_of(flux=rusanov(A, B)))


@pytest.mark.parametrize("method", METHODS)
@pytest.mark.parametrize("what", list(OTHER_FLUX))
def test_another_scheme_is_not_verified(what, method, accepted_store):
    rows, verdict = report(spec_of(method, flux=OTHER_FLUX[what]))
    assert rows["ssp"]["status"] != "VERIFIED" and verdict != "VERIFIED"
    if "Hancock" in what:
        assert all(r["status"] == "NOT_APPLICABLE" for r in rows.values())


@pytest.mark.parametrize("method", METHODS)
def test_a_range_ending_above_two_thirds_is_not_verified(method, accepted_store):
    rows, verdict = report(spec_of(method, TWO_THIRDS + Fr(1, 10 ** 9)))
    assert rows["ssp"]["status"] == "UNKNOWN" and verdict != "VERIFIED"
    assert rows["ssp_violation" if method == "forward_euler" else "ssp_stage_violation"]["status"] == "REFUTED"


@pytest.mark.parametrize("change", ["ssprk22", "ssprk54", "rk4", {"A": [["0", "0"], ["1/2", "0"]], "b": ["0", "1"]}, "bogus"])
def test_another_time_stepper_gets_no_verdict(change, accepted_store):
    for cfl in ("2/3", "2"):
        rows, verdict = report(spec_of(change, cfl))
        assert {r["status"] for r in rows.values()} == {"UNKNOWN"} and verdict == "UNKNOWN"


def test_params_other_pde_and_other_property_are_not_verified(accepted_store):
    s = spec_of()
    s["params"] = {"k": "1"}
    assert report(s)[1] == "UNKNOWN"
    s = spec_of()
    s["pde"]["flux"] = "u^2"
    assert report(s)[1] == "UNKNOWN"
    s = spec_of()
    s["claims"]["ssp"]["property"] = "tvd"
    assert report(s)[1] == "UNKNOWN"


# ---------------------------------------------------------------- the interval, the grid, the edges

@pytest.mark.parametrize("interval", INTERVALS)
@pytest.mark.parametrize("method", METHODS)
def test_exactly_two_thirds_on_every_interval(method, interval, accepted_store):
    rows, verdict = report(spec_of(method, interval=interval))
    assert verdict == rows["ssp"]["status"] == "VERIFIED"


@pytest.mark.parametrize("interval", INTERVALS)
def test_the_euler_witness_leaves_every_interval(interval):
    H = intern(checks.update(spec_of()))
    lo, hi = map(Fr, interval)
    M = max(abs(lo), abs(hi))
    for nu in (TWO_THIRDS + Fr(1, 10 ** 6), Fr(7, 10), Fr(1), Fr(3), Fr(100)):
        for n in (5, 6, 9):
            u = R.euler_data(lo, hi, nu / M, n)
            v = replay.scalar_step(H, u, nu / M)
            assert len(u) == n and all(lo <= x <= hi for x in u)
            assert max(v) > hi if hi == M else min(v) < lo, (nu, n)
            e = min(4 * (Fr(3, 2) * nu - 1) / (15 * nu / M), (hi - lo) / 2)      # the stated value of the cell
            cell = M - e + nu / M * e * (Fr(3, 2) * M - Fr(9, 8) * e)
            assert (v[n - 3] == cell) if hi == M else (v[2] == -cell)
    rows, verdict = report(spec_of(cfl=TWO_THIRDS + Fr(1, 10 ** 6), interval=interval))
    assert verdict == "REFUTED"
    replayed(rows["ssp_violation"], "forward_euler", interval)


@pytest.mark.parametrize("interval", INTERVALS)
def test_the_rk3_witness_leaves_every_interval(interval):
    for cfl in ("9/10", "1", "5"):
        rows, verdict = report(spec_of("ssprk33", cfl, interval))
        assert verdict == "REFUTED", (cfl, rows["ssp_violation"]["detail"])
        replayed(rows["ssp_violation"], "ssprk33", interval)


@pytest.mark.parametrize("seed", range(len(R.SEEDS)))
def test_every_stored_rk3_seed_works_at_its_own_number(seed, monkeypatch):
    nu = R.SEEDS[seed][0]
    monkeypatch.setattr(R, "SEEDS", (R.SEEDS[seed],))
    for interval in (("-1", "1"), ("-3", "-2")):
        rows, _ = report(spec_of("ssprk33", nu, interval))
        assert rows["ssp_violation"]["status"] == "REFUTED", nu
        replayed(rows["ssp_violation"], "ssprk33", interval)


@pytest.mark.parametrize("n", [1, 4, 5, 8, 9, 13])
def test_a_stated_number_of_cells(n, accepted_store):
    assert report(spec_of(cells=n))[1] == report(spec_of("ssprk33", cells=n))[1] == "VERIFIED"
    rows, verdict = report(spec_of(cfl="1", cells=n))
    assert verdict == ("REFUTED" if n >= 5 else "UNKNOWN")
    if n >= 5:
        assert len(rows["ssp_violation"]["witness"]["periodic state u^n"]) == n
        replayed(rows["ssp_violation"], "forward_euler", ("-1/2", "1"))
    rows, verdict = report(spec_of("ssprk33", "1", cells=n))
    assert rows["ssp_stage_violation"]["status"] == ("REFUTED" if n >= 5 else "UNKNOWN")
    assert verdict == ("REFUTED" if n >= 9 else "UNKNOWN")
    if n >= 9:
        assert len(rows["ssp_violation"]["witness"]["periodic state u^n"]) == n
        replayed(rows["ssp_violation"], "ssprk33", ("-1/2", "1"))


def test_one_value_and_the_zero_state(accepted_store):
    for method in METHODS:
        assert report(spec_of(method, interval=("3", "3")))[1] == "VERIFIED"
        assert report(spec_of(method, "1", ("3", "3")))[1] == "UNKNOWN"       # true, but not by this theorem
        assert report(spec_of(method, "5", ("0", "0")))[1] == "VERIFIED"      # M = 0: lam*M = 0 for every lam
        assert report(spec_of(method, "0"))[1] == "VERIFIED"


def test_bad_input(accepted_store):
    assert report(spec_of(interval=("1", "-1")))[1] == "MALFORMED"
    for bad in ({"cfl": "-1"}, {"cfl": "x"}, {"cells": 0}, {"cells": "5"}, {"cells": True}, {"state_range": ["0"]},
                {"state_range": "01"}, {"state_range": ["0", "a"]}, {"state_range": None}):
        s = spec_of(cfl="1")
        s["claims"]["ssp"].update(bad)
        assert report(s)[1] == "UNKNOWN", bad


def test_no_replay_no_refutation(monkeypatch):
    """The formula alone refutes nothing: with a replay that keeps the data, no row is REFUTED."""
    monkeypatch.setattr(replay, "rk_step", lambda H, K, u, lam: list(u))
    for name in ("broken-burgers-range-euler-cfl-1", "broken-burgers-range-ssprk33-cfl-1"):
        rows, verdict = report(load(name))
        assert {r["status"] for r in rows.values()} == {"UNKNOWN"} and verdict == "UNKNOWN"


def test_without_the_key_nothing_hands_over(monkeypatch):
    def boom(*_):
        raise AssertionError("state_range ran on a spec without its key")
    for f in ("ssp", "ssp_violation", "ssp_stage_violation"):
        monkeypatch.setattr(R, f, boom)
    s = spec_of()
    del s["claims"]["ssp"]["state_range"]
    rows, _ = report(s)
    assert set(rows) == {"ssp", "ssp_linear", "ssp_violation"}


def test_the_statement_and_the_all_n_layer_name_the_interval(accepted_store):
    v = next(c for c in schemes.check(load("burgers-range-euler"))["claims"] if c["claim"] == "ssp_preserves")
    assert v["statement"] == R.STATEMENT and v["statement"] != schemes.claims.CLAIMS["ssp_preserves"][0]
    s = copy.deepcopy(load("burgers-range-euler"))
    s["named_claims"] = ["ssp_preserves_all_n"]
    assert any("state_range" in x for x in all_n.refusals(s, "ssp_preserves_all_n"))


def test_the_words_of_the_rows():
    """No threshold for the new time level of SSP-RK3 is stated anywhere in the rows."""
    for cfl in ("7/10", "17/20", "1"):
        rows, _ = report(spec_of("ssprk33", cfl))
        text = " ".join(r["claim"] + r["detail"] for r in rows.values())
        assert "0.85" not in text and "sharp" not in text and "optimal" not in text
        assert all("exact" in " ".join(r["assumptions"]) for r in rows.values() if r["status"] == "REFUTED")
