"""The scaling limiter (physverify/limiter.py): the bench's pre-committed verdicts, every REFUTED datum re-evaluated
by plain substitution (own extrema, own theta), and VERIFIED claims against random polynomial data whose critical
points are rational (a test oracle only; the verdicts do not sample). Fast."""

import json
import random
from fractions import Fraction as F
from pathlib import Path

import pytest

from physverify import limiter as LIM, reconstruction

BENCH = Path(__file__).resolve().parent.parent / "benchmark" / "reconstruction" / "limiter"
SPECS = {p.stem: json.loads(p.read_text()) for p in sorted(BENCH.glob("*.json"))}
CASES = [(name, i) for name, s in SPECS.items() for i in range(len(s["claims"]))]
RESULTS = {(name, i): r for name, s in SPECS.items() for i, r in enumerate(LIM.check(s)["claims"])}
H = F(1, 2)


def ev(p, y):
    return sum((a * y ** n for n, a in enumerate(p)), F(0))


def avg(p):  # exact antiderivative over [-1/2, 1/2]
    return sum((a * (H ** (n + 1) - (-H) ** (n + 1)) / (n + 1) for n, a in enumerate(p)), F(0))


def parse_poly(text):
    return [F(t.split("*")[0]) for t in text.split(" + ")]


def crit(p):
    """Rational roots of p' in (-1/2, 1/2), by trying the candidates a quadratic or linear p' can have."""
    d = [n * a for n, a in enumerate(p)][1:]
    while d and d[-1] == 0:
        d.pop()
    if len(d) <= 1:
        return []
    if len(d) == 2:
        r = -d[0] / d[1]
        return [r] if -H < r < H else []
    c0, c1, c2 = d
    disc = c1 * c1 - 4 * c2 * c0
    if disc < 0:
        return []
    s = float(disc) ** 0.5
    roots = []
    for r in ((-float(c1) + s) / (2 * float(c2)), (-float(c1) - s) / (2 * float(c2))):
        q = F(r).limit_denominator(10 ** 6)
        assert ev(d, q) == 0 or not -H < r < H, "an irrational extremum in a witness"
        if ev(d, q) == 0 and -H < q < H:
            roots.append(q)
    return roots


def extrema(p, S):
    pts = [-H, H] + crit(p) if S == "cell" else [F(y) for y in S]
    vals = [ev(p, y) for y in pts]
    return max(vals), min(vals)


def limit(rec, p, m, M):
    c = avg(p) if rec.get("center", "avg") == "avg" else ev(p, F(rec["center"]))
    Mx, mx = extrema(p, rec["extrema_over"])
    terms = [F(1)] if "1" in rec["theta"] else []
    if "upper" in rec["theta"] and Mx != c:
        terms.append(abs(M - c) / abs(Mx - c))
    if "lower" in rec["theta"] and mx != c:
        terms.append(abs(m - c) / abs(mx - c))
    th = min(terms) if terms else F(1)
    return [th * a for a in p], c * (1 - th), th, c  # p~ = th p + c (1 - th)


@pytest.mark.parametrize("name,i", CASES)
def test_bench_verdicts_are_the_committed_ones(name, i):
    assert RESULTS[name, i]["verdict"] == SPECS[name]["claims"][i]["expect"], RESULTS[name, i]


def test_reconstruction_layer_dispatches_here():
    s = SPECS["zs-cell-k2"]
    assert reconstruction.check_claim(s["reconstruction"], s["claims"][3])["verdict"] == "VERIFIED"
    assert set(LIM.CLAIMS) <= set(reconstruction.CLAIMS)


@pytest.mark.parametrize("name,i", [c for c in CASES if RESULTS[c]["verdict"] == "REFUTED"])
def test_refuting_data_break_the_claim_by_substitution(name, i):
    rec, claim, w = SPECS[name]["reconstruction"], SPECS[name]["claims"][i], RESULTS[name, i]["witness"]
    p, m, M = parse_poly(w["p"]), F(w["m"]), F(w["M"])
    assert len(p) == rec["degree"] + 1 and m <= M
    lin, const, th, c = limit(rec, p, m, M)
    pt = [a + (const if n == 0 else 0) for n, a in enumerate(lin)]
    assert th == F(w["theta"])
    if claim.get("average_in_bounds", True):
        assert m <= c <= M
    if claim["claim"] == "limiter_keeps_average":
        assert avg(pt) != avg(p)
    elif claim["claim"] == "limiter_bounds":
        y = F(w["y"])
        assert (claim["on"] == "cell" and -H <= y <= H) or y in [F(v) for v in claim["on"]]
        assert not m <= ev(pt, y) <= M
    else:  # accuracy: no overshoot, yet p~ != p
        Mx, mx = extrema(p, "cell")
        assert m <= mx and Mx <= M
        assert pt != p


def _random_poly(rnd, k):
    """A polynomial of degree <= k with rational critical points (so its extrema are exact)."""
    r = lambda: F(rnd.randint(-12, 12), rnd.randint(1, 8))
    a, b = r(), r()
    if k == 1:
        return [b, a]
    r1, r2 = F(rnd.randint(-6, 6), 8), F(rnd.randint(-6, 6), 8)
    if k == 2:
        return [b + a * r1 * r1, -2 * a * r1, a]
    return [b, 3 * a * r1 * r2, -F(3, 2) * a * (r1 + r2), a]


@pytest.mark.parametrize("name,i", [c for c in CASES if RESULTS[c]["verdict"] == "VERIFIED"])
def test_verified_claims_hold_on_random_polynomials(name, i):
    rec, claim, res = SPECS[name]["reconstruction"], SPECS[name]["claims"][i], RESULTS[name, i]
    k = rec["degree"]
    rnd = random.Random(i + 17 * k)
    for _ in range(150):
        p = _random_poly(rnd, k)
        u = avg(p)
        m, M = sorted((u + F(rnd.randint(-8, 8), 4), u + F(rnd.randint(-8, 8), 4)))
        if not claim.get("average_in_bounds", True):
            m, M = sorted((F(rnd.randint(-40, 40), 4), F(rnd.randint(-40, 40), 4)))
        elif not m <= u <= M:
            continue
        lin, const, th, c = limit(rec, p, m, M)
        pt = [a + (const if n == 0 else 0) for n, a in enumerate(lin)]
        if claim["claim"] == "limiter_keeps_average":
            assert avg(pt) == avg(p)
        elif claim["claim"] == "limiter_bounds":
            pts = [-H, H] + crit(p) if claim["on"] == "cell" else [F(y) for y in claim["on"]]
            assert all(m <= ev(pt, y) <= M for y in pts)
        else:
            Mx, mx = extrema(p, "cell")
            d = max(F(0), Mx - M, m - mx)
            diff = [x - y for x, y in zip(pt, p)]  # (th - 1)(p - c): extrema at the ends or critical points of p
            sup = max(abs(ev(diff, y)) for y in [-H, H] + crit(p))
            assert sup <= F(res["C"]) * d


def test_accuracy_constants():
    # k = 1: q = y has max |q| / max q = 1, and the bound is exact
    assert LIM.accuracy_constant(1)["K"] == 1
    # k = 2, 3: the moment certificate gives the supremum, attained by the witnesses 1/9 - (y - 1/6)^2 (max 1/9 at
    # 1/6, min -1/3 at -1/2) and 1/24 - y^2/2 - y^3 (max 1/24 at -1/2 and 0, min -5/24 at 1/2)
    for k, K, nc in ((2, 3, 5), (3, 5, 7)):
        r = LIM.accuracy_constant(k)
        assert r["K"] == r["lower"] == K and r["method"].startswith("moment certificate")
        assert r["newton_cotes_K"] == nc
    assert LIM.abs_max_ratio(LIM.LOWER_WITNESS[2]) == 3 and LIM.abs_max_ratio(LIM.LOWER_WITNESS[3]) == 5
    # the certificate fails just above the supremum (w slightly larger than 1/(K + 1))
    assert LIM._moment_certificate(2, F(1, 4) + F(1, 1000)) is None
    assert LIM._moment_certificate(3, F(1, 6) + F(1, 1000)) is None
    assert LIM.accuracy_constant(2)["weights"] == [F(1, 6), F(2, 3), F(1, 6)]  # Simpson


def test_dominated():
    assert LIM.dominated("cell", [F(-1, 2), F(1, 2)], 1)
    assert not LIM.dominated("cell", [F(-1, 2), F(0), F(1, 2)], 2)
    assert LIM.dominated([F(0)], [F(-1, 2), F(1, 2)], 1)
    assert not LIM.dominated([F(1, 4)], [F(-1, 2), F(0), F(1, 2)], 2)


def test_bad_specs_are_unknown():
    rec = SPECS["zs-cell-k2"]["reconstruction"]
    for bad in ({**rec, "theta": ["2"]}, {**rec, "extrema_over": ["1"]}, {**rec, "degree": -1}):
        assert LIM.check_claim(bad, {"claim": "limiter_accuracy"})["verdict"] == "UNKNOWN"
    assert LIM.check_claim(rec, {"claim": "limiter_bounds"})["verdict"] == "UNKNOWN"  # no `on`


# ---- exact witnesses for holes found by the mutation run (benchmark/mutation/survivors_posthoc.json, post hoc).
# Each expected verdict is derived by hand in the docstring and the datum is re-evaluated with this file's own
# `limit` and `ev`, not copied from the checker's output.

def test_mutation_unknown_or_missing_theta_term_is_a_bad_spec():
    """theta is a non-empty list of terms from "1", "upper", "lower" (the spec format). A list with another term,
    or the empty list, names no limiter, so no claim about it has a verdict: UNKNOWN, bad spec. In particular
    ["upper", "lower", "typo"] must not be read as ["upper", "lower"], for which bounds on the cell are VERIFIED.
    Expected value: from the spec format, not from a run."""
    rec = {"degree": 2, "extrema_over": "cell"}
    for theta in (["upper", "lower", "typo"], []):
        r = LIM.check_claim({**rec, "theta": theta}, {"claim": "limiter_bounds", "on": "cell"})
        assert r["verdict"] == "UNKNOWN" and r["reason"].startswith("bad spec: theta"), theta
    assert LIM.check_claim({**rec, "theta": ["upper", "lower"]}, {"claim": "limiter_bounds", "on": "cell"})["verdict"] == "VERIFIED"


def test_mutation_degree_one_bounds_off_the_extrema_set_are_refuted():
    """Degree 1, extrema over {0}, both ratio terms, bounds claimed on the whole cell. Derived: p = y has average
    0 = p(0), so M_x = m_x = c = 0, both ratio terms have a zero denominator and are left out, theta = 1, p~ = p.
    With m = M = 0 (so c is in [m, M]) p~(1/2) = 1/2 > M: the claim is false, REFUTED; and {0} does not dominate
    the cell at degree 1. At degree 0, p is the constant c, p~ = c is in [m, M] everywhere: VERIFIED for any `on`."""
    rec = {"degree": 1, "theta": ["upper", "lower"], "extrema_over": ["0"]}
    scaled, shift, th, c = limit(rec, [F(0), F(1)], F(0), F(0))
    assert (th, c) == (1, 0) and ev(scaled, H) + shift == H > 0     # the datum breaks the claim at y = 1/2
    assert LIM.check_claim(rec, {"claim": "limiter_bounds", "on": "cell"})["verdict"] == "REFUTED"
    assert not LIM.dominated("cell", [F(0)], 1)
    assert LIM.check_claim({**rec, "degree": 0}, {"claim": "limiter_bounds", "on": ["1/4"]})["verdict"] == "VERIFIED"
    assert LIM.dominated([F(1, 4)], [F(0)], 0)


def test_mutation_bounds_at_minus_one_third_between_extrema_points_are_refuted():
    """Degree 2, extrema over {-1/2, -1/4, 0, 1/4, 1/2}, both ratio terms, bounds claimed at y = -1/3 (not in the
    set). Derived: p = -(y + 1/3)^2 = -1/9 - 2y/3 - y^2 has average -1/9 - 1/12 = -7/36 and the values
    -1/36, -1/144, -1/9, -49/144, -25/36 on the set, so M_x = -1/144, m_x = -25/36. With M = M_x and m = m_x both
    ratios are 1, theta = 1, p~ = p, and p~(-1/3) = 0 > M = -1/144: the claim is false, REFUTED."""
    S = ["-1/2", "-1/4", "0", "1/4", "1/2"]
    rec = {"degree": 2, "theta": ["upper", "lower"], "extrema_over": S}
    p, m, M = [F(-1, 9), F(-2, 3), F(-1)], F(-25, 36), F(-1, 144)
    assert avg(p) == F(-7, 36) and extrema(p, S) == (M, m)
    scaled, shift, th, c = limit(rec, p, m, M)
    assert th == 1 and m <= c <= M and ev(scaled, F(-1, 3)) + shift == 0 > M
    assert LIM.check_claim(rec, {"claim": "limiter_bounds", "on": ["-1/3"]})["verdict"] == "REFUTED"


def test_mutation_accuracy_with_two_extrema_points_and_no_term_one_is_refuted():
    """Degree 1, extrema over {1/4, 1/2}, theta = min(upper, lower) without the term 1. Derived: p = -y has
    c = average = 0, M_x = p(1/4) = -1/4, m_x = p(1/2) = -1/2. With m = -1, M = 1/2: m <= p <= M on the whole cell
    (p is in [-1/2, 1/2]), so the overshoot d is 0; upper = (1/2)/(1/4) = 2, lower = 1/(1/2) = 2, theta = 2 and
    p~ = -2y != p. No C has max |p~ - p| = 1/2 <= C * 0: the accuracy claim is false, REFUTED. (Here the average is
    2 p(1/4) - p(1/2), one weight negative: the branch of the refutation search that no other test reaches.)"""
    rec = {"degree": 1, "theta": ["upper", "lower"], "extrema_over": ["1/4", "1/2"]}
    p, m, M = [F(0), F(-1)], F(-1), H
    scaled, shift, th, c = limit(rec, p, m, M)
    assert (th, c) == (2, 0) and all(m <= ev(p, y) <= M for y in (-H, H))        # p is linear: the ends suffice
    assert abs(ev(scaled, H) + shift - ev(p, H)) == H
    r = LIM.check_claim(rec, {"claim": "limiter_accuracy"})
    assert r["verdict"] == "REFUTED" and r["witness"]["overshoot"] == "0" and F(r["witness"]["theta"]) != 1


# ---- exact witnesses for holes found in the second batch of the mutation run's survivors
# (benchmark/mutation/survivors_posthoc.json, post hoc)


def test_mutation_one_hypothesis_with_the_update_outside_its_span_is_refuted():
    """Exact witness for a hole of the mutation run (benchmark/mutation/survivors_posthoc.json, post hoc, second
    batch): cell_average_max_principle with a single hypothesis. Degree 1 on one cell, p(y) = c0 + c1 y; the
    hypothesis is the cell average a = c0 and the update is the edge value b = p(1/2) = c0 + c1/2. Derived by
    hand: p = 1/2 + 3y has a = 1/2 in [0, 1] and b = 1/2 + 3/2 = 2 > 1, so the claim is false for every lam:
    REFUTED. The datum the checker returns is re-evaluated here with the same two formulas (it need not be the
    one above), not compared with a stored output."""
    from fractions import Fraction as F
    from physverify import cellaverage
    rec = {"degree": 1, "values": {"a": [0, "avg"], "b": [0, "1/2"]}, "update": "b", "hypotheses": ["a"]}
    assert F(1, 2) + F(3) * F(1, 2) == 2
    r = cellaverage.check_claim(rec, {"claim": "cell_average_max_principle", "lam": ["0", "1"]})
    assert r["verdict"] == "REFUTED"
    c0, c1 = (F(term.split("*")[0]) for term in r["polynomials"]["0"].split(" + "))
    assert 0 <= c0 <= 1 and not 0 <= c0 + c1 / 2 <= 1 and F(r["update_value"]) == c0 + c1 / 2


def test_mutation_negative_or_non_integer_degree_is_a_bad_spec():
    """Exact witness for a hole of the mutation run (post hoc, second batch). The degree is a non-negative
    integer (the spec format); with -1, -2, 1.0 or 1.5 the spec names no polynomial space, so no claim about it
    has a verdict: UNKNOWN, bad spec, for every claim kind. In particular not VERIFIED for limiter_keeps_average
    and limiter_bounds on the cell, whose arguments never look at the degree. Expected value: from the spec
    format, not from a run."""
    from physverify import limiter
    rec = {"theta": ["1", "upper", "lower"], "extrema_over": "cell"}
    for degree in (-1, -2, 1.0, 1.5):
        for claim in ({"claim": "limiter_keeps_average"}, {"claim": "limiter_bounds", "on": "cell"}, {"claim": "limiter_accuracy"}):
            r = limiter.check_claim({**rec, "degree": degree}, claim)
            assert r == {"verdict": "UNKNOWN", "reason": "bad spec: degree must be a non-negative integer"}, (degree, claim)
    assert limiter.check_claim({**rec, "degree": 0}, {"claim": "limiter_keeps_average"})["verdict"] == "VERIFIED"


def test_mutation_command_without_an_argument_list_reads_the_files_of_the_command_line(tmp_path, monkeypatch, capsys):
    """Exact witness for a hole of the mutation run in the command-line entry point of physverify/limiter.py
    (post hoc, second batch; no test ran this `main` before). Called without an argument list, the command checks
    the files named after the program name on the command line, and not the program name itself. The claim's
    verdict is derived: with the centre at the average, avg(p~) = c + theta (avg p - c) = avg p, VERIFIED. So one
    file with that one claim and `expect` VERIFIED gives one row, no mismatch and exit code 0."""
    import json, sys
    from physverify import limiter
    spec = {"reconstruction": {"degree": 0, "theta": ["1", "upper", "lower"], "extrema_over": "cell"},
            "claims": [{"claim": "limiter_keeps_average", "expect": "VERIFIED"}]}
    (tmp_path / "one.json").write_text(json.dumps(spec))
    monkeypatch.setattr(sys, "argv", [str(tmp_path / "the-program-name-is-not-a-spec"), str(tmp_path / "one.json")])
    assert limiter.main() == 0
    out = capsys.readouterr().out.splitlines()
    assert len(out) == 5 and out[2].startswith("| one | limiter_keeps_average") and "| VERIFIED | VERIFIED |" in out[2]
    assert out[3:] == ["", "0 not as expected, 0 unsure expectations differ"]
