"""CLI run mode extends the data CFL check only on the selected scheme's H2 and H5."""
import json
from pathlib import Path

import pytest

from physverify import schemes, spec as S
from physverify.solvers import clawpack as K
from physverify.spec import convergence as V

ROOT = Path(__file__).resolve().parents[1]


def row(scheme, hid):
    found, = [r for r in scheme["hypotheses"] if r["id"] == hid]
    return found


@pytest.fixture
def scratch(tmp_path, capsys, monkeypatch):
    path = tmp_path / "burgers.json"
    path.write_bytes((ROOT / "specs/burgers.json").read_bytes())
    cache = tmp_path / "generated/burgers/convergence_report.json"
    cache.parent.mkdir(parents=True)
    report = json.loads((ROOT / "specs/generated/burgers/convergence_report.json").read_bytes())
    assert report["spec_sha256"] == S.sha256(path.read_bytes())
    source = (ROOT / "tests/fixtures/clawpack/setup_fixed_step.py").read_text()
    setup = tmp_path / "setup.py"

    def unexpected(*args, **kwargs):
        pytest.fail("H6 needs neither the full report nor H3")

    monkeypatch.setattr(S, "artifacts", unexpected)
    monkeypatch.setattr(schemes, "check", unexpected)
    monkeypatch.setattr(schemes.checks, "consistency", unexpected)

    def run(slug="godunov", dt="0.0025"):
        setup.write_text(source.replace("dt_initial = 0.005", f"dt_initial = {dt}")
                         .replace("claw.tfinal = 0.5", "claw.tfinal = 0.01\n    claw.num_output_times = 1"))
        cache.write_bytes(S.dump(report))
        code = V.main([str(path), "--scheme", slug, "--run", str(setup), "--json"])
        result, = json.loads(capsys.readouterr().out)["schemes"]
        assert result["slug"] == slug and result["run"]["exit"] == code
        return result

    return {s["slug"]: s for s in report["schemes"]}, setup, run


def unsupported(result, premise):
    h6 = row(result, "H6")
    assert h6["status"] == V.NOT_CERTIFIED and h6["assurance"] == V.NONE
    assert "at the data" in h6["reason"] and premise in h6["reason"]
    assert "argued_in" not in h6


def without_route(scheme):
    """The run's report without our bound for one jump, and that bound's record. Where our bound decided, the link's own
    summary, verdict and exit are put back from run["fixed_step"]."""
    run = dict(scheme["run"])
    route = run.pop("route")
    if run["decided_by"] == V.BY_OURS:
        assert route["verdict"] == "HOLDS" and run.pop("covered_to") == route["covered_to"] == route["bound_at"] and run.pop("reached_T") is True
        run.update(run.pop("fixed_step"), decided_by=V.BY_CITED)
    return dict(scheme, run=run), route


@pytest.mark.parametrize("slug,premise", [("broken-roe-no-entropy-fix", "H5"), ("broken-nonconservative", "H2")])
def test_borrowed_citation_and_positive_premise(scratch, slug, premise):
    cache, _, run = scratch
    honest = run(slug)
    assert row(honest, premise)["status"] == V.REFUTED
    unsupported(honest, premise)
    row(cache[slug], "H6")["argued_in"] = row(cache["godunov-max-form"], "H6")["argued_in"]
    assert run(slug) == honest
    row(cache[slug], premise).update(row(cache["godunov"], premise))
    forged = run(slug)
    unsupported(forged, premise)
    assert "REFUTED" in row(forged, "H6")["reason"]
    (forged_rest, route), (honest_rest, honest_route) = without_route(forged), without_route(honest)
    assert forged_rest["run"] == honest_rest["run"]
    assert route["verdict"] == honest_route["verdict"] == "REFUSED"
    assert any(f"reported {premise} status disagrees" in w for w in route["reasons"])
    if premise == "H2":
        assert row(forged, "H7v") == row(honest, "H7v")
    else:
        assert row(forged, "H7v")["status"] == V.NOT_CERTIFIED
        assert "disagrees" in row(forged, "H7v")["reason"]


@pytest.mark.parametrize("hid", ["H2", "H5"])
@pytest.mark.parametrize("damage", ["missing", "duplicate", "status", "level"])
def test_unique_matching_premises(scratch, hid, damage):
    cache, _, run = scratch
    s = cache["godunov"]
    target = row(s, hid)
    if damage == "missing":
        s["hypotheses"].remove(target)
    elif damage == "duplicate":
        s["hypotheses"].append(target)
    elif damage == "status":
        del target["status"]
    else:
        target["level"] = "run"
    result = run()
    unsupported(result, hid)
    assert result["run"]["exit"] == 0
    assert row(result, "H7v")["status"] == (V.CERTIFIED if hid == "H2" else V.NOT_CERTIFIED)


def test_raw_conservation_must_survive_domain_guards(scratch, monkeypatch):
    _, _, run = scratch
    nonempty = schemes._nonempty

    def guarded(spec, rows):
        return [dict(r, status=schemes.checks.UNKNOWN) if r["check"] == "conservation" else r
                for r in nonempty(spec, rows)]

    monkeypatch.setattr(schemes, "_nonempty", guarded)
    result = run()
    unsupported(result, "H2")
    assert "UNKNOWN" in row(result, "H6")["reason"]
    assert row(result, "H7v")["status"] == V.CERTIFIED


@pytest.mark.parametrize("value", ["wrong <= 1", "lam > 0 and states with lam*|f'(u)| <= 1.00000000000000001"])
def test_h5_condition_and_exact_bound(scratch, value):
    cache, _, run = scratch
    row(cache["godunov"], "H5")["cfl_range"] = value
    unsupported(run(), "H5")


@pytest.mark.parametrize("damage", ["level", "duplicate", "missing"])
def test_only_current_h6_can_appear(scratch, damage):
    cache, _, run = scratch
    slug = "broken-nonconservative"
    s = cache[slug]
    old = row(s, "H6")
    claim = old["hypothesis"]
    old.update(level="spec", hypothesis="stale", status=V.ARGUED, argued_in="stale")
    if damage == "duplicate":
        s["hypotheses"].append(dict(old, level="run"))
    elif damage == "missing":
        s["hypotheses"].remove(old)
    result = run(slug)
    unsupported(result, "H2")
    h6 = row(result, "H6")
    assert h6["level"] == "run" and h6["hypothesis"] == claim


@pytest.mark.parametrize("slug", ["godunov", "rusanov"])
def test_supported_induction_needs_neither_cached_citation_nor_h3(scratch, slug):
    cache, _, run = scratch
    s = cache[slug]
    row(s, "H3")["status"] = V.REFUTED
    row(s, "H6").pop("argued_in", None)
    h6 = row(run(slug, dt="0.001"), "H6")
    if slug == "godunov":
        assert h6["status"] == V.CERTIFIED and h6["assurance"] == V.LINK and "argued_in" not in h6
        assert V.THEOREM_RECORD in h6["reason"]
    else:
        assert h6["status"] == V.ARGUED and h6["argued_in"] == V.RUN_ARGUED["H6"]


def test_without_the_lean_record_the_induction_is_argued(scratch, monkeypatch):
    _, _, run = scratch
    monkeypatch.setattr(V, "spec_theorem", lambda sha: None)
    h6 = row(run(), "H6")
    assert h6["status"] == V.ARGUED and h6["argued_in"] == V.RUN_ARGUED["H6"]


@pytest.mark.parametrize("slug", ["rusanov", "broken-nonconservative"])
def test_refutation_at_data_takes_precedence(scratch, slug):
    cache, _, run = scratch
    row(cache[slug], "H6").update(level="spec", status=V.ARGUED, argued_in="stale")
    h6 = row(run(slug, dt="0.005"), "H6")
    assert h6["status"] == V.REFUTED and h6["assurance"] == V.LINK
    assert "argued_in" not in h6
    assert any(l["line"] == "cfl_bound" and l["verdict"] == "REFUTED" for l in h6["link_lines"])


def test_honest_runs_match_report_and_link_for_all_schemes(scratch):
    cache, setup, run = scratch
    data = (ROOT / "specs/burgers.json").read_bytes()
    spec, theorem = S.loads(data), V.spec_theorem(S.sha256(data))
    assert len(cache) == 10
    for slug, scheme in cache.items():
        actual = run(slug)
        res = K.link(setup, V.required_for(spec, slug, S.numerics_config(spec)))
        direct = V.run_rows(scheme, res, K.HYPOTHESIS, theorem=theorem)
        expected = V.with_per_step(direct, res["config"], spec["system"]["pde"]["flux"])
        rest, route = without_route(actual)
        assert rest == expected, slug
        # Our bound for one jump is about Godunov's flux for Burgers. The link finds that flux only for the godunov row;
        # for the other nine, godunov-max-form included, it does not show that the run's flux is the row's.
        holds = slug == "godunov"
        assert route["verdict"] == ("HOLDS" if holds else "REFUSED") and bool(route["reasons"]) != holds, slug
        assert actual["run"]["decided_by"] == (V.BY_OURS if holds else V.BY_CITED), slug
        assert ("the flux is not shown to be Godunov's for Burgers" in route["reasons"]) != holds, slug
        h6 = row(actual, "H6")
        if slug == "godunov":
            assert h6["status"] == V.CERTIFIED and "argued_in" not in h6
        elif "argued_in" in row(scheme, "H6"):
            assert h6["status"] == V.ARGUED and h6["argued_in"] == V.RUN_ARGUED["H6"], slug
        else:
            assert h6["status"] == V.NOT_CERTIFIED and "argued_in" not in h6, slug
