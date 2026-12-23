"""The generator, the third reader and the judge of research/next-paper/unseen-fluxes. No Lean: the plants start from
answers of the tool recorded in the committed trial."""

import concurrent.futures
import json
import subprocess
import sys
from fractions import Fraction as Q
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parent.parent / "research/next-paper/unseen-fluxes"
sys.path.insert(0, str(FOLDER))
import generate  # noqa: E402
import judge  # noqa: E402
import plants  # noqa: E402
import third_reader  # noqa: E402

TRIAL = FOLDER / "trial"


# ---------------------------------------------------------------- the third reader

@pytest.mark.parametrize("text, state, want", [
    ("uL^2/2", (3, 0), Q(9, 2)), ("-uL^2", (3, 0), Q(-9)), ("(2^3)^2/2^6", (0, 0), Q(1)), ("uL - uR - 1", (1, 1), Q(-1)),
    ("uL/2/2*uR", (1, 4), Q(1)), ("uL^-1", (4, 0), Q(1, 4)), ("+uL*-uR", (2, 3), Q(-6)), ("1e-1*uL", (1, 0), Q(1, 10)),
    ("0.1 + .2 + 3.", (0, 0), Q(33, 10)), ("0.05*uL", (1, 0), Q(1, 20)), ("max(uL, uR, 0)", (-1, -2), Q(0)),
    ("min(uL,uR)", (-1, -2), Q(-2)), ("abs(uL)", (-3, 0), Q(3)), ("sqrt(uL^2)", (Q(-3, 7), 0), Q(3, 7)),
    ("0.1234567890123456789", (0, 0), Q(1234567890123456789, 10 ** 19))])
def test_third_reader_values(text, state, want):
    assert third_reader.value(third_reader.read(text), tuple(map(Q, state))) == want


@pytest.mark.parametrize("text", [
    "", "uL +", "u*uR", "sin(uL)", "max(uL)", "abs(uL, uR)", "uL^uR", "uL^0.5", "uL^(1/2)", "uL^65", "2^3^2", "uL // 2", "uL % 2",
    "uL if uR else 0", "uL < uR", "max(*uL)", "max(uL, key=uR)", "uL.real", "[uL]", "'a'", "True", "1j", "0x10", "1_000",
    "2uL", "uL # note", "uL\n+uR", "x := uL", "lambda: 0", "__import__('os')", "\u00b5L", "1e999", "(" * 400 + "uL" + ")" * 400,
    None, 3, ["uL"]])
def test_third_reader_refuses(text):
    with pytest.raises(third_reader.Refused):
        third_reader.read(text)


@pytest.mark.parametrize("text", ["sqrt(2)", "sqrt(-1)", "1/(uL - uR)", "(uL - uR)^-1"])
def test_third_reader_has_no_value(text):
    with pytest.raises(third_reader.NoValue):
        third_reader.value(third_reader.read(text), (Q(1), Q(1)))


def test_third_reader_is_independent():
    source = (FOLDER / "third_reader.py").read_text()
    imports = [line for line in source.splitlines() if line.startswith(("import", "from"))]
    assert imports == ["import ast", "import math", "import re", "import warnings", "from fractions import Fraction"]


# ---------------------------------------------------------------- the generator

@pytest.fixture(scope="module")
def trial_rows():
    return {seed: generate.generate(seed, 8, 20) for seed in ("trial-1", "trial-2")}


def test_same_seed_same_bytes(trial_rows):
    assert json.dumps(trial_rows["trial-1"], indent=1) + "\n" == (TRIAL / "input.json").read_text()
    assert trial_rows["trial-1"] != trial_rows["trial-2"]


@pytest.mark.parametrize("seed", ["trial-1", "trial-2"])
def test_kinds_and_their_promises(trial_rows, seed):
    rows = trial_rows[seed]
    for size in generate.SIZES:
        kinds = [r["kind"] for r in rows if r["size"] == size and r["kind"] != "I"]
        both = kinds.count("M") + kinds.count("S")
        assert len(kinds) == 8 and 2 * both >= 8 and 3 * kinds.count("S") >= both
    assert sum(r["kind"] == "I" for r in rows) == 20
    for r in rows:
        tree = third_reader.read(r["flux"])
        if r["kind"] == "I":
            u = Q(r["fails_at"])
            assert third_reader.value(tree, (u, u)) != u * u / 2
        else:
            assert generate.fault(r["flux"]) is None
            k = Q(7, 3)                                             # homogeneous of degree 2
            assert all(third_reader.value(tree, (k * a, k * b)) == k * k * third_reader.value(tree, (a, b))
                       for a, b in generate.CHECK)
        if r["kind"] in "MS":
            generate.check_monotone(r["flux"])
        if r["kind"] == "S":
            assert "abs" not in r["flux"]


SPLIT = "max(uL,0)^2/2 + min(uR,0)^2/2"


@pytest.mark.parametrize("text", [f"{SPLIT} + (uL-uR)*{a}" for a in ("max(uL,0)", "abs(uL)", "abs(uR)", "abs(uL+uR)")]
                         + ["uL^2/4 + uR^2/4", f"{SPLIT} + max(uR-uL,0)^2"])
def test_grid_check_rejects_a_flux_that_is_not_monotone(text):
    with pytest.raises(generate.Bad):
        generate.check_monotone(text)


def test_the_known_bad_block():
    tree = third_reader.read(f"{SPLIT} + (uL-uR)*max(uL,0)")
    assert [third_reader.value(tree, (Q(a), Q(1, 2))) for a in ("0", "1/4")] == [0, Q(-1, 32)]


@pytest.mark.parametrize("name", [*generate.FLUXES, *generate.BLOCKS, *generate.SQUARE_BLOCKS])
def test_every_block_alone(name):
    """Each block on the grid by itself, and the README has an argument for it."""
    tree = (generate.FLUXES | generate.BLOCKS | generate.SQUARE_BLOCKS)[name]
    text = generate.plain(tree)
    generate.check_monotone(text)
    diagonal = [third_reader.value(third_reader.read(text), (u, u)) for u in generate.GRID]
    assert diagonal == [u * u / 2 if name in generate.FLUXES else 0 for u in generate.GRID]
    assert f"**{name}**" in (FOLDER / "README.md").read_text()


def test_a_bad_string_stops_the_generator(monkeypatch):
    bad = generate.jump(generate.pos(generate.L))
    monkeypatch.setattr(generate, "BLOCKS", {"bad": generate.add((6, bad))})
    monkeypatch.setattr(generate, "SQUARE_BLOCKS", {"bad": generate.add((6, bad))})
    with pytest.raises(generate.Bad):
        generate.generate("trial-1", 8, 0)


# ---------------------------------------------------------------- the judge

@pytest.fixture(scope="module")
def planted():
    """Every plant on three short strings, one of kind S where the plant allows it: {plant: [(string, verdict)]}."""
    found = plants.records([TRIAL, TRIAL / "plants"])
    jobs = [(name, r) for name in plants.PLANTS for r in plants.choose(name, found, 3)]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        verdicts = list(pool.map(lambda job: plants.examine(job[1]), jobs))
    return {name: [(r, v) for (n, r), v in zip(jobs, verdicts) if n == name] for name in plants.PLANTS}


@pytest.mark.parametrize("name", plants.PLANTS)
def test_plant_is_caught(planted, name):
    kinds = [r["row"]["kind"] for r, _ in planted[name]]
    assert len(kinds) == 3 and ("S" in kinds or name == "certified though inconsistent")
    assert [r["row"]["flux"] for r, v in planted[name] if not v["contradictions"]] == []


def test_without_a_plant_there_is_no_contradiction():
    found = plants.records([TRIAL / "plants"])
    assert len(found) == 3
    assert [plants.examine(r)["contradictions"] for r in found] == [[], [], []]


def test_undecided_is_never_agreement():
    row = {"flux": SPLIT, "kind": "S"}
    for answer in ("undecided", "timeout"):
        out, bad = judge.sharpness(row["flux"], Q(1), lambda flux, c: answer)
        assert out["result"].startswith("not decided by Python") and not bad
    out, bad = judge.sharpness(row["flux"], Q(1), lambda flux, c: "undecided" if c == 1 else "refuted")
    assert out["result"].startswith("not decided by Python") and not bad
    out, bad = judge.sharpness(row["flux"], Q(2), lambda flux, c: "undecided")
    assert out["result"] == "contradiction" and "a decreasing pair at the bound R = 2" in bad[0]


def test_step_eleven_tenths_and_certificate_above():
    asked = {Q(1): "verified", Q(101, 100): "undecided", Q(11, 10): "refuted"}
    assert judge.sharpness(SPLIT, Q(1), lambda f, c: asked[c])[0]["result"] == "confirmed at 11/10 R"
    asked[Q(11, 10)] = "verified"
    assert judge.sharpness(SPLIT, Q(1), lambda f, c: asked[c])[1]


def test_pair_search_on_known_radii():
    for flux, R in ((SPLIT, Q(1)), ("(uL^2+uR^2)/4 + (uL-uR)*max(abs(uL),abs(uR))/2", Q(1, 3))):
        tree = third_reader.read(flux)
        assert judge.decreasing_pair(tree, R) is None
        assert judge.decreasing_pair(tree, R * Q(101, 100))
    assert judge.decreasing_pair(third_reader.read("(uL^2+uR^2)/4"), Q(1, 100))          # R = 0


@pytest.mark.parametrize("code, output, outcome", [
    (3, "MALFORMED: spec.json: a reason", "malformed"), (3, "NOT CHECKED: spec.json: a reason", "not checked"),
    (1, "Traceback", "crash"), (0, "{}", "crash"),
    (5, '{"sharp_cfl_bound": {"error": "THE TWO ROUTES DISAGREE"}}', "disagreement"),
    (0, '{"sharp_cfl_bound": {"decided_by": "the verified Lean program", "sharp_bound": "1/3", "lean": ""}}', "certified"),
    (0, '{"sharp_cfl_bound": {"lean": "Lean gave no usable answer (x)"}}', "no usable answer"),
    (0, '{"sharp_cfl_bound": {"lean": "the Lean program could not read the file: x"}}', "refused")])
def test_outcomes(code, output, outcome):
    assert judge.classify(code, output)["outcome"] == outcome


def test_disagreement_of_the_two_routes_is_a_contradiction():
    answer = {"outcome": "disagreement", "reason": "THE TWO ROUTES DISAGREE"}
    assert judge.examine({"flux": SPLIT}, answer, "")["contradictions"]


def test_third_reader_refusal_is_its_own_column():
    out, bad = judge.readings("(uL)", "read var 0")
    assert out["third_reader"].startswith("compared at") and not bad
    out, bad = judge.readings("abs(uL)^66", "read pow 66 sqrt pow 2 var 0")
    assert out["third_reader"].startswith("refuses: a power") and not bad


def test_summary_of_the_trial():
    rows = json.loads((TRIAL / "input.json").read_text())
    found = judge.recorded(TRIAL, rows)
    text = judge.summary(rows, found, "B")
    assert text == (TRIAL / "summary.txt").read_text()
    assert text.startswith("NO CONTRADICTION FOUND") and "no evidence of coverage" in text
    planted = [found[0] | {"judged": found[0]["judged"] | {"contradictions": ["planted"]}}, *found[1:]]
    assert judge.summary(rows, planted, "B").startswith("FAIL: 1 contradictions")
    short = judge.summary(rows, [None, *found[1:]], "A")
    assert short.startswith("NOT FINISHED") and "missing: B001" in short and "in uL and uR alone" in short


def test_results_of_another_input_are_refused(tmp_path):
    (tmp_path / "results").mkdir()
    judge.save(judge.path_of(tmp_path, 0), {"row": {"flux": "uL"}})
    assert judge.recorded(tmp_path, [{"flux": "uL"}, {"flux": "uR"}])[1] is None
    with pytest.raises(SystemExit):
        judge.recorded(tmp_path, [{"flux": "uR"}])


def test_time_limit_stops_the_command(tmp_path):
    answer = judge.run_tool("uL", tmp_path, tmp_path, limit=0)
    assert answer["outcome"] == "timeout"


def test_exact_python_in_its_own_process():
    p = subprocess.run([sys.executable, str(FOLDER / "judge.py"), "decide", "2"], input=SPLIT, capture_output=True, text=True)
    assert p.stdout.strip() == "refuted"
