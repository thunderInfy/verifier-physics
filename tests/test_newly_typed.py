"""benchmark/artifact_harvest/newly_typed.py (EXPLORATORY table): rebuilt from the landed loader outputs it equals the
committed round2_text/newly_typed.json, and its mechanical rules behave on small inputs."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARVEST = ROOT / "benchmark" / "artifact_harvest"
spec = importlib.util.spec_from_file_location("newly_typed", HARVEST / "newly_typed.py")
nt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nt)


def test_newly_typed():
    out = nt.build()
    assert out == json.loads((HARVEST / "round2_text" / "newly_typed.json").read_text())
    assert out["count"] == 9 and out["header"] == "EXPLORATORY, mechanical, not a pinned measurement"
    assert all(r["needed"] for r in out["rows"])
    # rules on small inputs
    E = lambda p, t: {"pos": p, "text": t}  # noqa: E731
    assert nt.text_diff({"entries": [E("a", "1"), E("b", "2")]}, {"entries": [E("a", "1"), E("c", "2")]}) == 2
    assert nt.text_diff({"entries": [E("a", "1.")]}, {"entries": [E("a", "1.0")]}) == 1
    assert nt.needed({"v1_causes": []}, []).startswith("no R1-R4")
    assert nt.needed({"v1_causes": ["x"]}, [{"id": "R3"}]).startswith("R3")
    assert nt.needed({"v1_causes": ["x"]}, []) == "not determinable mechanically"
    r1 = {"id": "R1", "guards": ["G10", "G11"], "pass_unblanked": {"G10": True, "G11": False},
          "pass": {"G10": True, "G11": True}}
    assert nt.relaxations({"relaxed": [r1, {"id": "R2", "positions": []}]}) == [{"id": "R1", "flipped": ["G11"]}]
