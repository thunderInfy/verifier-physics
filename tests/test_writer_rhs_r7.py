"""Round 7 no-injectable-RHS writer brief and inputs (benchmark/claims_r7/writer_rhs/)."""
import hashlib
import json
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(ROOT, "benchmark", "claims_r7", "writer_rhs")
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r7"))
sys.path.insert(0, W)

import make_inputs as MI  # noqa: E402
import rhs_r7 as R  # noqa: E402


def read(name, mode="r"):
    with open(os.path.join(W, name), mode) as fh:
        return fh.read()


def sha(b):
    return hashlib.sha256(b).hexdigest()


INPUTS = json.loads(read("inputs.json"))


def test_brief_is_neutral():
    """The brief names no expected answer, no diagnosis, no package, method or claim."""
    text = read("BRIEF.md").lower()
    banned = ["xcalibre", "godunov", "jameson", "compute_residual", "refresh_stage", "residual", "finite-volume",
              "finite volume", "compressible", "pde", "mesh", "rk2", "rk3", "rk4", "rk5", "expect", "diagnos",
              "not reached", "out of domain", "round 5", "round 6", "earlier session", "other session", "likely",
              "probably", "hard-wired", "hard wired", "trixi", "denominator", "prereg"]
    assert [w for w in banned if w in text] == []
    assert not re.search(r"#\d", text)                  # no claim id
    for phrase in ("`injection point`", "`no injectable right-hand side`", "`undetermined`", "evidence",
                   "points towards a different answer"):
        assert phrase in text


def test_brief_and_schema_agree_with_the_rule():
    schema = json.loads(read("OUTPUT_SCHEMA.json"))
    assert schema["properties"]["schema"]["const"] == R.OUTPUT_SCHEMA
    assert tuple(schema["properties"]["answer"]["enum"]) == R.ANSWERS
    assert tuple(schema["required"]) == R.REQUIRED
    assert R.FIXED_REASON == "no injectable right-hand side"
    assert MI.OUTPUT_NAME == "rhs_r7.json"


def test_inputs_record_the_brief_and_schema():
    assert INPUTS["brief"]["sha256"] == sha(read("BRIEF.md", "rb"))
    assert INPUTS["output_schema"]["sha256"] == sha(read("OUTPUT_SCHEMA.json", "rb"))


def test_four_methods_seven_claims_from_the_baseline():
    groups = R.candidates()
    assert {m: v["claims"] for m, v in INPUTS["methods"].items()} == {f: c for (_r, f), c in groups.items()}
    assert sorted(INPUTS["methods"]) == ["RK2", "RK3", "RK4", "RK5"]
    assert sum(len(v["claims"]) for v in INPUTS["methods"].values()) == 7


def test_each_folder_holds_method_schema_manifest_and_the_source_only():
    schema_sha = sha(read("OUTPUT_SCHEMA.json", "rb"))
    for method, m in INPUTS["methods"].items():
        files = {f["path"]: f["sha256"] for f in m["files"]}
        assert files["METHOD.txt"] == sha(method.encode())
        assert files["OUTPUT_SCHEMA.json"] == schema_sha
        assert "MANIFEST.json" in files
        rest = sorted(p for p in files if p not in ("METHOD.txt", "OUTPUT_SCHEMA.json", "MANIFEST.json"))
        assert rest == sorted("repo/" + p for p in m["repo_paths"])
        assert len(m["repo_paths"]) == 233
        assert m["same_source_as_round5_writer"] is True
        assert not any(re.search(r"#\d", p) for p in files)
        assert m["sessions"] == [f"{method}/a", f"{method}/b"]


def test_same_source_for_every_method():
    srcs = {json.dumps([f for f in m["files"] if f["path"].startswith("repo/")]) for m in INPUTS["methods"].values()}
    assert len(srcs) == 1


def test_payload_and_manifest_are_deterministic():
    src = {"src/b.jl": b"b", "src/a.jl": b"a"}
    p1 = MI.payload("o/r", "M", src)
    p2 = MI.payload("o/r", "M", dict(reversed(list(src.items()))))
    assert list(p1) == list(p2) == ["METHOD.txt", "OUTPUT_SCHEMA.json", "repo/src/a.jl", "repo/src/b.jl"]
    assert MI.manifest("o/r", "c", "t", p1) == MI.manifest("o/r", "c", "t", p2)
    man = json.loads(MI.manifest("o/r", "c", "t", p1))
    assert [f["path"] for f in man["files"]] == list(p1)


def test_spawn_script_is_current_and_runs_two_sessions_per_method():
    lines = [x for x in read("spawn_writers_rhs.sh").splitlines() if x.startswith("office spawn")]
    assert lines == MI.spawn_lines(INPUTS)
    assert len(lines) == 8
    for method in INPUTS["methods"]:
        assert sum(f"--file /tmp/r7_rhs_inputs/{method} " in x for x in lines) == 2


def test_known_paths_resolve_a_session_path():
    known = MI.known_paths("RK2", INPUTS)
    assert R.norm_path("repo/src/XCALibre.jl", known) == "src/XCALibre.jl"


# ---------------------------------------------------------------- build: all folders or none

def _fake_rec(methods=("M1", "M2", "M3")):
    src = {"a.jl": b"x = 1\n"}
    rec = {"methods": {}}
    for meth in methods:
        files = MI.payload("o/r", meth, src)
        files["MANIFEST.json"] = MI.manifest("o/r", "c0", "t0", files)
        rec["methods"][meth] = {"repo": "o/r",
                                "files": [{"path": p, "sha256": MI.sha(b), "bytes": len(b)} for p, b in files.items()]}
    return rec, src


def test_build_writes_every_folder_and_no_temporary(tmp_path):
    rec, src = _fake_rec()
    out = tmp_path / "out"
    MI.build("clones", str(out), rec=rec, read=lambda c, r: ("c0", "t0", src))
    assert sorted(x.name for x in out.iterdir()) == ["M1", "M2", "M3"]
    assert (out / "M2" / "METHOD.txt").read_bytes() == b"M2"
    assert (out / "M2" / "repo" / "a.jl").read_bytes() == src["a.jl"]


def test_build_failure_on_second_method_leaves_nothing_and_rerun_succeeds(tmp_path):
    rec, src = _fake_rec()
    out = tmp_path / "out"
    calls = []

    def failing(c, r):
        calls.append(r)
        if len(calls) == 2:
            raise RuntimeError("forced failure on the 2nd method")
        return "c0", "t0", src

    with pytest.raises(RuntimeError):
        MI.build("clones", str(out), rec=rec, read=failing)
    assert len(calls) == 2
    assert list(out.iterdir()) == []                 # no M1, no temporary directory
    MI.build("clones", str(out), rec=rec, read=lambda c, r: ("c0", "t0", src))
    assert sorted(x.name for x in out.iterdir()) == ["M1", "M2", "M3"]


def test_build_refused_check_on_second_method_leaves_nothing(tmp_path):
    rec, src = _fake_rec()
    rec["methods"]["M2"]["files"][0]["sha256"] = "0" * 64
    out = tmp_path / "out"
    with pytest.raises(SystemExit, match="M2: the folder differs"):
        MI.build("clones", str(out), rec=rec, read=lambda c, r: ("c0", "t0", src))
    assert list(out.iterdir()) == []


def test_build_refuses_a_non_empty_target_before_writing(tmp_path):
    rec, src = _fake_rec()
    out = tmp_path / "out"
    (out / "M3").mkdir(parents=True)
    (out / "M3" / "keep").write_text("k")
    with pytest.raises(SystemExit, match="not empty"):
        MI.build("clones", str(out), rec=rec, read=lambda c, r: ("c0", "t0", src))
    assert sorted(x.name for x in out.iterdir()) == ["M3"]
    assert (out / "M3" / "keep").read_text() == "k"
