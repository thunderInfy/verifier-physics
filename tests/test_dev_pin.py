"""The development pin of the rerun of sets 3 and 4 (benchmark/later_readings/DEV_PIN.md; section 11 of
benchmark/READING_POLICY_PREREG.md, the line of 2026-12-02 on the rerun).

The dev set reads DEV_PIN.md and the layer-B files recomputed at it (`layer_b_dev_<set>_<r>.json`), writes only
`_dev_` files, and refuses the layer-B files, bundles and outputs of the records of sets 3 and 4. Counts only: no
item id, claim text or source is read out or printed here.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
from pathlib import Path

import pytest

from conftest import show_on_history

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"
LATER = "benchmark/later_readings"
DEV = BENCH / "later_readings" / "DEV_PIN.md"
OLD = {"v3": BENCH / "later_readings" / "REREAD_PIN.md", "v4": BENCH / "later_readings" / "V4_PIN.md"}
CHECKER = "2649aa8c0077e721274cbd07eb64d68a19335147"
READERS = ("r1", "r2")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = _load("run_later_for_the_dev_pin", BENCH / "run_later.py")


def sha(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def have(commit: str) -> bool:
    return subprocess.run(["git", "cat-file", "-e", commit + "^{commit}"], cwd=ROOT, capture_output=True).returncode == 0


def block() -> dict:
    return json.loads(re.search(r"^```json\n(.*?)^```", DEV.read_text(), re.M | re.S)[1])


def counts(rel: str) -> tuple[int, int, int, int]:
    """claims, claims given a kind, of which by row B35, by row B36."""
    n = k = b35 = b36 = 0
    for item in json.loads((ROOT / rel).read_text())["items"]:
        for c in item.get("claims", []):
            n += 1
            e = c["layer_b"]
            if "rule" in e:
                k, b35, b36 = k + 1, b35 + (e["rule"] == "B35"), b36 + (e["rule"] == "B36")
    return n, k, b35, b36


@pytest.mark.parametrize("part", ["v3", "v4"])
def test_the_dev_set_reads_the_dev_pin_and_the_dev_layer_b_files(part):
    pin, old = L.load_pin(DEV, part), L.load_pin(OLD[part])
    assert pin["dev"] is True and pin["set"] == f"dev_{part}" and pin["checker_commit"] == CHECKER
    assert pin["lean_store"] == "papers/scheme-claims/lean_measured_key_ef0b8276dd4a.json"
    assert pin["lean_store_key"] == "ef0b8276dd4a" and pin.get("after_record") is None
    assert pin["layer_b"] == {r: f"{LATER}/layer_b_dev_{part}_{r}.json" for r in READERS}
    assert pin["specs"] == {r: f"{LATER}/specs_dev_{part}_{r}.json" for r in READERS}
    assert pin["specs_repaired"] == {r: f"{LATER}/specs_dev_{part}_{r}_repaired.json" for r in READERS}
    assert pin["validation"] == {r: f"{LATER}/specs_dev_{part}_{r}_validation.json" for r in READERS}
    assert pin["verdicts"] == {r: f"{LATER}/verdicts_dev_{part}_{r}.json" for r in READERS}
    assert pin["results"] == f"{LATER}/RESULTS_dev_{part}.md"
    # the same readings, view, items and reader files as the set's own pin: layer A is re-used as it is
    for k in ("readers", "view", "items", "known_false", "policy", "reader_files", "reader_brief", "accept", "void"):
        assert pin[k] == old[k], k
    # nothing the rerun writes or gives a writer is a file of the record
    ours = {p for k in L.DEV_OUTPUTS for p in pin[k].values()} | {pin["results"]}
    theirs = {p for k in ("specs", "specs_repaired", "validation", "verdicts") for p in old[k].values()} | {old["results"]}
    theirs |= {f"{LATER}/layer_b_{part}_{r}.json" for r in READERS}
    assert not ours & theirs
    # whatever of the rerun's outputs is in the tree (none before the writers, then bundles, validation, verdict
    # files, page) is at a `_dev_` path of this pin and nowhere else; no file of the record is touched by it
    for p in ours:
        assert "_dev_" in Path(p).name, p
    for p in theirs:
        assert "_dev_" not in Path(p).name, p
    # the layer-B files are the readings with the table in force; the old ones are not
    rel_pin = str(DEV.relative_to(ROOT))
    assert L.at_head(ROOT, rel_pin), "DEV_PIN.md is committed on main"
    pin_commit = L.touching(ROOT, rel_pin)[0]
    for r in READERS:
        assert L.dev_reader_errors(ROOT, pin, r, L.added(ROOT, pin["readers"][r]), pin_commit) == []
    if have(CHECKER):
        got = L.checks(ROOT, DEV, pin, "check")                   # every check that needs no checker passes
        assert set(got["readings"]) == set(READERS)
        # the bundles checked are exactly the dev bundles in the tree (none before the writers), each written for
        # the dev readings of its own reader; no bundle of the record of the set is read
        assert set(got["bundles"]) == {r for r in READERS if (ROOT / pin["specs"][r]).exists()}
        for r, b in got["bundles"].items():
            assert b["readings_sha256"] == sha(pin["readers"][r])


@pytest.mark.parametrize("part", ["v3", "v4"])
def test_the_dev_set_refuses_the_old_layer_b_files_and_outputs(part):
    whole = block()
    old_lb = {r: f"{LATER}/layer_b_{part}_{r}.json" for r in READERS}
    # by name: a dev pin that names an old layer-B file, bundle, verdict file or page
    for key, value in (("layer_b", old_lb), ("specs", L.load_pin(OLD[part])["specs"]),
                       ("verdicts", L.load_pin(OLD[part])["verdicts"]), ("results", L.load_pin(OLD[part])["results"])):
        bad = json.loads(json.dumps(whole))
        bad["sets"][part][key] = value
        with pytest.raises(L.Refusal, match="named with `_dev_`"):
            L.pick_part(DEV, bad, part)
    bad = json.loads(json.dumps(whole))
    del bad["sets"][part]["layer_b"]
    with pytest.raises(L.Refusal, match="layer_b: no file for r1"):
        L.pick_part(DEV, bad, part)
    # by content: the old layer-B file under the dev check (made with other rows; set 3's also another registry)
    pin = L.load_pin(DEV, part)
    pin_commit = L.touching(ROOT, str(DEV.relative_to(ROOT)))[0] if L.at_head(ROOT, str(DEV.relative_to(ROOT))) \
        else L.git(ROOT, "rev-parse", "HEAD")
    for r in READERS:
        errs = L.dev_reader_errors(ROOT, {**pin, "layer_b": old_lb}, r, L.added(ROOT, pin["readers"][r]), pin_commit)
        assert any("is not the readings file with the layer-B entries" in e for e in errs), r


def test_a_pin_of_several_sets_needs_the_part_and_a_pin_of_one_set_refuses_it():
    with pytest.raises(L.Refusal, match="name the set with --part"):
        L.load_pin(DEV)
    with pytest.raises(L.Refusal, match="name the set with --part"):
        L.load_pin(DEV, "v5")
    with pytest.raises(L.Refusal, match="--part is for a pin file of several sets"):
        L.load_pin(OLD["v4"], "v4")
    assert L.load_pin(OLD["v4"])["set"] == "v4"


def test_the_hashes_of_the_pin_are_those_of_the_files():
    """The files the writers and the scorer are held to. All but the scorer are those of the checker commit; the
    scorer is the one that supports this set (main, after the checker commit, as committed with the pin file), as
    the pin says. Each is read at its commit, not from the tree: the line of 2026-12-02 on the files of the
    amendments (a)-(d) moved the registry, the table and the runner on main after the rerun. Section 11 records
    every one of these hashes in the line that names the pin's files (a later line may record a newer file)."""
    recorded = block()["sha256"]
    assert set(recorded) == {"physverify/claimkinds.py", "docs/claim-kinds.md", "docs/spec-format.md",
                             "benchmark/reading_layer_b.py", f"{LATER}/spec_writer_brief.md", f"{LATER}/spec_keys.json",
                             "benchmark/run_later.py"}
    rel_pin = str(DEV.relative_to(ROOT))
    pin_commit = L.touching(ROOT, rel_pin)[0] if L.at_head(ROOT, rel_pin) else None
    for rel, h in recorded.items():
        at = pin_commit if rel == "benchmark/run_later.py" else (CHECKER if have(CHECKER) else None)
        if at is None:
            assert sha(rel) == h, rel
            continue
        assert hashlib.sha256(show_on_history(at, rel)).hexdigest() == h, rel
    prereg = " ".join((BENCH / "READING_POLICY_PREREG.md").read_text().split())
    assert all(f"`{rel}` (sha256 `{h}`)" in prereg or f"`{h}`" in prereg for rel, h in recorded.items()), \
        "section 11 records the same hashes"
    # the files that did not move since the pin are still the tree's (docs/claim-kinds.md moved with the line of
    # 2026-12-11 on the meaning theorem of orbit_excluded, docs/spec-format.md with the line of 2026-12-13 on half
    # an entropy pair and the second line of that day on three places made true of main, and with the line of
    # 2026-12-16 on the scalar Riemann scope and the form flux_equality; each is read at the checker commit above)
    for rel in (f"{LATER}/spec_writer_brief.md", f"{LATER}/spec_keys.json"):
        assert sha(rel) == recorded[rel], rel


def test_the_counts_of_the_pin_are_those_of_the_layer_b_files():
    """The table of DEV_PIN.md: per set and reader, claims, claims given a kind by the old and the dev layer B, and
    of the dev ones those of rows B35 and B36 (the old layer B has no B35 or B36)."""
    text = DEV.read_text()
    prereg = " ".join((BENCH / "READING_POLICY_PREREG.md").read_text().split())
    for part in ("v3", "v4"):
        for r in READERS:
            n, k, b35, b36 = counts(f"{LATER}/layer_b_dev_{part}_{r}.json")
            n_old, k_old, *none = counts(f"{LATER}/layer_b_{part}_{r}.json")
            assert n == n_old and none == [0, 0]
            assert f"| set {part[1]} | {r} | {n} | {k_old} | {k} | {b35} | {b36} |" in text, (part, r)
            assert f"set {part[1]} {r} {k_old} -> {k} ({b35} / {b36})" in prereg, (part, r)
            assert k > 0                        # no reader of the rerun is left without a writer
    assert f"`{LATER}/DEV_PIN.md`, sha256 `{sha(f'{LATER}/DEV_PIN.md')}`" in prereg
    for part in ("v3", "v4"):
        for r in READERS:
            assert f"`layer_b_dev_{part}_{r}.json` `{sha(f'{LATER}/layer_b_dev_{part}_{r}.json')}`" in prereg
