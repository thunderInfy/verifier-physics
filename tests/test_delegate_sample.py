"""Round 3 (s13): benchmark/stepmap/sample_delegate.py and its committed output delegate_sample.json.

The script is rerun (as a subprocess, writing to a temporary file) and must reproduce the committed file byte for
byte; the sample is checked against population.json; the Hamilton rule is checked on hand-worked examples and the
committed allocation against the table worked by hand from the population counts.
"""
import hashlib
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = os.path.join(ROOT, "benchmark", "stepmap")
SCRIPT = os.path.join(SM, "sample_delegate.py")
OUT = os.path.join(SM, "delegate_sample.json")
POP = os.path.join(SM, "population.json")

sys.path.insert(0, SM)
import sample_delegate  # noqa: E402

# Worked by hand from population.json: 150*N_r/1123, floors sum to 143, the 7 seats left go to the remainders
# .96 moose, .89 pyGIMLi, .87 ClimaTimeSteppers, .76 code_saturne, .55 XCALibre, .49 anuga, and .469 adflow, which
# ties simpeg (both N_r = 11) and wins on name ('mdolab/adflow' < 'simpeg/simpeg').
EXPECTED = {
    "CliMA/ClimaTimeSteppers.jl": (29, 4),
    "FiniteVolumeTransportPhenomena/JFVTool.jl": (8, 1),
    "GeoscienceAustralia/anuga_core": (86, 12),
    "INSIGNEO/openBF": (2, 0),
    "SciML/FiniteVolumeMethod.jl": (10, 1),
    "SciML/RootedTrees.jl": (9, 1),
    "WIAS-PDELib/VoronoiFVM.jl": (15, 2),
    "code-saturne/code_saturne": (133, 18),
    "gimli-org/pyGIMLi": (104, 14),
    "idaholab/moose": (112, 15),
    "mberto79/XCALibre.jl": (64, 9),
    "mdolab/adflow": (11, 2),
    "simpeg/discretize": (1, 0),
    "simpeg/simpeg": (11, 1),
    "sintefmath/Jutul.jl": (360, 48),
    "stfc/PSyclone": (15, 2),
    "trixi-framework/Trixi.jl": (144, 19),
    "usnistgov/fipy": (8, 1),
    "vavrines/Kinetic.jl": (1, 0),
}


@pytest.fixture(scope="module")
def doc():
    return json.load(open(OUT, encoding="utf-8"))


@pytest.fixture(scope="module")
def delegate():
    pop = json.load(open(POP, encoding="utf-8"))["candidates"]
    return {c["id"]: c for c in pop if c.get("in_scope") is True and c.get("adapter_kind") == "delegate"}


def test_rerun_is_byte_identical(tmp_path):
    out = tmp_path / "delegate_sample.json"
    subprocess.run([sys.executable, "-I", SCRIPT, "--out", str(out)], check=True, capture_output=True)
    assert out.read_bytes() == open(OUT, "rb").read()


def test_in_process_build_matches_file():
    assert sample_delegate.dumps(sample_delegate.build()).encode("utf-8") == open(OUT, "rb").read()


def test_header(doc):
    assert doc["seed"] == "20261205:deleg3"
    assert doc["size"] == 150
    assert "20261205:deleg3|" in doc["rule"] and "ties by repo name ascending" in doc["rule"]
    assert doc["population_json_sha256"] == hashlib.sha256(open(POP, "rb").read()).hexdigest()
    assert doc["population_size"] == 1123
    assert doc["repositories"] == 19


def test_ids_150_unique_in_delegate(doc, delegate):
    ids = doc["ids"]
    assert len(ids) == 150
    assert len(set(ids)) == 150
    assert ids == sorted(ids)
    assert set(ids) <= set(delegate)
    assert len(delegate) == 1123


def test_allocation(doc, delegate):
    rows = {r["repo"]: (r["N_r"], r["n_r"]) for r in doc["per_repo"]}
    assert rows == EXPECTED
    assert sum(n for _, n in rows.values()) == 150
    assert sum(N for N, _ in rows.values()) == 1123
    for r in doc["per_repo"]:
        assert r["floor"] == 150 * r["N_r"] // 1123
        assert r["n_r"] in (r["floor"], r["floor"] + 1)
    # each repo's ids are its first n_r by the seeded hash
    by_repo = {}
    for i, c in delegate.items():
        by_repo.setdefault(c["repo"], []).append(i)
    for repo, (_, n) in EXPECTED.items():
        key = lambda i: hashlib.sha256(("20261205:deleg3|" + i).encode("utf-8")).hexdigest()
        want = sorted(by_repo[repo], key=key)[:n]
        got = [i for i in doc["ids"] if delegate[i]["repo"] == repo]
        assert sorted(got) == sorted(want), repo


def test_hamilton_mini_examples():
    h = sample_delegate.hamilton
    # quotas 3.5, 2.1, 1.4: floors 3, 2, 1; the one seat left goes to the largest remainder (a)
    assert h({"a": 5, "b": 3, "c": 2}, 7) == {"a": 4, "b": 2, "c": 1}
    # quotas 0.5, 0.5, 1: the one seat left ties a and b; a wins on name, b gets 0 (no forced minimum)
    assert h({"b": 1, "a": 1, "c": 2}, 2) == {"a": 1, "b": 0, "c": 1}
    # exact quotas need no remainder seats
    assert h({"x": 2, "y": 6}, 4) == {"x": 1, "y": 3}
    # remainders compared exactly: 1/3 vs 1/3 vs 1/3, one seat, ties by name
    assert h({"q": 1, "p": 1, "r": 1}, 1) == {"p": 1, "q": 0, "r": 0}
