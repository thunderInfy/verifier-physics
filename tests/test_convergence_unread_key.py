"""The convergence report and a key under `pde` or `scheme` that no check reads (physverify/schemes/step_keys.py): H2 to H5
of that scheme are NOT CERTIFIED with the key in the reason, the verdict says "not shown to apply", and neither a stored
report nor run mode certifies anything that rests on them. Without the key nothing changes."""
from __future__ import annotations

import copy
import functools
import json
from pathlib import Path

import pytest

from physverify import schemes
from physverify import spec as S
from physverify.schemes import step_keys
from physverify.spec import convergence as V

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "specs" / "burgers.json"
STORED = ROOT / "specs" / "generated" / "burgers" / "convergence_report.json"
SETUP = ROOT / "tests" / "fixtures" / "clawpack" / "setup_fixed_step.py"
FLUX = ("H2", "H3", "H4", "H5")
KEYS = pytest.mark.parametrize("part,key,value", [("pde", "source", "-u"), ("scheme", "limiter", "minmod")],
                               ids=["pde.source", "scheme.limiter"])
HOLD = "flux-level hypotheses H2-H5 hold under CFL c = 1"


def small(slug: str = "godunov", part: str | None = None, key: str = "", value: str = "") -> dict:
    """The Burgers spec with one of its schemes, no identities, and the extra key if one is given."""
    spec = S.loads(SPEC.read_bytes())
    spec["schemes"] = [s for s in spec["schemes"] if s["slug"] == slug]
    spec["identities"] = []
    if part == "pde":
        spec["system"]["pde"][key] = value
    elif part == "scheme":
        spec["schemes"][0]["scheme"][key] = value
    return spec


def of(spec: dict) -> dict:
    row, = S.scheme_rows(spec)
    return V.scheme_report(spec["schemes"][0]["slug"], row, schemes.check(row), {})


@functools.cache
def godunov(part: str, key: str, value: str) -> dict:
    """The Godunov row with the extra key; shared, so no test may change it."""
    return of(small("godunov", part, key, value))


def by_id(scheme: dict) -> dict:
    return {r["id"]: r for r in scheme["hypotheses"]}


def assert_withheld(scheme: dict, name: str) -> None:
    rows = by_id(scheme)
    for h in FLUX:
        assert rows[h]["status"] == V.NOT_CERTIFIED and rows[h]["assurance"] == V.NONE, h
        assert rows[h]["reason"].startswith(step_keys.why([name])), h
        assert not {"lean", "cfl_range", "argued_in"} & rows[h].keys(), h
    assert scheme["verdict"].startswith("theorem not shown to apply: ") and name in scheme["verdict"]
    assert HOLD not in scheme["verdict"]


def stored_for(tmp_path: Path, spec: dict, report: dict) -> str:
    """The spec written to disk beside `report`, which is given the spec's sha256."""
    path = tmp_path / SPEC.name
    path.write_bytes(S.dump(spec))
    out = tmp_path / "generated" / "burgers" / "convergence_report.json"
    out.parent.mkdir(parents=True)
    out.write_bytes(S.dump(dict(report, spec_sha256=S.sha256(path.read_bytes()))))
    return str(path)


@pytest.fixture(scope="module")
def stored() -> dict:
    """The committed report of the clean spec."""
    return json.loads(STORED.read_text())


def test_the_clean_row_holds():
    scheme = of(small())
    assert scheme["verdict"].startswith(HOLD)
    assert [by_id(scheme)[h]["status"] for h in FLUX] == [V.CERTIFIED, V.CERTIFIED, V.ARGUED, V.CERTIFIED]
    assert "no check reads" not in json.dumps(scheme).lower()


@KEYS
def test_an_unread_key_withholds_h2_to_h5(part, key, value):
    scheme, name = godunov(part, key, value), f"{part}.{key}"
    assert_withheld(scheme, name)
    rows = by_id(scheme)
    assert name in rows["H1"]["reason"] and rows["H1"]["status"] == V.INPUT
    assert "has no support" in rows["H6"]["reason"] and "argued_in" not in rows["H6"]
    assert "not decided" in rows["H6"]["note"] and "VERIFIED" not in rows["H6"]["note"]
    assert all(name in g and "no support" in g for g in scheme["gaps"][:2])
    assert f"without {name}" in scheme["tested"]


@KEYS
def test_a_refuted_hypothesis_is_withheld_too(part, key, value):
    """A counterexample for the step as read does not refute the scheme the spec describes."""
    slug = "broken-roe-no-entropy-fix"
    assert by_id(of(small(slug)))["H5"]["status"] == V.REFUTED
    scheme = of(small(slug, part, key, value))
    assert_withheld(scheme, f"{part}.{key}")
    assert "For the step as read: REFUTED" in by_id(scheme)["H5"]["reason"]


@KEYS
def test_the_lean_theorem_does_not_lift_a_withheld_row(part, key, value):
    scheme = godunov(part, key, value)
    before = copy.deepcopy(scheme)
    assert V.with_theorem(scheme, {"theorem": "X.y", "scheme": "godunov"}) == before


@KEYS
def test_a_stored_report_of_the_clean_spec_certifies_nothing(tmp_path, capsys, stored, part, key, value):
    """Even with the new spec's sha256 written into it."""
    assert next(s for s in stored["schemes"] if s["slug"] == "godunov")["verdict"].startswith(HOLD)
    path = stored_for(tmp_path, small("godunov", part, key, value), stored)
    assert V.main([path, "--scheme", "godunov", "--json"]) == 0
    assert_withheld(json.loads(capsys.readouterr().out)["schemes"][0], f"{part}.{key}")
    assert V.main([path, "--scheme", "godunov"]) == 0
    text = capsys.readouterr().out
    assert "theorem not shown to apply" in text and HOLD not in text


def test_the_stored_report_is_still_used_without_an_unread_key(tmp_path, monkeypatch, stored):
    path = Path(stored_for(tmp_path, small(), stored))
    monkeypatch.setattr(S, "artifacts", lambda *a, **k: pytest.fail("recomputed"))
    assert V._spec_level(path, path.read_bytes(), False)["schemes"] == stored["schemes"]


@KEYS
def test_the_recheck_refuses_a_clean_report(stored, part, key, value):
    """The premises of H6, H7v and our bound for one jump come from this recheck, not from the report it is given."""
    clean = [copy.deepcopy(s) for s in stored["schemes"] if s["slug"] == "godunov"]
    (bound, why), issue = V._checked_cfl(small(), "godunov", clean)
    assert (bound, why, issue) == (1, None, None)
    (bound, why), issue = V._checked_cfl(small("godunov", part, key, value), "godunov", clean)
    assert bound is None and why == issue and f"no check reads {part}.{key}" in why


def test_run_mode_on_the_clean_row(tmp_path, capsys, stored):
    path = stored_for(tmp_path, small(), stored)
    assert V.main([path, "--scheme", "godunov", "--run", str(SETUP), "--json"]) == 0
    scheme = json.loads(capsys.readouterr().out)["schemes"][0]
    rows = by_id(scheme)
    assert rows["H6"]["status"] in (V.ARGUED, V.CERTIFIED) and rows["H7v"]["status"] == V.CERTIFIED
    assert scheme["run"]["route"]["verdict"] == "HOLDS"


@KEYS
def test_run_mode_certifies_nothing_that_rests_on_them(tmp_path, capsys, stored, part, key, value):
    name = f"{part}.{key}"
    path = stored_for(tmp_path, small("godunov", part, key, value), stored)
    assert V.main([path, "--scheme", "godunov", "--run", str(SETUP), "--json"]) == 3
    scheme = json.loads(capsys.readouterr().out)["schemes"][0]
    assert_withheld(scheme, name)
    rows = by_id(scheme)
    for h in ("H6", "H7v"):
        assert rows[h]["status"] == V.NOT_CERTIFIED and f"no check reads {name}" in rows[h]["reason"], h
    assert rows["H9"]["status"] == V.NOT_CERTIFIED     # the link refuses to bind a row with the key
    assert scheme["run"]["verdict"] == "UNDETERMINED"
    route = scheme["run"]["route"]
    assert route["verdict"] == "REFUSED" and any(f"no check reads {name}" in r for r in route["reasons"])


# ---------------------------------------------------------------- a spec with two schemes

PAIR = ("godunov", "engquist-osher")


def pair(part: str | None = None, key: str = "", value: str = "") -> dict:
    """The Burgers spec with the two schemes of PAIR; a key under `scheme` goes to godunov only."""
    spec = small("godunov", part, key, value)
    spec["schemes"] += small("engquist-osher")["schemes"]
    return spec


@pytest.fixture(scope="module")
def clean_pair() -> dict:
    """The report generated for the clean two-scheme spec. Not the committed one: a Lean statement is named after its
    row's place in the spec, and the recorded Lean theorem on godunov is about the committed spec's bytes only."""
    return json.loads(dict(S.artifacts(S.dump(pair())))["convergence_report.json"]())


def reported(tmp_path: Path, capsys, clean: dict, spec: dict, *options: str) -> dict:
    """slug -> the scheme as the command reports it, with `clean` stored beside the spec under the spec's sha256."""
    assert V.main([stored_for(tmp_path, spec, clean), "--json", *options]) == 0
    out = {s["slug"]: s for s in json.loads(capsys.readouterr().out)["schemes"]}
    assert out.keys() == set(PAIR)
    return out


@pytest.mark.parametrize("options", [(), ("--fresh",)], ids=["stored", "fresh"])
def test_two_schemes_without_a_key_both_hold(tmp_path, capsys, clean_pair, options):
    out = reported(tmp_path, capsys, clean_pair, pair(), *options)
    assert list(out.values()) == clean_pair["schemes"]
    for slug in PAIR:
        assert out[slug]["verdict"].startswith(HOLD), slug


def test_a_key_of_one_scheme_withholds_that_scheme_only(tmp_path, capsys, clean_pair):
    """The stored report is dropped for the whole spec; the scheme without the key gets the same report again."""
    out = reported(tmp_path, capsys, clean_pair, pair("scheme", "limiter", "minmod"))
    assert_withheld(out["godunov"], "scheme.limiter")
    other = out["engquist-osher"]
    assert other["verdict"].startswith(HOLD)
    assert other == next(s for s in clean_pair["schemes"] if s["slug"] == "engquist-osher")


def test_a_key_of_the_equation_withholds_both_schemes(tmp_path, capsys, clean_pair):
    out = reported(tmp_path, capsys, clean_pair, pair("pde", "source", "-u"))
    for slug in PAIR:
        assert_withheld(out[slug], "pde.source")
