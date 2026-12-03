"""The literal rule of benchmark/artifact_harvest/round1/default_kind_fortran.py (EXPLORATORY count)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "default_kind_fortran", ROOT / "benchmark" / "artifact_harvest" / "round1" / "default_kind_fortran.py")
DK = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(DK)


def test_default_kind_literals():
    f = DK.default_kind_literals
    assert f("0.1") == ["0.1"]
    assert f("real(0.1, kind=dp)") == ["0.1"]
    assert f("1.5e-3") == ["1.5e-3"]
    assert f("1.") == ["1."]
    assert f(".5") == [".5"]
    assert f("1.5E3") == ["1.5E3"]
    for text in ("0.1_dp", "0.1_wp", "0.1_rk", "0.1_8", "0.1_real64", "1.d0", "0.1D0", "1d-3", "1", "-3", "x1", "a_1"):
        assert f(text) == [], text
    assert f("1.0_dp/3.0") == ["3.0"]
    assert f("-0.5*dt") == ["0.5"]


def test_note_and_heading_verbatim():
    assert DK.HEADING == "intended table, not what the code computes"
    assert DK.NOTE == ("the code computes the single-precision value; the relative difference (~1e-8 for 0.1) is "
                       "inside the S=6 box, may fall outside at S=10")
