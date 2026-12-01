"""The coverage-bins report of set 4: the committed page is what the script gives, and its input check passes."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "benchmark" / "later_readings" / "coverage_bins_v4_report.py"
PAGE = ROOT / "benchmark" / "later_readings" / "COVERAGE_V4.md"


def _mod():
    spec = importlib.util.spec_from_file_location("coverage_bins_v4_report", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_check_passes():
    d = _mod().load()
    assert len(d["keys"]) == 255
    assert sum(k[0] == "r1" for k in d["keys"]) == 125
    assert sum(k[0] == "r2" for k in d["keys"]) == 130
    assert d["typed"] == {"r1": 7, "r2": 3}


def test_page_is_committed_byte_for_byte():
    m = _mod()
    assert m.page(m.load()).encode() == PAGE.read_bytes()


def test_refuses_other_rules(tmp_path):
    m = _mod()
    other = tmp_path / "rules.md"
    other.write_text("other rules\n")
    m.RULES = other
    try:
        m.load()
    except m.Refused:
        return
    raise AssertionError("not refused")


def test_kappa_formula():
    m = _mod()
    po, k = m.kappa([("K", "K"), ("X", "X"), ("K", "X"), ("X", "K")], m.FOUR)
    assert po == 0.5 and k == 0.0
