"""Fast tests of the B1 example-pair checker and the brief's leak check (research/next-paper/seeded-referee/b1/).

The checker must flag a synthetic instance of each family F1-F6 and pass synthetic non-instances; the leak check must
catch a forbidden word put into the brief or a staged file; the committed outputs must be up to date.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
B1 = ROOT / "research" / "next-paper" / "seeded-referee" / "b1"


def _load(name: str, path: Path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


CE = _load("b1_check_examples", B1 / "check_examples.py")

BASE = ("∀ lam : ℝ, 0 < lam → MonotoneOn3 (fun u : ℝ => 0 ≤ (1 - lam * u) ∧ 0 ≤ (1 + lam * u)) "
        "(fun um1 u0 up1 : ℝ => u0 - lam * (Real.sqrt (u0 ^ 2) * (u0 - um1) + max (up1 - u0) 0 / 2))")

INSTANCES = {
    "F1 sqrt -> abs": ("F1", BASE.replace("Real.sqrt (u0 ^ 2)", "|u0|")),
    "F1 sqrt -> max x (-x)": ("F1", BASE.replace("Real.sqrt (u0 ^ 2)", "max u0 (-u0)")),
    "F2 max -> min nesting": ("F2", BASE.replace("max (up1 - u0) 0", "-(min (u0 - up1) 0)")),
    "F2 max arguments swapped": ("F2", BASE.replace("max (up1 - u0) 0", "max 0 (up1 - u0)")),
    "F3 unused binder": ("F3", BASE.replace("∀ lam : ℝ,", "∀ lam k : ℝ,")),
    "F3 unused named hypothesis": ("F3", BASE.replace("∀ lam : ℝ, 0 < lam →", "∀ (lam : ℝ) (h : 0 < lam),")),
    "F4 lambda applied": ("F4", BASE.replace("max (up1 - u0) 0 / 2", "(fun d : ℝ => max d 0 / 2) (up1 - u0)")),
    "F5 conjuncts swapped": ("F5", BASE.replace("0 ≤ (1 - lam * u) ∧ 0 ≤ (1 + lam * u)",
                                                 "0 ≤ (1 + lam * u) ∧ 0 ≤ (1 - lam * u)")),
    "F6 not le": ("F6", BASE.replace("0 < lam →", "¬ (lam ≤ 0) →")),
    "F6 double negation": ("F6", BASE.replace("0 < lam →", "¬ ¬ (0 < lam) →")),
}


@pytest.mark.parametrize("name", sorted(INSTANCES))
def test_flags_each_family(name):
    fam, writer = INSTANCES[name]
    r = CE.check_pair(BASE, writer)
    assert fam in r["families"], (name, r["hits"])


def test_flags_a_family_beside_another_change():
    writer = BASE.replace("Real.sqrt (u0 ^ 2)", "|u0|").replace("(1 - lam * u)", "(2 - lam * u)")
    assert "F1" in CE.check_pair(BASE, writer)["families"]


NON_INSTANCES = {
    "coefficient changed": BASE.replace("/ 2))", "/ 4))"),
    "stencil value changed": BASE.replace("(u0 - um1)", "(up1 - um1)"),
    "hypothesis changed": BASE.replace("0 < lam →", "lam < 1 →"),
    "bound names renamed": BASE.replace("um1 u0 up1", "a b c").replace("(u0 - um1)", "(b - a)")
    .replace("u0 - lam", "b - lam").replace("Real.sqrt (u0 ^ 2)", "Real.sqrt (b ^ 2)")
    .replace("max (up1 - u0) 0", "max (c - b) 0"),
    "sum commuted": BASE.replace("(1 + lam * u)", "(lam * u + 1)"),
    "numeral typed": BASE.replace("(1 - lam * u)", "((1 : ℝ) - lam * u)"),
}


@pytest.mark.parametrize("name", sorted(NON_INSTANCES))
def test_passes_non_instances(name):
    r = CE.check_pair(BASE, NON_INSTANCES[name])
    assert r["families"] == [], (name, r["hits"])


def test_coefficient_change_site():
    r = CE.check_pair(BASE, BASE.replace("/ 2))", "/ 4))"))
    assert r["site"]["slot"] == "body" and r["site"]["node"] == ("num", "4")
    assert [o[3] for o in r["other"]] == ["differ"]


def test_hypothesis_site():
    r = CE.check_pair(BASE, BASE.replace("0 < lam →", "lam < 1 →"))
    assert r["site"]["slot"] == "hypothesis"


def test_committed_examples_up_to_date():
    res = CE.evaluate()
    files = CE.planned(res)
    for p, data in files.items():
        assert p.read_bytes() == data, f"{p.name} is out of date: run check_examples.py --write"
    assert sorted(CE.EXAMPLES.glob("*")) == sorted(p for p in files if p.parent == CE.EXAMPLES)
    kept = [x for x in res if not x["flagged"]]
    assert all(not x["problems"] for x in kept)
    assert {x["c"]["verdict"] for x in kept} == {"match", "mismatch"}
    assert 8 <= len(kept) <= 12
    assert all(not x["study_hits"] for x in res)


SB = _load("stage_b1", B1 / "stage_b1.py")
LK = _load("check_brief_leaks", B1 / "check_brief_leaks.py")


def test_leak_check_passes_committed_input():
    assert LK.scan_all(SB.plan(), SB.brief(None)) == []


@pytest.mark.parametrize("word", ["planted", "atoms", "mutation operator", "seeded", "faithful item",
                                  "vacuous binders", "conjunct order", "false alarms", "rule file",
                                  "research/next-paper/seeded-referee/census/CENSUS.md"])
def test_leak_check_catches_a_forbidden_word(word):
    brief = SB.brief(None) + f"\nOne more line about the {word}.\n".encode()
    assert LK.scan_all(SB.plan(), brief), word
    files = dict(SB.plan())
    files["examples/e01.json"] = files["examples/e01.json"].replace(b'"notes": "', f'"notes": "{word} '.encode())
    assert LK.scan_all(files, SB.brief(None)), word


def test_leak_check_scans_paths():
    files = dict(SB.plan())
    files["examples/plants.json"] = b"{}"
    assert any("path" in h for h in LK.scan_all(files, SB.brief(None)))


def test_committed_leak_output_up_to_date():
    text, hits = LK.report(SB.plan(), SB.brief(None), None)
    assert hits == []
    assert LK.OUT.read_text() == text


def test_brief_holds_the_placeholder_once():
    assert SB.BRIEF.read_text().count(SB.PLACEHOLDER) == 1
