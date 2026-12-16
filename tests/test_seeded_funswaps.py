"""The `fun`-argument swap record of the seeded-referee study (probe/v4/FUNSWAPS.md, PREREG.md section 5).

Reruns probe/v4/funswaps.py (read only, Python on the final plant4 rules over the 125 bases of SITES.md sections 3
and 4; about 100 s, almost all of it plant.plants_O building the O-shift plants it then ignores) and compares with
the committed record byte for byte; checks the counts PREREG.md cites. No Lean."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "research/next-paper/seeded-referee/probe/v4"
PREREG = ROOT / "research/next-paper/seeded-referee/PREREG.md"


@pytest.fixture(scope="module")
def recount():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("seeded_funswaps", V4 / "funswaps.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rc = mod.recount()
    return mod, rc


def test_funswaps_md_regenerates(recount):
    mod, rc = recount
    assert mod.render(rc) == (V4 / "FUNSWAPS.md").read_text(encoding="utf-8")


def test_counts_prereg_cites(recount):
    _, rc = recount
    assert rc["bases"] == 125
    assert len(rc["rows"]) == 19
    assert len(rc["texts"]) == 17
    assert not any(r["alpha"] for r in rc["rows"])
    shared = [ids for ids in rc["texts"].values() if len(ids) > 1]
    assert len(shared) == 2 and all(len(ids) == 2 for ids in shared)
    body = PREREG.read_text(encoding="utf-8").split("\n## Revisions of the draft\n", 1)[0]
    assert "19 plants with 17 distinct texts (`probe/v4/FUNSWAPS.md`" in body
