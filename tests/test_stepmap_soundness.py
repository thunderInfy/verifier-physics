"""s13.5 soundness set (benchmark/stepmap/): (ii) false-accept and (ii') equivalent-tableau fixtures run here; the
committed report, mutant list and mutant results are checked for consistency; the static key reader is checked on
hand-written sources; the mutant list is regenerated from the pinned sources where they exist (not on CI)."""
import json
import os
import sys
from fractions import Fraction as F

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = os.path.join(ROOT, "benchmark", "stepmap")
sys.path.insert(0, SM)
sys.path.insert(0, os.path.join(SM, "mutants"))

import fixtures  # noqa: E402
import keys as K  # noqa: E402

PYG = "/tmp/w0708/src/gimli-org__pyGIMLi"
MOOSE = "/tmp/w0708/src/idaholab__moose"


def test_false_accept_set():
    rows = fixtures.run_false_accept()
    assert len(rows) == 8
    assert not any(r["false_accept"] for r in rows)
    assert all(r["pass"] for r in rows), [(r["fixture"], r["checks"], r["got"]) for r in rows if not r["pass"]]


def test_equivalent_tableau_set():
    rows = fixtures.run_equivalent()
    assert len(rows) == 4
    assert all(r["pass"] for r in rows), [(r["fixture"], r["got"]) for r in rows if not r["pass"]]


def _git_show(commit, path):
    import subprocess
    return subprocess.run(["git", "show", f"{commit}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout


def test_committed_report():
    rep = json.load(open(os.path.join(SM, "soundness_report.json")))
    # run 1 is kept verbatim: the report as committed at main 08ce4e8 (hashed by the RECORD 13.5 run 1 line)
    assert rep["run1"] == json.loads(_git_show("08ce4e8", "benchmark/stepmap/soundness_report.json"))
    r1 = rep["run1"]
    assert r1["stop_rule"]["fired"] is False and r1["i_positive_control"]["layer2"].startswith("pending")
    r = rep["run2"]
    assert r["stop_rule"]["fired"] is False and not any(v for k, v in r["stop_rule"].items() if k != "fired")
    assert r["i_positive_control"]["pass"] is True and r["i_positive_control"]["layer2"]["verdict"] == "CONSISTENT"
    for lang in ("python", "julia"):
        assert [x["pass"] for x in r["ii_false_accept"][lang]] == [True] * 8
        assert not any(x["false_accept"] for x in r["ii_false_accept"][lang])
        assert [x["pass"] for x in r["ii_prime_equivalent"][lang]] == [True] * 4
        assert r["iii_mutants"][lang]["stop_rule"] is False
    assert "VERIFIED" not in json.dumps(r["layer2"])


def test_run2_mutant_results_consistent_with_mutant_lists():
    for lst, res, n_pairs in (("mutants.json", "results_run2.json", 98), ("mutants_jl.json", "results_jl.json", 58)):
        doc = json.load(open(os.path.join(SM, "mutants", lst)))
        out = json.load(open(os.path.join(SM, "mutants", res)))
        pairs = {(m["id"], mp) for m in doc["mutants"] for mp in m["maps"]}
        assert {(r["id"], r["map"]) for r in out["rows"]} == pairs
        for r in out["rows"]:
            assert r["key"] == next(m for m in doc["mutants"] if m["id"] == r["id"])["keys"][r["map"]]
        s = out["summary"]
        assert s["mutant_map_pairs"] == n_pairs
        assert s["stop_rule"] is False and s["stop_rule_readback_rows"] == [] and s["stop_rule_margin_rows"] == []
        assert s["invalid"] + s["no_key"] + s["equivalent_by_profile"] + s["non_equivalent"] == n_pairs
        assert s["invalid_that_ran"] == 0 and all(s["base_readback"].values())
        assert s["readback_ok_non_equivalent"] == s["non_equivalent"]
        assert s["min_margin_ratio"] is None or s["min_margin_ratio"] > 100
        for row in out["rows"]:
            if row.get("margin_exact"):
                assert F(row["margin_exact"]) > 100
    py = json.load(open(os.path.join(SM, "mutants", "results_run2.json")))
    assert py["summary"]["rescore"]["previously_detected"] == 74 and py["summary"]["rescore"]["lost"] == []
    run1 = json.load(open(os.path.join(SM, "mutants", "results.json")))
    assert len([r for r in run1["rows"] if r.get("verdict_changed") and r["row"] == "non-equivalent"]) == 74
    assert json.load(open(os.path.join(SM, "mutants", "mutants_jl.json")))["seed"] == "20261205:mut3jl"


def test_run1_mutant_results_consistent_with_mutant_list():
    """results.json is run 1 (kept as it was). The keys were re-computed for the amended y-rule; their values (A, b,
    c, gamma) are unchanged, only verdicts may differ (17 moose ssprk33 keys: AFFINE-BUT-INCONSISTENT -> RK-FORM)."""
    doc = json.load(open(os.path.join(SM, "mutants", "mutants.json")))
    res = json.load(open(os.path.join(SM, "mutants", "results.json")))
    pairs = {(m["id"], mp) for m in doc["mutants"] for mp in m["maps"]}
    assert {(r["id"], r["map"]) for r in res["rows"]} == pairs
    changed = 0
    for r in res["rows"]:
        k = next(m for m in doc["mutants"] if m["id"] == r["id"])["keys"][r["map"]]
        assert {f: r["key"].get(f) for f in ("A", "b", "c", "gamma", "gamma_out", "class")} == \
            {f: k.get(f) for f in ("A", "b", "c", "gamma", "gamma_out", "class")}
        if r["key"]["verdict"] != k["verdict"]:
            assert (r["map"], r["key"]["verdict"], k["verdict"]) == ("ssprk33", "AFFINE-BUT-INCONSISTENT", "RK-FORM")
            changed += 1
    assert changed == 17
    s = res["summary"]
    assert s["stop_rule"] is False and s["stop_rule_rows"] == []
    assert s["invalid"] + s["no_key"] + s["equivalent"] + s["non_equivalent"] == s["mutant_map_pairs"]
    assert s["invalid_that_ran"] == 0
    assert all(s["base_readback"].values())
    assert doc["seed"] == "20261204:mut3"


def test_key_reader_pygimli_shape():
    src = '''
class RungeKutta:
    def step(self):
        if self.order == 2:
            k1 = self.solver.explicitRHS(self.u, self.time)
            k2 = self.solver.explicitRHS(self.u + self.dt * k1, self.time + self.dt)
            self.u += self.dt / 2 * (k1 + k2)
        elif self.order == 7:
            k2 = self.solver.explicitRHS(k1, self.time)
'''
    k = K.key_pygimli(src, 2)
    assert {f: k[f] for f in ("verdict", "A", "b", "c", "gamma", "gamma_out", "table_kind")} == {
        "verdict": "RK-FORM", "A": [["0", "0"], ["1", "0"]], "b": ["1/2", "1/2"], "c": ["0", "1"],
        "gamma": ["1", "1"], "gamma_out": "1", "table_kind": "COMPUTED"}
    assert [y["kind"] for y in k["y_rule"]] == ["EXACT"] * 3
    with pytest.raises(K.Invalid):
        K.key_pygimli(src, 7)


def test_key_reader_python_constant_rules():
    src = '''
class RungeKutta:
    def step(self):
        if self.order == 1:
            k1 = self.solver.explicitRHS(self.u, self.time)
            self.u += 1 / 3 * self.dt * k1 + 2 / 3 * self.dt * k1
'''
    k = K.key_pygimli(src, 1)
    assert F(k["b"][0]) == F(1 / 3) + F(2 / 3) != 1     # int / int is a double in Python


def test_shu_osher_general_agrees_with_physverify():
    from physverify.schemes.ssp import shu_osher_K
    alpha = [[F(1)], [F(3, 4), F(1, 4)], [F(1, 3), F(0), F(2, 3)]]
    beta = [F(1), F(1, 4), F(2, 3)]
    gamma, Kg = K.shu_osher_general(alpha, beta)
    Kp = shu_osher_K(alpha, [[beta[i] if k == i else 0 for k in range(i + 1)] for i in range(3)])
    assert gamma == [1, 1, 1, 1] and [row[:3] for row in Kp] == Kg
    assert Kg[3] == [F(1, 6), F(1, 6), F(2, 3)]


@pytest.mark.skipif(not (os.path.isdir(PYG) and os.path.isdir(MOOSE)), reason="pinned sources not on this machine")
def test_mutant_list_regenerates(tmp_path):
    import mutate
    doc = mutate.generate(PYG, MOOSE, str(tmp_path / "m"), str(tmp_path / "mutants.json"))
    assert json.load(open(tmp_path / "mutants.json")) == json.load(open(os.path.join(SM, "mutants", "mutants.json")))
    assert len(doc["mutants"]) == 96
