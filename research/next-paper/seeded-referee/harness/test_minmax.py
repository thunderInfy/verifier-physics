"""Revision 9, MINMAX_TAC (structure.py): its lemmas are in the batch preamble, it is the last alternative of EQ, and
it goes first (EQ_SQRT) exactly for leaf equations whose reference side prints Real.sqrt."""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import equiv  # noqa: E402
import leanrun  # noqa: E402
import leanterm as T  # noqa: E402
import structure as S  # noqa: E402

FW = HERE.parents[1] / "fresh-writer"            # the frozen arm S tree: its pilot run and data, read only
PILOT = FW / "runs" / "pilot" / "writer" / "s1"
REFS = json.loads((FW / "harness" / "data" / "references.json").read_text())["references"]


def test_batteries():
    assert S.EQ == f"{S.EQ_V3C} | ({S.MINMAX_TAC})"
    assert S.EQ_SQRT.startswith(f"first | ({S.MINMAX_TAC}) | rfl | ring1")
    assert S.EQ_SQRT.count("first | rfl") == 1 and S.EQ_SQRT.endswith("(subst_vars; norm_num; done)")
    pre = leanrun.preamble(leanrun.HEARTBEATS)
    assert "theorem abs_min" in pre and "theorem abs_max" in pre and S.MINMAX_LEMMAS in pre
    assert "diag_" not in pre


def test_gate_is_the_reference_side():
    assert S.eq_for(T.parse("Real.sqrt ((x - y) ^ (2 : ℕ))")) == S.EQ_SQRT
    assert S.eq_for(T.parse("max x y")) == S.EQ
    # the fresh side never moves it: only the reference term is read
    lines = S.iff_proof(T.parse("a = Real.sqrt (b ^ 2)"), T.parse("a = b"), S.Names())
    assert all(S.EQ_SQRT not in x for x in lines)


def test_pilot_tvd_units_get_minmax_first():
    """w01, w03 (references print min / max through Real.sqrt): the eqA proof uses EQ_SQRT; w09 (no square root in
    its reference) keeps EQ."""
    s = json.loads((PILOT / "statements.json").read_text())
    m = json.loads((PILOT / "stage-manifest.json").read_text())["ids"]
    for i, w in enumerate(sorted(m)):
        key = m[w]
        p = equiv.plan(i, s[w]["statement"], REFS[key])
        proofs = {name: proof for name, _, proof in p["items"]}
        eqa = proofs.get(f"eqA_u{i:03d}")
        if w in ("w01", "w03"):
            assert "Real.sqrt" in REFS[key]["statement"] and S.EQ_SQRT in eqa
        if w == "w09":
            assert "Real.sqrt" not in REFS[key]["statement"] and S.EQ_SQRT not in eqa
