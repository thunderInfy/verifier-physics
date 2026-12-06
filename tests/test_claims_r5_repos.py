"""benchmark/claims_r5/REPOS.md is exactly what benchmark/claims_r5/make_repos.py writes from the PIN 13.2 population,
and lists 26 repositories: 19 with in-scope Python/Julia candidates, 7 compiled-only (ARTIFACT_PREREG.md s15 ANSWERS
Q16)."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "benchmark/claims_r5/make_repos.py"
REPOS = ROOT / "benchmark/claims_r5/REPOS.md"


def _module():
    spec = importlib.util.spec_from_file_location("make_repos_r5", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _table_rows() -> list[list[str]]:
    out = []
    for line in REPOS.read_text(encoding="utf-8").splitlines():
        if re.match(r"^\| \d+ \|", line):
            out.append([c.strip() for c in line.strip("|").split("|")])
    return out


def test_regenerates_byte_for_byte():
    assert _module().render().encode("utf-8") == REPOS.read_bytes()


def test_counts_26_19_7():
    rows = _table_rows()
    assert len(rows) == 26
    assert len({r[1] for r in rows}) == 26
    assert sum(r[6] == "in-scope" for r in rows) == 19
    assert sum(r[6] == "compiled-only" for r in rows) == 7
    assert "Counts: 26 repositories, 19 in-scope, 7 compiled-only." in REPOS.read_text(encoding="utf-8")


def test_rows_agree_with_inputs():
    population = json.loads((ROOT / "benchmark/stepmap/population.json").read_text(encoding="utf-8"))
    archives = json.loads((ROOT / "benchmark/stepmap/population_archives.json").read_text(encoding="utf-8"))["archives"]
    per_repo = population["counts"]["per_repository"]
    rows = _table_rows()
    assert {r[1] for r in rows} == {c["repo"] for c in population["candidates"]}
    for _, repo, commit, tree, cands, in_scope, cls in rows:
        assert archives[repo]["commit"] == commit
        assert archives[repo]["tree_sha256"] == tree
        assert per_repo[repo]["candidates"] == int(cands)
        assert per_repo[repo]["in_scope"] == int(in_scope)
        assert cls == ("in-scope" if int(in_scope) > 0 else "compiled-only")


def test_header_hashes_inputs():
    text = REPOS.read_text(encoding="utf-8")
    for rel in ("benchmark/stepmap/population.json", "benchmark/stepmap/population_archives.json"):
        digest = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        assert f"- {rel} sha256 {digest}" in text
