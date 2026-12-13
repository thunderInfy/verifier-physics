"""J0b on the stored round 2 (window amendment benchmark/prereg/20261212T165145Z-ec-s4-v4-j0b-r2-window.md, RECORD
20261212T172939Z-ec-s4-v4-j0b-r2-record.md). A precondition, NOT a proof.

1. The driver r2_stored_j0b.py is the one the window amendment pins by sha256; the gate and point-builder files are
   the ones it lists; the run files are the ones the RECORD lists (julia.jsonl through its xz packing).
2. Rescoring from the run files alone (no Julia, no case files) reproduces J0B_R2.md and j0b_r2.json byte for byte
   and the RECORD's counts: 963 yes cases (2889 rows); J0 kept 162 (486); J0b keeps 963 (2889); 0 refused on the
   differential; the 33 burgers_n cases (99 rows) J0 refused as 'threw MethodError' kept in the normal form.
3. Every yes row of the stored run is scored once, with J0's outcome from run/j0/gated.json, and its call form and
   equations type from its own stack's reading.
4. Live (skips without Julia; tests/SKIPS.md): three regenerated cases in the normal form (burgers_n, euler2d,
   swe2d) through j0b_gate.run_julia give the recorded Julia result and are kept by the gate.
"""
import hashlib
import json
import lzma
import shutil
import sys
from pathlib import Path

import pytest
from conftest import assert_moved_under_entry

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
sys.path.insert(0, str(V4))
import j0_gate as JG  # noqa: E402
import j0b_gate as B  # noqa: E402
import r2_stored as RS  # noqa: E402
import r2_stored_j0 as RJ  # noqa: E402
import r2_stored_j0b as X  # noqa: E402
import r2_stored_materialise as RM  # noqa: E402

PREREG = ROOT / "benchmark" / "prereg"
WINDOW = PREREG / "20261212T165145Z-ec-s4-v4-j0b-r2-window.md"
RECORD = PREREG / "20261212T172939Z-ec-s4-v4-j0b-r2-record.md"
DRIVER_SHA256 = "a0946f0452c195b971f8d058f1176fb2e6193dd69f7f5f70d2025bf631212632"
GATE_FILES = {
    "j0b_gate.py": "ba12884449b304932197dcd67fc677495e0de5a7ba17e0fa6870f6f4705c7b80",
    "j0_gate.py": "11bb39377e82a973dd8a37586d95eaceb320cd8617930e96c566468a09e3ae96",
    "julia_blind1.py": "38480b72a48a79d5c182d8dc05fa861b93041e2528af72ebfc3b31a124ba4e62",
    "julia_f5.py": "7c7a38ea4ce070aa40bce2c36eea78ce0b141fc27191ac0e8537f640caf744d4",
    "julia_a6.py": "c3474c96fba681a2b57a4c98ec6e4fe59a996b5e98277ab06797d459fd28d1ab",
    "j0_report.py": "2520f43336175c1a97fa4029ab9ee5c694dc7ffdb48167effc8228cfeb54b1a0",
    "make_toys_blind1.py": "c95fabd7a8c65be576c246784fae684812a2a0c7d044f72e57ba312a68ed63f6",
}
RUN_FILES = {   # as the RECORD lists them; julia.jsonl and the reader rows by their uncompressed bytes
    "J0B_R2.md": "139c19262a0bdd2018bfae6b70aca4738b62640ac21a3217aa9d32403bfe1cef",
    "j0b_r2.json": "24c66362d3f847a9c350038634fa1fe8ee345b8a92ad9b0eb61d904aa78fd488",
    "packages.jsonl": "29e428870aa8fff14b168d24a4f80bea92cd405a3e7204278e226d54e5a5259c",
    "reader.jsonl.xz": "9b127eb608abbc0a0589254a91db28bbdcc3f3146d7cbb91a49aa095d13fb188",
}
# j0_report.py: own_ec only (amendment 20261213T102727Z); this run imports j0_report for its PHYSICAL sentence alone
MOVED_AFTER = {"j0_report.py": "20261213T102727Z-ec-s4-v4-j0-own-ec-non-finite.md"}
READER_ROWS_SHA256 = "6a535e63efd7ceaf6f66ee38a60ccb6e499ffe22c5291c887b6316f22bf7803f"
JULIA_SHA256 = "5efe729ca09c8c2bf6a1b20a7a66c89bdc9f48e14c89a076a1a9bafc27232b3f"
LIVE = (("r2A", "00070"), ("r2A", "00496"), ("r2A", "01442"))   # burgers_n, euler2d normal, swe2d normal


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


@pytest.fixture(scope="module")
def unpacked(tmp_path_factory):
    """The run files in a temporary directory, julia.jsonl unpacked from its xz."""
    d = tmp_path_factory.mktemp("j0b_r2")
    for n in ("reader.jsonl.xz", "packages.jsonl"):
        shutil.copy(X.OUT / n, d / n)
    (d / "julia.jsonl").write_bytes(lzma.decompress((X.OUT / "julia.jsonl.xz").read_bytes()))
    return d


@pytest.fixture(scope="module")
def rescored(unpacked):
    """J0b on every row from the run files (about 2 minutes: the exact comparisons in mpmath)."""
    return X.report(out=unpacked, write=False)


def test_driver_and_gate_files_are_the_pinned_ones():
    assert sha((V4 / "r2_stored_j0b.py").read_bytes()) == DRIVER_SHA256
    w = WINDOW.read_text()
    assert DRIVER_SHA256 in w
    for n, h in GATE_FILES.items():
        assert n in w and h in w, n
        if n in MOVED_AFTER:     # changed under a later entry, in code the run does not call
            assert_moved_under_entry(f"benchmark/ec_s4/v4/{n}", h, MOVED_AFTER[n])
        else:
            assert sha((V4 / n).read_bytes()) == h, n
    assert X.window_entry() == "20261212T165145Z"


def test_run_files_are_the_recorded_ones():
    rec = RECORD.read_text()
    for n, h in RUN_FILES.items():
        assert sha((X.OUT / n).read_bytes()) == h, n
        assert h in rec, n
    raw = lzma.decompress((X.OUT / "reader.jsonl.xz").read_bytes())
    assert sha(raw) == READER_ROWS_SHA256 and READER_ROWS_SHA256 in rec and raw.count(b"\n") == 2889
    jl = lzma.decompress((X.OUT / "julia.jsonl.xz").read_bytes())
    assert sha(jl) == JULIA_SHA256 and JULIA_SHA256 in rec and jl.count(b"\n") == 963


def test_report_regenerates_from_the_run_files(rescored):
    md = rescored["md"]
    res = {k: v for k, v in rescored.items() if k != "md"}
    assert md == (X.OUT / "J0B_R2.md").read_text()
    assert json.dumps(res, separators=(",", ":"), default=str) + "\n" == (X.OUT / "j0b_r2.json").read_text()
    assert "NOT a proof" in md and "window for this run: amendment 20261212T165145Z" in md


def test_counts_are_the_recorded_ones(rescored):
    T = json.loads(json.dumps(rescored["tables"]))   # (cases, rows) tuples as lists
    assert T["all"]["yes"] == [963, 2889]
    assert T["all"]["j0"] == {"kept": [162, 486], "J0: no points": [768, 2304], "J0: threw MethodError": [33, 99]}
    assert T["all"]["j0b"] == {"kept": [963, 2889]}
    for st in ("a6", "a4", "frozen"):
        assert T["stack"][st]["yes"] == [963, 963] and T["stack"][st]["j0b"] == {"kept": [963, 963]}
        assert T["stack"][st]["j0"]["kept"] == [162, 162]
    want = {"burgers": 62, "euler1d": 133, "euler2d": 293, "euler3d": 284, "swe1d": 58, "swe2d": 133}
    assert {s: b["yes"][0] for s, b in T["system"].items()} == want
    assert {s: b["j0b"]["kept"][0] for s, b in T["system"].items()} == want
    rows = rescored["rows"]
    assert not [r for r in rows if r["j0b"] == "J0: differential"]
    bn = [r for r in rows if r["seed_flux"] == "burgers_n"]
    assert len(bn) == 99 and len({(r["set"], r["id"]) for r in bn}) == 33
    assert all((r["j0"], r["j0b"], r["form"]) == ("J0: threw MethodError", "kept", "normal") for r in bn)
    assert "## Yes rows J0b refuses on the differential (false-yes candidates): 0 rows, 0 cases" in rescored["md"]


def test_every_yes_row_once_with_its_own_stacks_call(rescored):
    rows = rescored["rows"]
    gated = json.loads((X.WORK / "j0" / "gated.json").read_text())
    assert sorted((r["set"], r["id"], r["stack"]) for r in rows) == sorted((g["set"], g["id"], g["stack"])
                                                                          for g in gated)
    assert len(rows) == len(RJ.yes_rows(X.WORK)) == 2889
    readers = X.load_readers()
    for r in rows:
        own = readers[(r["stack"], r["set"], r["id"])]
        assert r["form"] == own["direction_kind"] and r["eq_type"] == own["eq_type"].split("{")[0]
        assert r["call_a6_first"] == [r["form"], r["eq_type"]]
        assert r["verdict_now"] == r["verdict_run"] and r["julia_version"] == "1.10.14"


def test_live_julia_on_three_regenerated_normal_form_cases(tmp_path):
    jl = JG.julia_bin()
    if not (jl and JG.julia_versions(jl)):
        pytest.skip("no Julia, or StaticArrays not loadable in the J0 depot")
    man = RS.manifest(RM.DEFAULT)
    want = {(r["set"], r["id"]): r for r in man["cases"] if (r["set"], r["id"]) in LIVE}
    built = {}
    for s in {k[0] for k in LIVE}:
        cases, _ = RS._r2().build_cases(batch=RS.SETS[s])
        built[s] = {c["id"]: c for c in cases}
    rows = [(want[k], {n: t.encode("utf-8") for n, t in sorted(RS.printed(built[k[0]][k[1]])["files"].items())})
            for k in LIVE]
    d = tmp_path / "cases"
    d.mkdir()
    (d / "MANIFEST.json").write_text(json.dumps({"cases": [w for w, _ in rows]}))
    assert RM.materialise(d, rows=rows, log=lambda s: None) == (len(LIVE), [])
    readers = X.load_readers()
    jd = tmp_path / "jl"
    jd.mkdir()
    (jd / "julia.jsonl").write_bytes(lzma.decompress((X.OUT / "julia.jsonl.xz").read_bytes()))
    jrec = X.load_julia(jd)
    for k in LIVE:
        m = want[k]
        x = RJ.materialise(d, m, tmp_path / k[1])
        assert x["mat"] is None
        form, eqt = X.call_of(readers, "a6", k, m["system"])
        assert form == "normal"
        res = B.run_julia(jl, Path(x["dir"]), m["system"], m["name"], eqt, form, tmp_path)
        assert res == jrec[k + (form, eqt)]["julia"], k
        g = B.gate("VERIFIED", m["system"], readers[("a6",) + k], res, None)
        assert g["j0"] == "passed", (k, g)
