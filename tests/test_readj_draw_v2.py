"""The round-2 re-adjudication draw (benchmark/ARTIFACT_PREREG.md section 12, 2026-12-04 PIN round 2)."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARVEST = ROOT / "benchmark" / "artifact_harvest"
GOT = json.loads((HARVEST / "readj_chunks_v2.json").read_text())


def _mod():
    spec = importlib.util.spec_from_file_location("readj_draw_v2", HARVEST / "readj_draw_v2.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_file_matches_a_fresh_draw():
    mod = _mod()
    assert mod.render(mod.build(mod.population())) == (HARVEST / "readj_chunks_v2.json").read_text()


def test_population_is_13_recomputed_independently():
    pop = {}
    for p in sorted((HARVEST / "extracted").glob("*/adjudicated.json")):
        if json.loads(p.read_text())["counts"]["artifacts"] >= 1:
            pop[p.parent.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    assert len(pop) == 13
    assert GOT["population"] == 13
    assert GOT["population_chunks"] == sorted(pop)
    assert GOT["round1_adjudicated_sha256"] == pop
    assert GOT["chunks"] == sorted(random.Random("20261204:readj2").sample(sorted(pop), 4))
    assert GOT["seed"] == "20261204:readj2" and GOT["n"] == 4
