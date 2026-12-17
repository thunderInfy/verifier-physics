"""The convergence report generated from specs/burgers.json (physverify.spec.convergence): the committed
convergence_report.{json,md} are what the generator writes, byte for byte; every scheme has exactly H1-H11; each
broken scheme fails the hypothesis it was built to break, and no good scheme fails a flux-level one; no row says
"proved" unless its assurance is a Lean theorem; the Lean theorems it names are in the measured store, accepted; the
TESTED pointers are about the study's own fluxes; run mode passes the solver link's per-field verdicts on unchanged."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from physverify import schemes
from physverify import spec as S
from physverify.solvers import clawpack as K
from physverify.spec import convergence as V

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "specs" / "burgers.json"
OUT = ROOT / "specs" / "generated" / "burgers"
FIX = ROOT / "tests" / "fixtures" / "clawpack"
STUDY = ROOT / "research" / "milestone" / "scalar-riemann-l1" / "specs"
FLUX = ("H2", "H3", "H4", "H5")
# the hypothesis each broken row was built to break (the brief of the milestone; CONVERGENCE_SCOPE.md section 3)
BROKEN = {"broken-nonconservative": {"H2"}, "broken-scaled-flux": {"H3"},
          "broken-rusanov-wide-cfl": {"H5", "H6"}, "broken-roe-no-entropy-fix": {"H5"}}


@pytest.fixture(scope="module")
def spec_bytes() -> bytes:
    return SPEC.read_bytes()


@pytest.fixture(scope="module")
def committed() -> dict:
    return json.loads((OUT / "convergence_report.json").read_text())


def by_id(scheme: dict) -> dict:
    return {r["id"]: r for r in scheme["hypotheses"]}


def test_the_committed_report_is_what_the_generator_writes(spec_bytes):
    """Byte for byte, both files (runs the checker on every row once: about a minute)."""
    made = dict(S.artifacts(spec_bytes))
    for name in ("convergence_report.json", "convergence_report.md"):
        assert (OUT / name).read_bytes() == made[name](), f"{name}: regenerate with python -m physverify.spec"


def test_the_report_is_about_these_spec_bytes(spec_bytes, committed):
    assert committed["spec_sha256"] == S.sha256(spec_bytes)
    assert [s["slug"] for s in committed["schemes"]] == S.slugs(S.loads(spec_bytes))


def test_every_scheme_has_exactly_h1_to_h11(committed):
    for s in committed["schemes"]:
        assert [r["id"] for r in s["hypotheses"]] == [f"H{i}" for i in range(1, 12)], s["slug"]
        assert [r["level"] for r in s["hypotheses"]] == ["spec"] * 5 + ["run"] * 6, s["slug"]
        assert all(r["status"] == V.PER_RUN for r in s["hypotheses"][5:]), s["slug"]


def test_each_broken_scheme_fails_its_named_hypothesis(committed):
    got = {s["slug"]: s for s in committed["schemes"]}
    assert set(BROKEN) == {s for s in got if s.startswith("broken-")}
    for slug, named in BROKEN.items():
        rows = by_id(got[slug])
        failing = {h for h in named if rows[h]["status"] == V.NOT_CERTIFIED and "fails" in rows[h].get("short", "")}
        assert failing, f"{slug}: none of {sorted(named)} fails ({[(h, rows[h]['status']) for h in sorted(named)]})"
        assert got[slug]["verdict"].startswith("theorem not shown to apply: ")
        assert "does not by itself imply non-convergence" in got[slug]["verdict"]


def test_no_good_scheme_fails_a_flux_level_hypothesis(committed):
    for s in committed["schemes"]:
        if s["slug"].startswith("broken-"):
            continue
        for h in FLUX:
            r = by_id(s)[h]
            assert "fails" not in r.get("short", ""), (s["slug"], h, r["reason"])
            assert not r["reason"].startswith(("checks.conservation REFUTED", "checks.consistency REFUTED",
                                               "checks.monotonicity REFUTED")), (s["slug"], h)


def test_the_good_schemes_with_a_claimed_cfl_hold_at_flux_level(committed):
    held = {s["slug"]: s["monotone_cfl"] for s in committed["schemes"] if s["verdict"].startswith("flux-level")}
    assert set(held) == {"engquist-osher", "lax-friedrichs", "godunov", "godunov-max-form", "rusanov"}
    for s in committed["schemes"]:
        if s["slug"] in held:
            assert [by_id(s)[h]["status"] for h in FLUX] == [V.CERTIFIED, V.CERTIFIED, V.ARGUED, V.CERTIFIED]


def test_proved_only_next_to_a_lean_theorem(committed, spec_bytes):
    word = re.compile(r"\bprov(ed|en|es)\b", re.I)
    for s in committed["schemes"]:
        for r in s["hypotheses"]:
            for k in ("reason", "status", "note", "argued_in", "hypothesis"):
                assert not word.search(r.get(k, "")), (s["slug"], r["id"], k, r.get(k))
            if word.search(r["assurance"]):
                assert r["assurance"].startswith(V.LEAN), (s["slug"], r["id"])
        for k in ("verdict", "tested"):
            assert not word.search(s[k]), (s["slug"], k)
    md = (OUT / "convergence_report.md").read_text()
    assert not re.search(r"\bproved\b", md, re.I)


def test_a_named_lean_theorem_is_kernel_accepted_in_the_measured_store(committed):
    store = json.loads(V.store_path().read_text())
    accepted = {n for spec in store["specs"].values() for n, sha in spec["theorems"]
                if store["theorems"].get(sha, {}).get("status") == "accepted"}
    statements = (OUT / "lean_statements.md").read_text()
    named = 0
    for s in committed["schemes"]:
        for r in s["hypotheses"]:
            if r["assurance"].startswith(V.LEAN):
                ours, theirs = r["assurance"].split()[2], r["assurance"].split()[-1]
                assert f"\n### {ours}\n" in statements, (s["slug"], r["id"], ours)
                assert theirs in accepted, (s["slug"], r["id"], theirs)
                assert ours.split("_", 1)[1] == theirs.split("_", 1)[1], (ours, theirs)
                named += 1
            else:
                assert r["assurance"] in (V.EXACT, V.BY_ARGUMENT, V.AN_INPUT, V.NONE), (s["slug"], r["id"])
    assert named > 0


def test_the_store_is_the_one_the_paper_reads():
    line = re.search(r"^MAIN_STORE\s*=.*$", (ROOT / V.PAPER_NUMBERS).read_text(), re.M).group(0)
    assert V.store_path().name in line and V.store_path().is_file()


def test_no_observed_order_sits_next_to_the_theorem(committed):
    md = (OUT / "convergence_report.md").read_text()
    assert not re.search(r"order\s*[≈=~]\s*0?\.\d", md)
    for s in committed["schemes"]:
        assert "none of them is the cited theorem" in s["tested"] or s["tested"].startswith(("none:", V.RESULTS))


def test_the_tested_pointers_are_about_the_study_fluxes(committed):
    """The study ran these fluxes (its specs' pde and flux equal the rows the report attaches it to), and godunov is
    the max form through a licence the checker VERIFIED."""
    spec = S.loads(SPEC.read_bytes())
    rows = dict(zip(S.slugs(spec), S.scheme_rows(spec)))
    study = [json.loads(p.read_text()) for p in sorted(STUDY.glob("*.json"))]
    assert len(study) == 2
    fluxes = [(d["pde"], d["scheme"]["numerical_flux"]) for d in study]
    for slug in ("godunov-max-form", "broken-roe-no-entropy-fix"):
        assert (rows[slug]["pde"], rows[slug]["scheme"]["numerical_flux"]) in fluxes, slug
    godunov = [s for s in spec["schemes"] if s["slug"] == "godunov"][0]
    assert "flux-equality-godunov-max-form-square-form" in godunov["licensed_by"]["identities"]
    ident = [r for r in spec.get("identities", []) if r.get("slug") == "flux-equality-godunov-max-form-square-form"]
    assert ident, "the licence names an identity the spec does not hold"
    tested = {s["slug"] for s in committed["schemes"] if not s["tested"].startswith("none:")}
    assert tested == set(V.TESTED)


@pytest.mark.parametrize("fixture", ["setup_fixed_step.py", "setup_corrected.py", "setup_computed.py"])
def test_run_mode_gives_the_links_own_verdicts(committed, fixture):
    spec = S.loads(SPEC.read_bytes())
    required = V.required_for(spec, "godunov", S.numerics_config(spec))
    res = K.link(FIX / fixture, required)
    scheme = [s for s in committed["schemes"] if s["slug"] == "godunov"][0]
    out = V.run_rows(scheme, res, K.HYPOTHESIS)
    assert out["run"]["summary"] == res["summary"]["text"] and out["run"]["exit"] == res["exit"]
    given = sorted((ln.get("check", ln.get("field")), ln["verdict"]) for ln in res["flux"] + res["verdicts"])
    shown = sorted([(ln["line"], ln["verdict"]) for r in out["hypotheses"] for ln in r["link_lines"]]
                   + [(ln["line"], ln["verdict"]) for ln in out["run"]["information"] + out["run"]["other"]])
    assert shown == given
    for r in out["hypotheses"]:
        if r["level"] != "run":
            continue
        h = r["id"]
        broken = h in res["summary"]["not met"] or h in res["summary"]["not decided"]
        assert (r["status"] == V.NOT_CERTIFIED) == broken, (fixture, h, r["status"])
        if r["status"] == V.CERTIFIED:
            assert all(ln["verdict"] in ("PASS", "CERTIFIED") for ln in r["link_lines"]) and r["link_lines"]


def test_run_mode_on_the_fixed_step_fixture_is_covered_and_says_what_is_argued(committed):
    spec = S.loads(SPEC.read_bytes())
    required = V.required_for(spec, "godunov", S.numerics_config(spec))
    assert required["required"]["cfl_bound"] == "1" and required["required"]["dt_variable"] is False
    res = K.link(FIX / "setup_fixed_step.py", required)
    out = V.run_rows([s for s in committed["schemes"] if s["slug"] == "godunov"][0], res, K.HYPOTHESIS)
    got = {r["id"]: r["status"] for r in out["hypotheses"] if r["level"] == "run"}
    assert got == {"H6": V.ARGUED, "H7": V.CERTIFIED, "H8": V.CERTIFIED, "H9": V.CERTIFIED, "H10": V.ARGUED,
                   "H11": V.CERTIFIED}
    assert res["exit"] == 0 and res["summary"]["verdict"] == "COVERED"


def test_the_flux_rows_say_which_check_decided_them():
    """A row the checker's report leaves out (monotonicity with no claimed CFL bound) is called directly, and says
    so; the others come from schemes.check's own report."""
    spec = S.loads(SPEC.read_bytes())
    row = dict(zip(S.slugs(spec), S.scheme_rows(spec)))["broken-nonconservative"]
    given = {"check": "conservation", "status": "REFUTED", "detail": "from the report"}
    res = V._flux_results(row, {"checks": [given]})
    assert res["conservation"]["detail"] == "from the report"
    assert res["monotonicity"]["from"].startswith("called directly")
    assert "from" not in res["conservation"]
