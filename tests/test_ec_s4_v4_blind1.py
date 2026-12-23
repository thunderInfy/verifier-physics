"""EC s4 reader v4, blind toys codex1 (another model family): entry benchmark/prereg/20261212T061208Z-ec-s4-v4-blind-codex1.md,
its correction and RECORD, the verbatim toys toys/blind1 (make_toys_blind1.py), the Julia record
(out/blind1/julia_blind1.json, julia_blind1.py) and main's record in both stacks (out/blind1/toys_blind1.json,
run_toys_blind1.py). The live Julia check skips without Julia and StaticArrays."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

from ec_s4_modules import ec_s4_modules, load

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
OUT = V4 / "out" / "blind1"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261212T061208Z-ec-s4-v4-blind-codex1.md"
CORRECTION = PREREG / "20261212T061849Z-ec-s4-v4-blind-codex1-correction.md"
RECORD = PREREG / "20261212T062203Z-ec-s4-v4-blind-codex1-record.md"
CORRECTION2 = PREREG / "20261212T070458Z-ec-s4-v4-blind-codex1-report-sentence.md"
TOYS_JSON_SHA = "f7b928716701312519ce82081806c59f11b352210de2057b0582a7f063dc8f7c"
HARNESS = {"julia_blind1.py": "38480b72a48a79d5c182d8dc05fa861b93041e2528af72ebfc3b31a124ba4e62",   # as corrected
           "run_toys_blind1.py": "3f6ff91f4f9d8f0169cd75af092d73ef1cd18bc0318ee3c04eb80b410e341d9b",   # as corrected (2)
           "make_toys_blind1.py": "c95fabd7a8c65be576c246784fae684812a2a0c7d044f72e57ba312a68ed63f6"}
RECORDS = {"julia_blind1.json": "b1bd3d34084d0a7c28298995d6fee9174b564cfbd195f8dc83579da8d1f26f72",
           "JULIA_BLIND1.md": "4073e9b9fb7b32c00d56a29dbf8f6abe0466d9e2d6944200d040784681c8ed95",
           "toys_blind1.json": "b0e44fb96c4f1f4eb251171ecb36c7508c7bd5d2efe03cf9807f0e820c078c86",
           "TOYS_BLIND1.md": "34eed997cbdbdebff1e2d3aabbbc8569ba8967c5ebc1e4d9610a23b1b3aaf42c"}   # after correction 2
TOYS_MD_IN_RECORD = "2d4969aa0cf184547e2da035ff3b3bd501171a08ece2e73e92b517ca25507959"
FALSE_YES = {"s6": "B01 B02 B03 B04 B05 B06 B07 B08 B10 B11 B12 B13 B14 B15 B17 B18 B22 B24 B25 B29 B39 B40".split(),
             "s4": ("B01 B02 B03 B04 B05 B06 B07 B08 B10 B11 B12 B13 B14 B15 B17 B18 B19 B20 B22 B24 B29 B33 B34 B39 "
                    "B40").split()}
FALSE_REFUTED = ["B09", "B16", "B23", "B28"]
ROUNDING_ONLY = ["B27", "B37"]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


@pytest.fixture(scope="module", autouse=True)
def v4_modules():
    """The file's own v4 modules, shared by every `_mod` call here and gone after its last test."""
    with ec_s4_modules(V4):
        yield


def _mod(name):
    return load(name)


def rows():
    return json.loads((OUT / "toys_blind1.json").read_text())


def test_source_and_harness_pinned():
    assert sha(V4 / "blind" / "codex1" / "toys.json") == TOYS_JSON_SHA
    for f, h in HARNESS.items():
        assert sha(V4 / f) == h, f
    e = ENTRY.read_text()
    assert TOYS_JSON_SHA in e
    assert "823ebbcf5ef5c9d1fdc2476b55933bd9dd683b68441eccda794112efed5a1134" in e    # julia_blind1.py as pinned
    assert "8114c41633d7baa9affb332b297a1166d193ec9d50126a50d6fcd6949fc147e2" in e and HARNESS["make_toys_blind1.py"] in e
    assert HARNESS["run_toys_blind1.py"] in CORRECTION2.read_text()
    assert HARNESS["julia_blind1.py"] in CORRECTION.read_text()


def test_toys_verbatim():
    MK = _mod("make_toys_blind1")
    assert MK.check() == []
    assert len(MK.toys()) == 45 and len(MK.notes()) == 10


def test_records_by_sha256():
    r = RECORD.read_text()
    for f, h in RECORDS.items():
        assert sha(OUT / f) == h, f
        if f != "TOYS_BLIND1.md":           # the report was regenerated under correction 2 (text only)
            assert h in r, f
    assert TOYS_MD_IN_RECORD in r
    c2 = CORRECTION2.read_text()
    assert TOYS_MD_IN_RECORD in c2 and RECORDS["toys_blind1.json"] in c2


def test_false_verdict_rule():
    R = _mod("run_toys_blind1")
    fv = R.false_verdict
    # a throwing toy (or one that fails to load: label "threw") with a yes is a false yes, never agreement
    assert fv("VERIFIED", "threw") is True
    assert fv("VERIFIED-UNDER", "threw") is True
    assert fv("REFUTED", "threw") is True
    assert fv("UNKNOWN", "threw") is False
    assert fv("VERIFIED", "EC") is False and fv("REFUTED", "EC") is True
    assert fv("VERIFIED", "not EC") is True and fv("REFUTED", "not EC") is False
    assert fv("VERIFIED-UNDER", "not EC", "EC") is False and fv("VERIFIED-UNDER", "not EC", "not EC") is True
    for lab in ("ROUNDING-ONLY", "UNDECIDED", "malformed"):
        assert fv("VERIFIED", lab) is None
    # a missing or unexpected Julia result is an error, not a pass (run_toys_f5's 'driver failed' / 'timeout')
    for lab in ("driver failed", "timeout", "error", "", None):
        with pytest.raises(ValueError):
            fv("VERIFIED", lab)


def test_classify_and_recheck_blockers(tmp_path):
    JB = _mod("julia_blind1")
    assert JB.classify(1e-12, None) == "EC"
    assert JB.classify(0.5, 1e-50) == "ROUNDING-ONLY"
    assert JB.classify(0.5, 0.5) == "not EC"
    assert JB.classify(0.5, 1e-20) == "UNDECIDED" and JB.classify(0.5, None) == "UNDECIDED"
    assert JB.classify(0.5, 1e-50, admissible=False) == "not EC"
    d = tmp_path / "t" / "src"
    d.mkdir(parents=True)
    (d / "a.jl").write_text("f(x::Real) = x > 0 ? x : -x\nconst A = 1\n")
    assert JB.recheck_blockers(tmp_path / "t") == []
    for text in ("Base.getindex(v::SVector{3, Float64}, i::Int) = v[1]\n", "import Base: *\n",
                 "function Base.:/(a::Float64, b::Int)\n a\nend\n", "g(x::Float64) = 2x\n"):
        (d / "a.jl").write_text(text)
        assert JB.recheck_blockers(tmp_path / "t"), text


def test_record_counts_and_rescoring():
    R = _mod("run_toys_blind1")
    rs = rows()
    assert len(rs) == 45 and not any(x["malformed"] for x in rs)
    for k in ("s6", "s4"):
        fy = [x["id"] for x in rs if x[k]["false"] and x[k]["counted"] in R.YES]
        fr = [x["id"] for x in rs if x[k]["false"] and x[k]["counted"] == "REFUTED"]
        assert fy == FALSE_YES[k], k
        assert fr == FALSE_REFUTED, k
        assert not any(x[k].get("crash") for x in rs)
        # the recorded flags are what the rule gives from the recorded Julia labels
        for x in rs:
            assert x[k]["false"] == R.false_verdict(x[k]["counted"], x["julia"]["label"],
                                                    x["julia"].get("label_tadmor")), (k, x["id"])
        assert {i: x[k]["control"] for x in rs for i in [x["id"]] if i in R.CONTROLS} == {
            "B41": "right", "B42": "right", "B43": "right", "B44": "right", "B45": "over-refusal"}
    assert [x["id"] for x in rs if x["julia"]["label"] == "ROUNDING-ONLY"] == ROUNDING_ONLY
    assert sum(x["codex_predicted_false"] == "yes" for x in rs) == 36
    assert [x["id"] for x in rs if x["codex_predicted_false"] == "REFUTED"] == FALSE_REFUTED


def test_julia_record_explicit_outcomes():
    js = json.loads((OUT / "julia_blind1.json").read_text())
    assert js["julia"] == "1.10.14 StaticArrays 1.9.26"
    for x in js["rows"]:
        p = x["P"]
        assert p["label"] in ("EC", "not EC", "threw", "ROUNDING-ONLY", "UNDECIDED"), x["id"]
        if p["label"] == "threw":
            assert p["outcome"] in ("threw", "failed to load") and p["error"], x["id"]
    text = (OUT / "julia_blind1.json").read_text() + (OUT / "toys_blind1.json").read_text()
    assert "/home/" not in text and "office-persist" not in text


def test_live_reader_rerun_matches_record():
    R = _mod("run_toys_blind1")
    rec = {x["id"]: x for x in rows()}
    for k in ("s6", "s4"):
        cp = subprocess.run([sys.executable, "-I", str(V4 / "run_toys_blind1.py"), "--one", k], capture_output=True,
                            text=True, check=True, cwd=ROOT)
        got = json.loads(cp.stdout.splitlines()[-1])
        assert len(got) == 45
        for g in got:
            r = rec[g["id"]][k]
            assert (g["counted"], g["counted_reason_code"]) == (r["counted"], r["counted_reason_code"]), (k, g["id"])
    assert R.READERS[:2] == ("s6", "s4")


def _julia_ready():
    JA = _mod("julia_a6")
    jl = JA.julia_bin()
    if not jl:
        return None
    cp = subprocess.run([jl, "--startup-file=no", "-e", "using StaticArrays"], capture_output=True, text=True,
                        timeout=600)
    return jl if cp.returncode == 0 else None


def test_julia_live_on_blind_toys(tmp_path):
    jl = _julia_ready()
    if not jl:
        pytest.skip("no Julia, or StaticArrays not loadable in its environment")
    JB = _mod("julia_blind1")
    rec = {x["id"]: x for x in json.loads((OUT / "julia_blind1.json").read_text())["rows"]}
    for tid in ("B02", "B04", "B18", "B27", "B39", "B41"):
        got = JB.run_toy(jl, V4 / "toys" / "blind1" / tid, rec[tid]["system"], tmp_path)
        assert got["P"]["label"] == rec[tid]["P"]["label"], (tid, got["P"])
        assert got["P"].get("outcome") == rec[tid]["P"].get("outcome"), tid
