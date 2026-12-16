"""Fast tests of the clean-room B1 checker (research/next-paper/seeded-referee/b1/author/b1.py).

b1.py is a blind artefact: these tests pin its sha256 and never edit it. They build, in a tmp dir, the bundle its
brief describes from the twelve example pairs (`BUNDLE/common/` with the staged common files and
`common/specs/<tag>.json`, `BUNDLE/bundles/x/statements/<tag>.lean`) and a reference dir from each pair's
`reference_statement`, run b1.py twice in each mode, and check that the runs are byte-identical and that reference
mode gives every pair's verdict (and, for a mismatch, its first issue's slot).
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
B1 = ROOT / "research" / "next-paper" / "seeded-referee" / "b1"
SCRIPT = B1 / "author" / "b1.py"
B1_SHA = "03117f5189eb74202227302d9db1e21fb73646e24bf2bd732022cd8cf04c277e"
EXAMPLES = sorted((B1 / "examples").glob("e*.json"))


def _load(name: str, path: Path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def statement_file(tag: str, kind: str, statement: str) -> str:
    """A statement file in the brief's format: header, then part 1 with the one definition."""
    name = tag.replace("-", "_")
    return (f"/-! # {tag}\n"
            f"spec: common/specs/{tag}.json, claim kind `{kind}`\n"
            f"-/\n\n"
            f"-- 1. The statement.\n"
            f"def {name}_statement : Prop :=\n"
            f"  {statement}\n")


def build(root: Path) -> tuple[Path, Path]:
    """Write BUNDLE and REFDIR under root from the example pairs; return both."""
    sb = _load("stage_b1_for_author_test", B1 / "stage_b1.py")
    bundle, ref = root / "bundle", root / "ref"
    for rel, data in sb.common_files().items():
        p = bundle / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    (bundle / "common" / "specs").mkdir(parents=True, exist_ok=True)
    (bundle / "bundles" / "x" / "statements").mkdir(parents=True)
    ref.mkdir()
    for path in EXAMPLES:
        ex = json.loads(path.read_text())
        tag, kind = ex["id"], ex["claim_kind"]
        (bundle / "common" / "specs" / f"{tag}.json").write_text(
            json.dumps(ex["spec"], ensure_ascii=False, indent=1) + "\n")
        (bundle / "bundles" / "x" / "statements" / f"{tag}.lean").write_text(
            statement_file(tag, kind, ex["statement"]))
        (ref / f"{tag}.lean").write_text(statement_file(tag, kind, ex["reference_statement"]))
    return bundle, ref


def run(bundle: Path, out: Path, ref: Path | None = None) -> bytes:
    cmd = [sys.executable, "-I", str(SCRIPT), str(bundle), "--out", str(out)]
    if ref is not None:
        cmd += ["--reference", str(ref)]
    subprocess.run(cmd, check=True, timeout=600, capture_output=True)
    return out.read_bytes()


@pytest.fixture(scope="module")
def outputs(tmp_path_factory):
    root = tmp_path_factory.mktemp("b1author")
    bundle, ref = build(root)
    return {
        "reference": [run(bundle, root / f"ref{i}.json", ref) for i in (1, 2)],
        "plain": [run(bundle, root / f"plain{i}.json") for i in (1, 2)],
    }


def expected() -> dict[str, dict]:
    return {json.loads(p.read_text())["id"]: json.loads(p.read_text()) for p in EXAMPLES}


def agreement(output: bytes) -> dict[str, tuple[bool, str, str]]:
    """Per example: (agrees, b1's verdict and first slot, the example's verdict and first slot)."""
    want = expected()
    units = {u["tag"]: u for u in json.loads(output)["units"]}
    res = {}
    for tag, ex in want.items():
        u = units[tag]
        got_slot = u["issues"][0]["site"]["slot"] if u["issues"] else ""
        want_slot = ex["issues"][0]["site"]["slot"] if ex["issues"] else ""
        ok = u["verdict"] == ex["verdict"] and (ex["verdict"] != "mismatch" or got_slot == want_slot)
        res[tag] = (ok, f"{u['verdict']} {got_slot}".strip(), f"{ex['verdict']} {want_slot}".strip())
    return res


def test_b1_sha_pinned():
    assert hashlib.sha256(SCRIPT.read_bytes()).hexdigest() == B1_SHA


def test_twelve_examples():
    assert [p.stem for p in EXAMPLES] == [f"e{i:02d}" for i in range(1, 13)]


@pytest.mark.parametrize("mode", ["reference", "plain"])
def test_deterministic(outputs, mode):
    a, b = outputs[mode]
    assert a == b
    assert [u["tag"] for u in json.loads(a)["units"]] == [f"e{i:02d}" for i in range(1, 13)]


def test_reference_mode_agrees(outputs):
    res = agreement(outputs["reference"][0])
    bad = {t: r for t, r in res.items() if not r[0]}
    assert not bad, bad


def test_plain_mode_agrees(outputs):
    res = agreement(outputs["plain"][0])
    bad = {t: r for t, r in res.items() if not r[0]}
    assert not bad, bad
