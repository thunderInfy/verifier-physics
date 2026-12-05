"""Round 3 harvest driver (benchmark/stepmap/harvest.py, AMENDMENT C) and its adapter manifest
(benchmark/stepmap/harvest_adapters.py): the rule-C decision on the 13.5 Python fixtures, the per-map aggregation,
the 13.7 sample allocation, the Wilson interval, the pin list and the committed manifest's hashes and counts."""
import hashlib
import importlib.util
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = os.path.join(ROOT, "benchmark", "stepmap")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def H():
    sys.path.insert(0, SM)
    return _load("harvest_t", os.path.join(SM, "harvest.py"))


def _trace(name):
    from physverify.stepmap.recognise import collect
    fx = _load("fx_" + name, os.path.join(SM, *name.split("/")))
    return collect(fx.step, fx.SHAPE)


def test_rule_c_increment_as_state_is_flagged_not_accepted(H):
    d = H.decide(_trace("false_accept/increment_as_state.py"))
    assert d["decision"] == "AFFINE-BUT-INCONSISTENT"
    assert d["flag"] == "INCREMENT-ONLY"
    assert d["increment"]["verdict"] == "RK-FORM"


def test_rule_c_equivalent_fixture_accepted_without_flag(H):
    d = H.decide(_trace("equivalent/richardson_euler.py"))
    assert d["decision"] == "ACCEPTED" and d["flag"] is None


def test_rule_c_rejection_keeps_class(H):
    d = H.decide(_trace("false_accept/limiter.py"))
    assert d["decision"] == "REJECTED" and d["flag"] is None


def test_aggregate(H):
    a = {"config": "a", "verdict": "ACCEPTED", "table_kind": "COMPUTED"}
    b = {"config": "b", "verdict": "ACCEPTED", "table_kind": "COMPUTED-WITHIN-BOUND"}
    f = {"config": "f", "verdict": "AFFINE-BUT-INCONSISTENT", "flag": "INCREMENT-ONLY"}
    g = {"config": "g", "verdict": "AFFINE-BUT-INCONSISTENT", "flag": None}
    r = {"config": "r", "verdict": "REJECTED", "class": "limiter", "site": "x.py:1"}
    u = {"config": "u", "verdict": "UNKNOWN", "cause": "crash"}
    assert H._aggregate([a, a])["table_kind"] == "COMPUTED"
    assert H._aggregate([a, b]) == {"verdict": "ACCEPTED", "table_kind": "COMPUTED-WITHIN-BOUND", "flag": None}
    assert H._aggregate([a, f])["flag"] == "INCREMENT-ONLY"
    assert H._aggregate([f, g])["flag"] is None
    assert H._aggregate([g, r])["verdict"] == "REJECTED"
    assert H._aggregate([g, r, u])["cause"] == "crash"


def test_wilson(H):
    lo, hi = H.wilson(0, 150)
    assert abs(lo) < 1e-15 and abs(hi - 0.02497) < 1e-4
    lo, hi = H.wilson(75, 150)
    assert abs(lo + hi - 1) < 1e-12


def test_rejection_sample_allocation(H):
    maps = []
    for cls, k in (("a", 40), ("b", 9), ("c", 1)):
        maps += [{"id": f"{cls}{i:03d}", "stratum": "DIRECT", "verdict": "REJECTED", "class": cls, "site": "s:1"}
                 for i in range(k)]
    maps += [{"id": f"z{i}", "stratum": "DELEGATE" if i % 2 else "DIRECT", "verdict": "ACCEPTED",
              "choices": ["x"]} for i in range(7)]
    s = H.rejection_sample(maps)
    assert s["n"] == 30 and sum(s["allocation"].values()) == 30
    assert min(s["allocation"].values()) >= 1 and s["allocation"]["c"] == 1
    assert len(s["rejection_items"]) == 30
    acc = s["accepted_adapter_choice_items"]
    assert len(acc) == 5 and all(x["mark"] == "accepted, adapter choice" for x in acc)
    assert [x["stratum"] for x in acc] == sorted((x["stratum"] for x in acc), key=lambda v: v != "DIRECT")
    assert H.rejection_sample(maps) == s


def test_rejection_sample_small(H):
    maps = [{"id": "a", "stratum": "DIRECT", "verdict": "REJECTED", "class": "x", "site": "s:1"},
            {"id": "b", "stratum": "DIRECT", "verdict": "REJECTED", "class": "y", "site": "s:2"}]
    s = H.rejection_sample(maps)
    assert s["n"] == 2 and s["allocation"] == {"x": 1, "y": 1}


def test_pinned_files_list(H):
    files = H.pinned_files()
    assert len(files) == 62
    assert ("benchmark/stepmap/delegate_sample.json",
            "ac1372983f5e5a6eb6a1920f348bb8f4b4e0346b729aada08bcefe7267dd6a75") in files
    assert H.check_pins()["ok"]


def test_repo_site(H):
    assert H.repo_site("/tmp/w0708/h3/src/a__b/pkg/x.py:12", "a/b") == "pkg/x.py:12"
    assert H.repo_site("/usr/lib/python3/numpy/x.py:1", "a/b") is None
    assert H.repo_site("/tmp/w0708/depot/packages/Trixi/AbCd/src/x.jl:3", "trixi-framework/Trixi.jl") == \
        "src/x.jl:3  (depot copy)"
    assert H.repo_site(None, "a/b") is None


def test_manifest_committed():
    man = json.load(open(os.path.join(SM, "adapters", "harvest", "manifest.json")))
    assert man["counts"]["maps"] == 392
    strata = [m["stratum"] for m in man["maps"].values()]
    assert strata.count("DIRECT") == 242 and strata.count("DELEGATE") == 150
    reasons = ("not a step map", "needs mesh/domain/solver set-up beyond (f, alg, y0, h, t0)",
               "f is not a right-hand side of y", "signature unreadable")
    readings = json.load(open(os.path.join(SM, "adapters", "harvest", "reasons.json")))["maps"]
    assert set(readings) == set(man["maps"])
    for mid, m in man["maps"].items():
        if m["adapter"]:
            assert m["rule"] in ("R0", "R2'")
            for c in m["configs"]:
                for k, h in (("adapter", "sha256"), ("template", "template_sha256")):
                    if k in c:
                        with open(os.path.join(ROOT, c[k]), "rb") as fh:
                            assert hashlib.sha256(fh.read()).hexdigest() == c[h]
            assert m["choices"]
            # R2' templates are adapter-mediated (AMENDMENT D (iii)); R0 adapters are the pinned 13.5 ones
            assert bool(m.get("adapter_mediated")) == (m["rule"] == "R2'")
        else:
            # AMENDMENT D: one reason from the fixed list, read from the code and cited path:line
            assert m["rule"] in ("R1", "R2'", "R3") and m["reason"] in reasons and m["why"]
            assert m["reason"] == readings[mid]["reason"] and m["cite"] == readings[mid]["cite"]
            path, _, line = m["cite"].rpartition(":")
            assert path and int(line) >= 1
    # the counts as frozen before the run
    assert man["counts"]["with_adapter"] == {"DIRECT": 6, "DELEGATE": 1}
    assert man["counts"]["generic_template_maps"] == 0
    for name in ("population.json", "delegate_sample.json", "adapters/harvest/reasons.json"):
        with open(os.path.join(SM, name), "rb") as fh:
            key = os.path.basename(name).replace(".", "_") + "_sha256"
            assert hashlib.sha256(fh.read()).hexdigest() == man[key]
