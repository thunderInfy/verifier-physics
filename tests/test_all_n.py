"""The all-n layer (physverify/all_n.py, docs/ALL_N_LAYER.md): VERIFIED from a one-step VERIFIED and the lemma,
REFUTED with the one-step witness at n = 1, REFUSED when the spec does not fix one step map for every step; and
mutations of the layer (no refusal rule, the lemmas swapped, the global-range test of the local maximum principle
dropped) that these expectations catch."""

import copy
import re
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import all_n

ROOT = Path(__file__).resolve().parent.parent
LEAN = ROOT / "lean" / "PhysVerify" / "AllN.lean"

UPWIND = {"name": "first-order upwind, linear advection a = 1", "pde": {"flux": "a*u"}, "params": {"a": "1"},
          "scheme": {"numerical_flux": "a*uL"}}
ALL = list(all_n.ALL_N)


def upwind(cfl: str, prop: str = "positivity", step="fixed", **edit) -> dict:
    s = copy.deepcopy(UPWIND)
    s["claims"] = {"positive_cfl": ["0", cfl], "tvd_cfl": ["0", cfl],
                   "ssp": {"method": "ssprk33", "property": prop, "cfl": cfl}}
    s["all_n"] = {"claims": ALL, "step": step}
    for k, v in edit.items():
        s[k] = v
    return s


def verdicts(spec) -> dict:
    return {v["claim"]: v for v in all_n.check(spec)["all_n"]}


TIME_DEPENDENT = upwind("1", pde={"flux": "a*(1 + t)*u"}, scheme={"numerical_flux": "a*(1 + t)*uL"})
ADAPTIVE = upwind("1", step="adaptive")
CASES = [  # (label, spec, expected verdict of every all-n claim)
    ("upwind, CFL <= 1", upwind("1"), "VERIFIED"),
    ("upwind, CFL <= 2", upwind("2"), "REFUTED"),
    ("time-dependent coefficient", TIME_DEPENDENT, all_n.REFUSED),
    ("adaptive step", ADAPTIVE, all_n.REFUSED),
]


def failures() -> list[str]:
    """Every expectation of CASES that the layer as it is (or as a mutation leaves it) does not meet."""
    out = []
    for label, spec, want in CASES:
        try:
            got = verdicts(spec)
        except Exception as ex:                                  # noqa: BLE001 (a crash misses the expectation too)
            out.append(f"{label}: raised {type(ex).__name__}: {ex}")
            continue
        for name, v in got.items():
            if v["verdict"] != want:
                out.append(f"{label}: {name} is {v['verdict']}, expected {want}")
            if want == "VERIFIED":
                kind = all_n.ALL_N[name][0]
                tv = name == "tvd_under_cfl_all_n"
                lemma = all_n.LEMMA[all_n.FUNCTIONAL if tv else all_n.SET]
                if v["cites"] != [f"{kind} (one step): VERIFIED", lemma]:
                    out.append(f"{label}: {name} cites {v['cites']}")
                if lemma != ("PhysVerify.AllN.iterate_le" if tv else "PhysVerify.AllN.iterate_mem"):
                    out.append(f"{label}: {name} uses {lemma}")
    return out


def test_the_expectations_hold():
    assert failures() == []


def test_verified_for_every_property_of_ssp():
    for prop, lemma in (("positivity", "iterate_mem"), ("max_principle", "iterate_mem"), ("tvd", "iterate_le")):
        v = verdicts(upwind("1", prop))["ssp_preserves_all_n"]
        assert v["verdict"] == "VERIFIED" and v["cites"][-1] == f"PhysVerify.AllN.{lemma}", prop


def test_refuted_at_cfl_2_carries_the_one_step_witness_at_n_1():
    v = verdicts(upwind("2"))["positive_under_cfl_all_n"]
    assert v["verdict"] == "REFUTED" and v["one_step"] == "REFUTED" and v["witness"]["n"] == 1
    w = v["witness"]["one_step"]["positivity"]
    nu = Fraction(w["violating_nu"])
    assert 1 < nu <= 2 and Fraction(w["value"]) < 0          # unit data at that offset: a negative value at n = 1
    assert "witness at n = 1" in v["detail"]
    tvd = verdicts(upwind("2"))["tvd_under_cfl_all_n"]
    assert tvd["verdict"] == "REFUTED" and tvd["witness"]["n"] == 1 and tvd["witness"]["one_step"]


@pytest.mark.parametrize("spec, phrase", [
    (TIME_DEPENDENT, "uses ['t']"),
    (ADAPTIVE, "all_n.step is 'adaptive'"),
    (upwind("1", step=None), "all_n.step is None"),
    (upwind("1", source={"s": "1"}), "top-level fields the layer does not read: ['source']"),
    (upwind("1", pde={"flux": "a*u", "source": "sin(t)"}), "fields under pde the layer does not read"),
    (upwind("1", params={"a": "c"}), "params without a number: ['a']"),
    (upwind("1", scheme={"update": "u0 - a*lam*(u0 - um1) + lam*n"}), "uses ['n']"),
])
def test_refused_with_a_reason_and_nothing_run(spec, phrase, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("the one-step check ran on a refused spec")
    monkeypatch.setattr(all_n, "one_step_check", boom)
    for name, v in verdicts(spec).items():
        assert v["verdict"] == all_n.REFUSED and v["one_step"] is None, name
        assert any(phrase in r for r in v["refusal"]), (name, v["refusal"])


def test_a_range_that_is_not_numbers_is_refused():
    s = upwind("1")
    s["claims"]["positive_cfl"] = ["0", "1/(1 + t)"]
    assert all_n.judge("positive_under_cfl_all_n", s)["verdict"] == all_n.REFUSED
    s = upwind("1", "speed")
    assert all_n.judge("ssp_preserves_all_n", s)["verdict"] == all_n.REFUSED


def test_a_system_is_refused():
    s = {"pde": {"state": ["h", "m"], "flux": ["m", "m^2/h + g*h^2/2"]}, "scheme": {"numerical_flux": ["mL", "mL"]},
         "claims": {"positive_cfl": ["0", "1"]}, "all_n": {"claims": ["positive_under_cfl_all_n"], "step": "fixed"}}
    (v,) = all_n.check(s)["all_n"]
    assert v["verdict"] == all_n.REFUSED


def test_another_one_step_answer_is_passed_through():
    s = {"pde": {"flux": "u^2/2"}, "claims": {"tvd_cfl": ["0", "1/2"]},
         "scheme": {"numerical_flux": "((uL + minmod(uR - uL, uL - uLL)/2)^2 + (uR - minmod(uRR - uR, uR - uL)/2)^2)/4"
                                      " - max(abs(uL + minmod(uR - uL, uL - uLL)/2), abs(uR - minmod(uRR - uR, uR - uL)"
                                      "/2))/2*((uR - minmod(uRR - uR, uR - uL)/2) - (uL + minmod(uR - uL, uL - uLL)/2))"},
         "all_n": {"claims": ["tvd_under_cfl_all_n"], "step": "fixed"}}
    (v,) = all_n.check(s)["all_n"]
    assert v["verdict"] == v["one_step"] == "UNKNOWN" and not v["cites"]


def _local_only_report(value: str) -> dict:
    """A one-step report whose local maximum principle is refuted on the periodic state 0, 1, 0, 2 at u_1."""
    row = {"check": "max_principle_violation", "status": "REFUTED", "claim": "", "detail": "", "assumptions": [],
           "witness": {"periodic state u^n": ["0", "1", "0", "2"], "u_i^{n+1}": value}}
    return {"checks": [row], "claims": [{"claim": "local_max_principle_under_cfl", "verdict": "REFUTED",
                                         "decided_by": ["max_principle_violation"], "guarantee": "exact",
                                         "assumes": [], "detail": ""}]}


def test_a_local_violation_inside_the_global_range_is_not_a_refutation():
    name = "local_max_principle_under_cfl_all_n"
    assert all_n.judge(name, upwind("1"), _local_only_report("3/2"))["verdict"] == "UNKNOWN"   # in [0, 2]
    assert all_n.judge(name, upwind("1"), _local_only_report("-1"))["verdict"] == "REFUTED"


def test_the_cited_lemmas_are_in_the_lean_file():
    text = LEAN.read_text()
    for lemma in all_n.LEMMA.values():
        assert re.search(rf"^theorem {lemma.rsplit('.', 1)[1]}\b", text, re.M), lemma
    assert "namespace PhysVerify.AllN" in text and "import PhysVerify.AllN" in (ROOT / "lean" / "PhysVerify.lean").read_text()
    assert not re.search(r"\b(sorry|admit|axiom)\b", text)


def test_the_lean_file_checks_with_core_lean(tmp_path):
    """Core Lean only: the bare `lean` binary checks the file in about a second, and neither theorem uses an
    axiom. Skips without a lean binary (CI)."""
    import subprocess
    from lean_local import core_lean
    lean = core_lean()
    if lean is None:
        pytest.skip("no lean binary")
    f = tmp_path / "AllN.lean"
    f.write_text(LEAN.read_text() + "\n#print axioms PhysVerify.AllN.iterate_mem\n#print axioms PhysVerify.AllN.iterate_le\n")
    r = subprocess.run([lean, str(f)], capture_output=True, text=True, timeout=300, cwd=tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert r.stdout.count("does not depend on any axioms") == 2, r.stdout


# mutations: each must make an expectation above fail

def test_mutation_without_the_refusal_rule_is_caught(monkeypatch):
    monkeypatch.setattr(all_n, "refusals", lambda spec, name: [])
    got = failures()
    assert any("time-dependent coefficient" in f for f in got) and any("adaptive step" in f for f in got)


def test_mutation_with_the_lemmas_swapped_is_caught(monkeypatch):
    monkeypatch.setattr(all_n, "LEMMA", {all_n.SET: all_n.LEMMA[all_n.FUNCTIONAL],
                                         all_n.FUNCTIONAL: all_n.LEMMA[all_n.SET]})
    assert any("uses PhysVerify.AllN" in f for f in failures())


def test_mutation_verifying_without_the_one_step_verdict_is_caught(monkeypatch):
    real = all_n.one_step_check

    def unknown(spec):
        r = real(spec)
        return {**r, "claims": [{**v, "verdict": "VERIFIED", "decided_by": []} for v in r["claims"]]}
    monkeypatch.setattr(all_n, "one_step_check", unknown)
    assert any("upwind, CFL <= 2" in f for f in failures())


def test_mutation_without_the_global_range_test_is_caught(monkeypatch):
    monkeypatch.setattr(all_n, "_global_violation", lambda row: True)
    name = "local_max_principle_under_cfl_all_n"
    assert all_n.judge(name, upwind("1"), _local_only_report("3/2"))["verdict"] == "REFUTED"   # the hole it opens
