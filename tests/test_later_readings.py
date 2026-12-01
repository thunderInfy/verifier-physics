"""The later readings (benchmark/READING_POLICY_PREREG.md, section 11): the views, the briefs, the hashes.

No test here prints the text of an item: assertions compare counts, ids, key names and hashes, and their failure
messages carry an id or a path at most.
"""

import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"
PREREG = BENCH / "READING_POLICY_PREREG.md"
LATER = BENCH / "later_readings"
ALLOWED = ("id", "sentence", "scheme", "hypotheses", "location")
HYPOTHESIS_KEYS = ("hypothesis", "location")
# every key of an item file that a reader must not see, under any spelling the item files use
FORBIDDEN = {"source_id", "quantifier", "quantifier_kind", "quantified_over", "expected_alone",
             "expected_with_hypotheses", "justification", "counterexample_degenerate", "property", "standing",
             "text", "original", "refutation", "expected", "text_note"}
SETS = {
    "v3": {"dir": BENCH / "outside_v3", "view": LATER / "view_v3.jsonl", "n": 69},
    "v4": {"dir": BENCH / "outside_v4", "view": LATER / "view_v4.jsonl", "n": 84},
}
LINE = re.compile(r"^- (reader|ours) `([^`]+)` `([0-9a-f]{64})`$")
READER_FILES = {
    "v3": ["benchmark/READING_POLICY.md", "benchmark/reading_schema.py", "benchmark/later_readings/view_v3.jsonl",
           "benchmark/later_readings/reader_brief_v3.md"],
    "v4": ["benchmark/READING_POLICY.md", "benchmark/reading_schema.py", "benchmark/later_readings/view_v4.jsonl",
           "benchmark/later_readings/reader_brief_v4.md"],
}


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _jsonl(path: Path) -> list:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _keys(value) -> set:
    """Every key of every object inside a JSON value."""
    if isinstance(value, dict):
        return set(value) | {k for v in value.values() for k in _keys(v)}
    if isinstance(value, list):
        return {k for v in value for k in _keys(v)}
    return set()


FOLLOW_UP_HASH = re.compile(r"`([^`\s]+)` \(sha256 `([0-9a-f]{64})`\)")


def _recorded() -> list:
    """The list of (c), each hash superseded by the last "`path` (sha256 `...`)" of the follow-up lines that names
    its file: the rule of the runner (benchmark/run_later.py, `recorded_hashes`). The list itself is never edited."""
    text = PREREG.read_text()
    block = text.split("<!-- later-readings-hashes:begin -->", 1)[1]
    block = block.split("<!-- later-readings-hashes:end -->", 1)[0]
    lines = [ln for ln in block.splitlines() if ln.strip()]
    matches = [LINE.match(ln) for ln in lines]
    assert lines and all(matches), "every line of the list is '- reader|ours `path` `sha256`'"
    followup = text.split("<!-- later-readings-followup:begin -->", 1)[1].split("<!-- later-readings-followup:end -->", 1)[0]
    later = dict(FOLLOW_UP_HASH.findall(" ".join(followup.split())))
    return [(who, path, later.get(path, sha)) for who, path, sha in (m.groups() for m in matches)]


def test_the_list_of_c_is_read_as_the_runner_reads_it():
    """Same hashes as `run_later.recorded_hashes` for every file of the list, and a follow-up line supersedes no
    file a reader is given (those are frozen outright)."""
    spec = importlib.util.spec_from_file_location("run_later_hashes", BENCH / "run_later.py")
    R = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = R
    spec.loader.exec_module(R)
    rec = R.recorded_hashes(ROOT, {"hashes_in": str(PREREG.relative_to(ROOT))})
    ours = _recorded()
    assert all(rec[path] == sha for _, path, sha in ours)
    text = PREREG.read_text()
    block = text.split("<!-- later-readings-hashes:begin -->", 1)[1].split("<!-- later-readings-hashes:end -->", 1)[0]
    original = {m.group(2): m.group(3) for m in map(LINE.match, block.splitlines()) if m}
    assert all(sha == original[path] for who, path, sha in ours if who == "reader")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.mark.parametrize("name", sorted(SETS))
def test_view_has_the_items_ids_in_order_and_only_the_allowed_fields(name):
    s = SETS[name]
    view, items = _jsonl(s["view"]), _jsonl(s["dir"] / "items.jsonl")
    assert len(view) == len(items) == s["n"]
    assert [r["id"] for r in view] == [o["id"] for o in items]
    for row, item in zip(view, items):
        assert tuple(row) == ALLOWED, row["id"]
        assert isinstance(row["hypotheses"], list), row["id"]
        assert len(row["hypotheses"]) == len(item["hypotheses"]), row["id"]
        assert all(isinstance(h, dict) and tuple(h) == HYPOTHESIS_KEYS for h in row["hypotheses"]), row["id"]
        # the text of no field is changed (compared, never printed)
        same = (all(row[f] == item[f] for f in ("id", "sentence", "scheme", "location"))
                and all(h["hypothesis"] == g["text"] and h["location"] == g["location"]
                        for h, g in zip(row["hypotheses"], item["hypotheses"])))
        assert same, row["id"]


@pytest.mark.parametrize("name", sorted(SETS))
def test_view_carries_no_forbidden_key_anywhere(name):
    for row in _jsonl(SETS[name]["view"]):
        found = _keys(row) & FORBIDDEN
        assert not found, (row["id"], sorted(found))
        assert _keys(row) == set(ALLOWED) | (set(HYPOTHESIS_KEYS) if row["hypotheses"] else set()), row["id"]


@pytest.mark.parametrize("name", sorted(SETS))
def test_every_dropped_key_of_the_item_file_is_in_the_forbidden_list(name):
    # a key added to an item file later cannot slip into a view unnoticed
    for item in _jsonl(SETS[name]["dir"] / "items.jsonl"):
        assert _keys(item) - set(ALLOWED) <= FORBIDDEN, item["id"]


def test_views_are_what_the_script_writes_and_the_script_is_idempotent(tmp_path, capsys):
    mod = _load(LATER / "strip_views.py")
    assert mod.ALLOWED == ALLOWED and mod.HYPOTHESIS_KEYS == HYPOTHESIS_KEYS
    assert {n: p.resolve() for n, p in mod.SETS.items()} == {n: (s["dir"] / "items.jsonl").resolve()
                                                             for n, s in SETS.items()}
    # hashes are compared, not bytes: a failure must not print the text of an item
    want = {n: _sha(s["view"]) for n, s in SETS.items()}
    items = {n: _sha(s["dir"] / "items.jsonl") for n, s in SETS.items()}
    for _ in range(2):
        mod.main(out_dir=tmp_path)
        assert {n: _sha(tmp_path / f"view_{n}.jsonl") for n in SETS} == want
        printed = capsys.readouterr().out.splitlines()
        assert printed == [f"{n}: items: {SETS[n]['n']}; hypothesis entries: "
                           f"{sum(len(x['hypotheses']) for x in _jsonl(SETS[n]['view']))}" for n in ("v3", "v4")]
    assert {n: _sha(s["dir"] / "items.jsonl") for n, s in SETS.items()} == items


def test_nothing_is_added_to_the_directory_of_v4():
    names = sorted(p.name for p in (BENCH / "outside_v4").iterdir() if p.name != "__pycache__")
    assert names == ["ERRATA.md", "FROZEN.md", "README.md", "SOURCES.md", "items.jsonl", "known_false.jsonl",
                     "skipped.jsonl"]


def test_the_views_have_the_shape_of_the_view_the_policy_was_measured_with():
    for row in _jsonl(BENCH / "policy_dev" / "stripped_all.jsonl"):
        assert tuple(row) == ALLOWED
        assert all(tuple(h) == HYPOTHESIS_KEYS for h in row["hypotheses"])
    # the view of the first reading of v3 is not the view of the re-read: it carries one field more
    first = _jsonl(BENCH / "outside_v3" / "stripped.jsonl")
    assert all(set(r) == set(ALLOWED) | {"quantifier_kind"} for r in first)
    assert all(set(h) == {"text", "location", "standing"} for r in first for h in r["hypotheses"])


def test_the_hashes_printed_in_section_11_are_those_of_the_committed_files():
    recorded = _recorded()
    assert len({path for _, path, _ in recorded}) == len(recorded)
    for _, path, sha in recorded:
        assert (ROOT / path).is_file(), path
        assert _sha(ROOT / path) == sha, (
            f"{path} changed: by section 11 (i) it is frozen until v4 is scored; a change needs a dated amendment")
    given = {path for who, path, _ in recorded if who == "reader"}
    assert given == set(READER_FILES["v3"]) | set(READER_FILES["v4"])
    ours = {path for who, path, _ in recorded if who == "ours"}
    assert {"benchmark/outside_v3/items.jsonl", "benchmark/outside_v4/items.jsonl",
            "benchmark/later_readings/strip_views.py", "benchmark/later_readings/accept.py", "benchmark/reading_layer_b.py",
            "physverify/claimkinds.py"} <= ours


def test_section_11_names_the_frozen_policy_and_the_acceptance_script_holds_the_same_hash():
    policy = _sha(BENCH / "READING_POLICY.md")
    section = PREREG.read_text().split("\n## 11. Amendment of 2026-11-30", 1)[1]
    assert f"`{policy}`" in section
    assert _load(LATER / "accept.py").POLICY_SHA256 == policy
    for phrase in ("is VOID", "Nobody edits a reading after delivery", "before any reader of either later reading",
                   "The brief of round 2 is not in this repository", "later-readings-followup:begin"):
        assert phrase in section, phrase


def test_the_two_briefs_differ_only_in_the_path_of_the_view():
    a = (LATER / "reader_brief_v3.md").read_text()
    b = (LATER / "reader_brief_v4.md").read_text()
    assert a.count("benchmark/later_readings/view_v3.jsonl") == 2
    assert a.replace("benchmark/later_readings/view_v3.jsonl", "benchmark/later_readings/view_v4.jsonl") == b
    assert "v3" not in b and "v4" not in a


@pytest.mark.parametrize("name", sorted(SETS))
def test_brief_names_no_item_no_source_and_nothing_a_reader_is_not_given(name):
    brief = (LATER / f"reader_brief_{name}.md").read_text()
    low = brief.lower()
    ids = [r["id"] for n in SETS for r in _jsonl(SETS[n]["view"])]
    assert not [i for i in ids if i in brief]
    assert not [s for s in {i.rsplit(":", 1)[0] for i in ids} if s in brief]
    for word in ("git", "repository", "prereg", "layer_b", "claimkinds", "expected", "justification", "verdict",
                 "round", "earlier", "agreement", "http", "result"):
        assert word not in low, word
    for path in READER_FILES[name][:3]:
        assert f"`{path}`" in brief, path
    assert "Do not use the network in any way" in brief
    assert "Do not try to read, list or search anything outside your working folder." in brief


def _bare_folder(name: str, tmp_path: Path) -> Path:
    """The reader's folder as section 11 (e) describes it: copies of the three files under their paths, no git."""
    folder = tmp_path / "work"
    for rel in READER_FILES[name][:3]:
        (folder / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / rel, folder / rel)
    return folder


def _synthetic(name: str, lengths: bool = True) -> dict:
    """A well-formed readings file that reads nothing: every item gets the same reason code. Ids only."""
    accept = _load(LATER / "accept.py")
    rows = _jsonl(SETS[name]["view"])
    about = {"gaps": [], "lengths": {r["id"]: {f: accept.field_length(r[f]) for f in ALLOWED} for r in rows}}
    if not lengths:
        about.pop("lengths")
    return {"policy_sha256": accept.POLICY_SHA256, "reader": "reader", "about": about,
            "items": [{"id": r["id"], "reason": "not-checkable", "note": "synthetic entry of a test, not a reading"}
                      for r in rows]}


@pytest.mark.parametrize("name", sorted(SETS))
def test_the_command_of_the_brief_runs_in_a_bare_folder_with_the_standard_library_only(name, tmp_path):
    brief = (LATER / f"reader_brief_{name}.md").read_text()
    commands = [ln.strip() for ln in brief.splitlines() if ln.strip().startswith("python3 -I ")]
    assert commands == [f"python3 -I benchmark/reading_schema.py readings.json --items benchmark/later_readings/view_{name}.jsonl"]
    folder = _bare_folder(name, tmp_path)
    assert sorted(str(p.relative_to(folder)) for p in folder.rglob("*") if p.is_file()) == sorted(READER_FILES[name][:3])
    (folder / "readings.json").write_text(json.dumps(_synthetic(name)))
    argv = [sys.executable, "-I", "-S"] + commands[0].split()[2:]
    r = subprocess.run(argv, cwd=folder, capture_output=True, text=True, env={})
    assert r.returncode == 0 and r.stdout.strip() == "0 error(s)", r.stdout[-300:]
    # one item short: the validator refuses, so the check is not vacuous
    short = _synthetic(name)
    short["items"].pop()
    (folder / "readings.json").write_text(json.dumps(short))
    r = subprocess.run(argv, cwd=folder, capture_output=True, text=True, env={})
    assert r.returncode == 1 and r.stdout.strip().endswith("1 error(s)")


def test_accept_takes_a_well_formed_file_and_voids_the_others(tmp_path):
    accept = _load(LATER / "accept.py")
    view = SETS["v4"]["view"]
    path = tmp_path / "readings.json"

    def run(obj):
        path.write_text(json.dumps(obj))
        return accept.check(path, view)

    good = run(_synthetic("v4"))
    assert good["accepted"] and good["n_items"] == 84 and not good["validator_errors"]
    assert good["length_mismatches"] == [] and good["gaps"] == 0

    wrong_policy = _synthetic("v4")
    wrong_policy["policy_sha256"] = "0" * 64
    assert not run(wrong_policy)["accepted"]

    reordered = _synthetic("v4")
    reordered["items"].reverse()
    out = run(reordered)
    assert not out["accepted"] and out["validator_errors"]

    bad_item = _synthetic("v4")
    bad_item["items"][0] = {"id": bad_item["items"][0]["id"], "reason": "no-such-code", "note": "x"}
    assert not run(bad_item)["accepted"]

    # lengths and gaps are reported and do not void a file
    no_lengths = run(_synthetic("v4", lengths=False))
    assert no_lengths["accepted"] and no_lengths["length_mismatches"] == [("*", "*")]
    off = _synthetic("v4")
    first = off["items"][0]["id"]
    off["about"]["lengths"][first]["scheme"] += 1
    off["about"]["gaps"] = "not a list"
    out = run(off)
    assert out["accepted"] and out["length_mismatches"] == [(first, "scheme")] and out["gaps"] is None

    path.write_text("{not json")
    assert not accept.check(path, view)["accepted"]

    r = subprocess.run([sys.executable, "-I", str(LATER / "accept.py"), str(path), str(view)],
                       capture_output=True, text=True)
    assert r.returncode == 1 and r.stdout.startswith("RESULT: VOID (84 items in the view)")
