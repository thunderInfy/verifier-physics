"""Outside benchmark v3, phase A0: the blind readers' view, the agreement subset and the frozen items."""

import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "benchmark" / "outside_v3"
ALLOWED = {"id", "sentence", "scheme", "hypotheses", "location", "quantifier_kind"}
HYPOTHESIS_KEYS = {"text", "location", "standing"}
FREEZE = "52bcced6a365513c09d54a26b0115498319bfac6"
ITEMS = "benchmark/outside_v3/items.jsonl"


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def load_strip():
    spec = importlib.util.spec_from_file_location("strip_v3", D / "strip_v3.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def jsonl(name):
    return [json.loads(line) for line in (D / name).read_text().splitlines()]


def item_ids():
    return [o["id"] for o in jsonl("items.jsonl")]


def test_items_byte_identical_to_freeze():
    frozen = git("show", f"{FREEZE}:{ITEMS}")
    assert hashlib.sha256((D / "items.jsonl").read_bytes()).hexdigest() == hashlib.sha256(frozen).hexdigest()
    assert git("diff", f"{FREEZE}..HEAD", "--", ITEMS) == b""


def test_stripped_has_only_allowed_keys_and_69_lines():
    rows = jsonl("stripped.jsonl")
    assert len(rows) == 69
    for r in rows:
        assert set(r) == ALLOWED, r["id"]
        for h in r["hypotheses"]:
            assert set(h) == HYPOTHESIS_KEYS, r["id"]
    assert [r["id"] for r in rows] == item_ids()


def test_stripped_is_current_output_of_script():
    assert jsonl("stripped.jsonl") == load_strip().stripped_rows()


def test_subset_matches_sha256_mod_4_rule():
    want = [i for i in item_ids() if int(hashlib.sha256(i.encode("utf-8")).hexdigest(), 16) % 4 == 0]
    got = (D / "subset_a2.txt").read_text().splitlines()
    assert got == want
    assert got
