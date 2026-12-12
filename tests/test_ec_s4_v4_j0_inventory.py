"""J0 prep inventory (benchmark/ec_s4/v4/j0_inventory.py): every hand-traced paper / doc anchor still occurs exactly
once, and the committed list of reader yes verdicts (out/j0/yes_verdicts.json) is what the records give now. The
report INVENTORY.md is not compared here: its line numbers move with any paper edit; rerun the script to refresh it."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
sys.path.insert(0, str(V4))

import j0_inventory as J  # noqa: E402


def test_every_anchor_occurs_once():
    for it in J.PAPER_ITEMS + J.DOC_ITEMS:
        assert J.find_line(it["file"], it["anchor"]) is not None, (it["file"], it["anchor"])


def test_yes_list_regenerates():
    _, js = J.build()
    assert json.loads(js) == json.loads((V4 / "out" / "j0" / "yes_verdicts.json").read_text(encoding="utf-8"))


def test_headline_counts():
    d = json.loads((V4 / "out" / "j0" / "yes_verdicts.json").read_text(encoding="utf-8"))
    r2 = [r for r in d["yes"] if r["set"].startswith("r2") and r["stack"] in ("a6", "a4")]
    assert len(r2) == 2 * (517 + 162 + 284)
    assert all(r["julia_best"] == "DIFF" for r in r2)
    cited = [c for lst in d["cited_false"].values() for c in lst]
    # faults 8-11 and M6: 45; fault 12: 17 + 17 sweep toys, 11 + 11 a7 toys (D17 is a false REFUTED), a4v V1, V4, V5
    assert sum(c["verdict"] in J.YES for c in cited) == 45 + 34 + 22 + 3
