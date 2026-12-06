"""benchmark/claims_r5/slot_inputs.py: stage B reads the PRIMARY slots in place and refuses on any mismatch.
Synthetic SLOTS.json and claims files, plus a run on the committed table."""
import hashlib
import json
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R5 = os.path.join(ROOT, "benchmark", "claims_r5")
sys.path.insert(0, R5)

import slot_inputs as SI  # noqa: E402


def _reading(state, source=None, path=None, sha=None):
    return {"PRIMARY": {"state": state, "id": None, "kind": None, "source": source, "path": path, "sha256": sha}}


def make(tmp, files, rows):
    """files: rel path -> text. rows: [(repo, {slot: reading})]."""
    for rel, text in files.items():
        p = os.path.join(tmp, *rel.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as f:
            f.write(text)
    table = {"repos": [{"repo": r, "slots": {s: {"readings": rd} for s, rd in slots.items()}} for r, slots in rows]}
    with open(os.path.join(tmp, "SLOTS.json"), "w") as f:
        json.dump(table, f)
    return str(tmp)


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


A1, B1, B2 = "out/z__one/w1/claims.json", "out_void/a__two/w1-orig/claims.json", "out_pending/a__two/w2-orig/claims.json"
FILES = {A1: "[1]\n", B1: "[2]\n", B2: "[]\n"}


def good_rows():
    # REPOS.md order is z/one before a/two: the output keeps it (no sorting by name)
    return [("z/one", {"w1": _reading("filled", "out", A1, sha("[1]\n")), "w2": _reading("void")}),
            ("a/two", {"w2": _reading("filled", "out_pending", B2, sha("[]\n")),
                       "w1": _reading("filled", "out_void", B1, sha("[2]\n"))})]


def test_primary_in_place_stable_order(tmp_path):
    root = make(tmp_path, FILES, good_rows())
    got = SI.primary(root)
    assert got == [("z/one", "w1", os.path.join(root, "out", "z__one", "w1", "claims.json")),
                   ("a/two", "w1", os.path.join(root, "out_void", "a__two", "w1-orig", "claims.json")),
                   ("a/two", "w2", os.path.join(root, "out_pending", "a__two", "w2-orig", "claims.json"))]
    assert SI.primary(root) == got


def test_refuses_sha_mismatch(tmp_path):
    files = dict(FILES, **{B1: "[2, 3]\n"})
    with pytest.raises(SI.SlotInputError, match="a/two w1: sha256 mismatch"):
        SI.primary(make(tmp_path, files, good_rows()))


def test_refuses_missing_file(tmp_path):
    files = {k: v for k, v in FILES.items() if k != B2}
    with pytest.raises(SI.SlotInputError, match="a/two w2: claims file missing"):
        SI.primary(make(tmp_path, files, good_rows()))


def test_refuses_pending(tmp_path):
    rows = good_rows() + [("c/three", {"w1": _reading("pending"), "w2": _reading("void")})]
    with pytest.raises(SI.SlotInputError, match="c/three w1: PRIMARY slot is pending"):
        SI.primary(make(tmp_path, FILES, rows))


@pytest.mark.parametrize("src,path", [
    ("out_elsewhere", A1),                      # unknown source
    ("out_void", A1),                           # path not under its source
    ("out", "out/../out_void/a__two/w1-orig/claims.json"),
    ("out", "out/z__one/w1/claims.json.clean.json"),
    ("out", None),
])
def test_refuses_bad_entry(tmp_path, src, path):
    rows = good_rows()
    rows[0][1]["w1"] = _reading("filled", src, path, sha("[1]\n"))
    with pytest.raises(SI.SlotInputError, match="z/one w1"):
        SI.primary(make(tmp_path, FILES, rows))


def test_refuses_missing_sha(tmp_path):
    rows = good_rows()
    rows[0][1]["w1"] = _reading("filled", "out", A1, None)
    with pytest.raises(SI.SlotInputError, match="z/one w1"):
        SI.primary(make(tmp_path, FILES, rows))


def test_refuses_missing_slot(tmp_path):
    rows = good_rows()
    del rows[0][1]["w2"]
    with pytest.raises(SI.SlotInputError, match="z/one w2: slot missing"):
        SI.primary(make(tmp_path, FILES, rows))


def test_committed_table():
    with open(os.path.join(R5, "SLOTS.json")) as f:
        table = json.load(f)
    got = SI.primary(R5)
    filled = sum(r["slots"][s]["readings"]["PRIMARY"]["state"] == "filled" for r in table["repos"] for s in SI.SLOTS)
    assert len(got) == filled == sum(table["primary_by_source"][k] for k in SI.SOURCES)
