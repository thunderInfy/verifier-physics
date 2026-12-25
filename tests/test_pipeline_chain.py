"""Links 1 to 7 for n particles between walls (`physverify/pipeline_chain.py`), without Lean.

The Lean runs, of the example, of the wrong chains and of the wrong C texts, are in the record of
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

from physverify import chain_c, lean_backend, pipeline as pl, pipeline_chain as pc
from physverify.expr import diff, parse
from physverify.kernel import qvalue

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "research/lagrangian-to-code"
RECORD = json.loads((DIR / "lean/check_links_chain.json").read_text())
EXAMPLE = json.loads((DIR / "chain-sextic.json").read_text())
STANDARD = {"propext", "Classical.choice", "Quot.sound"}
PROVED = [pl.VERIFIED] * 7
needs_cc = pytest.mark.skipif(shutil.which("cc") is None, reason="no C compiler (cc) on PATH")


def with_(**change) -> dict:
    return copy.deepcopy(EXAMPLE) | change


def values(**change) -> dict:
    return with_(values=EXAMPLE["values"] | change)


def springs(n=3, **extra) -> list[dict]:
    return [{"between": [j, j + 1], **extra} for j in range(n + 1)]


def derived(n=3) -> pc.Derived:
    return pc.derive(pc.load(with_(n=n)))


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


# --- refusals ---

SECOND_NEIGHBOUR = [*springs(), {"between": [1, 3]}]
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
    (with_(n=33), "n = 33 is above 32, the largest n for which Lean took the generated proofs of links 1 to 3. This is a limit of "
                  "those proofs, not of the certificates of links 4 to 6, which go up to 1024"),
    (with_(n=0), "n must be a whole number, at least 1"),
    (with_(n=True), "n must be a whole number, at least 1"),
    (with_(n=3.0), "n must be a whole number, at least 1"),
    (values(a2="1/2"), "no certificate is for these numbers: a2 = 1/2 (the certificates have 1/4)"),
    (values(h="1/16"), "h = 1/16 (the certificates have 1/8)"),
    (values(H_max="3"), "H_max = 3 (the certificates have 1 or 2)"),
    (values(H_max="1/2"), "H_max = 1/2 (the certificates have 1 or 2)"),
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


@pytest.mark.parametrize("n, theorem", [(1, "sexticLinks32"), (32, "sexticLinks32"), (33, "sexticLinks1024"), (1024, "sexticLinks1024")])
def test_the_certificate_covers_n(n, theorem):
    for H_max, end in (("1", ""), ("2", "E1")):
        spec = pc.load(values(H_max=H_max)) | {"n": n}
        assert pc._theorem(pc.Derived(**dict.fromkeys(pc.Derived.__dataclass_fields__) | {"spec": spec})) == theorem + end


def test_the_numbers_are_those_of_the_lean_files():
    text, links = (DIR / "lean/ChainBoundS.lean").read_text(), (DIR / "lean/LinksChainS.lean").read_text()
    for a, name in zip(pc.COEFFICIENTS, ("a₁", "a₂", "a₃"), strict=True):
        assert f"  {name} := {pc.VALUES[a].numerator} / {pc.VALUES[a].denominator}\n" in text
    text += (DIR / "lean/ChainBoundS1.lean").read_text()
    for N in pc.SIZES:
        for H_max, w in pc.WINDOWS.items():
            c = f"chainS{N}{w.suffix}"
            assert f"theorem {c}_check : {c}.check springsS {w.rounds} = true" in text
            assert re.search(rf"def {c} : .*\n(  .*\n)*?.*\bE := {H_max / 2}\b".replace("/", " ?/ ?"), text), c
            assert re.search(rf"theorem sexticLinks{N}{w.suffix} .*n ≤ {N}\)", links)


# --- rows ---

def test_the_report_when_lean_accepts_everything(tmp_path, c_passes):
    rs = pc.run_chain(derived(), tmp_path, answer())
    assert [r.link for r in rs] == [1, 2, 3, 4, 5, 6, "7a", "7b"]
    assert [r.verdict for r in rs] == [*PROVED, pl.TESTED] and pc.exit_code(rs) == 0
    row, summary = pl.table(rs).split("[7a]")[1].split("[7b]")[0], " ".join(pc.summary(rs).split())
    assert "NOT proved: that every index is inside its own array. The trusted reader `readLoops` checks that" in row
    assert "readLoops" in rs[6].trusted and "chainProg 3 sexticD 20" in rs[6].what
    for said in ("compiler and the hardware are tested (7b), not proved", "inside its array is checked by the trusted reader, not proved",
                 "nothing is claimed about phase or position", "not shown to be symplectic", "Numbers other than those of the certificates"):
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
    ("link3", {3, 4, 5, 6, "7a"}), ("slope_of_program", {4, 5, 6, "7a"}), ("link4", {4}), ("link5", {5}), ("link6", {6, "7a"}),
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
    d = pc.derive(pc.load(values(H_max=H_max) | {"n": n}))
    items = pc.lean_items(d)
    names = [p.name for p in pc.write(d, items, tmp_path)]
    assert names[-2:] == ["step.c", "Chain.lean"]
    text, chain = (tmp_path / "step.c").read_bytes().decode(), (tmp_path / "Chain.lean").read_text()
    assert text == chain_c.chain(n, rounds, "sextic") and chain.count(pl.SOURCE + pl.literal(text)) == 1
    s = {i.name: i for i in items}
    link6, read, P = s["link6"].statement, f"readLoops {2 * n} 1 source = some", f"(chainProg {n} sexticD {rounds})"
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
    d = pc.derive(pc.load(values(H_max=H_max)))
    pc.write(d, pc.lean_items(d), tmp_path, change(pc.c_text(d)))
    rs = pc.run_chain(d, tmp_path, reads_only(d), out=tmp_path)
    assert [r.verdict for r in rs] == [*PROVED[:6], pl.UNKNOWN, pl.TEST_FAILED], what
    assert rs[6].note.startswith("reads_back: ") and "the C and the Python doubles differ" in rs[7].backed and pc.exit_code(rs) == 1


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
    assert s["link4"] == ("Link4 5 (chainProg 5 sexticD 20) (LdF coef (1/8)) (HF coef) (defect 5 (1/2) (1/4) (1/8) (1/8)) (1/8) "
                          "(1 + 1 / 2 ^ 10) (1 / 2 ^ 54)")
    for link in ("link5", "link6"):
        assert "(chainProg 5 sexticD 20) (HF coef) (1/8) (1/2) " in s[link]
    s = {i.name: i.statement for i in pc.lean_items(pc.derive(pc.load(values(H_max="2"))))}
    assert s["link4"].endswith(" (1/8) (2 * (1 + 1 / 2 ^ 10)) (1 / 2 ^ 52)")
    for link in ("link4", "link5", "link6"):
        assert "(chainProg 3 sexticD 35) " in s[link]
        assert link == "link4" or "(HF coef) (1/8) (1) " in s[link]


@pytest.mark.parametrize("H_max, drift, abc, top", [
    ("1", 3 / 2 ** 54, (65 / 32, 745 / 16, 425 / 32), Fraction(1, 2 ** 11)),
    ("2", 5 / 2 ** 52, (65 / 16, 1841 / 8, 941 / 16), Fraction(1, 2 ** 10))])
@pytest.mark.parametrize("n", [1, 3, 32, 1024])
def test_the_bounds_in_the_rows_are_not_below_the_proved_ones(n, H_max, drift, abc, top):
    w = pc.WINDOWS[Fraction(H_max)]
    exact, rounded = pc.step_bounds(n, w)
    root = pc.root_above(n)
    assert root ** 2 >= n and (root - Fraction(1, 10 ** 8)) ** 2 < n
    assert float(exact) == pytest.approx(drift * n ** 0.5) and Fraction(pc._up(exact)) >= exact
    by_hand = (abc[0] + abc[1] * n ** 0.5 + abc[2] * (n * (n + 1)) ** 0.5) / 2 ** 53
    assert float(rounded) == pytest.approx(by_hand) and Fraction(pc._up(rounded)) >= rounded
    small = n if n < 9 else 3
    what = pc._what(pc.derive(pc.load(values(H_max=H_max) | {"n": small})), 6)
    steps = int(re.search(r"k <= ([\d,]+)", what)[1].replace(",", ""))
    assert steps * pc.step_bounds(small, w)[1] <= top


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
              " [*(w[0] for w in [*c.WRONG, *c.WRONG_C]), c.CHANGED_LATER],"
              " [t for m in c.OURS for t in re.findall(r'^theorem ([^\\s:({]+)', s.text_of(m), re.M)]]")
    assert now[:5] == [RECORD[k] for k in ("sources", "check_py_sha256", "lake_manifest_sha256", "toolchain", "headers")]
    assert now[5] == list(RECORD["traps"])[:-1] and now[6] == list(RECORD["axioms"])


def test_lean_accepted_the_proofs_and_the_example():
    assert all(set(a) <= STANDARD for a in RECORD["axioms"].values())
    assert {"link3_chain", "link4_chain", "link4_one_rho", "link5_chain", "link6_chain", "hamiltonian_chain", "links_of_check",
            "exec_chainProg", "sexticLinks32", "sexticLinks1024", "sexticLinks32E1", "sexticLinks1024E1",
            "chainS32_one_round_fewer", "chainS32E1_one_round_fewer"} <= set(RECORD["axioms"])
    assert all(r["exit"] == 0 for r in RECORD["runs"].values()) and set(RECORD["runs"]) == set(RECORD["headers"])
    good = {**dict.fromkeys(["1", "2", "3", "4", "5", "6", "7a"], pl.VERIFIED), "7b": pl.TESTED}
    assert RECORD["example"]["verdicts"] == good
    assert list(RECORD["commands"]) == [f"n = {n}, H_max = {H}" for n, H in pc.checker().RUNS]
    assert all(r["exit"] == 0 and r["verdicts"] == good for r in RECORD["commands"].values())


@needs_cc
def test_the_report_in_the_record_is_the_report_of_today():
    """Up to the version of the C compiler."""
    def no_version(report: str) -> str:
        return re.sub(r"(equal to the Python doubles; ).*", r"\1cc", report)
    rs = pc.run_chain(derived(), DIR, answer())
    assert no_version("\n".join(RECORD["example"]["report"])) == no_version(pl.table(rs) + "\n\n" + pc.summary(rs))


def test_lean_rejected_every_wrong_lagrangian_and_every_wrong_text():
    traps, c = RECORD["traps"], pc.checker()
    for what, *_ in c.WRONG:
        assert traps[what]["lean_proves_not_the_chain"] is True, what
        assert [traps[what]["verdicts"][k] for k in ("3", "4", "5", "6", "7a")] == [pl.UNKNOWN] * 5, what
        assert traps[what]["7a"] == "text_to_bound rests on link 6, which is UNKNOWN"
    for what, _, _, expected in c.WRONG_C:
        r = traps[what]
        assert list(r["verdicts"].values()) == [*PROVED[:6], pl.UNKNOWN, pl.TEST_FAILED] and r["exit"] == 1, what
        assert r["7a"].startswith("reads_back: ") and r["the_reader"] == expected and r["lean_proves_it"] is True, what
    r = traps[c.CHANGED_LATER]
    assert list(r["verdicts"].values()) == [*PROVED[:6], pl.UNKNOWN, pl.NOT_TESTED] and r["exit"] == 1 and r["7a"] == r["7b"]
    assert list(traps.values())[-1] == {"lean_proves_check_is_false": True}


def test_one_round_fewer_and_two_values_of_rho_are_refused_in_lean():
    """The statements that Lean proved: J - 1 rounds are refused, and Link 4 forces one defect and one rho for both halves."""
    links = (DIR / "lean/LinksChainS.lean").read_text()
    for w in pc.WINDOWS.values():
        c = f"chainS32{w.suffix}"
        assert f"theorem {c}_one_round_fewer : {c}.check springsS {w.rounds - 1} = false" in links
    text = (DIR / "lean/LinksChainStep.lean").read_text()
    assert re.search(r"theorem link4_one_rho[^\n]*(\n +[^\n]*)*¬", text)
    assert "sorry" not in text and "native_decide" not in text
