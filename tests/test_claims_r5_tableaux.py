"""Defining tableaux of the closed R4-(i) DATA list (benchmark/claims_r5/tableaux_r5.py; ARTIFACT_PREREG.md s15
ANSWERS Q11). Each satisfies the order conditions exactly up to its listed order and fails at order + 1, by the
repository's exact order-condition code (physverify/rk_round2.py over physverify/rk_box.py)."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r5"))

import resolve  # noqa: E402,F401  (puts benchmark/stepmap on sys.path)
import report_r4  # noqa: E402
import tableaux_r5 as T  # noqa: E402
from physverify import rk_round2 as RR  # noqa: E402
from physverify.schemes.checks import REFUTED, VERIFIED  # noqa: E402


def test_covers_the_closed_list_exactly():
    listed = {n: p for p, names in report_r4.STANDARD_METHOD_NAMES.items() for n in names}
    assert set(T.NAME_TO_TABLEAU) == set(listed)
    for n, p in listed.items():
        assert T.NAME_TO_TABLEAU[n].order == p, n


def test_every_name_resolves_to_itself_through_the_matching_rule():
    for n in T.NAME_TO_TABLEAU:
        assert (n, T.NAME_TO_TABLEAU[n].order) in resolve.list_names(n)
        assert len(resolve.list_names(n)) == 1, n


def _entries(t):
    return ([[RR.intended(x) for x in row] for row in t.A], [RR.intended(x) for x in t.b],
            [RR.intended(x) for x in t.c])


@pytest.mark.parametrize("t", T.TABLEAUX, ids=lambda t: t.key)
def test_extended_conditions_exact_order(t):
    """rk_round2.nonautonomous_order: the bicoloured-tree conditions (which include every autonomous tree) hold exactly
    up to the listed order and fail at order + 1. Covers SSPRK104, whose 10 stages are above rk_box's 8."""
    s = len(t.b)
    assert all(t.A[i][j] == 0 for i in range(s) for j in range(i, s))          # explicit
    n = RR.nonautonomous_order(*_entries(t))
    assert n["table_kind"] == RR.INTENDED and n["exact_order"] == t.order and n["first_failing_condition"]


@pytest.mark.parametrize("t", [t for t in T.TABLEAUX if len(t.b) <= 8], ids=lambda t: t.key)
def test_exact_order_and_failure_above(t):
    """rk_round2.verdicts (rk_box's exact check; 1..8 stages): VERIFIED up to the order, REFUTED at order + 1, both
    sides."""
    v = RR.verdicts(*_entries(t), orders=range(1, t.order + 2))
    assert v["table_kind"] == RR.INTENDED and all(r == "CONSISTENT" for r in [x["label"] for x in v["stage_times"]])
    for p in range(1, t.order + 1):
        assert v["orders"][p]["autonomous"]["label"] == VERIFIED, (t.key, p)
        assert v["orders"][p]["nonautonomous"]["label"] == VERIFIED, (t.key, p)
    assert v["orders"][t.order + 1]["autonomous"]["label"] == REFUTED
    assert v["orders"][t.order + 1]["nonautonomous"]["label"] == REFUTED
    assert v["nonautonomous_order"]["exact_order"] == t.order


def test_ssprk104_above_rk_box_stage_limit():
    with pytest.raises(RR.R.Unsupported, match="10 stages"):
        RR.verdicts(*_entries(T.SSPRK104), orders=range(1, 2))


def test_ssprk104_shape():
    t = T.SSPRK104
    assert len(t.b) == 10 and set(t.b) == {T.F(1, 10)}
    assert t.c == tuple(T.F(x) for x in ("0", "1/6", "1/3", "1/2", "2/3", "1/3", "1/2", "2/3", "5/6", "1"))
