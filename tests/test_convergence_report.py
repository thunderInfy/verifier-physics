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
        failing = {h for h in named if rows[h]["status"] == V.REFUTED and "fails" in rows[h].get("short", "")}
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
        if s["slug"] in held:  # H4 is argued, except for the one row with a Lean theorem (test_godunov_theorem.py)
            h4 = V.CERTIFIED if s["slug"] == "godunov" else V.ARGUED
            assert [by_id(s)[h]["status"] for h in FLUX] == [V.CERTIFIED, V.CERTIFIED, h4, V.CERTIFIED], s["slug"]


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
    record = V.spec_theorem(committed["spec_sha256"])
    named, recorded = 0, []
    for s in committed["schemes"]:
        for r in s["hypotheses"]:
            lt = r.get("lean")
            if r["assurance"].startswith(V.LEAN):
                assert lt and lt["cited_in"] == "assurance", (s["slug"], r["id"])
            else:
                assert r["assurance"] in (V.EXACT, V.BY_ARGUMENT, V.AN_INPUT, V.NONE), (s["slug"], r["id"])
            if not lt:
                continue
            if "record" in lt:  # outside the measured store: it rests on a recorded run about these spec bytes
                assert record and record["exit"] == 0 and lt["record"] == V.THEOREM_RECORD
                assert s["slug"] == record["scheme"] and lt["theorem"] == record["theorem"] in record["axioms"]
                assert f"{V.LEAN} {lt['theorem'].rpartition('.')[2]} " in r["assurance"], (s["slug"], r["id"])
                recorded.append((s["slug"], r["id"]))
                continue
            ours, theirs = lt["theorem"], lt["store_theorem"]
            assert f"\n### {ours}\n" in statements, (s["slug"], r["id"], ours)
            assert theirs in accepted, (s["slug"], r["id"], theirs)
            assert ours.split("_", 1)[1] == theirs.split("_", 1)[1], (ours, theirs)
            assert ours in r[lt["cited_in"]], (s["slug"], r["id"])
            named += 1
    assert named > 0
    assert recorded == [("godunov", h) for h in FLUX]


def _cited(committed) -> list:
    """The rows that cite a theorem of lean_statements.md (the godunov rows cite one of GodunovSpec.lean.in)."""
    return [(s["slug"], r) for s in committed["schemes"] for r in s["hypotheses"]
            if r.get("lean") and "record" not in r["lean"]]


def _statement(md: str, name: str) -> str:
    """The section of lean_statements.md under `### name`, up to the next heading."""
    return md.split(f"\n### {name}\n", 1)[1].split("\n#", 1)[0]


def test_every_negation_theorem_is_labelled_as_one(committed):
    """A cited theorem whose statement is a negation (read from the statement, as lean_statements.md renders it, not
    from its name) says so right after its name, wherever the row cites it; one that is not a negation never does."""
    statements = (OUT / "lean_statements.md").read_text()
    seen = set()
    for slug, r in _cited(committed):
        lt = r["lean"]
        negated = "it is not the case that:" in _statement(statements, lt["theorem"])
        assert lt["negation"] == negated, (slug, r["id"], lt["theorem"])
        text = r[lt["cited_in"]]
        labelled = f"{lt['theorem']} (states the negation of " in text
        assert labelled == negated, (slug, r["id"], text)
        if negated:
            seen.add(lt["theorem"])
    assert seen == {"s6_conservation_0", "s7_monotonicity_ref", "s8_monotonicity_ref", "s9_consistency_0"}


def test_a_refuted_check_is_never_certified_or_not_certified(committed):
    """REFUTED (the check refuted the hypothesis) is its own status: a flux-level row whose check is REFUTED is
    REFUTED, and only such rows are."""
    check = {"H2": "conservation", "H3": "consistency", "H5": "monotonicity"}
    n = 0
    for s in committed["schemes"]:
        for h, name in check.items():
            r = by_id(s)[h]
            refuted = r["reason"].startswith(f"checks.{name} REFUTED")
            assert (r["status"] == V.REFUTED) == refuted, (s["slug"], h, r["status"], r["reason"])
            n += refuted
        assert all(r["status"] != V.REFUTED for r in s["hypotheses"] if r["id"] not in check), s["slug"]
    assert n >= 4


def test_negation_reads_the_whole_statement():
    assert V.negation("¬ (∀ x, p x)")
    assert not V.negation("¬ (a) ∧ (b)")
    assert not V.negation("0 ≤ x")
    assert not V.negation("(¬ (a))")


NO_H5 = {"roe-harten-fix", "broken-nonconservative", "broken-scaled-flux", "broken-rusanov-wide-cfl",
         "broken-roe-no-entropy-fix"}


def test_the_gaps_say_when_the_argued_steps_have_no_support(committed):
    """Where H5 is not certified or fails (or, for broken-nonconservative, H2 fails), the H4 and H6 gaps say the
    argued step has no support, and why; where the maximum principle's hypotheses (MAX_PRINCIPLE: H2 and H5) hold,
    the H6 gap does not."""
    for s in committed["schemes"]:
        gap = {g.split(":", 1)[0]: g for g in s["gaps"]}
        st = {h: by_id(s)[h]["status"] for h in V.MAX_PRINCIPLE}
        if s["slug"] in NO_H5:
            assert st["H5"] != V.CERTIFIED or s["slug"] == "broken-nonconservative", s["slug"]
            assert set(st.values()) != {V.CERTIFIED}, s["slug"]
            for h in ("H4", "H6"):
                assert "has no support" in gap[h], (s["slug"], h, gap[h])
            for h in V.MAX_PRINCIPLE:
                if st[h] != V.CERTIFIED:
                    want = f"{h} fails (REFUTED)" if st[h] == V.REFUTED else f"{h} is not certified"
                    assert want in gap["H6"], (s["slug"], gap["H6"])
            assert not by_id(s)["H6"].get("argued_in"), s["slug"]
        else:
            assert set(st.values()) == {V.CERTIFIED}, s["slug"]
            assert not any("has no support" in g for g in s["gaps"]), s["slug"]
            assert bool(by_id(s)["H6"].get("argued_in")) == (s["slug"] != "godunov"), s["slug"]
            assert ("H6" in gap) == (s["slug"] != "godunov"), s["slug"]


def test_the_nonconservative_h6_reason_names_h2_only(committed):
    """H6's extension needs H2 and H5, not H3: for broken-nonconservative (H2 REFUTED, H3 not certified, H5
    certified) the H6 row and gap say it has no support because H2 fails, and do not blame H3."""
    s = [s for s in committed["schemes"] if s["slug"] == "broken-nonconservative"][0]
    assert by_id(s)["H2"]["status"] == V.REFUTED and by_id(s)["H3"]["status"] != V.CERTIFIED
    for text in (by_id(s)["H6"]["reason"], [g for g in s["gaps"] if g.startswith("H6:")][0]):
        assert "H2 fails (REFUTED), so" in text and "has no support" in text, text
        assert "H3" not in text, text


def test_max_principle_drops_h3_and_convergence_keeps_it(committed):
    """The maximum principle of H6 needs H2 (conservation form keeps a flat state for any flux) and H5 (the bounds);
    the convergence theorem the verdict assembles still needs H3, with H2, H4 and H5. A spec-level H3 that is not
    certified leaves the verdict at "theorem not shown to apply", naming H3, whatever H6 says."""
    assert V.MAX_PRINCIPLE == ("H2", "H5")
    assert "H3" in V.CONVERGENCE and set(FLUX) == set(V.CONVERGENCE)
    for s in committed["schemes"]:
        if by_id(s)["H3"]["status"] in (V.REFUTED, V.NOT_CERTIFIED):
            assert s["verdict"].startswith("theorem not shown to apply") and "H3" in s["verdict"], s["slug"]


def scaled_rusanov() -> dict:
    """The generated rusanov row with the physical-flux part scaled by 99/100: still conservative and monotone at
    its claimed c = 1/3 (more dissipation relative to the flux), but F(u, u) = 99/100 f(u), not f(u). Scaling by
    101/100 instead makes it not monotone at u < 0 (dF/duL = 101/100 uL/2 + |uL|/2 < 0), so H5 would fail too."""
    row = json.loads((OUT / "rusanov.json").read_text())
    flux = row["scheme"]["numerical_flux"]
    phys, sep, diss = flux.partition(" - ")
    assert phys == "(uL^2 + uR^2)/4" and sep, flux
    row["scheme"]["numerical_flux"] = f"99/100*{phys} - {diss}"
    return row


def test_an_inconsistent_monotone_scheme_keeps_h6_argued_and_the_verdict_names_h3():
    """A conservative, monotone, inconsistent row (built here, not in the spec): H6's extension stays argued on
    H5's range, while H3 fails and the verdict and gaps still name H3 for the convergence theorem."""
    row = scaled_rusanov()
    rep = V.scheme_report("scaled-rusanov", row, schemes.check(row), {})
    rows, gaps = by_id(rep), {g.split(":", 1)[0]: g for g in rep["gaps"]}
    assert rows["H2"]["status"] == V.CERTIFIED and rows["H5"]["status"] == V.CERTIFIED
    assert rows["H3"]["status"] in (V.REFUTED, V.NOT_CERTIFIED)
    assert rows["H6"].get("argued_in") and V.MAX_LEAN in rows["H6"]["argued_in"]
    for text in (rows["H6"]["reason"], gaps["H6"]):
        assert "no support" not in text and rows["H5"]["cfl_range"] in text, text
    assert "the convergence theorem still needs H3, and H3 fails" in gaps["H6"], gaps["H6"]
    assert rep["verdict"].startswith("theorem not shown to apply: H3 fails"), rep["verdict"]


def test_the_h6_range_is_the_h5_rows_range(committed):
    """Wherever H6's extension is argued, its reason and gap carry the H5 row's range, which is the H5 check's own
    claim after " for " (not restated by hand)."""
    argued = [s for s in committed["schemes"] if by_id(s)["H6"].get("argued_in")]
    assert argued
    for s in argued:
        rng = by_id(s)["H5"]["cfl_range"]
        assert rng.startswith("lam > 0 and states with lam*|f'(u)| <= "), (s["slug"], rng)
        assert rng.endswith(f"<= {by_id(s)['H5']['reason'].split('claims.monotone_cfl = ')[1].split(')')[0]}"), rng
        assert rng in by_id(s)["H6"]["reason"] and rng in [g for g in s["gaps"] if g.startswith("H6:")][0], s["slug"]


def test_the_shock_scope_note_says_which_condition_is_missing(committed):
    """The note never gives the check's either-or detail ("no monotone CFL bound ... or no shock study cases"), and
    a claimed bound that H5 refutes is called refuted there."""
    got = {s["slug"]: by_id(s) for s in committed["schemes"]}
    for slug, rows in got.items():
        assert " or no shock study cases" not in rows["H6"]["note"], slug
    note = got["broken-rusanov-wide-cfl"]["H6"]["note"]
    assert "no shock-study cases" in note and "c = 1, which the H5 row refutes" in note, note
    assert "no monotone CFL bound" not in note, note
    assert "which the H5 row refutes" in got["broken-roe-no-entropy-fix"]["H6"]["note"]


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


def test_the_pyclaw_pointer_is_on_the_rows_whose_flux_that_study_ran(committed):
    """The PyClaw float study (research/milestone/pyclaw-step) ran the godunov row's step (pyclaw_step.GODUNOV is
    that generated row), so its TESTED pointer is on godunov and on godunov-max-form (equal by the licence) only,
    labelled TESTED (float, on those data and grids), with no observed order in it."""
    from physverify.solvers import pyclaw_step as P
    assert P.GODUNOV.resolve() == (OUT / "godunov.json").resolve()
    assert (ROOT / V.PYCLAW).is_file()
    got = {s["slug"] for s in committed["schemes"] if "TESTED (float" in s["tested"]}
    assert got == {"godunov", "godunov-max-form"}
    for s in committed["schemes"]:
        if s["slug"] not in got:     # the "none:" text names the study only to say which flux it ran
            assert s["tested"].startswith(("none:", V.RESULTS)), s["slug"]
        else:
            assert "TESTED (float, on those data and grids)" in s["tested"]
            after = s["tested"].split(V.PYCLAW, 1)[1]
            assert not re.search(r"orders?\s*(of\s*)?[≈=~]|\b\d\.\d", after), (s["slug"], after)
            assert "none of them is the cited theorem" in after, s["slug"]


@pytest.mark.parametrize("fixture",["setup_fixed_step.py", "setup_corrected.py", "setup_computed.py"])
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
        assert (r["status"] in (V.NOT_CERTIFIED, V.REFUTED)) == broken, (fixture, h, r["status"])
        assert (r["status"] == V.REFUTED) == (h in res["summary"]["not met"]), (fixture, h, r["status"])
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


def test_run_bound_comes_only_from_selected_row(spec_bytes):
    spec = S.loads(spec_bytes)
    numerics = S.numerics_config(spec)
    for slug in ("roe-harten-fix", "broken-scaled-flux"):
        assert "cfl_bound" not in V.required_for(spec, slug, numerics)["required"]
    assert V.required_for(spec, "rusanov", numerics)["required"]["cfl_bound"] == "1/3"
    assert numerics["required"]["cfl_bound"] == "1"


@pytest.mark.parametrize("claim,code,description", [
    (None, 3, "no cfl_bound claimed for godunov"), ("0.4", 1, "cfl_bound = 2/5 for godunov"),
])
def test_selected_cfl_controls_link_and_run_output(tmp_path, capsys, spec_bytes, committed, claim, code, description):
    spec = S.loads(spec_bytes)
    spec["solver_binding"]["scheme"] = "engquist-osher"
    selected = next(r for r in spec["schemes"] if r["slug"] == "godunov")
    if claim is None:
        selected["named_claims"].remove("monotone_under_cfl")
        del selected["claims"]["monotone_cfl"]
    else:
        selected["claims"]["monotone_cfl"] = claim
    numerics = S.numerics_config(spec)
    required = V.required_for(spec, "godunov", numerics)
    assert numerics["required"]["cfl_bound"] == "1"
    setup = FIX / "setup_fixed_step.py"
    result = K.link(setup, required)
    assert result["exit"] == code
    if claim is None:
        assert "cfl_bound" not in required["required"]
        assert result["summary"]["not decided"] == {"H6": ["cfl_bound not checked"]}
    else:
        assert required["required"]["cfl_bound"] == "2/5"
        assert result["summary"]["not met"] == {"H6": ["cfl_bound='1/2'"]}

    # Even a cached report listing the old bound cannot supply the run requirement.
    path = tmp_path / SPEC.name
    path.write_bytes(S.dump(spec))
    cache = tmp_path / "generated/burgers/convergence_report.json"
    cache.parent.mkdir(parents=True)
    cache.write_bytes(S.dump(dict(committed, spec_sha256=S.sha256(path.read_bytes()))))
    args = [str(path), "--scheme", "godunov", "--run", str(setup)]
    assert V.main(args + ["--json"]) == code
    report = json.loads(capsys.readouterr().out)
    assert report["run"]["required"] == required
    rows = by_id(report["schemes"][0])
    assert rows["H9"]["status"] == V.CERTIFIED
    assert rows["H6"]["status"] == (V.NOT_CERTIFIED if claim is None else V.REFUTED)
    assert rows["H7v"]["status"] == V.NOT_CERTIFIED
    assert V.main(args) == code
    assert description in capsys.readouterr().out.splitlines()[0]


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


_EXPANSION = "(xc<=0)*(-1.0) + (xc>0)*1.0"


def _static_schedule(tmp_path, committed, t, k, dt="0.005", data=None):
    """Only the static order-1 link and run_rows. Never replay or construct a list of output targets."""
    source = (FIX / "setup_fixed_step.py").read_text().split(
        "# ---- derived text below this line (changed as said above) ----\n")[1]
    setup = tmp_path / "setup.py"
    setup.write_text(source.replace("claw.tfinal = 0.5", f"claw.tfinal = {t}\n    claw.num_output_times = {k}")
                     .replace("dt_initial = 0.005", f"dt_initial = {dt}")
                     .replace(_EXPANSION, data or _EXPANSION))
    spec = S.loads(SPEC.read_bytes())
    result = K.link(setup, V.required_for(spec, "godunov", S.numerics_config(spec)))
    scheme = next(s for s in committed["schemes"] if s["slug"] == "godunov")
    report = V.run_rows(scheme, result, K.HYPOTHESIS)
    rows = by_id(report)
    lines = {line["field"]: line for line in result["verdicts"]}
    assert lines["dt_variable"]["verdict"] == "PASS"
    assert report["run"]["summary"] == result["summary"]["text"]
    assert report["run"]["exit"] == result["exit"]
    assert any(x["line"] == "fixed_schedule" for x in rows["H7"]["link_lines"])
    if lines["fixed_schedule"]["verdict"] == "UNRESOLVED":
        assert "argued_in" not in rows["H6"] and "Nominal" in rows["H6"]["reason"]
        assert lines["fixed_schedule"]["note"] in rows["H7"]["reason"]
    return result, lines, tuple(rows[h]["status"] for h in ("H6", "H7", "H11"))


def _undecided(result, lines, statuses, nominal, why):
    assert statuses == (V.NOT_CERTIFIED,) * 3
    assert result["summary"]["verdict"] == "UNDETERMINED" and result["exit"] == 3
    assert result["summary"]["not decided"]["H7"] == ["fixed_schedule"]
    assert lines["fixed_schedule"]["verdict"] == "UNRESOLVED" and why in lines["fixed_schedule"]["note"]
    assert lines["bc_certificate"]["verdict"] == "NOT_CERTIFIED" and why in lines["bc_certificate"]["note"]
    cfl = lines["cfl_bound"]
    assert cfl["verdict"] == "UNRESOLVED" and cfl["value"] == nominal
    assert "Nominal" in cfl["note"] and "every step" not in cfl["note"]


@pytest.mark.parametrize("t,k,dt,data,nominal,why", [
    ("T", 1, "0.005", None, "1/2", "tfinal"),
    ("0.5", None, "0.005", None, "1/2", "num_output_times"),
    ("0.00999999999", 1, "0.005", None, "1/2", "T/dt"),
    ("0.01", 3, "0.005", None, "1/2", "3 output intervals"),
    ("0.02000000000000001", 1, "0.01", "(xc<=-0.99)*(-1.0) + (xc>-0.99)*0.0", "1", "T/dt"),
    ("0.02", 2, "0.010000000000000002", None, "5000000000000001/5000000000000000", "T/dt"),
    ("1000000000000.03", 1, "0.01", "(xc<=0)*1.0 + (xc>0)*1.0", "1", "1e-14"),
    ("2e-10", 1, "1e-10", None, "1/100000000", "dt > 1e-10"),
    ("1e-10", 1, "5e-11", None, "1/200000000", "dt > 1e-10"),
])
def test_unestablished_schedule_withholds_all_three_rows(tmp_path, committed, t, k, dt, data, nominal, why):
    case = _static_schedule(tmp_path, committed, t, k, dt, data)
    _undecided(*case, nominal, why)


@pytest.mark.parametrize("t,k,n,safe", [
    ("500000000000.01", 1, 10**14 + 2, True),
    ("500000000000.015", 1, 10**14 + 3, False),
    ("500000000000.02", 2, 10**14 + 4, False),
    ("500000000000.015", 10**14 + 3, 10**14 + 3, True),
])
def test_exact_proximity_guard_on_zero_data(tmp_path, committed, t, k, n, safe):
    result, lines, statuses = _static_schedule(tmp_path, committed, t, k, data="(xc<=0)*0.0 + (xc>0)*0.0")
    if safe:
        assert statuses == (V.ARGUED, V.CERTIFIED, V.CERTIFIED)
        assert result["summary"]["text"].startswith("COVERED:") and result["exit"] == 0
        assert lines["fixed_schedule"]["value"]["steps"] == lines["bc_certificate"]["value"]["steps"] == n
    else:
        _undecided(result, lines, statuses, "0", "1e-14")


def test_schedule_and_spatial_distance_are_separate(tmp_path, committed):
    result, lines, statuses = _static_schedule(tmp_path, committed, "0.55", 10)
    assert statuses == (V.ARGUED, V.CERTIFIED, V.NOT_CERTIFIED)
    assert result["summary"]["verdict"] == "UNDETERMINED" and result["exit"] == 3
    assert lines["fixed_schedule"]["verdict"] == "PASS"
    assert lines["bc_certificate"]["value"] == {"steps": 110, "left": 100, "right": 100}


def test_step_just_above_absolute_count_tolerance(tmp_path, committed):
    result, _, statuses = _static_schedule(tmp_path, committed, "2.2e-10", 1, "1.1e-10")
    assert statuses == (V.ARGUED, V.CERTIFIED, V.CERTIFIED) and result["exit"] == 0
