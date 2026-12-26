"""The claim positive_density_pressure_under_cfl (physverify/schemes/euler_positivity.py): the Lean theorem and the
checker are about the same step, VERIFIED needs that theorem in the measured store, REFUTED an exact replay.

The seam: LEAN_LINES are the definitions of lean/PhysVerify/EulerPositivity.lean, `lean_step` is their transcription by
hand, and it equals the step the checker replays from the spec."""

import copy
import random
from fractions import Fraction as F

import pytest

from conftest import accepted, fake_lean_store
from physverify import schemes, spec_keys
from physverify.expr import intern, parse
from physverify.schemes import euler_positivity as E
from physverify.schemes import lean_cite, replay, systems
from physverify.schemes.convergence import ev

SPECS = lean_cite.ROOT / "specs" / "euler-positivity"
GOOD, BROKEN, OTHER = (schemes.load(SPECS / f"{n}.json") for n in
                       ("euler-rusanov-cfl-1", "broken-euler-rusanov-cfl-11-10", "euler-average-speed-cfl-1"))
LEAN_LINES = """
def vel (q : Cell K) : K := q.m / q.rho
def pressure (g : K) (q : Cell K) : K := (g - 1) * (q.E - q.m ^ 2 / (2 * q.rho))
  ⟨q.m, q.m * vel q + pressure g q, vel q * (q.E + pressure g q)⟩
def rusanov (a fl fr ql qr : K) : K := (fl + fr) / 2 - a / 2 * (qr - ql)
def speed (U : ZMod N → Cell K) (c : ZMod N → K) (j : ZMod N) : K := |vel (U j)| + c j
def faceSpeed (U : ZMod N → Cell K) (c : ZMod N → K) (j : ZMod N) : K := max (speed U c j) (speed U c (j + 1))
  ⟨rusanov a (flux g l).rho (flux g r).rho l.rho r.rho,
   rusanov a (flux g l).m (flux g r).m l.m r.m,
   rusanov a (flux g l).E (flux g r).E l.E r.E⟩
  ⟨(U i).rho - lam * ((faceFlux g U c i).rho - (faceFlux g U c (i - 1)).rho),
   (U i).m - lam * ((faceFlux g U c i).m - (faceFlux g U c (i - 1)).m),
   (U i).E - lam * ((faceFlux g U c i).E - (faceFlux g U c (i - 1)).E)⟩
""".strip("\n").splitlines()


@pytest.fixture
def store(monkeypatch, tmp_path):
    fake_lean_store(monkeypatch, tmp_path, accepted(*E.CITED, full="EulerPositivity.{}".format))


def row(spec):
    """(the claim's verdict, the row of the check)"""
    r = schemes.check(spec)
    (c,) = [v for v in r["claims"] if v["claim"] == E.CLAIM]
    return c["verdict"], next(x for x in r["checks"] if x["check"] == E.CHECK)


def changed(spec=GOOD, cfl=None, gamma=None, nf=None, **positivity):
    s = copy.deepcopy(spec)
    s["claims"]["positivity"].update(positivity)
    if cfl is not None:
        s["claims"]["positivity"]["cfl"] = str(cfl)
    if gamma is not None:
        s["params"]["gamma"] = str(gamma)
    if nf is not None:
        s["scheme"]["numerical_flux"] = nf
    return s


# ---------------------------------------------------------------- the seam

def lean_step(g, lam, U, c):
    """`step g lam U c` of the Lean file, by hand. U: cells (rho, m, E); c: the sound speeds."""
    n = len(U)
    vel = lambda q: q[1] / q[0]
    p = lambda q: (g - 1) * (q[2] - q[1] ** 2 / (2 * q[0]))
    flux = lambda q: (q[1], q[1] * vel(q) + p(q), vel(q) * (q[2] + p(q)))
    speed = lambda j: abs(vel(U[j % n])) + c[j % n]

    def face(j):
        a, l, r = max(speed(j), speed(j + 1)), U[j % n], U[(j + 1) % n]
        return [(fl + fr) / 2 - a / 2 * (qr - ql) for fl, fr, ql, qr in zip(flux(l), flux(r), l, r)]
    return [tuple(q - lam * (a - b) for q, a, b in zip(U[i], face(i), face(i - 1))) for i in range(n)]


def random_state(rng, g, n):
    """(cells, sound speeds): positive rational states with rational sound speeds, p = rho*c^2/g."""
    U, cs = [], []
    for _ in range(n):
        rho, u, c = F(rng.randint(1, 40), rng.randint(1, 20)), F(rng.randint(-30, 30), 7), F(rng.randint(1, 30), 11)
        U.append((rho, rho * u, rho * c ** 2 / g / (g - 1) + rho * u ** 2 / 2))
        cs.append(c)
    return U, cs


def checker_step(spec, U, lam):
    sys = systems.read(spec)
    new = replay.step(dict(zip(E.STATE, map(intern, sys["update"]))), [dict(zip(E.STATE, q)) for q in U], {"lam": lam})
    return [tuple(q[k] for k in E.STATE) for q in new]


def test_the_lean_definitions_are_the_transcribed_ones():
    text = E.LEAN_FILE.read_text().splitlines()
    for line in LEAN_LINES:
        assert text.count(line) == 1, line


def test_the_checkers_step_is_the_lean_step():
    rng = random.Random(20261226)
    for k in range(150):
        g, n, lam = F(rng.randint(11, 30), 10), 1 + k % 6, F(rng.randint(1, 30), 20)
        U, c = random_state(rng, g, n)
        assert checker_step(changed(gamma=g), U, lam) == lean_step(g, lam, U, c)


def test_random_steps_within_the_condition_stay_positive():
    rng = random.Random(1)
    for k in range(150):
        g, n = F(rng.randint(11, 30), 10), 1 + k % 6
        U, c = random_state(rng, g, n)
        lam = 1 / max(abs(q[1] / q[0]) + x for q, x in zip(U, c))
        cells = [dict(zip(E.STATE, q)) for q in checker_step(changed(gamma=g), U, lam)]
        assert all(q["rho"] > 0 and E.pressure(g, q) > 0 for q in cells)


def test_the_lean_statement_is_the_claim():
    text = " ".join(E.LEAN_FILE.read_text().split())
    assert ("theorem positive_iff_real (hN : 2 ≤ N) {g lam C : ℝ} (hg : 1 < g) (hlam : 0 < lam) (hC : 0 < C)") in text
    assert "lam * (|vel (U j)| + √(g * pressure g (U j) / (U j).rho)) ≤ C" in text
    assert "0 < (U j).rho ∧ 0 < pressure g (U j)" in text


# ---------------------------------------------------------------- the specs and the store

def test_the_committed_specs(store):
    verdict, r = row(GOOD)
    assert verdict == r["status"] == "VERIFIED" and "positive_iff_real" in r["detail"] and "sufficient" in r["detail"]
    assert "one forward-Euler step" in r["claim"] and "every periodic grid" in r["claim"]
    verdict, r = row(BROKEN)
    assert verdict == r["status"] == "REFUTED" and "rho = -1/20" in r["detail"]
    verdict, r = row(OTHER)
    assert verdict == r["status"] == "UNKNOWN" and "not the pinned one" in r["detail"]
    for s in (GOOD, BROKEN, OTHER):
        assert spec_keys.unread(s) == {}


@pytest.mark.parametrize("registry", [
    {}, accepted("sufficient", full="EulerPositivity.{}".format),
    accepted("positive_iff_real", full="EulerPositivity.{}".format), accepted(*E.CITED, full="Other.{}".format),
    {**accepted(*E.CITED, full="EulerPositivity.{}".format),
     "positive_iff_real": {**accepted("positive_iff_real", full="EulerPositivity.{}".format)["positive_iff_real"],
                           "axioms": ["sorryAx"]}}])
def test_without_the_theorems_in_the_store_it_is_unknown(monkeypatch, tmp_path, registry):
    fake_lean_store(monkeypatch, tmp_path, registry)
    assert row(GOOD)[0] == "UNKNOWN"
    assert row(BROKEN)[0] == "REFUTED"                     # a replay needs no store


def test_without_the_store_or_the_lean_file_it_is_unknown(store, monkeypatch, tmp_path):
    monkeypatch.setattr(E, "LEAN_FILE", tmp_path / "EulerPositivity.lean")
    assert row(GOOD)[0] == "UNKNOWN"
    monkeypatch.undo()
    monkeypatch.setattr(lean_cite, "_store_path", lambda: tmp_path / "missing.json")
    assert row(GOOD)[0] == "UNKNOWN"


# ---------------------------------------------------------------- the CFL number

@pytest.mark.parametrize("cfl", ["1", "1/2", "1/1000"])
def test_verified_up_to_one(store, cfl):
    assert row(changed(cfl=cfl))[0] == "VERIFIED"


@pytest.mark.parametrize("gamma", ["7/5", "5/3", "101/100", "3"])
@pytest.mark.parametrize("cfl", ["1000001/1000000", "11/10", "2", "50"])
def test_refuted_above_one(store, cfl, gamma):
    verdict, r = row(changed(cfl=cfl, gamma=gamma))
    assert verdict == "REFUTED"
    # the witness once more, by the transcription of the Lean step
    g, lam, w = F(gamma), F(r["witness"]["lam"]), r["witness"]
    U = [tuple(F(q[k]) for k in E.STATE) for q in w["periodic state"]]
    assert all(q[0] > 0 and (g - 1) * q[2] * g == q[0] and q[1] == 0 for q in U) and lam == F(cfl)      # sound speed 1
    new = lean_step(g, lam, U, [F(1)] * 2)
    assert [tuple(F(q[k]) for k in E.STATE) for q in w["state after the step"]] == new and new[w["cell"]][0] < 0


@pytest.mark.parametrize("cfl", ["0", "-1"])
def test_a_bound_no_state_meets_is_ill_posed(store, cfl):
    verdict, r = row(changed(cfl=cfl))
    assert verdict == r["status"] == "MALFORMED" and "empty set of states" in r["detail"]


def test_the_condition_is_compared_by_squares():
    q = lambda rho, u, p, g=F(7, 5): {"rho": F(rho), "m": F(rho) * u, "E": F(p) / (g - 1) + F(rho) * u ** 2 / 2}
    # c^2 = 7/5 * p/rho = 2, irrational c = 1.41421356...
    s = q(1, F(0), F(10, 7))
    assert E.meets_cfl(F(7, 5), s, F(1), F(141421357, 10 ** 8)) and not E.meets_cfl(F(7, 5), s, F(1), F(141421356, 10 ** 8))
    # C/lam - |u| < 0 with a large square: not met, whatever the squares say
    assert not E.meets_cfl(F(7, 5), q(1, F(-9), F(10, 7)), F(1), F(1))
    # equality is allowed
    assert E.meets_cfl(F(7, 5), q(1, F(-2), F(5, 7)), F(1), F(3))


# ---------------------------------------------------------------- mutations

NF = GOOD["scheme"]["numerical_flux"]
L, R = E._speed("L"), E._speed("R")
MAX = f"max({L}, {R})"
MUTATIONS = {
    "sign of the dissipation": [s.replace(f"/2 - {MAX}", f"/2 + {MAX}") for s in NF],
    "half the dissipation": [s.replace(f"{MAX}/2", f"{MAX}/4") for s in NF],
    "twice the dissipation": [s.replace(f"{MAX}/2", f"{MAX}*2") for s in NF],
    "only the left speed": [s.replace(MAX, f"({L})") for s in NF],
    "only the right speed": [s.replace(MAX, f"({R})") for s in NF],
    "min for max": [s.replace("max(", "min(") for s in NF],
    "no sound speed on the left": [s.replace(f"max({L}", "max(abs(mL/rhoL)") for s in NF],
    "gamma in one place": [NF[0].replace("gamma", "(6/5)", 1), *NF[1:]],
    "gamma as its value in one place": [NF[0].replace("gamma", "(7/5)", 1), *NF[1:]],
    "sum not halved": [NF[0].replace(")/2 - ", ")/1 - ", 1), *NF[1:]],
    "factor in the energy flux": [*NF[:2], f"101/100*({NF[2]})"],
    "sign of p in the energy flux": [*NF[:2], NF[2].replace("(EL + ", "(EL - ", 1)],
    "components exchanged": [NF[1], NF[0], NF[2]],
}


@pytest.mark.parametrize("name", MUTATIONS)
@pytest.mark.parametrize("cfl", ["1", "1/2"])
def test_a_mutated_flux_is_not_verified(store, name, cfl):
    assert MUTATIONS[name] != NF
    assert row(changed(nf=MUTATIONS[name], cfl=cfl))[0] in ("UNKNOWN", "REFUTED")


def test_another_flux_is_refuted_by_its_own_step(store):
    verdict, r = row(changed(nf=MUTATIONS["twice the dissipation"], cfl="1"))
    assert verdict == "REFUTED" and "exact replay" in r["detail"]
    assert row(changed(OTHER, cfl="11/10"))[0] == "REFUTED"


@pytest.mark.parametrize("edit", [
    lambda s: s["pde"]["flux"].reverse(),
    lambda s: s["pde"]["flux"].__setitem__(1, s["pde"]["flux"][1].replace("gamma - 1", "7/5 - 1")),
    lambda s: s["pde"]["flux"].__setitem__(1, s["pde"]["flux"][1].replace(" + ", " - ")),
    lambda s: s["pde"].update(domain={"rho": "positive", "m": "positive"}),
    lambda s: s["params"].update(k="2"),
    lambda s: s["pde"].update(parameters={"k": "positive"}),
])
def test_another_pde_or_parameter_is_not_verified(store, edit):
    s = copy.deepcopy(GOOD)
    edit(s)
    assert row(s)[0] == "UNKNOWN"


def test_an_unconfirmed_witness_refutes_nothing(monkeypatch):
    monkeypatch.setattr(E, "witness", lambda g, C: [{"rho": F(1), "m": F(0), "E": F(-1)}, {"rho": F(1), "m": F(0), "E": F(1)}])
    assert row(BROKEN)[0] == "UNKNOWN"                     # no real sound speed at the data
    monkeypatch.setattr(E, "witness", lambda g, C: [{"rho": r, "m": F(0), "E": 4 * r / (g * (g - 1))} for r in (F(1), F(1, 99))])
    verdict, r = row(BROKEN)                               # sound speed 2: a negative density outside the condition
    assert verdict == "UNKNOWN" and "CFL condition" in r["detail"]


# ---------------------------------------------------------------- input

@pytest.mark.parametrize("edit, why", [
    (lambda s: s["params"].pop("gamma"), "gamma is missing"),
    (lambda s: s.pop("params"), "gamma is missing"),
    (lambda s: s["params"].update(gamma="1"), "gamma = 1 is not > 1"),
    (lambda s: s["params"].update(gamma="1/2"), "gamma = 1/2 is not > 1"),
    (lambda s: (s.pop("params"), s["pde"].update(parameters={"gamma": "positive"})), "gamma is symbolic"),
    (lambda s: s["claims"]["positivity"].pop("cfl"), "claims.positivity.cfl is missing"),
    (lambda s: s.pop("claims"), "claims.positivity.cfl is missing"),
    (lambda s: s["claims"]["positivity"].update(cfl="fast"), "not read"),
    (lambda s: s["claims"]["positivity"].update(cfl=True), "not read"),
    (lambda s: s["claims"]["positivity"].update(cells=4), "claims.positivity.cells"),
    (lambda s: s["claims"]["positivity"].update(state_range=["0", "1"]), "claims.positivity.state_range"),
])
@pytest.mark.parametrize("cfl", ["1", "2"])
def test_what_the_claim_cannot_read_is_unknown(store, edit, why, cfl):
    s = changed(cfl=cfl)
    edit(s)
    verdict, r = row(s)
    assert verdict == "UNKNOWN" and why in r["detail"]


@pytest.mark.parametrize("block", ["positivity", "ssp"])
@pytest.mark.parametrize("cfl", ["1", "2"])
def test_a_runge_kutta_stepper_is_unknown(store, block, cfl):
    for method in ("ssprk22", "ssprk33", "rk4", "leapfrog", {"butcher": {"A": [["0", "0"], ["1", "0"]], "b": ["1/2", "1/2"]}}):
        s = changed(cfl=cfl)
        s["claims"].setdefault(block, {})["method"] = method
        assert row(s)[0] == "UNKNOWN", method
    s["claims"][block]["method"] = "forward_euler"
    assert row(s)[0] == ("VERIFIED" if cfl == "1" else "REFUTED")


def test_the_denominators_are_not_zero_on_the_claimed_set(store):
    """Every denominator the spec writes is rho or 2*rho of a cell, and rho > 0; gamma is in none. Without the
    declaration rho > 0 a state with rho = 0 is in the spec's domain, and the claim is not VERIFIED."""
    dens = schemes._denominators(GOOD)
    assert set(dens) == {"rho", "2 * rho", "rhoL", "2 * rhoL", "rhoR", "2 * rhoR"}
    assert schemes.reached(GOOD) == [] and schemes.undefined_state(GOOD) is None
    s = copy.deepcopy(GOOD)
    del s["pde"]["domain"]
    assert row(s)[0] != "VERIFIED"


def test_the_flux_written_by_hand():
    """PINNED is built from strings; here are its values from the formulas, in floats."""
    q = dict(rhoL=1.0, mL=0.5, EL=2.0, rhoR=0.25, mR=-0.5, ER=3.0, gamma=1.4)
    p = {s: 0.4 * (q["E" + s] - q["m" + s] ** 2 / (2 * q["rho" + s])) for s in "LR"}
    a = max(abs(q["m" + s] / q["rho" + s]) + (1.4 * p[s] / q["rho" + s]) ** 0.5 for s in "LR")
    f = {s: (q["m" + s], q["m" + s] ** 2 / q["rho" + s] + p[s], q["m" + s] / q["rho" + s] * (q["E" + s] + p[s])) for s in "LR"}
    for k, (name, text) in enumerate(zip(E.STATE, E.PINNED["numerical_flux"])):
        want = (f["L"][k] + f["R"][k]) / 2 - a / 2 * (q[name + "R"] - q[name + "L"])
        assert float(ev(parse(text), q)) == pytest.approx(want, rel=1e-12)
