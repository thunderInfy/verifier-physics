"""Links 1 to 7 for n particles between walls (`physverify/pipeline_chain.py`), without Lean.

The Lean runs, of the examples, of the wrong chains, C texts and certificates, are in the record of
research/lagrangian-to-code/lean/check_links_chain.py. The tests here compare that record with the files, and check the
derivation, the refusals and the rows."""
import copy
import json
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import chain_c, lean_backend, limits, pipeline as pl, pipeline_chain as pc, schemes
from physverify.expr import diff, parse
from physverify.kernel import qvalue

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "research/lagrangian-to-code"
RECORD = json.loads((DIR / "lean/check_links_chain.json").read_text())
EXAMPLE = json.loads((DIR / "chain-sextic.json").read_text())
NEW = ["stiff", "harmonic"]                # the examples with other coefficients, and with another h
# The certificates that were fixed before, from ChainBoundS.lean, ChainBoundS1.lean and LinksChainS.lean, by H_max: the name for
# N = 32, J, the bound of rho_i, the drift per step over √n, and A, B, C of the rounded bound
FIXED = {"1": ("chainS32", 20, Fraction(1, 2 ** 54), Fraction(3, 2 ** 54), (Fraction(65, 32), Fraction(745, 16), Fraction(425, 32))),
         "2": ("chainS32E1", 35, Fraction(1, 2 ** 52), Fraction(5, 2 ** 52), (Fraction(65, 16), Fraction(1841, 8), Fraction(941, 16)))}
STANDARD = {"propext", "Classical.choice", "Quot.sound"}
PROVED = [pl.VERIFIED] * 7
needs_cc = pytest.mark.skipif(shutil.which("cc") is None, reason="no C compiler (cc) on PATH")


def with_(**change) -> dict:
    return copy.deepcopy(EXAMPLE) | change


def values(**change) -> dict:
    return with_(values=EXAMPLE["values"] | change)


def springs(n=3, **extra) -> list[dict]:
    return [{"between": [j, j + 1], **extra} for j in range(n + 1)]


def derived(n=3, **change) -> pc.Derived:
    return pc.derive(pc.load(values(**change) | {"n": n}))


def example(name: str) -> pc.Derived:
    return pc.derive(pc.load(DIR / f"chain-{name}.json"))


def numbers(a1, a2, a3, h, H_max) -> dict:
    return with_(values={"a1": a1, "a2": a2, "a3": a3, "h": h, "H_max": H_max})


def answer(but=(), ok=True):
    """A stand-in for Lean: `ok` for every theorem, the opposite for those in `but`."""
    def check(items, before, folder):
        good = {i.name: ok != (i.name in but) for i in items}
        return {n: lean_backend.LeanResult(g, set(), "" if g else "error: stand-in") for n, g in good.items()}
    return check


def reads_only(d):
    """A stand-in for Lean that accepts everything, but `reads_back` only if `source` is the C for `d`."""
    def check(items, before, folder):
        return answer(() if pl.literal(pc.c_text(d)) in before else ["reads_back"])(items, before, folder)
    return check


@pytest.fixture
def c_passes(monkeypatch):
    """The C is not compiled: its test passes."""
    monkeypatch.setattr(pc, "c_test", lambda *_: (pl.TESTED, "stand-in", "the starts"))


# --- derivation ---

def test_the_input_has_no_lagrangian_and_no_program():
    assert set(EXAMPLE) == pc.KEYS and EXAMPLE["n"] == 3 and EXAMPLE["values"]["H_max"] == "1"


@pytest.mark.parametrize("n", [1, 2, 3, 5, 8])
def test_lagrangian_equations_and_discrete_lagrangian_by_hand(n):
    """Compared at rational points with the sums written out here: a wall at each end, spring b between b and b + 1."""
    d = derived(n)
    a = {"a1": Fraction(2), "a2": Fraction(3, 5), "a3": Fraction(7, 3)}
    q, v = [Fraction(i * i + 1, i + 2) * (-1) ** i for i in range(n)], [Fraction(3 * i - 4, 5) for i in range(n)]

    def V(q):
        ends = [0, *q, 0]
        return sum(a["a1"] * s ** 2 + a["a2"] * s ** 4 + a["a3"] * s ** 6 for s in (y - x for x, y in zip(ends, ends[1:], strict=False)))

    def force(s):
        return 2 * a["a1"] * s + 4 * a["a2"] * s ** 3 + 6 * a["a3"] * s ** 5
    ends = [0, *q, 0]
    names = d.coordinates
    at = a | dict(zip(names, q, strict=True)) | {f"{x}_dot": y for x, y in zip(names, v, strict=True)}
    kinetic = sum(x * x for x in v) / 2
    assert qvalue(parse(d.lagrangian), at) == kinetic - V(q)
    assert qvalue(parse(d.energy), at) == kinetic + V(q)
    assert qvalue(parse(d.hamiltonian), at | {f"p{i}": x for i, x in enumerate(v, 1)}) == kinetic + V(q)
    for i in range(n):
        by_hand = force(ends[i + 2] - ends[i + 1]) - force(ends[i + 1] - ends[i])
        assert qvalue(parse(d.eom[i]), at) == qvalue(diff(parse(d.lagrangian), names[i]), at) == by_hand
    h, q1 = Fraction(1, 8), [x + y / 3 for x, y in zip(q, v, strict=True)]
    step = a | {"h": h} | {f"{x}_0": y for x, y in zip(names, q, strict=True)} | {f"{x}_1": y for x, y in zip(names, q1, strict=True)}
    middle, speed = [(x + y) / 2 for x, y in zip(q, q1, strict=True)], [(y - x) / h for x, y in zip(q, q1, strict=True)]
    assert qvalue(parse(d.discrete_lagrangian), step) == h * (sum(x * x for x in speed) / 2 - V(middle))


# --- the recursion limit ---

@pytest.fixture
def limit_1000():
    """Python's default limit, whatever an earlier test left. Yields a function that sets it again."""
    before = sys.getrecursionlimit()
    sys.setrecursionlimit(1000)
    yield lambda: sys.setrecursionlimit(1000)
    sys.setrecursionlimit(before)


def test_the_recursion_limit_is_as_before_after_each_deep_function(limit_1000):
    d = derived()
    assert sys.getrecursionlimit() == 1000
    for function in (pc.preamble, pc.lean_items):
        function(d)
        assert sys.getrecursionlimit() == 1000
    sys.setrecursionlimit(9000)                        # a limit that is high enough stays
    derived()
    assert sys.getrecursionlimit() == 9000


def test_the_recursion_limit_is_as_before_after_a_derive_that_raises(limit_1000):
    spec = pc.load(numbers("1/2", "1", "1", "1/8", "2"))
    with pytest.raises(pl.Refused, match="no window"):
        pc.derive(spec)
    assert sys.getrecursionlimit() == 1000


def test_a_sum_that_is_too_deep_is_still_refused_after_a_derive(limit_1000):
    """physverify/schemes refuses it by the recursion limit, so a limit that stays high would let it through."""
    derived(pc.LARGEST)
    spec = schemes.load(ROOT / "specs/shallow-water/broken-shallow-water-roe-order1.json")
    spec["scheme"]["numerical_flux"][1] += " + " + "+".join(["hL"] * 3000)
    with pytest.raises(limits.OutsideBounds, match="recursion"):
        schemes.check(spec)


def test_the_largest_n_works_from_the_default_limit(limit_1000, tmp_path, c_passes):
    spec = pc.load(with_(n=pc.LARGEST))
    d = pc.derive(spec)
    for function, given in ((pc.derive, spec), (pc.preamble, d), (pc.lean_items, d)):
        limit_1000()
        function(given)
        limit_1000()
        with pytest.raises(RecursionError):            # each of the three needs the higher limit
            function.__wrapped__(given)
    limit_1000()
    pc.write(d, pc.lean_items(d), tmp_path)
    assert pc.exit_code(pc.run_chain(d, tmp_path, answer(), out=tmp_path)) == 0


# --- refusals ---

SECOND_NEIGHBOUR = [*springs(), {"between": [1, 3]}]
LIMIT = "This is a limit of our bound, not a failure of the scheme: we do not know how the scheme does here"
NO_WINDOW = "no window: the search found no bound of |m|, up to 100, that one more round keeps. " + LIMIT
UNEQUAL = [*springs()[:-1], {"between": [3, 4], "a2": "1/8"}]


@pytest.mark.parametrize("spec, why", [
    (with_(springs=SECOND_NEIGHBOUR), "the spring between 1 and 3 does not join neighbours"),
    (with_(springs=[*springs(), {"between": [0, 4]}]), "the spring between 0 and 4 does not join neighbours"),
    (values(a2="-1/4"), "a2 = -1/4 is negative"),
    (with_(springs=[*springs()[:-1], {"between": [3, 4], "a2": "-1/4"}]), "a2 = -1/4 is negative"),
    (with_(masses=["1", "2", "1"]), "unequal masses: 1, 2, 1. Every mass must be 1"),
    (with_(masses=["2", "2", "2"]), "the masses are 2. Every mass must be 1"),
    (with_(masses=["1", "1"]), "`masses` must be a list of 3 numbers"),
    (with_(springs=UNEQUAL), "unequal springs: a2 = 1/8 between 3 and 4, 1/4 elsewhere"),
    (with_(springs=springs()[1:]), "no spring between 0 and 1 (a wall)"),
    (with_(springs=springs()[:-1]), "no spring between 3 and 4 (a wall)"),
    (with_(springs=[springs()[0], *springs()[2:]]), "no spring between 1 and 2"),
    (with_(springs=[*springs(), {"between": [2, 1]}]), "two springs between 1 and 2"),
    (with_(springs=[*springs(), {"between": [4, 5]}]), "with ends from 0 to 4"),
    (with_(springs=[*springs()[:-1], {"between": [3, 4], "a4": "1"}]), "a spring must be like"),
    (with_(springs={}), "`springs` must be a list"),
    (with_(n=pc.LARGEST + 1), f"n = {pc.LARGEST + 1} is above {pc.LARGEST}, the largest n that was run with Lean. This is a limit of "
                              "what we ran, not of the theorems for links 1 to 3 or of the bound in links 4 to 6"),
    (with_(n=0), "n must be a whole number, at least 1"),
    (with_(n=True), "n must be a whole number, at least 1"),
    (with_(n=3.0), "n must be a whole number, at least 1"),
    (numbers("2", "1", "1", "1/8", "2"), "too many iterations: L = 0.890, so 291 are needed, and the cap is 96. " + LIMIT),
    (numbers("1/2", "1", "1", "1/8", "2"), NO_WINDOW), (numbers("1/2", "1/4", "1/8", "1/4", "1"), NO_WINDOW),
    (values(a1="0"), "a1 = 0: our bound needs a1 > 0"),
    (values(h="1/10"), "h = 1/10 is not a short dyadic rational"), (values(h="1/10"), "another number as a double in the C text"),
    (values(a3="1/3"), "a3 = 1/3 is not a short dyadic rational"),
    (values(h="0"), "h = 0: it must be positive"), (values(H_max="0"), "H_max = 0: it must be positive"),
    (values(h="-1/8"), "h = -1/8 is negative"), (values(a3="-1/8"), "a3 = -1/8 is negative"),
    (values(a1=0.5), "must be a rational number in quotes"),
    (values(a1="nan"), "must be a rational number in quotes"),
    (values(a4="1"), "must have exactly the keys"),
    (with_(potential="a1*s^2 + a2*s^4"), "the potential of a spring must be"),
    (with_(potential="a1*s^2 + a2*s^4 - a3*s^6"), "the potential of a spring must be"),
    (with_(potential="a1*cos(s)"), "the potential is not a polynomial"),
    (with_(integrator="midpoint"), "only 'energy-keeping chain' is handled"),
    (with_(lagrangian="q1_dot^2/2"), "the input must have the keys"),
    ({k: v for k, v in EXAMPLE.items() if k != "n"}, "the input must have the keys"),
])
def test_refused_with_the_reason(spec, why, tmp_path, capsys):
    f = tmp_path / "in.json"
    f.write_text(json.dumps(spec))
    assert pc.main([str(f), "--out", str(tmp_path / "out")]) == 3
    assert not (tmp_path / "out").exists()
    out = capsys.readouterr().out
    assert out.startswith("REFUSED: ") and why in out


def test_masses_and_springs_that_say_what_is_meant_anyway():
    long = with_(masses=["1"] * 3, springs=springs(a1="1/2", a2="1/4", a3="2/16")[::-1])
    assert pc.load(long) == pc.load(EXAMPLE)


# --- the certificate of the input ---

@pytest.mark.parametrize("H_max", FIXED)
@pytest.mark.parametrize("n", [1, 3, 32])
def test_the_bounds_of_the_old_inputs_are_no_worse_than_with_the_fixed_certificates(n, H_max):
    name, J, rho, drift, abc = FIXED[H_max]
    links = (DIR / "lean/LinksChainS.lean").read_text()
    assert f"theorem {name}_one_round_fewer : {name}.check springsS {J - 1} = false" in links
    w = pc.window(derived(n, H_max=H_max))
    assert w.rounds == J and w.rounded == abc and 0 < w.rho <= rho and 0 < w.drift <= drift


@pytest.mark.parametrize("numbers_, J", [
    (("1/2", "1/4", "1/8", "1/16", "2"), 18), (("1/2", "0", "0", "1/4", "2"), 18), (("1/2", "1", "1", "1/8", "1"), 60),
    (("8", "0", "0", "1/8", "2"), 27), (("1/2", "0", "1/8", "1/8", "1"), 19), (("1/2", "7/8", "11/8", "1/8", "1"), 96)])
def test_the_rounds_come_from_the_certificate_and_go_everywhere(numbers_, J):
    d = pc.derive(pc.load(numbers(*numbers_)))
    P = f"chainProg 3 springD {J}"
    assert d.cert["J"] == pc.window(d).rounds == J and f"j < {J};" in pc.c_text(d) and P in pc._what(d, 4)
    assert {i.name: i.statement for i in pc.lean_items(d)}["certificate"] == f"cert.check springs {J} = true"
    for i in pc.lean_items(d):
        assert set(re.findall(r"chainProg \d+ \w+ \d+", i.statement)) <= {P}
    assert len(pc.assignments(d)) == 4 + 3 + J * (3 + 4 + 4 + 3) + 3 + 3


@pytest.mark.parametrize("change, D", [
    ({}, "(q + y)*(0.5 + 0.25*(q^2 + y^2) + 0.125*(q^4 + q^2*y^2 + y^4))"), ({"a2": "0"}, "(q + y)*(0.5 + 0.125*(q^4 + q^2*y^2 + y^4))"),
    ({"a3": "0"}, "(q + y)*(0.5 + 0.25*(q^2 + y^2))"), ({"a2": "0", "a3": "0"}, "(q + y)*(0.5)")])
def test_a_term_with_coefficient_0_is_not_in_the_program(change, D):
    d = derived(**change)
    want, got = parse(D), parse(d.slope)
    for q, y in ((Fraction(2, 3), Fraction(-1, 7)), (Fraction(5), Fraction(4, 9))):
        assert qvalue(got, {"q": q, "y": y}) == qvalue(want, {"q": q, "y": y})
    assert [x in d.slope for x in ("0.25*", "0.125*")] == [x in D for x in ("0.25*", "0.125*")]


@pytest.mark.parametrize("H_max", FIXED)
@pytest.mark.parametrize("n", [1, 3, 32])
def test_the_assignments_are_those_of_the_reader_check_for_the_old_inputs(n, H_max):
    d = derived(n, H_max=H_max)
    assert pc.assignments(d) == pc.checker().reader.assignments(n, FIXED[H_max][1], "sextic")


# --- rows ---

def test_the_report_when_lean_accepts_everything(tmp_path, c_passes):
    rs = pc.run_chain(derived(), tmp_path, answer())
    assert [r.link for r in rs] == [1, 2, 3, 4, 5, 6, "7a", "7b"]
    assert [r.verdict for r in rs] == [*PROVED, pl.TESTED] and pc.exit_code(rs) == 0
    row, summary = pl.table(rs).split("[7a]")[1].split("[7b]")[0], " ".join(pc.summary(rs).split())
    assert "NOT proved: that every index is inside its own array. The trusted reader `readLoops` checks that" in row
    assert "readLoops" in rs[6].trusted and "chainProg 3 springD 20" in rs[6].what
    for said in ("compiler and the hardware are tested (7b), not proved", "inside its array is checked by the trusted reader, not proved",
                 "nothing is claimed about phase or position", "not shown to be symplectic", "Other numbers need another certificate"):
        assert said in summary


def test_without_lean_nothing_is_verified(tmp_path, c_passes):
    rs = pc.run_chain(derived(), tmp_path, answer(ok=False))
    assert [r.verdict for r in rs] == [pl.UNKNOWN] * 7 + [pl.TESTED] and pc.exit_code(rs) == 1
    assert "NOT complete" in pc.summary(rs) and "7a does not show that the reader reads that program" in rs[7].note


def test_a_lean_timeout_verifies_nothing(tmp_path, c_passes, monkeypatch):
    monkeypatch.setattr(pc.checker(), "compile_into", lambda folder: "")
    monkeypatch.setattr(lean_backend, "_run", lambda src, timeout: (False, "timeout"))      # what it returns when time is up
    rs = pc.run_chain(derived(), tmp_path)
    assert [r.verdict for r in rs[:7]] == [pl.UNKNOWN] * 7 and pc.exit_code(rs) == 1 and "timeout" in rs[0].note


@pytest.mark.parametrize("name, links", [
    ("link1", {1}), ("link2", {2}), ("energy_of_lagrangian", {2, 4, 5, 6, "7a"}), ("is_the_chain", {3, 4, 5, 6, "7a"}),
    ("link3", {3, 4, 5, 6, "7a"}), 
    *((x, {4, 5, 6, "7a"}) for x in ("spring_physOK", "spring_roundable", "certificate", "links_4_to_6")),
    ("link4", {4}), ("link5", {5}), ("link6", {6, "7a"}),
    ("reads_back", {"7a"}), ("text_to_bound", {"7a"}), ("text_defined", {"7a"})])
def test_each_link_needs_all_its_theorems(name, links, tmp_path, monkeypatch, c_passes):
    d, items = derived(), pc.lean_items(derived())
    assert name in [i.name for i in items]
    refused = pc.run_chain(d, tmp_path, answer([name]))
    monkeypatch.setattr(pc, "lean_items", lambda _: [i for i in items if i.name != name])
    for rs in (refused, pc.run_chain(d, tmp_path, answer())):
        assert {r.link for r in rs[:7] if r.verdict != pl.VERIFIED} == links and pc.exit_code(rs) == 1
        if 6 in links:
            assert rs[6].note == "text_to_bound rests on link 6, which is UNKNOWN"


# --- link 7: the text ---

@pytest.mark.parametrize("n, H_max, rounds", [(1, "1", 20), (3, "2", 35), (32, "1", 20)])
def test_the_text_that_lean_reads_is_step_c(n, H_max, rounds, tmp_path):
    d = derived(n, H_max=H_max)
    items = pc.lean_items(d)
    names = [p.name for p in pc.write(d, items, tmp_path)]
    assert names[-2:] == ["step.c", "Chain.lean"]
    text, chain = (tmp_path / "step.c").read_bytes().decode(), (tmp_path / "Chain.lean").read_text()
    assert text == chain_c.chain(n, rounds, "sextic") and chain.count(pl.SOURCE + pl.literal(text)) == 1
    s = {i.name: i for i in items}
    link6, read, P = s["link6"].statement, f"readLoops {2 * n} 1 source = some", f"(chainProg {n} springD {rounds})"
    assert s["reads_back"].statement == f"{read} {P}"
    before, after = s["text_to_bound"].statement.split(f"∀ P, {read} P → ")
    assert before == f"(∃ P, {read} P) ∧ " and after.replace(f"Link6 {n} P ", f"Link6 {n} {P} ") == link6 and P not in after
    assert s["text_defined"].statement == f"∀ P, {read} P → Defined (· < {2 * n} + 1) P"
    assert chain.index("theorem link6") < chain.index("theorem reads_back") < chain.index("theorem text_to_bound")


def test_a_step_c_that_is_changed_later_stops_7a_and_7b(tmp_path):
    d = derived()
    pc.write(d, pc.lean_items(d), tmp_path)
    c = tmp_path / "step.c"
    c.write_text(c.read_text().replace("(1.0 / 8.0)", "(1.0 / 9.0)"))
    rs = pc.run_chain(d, tmp_path, answer(), out=tmp_path)                  # even if Lean accepts all it is asked
    assert [r.verdict for r in rs] == [*PROVED[:6], pl.UNKNOWN, pl.NOT_TESTED] and pc.exit_code(rs) == 1
    assert rs[6].note == rs[7].backed and "step.c" in rs[6].note


@needs_cc
@pytest.mark.parametrize("k", range(5))
def test_a_wrong_text_in_both_files_fails_7a_and_7b(k, tmp_path):
    what, H_max, change, _ = pc.checker().WRONG_C[k]
    d = derived(H_max=H_max)
    pc.write(d, pc.lean_items(d), tmp_path, change(pc.c_text(d)))
    rs = pc.run_chain(d, tmp_path, reads_only(d), out=tmp_path)
    assert [r.verdict for r in rs[:7]] == [*PROVED[:6], pl.UNKNOWN], what
    assert rs[6].note.startswith("reads_back: ") and pc.exit_code(rs) == 1
    if what != pc.checker().OUTSIDE:               # that one is undefined behaviour in C: what 7b sees depends on the compiler
        assert rs[7].verdict == pl.TEST_FAILED and "the C and the Python doubles differ" in rs[7].backed


@needs_cc
@pytest.mark.parametrize("name", NEW)
def test_the_c_of_the_new_examples_gives_the_bits_of_the_program(name, tmp_path):
    d = example(name)
    assert pc.c_test(d, pc.c_text(d), tmp_path)[0] == pl.TESTED
    fewer = pc.c_text(d).replace(f"j < {pc.window(d).rounds};", "j < 3;")
    assert fewer != pc.c_text(d) and pc.c_test(d, fewer, tmp_path)[0] == pl.TEST_FAILED


@needs_cc
def test_the_c_test_says_what_it_did(tmp_path):
    d = pc.derive(pc.load(values(H_max="2")))
    assert pc.c_test(d, pc.c_text(d), tmp_path)[1].startswith("4 starts x 1000 steps x 6 doubles, every bit equal to the Python doubles; ")
    body = "    double t_m"
    for bad, why in ((body, "does not compile"), ("    __builtin_trap();\n" + body, "start 1: the C program stopped")):
        text = pc.c_text(d).replace(body, "    oops" if bad == body else bad)
        verdict, backed, _ = pc.c_test(d, text, tmp_path)
        assert verdict == pl.TEST_FAILED and why in backed


def test_no_c_compiler_is_not_a_pass(tmp_path, monkeypatch):
    monkeypatch.setattr(pc.shutil, "which", lambda _: None)
    rs = pc.run_chain(derived(), tmp_path, answer())
    assert [r.verdict for r in rs] == [*PROVED, pl.NOT_TESTED] and pc.exit_code(rs) == 1


@pytest.mark.parametrize("n, H_max", [(1, "1"), (3, "2"), (32, "2")])
def test_the_starts_are_inside_the_range_and_some_are_near_its_end(n, H_max):
    a1, a2, a3 = (Fraction(EXAMPLE["values"][a]) for a in ("a1", "a2", "a3"))
    shares = []
    for z in pc.starts(pc.derive(pc.load(values(H_max=H_max) | {"n": n}))):
        q, p = [0, *map(Fraction, z[:n]), 0], [Fraction(x) for x in z[n:]]
        s = [y - x for x, y in zip(q, q[1:], strict=False)]
        shares.append((sum(x * x for x in p) / 2 + sum(a1 * x ** 2 + a2 * x ** 4 + a3 * x ** 6 for x in s)) / int(H_max))
    assert all(0 < x <= 1 for x in shares) and sum(x > 1 - Fraction(1, 10 ** 5) for x in shares) == 2 and min(shares) < Fraction(1, 500)


def test_the_statements_name_the_program_and_the_lagrangian_of_the_file():
    s = {i.name: i.statement for i in pc.lean_items(derived(5))}
    assert s["is_the_chain"] == "∀ a : ℕ → ℝ, IsLagrangian 5 (LF a) (a 0) (a 1) (a 2)"
    assert s["link4"] == ("Link4 5 (chainProg 5 springD 20) (LdF coef (1/8)) (HF coef) (defect 5 (1/2) (1/4) (1/8) (1/8)) (1/8) "
                          f"((1) * (1 + 1 / 2 ^ 10)) {pc._dyadic(pc.window(derived(5)).rho)}")
    for link in ("link5", "link6"):
        assert "(chainProg 5 springD 20) (HF coef) (1/8) (1/2) " in s[link]
    s = {i.name: i.statement for i in pc.lean_items(pc.derive(pc.load(values(H_max="2"))))}
    assert " (1/8) ((2) * (1 + 1 / 2 ^ 10)) (" in s["link4"]
    for link in ("link4", "link5", "link6"):
        assert "(chainProg 3 springD 35) " in s[link]
        assert link == "link4" or "(HF coef) (1/8) (1) " in s[link]


def test_the_statements_have_the_numbers_of_the_new_input():
    s = {i.name: i.statement for i in pc.lean_items(example("stiff"))}
    assert s["link4"].startswith("Link4 3 (chainProg 3 springD 60) (LdF coef (1/8)) (HF coef) (defect 3 (1/2) (1) (1) (1/8)) (1/8) ")
    s = {i.name: i.statement for i in pc.lean_items(example("harmonic"))}
    assert s["link4"].startswith("Link4 3 (chainProg 3 springD 18) (LdF coef (1/4)) (HF coef) (defect 3 (1/2) (0) (0) (1/4)) (1/4) "
                                 "((2) * (1 + 1 / 2 ^ 10)) ")
    assert "Link5 3 (chainProg 3 springD 18) (HF coef) (1/4) (1) ((2) * (1 + 1 / 2 ^ 10)) " in s["link5"]
    assert s["links_4_to_6"] == " ∧\n  ".join(f"({s[k]})" for k in ("link4", "link5", "link6"))


@pytest.mark.parametrize("name", ["sextic", *NEW])
@pytest.mark.parametrize("n", [1, 3, 32])
def test_the_bounds_in_the_rows_are_not_below_the_proved_ones(n, name):
    d = pc.derive(pc.load(json.loads((DIR / f"chain-{name}.json").read_text()) | {"n": n}))
    w, c, H = pc.window(d), d.cert, d.spec["values"]["H_max"]
    exact, rounded = pc.step_bounds(n, w)
    root = pc.root_above(n)
    assert root ** 2 >= n and (root - Fraction(1, 10 ** 8)) ** 2 < n
    assert w.rho >= c["L"] ** c["J"] * c["_first"] and w.drift >= 2 * (c["Pb"] + root * w.rho) * w.rho
    assert float(exact) == pytest.approx(float(w.drift) * n ** 0.5) and Fraction(pc._up(exact)) >= exact
    A, B, C = (float(c[k] * H / 2) for k in "ABC")
    by_hand = (A + B * n ** 0.5 + C * (n * (n + 1)) ** 0.5) / 2 ** 53
    assert float(rounded) == pytest.approx(by_hand) and Fraction(pc._up(rounded)) >= rounded
    for link, bound, room in ((5, exact, H), (6, rounded, H / 2)):
        steps = int(re.search(r"k <= ([\d,]+)", pc._what(d, link))[1].replace(",", ""))
        assert steps * bound <= room / 2 ** 10 < (steps + 1) * bound


# --- the record of the Lean runs ---

def ask(body: str):
    """Run statements about the checker `c` in a process of their own; they set `out`."""
    code = (f"import sys, json\nsys.dont_write_bytecode = True\nsys.path.insert(0, {str(DIR / 'lean')!r})\n"
            f"import check_links_chain as c\n{body}\nprint(json.dumps(out))\n")
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT, timeout=120)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_the_record_belongs_to_the_files():
    now = ask("from pathlib import Path\ns = c.step\nimport re\n"
              "out = [c.hashes(), s.sha256(Path(c.__file__)), s.sha256(s.LEAN / 'lake-manifest.json'),"
              " (s.LEAN / 'lean-toolchain').read_text().strip(), c.HEADERS,"
              " [('General.' if m == 'LinksChainGeneral' else '') + t for m in c.OURS for t in re.findall(r'^theorem ([^\\s:({]+)', s.text_of(m), re.M)]]")
    assert now[:5] == [RECORD[k] for k in ("sources", "check_py_sha256", "lake_manifest_sha256", "toolchain", "headers")]
    assert len(RECORD["traps"]) == len(pc.checker().TRAPS) and now[5] == list(RECORD["axioms"])


def library_imports(texts, ours) -> set[str]:
    """The PhysVerify modules that these Lean texts import, directly or through others. `ours`: the text of each module that is not in
    the library. Written apart from the script's own walk."""
    todo, seen = list(texts), set()
    while todo:
        for line in todo.pop().splitlines():
            words = line.split("--")[0].split()
            if "import" in words[:3]:
                for m in words[words.index("import") + 1:]:
                    if m not in seen and (m in ours or m.split(".")[0] == "PhysVerify"):
                        seen.add(m)
                        todo.append(ours.get(m) or (ROOT / "lean" / (m.replace(".", "/") + ".lean")).read_text())
    return seen - set(ours)


def test_the_record_has_every_library_file_that_a_run_imports(tmp_path):
    """The headers, what `lake build` gets, and each kind of Lean file that the script or the command writes."""
    c, d = pc.checker(), derived()
    pc.write(d, pc.lean_items(d), tmp_path)
    ours = {m: c.HEADERS[m] + c.step.text_of(m) for m in c.HEADERS}
    written = [(tmp_path / "Chain.lean").read_text(), c.not_the_chain(pc, d), c.refuses_the_certificate(pc, d, "cert"),
               c.not_the_program(pc, d, pc.c_text(d), c.reader.REFUSED)]
    assert all(t.startswith("import ") for t in written)
    needed = library_imports([*ours.values(), *written, *(f"import {m}" for m in c.BUILT)], ours)
    assert {"PhysVerify.Conserved", "PhysVerify.Expr", "PhysVerify.MidpointRounding"} <= library_imports(written[:1], ours) <= needed
    hashed = {f[len("lean/"):-len(".lean")].replace("/", ".") for f in RECORD["sources"] if f.startswith("lean/")}
    assert needed == hashed and "PhysVerify.BurgersRange" not in hashed
    assert (ROOT / "lean/PhysVerify/BurgersRange.lean").exists()


@pytest.mark.parametrize("name, stale", [("Expr", True), ("Conserved", True), ("Rounded", True), ("BurgersRange", False)])
def test_only_a_changed_file_that_a_run_imports_makes_the_record_stale(name, stale, monkeypatch):
    c, real = pc.checker(), pc.checker().step.sha256
    monkeypatch.setattr(c.step, "sha256", lambda p: "changed" if p == ROOT / f"lean/PhysVerify/{name}.lean" else real(p))
    now = c.hashes()
    assert {f for f in now.keys() | RECORD["sources"].keys() if now.get(f) != RECORD["sources"].get(f)} == (
        {f"lean/PhysVerify/{name}.lean"} if stale else set())


def test_a_new_import_in_a_header_or_in_the_written_file_is_hashed(monkeypatch):
    c, new = pc.checker(), ROOT / "lean/PhysVerify/BurgersRange.lean"
    assert new not in c.library()
    with monkeypatch.context() as m:
        m.setitem(c.HEADERS, "LinksChain", c.HEADERS["LinksChain"] + "import PhysVerify.BurgersRange\n")
        assert {new, ROOT / "lean/PhysVerify/SSP.lean"} <= set(c.library())
    monkeypatch.setattr(pc, "MODULES", pc.MODULES + "\nimport PhysVerify.BurgersRange")
    assert new in c.library()


@pytest.mark.parametrize("name, stale", [("Conserved", True), ("Deriv", True), ("Discrete", True), ("EulerLagrange", True),
                                         ("MidpointRounding", True), ("BurgersRange", False)])
def test_a_reused_folder_is_compiled_again_when_a_library_file_changes(name, stale, tmp_path, monkeypatch):
    """`compile_into` with a stand-in for Lean that writes an empty .olean."""
    c, compiled, real = pc.checker(), [], Path.read_bytes

    def lean(folder, module, text, env):
        (folder / f"{module}.olean").touch()
        compiled.append(module)
        return {"exit": 0, "wall_s": 0, "peak_kb": 0, "output": ""}
    monkeypatch.setattr(c.step, "lean", lean)
    monkeypatch.setattr(c.reader, "lean", lean)
    monkeypatch.setattr(Path, "is_dir", lambda _: True)                    # lean/.lake is not there without Lean
    assert c.compile_into(tmp_path) == "" and compiled == list(c.HEADERS)
    assert c.compile_into(tmp_path) == "" and compiled == list(c.HEADERS)  # nothing changed: nothing is compiled
    changed = ROOT / f"lean/PhysVerify/{name}.lean"
    assert changed.exists()
    monkeypatch.setattr(Path, "read_bytes", lambda p: real(p) + b"-- changed" * (p == changed))
    assert c.compile_into(tmp_path) == "" and compiled == list(c.HEADERS) * (1 + stale)


def test_lean_accepted_the_proofs_and_the_examples():
    assert all(set(a) <= STANDARD for a in RECORD["axioms"].values())
    assert {"link3_chain", "link4_chain", "link4_one_rho", "link5_chain", "link6_chain", "hamiltonian_chain", "links_of_check",
            "exec_chainProg", "sexticLinks32", "sexticLinks1024", "sexticLinks32E1", "sexticLinks1024E1",
            "chainS32_one_round_fewer", "chainS32E1_one_round_fewer"} <= set(RECORD["axioms"])
    assert {f"General.{t}" for t in ("chainL_eval", "chainH_eval", "chainLd_eval", "link1_general", "link2_general", "link3_general",
            "link1_of_same", "link2_of_same", "lag_of_same", "energy_of_same", "dlag_of_same", "units_of_same",
            "not_lagrangian")} <= set(RECORD["axioms"])
    assert all(r["exit"] == 0 for r in RECORD["runs"].values()) and set(RECORD["runs"]) == set(RECORD["headers"])
    good = {**dict.fromkeys(["1", "2", "3", "4", "5", "6", "7a"], pl.VERIFIED), "7b": pl.TESTED}
    c = pc.checker()
    assert list(RECORD["commands"]) == [c.run_name(*run) for run in c.RUNS]
    for (name, change), r in zip(c.RUNS, RECORD["commands"].values(), strict=True):
        assert r["rounds"] == pc.window(c.given(pc, name, **change)).rounds
    assert all(r["exit"] == 0 and r["verdicts"] == good for r in RECORD["commands"].values())


@needs_cc
@pytest.mark.parametrize("name", ["sextic", *NEW])
def test_the_report_in_the_record_is_the_report_of_today(name):
    """Up to the version of the C compiler."""
    def no_version(report: str) -> str:
        return re.sub(r"(equal to the Python doubles; ).*", r"\1cc", report)
    rs = pc.run_chain(example(name), DIR, answer())
    assert no_version("\n".join(RECORD["commands"][f"chain-{name}.json"]["report"])) == no_version(pl.table(rs) + "\n\n" + pc.summary(rs))


def test_lean_rejected_every_wrong_lagrangian_and_every_wrong_text():
    traps, c = RECORD["traps"], pc.checker()
    wrong = [f"chain-{name}.json: {what}" for name in ("sextic", "stiff") for what, *_ in c.WRONG]
    assert list(traps)[:len(wrong) + len(c.WRONG_C) + 1] == [*wrong, *(w[0] for w in c.WRONG_C), c.CHANGED_LATER]
    largest = f"chain-stiff.json, n = {pc.LARGEST}: {c.WRONG[0][0]}"
    assert list(traps)[-1] == largest and c.RUNS[-1] == ("stiff", {"n": pc.LARGEST})
    for what in (*wrong, largest):
        assert traps[what]["lean_proves_not_the_chain"] is True, what
        assert list(traps[what]["verdicts"].values())[:7] == [pl.UNKNOWN] * 7 and traps[what]["exit"] == 1, what
        assert traps[what]["7a"] == "text_to_bound rests on link 6, which is UNKNOWN"
    for what, _, _, expected in c.WRONG_C:
        r = traps[what]
        assert list(r["verdicts"].values())[:7] == [*PROVED[:6], pl.UNKNOWN] and r["exit"] == 1, what
        assert r["verdicts"]["7b"] == pl.TEST_FAILED or what == c.OUTSIDE
        assert r["7a"].startswith("reads_back: ") and r["the_reader"] == expected and r["lean_proves_it"] is True, what
    r = traps[c.CHANGED_LATER]
    assert list(r["verdicts"].values()) == [*PROVED[:6], pl.UNKNOWN, pl.NOT_TESTED] and r["exit"] == 1 and r["7a"] == r["7b"]


def test_lean_rejected_a_wrong_equation_of_motion_and_a_wrong_energy():
    """L is right here, and only the link that states the wrong text fails."""
    c = pc.checker()
    assert [fails for *_, fails in c.WRONG_DERIVED] == [{"1"}, {"2"}]
    for what, _, fails in c.WRONG_DERIVED:
        r = RECORD["traps"][f"chain-stiff.json: {what}"]
        assert r["verdicts"] == {**dict.fromkeys(["1", "2", "3", "4", "5", "6", "7a"], pl.VERIFIED), "7b": pl.TESTED,
                                 **dict.fromkeys(fails, pl.UNKNOWN)} and r["exit"] == 1, what


@pytest.mark.parametrize("n, i, old, new", [(1, 0, "2*a1", "3*a1"), (3, 0, "4*a2", "2*a2"), (3, 1, "q3 - q2", "q3 + q2"),
                                            (40, 20, "6*a3*(q21 - q20)", "6*a3*(q21 - q19)")])
def test_the_derivation_checks_every_equation(n, i, old, new):
    d = derived(n)
    L, qs = parse(d.lagrangian), list(d.coordinates)
    pc.check_motion(L, qs, d.eom)
    assert old in d.eom[i]
    with pytest.raises(AssertionError, match=f"dL/dq{i + 1} is not"):
        pc.check_motion(L, qs, (*d.eom[:i], d.eom[i].replace(old, new), *d.eom[i + 1:]))


def test_lean_rejected_every_misused_certificate():
    c = pc.checker()
    traps = {k: r for k, r in RECORD["traps"].items() if k.startswith("the certificate of")}
    assert len(traps) == len(c.MISUSED) == 8
    for what, r in traps.items():
        assert list(r["verdicts"].values()) == [*PROVED[:3], *[pl.UNKNOWN] * 4, pl.TESTED] and r["exit"] == 1, what
        assert r["lean_proves_check_is_false"] is True, what


def test_link_4_has_one_defect_and_one_rho_for_both_halves():
    text = (DIR / "lean/LinksChainStep.lean").read_text()
    assert re.search(r"theorem link4_one_rho[^\n]*(\n +[^\n]*)*¬", text)
    assert "sorry" not in text and "native_decide" not in text


def test_the_general_theorems_have_no_gap():
    text = (DIR / "lean/LinksChainGeneral.lean").read_text()
    assert not re.search(r"\b(sorry|native_decide|axiom)\b", text)
