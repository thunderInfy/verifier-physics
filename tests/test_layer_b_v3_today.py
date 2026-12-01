"""Set 3 under today's rows (benchmark/later_readings/LAYER_B_V3_TODAY.md): a diagnostic, not the record.

The page is what its generator gives from the committed readings of the re-read of set 3 and the layer B of the
working tree, and it says at the top that it is not the record. Counts only; no checker runs."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("layer_b_v3_today", ROOT / "benchmark/later_readings/layer_b_v3_today.py")
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)


def test_the_page_is_what_the_generator_gives():
    assert T.PAGE.read_text() == T.page(), "run benchmark/later_readings/layer_b_v3_today.py --write"


def test_the_page_says_it_is_a_diagnostic_and_names_the_record():
    head = T.PAGE.read_text().split("## Inputs")[0]
    assert "diagnostic, not the record of set 3" in head and "RESULTS_v3.md" in head
    assert "No row was or will be changed because of it" in head


def test_the_counts_add_up_and_the_record_is_untouched():
    B = T.layer_b()
    total = 0
    for r, path in T.READINGS.items():
        g = T.count(B, path)
        given = sum(g["kinds"].values())
        assert given == sum(g["rows"].values())
        assert given + sum(g["why"].values()) == g["claims"]
        assert sum(g["no_row"].values()) == g["why"]["no_row"]
        assert T.at_record(T.COPIES[r])["kind"] == 0           # the record: no claim had a kind
        total += g["claims"]
    assert total == 151
