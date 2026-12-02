"""tvd_incremental_form and max_principle_incremental_form (physverify/schemes/incremental_form.py): Harten's lemma
and its maximum-principle companion, decided from the coefficients of the incremental form.

Verdicts both ways on textbook schemes, the viscosity form, the direction of the coupled maximum-principle target,
witness replay and tampering, and mutations of the check (a flipped sign, a dropped target) that a test must catch."""

from fractions import Fraction

import pytest

from physverify import schemes
from physverify.expr import parse
from physverify.schemes import claims as C, incremental_form as I, poly as P
from physverify.schemes.harten_class import total_variation

T, M = "tvd_incremental_form", "max_principle_incremental_form"


def run(kind, cfg):
    rep = schemes.check({"name": "t", "named_claims": [kind], "claims": {kind: cfg}})
    (row,) = rep["checks"]
    (v,) = rep["claims"]
    return v["verdict"], row


def box(*conds, glob=("nu",)):
    return {"conditions": list(conds), **({"global": list(glob)} if glob else {})}


UPWIND = {"C": "0", "D": "nu"}
LF = {"C": "(1 - nu)/2", "D": "(1 + nu)/2"}
LW = {"C": "(nu^2 - nu)/2", "D": "(nu^2 + nu)/2"}
# The Sweby form with the minmod limiter written in incremental form: C = 0,
# D_{j-1/2} = nu (1 + (1 - nu)/2 (phi(r_j)/r_j - phi(r_{j-1}))), and for minmod p = phi(r)/r in [0, 1], q = phi(r) in [0, 1]
MINMOD = {"C": "0", "D": "nu*(1 + (1 - nu)/2*(p - q))"}
MM_BOX = ["0 <= p", "p <= 1", "0 <= q", "q <= 1"]


# ---------------------------------------------------------------- the schemes of the brief

@pytest.mark.parametrize("cfg", [
    {"C": "C", "D": "D", "conditions": ["C >= 0", "D >= 0", "C + D <= 1"]},          # the lemma itself
    {**UPWIND, **box("0 <= nu", "nu <= 1")},
    {**LF, **box("-1 <= nu", "nu <= 1")},
    {**MINMOD, **box("0 <= nu", "nu <= 1", *MM_BOX)},
    {"Q": "Q", "nu": "nu", "conditions": ["nu <= Q", "-nu <= Q", "Q <= 1"]},           # viscosity form, lam|a| <= Q <= 1
])
def test_tvd_verified(cfg):
    verdict, row = run(T, cfg)
    assert verdict == C.VERIFIED, row["detail"]
    assert set(row["witness"]["certificates"]) == {"C >= 0", "D >= 0", "C + D <= 1"}
    assert I.LEAN_TVD in row["detail"]


@pytest.mark.parametrize("cfg, failing", [
    ({**UPWIND, **box("0 <= nu", "nu <= 2")}, "C + D <= 1"),
    ({**LF, **box("-2 <= nu", "nu <= 2")}, None),
    ({**LW, **box("0 < nu", "nu <= 1")}, "C >= 0"),                  # C < 0 for 0 < nu < 1: not TVD by this lemma
    ({**MINMOD, **box("0 <= nu", "nu <= 3/2", *MM_BOX)}, "C + D <= 1"),
    ({"C": "C", "D": "D", "conditions": ["C >= 0", "D >= 0", "C <= 1", "D <= 1"]}, "C + D <= 1"),
])
def test_tvd_refuted_with_a_replayed_member(cfg, failing):
    verdict, row = run(T, cfg)
    assert verdict == C.REFUTED, row["detail"]
    ce = row["witness"]["counterexample"]
    if failing:
        assert row["detail"].startswith(failing)
    assert I.replay_counterexample(cfg, "tvd", ce)
    assert Fraction(ce["TV(v)"]) > Fraction(ce["TV(u)"])


def test_lax_wendroff_witness_by_hand():
    """At nu = 1/4: C = (1/16 - 1/4)/2 = -3/32, D = (1/16 + 1/4)/2 = 5/32; weights D, 1 - C - D, C =
    5/32, 15/16, -3/32 have |.| summing to 5/4, and the 5-cell step's TV goes from 2 to 2 * 5/4."""
    _, row = run(T, {**LW, **box("0 < nu", "nu <= 1")})
    ce = row["witness"]["counterexample"]
    x = ce["points"]["x"]
    nu = Fraction(x["nu"])
    c, d = (nu * nu - nu) / 2, (nu * nu + nu) / 2
    assert (ce["C at the points"]["x"], ce["D at the points"]["x"]) == (str(c), str(d))
    w = [d, 1 - c - d, c]
    assert min(w) < 0
    if ce["u"] == ["0"] * 5 + ["1"] * 5:
        assert Fraction(ce["TV(v)"]) == 2 * sum(abs(q) for q in w)


def test_viscosity_form_is_the_incremental_form():
    """C = (Q - nu)/2, D = (Q + nu)/2: expanding v_j = u_j - (nu+ D+ + nu- D-)/2 + (Q+ D+ - Q- D-)/2."""
    m = I.read({"Q": "Q", "nu": "nu"})
    assert m["C"] == P.from_expr(parse("(Q - nu)/2")) and m["D"] == P.from_expr(parse("(Q + nu)/2"))
    u = [Fraction(k * k % 7) for k in range(8)]
    Qs = [Fraction(k + 1, 9) for k in range(8)]
    nus = [Fraction(k - 3, 11) for k in range(8)]
    n = len(u)
    direct = [u[j] - (nus[j] * (u[(j + 1) % n] - u[j]) + nus[j - 1] * (u[j] - u[j - 1])) / 2
              + (Qs[j] * (u[(j + 1) % n] - u[j]) - Qs[j - 1] * (u[j] - u[j - 1])) / 2 for j in range(n)]
    Cs = [(q - a) / 2 for q, a in zip(Qs, nus)]
    Ds = [(q + a) / 2 for q, a in zip(Qs, nus)]
    assert I.step(Cs, Ds, u) == direct


# ---------------------------------------------------------------- maximum principle

def test_max_principle_viscosity_half_verified_and_one_refuted():
    """The viscosity form keeps the maximum principle for lam|a| <= Q <= 1/2, not for Q <= 1."""
    v, row = run(M, {"Q": "Q", "nu": "nu", "conditions": ["nu <= Q", "-nu <= Q", "Q <= 1/2"]})
    assert v == C.VERIFIED, row["detail"]
    cfg = {"Q": "Q", "nu": "nu", "conditions": ["nu <= Q", "-nu <= Q", "Q <= 1"]}
    v, row = run(M, cfg)
    assert v == C.REFUTED, row["detail"]
    assert I.replay_counterexample(cfg, "max", row["witness"]["counterexample"])


def test_tvd_bounds_do_not_give_the_max_principle():
    """Harten's bounds couple C and D of ONE interface; the maximum principle needs C_{j+1/2} + D_{j-1/2} <= 1.
    C = 1 at one interface and D = 1 at the next meet the TVD bounds and break the principle (alternating member)."""
    cfg = {"C": "C", "D": "D", "conditions": ["C >= 0", "D >= 0", "C + D <= 1"]}
    assert run(T, cfg)[0] == C.VERIFIED
    v, row = run(M, cfg)
    assert v == C.REFUTED
    ce = row["witness"]["counterexample"]
    assert set(ce["point at interface i+1/2"]) == {"x", "y"}
    assert I.replay_counterexample(cfg, "max", ce)


def test_global_names_are_shared_between_interfaces():
    """Upwind: with nu global the coupled target is 1 - 0 - nu >= 0, true; with nu per interface it is still
    true (C = 0). LF with nu per interface: C(x) + D(y) = 1 + (nu_y - nu_x)/2 > 1 for nu_y > nu_x: refuted;
    with nu global it is 1: verified."""
    assert run(M, {**UPWIND, **box("0 <= nu", "nu <= 1")})[0] == C.VERIFIED
    assert run(M, {**LF, **box("-1 <= nu", "nu <= 1")})[0] == C.VERIFIED
    assert run(M, {**LF, **box("-1 <= nu", "nu <= 1", glob=())})[0] == C.REFUTED


def test_max_principle_lax_wendroff_refuted():
    cfg = {**LW, **box("0 < nu", "nu <= 1")}
    v, row = run(M, cfg)
    assert v == C.REFUTED
    ce = row["witness"]["counterexample"]
    assert I.replay_counterexample(cfg, "max", ce)
    assert not Fraction(ce["stencil min"]) <= Fraction(ce["v_i"]) <= Fraction(ce["stencil max"])
    u = [Fraction(q) for q in ce["u"]]
    assert ce["outside [min u, max u] too"] is True and not min(u) <= Fraction(ce["v_i"]) <= max(u)


# ---------------------------------------------------------------- malformed, empty, unknown

def test_empty_class_is_malformed():
    v, row = run(T, {"C": "C", "D": "D", "conditions": ["C >= 1", "C <= 0"]})
    assert v == C.MALFORMED and "empty class" in row["detail"]


@pytest.mark.parametrize("cfg", [
    {"C": "C", "D": "D", "Q": "Q", "nu": "nu"},
    {"C": "C"},
    {"C": "1/r", "D": "0", "conditions": ["r >= 1"]},
    {"C": "C", "D": "D", "extra": 1},
])
def test_malformed_spec_is_unknown(cfg):
    v, row = run(T, cfg)
    assert v == C.UNKNOWN and "malformed class" in row["detail"]


# ---------------------------------------------------------------- replay and tampering

def _refuted(cfg, prop="tvd"):
    _, row = run(T if prop == "tvd" else M, cfg)
    return row["witness"]["counterexample"]


@pytest.mark.parametrize("field, value", [
    ("u", None), ("points", {"x": {"nu": "1/2"}}), ("C at the points", {"x": "0"}), ("TV(v)", "0"),
])
def test_tampered_witness_is_not_reproduced(field, value):
    cfg = {**LW, **box("0 < nu", "nu <= 1")}
    ce = dict(_refuted(cfg))
    if field == "u":
        ce["u"] = list(reversed(ce["u"])) if ce["u"] != list(reversed(ce["u"])) else ["0"] * len(ce["u"])
    else:
        ce[field] = value
    assert not I.replay_counterexample(cfg, "tvd", ce)


def test_witness_outside_the_class_is_not_reproduced():
    """A violating point is only a witness if it lies in K: the same witness against a narrower K fails."""
    cfg = {**UPWIND, **box("0 <= nu", "nu <= 2")}
    ce = _refuted(cfg)
    assert I.replay_counterexample(cfg, "tvd", ce)
    assert not I.replay_counterexample({**UPWIND, **box("0 <= nu", "nu <= 1")}, "tvd", ce)


# ---------------------------------------------------------------- mutations of the check

def test_mutation_flipped_sign_of_a_target_is_caught(monkeypatch):
    """If the check asked D <= 0 instead of D >= 0, upwind (D = nu >= 0) would not be VERIFIED."""
    real = I.targets

    def flipped(m, prop):
        conds, tg = real(m, prop)
        return conds, [(lab, P.scale(p, -1) if lab == "D >= 0" else p) for lab, p in tg]
    monkeypatch.setattr(I, "targets", flipped)
    assert run(T, {**UPWIND, **box("0 < nu", "nu <= 1")})[0] != C.VERIFIED


def test_mutation_dropping_the_sum_target_is_caught(monkeypatch):
    """Without C + D <= 1 the check would VERIFY a class that contains non-TVD schemes; the replay of the
    real counterexample shows that class is not TVD, so the mutated verdict is wrong."""
    cfg = {**UPWIND, **box("0 <= nu", "nu <= 2")}
    ce = _refuted(cfg)
    real = I.targets
    monkeypatch.setattr(I, "targets", lambda m, prop: (real(m, prop)[0], real(m, prop)[1][:2]))
    v, _ = run(T, cfg)
    assert v == C.VERIFIED                         # what the mutant says ...
    assert I.replay_counterexample(cfg, "tvd", ce)  # ... against a replayed member whose TV rises
    monkeypatch.undo()
    assert run(T, cfg)[0] == C.REFUTED


def test_mutation_sign_flip_in_the_step_is_caught():
    """The step is the incremental form exactly: a flipped sign of the D-term would change the upwind update."""
    u = [Fraction(v) for v in (0, 0, 1, 1, 0)]
    nu = Fraction(1, 2)
    v = I.step([Fraction(0)] * 5, [nu] * 5, u)
    assert v == [u[i] - nu * (u[i] - u[i - 1]) for i in range(5)]
    assert total_variation(v) <= total_variation(u)


def test_targets_are_the_lemma():
    """The three TVD targets are C, D and 1 - C - D at one point; the maximum-principle coupled target uses
    the second interface's copy of D, with global names shared."""
    m = I.read({**LF, **box("-1 <= nu", "nu <= 1", glob=())})
    _, tg = I.targets(m, "tvd")
    x = {"nu": Fraction(1, 3)}
    vals = [P.evaluate(p, x) for _, p in tg]
    assert vals == [Fraction(1, 3), Fraction(2, 3), Fraction(0)]
    conds, tg = I.targets(m, "max")
    assert len(conds) == 4
    assert P.variables(tg[2][1]) == {"nu", "nu" + I.SECOND}
    mg = I.read({**LF, **box("-1 <= nu", "nu <= 1")})
    assert P.variables(I.targets(mg, "max")[1][2][1]) == set()
