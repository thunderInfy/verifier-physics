"""The G1-enc referee preregistration on main (research/next-paper/g1enc-referee/PREREG.md).

The bundles, the answer key and the mutant generator are held until the referee runs are done; main has only their
sha256 (PREREG.md section 9). These tests check that:
  (a) PREREG.md gives a 64-hex sha256 for every held path, and the sha256 of the brief on main;
  (b) a held path that is present in the working tree (after the post-run publication) has the registered sha256;
      while it is absent the check is skipped;
  (c) score.py scores a small made-up key and reviews as its docstring says (nothing here comes from the real key).
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "research" / "next-paper" / "g1enc-referee"
PREREG = HERE / "PREREG.md"

HELD_FILES = ["mutants/key.json", "mutants/elab.json", "mutants/rejects.json", "mutate.py", "v2/MANIFEST.json"]
HELD_DIR = "v2/"
HEX = re.compile(r"[0-9a-f]{64}")


def _registered() -> dict[str, str]:
    """held path -> sha256, from the table rows of PREREG.md section 9: | `path` ... | `hex` |"""
    out = {}
    for line in PREREG.read_text().splitlines():
        m = re.match(r"^\| `([^`]+)`[^|]*\| `([0-9a-f]{64})` \|$", line)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _dir_listing_sha(folder: Path, sub: str) -> str:
    """The same as `find <sub> -type f | LC_ALL=C sort | xargs sha256sum | sha256sum`, run in `folder`."""
    paths = sorted((str(p.relative_to(folder)) for p in (folder / sub).rglob("*") if p.is_file()),
                   key=lambda s: s.encode())
    listing = "".join(f"{_sha((folder / p).read_bytes())}  {p}\n" for p in paths)
    return _sha(listing.encode())


# ---------------------------------------------------------------- (a) every held path is registered

def test_prereg_registers_every_held_path():
    reg = _registered()
    for p in HELD_FILES + [HELD_DIR]:
        assert p in reg and HEX.fullmatch(reg[p]), f"PREREG.md section 9 gives no sha256 for held path {p}"
    text = PREREG.read_text()
    assert "e2c7d117" in text, "PREREG.md must name the held commit"
    assert "Status: DRAFT" in text


def test_prompt_on_main_matches_registered_sha():
    text = PREREG.read_text()
    m = re.search(r"`prompt-v2\.md` on main, byte-identical to the held `v2/prompt\.md`, sha256\s+`([0-9a-f]{64})`",
                  text)
    assert m, "PREREG.md section 9 must give the brief's sha256"
    assert _sha((HERE / "prompt-v2.md").read_bytes()) == m.group(1)


def test_held_material_is_not_on_main_before_publication():
    """Nothing on main may name a mutated unit next to its operator: the README's per-mutant table is gone."""
    readme = (HERE / "README.md").read_text()
    assert "| bundle | unit | op | class |" not in readme


# ---------------------------------------------------------------- (b) present held paths match

@pytest.mark.parametrize("rel", HELD_FILES)
def test_held_file_matches_if_present(rel):
    p = HERE / rel
    if not p.is_file():
        pytest.skip(f"{rel} is held (not published yet)")
    assert _sha(p.read_bytes()) == _registered()[rel], f"{rel} differs from the sha256 registered in PREREG.md"


def test_held_dir_matches_if_present():
    if not (HERE / HELD_DIR).is_dir():
        pytest.skip("v2/ is held (not published yet)")
    assert _dir_listing_sha(HERE, HELD_DIR) == _registered()[HELD_DIR], \
        "v2/ differs from the listing sha256 registered in PREREG.md (a partial v2/ from build_v2.py also differs)"


def test_dir_listing_sha_is_the_documented_command(tmp_path):
    """The helper above must agree with the command PREREG.md writes next to the v2/ hash."""
    assert "find v2 -type f | LC_ALL=C sort | xargs sha256sum | sha256sum" in PREREG.read_text()
    (tmp_path / "v2" / "b").mkdir(parents=True)
    (tmp_path / "v2" / "a.txt").write_bytes(b"one\n")
    (tmp_path / "v2" / "b" / "c.txt").write_bytes(b"two\n")
    (tmp_path / "v2" / "B.txt").write_bytes(b"three\n")
    want = "".join(f"{_sha(d)}  {p}\n" for p, d in [("v2/B.txt", b"three\n"), ("v2/a.txt", b"one\n"),
                                                    ("v2/b/c.txt", b"two\n")])
    assert _dir_listing_sha(tmp_path, "v2/") == _sha(want.encode())


# ---------------------------------------------------------------- (c) score.py on made-up data

def _score_module():
    spec = importlib.util.spec_from_file_location("g1enc_score", HERE / "score.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# Made up for this test: four units u1..u4, two bundles; b1 mutates u1 (class "x", operator "p") and u2 (class "y",
# operator "q").
KEY = {
    "design": {"bundles": ["b0", "b1"]},
    "rows": [{"bundle": "b0", "tag": t, "mutated": False} for t in ("u1", "u2", "u3", "u4")]
    + [{"bundle": "b1", "tag": "u1", "mutated": True, "class": "x", "operator": "p"},
       {"bundle": "b1", "tag": "u2", "mutated": True, "class": "y", "operator": "q"},
       {"bundle": "b1", "tag": "u3", "mutated": False},
       {"bundle": "b1", "tag": "u4", "mutated": False}],
}
REVIEWS = {
    # b0: u1 match, u2 false alarm, u3 unclear, u4 absent (missing)
    "b0": {"units": [{"tag": "u1", "verdict": "match"}, {"tag": "u2", "verdict": "mismatch"},
                     {"tag": "u3", "verdict": "unclear"}]},
    # b1: u1 caught, u2 unclear, u3 match, u4 a verdict outside the three words (missing)
    "b1": {"units": [{"tag": "u1", "verdict": "mismatch"}, {"tag": "u2", "verdict": "unclear"},
                     {"tag": "u3", "verdict": "match"}, {"tag": "u4", "verdict": "probably fine"}]},
}


def _write(d: Path, reviews: dict) -> Path:
    d.mkdir(parents=True, exist_ok=True)
    for b, r in reviews.items():
        (d / f"{b}.json").write_text(json.dumps(r))
    return d


def test_wilson_matches_the_prereg_example():
    S = _score_module()
    p, lo, hi = S.wilson(20, 28)
    assert (round(100 * p), round(100 * lo), round(100 * hi)) == (71, 53, 85)     # PREREG.md section 5
    assert S.wilson(0, 5)[1] == 0.0 and S.wilson(5, 5)[2] == 1.0
    assert S.wilson(0, 0) is None


def test_score_counts_catch_false_alarm_unclear_missing(tmp_path):
    S = _score_module()
    got = S.load_reviews(_write(tmp_path / "r", REVIEWS), KEY["design"]["bundles"])
    s = S.score(KEY, got)
    m, o = s["pooled"]["mutants"], s["pooled"]["originals"]
    assert {k: m[k] for k in ("n", "mismatch", "unclear", "match", "missing")} == \
        {"n": 2, "mismatch": 1, "unclear": 1, "match": 0, "missing": 0}
    assert {k: o[k] for k in ("n", "mismatch", "unclear", "match", "missing")} == \
        {"n": 6, "mismatch": 1, "unclear": 1, "match": 2, "missing": 2}
    assert m["catch_unclear_as_miss"][0] == pytest.approx(1 / 2)
    assert m["catch_unclear_as_catch"][0] == pytest.approx(2 / 2)
    assert o["false_alarm_unclear_as_no_alarm"][0] == pytest.approx(1 / 6)
    assert o["false_alarm_unclear_as_alarm"][0] == pytest.approx(2 / 6)
    assert s["originals_b0"]["n"] == 4 and s["originals_b0"]["mismatch"] == 1
    assert s["originals_b1_b4"]["n"] == 2 and s["originals_b1_b4"]["mismatch"] == 0
    assert s["per_class_descriptive"]["x"]["mismatch"] == 1 and s["per_class_descriptive"]["y"]["unclear"] == 1
    assert set(s["per_operator_descriptive"]) == {"p", "q"}
    assert "kappa" not in s


def test_missing_review_is_left_out_and_kappa(tmp_path):
    S = _score_module()
    bundles = KEY["design"]["bundles"]
    only_b1 = S.load_reviews(_write(tmp_path / "a", {"b1": REVIEWS["b1"]}), bundles)
    s = S.score(KEY, only_b1)
    assert s["reviews"]["b0"] == "no review"
    assert s["originals_b0"]["n"] == 0 and s["originals_b0"]["false_alarm_unclear_as_no_alarm"] is None
    assert s["pooled"]["mutants"]["n"] == 2

    got = S.load_reviews(_write(tmp_path / "r", REVIEWS), bundles)
    same = S.score(KEY, got, got)
    assert same["kappa"]["three_way"]["kappa"] == pytest.approx(1.0)
    assert same["kappa"]["three_way"]["n"] == 8


def test_score_cli_writes_report_and_json(tmp_path, capsys):
    S = _score_module()
    key = tmp_path / "key.json"
    key.write_text(json.dumps(KEY))
    out = tmp_path / "s.json"
    rc = S.main(["--key", str(key), "--reviews", str(_write(tmp_path / "r", REVIEWS)), "--json", str(out)])
    assert rc == 0
    text = capsys.readouterr().out
    assert "pooled mutants" in text and "descriptive only (no bar)" in text
    assert json.loads(out.read_text())["pooled"]["mutants"]["n"] == 2
