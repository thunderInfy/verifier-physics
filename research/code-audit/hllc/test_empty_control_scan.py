"""`empty_control_scan.py` on one estimator of ours with a path that is empty over the reals and that only the scan hits."""
import json
import os
import sys

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import empty_control_scan as ecs  # noqa: E402
import own_estimates as own  # noqa: E402
import scan  # noqa: E402
import wiring as w  # noqa: E402
sys.path[:] = before

# (pl + pr) - pr > pl holds only through rounding. The other conditions keep the ordinary states away.
TURNED = ("  if (pl < pr && pr < 1.000001f * pl && ur - ul > 0.7310f * (al + ar) && ur - ul < 0.7311f * (al + ar) && (pl + pr) - pr > pl)\n"
          "    right = right + al;")


@pytest.fixture
def file(tmp_path, monkeypatch):
    monkeypatch.setattr(scan, "QUIET", 15)
    return str(own.solver(tmp_path / "s", own.c_file("min/max", ("/* before S* */", TURNED))))


def test_a_path_taken_through_rounding_is_explained(file, tmp_path, capsys):
    out = tmp_path / "rows.json"
    assert ecs.main([file, "--direction", "0", "--out", str(out)]) == 0
    said, (x,) = capsys.readouterr().out, json.loads(out.read_text())
    print(said)
    assert x["empty"] and x["rows"] and all(r["explained by rounding"] for r in x["rows"])
    assert {r["path"] for r in x["rows"]} == set(x["empty"])
    for r in x["rows"]:                                            # in exact arithmetic the two sides are equal
        assert r["relative difference"] == 0 and all(c.startswith("rounding: ((pl + pr) - pr) > pl") for c in r["conditions"])
    assert "0 unexplained" in said and "keeps at most 2 states for a path" in said


def test_a_wrong_prover_is_unexplained(file, monkeypatch, capsys):
    """A prover that calls every path empty: the paths that exact states take are UNEXPLAINED, and the exit code is 1."""
    monkeypatch.setattr(w, "_no_state", lambda *a, **k: True)
    assert ecs.main([file, "--direction", "0"]) == 1
    said = capsys.readouterr().out
    assert "UNEXPLAINED" in said and "THE PROVER IS WRONG" in said


def test_only_a_condition_that_rounding_turned_explains(monkeypatch):
    """An undefined formula alone does not, nor two numbers that are not told apart."""
    S = {"est": [{"pre": [], "paths": [{}]}]}
    for row, good in ((("rounding", "a > b", 1, 2), True), (("undefined", "a > b", "root", None), False),
                      (("not decided with 60 digits", "a > b", 1, 1), False)):
        monkeypatch.setattr(ecs.ec, "explain", lambda *a, row=row: [row])
        assert ecs.why_not(S, 0, {})[0] is good
