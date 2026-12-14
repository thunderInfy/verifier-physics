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


def test_prereg_status_is_final():
    status = [l for l in PREREG.read_text().splitlines() if l.startswith("Status:")]
    assert len(status) == 1
    assert "DRAFT" not in status[0]
    assert status[0].startswith("Status: FINAL, agreed by the team on 2026-12-14 before any referee run.")
    assert "Changes after this point go in Amendments, dated, with the reason." in status[0]
    assert "not yet agreed" not in PREREG.read_text()
    assert "draft" not in (HERE / "README.md").read_text().lower()


def test_prereg_states_the_bar_thresholds_and_pinned_models():
    text = " ".join(PREREG.read_text().split())
    for s in ("at least 20 of 28", "20/28: lower bound 0.529", "19/28: 0.493, FAIL",
              "at most 10 of 92", "10/92: upper bound 0.189", "11/92: 0.202, FAIL",
              "--clean --codex --codex-model gpt-6.3-astra --codex-effort high",
              "model `gpt-6.3-astra`, reasoning effort `high`", "model `claude-opus-5-5`, effort `high`",
              "We expect it to overestimate the catch rate for natural misformalizations",
              "the natural-error arm (10.ii) is the check", "of which l located",
              "6ee471e04d635ef4b2f583bec60f5d5dc772d06b0d04acfd97d79ded5a0b45b8"):
        assert s in text, s
    assert "UPPER BOUND" not in text and "upper bound on its catch rate" not in text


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


def test_bar_thresholds_from_wilson():
    S = _score_module()
    assert (S.CATCH_PASS_MIN, S.FALSE_ALARM_PASS_MAX) == (20, 10)
    assert S.wilson(20, 28)[1] >= 0.5 > S.wilson(19, 28)[1]
    assert S.wilson(10, 92)[2] <= 0.2 < S.wilson(11, 92)[2]
    assert (round(S.wilson(19, 28)[1], 3), round(S.wilson(20, 28)[1], 3)) == (0.493, 0.529)
    assert (round(S.wilson(10, 92)[2], 3), round(S.wilson(11, 92)[2], 3)) == (0.189, 0.202)

    def pooled(k, m, nk=28, nm=92):
        z = {"unclear": 0, "match": 0, "missing": 0}
        return {"mutants": {"n": nk, "mismatch": k, **z}, "originals": {"n": nm, "mismatch": m, **z}}
    b = S.bar(pooled(20, 10))
    assert b["catch"]["pass"] and b["false_alarm"]["pass"]
    assert S.bar_lines(b) == ["catch 20/28 (Wilson LB 0.529) PASS", "false alarm 10/92 (Wilson UB 0.189) PASS"]
    b = S.bar(pooled(19, 11))
    assert not b["catch"]["pass"] and not b["false_alarm"]["pass"]
    assert S.bar_lines(b) == ["catch 19/28 (Wilson LB 0.493) FAIL", "false alarm 11/92 (Wilson UB 0.202) FAIL"]
    # a bundle left out (section 8): the same Wilson conditions on the remaining n
    b = S.bar(pooled(15, 8, nk=21, nm=75))
    assert b["catch"]["threshold"] == S.catch_threshold(21)
    assert b["catch"]["pass"] == (S.wilson(15, 21)[1] >= 0.5)
    assert b["false_alarm"]["pass"] == (S.wilson(8, 75)[2] <= 0.2)


def test_located_both_either_and_disagreements(tmp_path):
    S = _score_module()
    a = tmp_path / "A.json"
    b = tmp_path / "B.json"
    a.write_text(json.dumps([
        {"bundle": "b1", "tag": "u1", "located": "yes", "reason": "points at the changed atom"},
        {"bundle": "b1", "tag": "u2", "located": "yes", "reason": "names the swapped index"},
        {"bundle": "b2", "tag": "u3", "located": "no", "reason": "complains about notation"}]))
    b.write_text(json.dumps([
        {"bundle": "b1", "tag": "u1", "located": "yes", "reason": "same"},
        {"bundle": "b1", "tag": "u2", "located": "no", "reason": "issue is elsewhere"},
        {"bundle": "b2", "tag": "u3", "located": "yes", "reason": "mentions the bound"}]))
    r = S.located(S.load_located(a), S.load_located(b))
    assert (r["catches"], r["both"], r["either"]) == (3, 1, 3)
    assert r["disagreements"] == [{"bundle": "b1", "tag": "u2", "A": "yes", "B": "no"},
                                  {"bundle": "b2", "tag": "u3", "A": "no", "B": "yes"}]
    assert r["not_read"] == [] and r["not_a_catch"] == []

    # through the CLI with the made-up key: the only catch of REVIEWS is (b1, u1)
    key = tmp_path / "key.json"
    key.write_text(json.dumps(KEY))
    out = tmp_path / "s.json"
    rc = S.main(["--key", str(key), "--reviews", str(_write(tmp_path / "r", REVIEWS)),
                 "--located", str(a), str(b), "--json", str(out)])
    assert rc == 0
    loc = json.loads(out.read_text())["located"]
    assert (loc["catches"], loc["both"], loc["either"], loc["disagreements"]) == (1, 1, 1, [])
    assert {(x["bundle"], x["tag"]) for x in loc["not_a_catch"]} == {("b1", "u2"), ("b2", "u3")}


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
    assert "catch 1/2 (Wilson LB" in text and "false alarm 1/6 (Wilson UB" in text
    assert json.loads(out.read_text())["pooled"]["mutants"]["n"] == 2


# ---------------------------------------------------------------- (d) stage_run.py on a synthetic held tree

REL = "research/next-paper/g1enc-referee"


def _stage_module():
    spec = importlib.util.spec_from_file_location("g1enc_stage_run", HERE / "stage_run.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _synthetic(tmp_path: Path, plant: dict[str, bytes] | None = None, prompt: bytes = b"Review each statement.\n"):
    """A tiny made-up held tree (two bundles) and a PREREG.md whose section 9 matches it. `plant` overwrites files
    under v2/ BEFORE the hashes are taken (so verification passes and the scan must catch them)."""
    v2 = tmp_path / "held" / REL / "v2"
    files = {"MANIFEST.json": b'{"n": 1}\n', "prompt.md": prompt,
             "common/notes.md": b"shared notes\n", "common/lib/L.lean": b"def foo : Nat := 1\n"}
    for b, body in (("b0", b"theorem u2 : foo = 1\n"), ("b1", b"theorem u2 : foo = 2\n")):
        files[f"bundles/{b}/statements/u1.lean"] = b"theorem u1 : foo = foo\n"
        files[f"bundles/{b}/statements/u2.lean"] = body
        files[f"bundles/{b}/files.txt"] = f"{REL}/v2/bundles/{b}/statements/u1.lean\n".encode()
    files.update(plant or {})
    for rel, data in files.items():
        (v2 / rel).parent.mkdir(parents=True, exist_ok=True)
        (v2 / rel).write_bytes(data)
    (tmp_path / "prompt-v2.md").write_bytes(prompt)
    prereg = tmp_path / "PREREG.md"
    prereg.write_text(
        "## 9. Fixed inputs and held material\n\n"
        f"- Referee brief: `prompt-v2.md` on main, byte-identical to the held `v2/prompt.md`, sha256\n"
        f"  `{_sha(prompt)}`\n\n| held path | sha256 |\n|---|---|\n"
        f"| `v2/MANIFEST.json` | `{_sha(files['MANIFEST.json'])}` |\n"
        f"| `v2/` (synthetic, listing hash) | `{_dir_listing_sha(v2.parent, 'v2/')}` |\n")
    return v2, ["--held", str(tmp_path / "held"), "--prereg", str(prereg), "--prompt", str(tmp_path / "prompt-v2.md")]


def test_bundle_id_regex():
    S = _stage_module()
    for s in (b"b0", b"see bundles/b3/statements", b"(b4)", b"x_b2", b"b1.lean"):
        assert S.BUNDLE_ID.search(s), s
    for s in (b"b10", b"ab0", b"b0x", b"b5", b"B0", b"bundles/x/"):
        assert not S.BUNDLE_ID.search(s), s


def test_stage_writes_the_neutral_layout(tmp_path, capsys):
    S = _stage_module()
    v2, args = _synthetic(tmp_path)
    out = tmp_path / "stage" / "run1"
    assert S.main(args + ["--bundle", "b1", "--out", str(out)]) == 0
    assert S.files_under(out) == ["bundles/x/statements/u1.lean", "bundles/x/statements/u2.lean",
                                  "common/lib/L.lean", "common/notes.md"]
    assert (out / "bundles/x/statements/u2.lean").read_bytes() == (v2 / "bundles/b1/statements/u2.lean").read_bytes()
    text = capsys.readouterr().out
    files = f"--file {out}/common --file {out}/bundles"
    assert ("office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title "
            f"'G1-enc statement review' --output review.json --task-file {tmp_path}/prompt-v2.md {files}") in text
    assert "office spawn --clean --title 'G1-enc statement review' --output review.json" in text
    assert "--save-as" not in text
    # the same listing for every bundle
    assert S.main(args + ["--check-all"]) == 0
    assert "listings identical across 2 bundles: sorted True, walk order True" in capsys.readouterr().out
    # a non-empty --out, and a --out inside the repository, are refused
    assert S.main(args + ["--bundle", "b0", "--out", str(out)]) == 1
    assert S.main(args + ["--bundle", "b0", "--out", str(ROOT / "tmp-stage")]) == 1
    assert not (ROOT / "tmp-stage").exists()


def test_stage_refuses_on_hash_mismatch(tmp_path, capsys):
    S = _stage_module()
    v2, args = _synthetic(tmp_path)
    (v2 / "bundles/b1/statements/u1.lean").write_bytes(b"theorem u1 : foo = 3\n")    # after PREREG was written
    out = tmp_path / "stage" / "run1"
    assert S.main(args + ["--bundle", "b1", "--out", str(out)]) == 1
    text = capsys.readouterr().out
    assert "REFUSED" in text and "v2/ listing hash" in text
    assert not out.exists()
    assert S.main(args + ["--check-all"]) == 1


def test_stage_refuses_on_a_planted_bundle_id(tmp_path, capsys):
    S = _stage_module()
    _, args = _synthetic(tmp_path, plant={"bundles/b1/statements/u2.lean": b"theorem u2 (b2 : Nat) : foo = 2\n"})
    out = tmp_path / "stage" / "run1"
    assert S.main(args + ["--bundle", "b1", "--out", str(out)]) == 1
    text = capsys.readouterr().out
    assert "bundles/x/statements/u2.lean:1: bundle id 'b2'" in text
    assert not out.exists()
    assert S.main(args + ["--bundle", "b0", "--out", str(out)]) == 0      # b0 has no planted token
    capsys.readouterr()
    assert S.main(args + ["--check-all"]) == 1
    # the brief is scanned too
    _, args = _synthetic(tmp_path / "p", prompt=b"Read bundles/b0/ first.\n")
    assert S.main(args + ["--bundle", "b1", "--out", str(tmp_path / "stage" / "run2")]) == 1
    assert "brief prompt-v2.md:1: bundle id 'b0'" in capsys.readouterr().out
