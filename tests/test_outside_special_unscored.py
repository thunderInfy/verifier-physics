"""Amendment (e) of 2026-12-02 for the outside rounds: the companion page benchmark/OUTSIDE_SPECIAL_UNSCORED.md
re-renders every rule-off (instance level, 'on a special case') row of benchmark/tally.py as fields per verdict,
with generated narrowing labels. The page is regenerated here byte for byte; the recorded pages it cites are not
touched (their own tests compare them with their generators)."""

from __future__ import annotations

import importlib.util
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


O = _load("outside_special_unscored_for_test", BENCH / "outside_special_unscored.py")
ENTRIES = O.compute()


def test_the_page_is_generated_byte_for_byte():
    assert (BENCH / "OUTSIDE_SPECIAL_UNSCORED.md").read_text() == O.render(ENTRIES), \
        "run: uv run python benchmark/outside_special_unscored.py --write"


def test_every_rule_off_row_of_the_tally_is_re_rendered_and_the_same_fields_are_counted():
    rows = [r for r in O.T.all_rows() if r["rule"] == "off"]
    assert len(ENTRIES) == len(rows) == 24
    for e in ENTRIES:
        assert len(e["scored"]) == e["decided"] == e["match"] + e["wrong"]
        assert {x[3] for x in e["all"]} <= {"VERIFIED", "REFUTED", "REFUTED_EMPIRICALLY", "REFUTED and VERIFIED"}
        assert {x[:2] for x in e["scored"]} <= {x[:2] for x in e["all"]}
    page = (BENCH / "OUTSIDE_SPECIAL_UNSCORED.md").read_text()
    table = page[page.index("## Every rule-off row"):page.index("## Every special-case verdict")]
    assert all(" | unscored | " in l for l in table.splitlines() if l.startswith("| outside set"))


def test_the_funnel_rows_by_verdict():
    """The rows of the paper's funnel figure: the special-case column by verdict, not by MATCH / WRONG."""
    S = O.summary(ENTRIES)
    held_all = S["v1", "heldout", "frozen", "all"]
    clean = S["v1", "heldout", "frozen", "without both contaminated sources"]
    v2 = S["v2", "heldout", "P", "clean"]
    v3 = S["v3", "heldout", "P", "all"]
    dev = S["v1", "dev", "frozen", "all"]
    assert (held_all["match"], held_all["wrong"], held_all["scored"]) == (8, 0, Counter(VERIFIED=7, REFUTED=1))
    assert clean["scored"] == Counter()
    assert (v2["match"], v2["wrong"], v2["scored"]) == (14, 2, Counter(VERIFIED=16))
    assert (v3["match"], v3["wrong"], v3["scored"]) == (2, 0, Counter(VERIFIED=2))
    assert (dev["match"], dev["wrong"], dev["scored"]) == (33, 0, Counter(VERIFIED=24, REFUTED=9))


def test_the_followed_sentence_of_outside_set_two_gets_its_generated_label():
    """barsukow_uzh_notes:13, the reading error of the paper: two fields counted WRONG before (e), now a
    VERIFIED for the one scheme the reader fixed, unscored."""
    labels = O.summary(ENTRIES)["v2", "heldout", "P", "all"]["fields"]
    for f in O.FIELDS:
        assert labels["barsukow_uzh_notes:13", f] == [
            "VERIFIED for stable_for_small_cfl on barsukow-slope-fromm-advection.json; consistent_order_p on "
            "barsukow-slope-fromm-advection.json only"]
