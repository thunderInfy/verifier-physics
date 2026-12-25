"""The chain for V = a1 q^2 + a2 q^4 + a3 q^6 (`physverify/pipeline_family.py`), without Lean.

The Lean runs, right and wrong chains, are in the record of research/lagrangian-to-code/lean/check_family.py. The tests
here compare that record with the files, and check the derivation, the refusals, the rows and the C program.

No assert mentions a `Kernel` (see tests/test_pipeline_quartic.py)."""
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import kernel_c, lean_backend, pipeline as pl, pipeline_family as pf, pipeline_quartic as pq
from physverify.expr import parse
from physverify.kernel import qvalue

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "research/lagrangian-to-code"
RECORD = json.loads((DIR / "lean/check_family.json").read_text())
FILES = {n: json.loads((DIR / f"{n}.json").read_text()) for n in ("sextic", "sextic-other", "sextic-stiff", "sextic-stiffer")}
SEXTIC, OTHER, STIFF, STIFFER = FILES.values()
STANDARD = {"propext", "Classical.choice", "Quot.sound"}


def spec_of(a1=None, a2=None, a3=None, h="1/8", E="1") -> dict:
    """An input file; a coefficient that is None has no term."""
    values = {k: v for k, v in (("a1", a1), ("a2", a2), ("a3", a3)) if v is not None}
    terms = "".join(f" - {k}*q^{pf.POWERS[k]}" for k in values)
    return {"name": "test", "coordinates": ["q"], "symbols": {s: pf.SYMBOLS[s] for s in ("q", *values)},
            "lagrangian": f"q_dot^2/2{terms}", "domain": [], "integrator": "energy-keeping",
            "values": values | {"h": h, "E": E}}


def derived(spec=SEXTIC) -> pf.Derived:
    return pf.derive(pf.load(spec))


def answer(but=(), ok=True):
    """A stand-in for `lean_backend.check_batch`: `ok` for every theorem, the opposite for those in `but`."""
    def check(items, **_):
        good = {n: ok != (n in but) for n, _, _ in items}
        return {n: lean_backend.LeanResult(g, set(), "" if g else "error: stand-in") for n, g in good.items()}
    return check


@pytest.fixture
def no_c(monkeypatch):
    monkeypatch.setattr(pl, "c_test", lambda *_: (pl.TESTED, ""))
    monkeypatch.setattr(pf, "drifts", lambda *_: [(5000, Fraction(1, 10 ** 12))])


# --- derivation ---

def test_what_is_derived_for_the_sextic():
    d = derived()
    assert set(SEXTIC) == pl.KEYS | {"values"}              # no equation, energy or program in the input
    assert d.eom == "-2*a1*q - 4*a2*q^3 - 6*a3*q^5"
    assert d.energy == "(q_dot^2 + 2*a1*q^2 + 2*a2*q^4 + 2*a3*q^6)/2"
    assert d.hamiltonian == "(4*p^2 + 4*q^2 + 2*q^4 + q^6)/8"
    D = "(q + y)*(0.5 + (0.25*(q*q + y*y) + 0.125*((q*q)*(q*q) + (q*q)*(y*y) + (y*y)*(y*y))))"
    assert d.program == pq.program(D, 18)
    assert (d.cert["c"], d.cert["N"]) == (Fraction(1227, 16), 229400959014)


@pytest.mark.parametrize("spec", [SEXTIC, OTHER, spec_of("1", None, "1/16", E="1/2"), spec_of("1/4", "3/16", E="2"),
                                  spec_of(None, None, "1/64")])
def test_slope_and_defect(spec):
    """D is the difference quotient of V, and the defect is (h/2) (a2 s d^2 + a3 (5 s^3 d^2 + 3/8 s d^4))."""
    d = derived(spec)
    v = d.values
    slope, defect, Ld = parse(pf.numeric(v)[0]), parse(d.defect), parse(d.discrete_lagrangian)
    V = lambda q: v["a1"] * q ** 2 + v["a2"] * q ** 4 + v["a3"] * q ** 6  # noqa: E731
    for q, y in ((Fraction(1), Fraction(2)), (Fraction(-3, 2), Fraction(5, 7)), (Fraction(0), Fraction(1, 3))):
        at = {"q_0": q, "q_1": y, **v}
        s, diff = (q + y) / 2, y - q
        by_hand = v["h"] / 2 * (v["a2"] * s * diff ** 2 + v["a3"] * (5 * s ** 3 * diff ** 2 + Fraction(3, 8) * s * diff ** 4))
        assert qvalue(slope, {"q": q, "y": y}) * diff == V(y) - V(q)
        assert qvalue(defect, at) == by_hand
        assert qvalue(Ld, at) == v["h"] * ((diff / v["h"]) ** 2 / 2 - V(s))


def test_the_defect_is_that_of_the_quartic_when_a3_is_absent():
    assert derived(spec_of("1/2", "1/4")).defect == "1/2*h*a2*((q_0 + q_1)/2)*(q_1 - q_0)^2"
    assert derived(spec_of("1/2")).defect == "0"


def test_decimal_is_exact():
    for x in (Fraction(1, 2), Fraction(3, 64), Fraction(5), Fraction(1, 2 ** 20), Fraction(17, 8)):
        assert Fraction(pf.decimal(x)) == x


def test_the_statements_round_up():
    d = derived()
    b, c, D = pf.bounds(d), d.cert, pf.generator().fam_d([d.values[a] for a in pf.POWERS], d.cert["Qb"],
                                                         d.cert["Qb"] + d.values["h"] * d.cert["R"])
    rho = c["L"] ** 18 * d.values["h"] / 2 * D
    assert rho <= b.rho <= rho * Fraction(101, 100)
    assert 2 * c["R"] * b.rho <= b.exact_step <= 2 * c["R"] * b.rho * Fraction(101, 100)
    assert b.step == c["c"] * Fraction(1, 2 ** 53) * d.values["E"]


# --- the number of iterations ---

@pytest.mark.parametrize("spec, count", [
    (SEXTIC, 18), (OTHER, 18), (spec_of("1/2", "7/32", "7/32"), 19), (spec_of("1/2", "1/4", "1/4"), 20), (STIFF, 35),
    (STIFFER, 59), (spec_of("1/2", "2", "2"), 76)])
def test_the_count_is_the_smallest_that_the_rule_allows(spec, count):
    """At least 18, and the residual after the iterations is at most 1/16 of the rounding part S0."""
    d = derived(spec)
    c, h = d.cert, d.values["h"]
    first = h / 2 * pf.generator().fam_d([d.values[a] for a in pf.POWERS], c["Qb"], c["Qb"] + h * c["R"])
    assert c["J"] == count and c["L"] ** count * first <= c["S0"] / 16
    assert count == 18 or c["L"] ** (count - 1) * first > c["S0"] / 16


def test_program_statements_and_row_have_the_one_count():
    d = derived(STIFFER)
    assert d.program == pq.program(pf.numeric(d.values)[0], 59) and "; 59 times: (" in d.program_text
    items = {i.name: i.statement for i in pf.lean_items(d)}
    assert items[pl.PIN] == "cProgram = prog pot.D 59" and items["check_step"] == "cert.checkStep pot 59 = true"
    row = pf._what(d, 5)
    assert "stops after 59 iterations" in row and "the untrusted proposer chose" in row


def test_the_cap(monkeypatch):
    """One below the count needed refuses, the count itself does not."""
    gen = pf.generator()
    monkeypatch.setattr(gen, "MAX_J", 58)
    with pytest.raises(pl.Refused, match="L = 0.545, so 59 are needed, and the cap is 58"):
        derived(STIFFER)
    monkeypatch.setattr(gen, "MAX_J", 59)
    assert derived(STIFFER).cert["J"] == 59


@pytest.mark.parametrize("below_one, least", [(1, 10 ** 24), (2 ** 20, 10 ** 18), (2 ** 60, 10 ** 6)])
def test_a_contraction_near_one_is_counted_at_once(below_one, least):
    """The powers of such an L are not computed exactly: the count is far above the cap."""
    count = pf.generator().smallest_count(1 - Fraction(below_one, 2 ** 80), Fraction(1), Fraction(1, 2 ** 53))
    assert count > least


# --- dispatch and refusals ---

def test_the_file_decides_the_module(tmp_path):
    assert pl.system(DIR / "sextic.json") is pf and pl.system(DIR / "sextic-other.json") is pf
    assert pl.system(DIR / "quartic.json") is pq and pl.system(DIR / "oscillator.json") is pl


def refusal(spec, tmp_path, capsys) -> str:
    f = tmp_path / "in.json"
    f.write_text(json.dumps(spec))
    assert pl.main([str(f), "--out", str(tmp_path / "out")]) == 3
    assert not (tmp_path / "out").exists()
    out = capsys.readouterr().out
    assert out.startswith("REFUSED: ")
    return out


def with_values(**change) -> dict:
    return {**SEXTIC, "values": {k: v for k, v in (SEXTIC["values"] | change).items() if v is not None}}


@pytest.mark.parametrize("spec, why", [
    (with_values(a1="1/6"), "the value 1/6 of a1 is not a short dyadic rational"),
    (with_values(a1="1/2097152"), "not a short dyadic rational"),
    (with_values(h="0.1"), "the value 0.1 of h is not a short dyadic rational"),
    (with_values(a2="-1/4"), "the value of a2 must be at least 0"),
    (with_values(h="0"), "the value of h must be positive"),
    (with_values(E="0"), "the value of E must be positive"),
    (with_values(a3=0.125), "must be a rational number in quotes"),
    (with_values(a3="nan"), "must be a rational number in quotes"),
    (with_values(a1="0", a2="0", a3="0"), "all coefficients are 0"),
    (with_values(E=None), "must have exactly the keys"),
    (with_values(a4="1"), "must have exactly the keys"),
    ({**SEXTIC, "values": None}, "must have exactly the keys"),
    ({**SEXTIC, "lagrangian": SEXTIC["lagrangian"].replace("q^4", "q^3")}, "-a2*q^3 is not one of"),
    ({**SEXTIC, "lagrangian": SEXTIC["lagrangian"].replace("q^6", "q^8")}, "-a3*q^8 is not one of"),
    ({**SEXTIC, "lagrangian": SEXTIC["lagrangian"].replace("- a3", "+ a3")}, "a3*q^6 is not one of"),
    ({**SEXTIC, "lagrangian": SEXTIC["lagrangian"].replace("q_dot^2/2", "q_dot^2")}, "the kinetic term must be q_dot^2/2"),
    ({**SEXTIC, "lagrangian": SEXTIC["lagrangian"] + " - a1*q*q_dot"}, "the kinetic term must be q_dot^2/2"),
    ({**SEXTIC, "lagrangian": "q_dot^2/2 - a1*cos(q)"}, "not a polynomial"),
    ({**SEXTIC, "lagrangian": "q_dot^2/2"}, "there is no potential"),
    ({**SEXTIC, "domain": ["a1 > 0"]}, "the domain must be the empty list"),
    ({**SEXTIC, "symbols": SEXTIC["symbols"] | {"a1": {"dim": "T^-1"}}}, "exactly the symbols"),
    ({**SEXTIC, "eom": "q_ddot = -q"}, ""),
    ({**SEXTIC, "integrator": "midpoint"}, ""),
    ({k: v for k, v in SEXTIC.items() if k != "values"}, ""),
    (spec_of("1/2", "9/4", "9/4"), "too many iterations: L = 0.732, so 112 are needed, and the cap is 96"),
    (spec_of("1/2", "1", "1", E="2"), "no ball: the bound of |m| grows without limit"),
])
def test_refused_with_the_reason(spec, why, tmp_path, capsys):
    assert why in refusal(spec, tmp_path, capsys)


# --- rows ---

def test_all_links_when_lean_accepts_everything(no_c):
    rs, worked = pf.run_chain(derived(), check=answer())
    assert [r.verdict for r in rs] == [pl.VERIFIED] * 7 + [pl.TESTED] and pl.exit_code(rs) == 0
    for r in rs[3:6]:
        assert "at a1 = 1/2, a2 = 1/4, a3 = 1/8" in r.what
    assert "proved (every run in the range)" in worked


def test_without_lean_the_lean_rows_are_unknown(no_c):
    rs, worked = pf.run_chain(derived(), check=answer(ok=False))
    assert [r.verdict for r in rs] == [pl.UNKNOWN] * 7 + [pl.TESTED] and pl.exit_code(rs) == 1
    assert "no bound is proved here" in worked


ALL = {4, 5, 6, "7a"}


@pytest.mark.parametrize("name, links", [
    (pf.SAME_L, {3, 4, 5, 6, "7a"}), (pl.PIN, ALL), (pf.VALUES, ALL), (pf.COEFS, ALL), (pf.ENERGY, ALL),
    *((n, ALL) for n in pf.CHECKS), ("link2_energy", {2}), ("link3", {3}), ("link4", {4}),
    ("energy_of_lagrangian", {5, 6, "7a"}), ("link5", {5}), ("link6", {6, "7a"}), ("reads_back", {"7a"}),
    ("text_to_bound", {"7a"})])
def test_each_link_needs_all_its_theorems(name, links, no_c):
    d = derived()
    items = pf.lean_items(d)
    assert name in [i.name for i in items]
    for rs, _ in (pf.run_chain(d, check=answer([name]), items=items),
                  pf.run_chain(d, check=answer(), items=[i for i in items if i.name != name])):
        assert {r.link for r in rs[:7] if r.verdict != pl.VERIFIED} == links


def test_a_measured_drift_above_the_bound_fails_link_7b(no_c, monkeypatch):
    d = derived()
    monkeypatch.setattr(pf, "drifts", lambda *_: [(5000, 5001 * pf.bounds(d).step)])
    rs, _ = pf.run_chain(d, check=answer())
    assert rs[6].verdict == pl.VERIFIED and rs[7].verdict == pl.TEST_FAILED and pl.exit_code(rs) == 1


# --- C: a TEST ---

@pytest.mark.parametrize("spec", FILES.values(), ids=FILES)
def test_c_and_one_run(spec, tmp_path, monkeypatch):
    monkeypatch.setattr(pf, "RUN_STEPS", 20000)
    d = derived(spec)
    K = d.kernel()
    source, starts = kernel_c.emit(K), pf.starts(d)
    assert all(pf.energy(d)(pl.doubles(K, s)) <= 2 * d.values["E"] for s in starts)
    verdict, why = pl.c_test(K, source, tmp_path, starts)
    assert verdict == pl.TESTED, why
    drift = pf.drifts(d, K, tmp_path / "main")
    assert drift[-1][0] == 20000 and 0 < max(x for _, x in drift) and not pf.above_bound(d, drift)
    first = re.search(r"0\.\d+|\(\d+\.0 / \d+\.0\)", source)[0]
    changed, _ = pl.c_test(K, source.replace(first, f"({first} * 1.0000000000000002)"), tmp_path, starts)
    assert changed == pl.TEST_FAILED


# --- the record of the Lean runs ---

def ask(body: str):
    """Run statements about the checker `c` in a process of their own; they set `out`."""
    code = (f"import sys, json\nsys.dont_write_bytecode = True\nsys.path.insert(0, {str(DIR / 'lean')!r})\n"
            f"import check_family as c\n{body}\nprint(json.dumps(out))\n")
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT, timeout=120)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def test_the_record_belongs_to_the_files():
    now = ask("import hashlib\nfrom pathlib import Path\n"
              "out = [c.sources(), c.base.sha256(Path(c.__file__)), c.base.sha256(c.base.LEAN / 'lake-manifest.json'),"
              " (c.base.LEAN / 'lean-toolchain').read_text().strip(),"
              " {n: hashlib.sha256(c.text(c.derived(n)).encode()).hexdigest() for n in c.POTENTIALS},"
              " {n: sorted(w[2], key=str) for n, w in c.wrong(c.derived('sextic'), c.derived(c.STIFFEST)).items()},"
              " {n: [s for _, s, _ in c.too_few(c.derived(n))] for n in [c.STIFFEST]}]")
    assert now == [RECORD["sources"], RECORD["check_py_sha256"], RECORD["lake_manifest_sha256"], RECORD["toolchain"],
                   {n: r["chain_sha256"] for n, r in RECORD["potentials"].items()},
                   {n: w["must_not_be_verified"] for n, w in RECORD["wrong"].items()},
                   {n: list(few) for n, few in RECORD["too_few"].items()}]


def test_lean_accepted_all_potentials():
    assert set(RECORD["potentials"]) == set(FILES)
    for name, r in RECORD["potentials"].items():
        assert r["links"] == dict.fromkeys([*"123456", "7a"], pl.VERIFIED) and not r["rejected"]
        assert set().union(*r["axioms"].values()) <= STANDARD
        assert set(r["axioms"]) == {i.name for i in pf.lean_items(derived(FILES[name]))}
        assert r["wall_s"] < 300 and r["peak_kb"] < 6 * 1024 ** 2


def test_lean_rejected_every_wrong_chain():
    assert len(RECORD["wrong"]) == 11
    for name, w in RECORD["wrong"].items():
        assert w["must_not_be_verified"] and w["rejected"], name
        assert all(w["links"][str(n)] == pl.UNKNOWN for n in w["must_not_be_verified"]), name


def test_lean_proved_that_fewer_iterations_fail():
    """The same certificate, and so the same rho and c, with 58 iterations and with 18."""
    few = RECORD["too_few"]["sextic-stiffer"]
    assert set(few) == {"cert.checkStep pot 58 = false", "cert.checkStep pot 18 = false"}
    assert all(set(axioms) <= STANDARD for axioms in few.values())


def test_nothing_is_written_for_one_potential():
    """The Lean files differ only in the generated part, and the program names no potential."""
    general = [pf.preamble(derived(s)).split("/-! ### Generated from the input file -/")[0] for s in FILES.values()]
    assert len(set(general)) == 1
    assert "sextic" not in Path(pf.__file__).read_text()


def test_the_statements_have_the_program_and_the_numbers_of_the_file():
    d = derived(OTHER)
    items = {i.name: i.statement for i in pf.lean_items(d)}
    assert items[pl.PIN] == "cProgram = prog pot.D 18"
    assert items["link4"].startswith("Link4 cProgram discreteLagrangian energyH defect (1/8) (3/8) (5/32) (3/64) ")
    assert items["link5"].startswith("Link5 cProgram energyH (1/8) (3/2) ") and items["link5"].endswith(" 225902870554")
    assert items["link6"].startswith("Link6 cProgram energyH (1/8) (3/2) ") and items["link6"].endswith(" 225902870554")
    same = f"def cProgram : Prog := {d.kernel().lean_prog()}\n" in pf.preamble(d)
    assert same
