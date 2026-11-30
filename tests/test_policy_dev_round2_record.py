"""The round-2 record of the reading-policy measurement (prereg section 9), pinned.

`benchmark/policy_dev/round2.json` and `round2_report.md` were written by the frozen scorer in one run and are
byte-identical for ever, like the round-1 record. These tests hold their hashes, check what the record says about
its own inputs, and check that the scorer that scored round 2 still writes the same two files from the committed
readings.

The scorer AS IT WAS. Round 2 is scored, and the files of the working tree may change after it (the four scorer
files among them; `benchmark/reading_layer_b.py` holds a hash of `physverify/claimkinds.py`). The record is a
statement about the files of the scored commit, so the two tests that ask "which scorer wrote the record" and
"does that scorer still write it" use the repository exported at that commit (the `scored_tree` fixture of
conftest.py: `git archive` into a temporary directory). They read nothing of the working tree except the record
and its committed inputs, which they compare byte for byte. In a clone without the history they skip and say why.
The re-run writes into a temporary directory: the suite never runs the scorer into benchmark/policy_dev.

The post hoc breakdown (`posthoc_round2.py`, written after the score) is tied to the record, so that
`ROUND2_NOTES.md` cannot drift from it.
"""

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"
D = BENCH / "policy_dev"

# The round-2 record, as score_round2.py wrote it on 2026-11-29. Byte-identical for ever.
ROUND2_RECORD = {
    "round2.json": "f5411d63f6ab1d3837dc64d0b776a9274f7b6068f64018c6a70421b552657ebf",
    "round2_report.md": "28dd29e8b52b6cb572ec5a53198932b21ca6afbf1a4be6f0fdce9bb095e7f684",
}
# The four hashes of prereg 9.8 and the policy hash of prereg section 8, written out here on purpose.
SCORER_SHA256 = {
    "benchmark/policy_dev/compare.py": "6821212eba9b254b6e681dbc6406fbb10d0fdc31958983a7251475a4187cbecd",
    "benchmark/reading_schema.py": "6756b159c59e0a780f0fc76906ce4df6db7a08e98f3aacc7085ff40072aaabd5",
    "benchmark/reading_layer_b.py": "40e820aacd3a2fa31a46fbd4a1f942ec6c8164b789ff4b8d6053aa90b1a24077",
    "benchmark/policy_dev/score_round2.py": "38db7a716d0186b2ef2ef19178c3ca56d96f942ed13bedaa389215187c7804ef",
}
POLICY_SHA256 = "6af94bdf36be403655a7595e5666270320714cd9b3ad1ed238311dd5b0b7a2c0"
# The command of prereg 9.8, as it was run: these four paths, relative to the repository root.
ARGS = ["benchmark/policy_dev/readings_b1.json", "benchmark/policy_dev/readings_b2.json",
        "benchmark/policy_dev/lengths_b1.json", "benchmark/policy_dev/lengths_b2.json"]


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


posthoc = _load("policy_dev_posthoc_round2", D / "posthoc_round2.py")
RECORD = json.loads((D / "round2.json").read_text())
ROWS = posthoc.analyse(ROOT / ARGS[0], ROOT / ARGS[1])


# ------------------------------------------------------------------ the record

def test_round2_record_is_byte_identical():
    for name, digest in ROUND2_RECORD.items():
        assert sha(D / name) == digest, name


def test_record_is_not_a_demonstration():
    assert RECORD["demonstration"] is False
    assert "DEMONSTRATION" not in (D / "round2_report.md").read_text()


def _scorer_as_scored(scored_tree):
    """score_round2.py of the scored commit, loaded from the export (it loads compare.py, reading_schema.py and
    reading_layer_b.py from the same export, by paths relative to itself)."""
    return _load("policy_dev_score_round2_as_scored", scored_tree / "benchmark" / "policy_dev" / "score_round2.py")


def test_record_names_the_frozen_scorer_and_the_pinned_policy(scored_tree):
    """The four hashes in the record are those of the four scorer files AT THE SCORED COMMIT, and the prereg
    records the same four, then and now. The files of the working tree are not hashed: they may change after the
    score, the record of what scored round 2 may not."""
    sc = _scorer_as_scored(scored_tree)
    assert tuple(SCORER_SHA256) == sc.FROZEN
    assert RECORD["scorer_sha256"] == SCORER_SHA256
    assert SCORER_SHA256 == {rel: sha(scored_tree / rel) for rel in SCORER_SHA256}
    assert SCORER_SHA256 == sc.scorer_hashes() == sc.check_frozen()         # the scorer's own check, in the export
    # the prereg as it was at the scored commit, and the prereg of the working tree: the same four hashes
    assert SCORER_SHA256 == sc.recorded_scorer_hashes() == sc.recorded_scorer_hashes(BENCH / "READING_POLICY_PREREG.md")
    # the policy is frozen (prereg 9.7): here the working tree is compared too
    assert RECORD["policy_sha256"] == POLICY_SHA256 == sc.cmp.pinned_policy_hash()
    assert POLICY_SHA256 == sha(scored_tree / "benchmark" / "READING_POLICY.md") == sha(BENCH / "READING_POLICY.md")


def test_record_names_the_committed_readings():
    assert RECORD["readings"] == [{"reader": "b1", "sha256": sha(D / "readings_b1.json")},
                                  {"reader": "b2", "sha256": sha(D / "readings_b2.json")}]
    for label in ("b1", "b2"):
        readings = json.loads((D / f"readings_{label}.json").read_text())
        assert readings["reader"] == label and readings["policy_sha256"] == POLICY_SHA256
    assert RECORD["items_file_sha256"] == sha(D / "stripped_all.jsonl")


def test_the_frozen_scorer_reproduces_the_record(scored_tree, tmp_path):
    """A re-run for checking: the command of prereg 9.8, run in the export of the scored commit, in a process of
    its own (`-I`: no environment variable and no directory of the working tree is on its import path), writing
    into a temporary directory. The one scoring run is the committed record.

    The inputs of the run are the export's. They are the committed ones: compared byte for byte below."""
    for rel in ARGS + ["benchmark/policy_dev/stripped_all.jsonl", "benchmark/policy_dev/agreement.json"]:
        assert (scored_tree / rel).read_bytes() == (ROOT / rel).read_bytes(), rel
    for name in ROUND2_RECORD:
        assert not (scored_tree / "benchmark" / "policy_dev" / name).exists(), name     # the record came after
    before = {name: sha(D / name) for name in ROUND2_RECORD}
    # cwd is the export: the record holds the lengths paths as they were typed
    run = subprocess.run([sys.executable, "-I", "benchmark/policy_dev/score_round2.py", *ARGS, "--out", str(tmp_path)],
                         cwd=scored_tree, capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr
    first = run.stdout.splitlines()[0]
    for name in ROUND2_RECORD:
        assert (tmp_path / name).read_bytes() == (D / name).read_bytes(), name
        assert sha(D / name) == before[name] == ROUND2_RECORD[name]
    assert first == _scorer_as_scored(scored_tree).result_line(RECORD)
    assert first in (D / "round2_report.md").read_text()


# ------------------------------------------------------------------ numbers quoted in ROUND2_NOTES.md

def _frac(c):
    return f"{c['n_agree']}/{c['n']} ({100 * c['n_agree'] / c['n']:.1f}%)"


def test_numbers_quoted_in_the_round2_notes():
    notes = " ".join((D / "ROUND2_NOTES.md").read_text().split())
    assert "AFTER the score was seen" in notes and "automated language-model session that had seen the score" in notes
    assert RECORD["result"] == "passed" and "PASSED" in notes
    for digest in list(ROUND2_RECORD.values()) + [r["sha256"] for r in RECORD["readings"]]:
        assert digest in notes
    for key, n in (("bar", 208), ("S_minus_18_only", 214), ("round1_bar_in_S", 212)):
        s = RECORD["subsets"][key]
        assert s["n"] == n
        assert _frac(s["full"]["full_form"]) in notes and _frac(s["closed"]["full_form"]) in notes
        for field in ("property", "class_family"):
            assert f"{s['full']['kappa'][field]['kappa']:.3f}" in notes
        e = s["secondary"]
        assert (f"| {e['n']} | {e['n_agree']} ({100 * e['rate']:.1f}%) | {e['agree_kind']} | {e['agree_miss']} | "
                f"{e['disagree']} |") in notes
    bar = RECORD["subsets"]["bar"]
    assert bar["full"]["full_form"] == {"n_agree": 167, "n": 208, "rate": 167 / 208}
    # the margin stated in the notes: 167 is the smallest passing count of 208
    assert 166 / 208 < RECORD["thresholds"]["full_form"] <= 167 / 208
    assert _frac(RECORD["all_items"]["full"]["full_form"]) in notes
    assert RECORD["decision"]["counts"] == [
        {"form": 229, "reason:not-checkable": 36, "reason:unresolved-reference": 6},
        {"form": 228, "reason:not-checkable": 36, "reason:unresolved-reference": 7}]
    assert _frac(RECORD["decision"]["agreement"]) in notes
    for c in RECORD["field_lengths"]:
        assert (c["n_items"], c["mismatches"], c["problems"], c["readable"]) == (271, [], [], True)
    for label, n_claims in (("b1", 305), ("b2", 308)):
        readings = json.loads((D / f"readings_{label}.json").read_text())
        assert sum(len(it.get("claims", [])) for it in readings["items"]) == n_claims


# ------------------------------------------------------------------ the post hoc breakdown

def test_posthoc_rows_match_the_record():
    scored = {r["id"]: r for r in RECORD["items"]}
    assert [r["id"] for r in ROWS] == [r["id"] for r in RECORD["items"]]
    assert posthoc.cross_check(ROWS) == []
    for r in ROWS:
        assert r["agree"] == scored[r["id"]]["agree_full"]
        assert (r["kind"] == "equal") == r["agree"] and bool(r["patterns"]) == (not r["agree"])


def test_posthoc_field_counts_match_the_record():
    """Per field: the prereg's disagreement count = items not aligned + aligned items with a pattern in it."""
    for key in posthoc.SUBSETS + ("all",):
        sub = [r for r in ROWS if r[key]]
        stats = RECORD["all_items"] if key == "all" else RECORD["subsets"][key]
        assert len(sub) == stats["n"]
        assert sum(r["agree"] for r in sub) == stats["full"]["full_form"]["n_agree"]
        unaligned = sum(r["kind"] not in ("equal", "aligned") for r in sub)
        t = posthoc.tables(sub, key)
        for field, c in stats["full"]["fields"].items():
            assert c["n"] - c["n_agree"] == unaligned + t["top_level_fields"].get(field, 0), (key, field)


def test_posthoc_counts_quoted_in_the_notes():
    t = posthoc.tables(ROWS, "bar")
    assert (t["n"], t["n_disagree"]) == (208, 41)
    assert t["kinds"] == {"aligned": 34, "different number of claims": 6, "equal": 167,
                          "form against reason code": 1}
    assert posthoc.tables(ROWS, "all")["kinds"] == {
        "aligned": 36, "different number of claims": 6, "equal": 227, "form against reason code": 1,
        "two different reason codes": 1}
    assert len(t["patterns"]) == 54
    assert [p["items"] for p in t["patterns"][:13]] == [4, 4, 4, 4, 4, 3, 3, 3, 3, 2, 2, 2, 1]
    assert {(p["field"], p["r1"], p["r2"]) for p in t["patterns"][:5]} == {
        ("direction", '"sufficient"', '"none"'), ("number of claims", "1", "2"),
        ("quantifier.cfl", '"not_applicable"', '"unstated"'), ("quantifier.scheme", '"universal"', '"single"'),
        ("scope", '"class"', '"instance"')}
    assert t["top_level_fields"] == {
        "hypotheses": 18, "quantifier": 14, "class_params": 9, "number of claims": 6, "alternative": 5,
        "class_family": 4, "direction": 4, "instance_name": 4, "scope": 4, "property": 3, "property_params": 3,
        "form or reason code": 1}
    assert {r["id"] for r in ROWS if not r["agree"] and not r["bar"]} == {
        "harten_1982_highres:11", "barsukow_uzh_notes:01", "borges_costa_don_2006_wenoz:04"}


def test_posthoc_script_uses_the_round2_order_and_writes_nothing():
    src = (D / "posthoc_round2.py").read_text()
    assert "schema.item_form(" in src and "item_form_v1" not in src
    assert "score_round2" not in src.split('"""', 2)[2]
    for word in ("write_text", "write_bytes", "open("):
        assert word not in src, word
