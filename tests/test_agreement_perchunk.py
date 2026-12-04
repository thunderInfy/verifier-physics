"""benchmark/artifact_harvest/agreement_perchunk.py (EXPLORATORY tables): rebuilt from the landed outputs it equals the
committed round2_text/agreement_perchunk.json and invented_field_transitions.json (build() itself checks the
pinned-function recount and the sums against agreement_excl.json and round1/agreement.json)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARVEST = ROOT / "benchmark" / "artifact_harvest"
spec = importlib.util.spec_from_file_location("agreement_perchunk", HARVEST / "agreement_perchunk.py")
ap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ap)


def test_agreement_perchunk():
    out, t = ap.build(), ap.transitions()
    assert out == json.loads((HARVEST / "round2_text" / "agreement_perchunk.json").read_text())
    assert t == json.loads((HARVEST / "round2_text" / "invented_field_transitions.json").read_text())
    ex = out["excluding_fat"]
    for k in ("i", "ii"):
        assert (ex[k]["R"]["R_error"]["num"], ex[k]["R"]["R_error"]["den"]) == (8, 189)
        assert (ex[k]["pq"]["pq_raw_agreement"]["num"], ex[k]["pq"]["pq_raw_agreement"]["den"]) == (503, 506)
    assert out["round1_readj"]["pooled"]["R_error"]["num"] == 19
    assert t["n"] == 24 and t["summary_by_v2_cause"] == {"G1 schema other": 7, "typed": 6, "divisor_refused": 4,
                                                         "implicit_unit_refused": 4, "G10 other": 3}
