"""The seeded-referee base labels (PREREG.md sections 7 and 8): the base writer run's committed records
(bases/runs/SHA256SUMS), the label table bases/labels.json and its rendered files (bases/labels.py --check), and the
census on the bases (census/bases_census.py --check). No Lean: the labels are read from the committed Lean runs in
bases/lean/. PREREG.md Amendment 1: the relabel on the amended harness tree in bases/relabel-a1/ (its SHA256SUMS, its
coverage of the 76 texts, labels.py --out-dir --check, the census BASES-a1.md --check, COMPARE.md --check, and the
sha256 values the amendment cites)."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SR = ROOT / "research/next-paper/seeded-referee"
BASES = SR / "bases"
RUNS = BASES / "runs"
STAGE_MANIFEST_SHA = {"k1": "4336c5adc786e3121a3dfa4b0c402fa05eb13b3f33d8c0c5e6d8fb3f313e1905",   # bases/STAGING.md
                      "k2": "9fde33fb1ef5cb7d347240f3e804a977f6a0d50627b5bf9b12c5e03a3dd10d63",
                      "k3": "c965629ac0046f8412e81bb566824fb1319f5cd107c3baee709b617396206d77"}
BRIEF_SHA = "1dd8393205fbff8f075d63ae16dd032cd594c79f2267d4d798180f80faa619cf"


def _load(name: str, path: Path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_runs_sha256sums_lists_every_file():
    lines = (RUNS / "SHA256SUMS").read_text().splitlines()
    listed = {}
    for ln in lines:
        h, path = ln.split("  ", 1)
        listed[path] = h
    files = {p.relative_to(RUNS).as_posix() for p in RUNS.rglob("*") if p.is_file() and p.name != "SHA256SUMS"}
    assert set(listed) == files
    assert [ln.split("  ", 1)[1] for ln in lines] == sorted(listed, key=lambda s: s.encode())
    for path, h in listed.items():
        assert _sha(RUNS / path) == h, path
    for run, want in STAGE_MANIFEST_SHA.items():
        assert listed[f"{run}/stage-manifest.json"] == want


def test_lean_sha256sums():
    lean = BASES / "lean"
    listed = dict(reversed(ln.split("  ", 1)) for ln in (lean / "SHA256SUMS").read_text().splitlines())
    files = {p.relative_to(lean).as_posix() for p in lean.rglob("*") if p.is_file() and p.name != "SHA256SUMS"}
    assert set(listed) == files
    for path, h in listed.items():
        assert _sha(lean / path) == h, path


def test_run_manifests_valid():
    for run in STAGE_MANIFEST_SHA:
        m = json.loads((RUNS / run / "statements.clean.json").read_text())
        assert (m["engine"], m["codex_model"], m["effort"]) == ("codex", "gpt-6.3-astra", "high")
        assert m["brief_sha256"] == BRIEF_SHA and m["session_ok"] is True
        assert m["output_sha256"] == _sha(RUNS / run / "statements.json")
        assert m["tool_calls_naming_outside_paths"] == 0
        assert "owner" not in m and "prompt" not in m
        head = (RUNS / run / "statements.audit.txt").read_text().splitlines()[0]
        assert "0 touch a path outside /work, 0 use the network" in head
        ids = json.loads((RUNS / run / "stage-manifest.json").read_text())["ids"]
        assert set(json.loads((RUNS / run / "statements.json").read_text())) == set(ids)


@pytest.fixture(scope="module")
def labels_mod():
    return _load("seeded_base_labels", BASES / "labels.py")


def test_labels_cover_selected_units_and_arm_s_texts(labels_mod):
    lab = json.loads((BASES / "labels.json").read_text())
    rows = lab["rows"]
    selected = labels_mod.unit_lines(BASES / "units.txt")
    selected = [ln.split(" | ")[0] for ln in selected]
    assert len(selected) == 56
    new = [r for r in rows if r["run"] in ("k1", "k2", "k3")]
    assert sorted({r["unit_id"] for r in new}) == sorted(selected)
    assert len({(r["run"], r["id"]) for r in new}) == 56 and len(new) == 57
    arm_s = [r for r in rows if r["run"] in ("s1", "s2")]
    assert len({(r["run"], r["id"]) for r in arm_s}) == 20 == len(arm_s)
    assert lab["harness_tree"] == labels_mod.PINNED_TREE
    for r in rows:
        assert r["class"] == labels_mod.klass(r["label"])


def test_labels_check(labels_mod):
    # The first labelling: the committed Lean runs in bases/lean/, made by the pinned tree babfdda3 (labels.py's
    # --harness-tree default). labels.py accepts the checked-out amended tree for it because the two differ only in
    # RENDER_NEUTRAL (leanrun.py, CODED_ERRORS.md), which labels.py does not read.
    from test_seeded_harness_pin import AMENDED_TREE
    assert labels_mod.AMENDED_TREE == AMENDED_TREE
    assert labels_mod.RENDER_NEUTRAL == {"leanrun.py", "CODED_ERRORS.md"}
    outs = labels_mod.outputs(labels_mod.HERE, labels_mod.PINNED_TREE)
    assert set(outs) == {labels_mod.OUT_JSON, labels_mod.OUT_MD, labels_mod.OUT_COV}
    for p, text in outs.items():
        assert p.read_text(encoding="utf-8") == text, p.name


def test_bases_census_check():
    """In a subprocess: the census imports the frozen harness's parser modules, whose names the v4 harness shares."""
    r = subprocess.run([sys.executable, str(SR / "census" / "bases_census.py"), "--check"], cwd=ROOT,
                       capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    assert r.returncode == 0, r.stdout + r.stderr


# ---- PREREG Amendment 1: the relabel on the amended harness tree (bases/relabel-a1/) ----------------------------------

RELABEL = BASES / "relabel-a1"
RELABEL_HEAD = "5698904ad02481e3fcb619dc50c0a7ad0f0838d4"     # the harness pin of Amendment 1, HEAD of every relabel run


def test_relabel_sha256sums():
    lines = (RELABEL / "SHA256SUMS").read_text().splitlines()
    listed = dict(reversed(ln.split("  ", 1)) for ln in lines)
    files = {p.relative_to(RELABEL).as_posix() for p in RELABEL.rglob("*")
             if p.is_file() and p.name not in ("SHA256SUMS", "COMPARE.md")}
    assert set(listed) == files
    assert {"labels.json", "LABELS.md", "coverage.txt"} <= files
    assert [ln.split("  ", 1)[1] for ln in lines] == sorted(listed, key=lambda s: s.encode())
    for path, h in listed.items():
        assert _sha(RELABEL / path) == h, path


def test_relabel_runs_one_batch_each_on_the_amended_tree(labels_mod):
    from test_seeded_harness_pin import AMENDED_TREE
    assert labels_mod.AMENDED_TREE == AMENDED_TREE
    for run in ("k1", "k2", "k3", "s1", "s2"):
        txt = (RELABEL / "lean" / run / "run.txt").read_text()
        assert f"HEAD {RELABEL_HEAD}" in txt and f"harness tree {AMENDED_TREE}" in txt, run
        assert ": 0\n" in txt and txt.rstrip().endswith("exit 0"), run
        assert not (RELABEL / "lean" / run / "batches.json").exists(), run
        assert not (RELABEL / "lean" / run / "alone").exists(), run


def test_relabel_covers_the_76_texts(labels_mod):
    old = json.loads((BASES / "labels.json").read_text())
    lab = json.loads((RELABEL / "labels.json").read_text())
    assert lab["harness_tree"] == labels_mod.AMENDED_TREE
    rows = lab["rows"]
    assert len({(r["run"], r["id"]) for r in rows}) == 76 and len(rows) == 77
    assert len({(r["run"], r["id"]) for r in rows if r["run"] in ("k1", "k2", "k3")}) == 56
    assert len({(r["run"], r["id"]) for r in rows if r["run"] in ("s1", "s2")}) == 20

    def key(r):
        return r["run"], r["id"], r["key"]
    assert sorted(map(key, rows)) == sorted(map(key, old["rows"]))
    assert not any(r["label"] == "HARNESS_ERROR" for r in rows)
    for r in rows:
        assert r["class"] == labels_mod.klass(r["label"])
    for run, v in lab["inputs"].items():
        assert "split" not in v, run


def test_relabel_labels_check(labels_mod):
    outs = labels_mod.outputs(labels_mod.RELABEL_A1, labels_mod.AMENDED_TREE)
    assert set(outs) == set(labels_mod.out_files(labels_mod.RELABEL_A1.resolve()))
    for p, text in outs.items():
        assert p.read_text(encoding="utf-8") == text, p.name


def test_relabel_census_check():
    r = subprocess.run([sys.executable, str(SR / "census" / "bases_census.py"), "--labels",
                        str(RELABEL / "labels.json"), "--out", str(SR / "census" / "BASES-a1.md"), "--check"],
                       cwd=ROOT, capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    assert r.returncode == 0, r.stdout + r.stderr


def test_relabel_compare_check():
    """COMPARE.md runs git on fixed commits of main (first labelling, relabel, probe, controls)."""
    from conftest import assert_on_history
    for c in ("2103544b797f0f31ebca26c582e5d5d9884afb73", "8418adcb3b6b6eacf0eff447611b1eaee4fd2c4b", RELABEL_HEAD,
              "e09e53d290ef92a9cff6a8ff8e9f3427a80750d7", "1b138c98107d64ddcd52910d8849f1874765fdaa"):
        assert_on_history(c)
    r = subprocess.run([sys.executable, str(BASES / "compare_a1.py"), "--check"], cwd=ROOT, capture_output=True,
                       text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    assert r.returncode == 0, r.stdout + r.stderr
    text = (RELABEL / "COMPARE.md").read_text(encoding="utf-8")
    assert "0 change(s) outside the 6 former HARNESS_ERROR texts" in text
    assert "relabel: 11 (expected 11" in text
    assert "THE TREES DIFFER" not in text and "No hit:" in text


def test_amendment_1_cites_the_files_as_committed():
    """Every sha256 PREREG.md Amendment 1 cites is the file's, and the 11 'Fin 1' bases it lists are the relabel's."""
    prereg = (SR / "PREREG.md").read_text(encoding="utf-8")
    am = prereg.split("\n### Amendment 1 (2026-12-16)", 1)[1].split("\n## Revisions of the draft\n", 1)[0]
    am = am.split("\n### Amendment 2 (", 1)[0]          # Amendment 2 cites its own files (test_seeded_draw.py)
    cited = {"bases/relabel-a1/labels.json", "bases/labels.json", "bases/relabel-a1/COMPARE.md",
             "census/BASES-a1.md", "harness/CODED_ERRORS.md", "harness/controls-v4/SHA256SUMS", "harness/leanrun.py"}
    for path in cited:
        assert _sha(SR / path) in am, path
    import re
    assert len(set(re.findall(r"\b[0-9a-f]{64}\b", am))) == len(cited)
    lab = json.loads((RELABEL / "labels.json").read_text())
    fin = sorted((r["run"], r["id"]) for r in lab["rows"] if "bound variable type: ℝ vs ((Fin 1) → ℝ)" in
                 (r.get("detail") or ""))
    assert fin == [("k2", w) for w in ("w02", "w03", "w06", "w11", "w12", "w13", "w15")] + \
        [("k3", w) for w in ("w03", "w13", "w14", "w18")]
    assert "k2 w02, w03,\n  w06, w11, w12, w13, w15 and k3 w03, w13, w14, w18" in am
