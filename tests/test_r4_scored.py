"""Round-4 scored run code (benchmark/stepmap/harvest_r4.py, report_r4.scored, harvest_adapters_r4.py), tested
without calling any map: a synthetic 59-map run state is built from the population and the committed ROUND-3
results of the 7 maps that had a round-3 adapter (every other map UNKNOWN 'no adapter' from the round-4 manifest)."""
import copy
import hashlib
import importlib.util
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = os.path.join(ROOT, "benchmark", "stepmap")
R3RUN = os.path.join(SM, "out", "harvest_run")
MAN = os.path.join(SM, "adapters", "harvest_r4", "manifest.json")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def R():
    sys.path.insert(0, SM)
    return _load("report_r4_scored_t", os.path.join(SM, "report_r4.py"))


@pytest.fixture(scope="module")
def D():
    sys.path.insert(0, SM)
    return _load("harvest_r4_t", os.path.join(SM, "harvest_r4.py"))


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _synthetic_state(D):
    r3 = json.load(open(os.path.join(R3RUN, "state.json")))["maps"]
    man = json.load(open(MAN))["maps"]
    maps = {}
    for c in D.population_maps():
        m = man[c["id"]]
        r = {"id": c["id"], "stratum": c["stratum"], "repo": m["repo"], "language": m["language"],
             "adapter_kind": m["adapter_kind"], "passed_on": c["passed_on"], "seen_in_round3": c["seen_in_round3"],
             "adapter_source": m["source"]}
        if c["id"] in r3 and "configs" in r3[c["id"]]:
            old = copy.deepcopy(r3[c["id"]])
            r.update({k: old[k] for k in old if k not in ("stratum",)})
            r["stratum"] = c["stratum"]
        elif m["adapter"]:
            r.update({"verdict": "UNKNOWN", "cause": "crash", "detail": "synthetic", "configs": [
                {"config": cfg["config"], "adapter": cfg["adapter"], "verdict": "UNKNOWN", "cause": "crash"}
                for cfg in m["configs"]], "choices": m["choices"], "adapter_rule": m["rule"],
                "adapter_mediated": True, "from_config": m["configs"][0]["config"]})
        else:
            r.update({"verdict": "UNKNOWN", "cause": f"no adapter: {m['reason']}", "detail": m["why"]})
        maps[c["id"]] = r
    return {"starts": [{"at": "synthetic"}], "maps": maps}


def test_population_is_the_pinned_59(D):
    kept = D.population_maps()
    assert len(kept) == 59
    assert sum(c["stratum"] == "DIRECT" for c in kept) == 14
    assert sum(c["seen_in_round3"] for c in kept) == 23
    assert sum(c["passed_on"] == "own body" for c in kept) == 19


def test_manifest_covers_59_and_reuses_round3_adapters_byte_identical(D):
    man = json.load(open(MAN))
    assert len(man["maps"]) == 59 and man["round3_manifest_sha256"] == _sha(
        os.path.join(SM, "adapters", "harvest", "manifest.json"))
    r3 = json.load(open(os.path.join(SM, "adapters", "harvest", "manifest.json")))["maps"]
    reused = [i for i, e in man["maps"].items() if e["adapter"] and "round-3 manifest" in e["source"]]
    assert len(reused) == 7
    for i in reused:
        assert man["maps"][i]["configs"] == r3[i]["configs"]
    for e in man["maps"].values():
        for cfg in e.get("configs", []):
            assert _sha(os.path.join(ROOT, cfg["adapter"])) == cfg["sha256"]
            if "template" in cfg:
                assert _sha(os.path.join(ROOT, cfg["template"])) == cfg["template_sha256"]
        if not e["adapter"]:
            assert e["reason"] in D.H.NO_ADAPTER_REASONS and e["cite"] and e["why"]


def test_every_round4_adapter_config_has_a_claim_decision(R):
    man = json.load(open(MAN))
    for e in man["maps"].values():
        for cfg in e.get("configs", []):
            assert cfg["config"] in R.CLAIMS_R4, cfg["config"]


def test_pins_match(D):
    d = D.check_pins()
    assert d["ok"], d["mismatches"]
    paths = {r["path"] for r in d["rows"]}
    assert "benchmark/stepmap/julia/StepProbe.jl" in paths and "benchmark/stepmap/population_r4.json" in paths


def test_scored_report_on_synthetic_state(R, D, tmp_path):
    st = _synthetic_state(D)
    run = tmp_path / "run"
    run.mkdir()
    (run / "state.json").write_text(json.dumps(st))
    out = tmp_path / "out"
    rep = R.scored(str(run), str(out))
    for f in ("harvest_report_r4.json", "harvest_report_r4.md", "trace_list_r4.json", "trace_list_r4.md",
              "rejection_sample_r4.json", "HANDCHECK_R4.md"):
        assert (out / f).exists(), f
    assert rep["strata"]["DIRECT"]["all"]["maps"] == 14 and rep["strata"]["DELEGATE"]["all"]["maps"] == 45
    assert rep["strata"]["DIRECT"]["excluding gimli-org/pyGIMLi"]["maps"] == 14 - sum(
        1 for r in st["maps"].values() if r["stratum"] == "DIRECT" and r["repo"] == R.PYGIMLI)
    # the known pyGIMLi order-3 finding is a CANDIDATE, labelled, and not a discovery
    known = [c for c in rep["candidates"] if c["config"] == "pyGIMLi RungeKutta.step order=3"]
    assert known and all(c["known"] == R.ALREADY_KNOWN for c in known)
    assert rep["candidate_counts"]["DIRECT"]["already_known"] == len(known)
    md = (out / "harvest_report_r4.md").read_text()
    assert R.ALREADY_KNOWN in md and R.LOW_RECALL in md and R.RULE_ARTEFACT in md
    assert "Wilson 95%" in md and "excluding gimli-org/pyGIMLi" in md
    # every line that names a Trixi.jl map carries the label
    for line in md.splitlines():
        if "trixi-framework/Trixi.jl" in line and line.startswith(("- ", "  - ", "| ")):
            assert R.TRIXI_LABEL in line, line
    for f in ("harvest_report_r4.md", "trace_list_r4.md", "HANDCHECK_R4.md"):
        low = (out / f).read_text().lower()
        assert "human" not in low and "person" not in low and " bug" not in low, f
    # rates never pooled: the totals block has counts only
    assert "accepted_rate" not in rep["totals_counts_only"]["all"]
    assert rep["sample"]["seed"] == "20261205:rej4"


def test_probe_coverage_rule_only_for_trixi_probe_types(D, tmp_path):
    res = {"verdict": "UNKNOWN", "cause": "crash", "detail": "MethodError: no method matching foo(::Int)"}
    m = {"repo": "trixi-framework/Trixi.jl"}
    assert D.probe_coverage(str(tmp_path), "x", 0, m, {}, res, None) is res      # not a probe type
    assert not D._is_probe_type_method_error("MethodError: no method matching foo(::Int)")
    assert D._is_probe_type_method_error("MethodError: no method matching decompose(::ExactNum)")
    other = {"verdict": "UNKNOWN", "cause": "crash", "detail": "MethodError: no method matching f(::ExactNum)"}
    assert D.probe_coverage(str(tmp_path), "x", 0, {"repo": "CliMA/ClimaTimeSteppers.jl"}, {}, other, None) is other
