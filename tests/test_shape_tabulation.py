"""The shape tabulation of sets 3 and 4: the committed page is what the script gives from the json, and its input
check passes and refuses a broken classification."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "benchmark" / "later_readings" / "shape_tabulation.py"
PAGE = ROOT / "benchmark" / "later_readings" / "SHAPES_V3_V4.md"


def _mod():
    spec = importlib.util.spec_from_file_location("shape_tabulation", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_check_passes():
    d = _mod().load()
    assert len(d["cls"]["v4"]) == 217
    assert len(d["cls"]["v3"]) == 151


def test_page_is_committed_byte_for_byte():
    m = _mod()
    assert m.page(m.load()).encode() == PAGE.read_bytes()


def _refused_with(tmp_path, edit) -> bool:
    m = _mod()
    data = json.loads(m.DATA.read_text())
    edit(data)
    p = tmp_path / "shapes.json"
    p.write_text(json.dumps(data))
    m.DATA = p
    try:
        m.load()
    except m.Refused:
        return True
    return False


def test_refuses_unknown_shape(tmp_path):
    assert _refused_with(tmp_path, lambda d: d["claims"][0].update(shape="no_such_shape"))


def test_refuses_missing_claim(tmp_path):
    assert _refused_with(tmp_path, lambda d: d["claims"].pop())


def test_refuses_n_independent_off_iteration(tmp_path):
    def edit(d):
        c = next(c for c in d["claims"] if c["shape"] == "all_n_iteration")
        c["n_independent"] = None
    assert _refused_with(tmp_path, edit)
