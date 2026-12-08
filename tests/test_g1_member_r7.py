"""Round 7, G1: the frozen member records of Trixi.jl #0 / #1 and the fail-closed member check
(benchmark/claims_r7/g1_member/member_r7.py; PREREG_R7.md, entry "Round 7, G1", items 2 and 4)."""
from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
G1 = ROOT / "benchmark" / "claims_r7" / "g1_member"


def _load():
    name = "member_r7_for_tests"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, G1 / "member_r7.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


M = _load()
MEMBERS = {"0": (G1 / "claim_0" / "MEMBER.txt", "Trixi.PairedExplicitRK2(6, tspan, semi)", 18),
           "1": (G1 / "claim_1" / "MEMBER.txt", "Trixi.PairedExplicitRK3(8, tspan, semi)", 21)}


def fresh(path):
    """Stand-in for a freshly constructed member's bytes: re-encoded from the record's bit patterns (no Julia in the
    test suite). The check itself only ever sees these bytes, never the record's."""
    return M.record_bytes(M.parse_member(path.read_text()))


@pytest.mark.parametrize("claim", ["0", "1"])
def test_member_record_well_formed(claim):
    path, call, n = MEMBERS[claim]
    text = path.read_text()
    rec = M.parse_member(text)
    assert rec["member"] == call and int(rec["doubles"]) == n == len(rec["values"])
    b = M.record_bytes(rec)
    assert len(b) == 8 * n and hashlib.sha256(b).hexdigest() == rec["coefficients sha256"]
    for key in ("claim: trixi-framework/Trixi.jl #" + claim, "docs lines: docs/src/time_integration.md:",
                "constructor call: " + call, "lockfile: benchmark/stepmap/out/harvest_env/logs/"
                "trixi-framework__Trixi.jl.r7.Manifest.toml sha256 ", "julia: ", "OpenBLAS_jll: ",
                "OPENBLAS_NUM_THREADS=1", "CPU model: ", "field order: ", "encoding: IEEE 754 binary64, little-endian"):
        assert key in text, key
    assert f"for the member with sha256 {rec['coefficients sha256']}" in text


def test_member_records_name_the_committed_lockfile():
    h = M.sha256_file(M.LOCK7)
    for path, _, _ in MEMBERS.values():
        assert f"trixi-framework__Trixi.jl.r7.Manifest.toml sha256 {h}" in path.read_text()


@pytest.mark.parametrize("claim", ["0", "1"])
def test_check_ok(claim):
    path, _, _ = MEMBERS[claim]
    rec = M.parse_member(path.read_text())
    r = M.check_member(path, fresh(path), rec["type"], rec["num_stages"])
    assert r == {"status": "OK", "member_sha256": rec["coefficients sha256"],
                 "fresh_sha256": rec["coefficients sha256"]}


@pytest.mark.parametrize("claim", ["0", "1"])
@pytest.mark.parametrize("pos", [0, 7, -1])
def test_tampered_fresh_byte_is_member_mismatch(claim, pos):
    path, _, _ = MEMBERS[claim]
    b = bytearray(fresh(path))
    b[pos] ^= 0x01
    r = M.check_member(path, bytes(b))
    want = M.parse_member(path.read_text())["coefficients sha256"]
    assert r["status"] == "NOT REACHED" and r["reason"] == "member mismatch"
    assert r["member_sha256"] == want and r["fresh_sha256"] == hashlib.sha256(bytes(b)).hexdigest() != want
    assert set(r) == {"status", "reason", "member_sha256", "fresh_sha256"}  # no bytes handed back


def test_other_member_is_mismatch():
    p0, _, _ = MEMBERS["0"]
    p1, _, _ = MEMBERS["1"]
    assert M.check_member(p0, fresh(p1))["reason"] == "member mismatch"
    assert M.check_member(p1, fresh(p0))["reason"] == "member mismatch"


def test_wrong_type_or_stages_is_mismatch():
    path, _, _ = MEMBERS["0"]
    b = fresh(path)
    assert M.check_member(path, b, fresh_type="Trixi.PairedExplicitRK3")["reason"] == "member mismatch"
    assert M.check_member(path, b, fresh_num_stages=7)["reason"] == "member mismatch"


def test_tampered_record_fails_closed(tmp_path):
    path, _, _ = MEMBERS["1"]
    b = fresh(path)
    text = path.read_text()
    rec = M.parse_member(text)
    # a value byte changed in the record (sha256 line left as is): the record no longer hashes to itself
    name, hx, dec = rec["values"][3]
    bad_hx = hx[:-1] + ("0" if hx[-1] != "0" else "1")
    t1 = tmp_path / "m1.txt"
    t1.write_text(text.replace(f"  {name} {hx} {dec}", f"  {name} {bad_hx} {dec}"))
    r = M.check_member(t1, b)
    assert r["status"] == "NOT REACHED" and r["reason"].startswith("member record invalid")
    # the sha256 line changed: fresh bytes no longer match it, or the record is inconsistent; either way not OK
    t2 = tmp_path / "m2.txt"
    t2.write_text(text.replace(rec["coefficients sha256"], "0" * 64))
    assert M.check_member(t2, b)["status"] == "NOT REACHED"
    t3 = tmp_path / "missing.txt"
    assert M.check_member(t3, b)["status"] == "NOT REACHED"


def test_records_reproduce_spike_blas1():
    tables = M.spike_part1_tables()
    for claim, tag in M.CLAIMS:
        path, _, n = MEMBERS[claim]
        rec = M.parse_member(path.read_text())
        assert M.compare_part1(rec, tables[tag]) == (n, [], [])
    assert M.perk2_rows_exact(M.parse_member(MEMBERS["0"][0].read_text())) == []
    assert M.perk3_rows(M.parse_member(MEMBERS["1"][0].read_text())) == M.PART2_BLAS1_PERK3


def test_part1_parser_sees_every_field():
    t = M.spike_part1_tables()
    assert len(t["perk2_6"]) == 18 and len(t["perk3_8"]) == 21
    assert t["perk2_6"]["dt_opt"] == "0.0062178922817111015" and t["perk3_8"]["a_matrix[2,6]"] == "0.18752668495682503"
