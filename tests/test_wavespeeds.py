"""Stated wave speeds against the flux Jacobian (physverify/schemes/wavespeeds.py): our own specs, the hand-computed
cases, float eigenvalues as an independent check, four mutants, and the step itself on a periodic grid."""

import inspect
import random
from fractions import Fraction as F

import numpy as np
import pytest

from physverify.schemes import univariate as U, wavespeeds as W

TESTED, REFUTED, WARNING, UNKNOWN, NA = "TESTED", "REFUTED", "WARNING", "UNKNOWN", "NOT_APPLICABLE"


def maxwell(alpha, beta, chi, stated=("a*c - b", "b - a*c")):
    """Constant lapse a, shift b: the pair (D, phi) with true speeds +-c chi sqrt(a), and one light pair."""
    return {"pde": {"state": ["D", "phi", "Dy", "Bz"],
                    "flux": ["c^2*x*phi", "x*a*D", "a*c^2*Bz - b*Dy", "a*Dy - b*Bz"]},
            "params": {"a": alpha, "b": beta, "c": "1", "x": chi},
            "wave_speeds": [f"({s})*x" for s in stated] + ["-b - a*c", "-b + a*c"]}


VACUUM = {"D": 1, "phi": 0, "Dy": 0, "Bz": 0}

_B2 = "(Bx^2 + By^2 + Bz^2)"
_P = f"(g - 1)*(E - (m1^2 + m2^2 + m3^2)/(2*rho) - {_B2}/2)"
_IDEAL = ["m1", f"m1^2/rho + {_P} + {_B2}/2 - Bx^2", "m1*m2/rho - Bx*By", "m1*m3/rho - Bx*Bz",
          "0", "m1*By/rho - Bx*m2/rho", "m1*Bz/rho - Bx*m3/rho",
          f"(E + {_P} + {_B2}/2)*m1/rho - Bx*(m1*Bx + m2*By + m3*Bz)/rho"]
_NAMES = ["rho", "m1", "m2", "m3", "Bx", "By", "Bz", "E"]


def mhd(stated, fan=None, ch=None):
    """Ideal MHD with Bx carried along; with ch, the cleaning pair Bx_t + psi_x = 0, psi_t + ch^2 Bx_x = 0."""
    flux, state = list(_IDEAL), list(_NAMES)
    if ch is not None:
        flux[4], state = "psi", state + ["psi"]
        flux.append("ch^2*Bx")
    return {"pde": {"state": state, "flux": flux, "domain": {"rho": "positive"}},
            "params": {"g": "5/3", **({"ch": ch} if ch is not None else {})},
            "wave_speeds": stated, **({"fan_speeds": fan} if fan else {})}


def mhd_state(u, Bx=0, By=0, p=F(3, 5), v=(0, 0), psi=None):
    """rho = 1, so with By = 0 and p = 3/5 the sound speed is 1."""
    q = {"rho": 1, "m1": F(u), "m2": v[0], "m3": v[1], "Bx": F(Bx), "By": F(By), "Bz": 0,
         "E": p * F(3, 2) + (F(u) ** 2 + v[0] ** 2 + v[1] ** 2) / 2 + (F(Bx) ** 2 + F(By) ** 2) / 2}
    return q if psi is None else {**q, "psi": psi}


EULER = {"pde": {"state": ["rho", "m", "E"], "domain": {"rho": "positive"},
                 "flux": ["m", "m^2/rho + (g - 1)*(E - m^2/(2*rho))", "(g*E - (g - 1)*m^2/(2*rho))*m/rho"]},
         "params": {"g": "7/5"},
         "wave_speeds": [f"m/rho {s} sqrt(g*(g - 1)*(E - m^2/(2*rho))/rho)" for s in "-+"] + ["m/rho"]}
ISOTHERMAL = {"pde": {"state": ["rho", "m"], "flux": ["m", "m^2/rho + a^2*rho"], "domain": {"rho": "positive"},
                      "parameters": {"a": "positive"}}, "wave_speeds": ["m/rho - a", "m/rho + a"]}
PLAIN = {"pde": {"state": ["Ey", "Bz"], "flux": ["c^2*Bz", "Ey"]}, "params": {"c": "3"}, "wave_speeds": ["-c", "c"]}


def euler_state(rho, u, p):
    return {"rho": F(rho), "m": F(rho) * F(u), "E": F(p) * F(5, 2) + F(rho) * F(u) ** 2 / 2}


def linear(A, speeds, fan=None):
    """q_t + A q_x = 0 with a constant rational matrix."""
    names = [f"q{i}" for i in range(len(A))]
    return ({"pde": {"state": names, "flux": [" + ".join(f"({a})*{q}" for a, q in zip(row, names)) for row in A]},
             "wave_speeds": [str(s) for s in speeds], **({"fan_speeds": [str(s) for s in fan]} if fan else {})},
            {q: 0 for q in names})


def rows(spec, state, stepper=None, r=None):
    out = {x["check"]: x for x in W.at_state(spec, state, stepper, r)}
    assert all(set(W.SCOPE) <= set(x["assumptions"]) for x in out.values())
    return out


def statuses(got):
    return tuple(got[k]["status"] for k in ("wave_spectrum", "wave_bracket", "hll_viscosity"))


# ---------------------------------------------------------------- the hand-computed cases

@pytest.mark.parametrize("alpha, beta, chi, expected", [
    ("7/10", "1/2", "1", (REFUTED, WARNING, REFUTED)),
    ("7/10", "7/10", "1", (REFUTED, WARNING, REFUTED)),
    ("1/2", "7/10", "1", (REFUTED, WARNING, REFUTED)),
    ("1", "1/2", "1", (REFUTED, WARNING, TESTED)),
    ("7/10", "7/10", "0", (TESTED, TESTED, TESTED)),
    ("1/4", "0", "1", (REFUTED, WARNING, TESTED)),
])
@pytest.mark.parametrize("light_only", [False, True])
def test_maxwell_with_cleaning(alpha, beta, chi, expected, light_only):
    """The verdicts are the same whether the fan is built from all stated speeds or from the light speeds alone."""
    spec = maxwell(alpha, beta, chi)
    if light_only:
        spec["fan_speeds"] = spec["wave_speeds"][2:]
    got = rows(spec, VACUUM)
    assert statuses(got) == expected and got["real_speeds"]["status"] == TESTED and "hll_step" not in got
    if expected[0] == REFUTED:
        assert got["wave_spectrum"]["witness"]["real eigenvalues missing"] == 2
    if expected[2] == REFUTED:
        (w,) = got["hll_viscosity"]["witness"]["negative"]
        lo, hi = map(F, w["in the open interval"])
        a = F(alpha)
        assert 0 < lo and lo ** 2 < a < hi ** 2 and w["sign of Q"] == "negative"       # it isolates +sqrt(a)


def test_maxwell_step_trap_pair():
    spec = maxwell("1/4", "0", "1")
    assert W.viscosity(F(-1, 4), F(1, 4)) == [F(1, 4), 0]                # Q = 1/4 for every lam
    assert rows(spec, VACUUM, W.SSP_RK3, "8/5")["hll_step"]["status"] == TESTED
    assert rows(spec, VACUUM, W.FORWARD_EULER, 1)["hll_step"]["status"] == TESTED
    bad = rows(spec, VACUUM, W.FORWARD_EULER, "8/5")["hll_step"]
    assert bad["status"] == REFUTED and all(F(w["|R|^2"]) > 1 for w in bad["witness"]["growing"])
    g2 = W.growth_squared(W.FORWARD_EULER, F(1, 2), F(1, 4), F(8, 5))
    top = -g2[1] / (2 * g2[2])
    assert top == F(1, 2) and U.ev(g2, top) == F(28, 25)                 # growth sqrt(1.12) = 1.0583


@pytest.mark.parametrize("u, ch, q, viscosity", [
    ("1/2", 2, F(-1, 4), REFUTED), ("9/10", "1/2", F(-13, 50), REFUTED), ("0", 2, None, TESTED)])
def test_mhd_with_cleaning(u, ch, q, viscosity):
    """The fan is u -+ c; the stated list is once without the cleaning speeds, once complete."""
    fan = ["m1/rho - 1", "m1/rho + 1"]
    ideal = fan + ["m1/rho"] * 5
    for stated, spectrum in ((ideal, REFUTED), (ideal + ["ch", "-ch"], TESTED)):
        got = rows(mhd(stated, fan, ch), mhd_state(u, psi=0))
        assert statuses(got) == (spectrum, WARNING, viscosity)            # -ch < u - c in all three
        if q is not None:
            (w,) = got["hll_viscosity"]["witness"]["negative"]
            assert F(w["value"]) == -F(ch) and F(w["Q"]) == q


@pytest.mark.parametrize("u", ["1/2", "-1/3", "3"])
@pytest.mark.parametrize("Bx, alfven, slow, fast", [(0, 0, 0, 1), (2, 2, 1, 2)])
def test_ideal_mhd_with_u_twice_and_no_zero(u, Bx, alfven, slow, fast):
    stated = ["m1/rho", "m1/rho"] + [f"m1/rho {s} {c}" for s in "+-" for c in (alfven, slow, fast)]
    got = rows(mhd(stated), mhd_state(u, Bx))
    assert statuses(got)[0] == REFUTED and got["hll_viscosity"]["status"] != REFUTED
    assert "stated too often" in got["wave_spectrum"]["detail"]
    assert got["wave_spectrum"]["witness"]["real eigenvalues missing"] == 1
    right = rows(mhd(["0"] + stated[1:]), mhd_state(u, Bx))
    assert right["wave_spectrum"]["status"] == TESTED and right["hll_viscosity"]["status"] != REFUTED


@pytest.mark.parametrize("spec, state", [
    (EULER, euler_state(7, 0, 5)), (EULER, euler_state(7, "1/3", 5)), (EULER, euler_state(7, -4, 5)),
    (ISOTHERMAL, {"rho": 2, "m": 1, "a": "3/2"}), (ISOTHERMAL, {"rho": 2, "m": -9, "a": 1}),
    (PLAIN, {"Ey": 1, "Bz": 2})])
def test_correct_speeds_pass_without_a_warning(spec, state):
    got = rows(spec, state)
    assert {x["status"] for x in got.values()} == {TESTED} and "defective" not in got["real_speeds"]["detail"]
    assert "scope: two-wave HLL flux only" in W.render(list(got.values()))


# ---------------------------------------------------------------- edges

def test_a_wave_exactly_at_the_threshold_is_not_negative():
    # fan [-1, 2]: Q < 0 iff lam < -4; fan [-2, 1]: iff lam > 4
    for A, fan in (([[-4]], (-1, 2)), ([[4]], (-2, 1))):
        spec, q = linear(A, A[0], fan)
        assert rows(spec, q)["hll_viscosity"]["status"] == TESTED
        spec, q = linear([[A[0][0] * F(1001, 1000)]], A[0], fan)
        assert rows(spec, q)["hll_viscosity"]["status"] == REFUTED


def test_a_wave_exactly_at_the_fan_edge_is_inside():
    spec, q = linear([[1, 0], [0, -2]], (1, -2))
    assert statuses(rows(spec, q)) == (TESTED, TESTED, TESTED)


def test_euler_equality_at_an_irrational_speed():
    """lam = +-sqrt 2, fan [-2, 2], Q = 2: r lam^2 = Q at r = 1, but r Q <= 1 needs r <= 1/2. With fan [-1, 1], Q = 1 and
    r = 1/2 the first condition is an equality at the irrational speed."""
    A = [[0, 2], [1, 0]]
    spec, q = linear(A, (-2, 2))
    assert rows(spec, q, W.FORWARD_EULER, "1/2")["hll_step"]["status"] == TESTED
    assert rows(spec, q, W.FORWARD_EULER, "501/1000")["hll_step"]["status"] == REFUTED
    spec, q = linear(A, (-1, 1))
    assert rows(spec, q, W.FORWARD_EULER, "1/2")["hll_step"]["status"] == TESTED
    assert rows(spec, q, W.FORWARD_EULER, "501/1000")["hll_step"]["status"] == REFUTED
    assert rows(spec, q, W.SSP_RK3, "1/2")["hll_step"]["status"] == UNKNOWN


def test_complex_defective_undefined():
    spec, q = linear([[0, -1], [1, 0]], (-1, 1))
    got = rows(spec, q, W.FORWARD_EULER, "1/2")
    assert got["real_speeds"]["status"] == REFUTED and "not hyperbolic" in got["real_speeds"]["detail"]
    assert got["hll_viscosity"]["status"] == UNKNOWN and got["hll_step"]["status"] == NA
    spec, q = linear([[1, 1], [0, 1]], (1, 1))
    got = rows(spec, q, W.FORWARD_EULER, "1/2")
    assert got["wave_spectrum"]["status"] == TESTED and "settles nothing" in got["hll_viscosity"]["detail"]
    assert got["hll_viscosity"]["status"] == got["hll_step"]["status"] == UNKNOWN
    spec, q = linear([[1]], (0,))
    got = rows(spec, q, W.FORWARD_EULER, 1)
    assert got["hll_viscosity"]["status"] == got["hll_step"]["status"] == NA and "undefined" in got["hll_viscosity"]["detail"]


def test_refused_inputs():
    one = lambda spec, state, *a: W.at_state(spec, state, *a)[0]
    irrational = one(EULER, euler_state(1, 0, 1))
    assert irrational["status"] == UNKNOWN and "no rational value" in irrational["detail"]
    assert "unbound" in one({**PLAIN, "wave_speeds": ["w"]}, {"Ey": 1, "Bz": 2})["detail"]
    assert "exactly" in one(PLAIN, {"Ey": 1})["detail"]
    assert one(EULER, {"rho": -1, "m": 0, "E": 1})["status"] == "MALFORMED"
    assert one({**PLAIN, "wave_speeds": []}, {"Ey": 1, "Bz": 2})["status"] == "MALFORMED"
    assert one(PLAIN, {"Ey": 1, "Bz": 2}, W.FORWARD_EULER, 0)["status"] == "MALFORMED"
    for bad in ((W.FORWARD_EULER, None), (None, 1), ("rk4", 1)):
        with pytest.raises(ValueError):
            W.at_state(PLAIN, {"Ey": 1, "Bz": 2}, *bad)
    with pytest.raises(ValueError):
        W.at_state(PLAIN, {"Ey": 0.1, "Bz": 2})


# ---------------------------------------------------------------- float eigenvalues, an independent check

def _random_cases(n=200, seed=7):
    """MHD with cleaning at random states (Jacobian by complex step below) and random constant matrices."""
    rng = random.Random(seed)
    q = lambda lo, hi, d=4: F(rng.randint(lo * d, hi * d), d)
    for k in range(n):
        if k % 2:
            m = rng.choice((2, 3, 4, 5))
            A = [[q(-3, 3, 2) for _ in range(m)] for _ in range(m)]
            if rng.random() < .6:                                    # symmetric: real speeds
                A = [[A[max(i, j)][min(i, j)] for j in range(m)] for i in range(m)]
            spec, state = linear(A, [q(-3, 3) for _ in range(rng.randint(1, m))])
        else:
            spec = mhd([str(q(-3, 3)) for _ in range(rng.randint(1, 4))], ch=str(q(1, 3)))
            state = mhd_state(q(-2, 2), q(-2, 2), q(-2, 2), q(1, 3), (q(-1, 1), q(-1, 1)), psi=0)
        yield spec, state


def _float_jacobian(spec, state):
    names = spec["pde"]["state"]
    params = {k: float(F(v)) for k, v in spec.get("params", {}).items()}
    code = [compile(f.replace("^", "**"), "flux", "eval") for f in spec["pde"]["flux"]]
    out = np.zeros((len(names), len(names)))
    for j, x in enumerate(names):
        env = {**params, **{k: float(v) for k, v in state.items()}}
        env[x] = env[x] + 1e-30j
        out[:, j] = [np.imag(eval(c, {}, env)) / 1e-30 for c in code]
    return out


def test_float_eigenvalues_agree_at_200_random_states():
    seen, close = {k: 0 for k in ("negative", "outside", "complex", "fine")}, 0
    for spec, state in _random_cases():
        got = rows(spec, state)
        lam = np.linalg.eigvals(_float_jacobian(spec, state))
        real = [x.real for x in lam if abs(x.imag) < 1e-5]
        assert (got["real_speeds"]["status"] == REFUTED) == (len(real) < len(lam))
        sL, sR = min(0., *(float(F(s)) for s in spec["wave_speeds"]), 0.), max(0., *(float(F(s)) for s in spec["wave_speeds"]), 0.)
        if sL == sR:
            assert got["hll_viscosity"]["status"] == NA
            continue
        Q = [((sL + sR) * x - 2 * sL * sR) / (sR - sL) for x in real]
        gap = [min(x - sL, sR - x) for x in real]
        if min(map(abs, Q + gap), default=1) < 1e-5:
            close += 1
            continue
        wit = got["hll_viscosity"]["witness"].get("negative", [])
        assert sum(w["multiplicity"] for w in wit) == sum(x < 0 for x in Q)
        assert (got["hll_viscosity"]["status"] == REFUTED) == any(x < 0 for x in Q)
        out = got["wave_bracket"]["witness"]["outside"]
        assert sum(w["multiplicity"] for w in out) == sum(x < 0 for x in gap)
        for key, hit in (("negative", wit), ("outside", out), ("complex", len(real) < len(lam)), ("fine", not wit and not out)):
            seen[key] += bool(hit)
    assert close <= 40 and min(seen.values()) >= 10, (seen, close)


def test_the_euler_conditions_are_the_growth_factor():
    """The two conditions of the docstring against |R|^2 <= 1 decided as a polynomial in cos theta."""
    rng, seen = random.Random(3), set()
    for _ in range(300):
        lam, q, r = F(rng.randint(-8, 8), 4), F(rng.randint(-2, 8), 4), F(rng.randint(1, 8), 4)
        both = all(U.ev(g, lam) >= 0 for g in W.euler_conditions([q], r))
        g2 = W.growth_squared(W.FORWARD_EULER, lam, q, r)
        assert both == U.nonneg_on(U.add([1], g2, -1), -1, 1)["nonneg"]
        seen.add(both)
        for stepper in (W.FORWARD_EULER, W.SSP_RK3):
            t = rng.uniform(0, 3.1)
            z = complex(-float(r * q) * (1 - np.cos(t)), -float(r * lam) * np.sin(t))
            R = 1 + z + (z ** 2 / 2 + z ** 3 / 6 if stepper == W.SSP_RK3 else 0)
            p = W.growth_squared(stepper, lam, q, r)
            assert abs(sum(float(a) * np.cos(t) ** k for k, a in enumerate(p)) - abs(R) ** 2) < 1e-9 * (1 + abs(R) ** 2)
    assert seen == {True, False}


# ---------------------------------------------------------------- mutants

def _cases_that_must_hold():
    got = rows(*linear([[3]], (1, 2)))                                    # both speeds > 0: sL = 0 by clipping
    assert got["hll_viscosity"]["witness"]["sL"] == "0" and statuses(got) == (REFUTED, WARNING, TESTED)
    assert rows(*linear([[1]], (1, 2)))["wave_bracket"]["status"] == TESTED
    test_mhd_with_cleaning("1/2", 2, F(-1, 4), REFUTED)
    test_a_wave_exactly_at_the_threshold_is_not_negative()
    test_right_speeds_with_wrong_multiplicities_are_a_wrong_list()
    test_correct_speeds_pass_without_a_warning(PLAIN, {"Ey": 1, "Bz": 2})


@pytest.mark.parametrize("function, old, new", [
    ("frozen", '"sL": min([Fraction(0), *fan]), "sR": max([Fraction(0), *fan])', '"sL": min(fan), "sR": max(fan)'),
    ("_viscosity", 'sL, sR = fr["sL"], fr["sR"]', 'sR, sL = fr["sL"], fr["sR"]'),
    ("_viscosity", "sign_at(r, Q) < 0", "sign_at(r, Q) <= 0"),
    ("_spectrum", "if q == p:", "if set(stated) == {r.value for r in fr['roots']}:"),
])
def test_mutants_are_caught(monkeypatch, function, old, new):
    _cases_that_must_hold()
    source = inspect.getsource(getattr(W, function))
    assert source.count(old) == 1
    space = dict(vars(W))
    exec(source.replace(old, new), space)
    monkeypatch.setattr(W, function, space[function])
    with pytest.raises(AssertionError):
        _cases_that_must_hold()


def test_right_speeds_with_wrong_multiplicities_are_a_wrong_list():
    got = rows(*linear([[1, 0, 0], [0, 1, 0], [0, 0, 2]], (1, 2, 2)))
    assert got["wave_spectrum"]["status"] == REFUTED and got["wave_spectrum"]["witness"]["not eigenvalues"] == []


# ---------------------------------------------------------------- the step on a periodic grid

def _run(A, sL, sR, r, stepper, steps, N=100):
    """max |q| after the steps over max |q| at the start: q_t + A q_x = 0, HLL, seeded random data."""
    q = np.random.default_rng(0).standard_normal((len(A), N))

    def rate(q):
        right, f = np.roll(q, -1, 1), A @ q
        flux = (sR * f - sL * np.roll(f, -1, 1) + sL * sR * (right - q)) / (sR - sL)
        return -r * (flux - np.roll(flux, 1, 1))
    start = abs(q).max()
    for _ in range(steps):
        if stepper == W.FORWARD_EULER:
            q = q + rate(q)
        else:
            a = q + rate(q)
            b = 3 / 4 * q + (a + rate(a)) / 4
            q = q / 3 + 2 / 3 * (b + rate(b))
    return abs(q).max() / start


def test_periodic_grid_trap_pair():
    """The pair (D, phi) at alpha = 1/4, beta = 0, fan [-1/4, 1/4], N = 100: forward Euler at dt/dx = 1.6 grows by about
    1.058 per step, at dt/dx = 1 it does not grow, and SSP-RK3 at 1.6 does not grow."""
    A = np.array([[0, 1], [.25, 0]])
    grow = [_run(A, -.25, .25, 1.6, W.FORWARD_EULER, n) for n in (200, 400)]
    factor = (grow[1] / grow[0]) ** (1 / 200)
    print(f"forward Euler, r = 1.6: x{grow[0]:.3g} after 200 steps, x{grow[1]:.3g} after 400, {factor:.4f} per step")
    assert abs(factor - 1.12 ** .5) < 2e-3
    for stepper, r in ((W.FORWARD_EULER, 1.), (W.SSP_RK3, 1.6)):
        end = _run(A, -.25, .25, r, stepper, 400)
        print(f"{stepper}, r = {r}: x{end:.3g} after 400 steps")
        assert end < 1
