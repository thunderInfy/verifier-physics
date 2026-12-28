"""Run-mode H7v requires the selected scheme's verified monotonicity bound even on a cache hit."""
import json
from fractions import Fraction
from pathlib import Path

import pytest

from physverify import schemes, spec as S
from physverify.solvers import clawpack as K
from physverify.spec import convergence as V

ROOT = Path(__file__).resolve().parents[1]


def scheme(data, slug="godunov"):
    return next(s for s in data["schemes"] if s["slug"] == slug)


def row(s, hid="H5"):
    result, = [h for h in s["hypotheses"] if h["id"] == hid]
    return result


@pytest.fixture
def scratch(tmp_path, capsys, monkeypatch):
    path = tmp_path / "burgers.json"
    data = (ROOT / "specs/burgers.json").read_bytes()
    spec = S.loads(data)
    cache = tmp_path / "generated/burgers/convergence_report.json"
    cache.parent.mkdir(parents=True)
    report = json.loads((ROOT / "specs/generated/burgers/convergence_report.json").read_bytes())
    source = (ROOT / "tests/fixtures/clawpack/setup_fixed_step.py").read_text().split("def setup():")[1]
    setup = tmp_path / "setup.py"
    setup.write_text("def setup():" + source.replace("dt_initial = 0.005", "dt_initial = 0.01")
                     .replace("claw.tfinal = 0.5", "claw.tfinal = 0.01\n    claw.num_output_times = 1"))

    def unexpected(*args, **kwargs):
        pytest.fail("a cache hit needs only the selected scheme's H2 and H5")

    monkeypatch.setattr(S, "artifacts", unexpected)
    monkeypatch.setattr(schemes, "check", unexpected)
    monkeypatch.setattr(schemes.checks, "consistency", unexpected)

    def run(slug="godunov"):
        path.write_bytes(data if spec == S.loads(data) else S.dump(spec))
        report["spec_sha256"] = S.sha256(path.read_bytes())
        cache.write_bytes(S.dump(report))
        code = V.main([str(path), "--scheme", slug, "--run", str(setup), "--json"])
        result, = json.loads(capsys.readouterr().out)["schemes"]
        assert result["slug"] == slug and result["run"]["exit"] == code
        return code, result

    return spec, report, setup, run


def without_route(run):
    """A run's result without our bound for one jump, and that bound's record. Where our bound decided, the link's own
    summary, verdict and exit are put back from run["fixed_step"]."""
    run = dict(run)
    route = run.pop("route")
    if run["decided_by"] == V.BY_OURS:
        assert route["verdict"] == "HOLDS" and run.pop("covered_to") == route["covered_to"] == route["bound_at"] and run.pop("reached_T") is True
        run.update(run.pop("fixed_step"), decided_by=V.BY_CITED)
    return run, route


def undecided(result):
    h7v = row(result, "H7v")
    assert h7v["status"] == V.NOT_CERTIFIED and h7v["assurance"] == V.NONE
    assert "H5" in h7v["reason"] and "step_log" not in h7v
    return h7v["reason"]


def test_only_changing_cached_bound_cannot_turn_equality_into_a_pass(scratch):
    spec, report, setup, run = scratch
    code, honest = run()
    h7v = row(honest, "H7v")
    assert code == 0 and h7v["status"] == V.REFUTED and h7v["witness"]["c"] == "1"
    assert h7v["witness"]["fails"] == "c_n >= c_mono = 1"
    h5 = row(scheme(report))
    h5["cfl_range"] = h5["cfl_range"].replace("<= 1", "<= 2")
    assert V.per_step_row(scheme(report), K.read_setup(setup), spec["system"]["pde"]["flux"])["status"] == V.CERTIFIED
    code, changed = run()
    (rest, route), (honest_rest, honest_route) = without_route(changed["run"]), without_route(honest["run"])
    assert code == 0 and rest == honest_rest
    assert honest_route["verdict"] == "HOLDS" and route["verdict"] == "REFUSED"        # it needs the checked H5 bound
    assert honest["run"]["decided_by"] == V.BY_OURS and changed["run"]["decided_by"] == V.BY_CITED
    assert any("H5" in w and "bound" in w for w in route["reasons"])
    assert "bound" in undecided(changed)
    assert row(honest, "H6")["status"] == V.CERTIFIED
    assert row(changed, "H6")["status"] == V.NOT_CERTIFIED and "bound" in row(changed, "H6")["reason"]
    statuses = lambda s: [(r["id"], r["status"]) for r in s["hypotheses"] if r["id"] not in ("H6", "H7v")]
    assert statuses(changed) == statuses(honest)


@pytest.mark.parametrize("value", [None, 1, True, {}, ["1"], "", "c <= 0", "c <= 1/0", "c <= 1.0/2",
                                   "c <= -1", "wrong <= 1", "c <= 1e301", "c <= 1/3", "c <= 1.00000000000000001"])
def test_bad_or_different_bound(scratch, value):
    _, report, _, run = scratch
    h5 = row(scheme(report))
    if isinstance(value, str):
        value = value.replace("c <=", h5["cfl_range"].partition("<=")[0] + "<=")
    h5["cfl_range"] = value
    code, result = run()
    assert code == 0
    undecided(result)


@pytest.mark.parametrize("change", ["status", "no status", "no bound", "missing", "duplicate", "duplicate scheme"])
def test_h5_must_be_unique_and_certified(scratch, change):
    _, report, _, run = scratch
    s = scheme(report)
    h5 = row(s)
    if change == "status":
        h5["status"] = V.REFUTED
    elif change == "no status":
        del h5["status"]
    elif change == "no bound":
        del h5["cfl_range"]
    elif change == "missing":
        s["hypotheses"].remove(h5)
    elif change == "duplicate":
        s["hypotheses"].append(h5)
    else:
        report["schemes"].append(s)
    code, result = run()
    assert code == 0
    undecided(result)


def test_matching_decimal_claim_and_equivalent_fraction(scratch):
    spec, report, _, run = scratch
    slug = "engquist-osher"
    scheme(spec, slug)["claims"]["monotone_cfl"] = 0.3
    _, stale = run(slug)
    undecided(stale)
    s = scheme(report, slug)
    s["monotone_cfl"] = 0.3
    row(s)["cfl_range"] = row(s)["cfl_range"].replace("<= 1", "<= 3/10")
    _, matched = run(slug)
    assert row(matched, "H7v")["per_step"]["eps"] == "-7/10"


def test_invalid_named_claim_refuses_h5(scratch):
    spec, _, _, run = scratch
    scheme(spec)["named_claims"].append("unknown")
    code, result = run()
    assert code == 0 and "unknown named claims" in undecided(result)


def test_run_replaces_any_cached_h7v(scratch):
    _, report, _, run = scratch
    scheme(report)["hypotheses"].append({"id": "H7v", "status": V.CERTIFIED})
    _, result = run()
    assert row(result, "H7v")["status"] == V.REFUTED


@pytest.mark.parametrize("slug", ["broken-roe-no-entropy-fix", "broken-nonconservative", "roe-harten-fix"])
def test_cannot_borrow_godunov_h5(scratch, slug):
    _, report, _, run = scratch
    code, honest = run(slug)
    row(scheme(report, slug)).update(row(scheme(report)))
    again, changed = run(slug)
    (rest, route), (honest_rest, honest_route) = without_route(changed["run"]), without_route(honest["run"])
    assert again == code and rest == honest_rest
    assert route["verdict"] == honest_route["verdict"] == "REFUSED"
    why = undecided(changed)
    assert any("H5" in w and w in why for w in route["reasons"])


@pytest.mark.parametrize("expr,why", [("1/uR", "MALFORMED"), ("1/(uR^2+1)", "UNKNOWN"),
                                      ("1/(uR-uR)", "undefined"), ("1e301", "bounds")])
def test_raw_verification_is_insufficient(scratch, expr, why):
    spec, _, _, run = scratch
    scheme(spec)["claims"]["entropy_stability"] = {"eta": expr, "q": "1"}
    selected = S.scheme_rows(spec)[S.slugs(spec).index("godunov")]
    assert schemes.checks.monotonicity(selected)["status"] == schemes.checks.VERIFIED
    code, result = run()
    assert code == 0 and why in undecided(result)


def test_honest_cache_matches_direct_comparison_for_every_scheme(scratch, monkeypatch):
    spec, report, setup, run = scratch
    check = schemes.checks.monotonicity
    calls = []

    def monotonicity(r):
        answer = check(r)
        calls.append((r, answer["status"]))
        return answer

    monkeypatch.setattr(schemes.checks, "monotonicity", monotonicity)
    config = K.read_setup(setup)
    report["schemes"].reverse()
    for slug, r in zip(S.slugs(spec), S.scheme_rows(spec), strict=True):
        _, result = run(slug)
        assert calls[-1][0] == schemes.exact_numbers(r)
        h7v = row(result, "H7v")
        assert h7v == V.per_step_row(scheme(report, slug), config, spec["system"]["pde"]["flux"]), slug
        if slug in ("rusanov", "broken-nonconservative"):
            assert Fraction(h7v["per_step"]["eps"]) == Fraction(1, 3) - 1
    statuses = [status for _, status in calls]
    assert len(statuses) == 10 and statuses.count("VERIFIED") == 6
    assert statuses.count("REFUTED") == statuses.count("NOT_APPLICABLE") == 2


def test_unknown_scheme_even_if_listed_in_cache(scratch):
    _, report, _, run = scratch
    scheme(report)["slug"] = "unknown"
    with pytest.raises(SystemExit) as exc:
        run("unknown")
    assert exc.value.code == 2
