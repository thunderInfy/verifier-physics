"""Fast tests of the reference directories of reference-access B1 (research/next-paper/seeded-referee/b1/
stage_refs.py, PREREG.md section 10). No Lean.

stage_refs.py runs in a subprocess (it loads this study's harness; the seeded tests share sys.modules). The bundle
folders come from `key/build_key.py --stage`. The smoke test runs b1.py in reference mode on one pilot bundle and
checks only that it exits 0 and writes JSON: no verdict or count is read, printed or asserted.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SR = ROOT / "research" / "next-paper" / "seeded-referee"
STAGE_REFS = SR / "b1" / "stage_refs.py"
BUILD_KEY = SR / "key" / "build_key.py"
B1 = SR / "b1" / "author" / "b1.py"
KEY = json.loads((SR / "key" / "key.json").read_text())
BASES = {b["id"]: b["statement"] for b in json.loads((SR / "faithful" / "run" / "bases.json").read_text())}
DECISIONS = (SR / "faithful" / "run" / "log" / "decisions.jsonl").read_text().splitlines()
MAIN = [b for b in KEY["bundles"] if b["run"] == "main"]
PILOT = [b for b in KEY["bundles"] if b["run"] == "pilot"]
ITEMS = {i["file_id"]: i for i in KEY["items"]}
# The key fields that say what an item is. Not checked: slot (Lean-structure words: body, hypothesis, ...),
# planted_term and slot_text (Lean fragments; a target's slot_text is by construction a piece of its base, the
# reference), unit_key and base (they name the base, which the reference is).
KEY_FIELDS = ("item_id", "atom", "kind", "label", "truth", "truth_key", "category", "stratum", "family", "cluster",
              "order_key")


def stage_refs(out: Path, *extra: str) -> str:
    r = subprocess.run([sys.executable, "-I", str(STAGE_REFS), "--out", str(out), *extra],
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr
    return r.stdout


def part1(data: str) -> str:
    """The one statement of part 1 (the line after `def <tag>_statement : Prop :=`), as b1.py reads it."""
    head, _, rest = data.partition("-/")
    section = re.split(r"(?m)^\s*--\s*2\.", rest, maxsplit=1)[0]
    defs = re.findall(r"(?m)^[ \t]*def\s+[^\s:]+_statement(?:_2)?\s*:\s*Prop\s*:=\s*([^\r\n]+)", section)
    assert len(defs) == 1
    return defs[0].strip()


def layout(data: str) -> list[str]:
    """The lines a statement file has whatever its statement: title, spec / claim-kind line, the part headings and the
    definition line."""
    lines = data.splitlines()
    return [ln for ln in lines if ln.startswith(("/-! # ", "spec: ", "-- 1.", "-- 2.", "-- 3.", "/-! 4.", "def "))]


@pytest.fixture(scope="module")
def staged(tmp_path_factory):
    root = tmp_path_factory.mktemp("refsdirs")
    stage_refs(root / "m1")
    stage_refs(root / "m2")
    stage_refs(root / "p1", "--pilot")
    r = subprocess.run([sys.executable, "-I", str(BUILD_KEY), "--stage", str(root / "bundles")],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stderr
    return root


def ref_files(root: Path, bid: str) -> dict[str, str]:
    return {p.stem: p.read_text(encoding="utf-8") for p in sorted((root / bid / "ref").iterdir())}


def statement_files(root: Path, bid: str) -> dict[str, str]:
    d = root / "bundles" / bid / "bundles" / "x" / "statements"
    return {p.stem: p.read_text(encoding="utf-8") for p in sorted(d.iterdir())}


def test_nine_main_bundles_only(staged):
    assert len(MAIN) == 9 and len(PILOT) == 2
    assert sorted(p.name for p in (staged / "m1").iterdir() if p.is_dir()) == sorted(b["id"] for b in MAIN)
    assert sorted(p.name for p in (staged / "p1").iterdir() if p.is_dir()) == sorted(b["id"] for b in PILOT)


@pytest.mark.parametrize("run", ["m1", "p1"])
def test_ref_set_is_bundle_file_set(staged, run):
    for b in (MAIN if run == "m1" else PILOT):
        assert set(ref_files(staged / run, b["id"])) == {f["file_id"] for f in b["files"]}
        assert [p.name for p in (staged / run / b["id"]).iterdir()] == ["ref"]


def test_sums_cover_every_file(staged):
    import hashlib
    for run in ("m1", "p1"):
        lines = (staged / run / "REFS.SHA256SUMS").read_text().splitlines()
        paths = [ln.split("  ", 1)[1] for ln in lines]
        assert paths == sorted(paths)
        on_disk = sorted(str(p.relative_to(staged / run)) for p in (staged / run).rglob("*.lean"))
        assert paths == on_disk
        for ln in lines:
            h, p = ln.split("  ", 1)
            assert hashlib.sha256((staged / run / p).read_bytes()).hexdigest() == h


def test_deterministic(staged):
    assert (staged / "m1" / "REFS.SHA256SUMS").read_bytes() == (staged / "m2" / "REFS.SHA256SUMS").read_bytes()


def test_refs_md_records_the_main_staging(staged):
    import hashlib
    sums = (staged / "m1" / "REFS.SHA256SUMS").read_text()
    md = (SR / "b1" / "REFS.md").read_text()
    assert f"REFS.SHA256SUMS sha256: `{hashlib.sha256(sums.encode()).hexdigest()}`" in md
    assert md.endswith("```\n" + sums + "```\n")


@pytest.mark.parametrize("run", ["m1", "p1"])
def test_reference_is_the_base(staged, run):
    """Every ref file is the bundle's statement file of that unit with the base text in part 1: same layout; for an
    unmutated item byte-identical, for a rewrite the proved source, for a target a different statement."""
    seen = {"unmutated": 0, "rewrite": 0, "target": 0}
    for b in (MAIN if run == "m1" else PILOT):
        refs, stmts = ref_files(staged / run, b["id"]), statement_files(staged, b["id"])
        for fid, ref in refs.items():
            it, st = ITEMS[fid], stmts[fid]
            r1, s1 = part1(ref), part1(st)
            assert r1 and s1
            assert s1 == it["statement"]
            assert r1 == BASES[it["base"]]
            assert ref.endswith("\n") and st.endswith("\n")
            assert layout(ref) == layout(st)
            if it["kind"] == "target":
                assert r1 != s1
                seen["target"] += 1
            elif it["family"] == "unmutated":
                assert ref == st
                seen["unmutated"] += 1
            else:
                d = json.loads(DECISIONS[it["basis"]["decision"]["line"] - 1])
                assert d["reason"] == "proved" and d["result"] is True
                assert d["statement"] == f"({r1}) ↔ ({s1})"
                assert r1 != s1
                seen["rewrite"] += 1
    assert all(seen.values()), seen


@pytest.mark.parametrize("run", ["m1", "p1"])
def test_no_key_field_in_refs(staged, run):
    """No key value of the bundle's items (KEY_FIELDS, and the role words) appears, as a token, in any ref file's
    name or content."""
    for b in (MAIN if run == "m1" else PILOT):
        vals = set()
        for f in b["files"]:
            it = ITEMS[f["file_id"]]
            vals |= {str(it[k]) for k in KEY_FIELDS if it.get(k) not in (None, "")}
        vals |= {"target", "faithful", "unmutated", "MISMATCH", "planted", "atom", "stratum", "plant"}
        pats = {v: re.compile(r"(?<![\w'.-])" + re.escape(v) + r"(?![\w'-])") for v in vals}
        for fid, ref in ref_files(staged / run, b["id"]).items():
            hits = sorted(v for v, pat in pats.items() if pat.search(fid) or pat.search(ref))
            assert not hits, (fid, hits)


def test_b1_reference_mode_runs_on_one_pilot_bundle(staged, tmp_path):
    """Smoke check only: exit 0 and valid JSON. No verdict or count is read."""
    bid = PILOT[0]["id"]
    out = tmp_path / "out.json"
    r = subprocess.run([sys.executable, "-I", str(B1), str(staged / "bundles" / bid),
                        "--reference", str(staged / "p1" / bid / "ref"), "--out", str(out)],
                       capture_output=True, timeout=600)
    assert r.returncode == 0, f"b1.py exit {r.returncode}"
    json.loads(out.read_bytes())


def test_refuses_missing_or_ambiguous_reference():
    import importlib.util
    spec = importlib.util.spec_from_file_location("sr_stage_refs_test", STAGE_REFS)
    S = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(S)       # its top level imports the standard library only
    tgt = {"file_id": "s1", "item_id": "P1", "kind": "target", "base": "k9 w01", "statement": "B"}
    good = {"bases": [{"id": "k9 w01", "statement": "A"}], "plants": [{"id": "P1", "base": "k9 w01", "original": "A"}],
            "decisions": []}
    assert S.reference(tgt, good) == "A"
    for inp in ({**good, "bases": []},                                                          # no reference
                {**good, "bases": good["bases"] * 2},                                           # two base rows
                {**good, "plants": [{"id": "P1", "base": "k9 w01", "original": "A2"}]},         # two candidates
                {**good, "plants": []}):                                                        # no plant record
        with pytest.raises(S.Stop):
            S.reference(tgt, inp)
    unm = {"file_id": "s2", "item_id": "U1", "kind": "faithful", "family": "unmutated", "base": "k9 w01",
           "statement": "A'"}
    with pytest.raises(S.Stop):
        S.reference(unm, good)
    rw = {"file_id": "s3", "item_id": "R1", "kind": "faithful", "family": "F1", "base": "k9 w01", "statement": "C",
          "basis": {"decision": {"line": 1, "name": "n"}}}
    dec = {"name": "n", "item": "R1", "base": "k9 w01", "reason": "proved", "result": True}
    assert S.reference(rw, {**good, "decisions": [{**dec, "statement": "(A) ↔ (C)"}]}) == "A"
    for bad in ({**dec, "statement": "(A2) ↔ (C)"}, {**dec, "statement": "(A) ↔ (C)", "result": False}):
        with pytest.raises(S.Stop):
            S.reference(rw, {**good, "decisions": [bad]})


def test_refuses_inside_repo_and_nonempty(tmp_path):
    r = subprocess.run([sys.executable, "-I", str(STAGE_REFS), "--out", str(SR / "b1" / "refs-tmp")],
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 2 and "inside the repository" in r.stderr
    assert not (SR / "b1" / "refs-tmp").exists()
    (tmp_path / "x").write_text("x")
    r = subprocess.run([sys.executable, "-I", str(STAGE_REFS), "--out", str(tmp_path)],
                       capture_output=True, text=True, timeout=300)
    assert r.returncode == 2 and "not empty" in r.stderr
