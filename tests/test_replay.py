"""physverify/schemes/replay.py and its wiring: a REFUTED row of the scheme checks is built only after the witness
has been re-evaluated on the spec's own expressions, in the claimed region, with the violated relation tested.

The mutation tests break the search, not the replay: the function that proposes the witness is replaced
(monkeypatch) by one that returns a wrong point (outside the claimed region; inside it and not violating) or a
wrong value. The unbroken check answers REFUTED on the same spec; with the broken search the row must be UNKNOWN
with the reason "witness not confirmed by replay: ...", never REFUTED and never a crash. One test per wired
function; the mutants of a function are its table. Where a kind of mutant does not exist for a function (a search
that returns no value, a region that is the whole space) the table says so by leaving it out.

Tested, not proven: these tests show that the replay refuses the mutants listed, not that it refuses every wrong
witness."""
import ast
import subprocess
import sys
from fractions import Fraction as Fr
from pathlib import Path

import pytest

from physverify import cellaverage, schemes
from physverify.expr import parse
from physverify.schemes import (checks, fixedjump, harten_class, identity, limiters, linear, poly, replay, ssp,
                                ssp_class, systems, univariate)

ROOT = Path(__file__).resolve().parent.parent
PREFIX = "witness not confirmed by replay: "


def load(name: str) -> dict:
    return schemes.load(ROOT / name)


def unconfirmed(row: dict, word: str = "") -> None:
    assert row["status"] == checks.UNKNOWN and row["guarantee"] == "", row
    assert row["detail"].startswith(PREFIX) and word in row["detail"], row["detail"]


def each(monkeypatch, module, name: str, check, mutants: dict) -> None:
    """`check()` is REFUTED as the code stands; with `module.name` replaced by each mutant (a function of the
    real one's result) it is UNKNOWN with the replay reason holding the mutant's word."""
    real = getattr(module, name)
    assert check()["status"] == checks.REFUTED
    for word, mutant in mutants.items():
        with monkeypatch.context() as m:
            m.setattr(module, name, lambda *a, _f=mutant, **k: _f(real(*a, **k)))
            unconfirmed(check(), word.split("|")[0])


# ---------------------------------------------------------------- the module itself

def test_replay_imports_nothing_of_the_normal_form_the_searches_or_numpy():
    tree = ast.parse((ROOT / "physverify" / "schemes" / "replay.py").read_text())
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "replay.py imports from the package"
            imported.add(node.module)
    assert imported == {"__future__", "operator", "fractions", "math"}
    # and loading it loads no other module of the package's scheme layer
    code = ("import sys, importlib.util as u; s = u.spec_from_file_location('replay', sys.argv[1]); "
            "m = u.module_from_spec(s); sys.modules['replay'] = m; s.loader.exec_module(m); "
            "print(sorted(k for k in sys.modules if 'physverify' in k or k == 'numpy'))")
    out = subprocess.run([sys.executable, "-c", code, str(ROOT / "physverify" / "schemes" / "replay.py")],
                         capture_output=True, text=True, check=True).stdout.strip()
    assert out == "[]"


def test_replay_is_small():
    """Under about 150 code lines by the counting rule of docs/TRUST.md (not blank, not a comment, not a
    docstring)."""
    src = (ROOT / "physverify" / "schemes" / "replay.py").read_text()
    doc = set()
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(node) is not None:
            doc |= set(range(node.body[0].lineno, node.body[0].end_lineno + 1))
    code = [i for i, line in enumerate(src.splitlines(), 1)
            if line.strip() and not line.strip().startswith("#") and i not in doc]
    assert len(code) <= 160, len(code)


def test_the_slot_names_are_the_stencil_names_of_the_checks():
    assert {"u" + s: k for s, k in replay.SLOTS.items()} == checks.OFFSET5
    assert tuple(s for s, k in replay.SLOTS.items() if abs(k) <= 1) == systems.SLOTS


@pytest.mark.parametrize("text,env", [("1/x", {"x": 0}), ("1/(x - x)", {"x": 3}), ("sqrt(x)", {"x": 2}),
                                       ("sqrt(x)", {"x": -4}), ("x^(-1)", {"x": 0}), ("x + y", {"x": 1}),
                                       ("sin(x)", {"x": 0}), ("x/(1/y)", {"x": 1, "y": 0})])
def test_an_undefined_value_is_a_failed_replay_never_a_pass(text, env):
    """A division by zero, an irrational or negative square root, a symbol without a value, a node outside the
    fragment: `value` raises Failed, so `compare` cannot pass on them, whatever relation is asked."""
    e = parse(text)
    with pytest.raises(replay.Failed):
        replay.value(e, env)
    for rel in replay.RELS:
        with pytest.raises(replay.Failed):
            replay.compare(e, rel, 0, env)
        with pytest.raises(replay.Failed):
            replay.compare(0, "<=", 1, env, region=[("defined", e, rel, 0)])


def test_the_evaluator_agrees_with_the_normal_form_where_both_are_defined():
    """One evaluator (limiters.evaluate is replay.evaluate) against poly.evaluate on random rational points: equal
    wherever the expression has a value. They are two programs; this is a test on 300 points, not a proof."""
    import random
    rng = random.Random(5)
    assert limiters.evaluate(parse("x"), {"x": 2}) == 2
    for text in ("(x + y)^3/x - sqrt(x^2)*y", "max(x, y) - minmod(x, 2*y) + abs(x - y)/2", "x^(-2)*y + 1/(x*y)"):
        e, p = parse(text), poly.from_expr(parse(text))
        for _ in range(100):
            env = {v: Fr(rng.randint(-9, 9), rng.randint(1, 5)) for v in "xy"}
            got = replay.evaluate(e, env)
            if got is not None:
                assert got == poly.evaluate(p, env), (text, env)
    assert replay.evaluate(parse("sqrt(x^2)"), {"x": Fr(-3, 2)}) == Fr(3, 2)
    with pytest.raises(poly.Undecided):
        limiters.evaluate(parse("sin(x)"), {"x": 0})


def test_compare_tests_the_region_the_coordinates_and_the_relation():
    x = parse("x")
    assert replay.compare(parse("x^2"), "<", parse("x"), {"x": Fr(1, 2)}) == (Fr(1, 4), Fr(1, 2))
    with pytest.raises(replay.Failed, match="violated relation"):
        replay.compare(parse("x^2"), "<", x, {"x": 2})
    with pytest.raises(replay.Failed, match="violated relation"):          # strict: equality is not a violation
        replay.compare(x, "<", x, {"x": 2})
    with pytest.raises(replay.Failed, match="x > 0"):
        replay.compare(parse("x^2"), "!=", x, {"x": -1}, region=[("x > 0", 0, "<", x)])
    with pytest.raises(replay.Failed, match="coordinate y"):
        replay.compare(parse("x^2"), "!=", x, {"x": 2, "y": 0}, nonzero=True)
    with pytest.raises(replay.Failed, match="outside the claimed range"):
        replay.in_range("nu", Fr(3, 2), 0, 1)
    with pytest.raises(replay.Failed, match="the search reported"):
        replay.agree("value", "1/2", Fr(1, 3))


def test_step_amplification_and_recovered_flux_against_hand_values():
    """Upwind u0 - lam*(u0 - um1): one step of the spike by hand; c_-1 = lam, c_0 = 1 - lam, so
    |g|^2 = lam^2 + (1 - lam)^2 + 2 lam (1 - lam) cos(theta); the flux it telescopes to is F(u, u) = u."""
    H = parse("u0 - lam*(u0 - um1)")
    assert replay.scalar_step(H, [0, 1, 0, 0], Fr(1, 4)) == [0, Fr(3, 4), Fr(1, 4), 0]
    assert replay.total_variation([0, Fr(3, 4), Fr(1, 4), 0]) == Fr(3, 2)
    assert [replay.unit_response(H, k, Fr(1, 4)) for k in (-1, 0, 1)] == [Fr(1, 4), Fr(3, 4), 0]
    for lam, z in ((Fr(1, 4), Fr(1, 3)), (2, -1), (Fr(1, 2), 1)):
        assert replay.amplification_squared(H, lam, z) == lam ** 2 + (1 - lam) ** 2 + 2 * lam * (1 - lam) * z
    assert replay.amplification_squared(H, 2, -1) == 9                     # g = 1 - 2 + 2 e^{-i pi} = -3
    args = ("u", {"u": Fr(5)}, {"u": Fr(0)}, {"lam": Fr(1, 3)}, ["m1", "0", "p1"])
    assert replay.recovered_diagonal(H, parse("u"), *args) == 5
    assert replay.recovered_diagonal(parse("u0 - lam*(u0^2 - um1^2)"), parse("u"), *args) == 25
    with pytest.raises(replay.Failed, match="keeps the constant base state"):
        replay.recovered_diagonal(parse("u0 + lam"), parse("u"), *args)
    # forward Euler through rk_step: K = [[], [1]]
    assert replay.rk_step(H, [[], [1]], [Fr(0), Fr(1), Fr(0), Fr(0)], Fr(1, 4)) == [0, Fr(3, 4), Fr(1, 4), 0]


def test_complex_values_against_hand_values():
    """(re, im) pairs of Fractions. By hand at z = i: 1 + nu*(1 - z^-1) = 1 + nu*(1 + i); (1 + 2i)/(3 - i) =
    (1 + 7i)/10; (1 + i)^-2 = 1/(2i) = -i/2. Upwind at lam = 1/4: symbol = 3/4 + (1/4) z^-1 = 3/4 - i/4. A square
    root, another function, a symbol without a value and a division by zero are failed replays."""
    i = (Fr(0), Fr(1))
    assert replay.complex_value(parse("1 + nu*(1 - z^-1)"), {"nu": Fr(3), "z": i}) == (4, 3)
    assert replay.complex_value(parse("(1 + 2*z)/(3 - z)"), {"z": i}) == (Fr(1, 10), Fr(7, 10))
    assert replay.complex_value(parse("-(1 + z)^(-2)"), {"z": i}) == (0, Fr(1, 2))
    assert replay.complex_value(parse("z^0 + x"), {"z": (Fr(0), Fr(0)), "x": 2}) == (3, 0)
    assert replay.cpow((Fr(3, 5), Fr(4, 5)), -1) == (Fr(3, 5), Fr(-4, 5))
    assert replay.symbol(parse("u0 - lam*(u0 - um1)"), Fr(1, 4), i) == (Fr(3, 4), Fr(-1, 4))
    for text, env in (("sqrt(z^2)", {"z": i}), ("abs(z)", {"z": i}), ("sin(z)", {"z": i}), ("z + w", {"z": i}),
                      ("1/(z^2 + 1)", {"z": i}), ("z^-1", {"z": (Fr(0), Fr(0))}), ("z^(1/2)", {"z": i})):
        with pytest.raises(replay.Failed):
            replay.complex_value(parse(text), env)


def test_complex_values_agree_with_the_normal_form_on_the_unit_circle():
    """replay.complex_value on the expression against identity._ceval on its normal form, at the points the
    search tries: two programs, compared on 128 points, not a proof."""
    for text in ("1 - nu + nu*z^-1", "(1 - nu^2) + nu*(nu + 1)*z^-1/2 + nu*(nu - 1)*z/2", "(z - z^-1)^3*nu/2 - z^2"):
        e, p = parse(text), poly.from_expr(parse(text))
        for nu in identity.VALUES:
            for t in identity.TS:
                z = ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))
                assert replay.complex_value(e, {"nu": nu, "z": z}) == identity._ceval(p, nu, z), (text, nu, t)


@pytest.mark.parametrize("method", ["ssprk33", "rk4", "ssprk22"])
def test_rk_step_of_the_replay_is_the_stage_by_stage_step(method):
    spec = load("schemes/ssp/advection-muscl-minmod-ssprk33.json")
    try:
        K = ssp.method_K(method)[0]
    except ssp.Unsupported:
        pytest.skip(f"no method {method}")
    u = [Fr(x) for x in (0, 1, 3, 2, 0, -1, 0)]
    from physverify.expr import intern
    assert replay.rk_step(intern(checks.update(spec)), K, u, Fr(2, 5)) == ssp.rk_step(spec, K, u, Fr(2, 5))


# ---------------------------------------------------------------- limiters.py

LW_TVD = "schemes/limiters/broken-advection-lw-flux-form-tvd.json"


def test_tv_increase(monkeypatch):
    spec = load(LW_TVD)
    hi = Fr(spec["claims"]["tvd_cfl"][1])
    each(monkeypatch, limiters, "_tv_search", lambda: limiters.tv_increase(spec), {
        "outside the claimed range": lambda r: ((r[0][0], hi + 1), r[1]),
        "is positive": lambda r: ((r[0][0], Fr(0)), r[1]) if Fr(spec["claims"]["tvd_cfl"][0]) <= 0 else ((r[0][0], hi + 1), r[1]),
        "total variation rises": lambda r: (([Fr(1)] * 6, r[0][1]), r[1])})


def test_max_principle_violation(monkeypatch):
    spec = load(LW_TVD)
    hi = Fr(spec["claims"]["tvd_cfl"][1])
    each(monkeypatch, limiters, "_range_search", lambda: limiters.max_principle_violation(spec), {
        "outside the claimed range": lambda r: (r[0], hi + 1, r[2]),
        "the range of its stencil": lambda r: ([Fr(2)] * 6, r[1], 0)})


def test_lower_dimensional_refuses_a_negative_multiplier(monkeypatch):
    """The atoms x >= 0 and -x >= 0 lie in the hyperplane x = 0: certified. With the simplex answering a
    multiplier vector that has a negative entry and still satisfies the replayed identity (-a_0 = (-1/1)*... is
    replayed in the normal form whatever the signs), the cell must be kept (None), not dropped."""
    x = poly.var("x")
    atoms = [poly.add(x, poly.var("y")), poly.scale(poly.add(x, poly.var("y")), -1)]
    assert limiters.lower_dimensional(atoms) is not None
    # a full-dimensional cell {x >= 0, 2x >= 0}: -a_0 = (-1/2)*a_1 is an identity, with a negative multiplier
    cell = [x, poly.scale(x, 2)]
    monkeypatch.setattr(limiters, "_interior", lambda *a, **k: None)
    assert limiters.lower_dimensional(cell) is None
    monkeypatch.setattr(limiters, "feasible", lambda cols, b: [Fr(1), Fr(-1, 2)])
    assert limiters.lower_dimensional(cell) is None                         # was: a certificate, the cell dropped
    monkeypatch.setattr(limiters, "feasible", lambda cols, b: [Fr(0), Fr(0)])
    assert limiters.lower_dimensional(cell) is None


# ---------------------------------------------------------------- checks.py

def test_scalar_conservation(monkeypatch):
    spec = load("schemes/broken-burgers-nonconservative.json")
    each(monkeypatch, checks, "_changing_state", lambda: checks.conservation(spec), {
        "lam is non-zero": lambda r: (r[0], Fr(0), r[2]),
        "the total changes": lambda r: ([Fr(1)] * 4, r[1], Fr(0)),
        "the search reported": lambda r: (r[0], r[1], r[2] + 1)})


def _recovered(update: str) -> dict:
    return {"name": "t", "pde": {"flux": "a*u"}, "params": {"a": "1"}, "scheme": {"update": update},
            "named_claims": ["consistent"], "claims": {}}


@pytest.mark.parametrize("spec,residual", [(load("schemes/broken-burgers-scaled-flux.json"), "1/200"),
                                           (_recovered("u0 - lam*(2*a*u0 - 2*a*um1)"), "1"),
                                           (_recovered("u0 - lam*(2*a*up1 - 2*a*um2)"), "5")],
                         ids=["declared", "recovered", "recovered-wide"])
def test_scalar_consistency(monkeypatch, spec, residual):
    """`_nonzero_point`: a declared flux (1.01 u^2/2 against u^2/2: 1/200 at u = 1), and the flux recovered from a
    three-point and a five-point update, which the replay recomputes by replay.recovered_diagonal: F = 2 a u,
    so F(u, u) - f(u) = u; and F = 2 a (uLL + uL + uR), so F(u, u) - f(u) = 5 u (by hand; a = 1, u = 1)."""
    each(monkeypatch, checks, "_nonzero_point", lambda: checks.consistency(spec), {
        "coordinate u of the point is non-zero": lambda r: ({"u": Fr(0)}, r[1]),
        "the search reported": lambda r: (r[0], r[1] + 1)})
    row = checks.consistency(spec)
    assert row["witness"]["point"] == {"u": "1"} and row["witness"]["residual_value"] == residual


def test_entropy_stability(monkeypatch):
    spec = load("schemes/broken-burgers-roe-no-entropy-fix.json")
    each(monkeypatch, checks, "_entropy_producing_point", lambda: checks.entropy_stability(spec), {
        "lam > 0": lambda r: ({**r[0], "lam": Fr(-1)}, r[1]),
        "violated relation": lambda r: ({**r[0], "uL": Fr(1), "uR": Fr(1)}, Fr(-1)),
        "the search reported": lambda r: (r[0], r[1] - 1)})
    capped = {**spec, "claims": {**spec["claims"], "entropy_stability": {"cfl": "1"}}}
    assert checks.entropy_stability(capped)["status"] == checks.REFUTED
    monkeypatch.setattr(checks, "_entropy_producing_point", lambda Q, cons, _f=checks._entropy_producing_point:
                        ({k: v * 8 for k, v in _f(Q, []) [0].items()}, _f(Q, [])[1] * 512))
    unconfirmed(checks.entropy_stability(capped), "lam*|u")


def test_positivity(monkeypatch):
    """The grid search of `positivity` reads `_horner`; the exact decision is univariate.nonneg_on. A lying
    `_horner` (inside the range, not negative there): the replay computes the coefficient from the update. A
    lying nonneg_on on upwind, whose coefficient 1 - nu is really negative at nu = 2, outside the claimed
    [0, 1]: refused for the range."""
    bad = load("schemes/broken-advection-downwind.json")
    assert checks.positivity(bad)["status"] == checks.REFUTED
    good = load("schemes/advection-upwind.json")
    assert checks.positivity(good)["status"] == checks.VERIFIED
    with monkeypatch.context() as m:
        m.setattr(checks, "bernstein", lambda c, lo, hi: [Fr(-1)])
        m.setattr(checks, "_horner", lambda c, x: Fr(-1))
        unconfirmed(checks.positivity(good), "the search reported")
    with monkeypatch.context() as m:
        m.setattr(checks, "bernstein", lambda c, lo, hi: [Fr(-1)])
        m.setattr(univariate, "nonneg_on", lambda c, lo, hi: {"nonneg": False, "counterexample": {"x": Fr(2)},
                                                              "certificate": {"method": "forged"}})
        unconfirmed(checks.positivity(good), "nu = 2 is outside the claimed range [0, 1]")


def test_monotonicity(monkeypatch):
    """`_probe_cell` and `_decrease`, one at a time: the other is switched off, so the mutant is what the check
    refutes with."""
    spec = load("schemes/broken-advection-lax-wendroff-monotone.json")
    hit = checks.monotonicity(spec)["witness"]["counterexample"]
    lam = Fr(hit["lam"])
    mutants = {
        "lam*|f'(": {**hit, "lam": str(lam * 100)},                          # outside the CFL region
        "lam > 0": {**hit, "lam": str(-lam)},
        "the increment is positive": {**hit, "by": "0"},
        "H decreases": {**hit, "state (um1, u0, up1)": ["0", "0", "0"], "increased": "u0", "lam": "1/2"},
        "the search reported": {**hit, "H after": str(Fr(hit["H after"]) - 1)},
        "the state has no argument": {**hit, "increased": "u7"},                # no witness at all: withheld,
        "the witness cannot be read": {**hit, "by": "a little"}}                # not a crash
    for name, off in (("_probe_cell", "_decrease"), ("_decrease", "_probe_cell")):
        for word, mutant in mutants.items():
            with monkeypatch.context() as m:
                m.setattr(checks, off, lambda *a, **k: None)
                m.setattr(checks, name, lambda *a, _h=mutant, **k: dict(_h))
                unconfirmed(checks.monotonicity(spec), word)
        with monkeypatch.context() as m:                                     # and each alone still refutes or withholds
            m.setattr(checks, off, lambda *a, **k: None)
            assert checks.monotonicity(spec)["status"] in (checks.REFUTED, checks.UNKNOWN)


ROE = "schemes/broken-burgers-roe-no-entropy-fix.json"
MUSCL_ROE = "schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json"


@pytest.mark.parametrize("name", [ROE, MUSCL_ROE], ids=["three-point", "five-point"])
@pytest.mark.parametrize("mode", ["discrete", "semidiscrete"])
def test_steady_nonentropy_step(monkeypatch, name, mode):
    """The committed refutations keep their numbers: the step -1 | 1 of Burgers, f' = -1 < 1, f = 1/2 on both
    sides (now read from the flux as written). The candidates come from `_steady_candidates`; the identities
    (normal forms in lam) say which are frozen. A candidate with uL > uR that is frozen (1 | -1, the stationary
    shock) is refused for the region; one the identities are made to call frozen and the scheme moves (0 | 1)
    is refused on the update, resp. the flux, as the spec writes it. No mutant with f'(uL) >= f'(uR) and
    uL < uR exists for a convex polynomial flux, and the search returns no value."""
    spec = load(name)
    run = lambda: checks.steady_nonentropy_step(spec, mode)
    w = run()["witness"]
    assert {k: w[k] for k in ("uL", "uR", "found_by", "f'(uL)", "f'(uR)", "f(uL)", "f(uR)")} == {
        "uL": "-1", "uR": "1", "found_by": "candidate pair", "f'(uL)": "-1", "f'(uR)": "1", "f(uL)": "1/2", "f(uR)": "1/2"}
    assert "f'(uL) = -1 < f'(uR) = 1" in run()["detail"]
    each(monkeypatch, checks, "_steady_candidates", run, {"uL < uR": lambda r: iter([("candidate pair", Fr(1), Fr(-1))])})
    frozen = {(True, False): "steady_identities", (True, True): "steady_identities5",
              (False, False): "semidiscrete_identities", (False, True): "semidiscrete_identities4"}
    with monkeypatch.context() as m:
        for fn in frozen.values():
            m.setattr(checks, fn, lambda *a, **k: {"all": {}})
        m.setattr(checks, "_steady_candidates", lambda fp, given: iter([("candidate pair", Fr(0), Fr(1))]))
        unconfirmed(run(), "is its centre value" if mode == "discrete" else "is F at the window")


def test_steady_replay_is_on_the_expressions_as_written():
    """`_replay_steady` itself, on Burgers with the Roe flux and no entropy fix. -1 | 1 is kept. 0 | 1 is moved:
    F(0, 1) = 0 and F(1, 1) = 1/2, so the window LLRRR gives 1 - lam/2, not 1 (by hand), and the interface
    fluxes differ. An update with no value at a window is passed over (None), not refused."""
    from physverify.expr import intern
    spec = load(ROE)
    H, F, f = intern(checks.update(spec)), checks.numerical_flux(spec), checks.pde_flux(spec)
    assert checks._replay_steady(H, f, Fr(-1), Fr(1), True) == {"f'(uL)": -1, "f'(uR)": 1, "f(uL)": Fr(1, 2), "f(uR)": Fr(1, 2)}
    assert checks._replay_steady(F, f, Fr(-1), Fr(1), False)["f(uR)"] == Fr(1, 2)
    with pytest.raises(replay.Failed, match="H at the window LLRRR, dt/dx = 1/2, is its centre value"):
        checks._replay_steady(H, f, Fr(0), Fr(1), True)
    with pytest.raises(replay.Failed, match="F at the window"):
        checks._replay_steady(F, f, Fr(0), Fr(1), False)
    with pytest.raises(replay.Failed, match="uL < uR"):
        checks._replay_steady(H, f, Fr(1), Fr(-1), True)
    with pytest.raises(replay.Failed, match="violated relation"):               # f' is constant: no fan
        checks._replay_steady(parse("u0 - lam*(u0 - um1)"), parse("u"), Fr(1), Fr(1) + 1, True)
    assert checks._replay_steady(parse("u0 + lam*(up1 - um1)/(u0 - 1)"), f, Fr(-1), Fr(1), True) is None
    assert checks.REPLAY_LAMS == fixedjump.REPLAY_LAMS


# ---------------------------------------------------------------- identity.py

AMP = "schemes/identity/broken-amplification-upwind.json"


def test_stated_amplification(monkeypatch):
    """The stated g = 1 + nu*(1 - z^-1) against the symbol of upwind, 1 - nu + nu*z^-1. At nu = 1, z = i (by
    hand): g = 2 + i, symbol = -i, g - symbol = 2 + 2i; the row's numbers are the replay's. The search
    `_amplification_witness` works on the normal form of g - symbol; the replay evaluates g as written and takes
    the symbol from the update's response to unit data. At z = 1 the two agree (both are 1)."""
    spec = load(AMP)
    row = identity.stated_identity(spec)
    assert row["status"] == checks.REFUTED and row["witness"]["counterexample"] == {
        "nu": "1", "z": "(0) + (1)i", "tan(theta/2)": "1", "g - symbol": "(2) + (2)i"}
    assert row["detail"] == "g - symbol = (2) + (2)i != 0 at nu = 1, z = e^(i theta) with tan(theta/2) = 1"
    assert identity._replay_amplification(spec, Fr(1), (Fr(0), Fr(1))) == (2, 2)
    each(monkeypatch, identity, "_amplification_witness", lambda: identity.stated_identity(spec), {
        "z is on the unit circle": lambda r: (r[0], (Fr(2), Fr(0)), r[2]),
        "is the symbol at the point": lambda r: (r[0], (Fr(1), Fr(0)), r[2]),
        "nu is non-zero": lambda r: (Fr(0), r[1], r[2]),
        "Re(g - symbol): the search reported": lambda r: (r[0], r[1], (r[2][0] + 1, r[2][1])),
        "Im(g - symbol): the search reported": lambda r: (r[0], r[1], (r[2][0], -r[2][1])),
        "the witness cannot be read": lambda r: (r[0], (Fr(-1), Fr(0)), (Fr(4), Fr(0)))})    # z = -1: no tan(theta/2)
    dom = {**spec, "claims": {**spec["claims"], "stated_identity": {**spec["claims"]["stated_identity"],
                                                                    "domain": ["nu > 2"]}}}
    assert identity.stated_identity(dom)["witness"]["counterexample"]["nu"] == "3"
    each(monkeypatch, identity, "_amplification_witness", lambda: identity.stated_identity(dom), {
        "nu > 2": lambda r: (Fr(1), r[1], r[2])})
    # A fault of the search that the replay stops. g = |1 - nu| + nu*z^-1 is the symbol of upwind on the stated
    # domain 0 < nu <= 1, so the identity is true there. `_ceval` reads every atom of the normal form that is not
    # z as nu, the atom sqrt((1 - nu)^2) too, and so reports the residual 1 at nu = 1, where it is |0| + 1 - 1 = 0.
    # Before the replay that hit was the REFUTED row. A square root has no complex value in replay.py: withheld.
    true = {**load("schemes/identity/amplification-upwind.json")}
    true["claims"] = {**true["claims"], "stated_identity": {"form": "amplification", "g": "abs(1 - nu) + nu*z^-1",
                                                            "domain": ["nu > 0", "1 - nu >= 0"]}}
    residual = poly.from_expr(parse("abs(1 - nu) + nu*z^-1 - (1 - nu) - nu*z^-1"))
    assert identity._amplification_witness(residual, identity._domain(true)) == (1, (0, 1), (1, 0))
    unconfirmed(identity.stated_identity(true), "sqrt is outside the exact fragment")
    assert identity.stated_identity(load("schemes/identity/amplification-upwind.json"))["status"] == checks.VERIFIED


def test_stated_identity_witness(monkeypatch):
    spec = load("schemes/identity/broken-viscosity-lax-friedrichs.json")
    each(monkeypatch, identity, "_witness", lambda: identity.stated_identity(spec), {
        "lam = dt/dx > 0": lambda r: ({**r[0], "lam": -r[0]["lam"]}, r[1]),
        "violated relation": lambda r: ({**r[0], "uL": Fr(1), "uR": Fr(1)}, r[1]),
        "the search reported": lambda r: (r[0], r[1] + 1)})
    dom = {**spec, "claims": {**spec["claims"], "stated_identity": {**spec["claims"]["stated_identity"],
                                                                    "domain": ["uR - uL > 1/2"]}}}
    each(monkeypatch, identity, "_witness", lambda: identity.stated_identity(dom), {
        "uR - uL > 1/2": lambda r: ({**r[0], "uL": r[0]["uR"] - Fr(1, 4)}, r[1])})
    # a denominator the stated expressions write: a point where it vanishes has no value there
    pair = load("schemes/identity/broken-entropy-pair-burgers.json")
    block = {**pair["claims"]["stated_identity"], "eta": "u^2/2", "q": "u^3/3 + 1/u"}       # q' - eta' f' = -1/u^2
    div = {**pair, "claims": {**pair["claims"], "stated_identity": block}}
    each(monkeypatch, identity, "_witness", lambda: identity.stated_identity(div), {
        "no value at the point": lambda r: ({"u": Fr(0)}, r[1])})


# ---------------------------------------------------------------- systems.py

SW = "schemes/systems/shallow-water-rusanov.json"


def test_depth_point(monkeypatch):
    spec = load(SW)
    run = lambda: systems.depth_positivity_exact(spec, "101/100")
    scaled = lambda hit, k, f: {**hit, "state": {**hit["state"], k: str(f(Fr(hit["state"][k])))}}
    each(monkeypatch, systems, "_depth_point", run, {
        "hm1 > 0": lambda h: scaled(h, "hm1", lambda v: -v),
        "lam*(|u| + sqrt(g h)) <= 101/100": lambda h: scaled(h, "mp1", lambda v: 5 * v + 5),
        "no value at the point": lambda h: scaled(h, "h0", lambda v: 2 * v),      # sqrt(g h) is irrational there
        "g > 0": lambda h: scaled(h, "g", lambda v: -v),
        "the search reported": lambda h: {**h, "h_i^{n+1}": str(Fr(h["h_i^{n+1}"]) - 1)}})
    ok = lambda h: {**h, "state": {k: "1" if k != "lam" else "1/4" for k in h["state"]} | {"mm1": "0", "m0": "0", "mp1": "0"}}
    each(monkeypatch, systems, "_depth_point", run, {"violated relation": lambda h: {**ok(h), "h_i^{n+1}": "-1"}})


def test_system_conservation(monkeypatch):
    spec = load("schemes/systems/broken-shallow-water-nonconservative.json")
    flat = lambda r: [{c: Fr(1) for c in cell} for cell in r[0]]
    each(monkeypatch, systems, "_changing_state", lambda: systems.conservation(spec), {
        "lam is non-zero": lambda r: (r[0], {**r[1], "lam": Fr(0)}, r[2]),
        "h > 0 (the stated domain)": lambda r: ([{**cell, "h": -cell["h"]} for cell in r[0]], r[1], r[2]),
        "g > 0 (the stated domain)": lambda r: (r[0], {**r[1], "g": Fr(-1)}, r[2]),
        "no component's total changes": lambda r: (flat(r), r[1], [Fr(0)] * len(r[2])),
        "the search reported": lambda r: (r[0], r[1], [x + 1 for x in r[2]])})


def test_system_points_hyperbolicity_and_consistency(monkeypatch):
    """`systems._points` is relied on for "in the domain" and "every coordinate non-zero". With a generator that
    yields a point outside the domain (where the discriminant, resp. the residual, does have the refuting
    value), the replay refuses the row."""
    ell = load("schemes/systems/broken-shallow-water-elliptic.json")
    assert systems.hyperbolicity(ell)["status"] == checks.REFUTED
    with monkeypatch.context() as m:           # -4 g h <= 0 at g = h = -1: outside g > 0, h > 0
        m.setattr(systems, "_points", lambda names, positive, **k: iter([{v: Fr(-1) for v in names}]))
        unconfirmed(systems.hyperbolicity(ell), "> 0 (the stated domain)")
    with monkeypatch.context() as m:           # a wrong value at a point of the domain
        m.setattr(poly, "evaluate", lambda p, env, _f=poly.evaluate, **k: _f(p, env) - 1)
        unconfirmed(systems.hyperbolicity(ell), "the search reported")
    # a declared depth flux with (hL + hR)/2 added: F_h(q, q) - f_h(q) = h. The same scheme given as an update:
    # the recovered flux is fixed by F(q*, q*) = f(q*) at the base state h* = 1, so the residual is h - 1
    for bad, shift in ((_sw_flux(), 0), (_sw_update("h0 - lam*(mp1 - mm1)/2 - lam*(hp1 - hm1)/2"), 1)):
        row = systems.consistency(bad)
        assert row["status"] == checks.REFUTED and row["witness"]["component"] == "h", row["detail"]
        assert Fr(row["witness"]["residual_value"]) == Fr(row["witness"]["point"]["h"]) - shift
        with monkeypatch.context() as m:
            m.setattr(systems, "_points", lambda names, positive, **k: iter([{v: Fr(-2) for v in names}]))
            unconfirmed(systems.consistency(bad), "> 0 (the stated domain)")
        with monkeypatch.context() as m:
            m.setattr(poly, "evaluate", lambda p, env, _f=poly.evaluate, **k: (_f(p, env) or 0) + 1)
            unconfirmed(systems.consistency(bad))      # a wrong value: reported != replayed, or no violation there


def _sw_flux():
    spec = load("schemes/systems/shallow-water-lax-friedrichs.json")
    nf = list(spec["scheme"]["numerical_flux"])
    nf[0] = f"({nf[0]}) + (hL + hR)/2"
    return {**spec, "scheme": {**spec["scheme"], "numerical_flux": nf}}


def _sw_update(depth: str):
    """Shallow water as updates (no declared flux): a depth update that telescopes to F_h = m + h, and the
    momentum update of the centred flux."""
    spec = load("schemes/systems/shallow-water-lax-friedrichs.json")
    mom = "m0 - lam*((mp1^2/hp1 + g*hp1^2/2) - (mm1^2/hm1 + g*hm1^2/2))/2"
    return {**spec, "scheme": {"update": [depth, mom]}, "named_claims": ["consistent"], "claims": {}}


# ---------------------------------------------------------------- linear.py

UPWIND, LXF = "schemes/advection-upwind.json", "schemes/advection-lax-friedrichs.json"


def test_von_neumann(monkeypatch):
    """The search reads `_value` on the grid of the normal form. On upwind, stable on [0, 1]: a `_value` that
    says -1 everywhere (after a certificate that is made to fail) names a point of the range where |g|^2 <= 1;
    and a failing box outside the range, at nu = 2, cos(theta) = -1, where |g|^2 = 9 really exceeds 1."""
    assert linear.von_neumann(load("schemes/broken-advection-ftcs.json"))["status"] == checks.REFUTED
    spec = load(UPWIND)
    assert linear.von_neumann(spec)["status"] == checks.VERIFIED
    with monkeypatch.context() as m:
        m.setattr(linear, "_certify_box", lambda g, nu, z: (None, []))
        m.setattr(linear, "_value", lambda g, n, z: Fr(-1))
        unconfirmed(linear.von_neumann(spec), "|g|^2 exceeds 1")
    with monkeypatch.context() as m:
        m.setattr(linear, "_certify_box", lambda g, nu, z: (None, [((Fr(2), Fr(2)), (Fr(-1), Fr(-1)))]))
        m.setattr(linear, "_value", lambda g, n, z, _f=linear._value: _f(g, n, z) if n > 1 else Fr(1))
        unconfirmed(linear.von_neumann(spec), "nu = 2 is outside the claimed range [0, 1]")
    with monkeypatch.context() as m:           # a wrong value at a real violation
        m.setattr(linear, "_value", lambda g, n, z, _f=linear._value: _f(g, n, z) - 1)
        unconfirmed(linear.von_neumann(load("schemes/broken-advection-ftcs.json")), "the search reported")


def test_von_neumann_small_cfl(monkeypatch):
    """Not a point witness: REFUTED says |g| > 1 for every nu in (0, nu1]. What the replay covers is the three
    spot values and that cos(theta) = z0 is in [-1, 1]; the bound for all small nu rests on the normal form.
    Lax-Friedrichs has 1 - |g|^2 = (1 - z^2)(1 - nu^2), negative at z = 2 for small nu: outside [-1, 1]."""
    ftcs = load("schemes/broken-advection-ftcs.json")
    assert linear.von_neumann_small_cfl(ftcs)["status"] == checks.REFUTED
    with monkeypatch.context() as m:
        m.setattr(linear, "_value", lambda g, n, z, _f=linear._value: _f(g, n, z) - 1)
        unconfirmed(linear.von_neumann_small_cfl(ftcs), "the search reported")
    assert linear.von_neumann_small_cfl(load(LXF))["status"] == checks.VERIFIED
    monkeypatch.setattr(linear, "Z_TRIES", [Fr(2)])
    unconfirmed(linear.von_neumann_small_cfl(load(LXF)), "cos(theta) = 2 is outside the claimed range [-1, 1]")


@pytest.mark.parametrize("check", [linear.max_principle_linear, linear.tvd_linear])
def test_linear_negative_coefficient(monkeypatch, check):
    """`negative_coefficient` returns (k, nu, c_k(nu)) from the Sturm decision; nu is not tested there against
    the range."""
    spec = load(LW_TVD)
    hi = Fr(spec["claims"]["tvd_cfl"][1])
    mutants = {"outside the claimed range": lambda r: (r[0], (r[1][0], hi + 1, r[1][2]))}
    if check is linear.max_principle_linear:
        mutants["the search reported"] = lambda r: (r[0], (r[1][0], r[1][1], r[1][2] - 1))
        mutants["the search reported|k"] = lambda r: (r[0], (r[1][0] + 1, r[1][1], r[1][2]))
    each(monkeypatch, linear, "negative_coefficient", lambda: check(spec), mutants)


# ---------------------------------------------------------------- ssp.py

def test_ssp_violation(monkeypatch):
    spec = load("schemes/ssp/broken-advection-upwind-ssprk33-wide-cfl.json")
    cfl = Fr(spec["claims"]["ssp"]["cfl"])
    each(monkeypatch, ssp, "_violation_search", lambda: ssp.ssp_violation(spec), {
        "outside the claimed range": lambda r: ((r[0][0], cfl + 1), r[1]),
        "is positive": lambda r: ((r[0][0], Fr(0)), r[1]),
        "does not break": lambda r: (([Fr(1)] * 6, r[0][1]), r[1])})


def test_ssp_linear_refutation_needs_nu_in_the_range(monkeypatch):
    spec = load("schemes/ssp/broken-advection-upwind-ssprk33-wide-cfl.json")
    assert ssp.ssp_linear(spec)["status"] == checks.REFUTED
    cfl = Fr(spec["claims"]["ssp"]["cfl"])
    monkeypatch.setattr(ssp.U, "nonneg_on", lambda c, lo, hi, _f=ssp.U.nonneg_on:
                        {**_f(c, lo, hi), "counterexample": {"x": hi + 3}} if not _f(c, lo, hi)["nonneg"] else _f(c, lo, hi))
    unconfirmed(ssp.ssp_linear(spec), f"nu = {cfl + 3} is outside the claimed range")


def test_shu_osher_certificate_checks_under_python_O():
    """The two checks of `shu_osher_certificate` were `assert` statements, which `python -O` removes. Run under
    -O in a child process: a wrong round trip (shu_osher_K replaced) and an inadmissible form (shu_osher_ratio
    replaced) must still raise, and the unbroken call must still return."""
    code = """
import sys
from fractions import Fraction
from physverify.schemes import ssp
assert True is False or sys.flags.optimize == 1          # asserts are off in this process
K = ssp.method_K("ssprk33")[0]
c = ssp.coefficient("ssprk33")
print("ok", ssp.shu_osher_certificate(K, c["r"])["ratio"])
real_K, real_ratio = ssp.shu_osher_K, ssp.shu_osher_ratio
for name, fake in (("K", lambda a, b: [row + [Fraction(1)] for row in real_K(a, b)]),
                   ("ratio", lambda a, b: {**real_ratio(a, b), "admissible": False})):
    setattr(ssp, "shu_osher_" + name, fake)
    try:
        ssp.shu_osher_certificate(K, c["r"])
        print("accepted", name)
    except AssertionError as ex:
        print("raised", name)
    ssp.shu_osher_K, ssp.shu_osher_ratio = real_K, real_ratio
"""
    out = subprocess.run([sys.executable, "-O", "-c", code], capture_output=True, text=True, cwd=ROOT)
    assert out.returncode == 0, out.stderr
    assert out.stdout.split() == ["ok", "1", "raised", "K", "raised", "ratio"], out.stdout


def test_ssp_coefficient_does_not_name_a_class_witness_that_is_not_attached(monkeypatch):
    spec = {"name": "t", "named_claims": ["ssp_coefficient"],
            "claims": {"ssp_coefficient": {"method": "ssprk33", "relation": "=", "value": "1"}}}
    row = ssp_class.ssp_coefficient(spec)
    assert row["status"] == checks.VERIFIED, row
    assert row["detail"].endswith("(exact: an admissible Shu-Osher form with ratio C, and a class witness above C)")
    assert ssp.coefficient("ssprk33")["witness"] is not None
    monkeypatch.setattr(ssp, "class_witness", lambda K, r: None)
    row = ssp_class.ssp_coefficient(spec)
    assert row["status"] == checks.VERIFIED
    assert "a class witness above C)" not in row["detail"] and "no class witness above C attached" in row["detail"]


# ---------------------------------------------------------------- fixedjump.py

def test_fixed_jump_replay_is_on_the_update_as_written(monkeypatch):
    """`_identities` (normal forms in lam) says which pairs are frozen. With identities that say "frozen" for
    the pair 2 | 1 only (a Lax shock of Burgers with f(2) != f(1), which this scheme does move: H(2, 1, 1) =
    1 + lam), that pair goes to `_replay`, which evaluates the update as the spec writes it at every window."""
    spec = load("schemes/broken-burgers-nonconservative.json")
    for check in (fixedjump.stationary_rh_violation, fixedjump.stationary_shock_rh_violation):
        row = check(spec)
        assert row["status"] == checks.REFUTED and all(Fr(v) in (Fr(row["witness"]["uL"]), Fr(row["witness"]["uR"]))
                                                       for v in row["witness"]["replay"].values())
    zero = lambda H, stencil, uL, uR: {w: {} if (uL, uR) == (2, 1) else {(): Fr(1)} for w, _ in fixedjump.windows(stencil)}
    with monkeypatch.context() as m:
        m.setattr(fixedjump, "_identities", zero)
        unconfirmed(fixedjump.stationary_rh_violation(spec), "is its centre value")
        unconfirmed(fixedjump.stationary_shock_rh_violation(spec), "is its centre value")
    # the replay itself: equal fluxes, and a pair that is no Lax shock
    from physverify.expr import intern
    H, f = intern(checks.update(spec)), checks.pde_flux(spec)
    assert fixedjump._replay(H, f, checks.STENCIL, Fr(1), Fr(0), [Fr(1, 2)], True) is not None
    with pytest.raises(replay.Failed, match="violated relation"):
        fixedjump._replay(H, f, checks.STENCIL, Fr(1), Fr(-1), [Fr(1, 2)])            # f(1) = f(-1)
    with pytest.raises(replay.Failed):
        fixedjump._replay(H, f, checks.STENCIL, Fr(0), Fr(1), [Fr(1, 2)], True)       # f'(uL) < f'(uR), or not frozen
    assert fixedjump._replay(parse("u0 + lam*(up1 - um1)/(u0 - 1)"), f, checks.STENCIL, Fr(1), Fr(0), [Fr(1)]) is None


# ---------------------------------------------------------------- harten_class.py

def test_monotone_class_counterexample_is_replayed(monkeypatch):
    spec = load("benchmark/classes/broken-monotone-flux-class-wide-cfl.json")
    each(monkeypatch, harten_class, "monotone_counterexample", lambda: harten_class.monotone_class(spec), {
        "flux bounds": lambda ce: {**ce, "p": str(Fr(ce["parameters"]["a_hi"]) + 1)},         # outside the class
        "rise of the total variation": lambda ce: {**ce, "u": ["0"] * len(ce["u"])},          # not violating
        "does not reproduce": lambda ce: {**ce, "TV(v)": str(Fr(ce["TV(v)"]) + 1)}})          # a wrong value


def test_limiter_class_counterexample_is_replayed(monkeypatch):
    spec = load("benchmark/classes/broken-limiter-class-above-2.json")
    nu_max = Fr(spec["claims"]["tvd_limiter_class"]["nu_max"])
    big = lambda ce: {**ce, "phi at the ratios of the data": {r: str(Fr(y) + 5) for r, y in ce["phi at the ratios of the data"].items()}}
    each(monkeypatch, harten_class, "limiter_counterexample", lambda: harten_class.limiter_class(spec), {
        "the range of nu": lambda ce: {**ce, "nu": str(nu_max + 1)},
        "the bounds on phi": big,
        "rise of the total variation": lambda ce: {**ce, "u": ["0"] * len(ce["u"])},
        "does not reproduce": lambda ce: {**ce, "TV(v)": str(Fr(ce["TV(v)"]) + 1)}})


# ---------------------------------------------------------------- cellaverage.py (the one exception outside schemes/)

def test_cellaverage_witness_tests_the_claimed_range(monkeypatch):
    """Degree 1, hypothesis = the cell average, update = p(1/2): REFUTED (p = 1/2 + 3y). The lam0 of the witness
    comes from `_outside_point`; one outside the claimed [0, 1] is refused."""
    rec = {"degree": 1, "values": {"a": [0, "avg"], "b": [0, "1/2"]}, "update": "b", "hypotheses": ["a"]}
    claim = {"claim": "cell_average_max_principle", "lam": ["0", "1"]}
    out = cellaverage.check_claim(rec, claim)
    assert out["verdict"] == "REFUTED" and 0 <= Fr(out["lam"]) <= 1
    for lam0 in (Fr(2), Fr(-1, 2)):
        with monkeypatch.context() as m:
            m.setattr(cellaverage, "_outside_point", lambda res, lo, hi, _x=lam0: _x)
            out = cellaverage.check_claim(rec, {**claim, "lam": ["0", "1/2"]})
            assert out["verdict"] == "UNKNOWN" and out["reason"].startswith(PREFIX) and "claimed range" in out["reason"]
    with pytest.raises(cellaverage.Unknown):
        cellaverage._witness({}, [], Fr(2), {}, "", (Fr(0), Fr(1)))


# ---------------------------------------------------------------- which committed specs the abs fault could reach

def _dicts(value):
    if isinstance(value, dict):
        yield value
        for x in value.values():
            yield from _dicts(x)
    elif isinstance(value, list):
        for x in value:
            yield from _dicts(x)


def _kinds(e):
    yield e.kind
    for a in e.args:
        yield from _kinds(a)


def test_no_committed_amplification_spec_writes_a_square_root():
    """The fault that test_stated_amplification pins (a stated g with abs or sqrt was REFUTED on the normal form)
    could reach a committed spec only if one states an amplification factor with a square root. Every JSON and
    JSON-lines file under schemes/ and benchmark/ is read (never written) and searched, at any depth, for a
    stated identity of the form `amplification`. abs, min, max and minmod have no node of their own: the parser
    writes each through sqrt(x^2) (expr.piecewise), so one test for a `sqrt` node covers all five spellings.
    The count and the two file names are those the row of docs/FAULTS.md prints; no file under benchmark/ uses
    the form."""
    import json
    assert all("sqrt" in set(_kinds(parse(f"{name}({args})"))) for name, args in
               (("abs", "x"), ("sqrt", "x"), ("min", "x, y"), ("max", "x, y"), ("minmod", "x, y")))
    found, files = [], 0
    for top in ("schemes", "benchmark"):
        for path in sorted((ROOT / top).rglob("*.json*")):
            if path.suffix not in (".json", ".jsonl"):
                continue
            text = path.read_text()
            docs = [json.loads(l) for l in text.splitlines() if l.strip()] if path.suffix == ".jsonl" else [json.loads(text)]
            files += 1
            found += [(str(path.relative_to(ROOT)), d["g"]) for doc in docs for d in _dicts(doc)
                      if d.get("form") == "amplification"]
    assert files > 200
    assert [p for p, _ in found] == ["schemes/identity/amplification-upwind.json",
                                     "schemes/identity/broken-amplification-upwind.json"]
    for path, g in found:
        assert "sqrt" not in set(_kinds(parse(g))), (path, g)
    assert all(schemes.load(ROOT / p)["claims"]["stated_identity"]["form"] == "amplification" for p, _ in found)
    row = next(l for l in (ROOT / "docs" / "FAULTS.md").read_text().splitlines() if "The amplification form of `stated_identity`" in l)
    assert f"{len(found)} committed specs use this form (`amplification-upwind.json` and `broken-amplification-upwind.json`" in row
    assert "neither writes an absolute value or a square root, and no file under `benchmark/`" in row
    assert not any(p.startswith("benchmark/") for p, _ in found)
