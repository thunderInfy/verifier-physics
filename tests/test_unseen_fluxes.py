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
PATH = sys.path[:]
sys.path.insert(0, str(FOLDER))
import generate  # noqa: E402
import judge  # noqa: E402
import plants  # noqa: E402
import third_reader  # noqa: E402
sys.path[:] = PATH  # judge.py puts tools/ first; left there, tools/mutate.py would hide another test's `mutate`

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

@pytest.mark.parametrize("name", plants.PLANTS)
def test_plant_is_caught(name):
    """Every plant on three short strings, one of kind S where the plant allows it. Each test is on its own, so that they
    can be run side by side."""
    chosen = plants.choose(name, plants.records([TRIAL, TRIAL / "plants"]), 3)
    kinds = [r["row"]["kind"] for r in chosen]
    assert len(kinds) == 3 and ("S" in kinds or name == "certified though inconsistent")
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        verdicts = list(pool.map(plants.examine, chosen))
    assert [r["row"]["flux"] for r, v in zip(chosen, verdicts) if not v["contradictions"]] == []


def test_without_a_plant_there_is_no_contradiction():
    found = plants.records([TRIAL / "plants"])
    assert len(found) == 6
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        assert [v["contradictions"] for v in pool.map(plants.examine, found)] == [[]] * 6


def halves(R, asked):
    """`sharpness` on the flux SPLIT, whose sharp R is 1, with these answers in place of exact Python."""
    out, bad = judge.sharpness(SPLIT, R, lambda flux, c: asked(c) if callable(asked) else asked)
    return out.get("monotone_at_R"), out["pair_above_R"], bad, out


@pytest.mark.parametrize("answer", ["undecided", "timeout", "crash: Traceback"])
def test_no_answer_of_python_is_never_agreement(answer):
    a, b, bad, out = halves(Q(1), answer)
    assert (a, b, bad) == ("nobody", {"pair search": "101/100"}, [])
    assert out["crashes"] == ({"at R": "Traceback", "101/100 R": "Traceback", "11/10 R": "Traceback"} if "crash" in answer else {})
    a, b, bad, _ = halves(Q(1), lambda c: answer if c == 1 else "refuted")
    assert (a, b, bad) == ("nobody", {"exact Python": "101/100"}, [])                    # one half does not give the other
    a, b, bad, _ = halves(Q(2), answer)
    assert "a decreasing pair at the bound R = 2" in bad[0]
    assert halves(Q(1, 2), answer)[1] == {}                                              # nobody: there is no pair


def test_step_eleven_tenths_and_certificate_above():
    asked = {Q(1): "verified", Q(101, 100): "undecided", Q(11, 10): "refuted"}
    assert halves(Q(1), asked.get)[:3] == ("exact Python", {"pair search": "101/100", "exact Python": "11/10"}, [])
    asked[Q(11, 10)] = "verified"
    assert halves(Q(1), asked.get)[2]


def test_R_zero_has_one_half():
    out, bad = judge.sharpness("(uL^2+uR^2)/4", Q(0), lambda f, c: "undecided")
    assert "monotone_at_R" not in out and out["pair_above_R"] == {"pair search": "1/100"} and not bad


def test_a_crash_of_exact_python_is_a_crash():
    """The reader of the command raises on this string, so the process ends with a traceback."""
    said = judge.python_decides("uL +* uR", Q(1))
    assert said.startswith("crash: ") and "Error" in said and len(said) <= 307
    assert judge.python_decides(SPLIT, Q(2)) == "refuted"


BEYOND = f"{SPLIT} + max(max(uL,uR)-3,0)"                           # consistent for u <= 3 and not beyond


def test_inconsistent_is_cleared_only_by_a_printed_u():
    said = {"outcome": "inconsistent", "reason": "x"}
    lean = "refused, not needed here"
    assert len(judge.WIDE) >= 200 and judge.WIDE[:9] == judge.DIAGONAL
    found = judge.examine({"flux": BEYOND}, said, lean)
    u = Q(found["consistency"]["fails_at"])
    tree = third_reader.read(BEYOND)
    assert third_reader.value(tree, (u, u)) != u * u / 2 and found["consistency"]["only_on_the_wide_list"]
    assert all(third_reader.value(tree, (v, v)) == v * v / 2 for v in judge.DIAGONAL)
    assert not [c for c in found["contradictions"] if "inconsistent" in c]
    held = judge.examine({"flux": SPLIT}, said, lean)["contradictions"]
    assert f"called inconsistent, but no failing u found among {len(judge.WIDE)}" in held
    assert "called consistent, but F(u, u) != u^2/2 at u = " + str(u) in judge.examine(
        {"flux": BEYOND}, {"outcome": "certified", "R": "1", "reason": ""}, lean, lambda f, c: "undecided")["contradictions"]


@pytest.mark.parametrize("kind, answer, wrong", [
    ("F", {"outcome": "inconsistent"}, True), ("M", {"outcome": "inconsistent"}, True), ("I", {"outcome": "inconsistent"}, False),
    ("F", {"outcome": "certified", "R": "0"}, False), ("M", {"outcome": "certified", "R": "0"}, True)])
def test_what_the_kind_promises(kind, answer, wrong):
    flux = SPLIT + (" + uL" if kind == "I" else "")
    found = judge.examine({"flux": flux, "kind": kind}, answer | {"reason": ""}, "", lambda f, c: "undecided")
    assert any("by construction" in c for c in found["contradictions"]) == wrong


def test_pair_search_on_known_radii():
    for flux, R in ((SPLIT, Q(1)), ("(uL^2+uR^2)/4 + (uL-uR)*max(abs(uL),abs(uR))/2", Q(1, 3))):
        tree = third_reader.read(flux)
        assert judge.decreasing_pair(tree, R) is None
        assert judge.decreasing_pair(tree, R * Q(101, 100))
    assert judge.decreasing_pair(third_reader.read("(uL^2+uR^2)/4"), Q(1, 100))          # R = 0


@pytest.mark.parametrize("code, output, outcome", [
    (3, '{"file": "spec.json", "refused": "MALFORMED", "reason": "x"}', "malformed"),
    (3, '{"file": "spec.json", "refused": "NOT CHECKED", "reason": "x"}', "not checked"),
    (1, "Traceback", "crash"), (0, "{}", "crash"), (3, "[]", "crash"), (3, "not a scheme spec", "crash"),
    (3, '{"refused": "SOMETHING NEW", "reason": "x"}', "crash"),
    (5, '{"sharp_cfl_bound": {"error": "THE TWO ROUTES DISAGREE"}}', "disagreement"),
    (0, '{"sharp_cfl_bound": {"decided_by": "the verified Lean program", "sharp_bound": "1/3", "lean": ""}}', "certified"),
    (0, '{"sharp_cfl_bound": {"lean": "Lean gave no usable answer (x)"}}', "no usable answer"),
    (0, '{"sharp_cfl_bound": {"lean": "the Lean program could not read the file: x"}}', "refused")])
def test_outcomes(code, output, outcome):
    assert judge.classify(code, output)["outcome"] == outcome


def test_outcomes_of_the_messages_the_tool_prints_now(tmp_path):
    """Every text the tool can put under "lean", taken from the tool itself, and two files it refuses."""
    explained = {"unsupported": "unsupported", "inconsistent": "inconsistent",
                 **{f"{kind} {code} x": "refused" for kind in ("not-readable", "outside") for code in judge.tool.REASONS}}
    for answer, outcome in explained.items():
        output = json.dumps({"sharp_cfl_bound": {"decided_by": "nobody", "lean": judge.tool.explain(answer)}})
        assert judge.classify(0, output)["outcome"] == outcome, answer
    for flux, outcome in (("uL +* uR", "malformed"), ("(" * 2000 + "uL" + ")" * 2000, "not checked")):
        spec = tmp_path / "spec.json"
        spec.write_text(json.dumps({"name": "x", "pde": {"flux": "u^2/2"}, "scheme": {"numerical_flux": flux}, "claims": {}}))
        p = subprocess.run([sys.executable, "-m", "physverify", str(spec), "--json"], capture_output=True, text=True,
                           cwd=judge.ROOT)
        answer = judge.classify(p.returncode, p.stdout)
        assert answer["outcome"] == outcome and answer["reason"], (flux, p.stdout, p.stderr)


def test_disagreement_of_the_two_routes_is_a_contradiction():
    answer = {"outcome": "disagreement", "reason": "THE TWO ROUTES DISAGREE"}
    assert judge.examine({"flux": SPLIT}, answer, "")["contradictions"]


def test_third_reader_refusal_is_its_own_column():
    out, bad = judge.readings("(uL)", "read var 0")
    assert out["third_reader"].startswith("compared at") and not bad
    out, bad = judge.readings("abs(uL)^66", "read pow 66 sqrt pow 2 var 0")
    assert out["third_reader"].startswith("refuses: a power") and not bad


@pytest.mark.parametrize("flux, outcome, group", [
    ("lam*uR", "malformed", 0), ("uL if uL > 0 else uR", "malformed", 0), ("np.maximum(uL,uR)", "malformed", 0), ("a/sin(uL)", "x", 0),
    ("sin(uL)/uR", "malformed", 1), ("sqrt(uL^2)", "refused", 1), ("uL/sqrt(4)", "refused", 1),
    ("1/uL", "refused", 2), ("uL^2/(1 + abs(uR))", "refused", 2), ("uL/ -uR", "refused", 2), ("uL/2^uR", "refused", 2),
    ("1e-3*uL", "refused", 3), ("uL/-2", "refused", 3), ("uL^2.0", "refused", 3), ("uL^2/2^33", "refused", 3), ("uL/0", "refused", 3),
    ("uL/max(1,2)", "refused", 3), ("uL**(2)", "refused", 3),
    ("2^5*uL", "refused", 3), ("uL^2^3", "refused", 3), ("uL*-2", "refused", 3), ("+2*uL", "refused", 3), ("uL^-1", "refused", 3),
    ("uL/(1-1)", "refused", 3), ("uL^2/2^5", "unsupported", 4), ("(uL - 2)*(-3)", "unsupported", 4), ("uL^6", "refused", 5),
    ("uL*-uR", "refused", 5), ("abs(uL)**3/(3 + 2**5)", "timeout", 5),
    ("abs(uL+2*uR)/2*uL", "unsupported", 4), ("uL^2/(2*2) + uR/2^3", "unsupported", 4),
    ("uL^2/2*uR", "timeout", 5), ("uL +", "malformed", 5), ("uL^uR", "malformed", 5), ("(1e+uL)", "malformed", 0), (None, "malformed", 5)])
def test_groups_of_strings_without_an_answer(flux, outcome, group):
    assert judge.group_of(flux, outcome) == judge.GROUPS[group]


def test_names_and_functions():
    assert judge.names_and_functions("1e-3*max (uL, 2.5e4) if(uR) else x_1") == ({"uL", "if", "uR", "else", "x_1"}, {"max"})


def test_crashes_stand_out_in_the_summary():
    rows = json.loads((TRIAL / "input.json").read_text())[:3]
    found = judge.recorded(TRIAL, rows)
    fine = judge.summary(rows, found, "B")
    assert "\ncrashes of exact Python: 0 questions" in fine and "\ncrashes and unusable answers of the command: 0" in fine
    found[0]["answer"] = {"outcome": "no usable answer", "reason": "Lean gave no usable answer"} | {
        k: found[0]["answer"][k] for k in ("seconds", "peak_mb")}
    found[1]["judged"]["python"] = {"asked": {"at R": "crash"}, "crashes": {"at R": "RecursionError"}, "own_pairs": {},
                                    "monotone_at_R": "nobody", "pair_above_R": {}}
    text = judge.summary(rows, found, "B")
    assert f"!! crashes and unusable answers of the command: 1\n  {rows[0]['name']}: no usable answer: Lean gave" in text
    assert f"  {rows[1]['name']}: exact Python, at R: RecursionError\n    {rows[1]['flux']}\n" in text


def test_crashed_strings_with_one_name_are_counted_apart():
    rows = json.loads((TRIAL / "input.json").read_text())[:3]
    found = judge.recorded(TRIAL, rows)
    for r in found:
        r["row"]["name"] = "same name"
    for r in found[:2]:
        r["judged"]["python"]["crashes"] = {"at R": "Error", "101/100 R": "Error"}
    assert "\n!! crashes of exact Python: 4 questions, 2 strings\n" in judge.summary(rows, found, "A")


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
