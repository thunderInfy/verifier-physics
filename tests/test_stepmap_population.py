"""Round 3 population (s13.2): benchmark/stepmap/population.py and its committed output.

The structural tests always run. The rerun test (rule R11 of the script) needs the 30 local clones and the pinned
Julia binary; it is skipped when they are absent (CI), and runs the script once on the pinned inputs and compares
population.json and population.md byte for byte.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = os.path.join(ROOT, "benchmark", "stepmap")
SCRIPT = os.path.join(SM, "population.py")
OUT = os.path.join(SM, "population.json")
MD = os.path.join(SM, "population.md")
PIN = os.path.join(SM, "PIN_POPULATION.md")
CLONES = os.environ.get("POPULATION_CLONES", "/tmp/harvest/clones")
JULIA = os.environ.get("POPULATION_JULIA", "/tmp/w0708/julia/bin/julia")

sys.path.insert(0, SM)
import population  # noqa: E402


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


@pytest.fixture(scope="module")
def doc():
    return json.load(open(OUT))


def test_inputs_hashes_match_committed_files(doc):
    i = doc["inputs"]
    assert i["population_py_sha256"] == sha(SCRIPT)
    assert i["population_jl_sha256"] == sha(os.path.join(SM, "population_jl.jl"))
    assert i["population_archives_sha256"] == sha(os.path.join(SM, "population_archives.json"))
    assert i["source_list_sha256"] == sha(os.path.join(ROOT, "benchmark/artifact_harvest/source_list.json"))
    assert i["grep_rule_sha256"] == sha(os.path.join(ROOT, "benchmark/artifact_harvest/grep_rule.json"))


def test_pin_population_lists_current_hashes():
    text = open(PIN).read()
    for p in ("benchmark/stepmap/population.py", "benchmark/stepmap/population_jl.jl",
              "benchmark/stepmap/population_archives.json", "benchmark/stepmap/population.json",
              "benchmark/stepmap/population.md"):
        m = re.search(r"`%s` sha256 `([0-9a-f]{64})`" % re.escape(p), text)
        assert m, p
        assert m.group(1) == sha(os.path.join(ROOT, p)), p


def test_every_source_list_repository_is_listed(doc):
    sl = json.load(open(os.path.join(ROOT, "benchmark/artifact_harvest/source_list.json")))
    names = sorted((r["full_name"], r["commit_sha"]) for p in sl["pools"] for r in p["repos"])
    got = sorted((r["repo"], r["commit"]) for r in doc["repositories"])
    assert got == names
    assert sorted(doc["counts"]["per_repository"]) == sorted(n for n, _ in names)
    assert doc["repositories_added_by_grep_rule"] == []


def test_sorted_and_unique(doc):
    key = lambda e: (e["repo"].lower(), e["path"], e["line"], e["qualname"])
    for lst in ("candidates", "not_public"):
        es = doc[lst]
        assert es == sorted(es, key=key)
    ids = [e["id"] for e in doc["candidates"]]
    assert len(ids) == len(set(ids))


def test_every_candidate_has_the_required_fields(doc):
    for e in doc["candidates"]:
        for k in ("repo", "path", "line", "qualname", "language", "adapter_kind", "call_recipe", "contract",
                  "exclusions", "primary_exclusion", "in_scope", "name_evidence"):
            assert k in e, (k, e["id"])
        assert e["contract"] in ("state", "increment", "undeclared")
        assert e["in_scope"] == (not e["exclusions"])
        assert all(x in population.REASONS for x in e["exclusions"])
        if e["contract"] != "undeclared":
            assert e["contract_line"] is not None and e["contract_text"], e["id"]
        if e["language"] in ("python", "julia") and e["kind"] != "regex def":
            assert e["f_evidence"], e["id"]
        if e["language"] in ("c", "c++", "cuda", "fortran"):
            assert e["exclusions"] == ["compiled language"]
        if e["in_scope"]:
            assert e["language"] in ("python", "julia")
            assert e["call_recipe"], e["id"]


def test_counts_add_up(doc):
    t = doc["counts"]["total"]
    es = doc["candidates"]
    assert t["candidates"] == len(es)
    assert t["in_scope"] == sum(e["in_scope"] for e in es)
    assert t["in_scope"] + sum(t["excluded_primary"].values()) == t["candidates"]
    assert sum(t["contract_in_scope"].values()) == t["in_scope"]
    assert t["not_public"] == len(doc["not_public"])
    per = doc["counts"]["per_repository"].values()
    assert sum(r["candidates"] for r in per) == t["candidates"]


def test_known_maps_of_13_5_are_candidates_in_scope(doc):
    """The two maps the soundness runs used (adapters/pygimli.py, adapters/moose.py) must be found by the rules."""
    by = {(e["repo"], e["path"], e["qualname"]): e for e in doc["candidates"]}
    g = by[("gimli-org/pyGIMLi", "pygimli/solver/solver.py", "RungeKutta.step")]
    assert g["in_scope"]
    m = by[("idaholab/moose", "test/tests/time_integrators/explicit_ssp_runge_kutta/compute_gold_values.py",
            "SSPRK.solveStep")]
    assert m["in_scope"] and m["adapter_kind"] == "argument"


def test_contract_rule_examples():
    assert population.contract_of("Returns the new state at t + dt.")[0] == "state"
    assert population.contract_of("Returns the increment du.")[0] == "increment"
    assert population.contract_of("Advance the solver.")[0] == "undeclared"
    c, line, note = population.contract_of("Returns the new state.\nReturns the increment.")
    assert c == "undeclared" and note.startswith("conflict")
    assert population.contract_of("Parameters\n----------\nu : array\n\nReturns\n-------\nu_new : array")[0] == "state"


def test_network_refused():
    import socket
    saved = socket.socket, socket.create_connection
    try:
        socket.socket = population._no_network
        with pytest.raises(RuntimeError):
            socket.socket()
    finally:
        socket.socket, socket.create_connection = saved


@pytest.mark.skipif(not (os.path.isdir(CLONES) and os.path.exists(JULIA)),
                    reason="needs the local clones and the pinned Julia binary")
def test_rerun_is_byte_identical(tmp_path):
    out = tmp_path / "population.json"
    subprocess.run([sys.executable, SCRIPT, "--clones", CLONES, "--julia", JULIA, "--out", str(out)], check=True,
                   cwd=ROOT)
    assert out.read_bytes() == open(OUT, "rb").read()
    assert (tmp_path / "population.md").read_bytes() == open(MD, "rb").read()
