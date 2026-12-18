"""Round 7 anuga COMPUTED-TRANSCRIBED phase A (benchmark/claims_r7/anuga_ct/): domains, transcriptions, mutation
control, coverage and probed inputs. The comparison against the shipped wheel needs the scratch area
(/tmp/w0708/r7_anuga: venv, src) and gcc/gcov; it skips when they are absent (CI has none)."""
import json
import os
import shutil
import subprocess
import sys
from fractions import Fraction

import pytest

from anuga_r7_replay import RECORDED_GCC, assert_replay, live_gcc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CT = os.path.join(ROOT, "benchmark", "claims_r7", "anuga_ct")
sys.path.insert(0, CT)

import domains_r7 as DOM  # noqa: E402
import helpers_r7 as H  # noqa: E402
import mutation_harness as M  # noqa: E402
import phase_a_r7 as P  # noqa: E402
import transcriptions_r7 as T  # noqa: E402

SCRATCH = "/tmp/w0708/r7_anuga"
VENV_PY = os.path.join(SCRATCH, "venv", "bin", "python")
SRC = os.path.join(SCRATCH, "src")
HAVE_SCRATCH = os.path.isfile(VENV_PY) and os.path.isdir(os.path.join(SRC, ".git"))
HAVE_GCOV = shutil.which("gcc") is not None and shutil.which("gcov") is not None


def load(path):
    with open(path) as fh:
        return json.load(fh)


# ---------------------------------------------------------------- domains


def test_domain_quotes_match_files():
    assert DOM.verify_quotes() == []


def test_domains_cover_all_four_claims():
    doc = load(DOM.OUT_JSON)
    by = {c["claim"]: c for c in doc["claims"]}
    assert sorted(by) == sorted(f"GeoscienceAustralia/anuga_core#{i}" for i in (3, 4, 11, 12))
    for c in by.values():
        assert c["status"] in ("settled", "defaulted (ambiguous)")
        if c["status"] == "settled":
            assert c["settled_by"] in doc["quotes"] and c["domain"] == "Generic_Domain" and not c["stop"]
        else:
            assert c["stop"] and c["domain"].startswith("shallow-water Domain")
            assert c["against_generic"] and all(k in doc["quotes"] for k in c["against_generic"])
        assert c["claim_evidence"] and all(k in doc["quotes"] for k in c["claim_evidence"])


def test_domains_3_4_ruled_generic_with_narrowed_statement():
    doc = load(DOM.OUT_JSON)
    by = {c["claim"]: c for c in doc["claims"]}
    for i in (3, 4):
        c = by[f"GeoscienceAustralia/anuga_core#{i}"]
        assert c["domain"] == "Generic_Domain" and c["settled_by"] == "prereg_66" and c["ruling"] == "ruling_182"
        assert c["graded_statement"] == DOM.GRADED_NARROWED and "NOT REACHED" in c["not_reached"]
        assert c["phase_a_status"] == "defaulted (ambiguous)"
    assert doc["quotes"]["prereg_66"]["file"].endswith("PREREG_R7.md") and doc["quotes"]["prereg_66"]["line"] == 66


def test_domains_generator_check():
    assert DOM.main(["--check"]) == 0


def test_shallow_water_step_calls_no_quantity_openmp_state_helper():
    for m in ("rk2", "rk3"):
        t = load(os.path.join(CT, "traces_sw", f"trace_sw_{m}.json"))
        assert t["quantity_openmp_state_helpers_called"] == []
        assert "anuga.shallow_water.sw_domain_openmp_ext.update_conserved_quantities" in t["state_writers"]
        assert "manning_friction_semi_implicit" in t["forcing_terms"]


def test_defaulted_claims_are_named_in_readme_limits():
    with open(os.path.join(CT, "README.md")) as fh:
        text = fh.read()
    doc = load(DOM.OUT_JSON)
    for c in doc["claims"]:
        if c["status"] != "settled":
            assert c["claim"].split("/")[1] in text.split("## r7 limits", 1)[1]


# ---------------------------------------------------------------- transcriptions


def test_transcription_signatures_equal_helpers_sigs():
    for n in ("_update", "_saxpy_centroid_values", "_backup_centroid_values"):
        assert T.SIGS[n] == H.SIGS[n]
    for n, src in T.SOURCES.items():
        f = T.load(n)
        assert list(f.__code__.co_varnames[:f.__code__.co_argcount]) == [a for a, _k in T.SIGS[n]]


def test_every_transcription_statement_cites_a_source_line():
    for n, src in T.SOURCES.items():
        for ln in src.splitlines()[1:]:
            s = ln.strip()
            if s and s != "else:":
                assert "# " in s and ("quantity_openmp.c:" in s or "generic_domain.py:" in s or n.startswith("_py")), \
                    (n, ln)
    assert "quantity_openmp.c:631" in T.SOURCES["_update"] and "quantity_openmp.c:641" in T.SOURCES["_update"]
    assert "quantity_openmp.c:645" in T.SOURCES["_update"]


def test_transcriptions_stay_exact_on_fractions():
    # Arbitrary small values (not probed inputs): the transcriptions must not leave the number type.
    cv, eu, si = [Fraction(1, 3), Fraction(0), Fraction(-2, 7)], [Fraction(1, 5)] * 3, [Fraction(-1, 2)] * 3
    err = T.load("_update")(3, Fraction(1, 8), cv, eu, si)
    assert err == 0 and all(type(x) in (Fraction, int) for x in cv + si)
    assert si == [0, 0, 0]
    assert cv[1] == Fraction(1, 40)  # x == 0 arm: explicit part only
    a = [Fraction(1, 3), Fraction(2, 3)]
    T.load("_saxpy_centroid_values")(2, Fraction(1, 4), Fraction(3, 4), a, [Fraction(1), Fraction(0)])
    T.load("_py_divide_centroid_values")(2, 3, a)
    assert all(type(x) is Fraction for x in a)
    assert a == [Fraction(5, 18), Fraction(1, 18)]
    assert cv[0] == (Fraction(1, 3) + Fraction(1, 40)) / (1 + Fraction(1, 8) * Fraction(3, 2))


def test_update_error_arm_in_transcription():
    cv, eu, si = [1.0, 2.0], [0.0, 0.0], [2.0, -1.0]
    assert T.load("_update")(2, 0.5, cv, eu, si) == -1
    assert cv == [1.0, 2.0 / 1.25] and si == [0, 0]


# ---------------------------------------------------------------- phase A record


def test_phase_a_generator_check_render_and_consistency():
    assert P.main(["--check"]) == 0


def test_phase_a_record_contents():
    doc = load(P.OUT_JSON)
    assert doc["helper_level_coverage"]["coverage_build"]["compiler"] == RECORDED_GCC
    assert P.consistency(doc) == []
    assert doc["environment"]["so_equals_wheel_check"] is True
    assert all(r["verdict"] == "PASS" for rows in doc["bitwise"].values() for r in rows)
    raised = doc["update_638_helper_level"]["entry_raised_per_set"]
    assert any(raised.values()) and not all(raised.values())  # both arms of 638 ran at helper level
    for n, m in doc["mutation"].items():
        real = [r for r in m["mutants"] if r["result"] != "NO MUTANT"]
        assert m["killed"] + m["survived"] == len(real) > 0
        for r in real:
            if r["result"] == "SURVIVED":
                assert r.get("note_after_run")
    for method in ("rk2", "rk3"):
        s = doc["step"][method]
        assert all(g["complete"] for g in s["gaps_generic_domain"].values())
        assert s["gaps_generic_domain"]["_update"]["exempted"] == [639, "arc@638"]
        assert s["y1_sha256"] == s["y1_sha256_record_run"]
        assert s["compiled_writes_state"] == ["saxpy_centroid_values", "update"]
    assert list(doc["step"]["rk3"]["python_state_ops"]) == [
        "anuga/abstract_2d_finite_volumes/generic_domain.py:2415 (saxpy_conserved_quantities)"]
    assert doc["step"]["rk2"]["python_state_ops"] == {}
    assert P.LIMIT in doc["limits"] and P.FMA_NOTE in doc["limits"]
    md = open(P.OUT_MD).read()
    assert md.count("not rebuilt") >= 6


def test_mutant_lists_regenerate():
    for n in T.HELPERS:
        assert P.mutant_list(n) == [{"kind": m["kind"], "site": m["site"], "change": m["change"]}
                                    for m in M.mutants(T.SOURCES[n], every_site=True)]


@pytest.mark.skipif(not (HAVE_SCRATCH and HAVE_GCOV), reason="needs the anuga scratch venv/src and gcc/gcov")
def test_phase_a_fresh_run_against_shipped_wheel(tmp_path):
    out = tmp_path / "fresh_phase_a.json"
    subprocess.run([VENV_PY, "-I", os.path.join(CT, "phase_a_r7.py"), "run", "--src", SRC,
                    "--scratch", str(tmp_path), "--out-json", str(out), "--no-md"], check=True)
    assert_replay(load(P.OUT_JSON), load(out), live_gcc(), P.dumps, phase_a=True)


def test_phase_a_replay_checks_results_despite_revision_and_timing_changes():
    live = "gcc (Ubuntu 13.3.0-6ubuntu2~24.04.17) 13.3.0"

    def doc(compiler, seconds):
        return {"helper_level_coverage": {"coverage_build": {"compiler": compiler, "commands": ["gcc"]}},
                "wall_seconds": {"total": seconds}}

    recorded, fresh = doc(RECORDED_GCC, 1), doc(live, 2)
    with pytest.warns(UserWarning):
        assert_replay(recorded, fresh, live, P.dumps, phase_a=True)
    fresh["helper_level_coverage"]["coverage_build"]["commands"].append("extra")
    with pytest.raises(AssertionError):
        assert_replay(recorded, fresh, live, P.dumps, phase_a=True)
