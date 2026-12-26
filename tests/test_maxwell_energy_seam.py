"""The claim em_energy_nonincreasing_under_cfl (physverify/schemes/maxwell_energy.py): the Lean theorems and the checker
are about the same step, VERIFIED needs those theorems in the measured store, REFUTED an exact replay.

The seam: LEAN_LINES are the definitions of lean/PhysVerify/MaxwellEnergy.lean, `lean_step`, `lean_rk2`, `lean_rk3` and
`lean_energy` are their transcription by hand, and they equal the step, the Runge-Kutta steps with the checker's Butcher
matrices and the energy the checker uses."""

import copy
import random
from fractions import Fraction as F

import pytest

from conftest import accepted, fake_lean_store
from physverify import schemes, spec_keys
from physverify.expr import intern, parse
from physverify.schemes import lean_cite, replay, ssp, systems
from physverify.schemes import maxwell_energy as M
from physverify.schemes.convergence import ev

SPECS = lean_cite.ROOT / "specs" / "maxwell-energy"
GOOD, BROKEN, QUARTER, RK3, RK3_ABOVE = ALL = [schemes.load(SPECS / f"{n}.json") for n in (
    "maxwell-rusanov-cfl-1", "broken-maxwell-rusanov-cfl-11-10", "broken-maxwell-quarter-viscosity-cfl-1",
    "maxwell-rusanov-ssprk33-cfl-1", "maxwell-rusanov-ssprk33-cfl-11-10")]
FULL = "MaxwellEnergy.{}".format
LEAN_LINES = """
def flux (c : K) (q : Cell K) : Cell K := ⟨c ^ 2 * q.B, q.E⟩
def rusanov (c fl fr ql qr : K) : K := (fl + fr) / 2 - c / 2 * (qr - ql)
def faceFlux (c : K) (U : ZMod N → Cell K) (j : ZMod N) : Cell K :=
  ⟨rusanov c (flux c (U j)).E (flux c (U (j + 1))).E (U j).E (U (j + 1)).E,
   rusanov c (flux c (U j)).B (flux c (U (j + 1))).B (U j).B (U (j + 1)).B⟩
def step (c lam : K) (U : ZMod N → Cell K) (i : ZMod N) : Cell K :=
  ⟨(U i).E - lam * ((faceFlux c U i).E - (faceFlux c U (i - 1)).E),
   (U i).B - lam * ((faceFlux c U i).B - (faceFlux c U (i - 1)).B)⟩
def energy [NeZero N] (c : K) (U : ZMod N → Cell K) : K := ∑ i, ((U i).E ^ 2 + c ^ 2 * (U i).B ^ 2) / 2
def mix (a b : K) (U V : ZMod N → Cell K) (i : ZMod N) : Cell K :=
  ⟨a * (U i).E + b * (V i).E, a * (U i).B + b * (V i).B⟩
  mix (1 / 2) (1 / 2) U (step c lam (step c lam U))
  mix (1 / 3) (2 / 3) U (step c lam (mix (3 / 4) (1 / 4) U (step c lam (step c lam U))))
""".strip("\n").splitlines()


@pytest.fixture
def store(monkeypatch, tmp_path):
    fake_lean_store(monkeypatch, tmp_path, accepted(*M.CITED, full=FULL))


def row(spec):
    """(the claim's verdict, the row of the check)"""
    r = schemes.check(spec)
    (c,) = [v for v in r["claims"] if v["claim"] == M.CLAIM]
    return c["verdict"], next(x for x in r["checks"] if x["check"] == M.CHECK)


def changed(spec=GOOD, cfl=None, c=None, nf=None, method=None, ssp_method=None):
    s = copy.deepcopy(spec)
    if cfl is not None:
        s["claims"]["em_energy"]["cfl"] = str(cfl)
    if c is not None:
        s["params"]["c"] = str(c)
    if nf is not None:
        s["scheme"]["numerical_flux"] = nf
    if method is not None:
        s["claims"]["em_energy"]["method"] = method
    if ssp_method is not None:
        s["claims"]["ssp"] = {"method": ssp_method}
    return s


# ---------------------------------------------------------------- the seam

def lean_step(c, lam, U):
    """`step c lam U` of the Lean file, by hand. U: cells (E, B)."""
    n = len(U)
    flux = lambda q: (c ** 2 * q[1], q[0])
    rusanov = lambda fl, fr, ql, qr: (fl + fr) / 2 - c / 2 * (qr - ql)
    face = lambda j: [rusanov(*x) for x in zip(flux(U[j % n]), flux(U[(j + 1) % n]), U[j % n], U[(j + 1) % n])]
    return [tuple(q - lam * (a - b) for q, a, b in zip(U[i], face(i), face(i - 1))) for i in range(n)]


def lean_energy(c, U):
    return sum((e ** 2 + c ** 2 * b ** 2) / 2 for e, b in U)


def mix(a, b, U, V):
    return [(a * u[0] + b * v[0], a * u[1] + b * v[1]) for u, v in zip(U, V)]


def lean_rk2(c, lam, U):
    S = lambda V: lean_step(c, lam, V)
    return mix(F(1, 2), F(1, 2), U, S(S(U)))


def lean_rk3(c, lam, U):
    S = lambda V: lean_step(c, lam, V)
    return mix(F(1, 3), F(2, 3), U, S(mix(F(3, 4), F(1, 4), U, S(S(U)))))


LEAN = {"forward_euler": lean_step, "ssprk22": lean_rk2, "ssprk33": lean_rk3}


def cells(U):
    return [dict(zip(M.STATE, q)) for q in U]


def checker_step(spec, U, lam):
    sys = systems.read(spec)
    new = replay.step(dict(zip(M.STATE, map(intern, sys["update"]))), cells(U), {"lam": lam})
    return [tuple(q[k] for k in M.STATE) for q in new]


def checker_rk(spec, method, U, lam):
    """The Runge-Kutta step with the checker's Butcher matrix K: stage i is U + sum_j K[i][j]*(S(stage j) - stage j), the
    last row of K gives the new state, S is the checker's own Euler step."""
    stages, increments = [], []
    for line in ssp.method_K(method)[0]:
        stages.append([tuple(q[k] + sum(F(a) * d[i][k] for a, d in zip(line, increments)) for k in (0, 1))
                       for i, q in enumerate(U)])
        new = checker_step(spec, stages[-1], lam)
        increments.append([tuple(x - y for x, y in zip(p, q)) for p, q in zip(new, stages[-1])])
    return stages[-1]


def samples(seed):
    """(c, lam, cells): random rationals with c != 1, on 1, 2, 3 and 5 cells."""
    rng = random.Random(seed)
    value = lambda: F(rng.randint(-30, 30), rng.randint(1, 9))
    for k in range(80):
        c = F(rng.choice([n for n in range(1, 30) if n not in (7, 11, 13)]), rng.choice((7, 11, 13)))
        yield c, F(rng.randint(1, 30), 20), [(value(), value()) for _ in range((1, 2, 3, 5)[k % 4])]


def test_the_lean_definitions_are_the_transcribed_ones():
    text = M.LEAN_FILE.read_text().splitlines()
    for line in LEAN_LINES:
        assert text.count(line) == 1, line


def test_the_checkers_step_and_energy_are_the_lean_ones():
    for c, lam, U in samples(20261226):
        assert checker_step(changed(c=c), U, lam) == lean_step(c, lam, U)
        assert M.energy(c, cells(U)) == lean_energy(c, U)


@pytest.mark.parametrize("method", list(M.THEOREMS))
def test_the_runge_kutta_steps_with_the_checkers_matrices_are_the_lean_ones(method):
    for c, lam, U in samples(3):
        assert checker_rk(changed(c=c), method, U, lam) == LEAN[method](c, lam, U)


def test_the_three_steps_differ():
    """The comparison above can tell them apart."""
    c, lam, U = next(x for x in samples(3) if len(x[2]) == 5)
    assert len({str(f(c, lam, U)) for f in LEAN.values()}) == 3


def test_random_steps_within_the_condition_do_not_gain_energy():
    for c, _, U in samples(5):
        for step in LEAN.values():
            assert lean_energy(c, step(c, 1 / c, U)) <= lean_energy(c, U)


def test_the_lean_statements_are_the_claims():
    text = " ".join(M.LEAN_FILE.read_text().split())
    assert ("theorem energy_iff (hN : 2 ≤ N) {c lam : K} (hc : 0 < c) (hlam : 0 < lam) : "
            "(∀ U : ZMod N → Cell K, energy c (step c lam U) ≤ energy c U) ↔ c * lam ≤ 1") in text
    for name, step in (("nonincreasing", "step"), ("ssp_rk2", "rk2"), ("ssp_rk3", "rk3")):
        head = text.partition(f"theorem {name} ")[2].partition(" := ")[0]
        assert "(h : c * lam ≤ 1)" in head and head.endswith(f"energy c ({step} c lam U) ≤ energy c U"), name


# ---------------------------------------------------------------- the specs and the store

def test_the_committed_specs(store):
    assert all(s["params"] == {"c": "2"} and spec_keys.unread(s) == {} for s in ALL)
    verdict, r = row(GOOD)
    assert verdict == r["status"] == "VERIFIED" and "energy_iff" in r["detail"] and "nonincreasing" in r["detail"]
    assert "one forward-Euler step" in r["claim"] and "every periodic grid" in r["claim"]
    assert "H = sum_i (E_i^2 + c^2*B_i^2)/2" in r["claim"] and "any number of steps" in r["detail"]
    verdict, r = row(BROKEN)
    assert verdict == r["status"] == "REFUTED"
    assert (r["witness"]["energy before"], r["witness"]["energy after"]) == ("1/2", "61/100")          # gains 11/100
    verdict, r = row(QUARTER)
    assert verdict == r["status"] == "REFUTED"
    assert (r["witness"]["energy before"], r["witness"]["energy after"]) == ("2", "5/2")
    verdict, r = row(RK3)
    assert verdict == r["status"] == "VERIFIED" and "one SSP-RK3 step" in r["claim"] and "sufficient bound" in r["detail"]
    assert "ssp_rk3" in r["detail"] and "energy_iff" not in r["detail"] and "holds only for" not in r["detail"]
    verdict, r = row(RK3_ABOVE)
    assert verdict == r["status"] == "UNKNOWN" and "forward Euler only" in r["detail"]


def test_the_spike_misses_the_quarter_viscosity():
    spike, wave = M.witnesses(F(2)).values()
    for data, grows in ((spike, False), (wave, True)):
        U = [(q["E"], q["B"]) for q in data]
        assert (lean_energy(F(2), checker_step(QUARTER, U, F(1, 2))) > lean_energy(F(2), U)) is grows


@pytest.mark.parametrize("registry", [
    {}, *({k: v for k, v in accepted(*M.CITED, full=FULL).items() if k != gone} for gone in ("energy_iff", "nonincreasing")),
    accepted(*M.CITED, full="Other.{}".format),
    {**accepted(*M.CITED, full=FULL), "energy_iff": {**accepted("energy_iff", full=FULL)["energy_iff"], "axioms": ["sorryAx"]}}])
def test_without_the_theorems_in_the_store_it_is_unknown(monkeypatch, tmp_path, registry):
    fake_lean_store(monkeypatch, tmp_path, registry)
    assert row(GOOD)[0] == "UNKNOWN"
    assert row(BROKEN)[0] == "REFUTED"                     # a replay needs no store


@pytest.mark.parametrize("method, theorem", [("ssprk22", "ssp_rk2"), ("ssprk33", "ssp_rk3")])
def test_each_stepper_needs_its_own_theorem(monkeypatch, tmp_path, method, theorem):
    fake_lean_store(monkeypatch, tmp_path, accepted(theorem, full=FULL))
    assert row(changed(method=method))[0] == "VERIFIED"
    fake_lean_store(monkeypatch, tmp_path, accepted(*(n for n in M.CITED if n != theorem), full=FULL))
    assert row(changed(method=method))[0] == "UNKNOWN"


def test_without_the_store_or_the_lean_file_it_is_unknown(store, monkeypatch, tmp_path):
    with monkeypatch.context() as m:
        m.setattr(M, "LEAN_FILE", tmp_path / "MaxwellEnergy.lean")
        assert row(GOOD)[0] == row(RK3)[0] == "UNKNOWN"
    assert row(GOOD)[0] == row(RK3)[0] == "VERIFIED"
    monkeypatch.setattr(lean_cite, "_store_path", lambda: tmp_path / "missing.json")
    assert row(GOOD)[0] == row(RK3)[0] == "UNKNOWN"


# ---------------------------------------------------------------- the CFL number

@pytest.mark.parametrize("c", ["2", "1", "1/3", "299792458"])
@pytest.mark.parametrize("cfl", ["1", "1/2", "1/1000"])
def test_verified_up_to_one(store, cfl, c):
    assert row(changed(cfl=cfl, c=c))[0] == "VERIFIED"


@pytest.mark.parametrize("c", ["2", "1", "1/3", "299792458"])
@pytest.mark.parametrize("cfl", ["1000001/1000000", "11/10", "2", "50"])
def test_refuted_above_one(store, cfl, c):
    verdict, r = row(changed(cfl=cfl, c=c))
    assert verdict == "REFUTED"
    # the witness once more, by the transcription of the Lean step; the gain of the spike is C*(C - 1)
    w, C, c = r["witness"], F(cfl), F(c)
    U = [tuple(F(q[k]) for k in M.STATE) for q in w["periodic state"]]
    new = lean_step(c, F(w["lam"]), U)
    assert c * F(w["lam"]) == C and [tuple(F(q[k]) for k in M.STATE) for q in w["state after the step"]] == new
    assert lean_energy(c, new) - lean_energy(c, U) == C * (C - 1) == F(w["energy after"]) - F(w["energy before"])


@pytest.mark.parametrize("method", [None, "ssprk33"])
@pytest.mark.parametrize("cfl", ["0", "-1"])
def test_a_bound_no_step_meets_is_ill_posed(store, cfl, method):
    verdict, r = row(changed(cfl=cfl, method=method))
    assert verdict == r["status"] == "MALFORMED" and "empty set of steps" in r["detail"]


# ---------------------------------------------------------------- the stepper

EULER_AS_TABLE = {"butcher": {"A": [["0"]], "b": ["1"]}}


@pytest.mark.parametrize("where", [("method",), ("ssp_method",), ("method", "ssp_method")])
@pytest.mark.parametrize("method", ["ssprk22", "ssprk33"])
def test_one_stated_stepper_counts_for_everything(store, where, method):
    stated = {k: method for k in where}
    verdict, r = row(changed(cfl="1", **stated))
    assert verdict == "VERIFIED" and r["witness"]["lean theorem"] == M.THEOREMS[method][0]
    assert row(changed(cfl="11/10", **stated))[0] == "UNKNOWN"          # not replayed as forward Euler


@pytest.mark.parametrize("cfl", ["1", "11/10"])
def test_two_different_steppers_are_unknown(store, cfl):
    for a, b in (("forward_euler", "ssprk33"), ("ssprk33", "forward_euler"), ("ssprk22", "ssprk33")):
        verdict, r = row(changed(cfl=cfl, method=a, ssp_method=b))
        assert verdict == "UNKNOWN" and "different time steppers" in r["detail"]


@pytest.mark.parametrize("stated", [{}, {"method": "forward_euler"}, {"ssp_method": "forward_euler"},
                                    {"method": "forward_euler", "ssp_method": EULER_AS_TABLE}])
def test_forward_euler_by_default_or_by_its_matrix(store, stated):
    assert row(changed(cfl="1", **stated))[0] == "VERIFIED"
    assert row(changed(cfl="11/10", **stated))[0] == "REFUTED"


@pytest.mark.parametrize("where", ["method", "ssp_method"])
@pytest.mark.parametrize("cfl", ["1", "11/10"])
def test_another_stepper_is_unknown(store, where, cfl):
    for method in ("rk4", "leapfrog", {"butcher": {"A": [["0", "0"], ["1/2", "0"]], "b": ["0", "1"]}}):
        assert row(changed(cfl=cfl, **{where: method}))[0] == "UNKNOWN", method


# ---------------------------------------------------------------- mutations

NF = GOOD["scheme"]["numerical_flux"]
MUTATIONS = {
    "sign of the viscosity in E": [NF[0].replace("- (c/2)", "+ (c/2)"), NF[1]],
    "sign of the viscosity in B": [NF[0], NF[1].replace("- (c/2)", "+ (c/2)")],
    "c/4 for c/2": [s.replace("c/2", "c/4") for s in NF],
    "c/4 for c/2 in one component": [NF[0].replace("c/2", "c/4"), NF[1]],
    "c for c^2": [NF[0].replace("c^2", "c"), NF[1]],
    "c for c^2 on one side": [NF[0].replace("c^2*BL", "c*BL"), NF[1]],
    "no viscosity in E": [NF[0].split(" - (c/2)")[0], NF[1]],
    "no viscosity in B": [NF[0], NF[1].split(" - (c/2)")[0]],
    "sign of the flux": [NF[0].replace("(c^2*BL + c^2*BR)/2", "-(c^2*BL + c^2*BR)/2"), NF[1]],
    "c as its value": [NF[0].replace("(c/2)", "(2/2)"), NF[1]],
    "components exchanged": NF[::-1],
}


@pytest.mark.parametrize("name", MUTATIONS)
@pytest.mark.parametrize("cfl", ["1", "1/2"])
@pytest.mark.parametrize("method", [None, "ssprk33"])
def test_a_mutated_flux_is_not_verified(store, name, cfl, method):
    assert MUTATIONS[name] != NF
    verdict = row(changed(nf=MUTATIONS[name], cfl=cfl, method=method))[0]
    assert verdict in (("UNKNOWN", "REFUTED") if method is None else ("UNKNOWN",))


def test_no_growth_on_the_two_states_proves_nothing(store):
    verdict, r = row(changed(nf=[s.replace("(c/2)", "c") for s in NF], cfl="1/2"))        # viscosity 2*c
    assert verdict == "UNKNOWN" and "not the pinned one" in r["detail"] and "proves nothing" in r["detail"]


# ---------------------------------------------------------------- the guard: another state or pde flux is not replayed

def swap(s):
    """The same physics with the state written [B, E]."""
    s["pde"].update(state=["B", "E"], flux=GOOD["pde"]["flux"][::-1])
    s["scheme"]["numerical_flux"] = NF[::-1]


def test_the_swapped_state_would_be_refuted_without_the_guard():
    """H summed over the wrong components grows on the four-cell wave."""
    c, wave = F(2), [(q["E"], q["B"]) for q in list(M.witnesses(F(2)).values())[1]]
    new = [q[::-1] for q in lean_step(c, 1 / c, [q[::-1] for q in wave])]
    assert lean_energy(c, new) > lean_energy(c, wave)


@pytest.mark.parametrize("cfl", ["1", "11/10"])
@pytest.mark.parametrize("edit", [
    swap,
    lambda s: s["pde"].update(flux=["c*B", "E"]),
    lambda s: (s["pde"].update(flux=["c*B", "E"]), s["scheme"].update(numerical_flux=MUTATIONS["c for c^2"])),
    lambda s: s["pde"].update(flux=["4*B", "E"]),
    lambda s: s["pde"].update(flux=["-c^2*B", "-E"]),
    lambda s: s["pde"].update(state=["B", "E"]),
])
def test_another_state_or_pde_flux_is_unknown(store, edit, cfl):
    s = changed(cfl=cfl)
    edit(s)
    verdict, r = row(s)
    assert verdict == r["status"] == "UNKNOWN" and "read only for pde.state" in r["detail"]


# ---------------------------------------------------------------- input

@pytest.mark.parametrize("edit, why", [
    (lambda s: s["params"].pop("c"), "c is missing"),
    (lambda s: s.pop("params"), "c is missing"),
    (lambda s: s["params"].update(c="0"), "c = 0 is not > 0"),
    (lambda s: s["params"].update(c="-2"), "c = -2 is not > 0"),
    (lambda s: (s.pop("params"), s["pde"].update(parameters={"c": "positive"})), "c is symbolic"),
    (lambda s: s["claims"]["em_energy"].pop("cfl"), "claims.em_energy.cfl is missing"),
    (lambda s: s.pop("claims"), "claims.em_energy.cfl is missing"),
    (lambda s: s["claims"]["em_energy"].update(cfl="fast"), "not read"),
    (lambda s: s["claims"]["em_energy"].update(cfl=True), "not read"),
    (lambda s: s["claims"]["em_energy"].update(cells=4), "claims.em_energy.cells"),
    (lambda s: s["claims"]["em_energy"].update(energy="E^2"), "claims.em_energy.energy"),
    (lambda s: s["pde"].update(domain={"E": "positive"}), "pde.domain restricts E"),
    (lambda s: s["pde"].update(domain={"B": "positive"}), "pde.domain restricts B"),
])
@pytest.mark.parametrize("cfl", ["1", "2"])
def test_what_the_claim_cannot_read_is_unknown(store, edit, why, cfl):
    s = changed(cfl=cfl)
    edit(s)
    verdict, r = row(s)
    assert verdict == "UNKNOWN" and why in r["detail"]


@pytest.mark.parametrize("edit", [lambda s: s["pde"].update(viscosity="1"), lambda s: s["scheme"].update(filter="x"),
                                  lambda s: s["params"].update(k="2")])
def test_an_unread_key_or_a_second_parameter_is_unknown(store, edit):
    s = copy.deepcopy(GOOD)
    edit(s)
    assert row(s)[0] == "UNKNOWN"


def test_an_unconfirmed_witness_refutes_nothing(store, monkeypatch):
    require = replay.require
    monkeypatch.setattr(replay, "require", lambda what, *a: require(what, 1, "<", 0))
    verdict, r = row(BROKEN)
    assert verdict == "UNKNOWN" and "lam is positive" in r["detail"]


def test_the_flux_written_by_hand():
    """PINNED is strings; here are its values from the formulas, in floats."""
    q = dict(EL=2.0, BL=0.5, ER=-3.0, BR=0.25, c=1.5)
    f = {s: (q["c"] ** 2 * q["B" + s], q["E" + s]) for s in "LR"}
    for k, (name, text) in enumerate(zip(M.STATE, M.PINNED["numerical_flux"])):
        want = (f["L"][k] + f["R"][k]) / 2 - q["c"] / 2 * (q[name + "R"] - q[name + "L"])
        assert float(ev(parse(text), q)) == pytest.approx(want, rel=1e-12)
