"""The sharp Burgers bound in `python -m physverify SCHEME.json` (tools/sharp_bound.py), without Lean: Lean's answers are
given by hand here, and the recorded real ones are in runs.json and parsers.json in research/next-paper/spec-to-bound."""

import functools
import importlib.util
import json
import re
from pathlib import Path

import pytest

from physverify.__main__ import main as command

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "research/next-paper/spec-to-bound"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tool = load("sharp_bound", ROOT / "tools/sharp_bound.py")
parsers = load("sharp_bound_parsers", FOLDER / "parsers.py")
slopes = load("sharp_bound_slopes", FOLDER / "slopes.py")
real_check = tool.check

RUNS = json.loads((FOLDER / "runs.json").read_text())
SPECS = ROOT / "specs/generated/burgers"
EO, RUSANOV, WIDE, MAX_FORM, MIN_FORM = (str(SPECS / f"{n}.json") for n in (
    "engquist-osher", "rusanov", "broken-rusanov-wide-cfl", "godunov-max-form", "broken-flux-equality-godunov-min-form"))
GOOD = "ANSWER SpecToBound.Run.checked0 certified 1/3 AXIOMS [Classical.choice, Quot.sound, propext]"


@functools.cache
def report(path):
    return real_check(tool.read_spec(path))


@pytest.fixture
def run(monkeypatch, capsys):
    """Run the tool on one file with Lean's answer given (None: Lean is not installed). -> exit code, report, section"""
    def go(path, answer, *args):
        monkeypatch.setattr(tool, "check", lambda spec: report(path))
        if answer is None:
            monkeypatch.setattr(tool.shutil, "which", lambda name: None)
        else:
            monkeypatch.setattr(tool, "not_ready", lambda pkgs: None)
            monkeypatch.setattr(tool, "ask", lambda pkgs, files: ([answer], {}))
        code = tool.main([path, *args])
        out = capsys.readouterr().out
        head = tool.render(tool.read_spec(path), report(path)) + "\n"
        return (code, out) if args else (code, out.startswith(head), out[len(head):])
    return go


@pytest.mark.parametrize("path, answer, bound", [(EO, "certified 1/1", "1"), (RUSANOV, "certified 1/3", "1/3")])
def test_the_lean_answer_comes_first_and_the_report_is_unchanged(run, path, answer, bound):
    code, unchanged, section = run(path, answer)
    assert code == 0 and unchanged
    assert "decided by the verified Lean program" in section and f"sharp bound {bound}, certified" in section
    assert f"claimed bound {bound}: VERIFIED by exact Python, in agreement; it is sharp" in section


def test_json(run):
    code, out = run(EO, "certified 1/1", "--json")
    got = json.loads(out)
    assert code == 0 and got.pop("sharp_cfl_bound")["sharp_bound"] == "1"
    assert got == json.loads(json.dumps({"scheme": tool.read_spec(EO)["name"], **report(EO)}))


@pytest.mark.parametrize("answer, reason", [
    (None, "Lean is not installed"),
    ("unsupported", "its solver does not support this form of the flux"),
    ("outside bare-sqrt", "sqrt of something that is not written as a square"),
    ("outside extra-key update", "a key the reader does not know: update"),
    ("outside exponent-notation", "a number with an exponent, like 1e-3"),
    ("outside division-by-formula", "division by something that is not a constant it can evaluate"),
    ("not-readable syntax", "a formula it cannot parse")])
def test_a_refusal_is_printed_and_python_never_certifies(run, answer, reason):
    code, unchanged, section = run(EO, answer)
    assert code == 0 and unchanged and reason in section
    assert "decided by exact Python" in section and "1 <= sharp bound < 101/100" in section
    assert "certified" not in section


def test_nobody(run):
    code, unchanged, section = run(WIDE, "unsupported")
    assert code == 1 and unchanged and "decided by nobody" in section and "certified" not in section


def test_a_refuted_claim_agrees_with_a_smaller_sharp_bound(run):
    code, unchanged, section = run(WIDE, "certified 1/3")
    assert code == 1 and unchanged and "REFUTED by exact Python, in agreement" in section


@pytest.mark.parametrize("path, answer", [
    (EO, "certified 1/2"),          # Python: monotone at 1
    (WIDE, "certified 1/1"),        # Python: not monotone at the claimed bound
    (EO, "inconsistent"), (EO, "pde-not-burgers")])
def test_a_disagreement_stops_without_a_bound(run, path, answer):
    code, unchanged, section = run(path, answer)
    assert code == 5 and unchanged and "THE TWO ROUTES DISAGREE" in section
    assert "decided by" not in section


def test_a_claim_python_leaves_open_is_judged_by_the_sharp_bound():
    spec = tool.read_spec(RUSANOV)
    rows = {"checks": [{"check": "monotonicity", "status": "UNKNOWN"}, {"check": "consistency", "status": "VERIFIED"}]}
    assert tool.decide(spec, rows, "certified 1/4", None)["claim_fails"]
    assert not tool.decide(spec, rows, "certified 1/3", None)["claim_fails"]


def test_only_a_clean_lean_run_counts():
    ok = {"exit": 0, "output": "Question.lean:9:0: info: " + GOOD}
    assert tool.answers(ok, 1) == ["certified 1/3"]
    assert tool.answers(ok | {"output": GOOD.replace("[", "[\n ").replace(" AXIOMS", "\n  AXIOMS")}, 1) == ["certified 1/3"]
    assert tool.answers(ok | {"exit": 1}, 1) is None
    assert tool.answers(ok | {"exit": None}, 1) is None
    assert tool.answers(ok, 2) is None
    assert tool.answers(ok | {"output": GOOD + "\n" + GOOD}, 1) is None
    assert tool.answers(ok | {"output": GOOD.replace("propext", "sorryAx")}, 1) is None
    assert tool.answers(ok | {"output": GOOD.replace("propext", "Lean.ofReduceBool")}, 1) is None
    assert tool.answers(ok | {"output": ""}, 1) is None


def test_lean_gets_the_bytes_of_the_file():
    raw = Path(EO).read_bytes()
    text = tool.question([(None, raw), ("rusanov", b"{}")])
    first = text[:text.index("def bytes1")]
    cells = re.findall(r"\((\d+), 0x([0-9a-f]+)\)", first)
    assert all(int(n) == len(bytes.fromhex(h)) for n, h in cells)
    assert b"".join(bytes.fromhex(h) for _, h in cells) == raw
    assert 'run (some "rusanov") bytes1' in text and "run none bytes0" in text
    with pytest.raises(AssertionError):
        tool.question([('x") sorry', raw)])


def test_the_command_reaches_the_tool(capsys, tmp_path, monkeypatch):
    monkeypatch.setenv("PATH", str(tmp_path))                                  # no Lean there
    assert command([EO]) == 0
    assert "Lean: Lean is not installed" in capsys.readouterr().out
    assert command([str(ROOT / "specs/burgers.json")]) == 2                     # a file with rows
    assert "give a file with one" in capsys.readouterr().out
    (tmp_path / "neither.json").write_text('{"name": "x"}')
    assert command([str(tmp_path / "neither.json")]) == 3
    assert capsys.readouterr().out.startswith("MALFORMED: ")


def test_another_pde_is_not_asked(capsys, monkeypatch):
    monkeypatch.setattr(tool, "check", lambda spec: {"checks": [], "claims": []})
    monkeypatch.setattr(tool, "ask", None)
    assert tool.main([str(ROOT / "schemes/advection-upwind.json")]) == 0
    assert "not asked for" in capsys.readouterr().out


def test_the_record_is_of_these_lean_files():
    assert RUNS["build"]["stamps"] == tool.stamps()
    for line in RUNS["build"]["axioms"]:
        assert tool.allowed(line[line.index("[") + 1:-1])
    for name in ("SpecToBound.lean", "Controls.lean"):
        assert not re.search(r"\b(sorry|native_decide|axiom)\b", (FOLDER / name).read_text())


def test_the_recorded_answers():
    m = {k: v["answer"] for k, v in RUNS["mutants"].items()}
    assert m["unchanged"] == "certified 1/1" and m["more viscosity"] == "certified 1/6"
    assert (m["inconsistent flux"], m["PDE flux u^2/3"], m["update beside the flux"], m["bare sqrt"]) == (
        "inconsistent", "pde-not-burgers", "outside extra-key update", "outside bare-sqrt")
    assert m["a decimal, 1/4 as 0.25"] == m["a constant divisor, 4 as (2^2)"] == "certified 1/3"
    assert m["a rounded decimal, 0.249"] == "inconsistent"
    # the claimed bounds exact Python verifies are inside Lean's radius, on the strings of the development set
    got = {s["numerical_flux"]: s["answers"] for s in RUNS["coverage"]["strings"]}
    for path, answer in ((EO, "certified 1/1"), (RUSANOV, "certified 1/3"), (MAX_FORM, "certified 1/1"),
                         (MIN_FORM, "inconsistent")):
        assert answer in got[tool.read_spec(path)["scheme"]["numerical_flux"]]


def test_exact_python_agrees_with_the_changed_flux():
    spec = tool.read_spec(RUSANOV)
    flux = spec["scheme"]["numerical_flux"].replace("/4*(uR - uL)", "/2*(uR - uL)")
    at = lambda c: tool.checks.monotonicity(spec | {"scheme": {"numerical_flux": flux},
                                                    "claims": {"monotone_cfl": c}})["status"]
    assert at("1/6") == "VERIFIED" and at("17/100") == "REFUTED"


def test_python_reads_the_formulas_as_the_recorded_lean_reader_did():
    """physverify/expr.py against parsers.json, in exact arithmetic. Lean may refuse what Python reads, not the reverse."""
    record = json.loads(parsers.RECORD.read_text())
    assert record["stamp"] == tool.stamps()["SpecToBound"]
    assert {g: [t for t, _ in rows] for g, rows in record["answers"].items()} == parsers.texts()
    assert not [(t, a) for rows in record["answers"].values() for t, a in rows if parsers.compare(t, a).isupper()]
    kinds = parsers.summary(record)
    assert kinds["generated"]["same tree"] + kinds["generated"]["other tree, same values"] == 500
    refused = {r for k in kinds.values() for r in k["reasons, only Python reads"]}
    assert refused <= set(tool.REASONS)


def test_a_python_failure_is_not_a_refusal(monkeypatch):
    def fail(text):
        raise KeyError(text)
    monkeypatch.setattr(parsers.expr, "parse", fail)
    assert parsers.compare("x", "refused syntax").isupper()


@pytest.mark.parametrize("text, wrong", [
    ("x-y-3", "sub var 0 sub var 1 num 3"), ("-x^2", "pow 2 sub num 0 var 0"), ("x/2*y", "div 2 var 0"),
    ("max(x,y)", "div 2 sub add var 0 var 1 sqrt pow 2 sub var 0 var 1"), ("sqrt(x)", "sqrt var 1"), ("x*z", "var 0")])
def test_the_comparison_sees_a_wrong_reading(text, wrong):
    assert parsers.compare(text, "read " + wrong) == "DIFFERENT VALUE"
    assert parsers.compare("x+*", "read var 0") == "ONLY LEAN READS"
    assert parsers.compare("(x", "read var 0") == "ONLY LEAN READS"
    assert parsers.compare("x/(1-3)", "refused division-by-zero").isupper()
    assert parsers.compare("x/(1-1)", "refused division-by-zero") == "only Python reads"


def test_the_general_theorem_column():
    """Slopes on a small grid stay below the values by hand and grow; both columns of RESULTS.md are the computed ones."""
    table = (FOLDER / "RESULTS.md").read_text().split("| general theorem | our exact limit |\n")[1].split("\n\n")[0]
    cells = {r[1]: r[-3:-1] for r in ([c.strip() for c in line.split("|")] for line in table.splitlines()[1:])}
    names = {"Rusanov, local speed": "Rusanov"}
    for name, (file, *hand) in slopes.BY_HAND.items():
        text = slopes.flux_text(file)
        coarse, fine = slopes.slopes(text, 2), slopes.slopes(text, 4)
        assert all(a < b < h for a, b, h in zip(coarse, fine, hand))
        limit = slopes.exact_limit(text)
        assert limit == 1 / slopes.Fraction(hand[2])
        assert cells.pop(names.get(name, name)) == [str(1 / slopes.Fraction(hand[0] + hand[1])), str(limit)]
    roe = slopes.exact_limit("(uL^2 + uR^2)/4 - sqrt(((uL + uR)/2)^2)*(uR - uL)/2")
    assert cells.pop("Roe without entropy fix (broken twin)") == ["-", str(roe)]
    assert set(map(tuple, cells.values())) == {("-", "-")}


def test_the_slopes_need_a_monotone_flux_and_exact_roots():
    with pytest.raises(ValueError, match="not monotone"):
        slopes.slopes("(uL^2 + uR^2)/4", 2)
    with pytest.raises(ValueError, match="not rational"):
        slopes.slopes("sqrt(uL^2 + 1)", 2)
