"""The workshop paper papers/workshop-formalization-bottleneck prints no number typed by hand.

Its numbers.tex holds only \\pnset lines copied byte for byte from the long manuscript's numbers.tex (same key,
value and source), one for every key its .tex files print with \\rn or \\rv, and nothing else; the generated
inputs it copies from the long manuscript are unchanged copies. sync_numbers.py regenerates all of them.
"""
from __future__ import annotations

import hashlib
import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "papers" / "workshop-formalization-bottleneck"
LONG = ROOT / "papers" / "scheme-claims"


def _sync():
    spec = importlib.util.spec_from_file_location("workshop_formalization_sync_numbers", PAPER / "sync_numbers.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def test_every_line_is_a_pnset_line_of_the_long_paper():
    long_lines = set(_lines(LONG / "numbers.tex"))
    ours = _lines(PAPER / "numbers.tex")
    assert ours, "numbers.tex is empty"
    for line in ours:
        assert line.startswith("\\pnset{"), f"not a \\pnset line: {line!r}"
        assert line in long_lines, f"differs from the long paper's numbers.tex: {line!r}"


def test_every_used_key_is_set_and_no_other():
    sync = _sync()
    used = sync.used_keys()
    assert used, "main.tex prints no generated number"
    keys = [re.match(r"\\pnset\{([^}]+)\}", line).group(1) for line in _lines(PAPER / "numbers.tex")]
    assert len(keys) == len(set(keys)), "a key is set twice"
    missing = sorted(used - set(keys))
    assert not missing, f"keys used but not in numbers.tex: {missing}"
    unused = sorted(set(keys) - used)
    assert not unused, f"keys in numbers.tex that no .tex file uses: {unused}"


def test_numbers_and_copied_inputs_are_what_sync_numbers_writes():
    sync = _sync()
    for path, text in sync.expected().items():
        assert path.read_text(encoding="utf-8") == text, f"{path.name} is out of date: run sync_numbers.py"


def test_no_number_is_typed_into_a_macro_by_hand():
    # \rn and \rv take a key; a literal value in their place would bypass numbers.tex.
    text = (PAPER / "main.tex").read_text(encoding="utf-8").split("\\begin{document}", 1)[1]
    for key in re.findall(r"\\r[nv]\{([^}]*)\}", text):
        assert re.fullmatch(r"[A-Za-z0-9.]+", key) and re.search(r"[A-Za-z]", key), f"not a key: {key!r}"


def test_rule_baseline_is_reported_from_its_result_in_the_appendix():
    # The rule-based baseline (benchmark/p2_baseline): the paper no longer says there is none; its R6
    # numbers and the "conservative" sentence id come from numbers.tex (paper_numbers.py::p2_baseline reads the
    # report.txt the result entry pins), and the paragraph is in the appendix, not the body.
    flat = " ".join((PAPER / "main.tex").read_text(encoding="utf-8").split())
    assert "no non-model baseline" not in flat and "or non-model baseline" not in flat
    # its rules came from a model session, so the paper calls it model-free at run time only, never "non-model"
    assert "non-model" not in flat
    assert ("a rule-based (model-free at run time) baseline was built but is too weak to separate the language's limit from "
            "reader error.") in flat
    assert "Missing: a baseline strong enough to compare against (the rule baseline is underpowered)" in flat
    body, appendix = flat.split("\\appendix", 1)
    assert "there is no human baseline, and the rule one (model-free at run time)" in appendix
    assert "\\ref{app:rulebaseline}" in appendix
    para = appendix.split("\\label{app:rulebaseline}", 1)[1].split("\\subsection", 1)[0]
    assert ("The rules were written by a model session that was given no evaluation sentence except the few the "
            "reading policy quotes as examples, which are left out of every count; the translator that ran is "
            "model-free.") in para
    keys = ("p2base.of", "p2base.stated", "p2base.floor", "p2base.trap.id")
    for key in keys:
        assert "\\rn{" + key + "}" in para and key not in body, key
    v = dict(re.match(r"\\pnset\{([^}]+)\}\{(.*)\}\{", line).groups() for line in _lines(PAPER / "numbers.tex"))
    stated, of, floor = int(v["p2base.stated"]), int(v["p2base.of"]), int(v["p2base.floor"].removesuffix("\\%"))
    assert stated / of < floor / 100
    # the result entry pins the report the numbers come from, and says the same numbers and names the same sentence
    entry = " ".join((ROOT / "benchmark" / "prereg" / "20261211T081307Z-paper2-nonmodel-baseline-result.md")
                     .read_text(encoding="utf-8").split())
    report = ROOT / "benchmark" / "p2_baseline" / "eval" / "report.txt"
    digest = hashlib.sha256(report.read_bytes()).hexdigest()
    assert f"`benchmark/p2_baseline/eval/report.txt` ({digest}," in entry
    assert f"R6 is not met (rate A {stated}/{of} = {100 * stated / of:.1f}% on dev, under the {floor}% floor" in entry
    trap = v["p2base.trap.id"].replace("\\_\\allowbreak{}", "_")
    assert f"The source's \"conservative\" in {trap} means an entropy is conserved" in entry
