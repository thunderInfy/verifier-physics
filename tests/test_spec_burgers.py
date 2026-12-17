"""specs/burgers.json and its generated artifacts (physverify.spec): the generated scheme rows (the only copy since
the hand-written schemes/burgers-*.json and broken-burgers-*.json files were deleted) get the verdicts pinned below;
the committed artifacts are what the generator writes, byte for byte; the generators are pure; the Lean statements are the ones lean_cert's
certify hands to Lean; the plain rendering keeps every token of each statement; and what the checker says of the
new Godunov row, as observed on 2026-12-16 (not tuned)."""
from __future__ import annotations

import copy
import hashlib
import json
import shutil
from pathlib import Path

import pytest

from physverify import schemes
from physverify import spec as S
from physverify.schemes import lean_cert
from physverify.spec import __main__ as cli
from physverify.spec import plain

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "specs" / "burgers.json"
OUT = ROOT / "specs" / "generated" / "burgers"
# what the checker says of the rows that replaced hand-written files (schemes/burgers-<slug>.json and
# broken-burgers-*.json, deleted 2026-12-17): the verdicts those files got, recorded before they were deleted
V, NR = "VERIFIED", "NOT_REFUTED"
ENTROPY = {"entropy_stable_tadmor": V, "selects_entropy_solution": V, "selects_entropy_solution_semidiscrete": V}
MONOTONE = {"consistent": V, "conservative": V, "converges_order_p": NR, "correct_shock_speed": V, **ENTROPY,
            "monotone_under_cfl": V}
VERDICTS = {
    "engquist-osher": MONOTONE, "lax-friedrichs": MONOTONE, "rusanov": {**MONOTONE, "correct_shock_speed": NR},
    "roe-harten-fix": {"consistent": V, "conservative": V, "converges_order_p": NR, "correct_shock_speed": NR,
                       "selects_entropy_solution": NR, "selects_entropy_solution_semidiscrete": "UNKNOWN"},
    "broken-nonconservative": {"conservative": "REFUTED", "converges_order_p": NR, "correct_shock_speed": "REFUTED",
                               "monotone_under_cfl": V, "selects_entropy_solution": "REFUTED"},
    "broken-roe-no-entropy-fix": {"consistent": V, "conservative": V, "converges_order_p": NR,
                                  "correct_shock_speed": NR, **dict.fromkeys(ENTROPY, "REFUTED"),
                                  "monotone_under_cfl": "REFUTED"},
    "broken-rusanov-wide-cfl": {"consistent": V, "conservative": V, "monotone_under_cfl": "REFUTED"},
    "broken-scaled-flux": {"consistent": "REFUTED", "conservative": V, "converges_order_p": "REFUTED_EMPIRICALLY"}}
# what the checker said of the Godunov row in its max form (F = max(f(max(uL, 0)), f(min(uR, 0))), max(a, b) =
# (a + b + |a - b|)/2) on 2026-12-16; since then the row godunov-max-form. Until the normal form took the square root
# of an exact square (poly.sqrt), consistent was UNKNOWN (F(u, u) - f(u) kept sqrt(u^4/4), not reduced to u^2/2), and
# correct_shock_speed and selects_entropy_solution stayed at NOT_REFUTED (monotonicity's sufficiency row requires
# consistency). Now sqrt(u^4/4) = u^2/2 (u^2/2 >= 0 by form) and those three are VERIFIED. entropy_stable_tadmor
# and the semi-discrete claim stay UNKNOWN: Tadmor's sign cells 2-5 get no certificate (a cell limit, not the
# normal form). Incomplete, never wrong: the verdict still depends on how the flux is written.
GODUNOV = {"consistent": "VERIFIED", "conservative": "VERIFIED", "converges_order_p": "NOT_REFUTED",
           "correct_shock_speed": "VERIFIED", "entropy_stable_tadmor": "UNKNOWN",
           "selects_entropy_solution": "VERIFIED", "selects_entropy_solution_semidiscrete": "UNKNOWN",
           "monotone_under_cfl": "VERIFIED"}
# the godunov row in the square form ((p - q + |p + q|)/2)^2/2, p = max(uL, 0), q = min(uR, 0), licensed by the
# identities flux-equality-godunov-square-form and flux-equality-godunov-max-form-square-form (both VERIFIED), as
# observed on 2026-12-16: every exact claim VERIFIED; converges_order_p has only the empirical study
GODUNOV_SQUARE = {**GODUNOV, "entropy_stable_tadmor": "VERIFIED", "selects_entropy_solution_semidiscrete": "VERIFIED"}


@pytest.fixture(scope="module")
def spec() -> dict:
    return json.loads(SPEC.read_bytes())


@pytest.fixture(scope="module")
def reports(spec) -> dict:
    """check() of every generated row, by slug (the costly step: about 1.5 minutes)."""
    return {s: schemes.check(r) for s, r in zip(S.slugs(spec), S.scheme_rows(spec))}


@pytest.fixture
def cached(spec, reports, monkeypatch):
    """physverify.spec with `check` answered from `reports` for the spec's own rows (the real check otherwise), so
    the tests that regenerate everything do not run the checker again: check is deterministic, and the first test
    checks the committed rows are the generated ones."""
    known = {json.dumps(r, sort_keys=True): reports[s] for s, r in zip(S.slugs(spec), S.scheme_rows(spec))}
    real = S.check
    monkeypatch.setattr(S, "check", lambda row: copy.deepcopy(known.get(json.dumps(row, sort_keys=True))) or real(row))
    return S


def test_every_scheme_row_is_the_committed_file_and_gets_its_pinned_verdicts(spec, reports):
    rows = dict(zip(S.slugs(spec), S.scheme_rows(spec)))
    assert set(rows) == set(VERDICTS) | {"godunov", "godunov-max-form"}
    for slug, row in rows.items():
        assert row == json.loads((OUT / f"{slug}.json").read_text()), slug
        assert schemes.exact_numbers(row) == schemes.load(OUT / f"{slug}.json"), slug
    for slug, want in VERDICTS.items():
        assert {v["claim"]: v["verdict"] for v in reports[slug]["claims"]} == want, slug
    assert not list((ROOT / "schemes").glob("*burgers-*.json"))       # one source: no hand-written copy is back


def test_every_identity_row_is_generated_and_judged_as_expected(spec, checked):
    """The flux-equality identities of the milestone claims: each generated row is the committed file, and its
    verdict is the one tests/test_stated_identity.py expects (fixed before the checker ran)."""
    from test_stated_identity import FLUX_EQUALITY
    rows = dict(zip(S.identity_slugs(spec), S.identity_rows(spec)))
    assert sorted(rows) == sorted(FLUX_EQUALITY) and len(rows) == 28
    for slug, row in rows.items():
        path = OUT / f"{slug}.json"
        assert row == json.loads(path.read_text()), slug
        (v,) = checked(schemes.load(path))["claims"]
        assert v["verdict"] == FLUX_EQUALITY[slug], slug


def test_identity_rows_refuse_what_the_format_does_not_say(spec):
    for change in (lambda s: s["identities"][0].update(slug=s["schemes"][0]["slug"]),    # a scheme's file
                   lambda s: s["identities"][0].update(scheme="roe"),                     # no such scheme
                   lambda s: s["identities"][0].update(claims={}),                        # a typo'd key
                   # dump sorts keys: lets out of order would be substituted in another order
                   lambda s: s["identities"][0]["stated_identity"].update(let={"b": "uL", "a": "b"})):
        s = copy.deepcopy(spec)
        change(s)
        with pytest.raises(ValueError):
            S.identity_rows(s)


def test_a_license_is_about_the_flux_with_its_params():
    """Found in review: a scheme licensed by an identity about another scheme with the same text and other
    params (a*uL with a = 1 and a = 2)."""
    two = {"format": S.FORMAT, "system": {"slug": "adv", "name": "x", "pde": {"flux": "a*u"}}, "schemes": [
        {"slug": "a", "name": "a", "scheme": {"numerical_flux": "a*uL"}, "named_claims": [], "params": {"a": "1"}},
        {"slug": "b", "name": "b", "scheme": {"numerical_flux": "a*uL"}, "named_claims": [], "params": {"a": "2"},
         "licensed_by": {"identities": ["id"], "note": "x"}}],
           "identities": [{"slug": "id", "name": "x", "scheme": "a",
                           "stated_identity": {"form": "flux_equality", "target": "uL"}}]}
    with pytest.raises(ValueError, match="no flux_equality identity of its flux"):
        S.licenses(two)
    two["schemes"][1]["params"] = {"a": "1"}
    assert S.licenses(two)["b"]["identities"] == {"id": "VERIFIED"}


def test_godunov_verdicts_as_observed(reports):
    got = {v["claim"]: v["verdict"] for v in reports["godunov-max-form"]["claims"]}
    assert got == GODUNOV
    rows = {r["check"]: r for r in reports["godunov-max-form"]["checks"]}
    assert rows["consistency"]["status"] == "VERIFIED" and "normalizes to 0" in rows["consistency"]["detail"]
    assert rows["conservation"]["status"] == rows["monotonicity"]["status"] == "VERIFIED"
    assert {v["claim"]: v["verdict"] for v in reports["godunov"]["claims"]} == GODUNOV_SQUARE


def test_the_godunov_form_is_licensed_by_verified_identities(spec):
    """The square form went in only on two VERIFIED flux_equality identities; the MANIFEST records them, and a
    license that is not VERIFIED, or not about the scheme's flux, is refused."""
    got = S.licenses(spec)
    assert set(got) == {"godunov"} and got["godunov"]["identities"] == {
        "flux-equality-godunov-square-form": "VERIFIED", "flux-equality-godunov-max-form-square-form": "VERIFIED"}
    assert json.loads((OUT / "MANIFEST.json").read_text())["licensed_by"] == got
    s = copy.deepcopy(spec)
    s["identities"].append({"slug": "wrong", "name": "x", "scheme": "godunov",
                            "stated_identity": {"form": "flux_equality", "target": "uL^2/2"}})
    s["schemes"][S.slugs(s).index("godunov")]["licensed_by"]["identities"].append("wrong")
    with pytest.raises(ValueError, match="not VERIFIED"):
        S.licenses(s)
    s["schemes"][S.slugs(s).index("godunov")]["licensed_by"]["identities"][-1] = "broken-flux-equality-godunov-min-form"
    with pytest.raises(ValueError, match="no flux_equality identity of its flux"):
        S.licenses(s)


def test_the_statements_are_the_ones_certify_hands_to_lean(spec, reports, monkeypatch):
    """lean_statements reuses lean_cert's statement makers with certify's choice of maker per row; certify over the
    rows in spec order (Lean replaced by a stub) is given exactly these theorems, and with a stub that accepts every
    theorem each check row gets the guarantee label the rendering shows for it (caveats included)."""
    names, rows = S.slugs(spec), S.scheme_rows(spec)
    given = []

    def stub(ok):
        def batch(items, **_):
            given.extend((n, s) for n, s, _ in items)
            return {n: type("R", (), {"ok": ok})() for n, _, _ in items}
        return batch
    ours = S.statements_of(names, rows, [reports[s] for s in names])
    assert not [s for s in ours if "not_stated" in s]
    monkeypatch.setattr(lean_cert.lean_backend, "check_batch", stub(False))
    lean_cert.certify([(r, copy.deepcopy(reports[s])) for s, r in zip(names, rows)])
    # 241 before the square form: the max form moved to godunov-max-form with the same statements; the other 40
    # are those of the godunov row in the square form (consistency and Tadmor's check now VERIFIED, ...); 283 since
    # the normal form took the square root of an exact square (godunov-max-form's consistency check, 2 more)
    assert given == [(s["theorem"], s["statement"]) for s in ours] and len(given) == 283
    monkeypatch.setattr(lean_cert.lean_backend, "check_batch", stub(True))
    accepted = {s: copy.deepcopy(reports[s]) for s in names}
    lean_cert.certify([(r, accepted[s]) for s, r in zip(names, rows)])
    shown = {(s["scheme"], s["check"]): s["label"] for s in ours}
    assert shown == {(s, r["check"]): r["guarantee"] for s in names for r in accepted[s]["checks"]
                     if (s, r["check"]) in shown}
    assert shown["broken-roe-no-entropy-fix", "entropy_stability"].startswith("proven (Lean); semi-discrete")


def test_check_passes_on_the_committed_artifacts_and_fails_on_a_changed_copy(cached, tmp_path, capsys):
    assert cli.main([str(SPEC), "--check"]) == 0
    copy_dir = tmp_path / "burgers"
    shutil.copytree(OUT, copy_dir)
    for name in ("godunov.json", "lean_statements.md"):
        path = copy_dir / name
        data = bytearray(path.read_bytes())
        data[len(data) // 2] ^= 1
        path.write_bytes(bytes(data))
        capsys.readouterr()
        assert cli.main([str(SPEC), "--out", str(copy_dir), "--check"]) == 1
        assert f"{name}: differs" in capsys.readouterr().out
        shutil.copy(OUT / name, path)
    (copy_dir / "stale.json").write_text("{}")
    assert cli.main([str(SPEC), "--out", str(copy_dir), "--check"]) == 1
    assert "stale.json: in the directory, not generated" in capsys.readouterr().out
    (copy_dir / "stale.json").unlink()
    (copy_dir / "rusanov.json").unlink()
    assert cli.main([str(SPEC), "--out", str(copy_dir), "--check"]) == 1
    assert "rusanov.json: missing" in capsys.readouterr().out


def test_generators_are_pure_and_the_manifest_records_the_spec_bytes(spec, cached):
    before = copy.deepcopy(spec)
    for f in (S.scheme_rows, S.numerics_config, S.slugs):
        assert f(spec) == f(spec)
    first, second = cached.lean_statements(spec), cached.lean_statements(spec)
    assert first == second and plain.render(first) == plain.render(second)
    assert spec == before
    data = SPEC.read_bytes()
    one, two = ([(n, f()) for n, f in S.artifacts(data)] for _ in range(2))
    assert one == two
    manifest = json.loads(dict(one)["MANIFEST.json"])
    assert manifest["spec_sha256"] == hashlib.sha256(data).hexdigest() == S.sha256(data)
    assert manifest["files"] == {n: hashlib.sha256(b).hexdigest() for n, b in one if n != "MANIFEST.json"}
    assert manifest["generator"] == "physverify.spec" and "untrusted" in manifest["label"]
    assert json.loads((OUT / "MANIFEST.json").read_text())["spec_sha256"] == manifest["spec_sha256"]


def test_the_plain_form_keeps_every_token_of_each_statement(spec, reports):
    ours = S.statements_of(S.slugs(spec), S.scheme_rows(spec), [reports[s] for s in S.slugs(spec)])
    for s in ours:
        tree = plain.parse(s["statement"])
        assert plain.lean_tokens(tree) == plain.tokens(s["statement"]), s["theorem"]
        assert not plain.statement(s["statement"])[0].startswith("(no plain form"), s["theorem"]


@pytest.mark.parametrize("lean, shown", [
    ("a - b - c", "a - b - c"),
    ("a - (b - c)", "a - (b - c)"),
    ("a / (b * c)", "a / (b · c)"),
    ("(-1 : ℝ) * x + ((1 : ℝ) / 3)", "-x + 1/3"),
    ("-x ^ (2 : ℕ)", "-x^2"),
    ("((-x) ^ (2 : ℕ))", "(-x)^2"),
    ("((1 : ℝ) - (-1 : ℝ))", "1 - (-1)"),
    ("(Real.sqrt ((q 0) ^ (2 : ℕ)))", "sqrt(q(0)^2)"),
    ("((x)⁻¹ ^ (2 : ℕ))", "x⁻¹^2"),
])
def test_the_plain_form_of_expressions(lean, shown):
    assert plain.show(plain.clean(plain.parse(lean)))[0] == shown
    assert plain.lean_tokens(plain.parse(lean)) == plain.tokens(lean)


def test_the_plain_form_of_a_statement():
    lean = ("¬ (∀ (lam : ℝ), 0 < lam → ∀ q : Fin 1 → ℝ, (fun q : Fin 1 → ℝ => True) q → "
            "(q 0) = (2 : ℝ) ∧ 0 ≤ lam)")
    assert plain.statement(lean) == ["it is not the case that:", "  for all real lam:", "    if 0 < lam",
                                     "    for all states u:", "      then all of:", "        - u = 2",
                                     "        - 0 ≤ lam"]
    assert plain.parse("a → b → c") == ("bin", "→", ("id", "a"), ("bin", "→", ("id", "b"), ("id", "c")))
    assert plain.parse("¬ a ∧ b")[0:2] == ("bin", "∧")
    assert plain.statement("∀ x, (")[0].startswith("(no plain form")


def test_the_plain_form_applies_a_fun_before_renaming_and_never_merges_names():
    """Found in review: a domain `fun q => 0 < q 0` applied to five cell states printed five times 'if 0 < u' (the
    body was renamed before the arguments were put in); a capturing application and two names that strip to one
    must not print alike."""
    dom = "(fun q : Fin 1 → ℝ => 0 < q 0)"
    lean = (f"∀ qm2 qm1 q0 qp1 qp2 : Fin 1 → ℝ, {dom} qm2 → {dom} qm1 → {dom} q0 → {dom} qp1 → {dom} qp2 → "
            "0 ≤ (q0 0)")
    assert plain.statement(lean) == ["for all states u_{j-2}, u_{j-1}, u_j, u_{j+1}, u_{j+2}:", "  if 0 < u_{j-2}",
                                     "  if 0 < u_{j-1}", "  if 0 < u_j", "  if 0 < u_{j+1}", "  if 0 < u_{j+2}",
                                     "  then 0 ≤ u_j"]
    assert plain.statement("∀ y : ℝ, (fun x : ℝ => ∀ y : ℝ, x = y) y") == [
        "for all real y:", "  ((x) ↦ ∀ real y, x = y)(y)"]
    assert plain.statement("∀ lam v_lam : ℝ, 0 ≤ v_lam - lam") == ["for all real lam, v_lam:", "  0 ≤ v_lam - lam"]
    assert plain.statement("∀ v_lam v_w_0 : ℝ, 0 ≤ v_lam * v_w_0") == ["for all real lam, w_0:", "  0 ≤ lam · w_0"]


def test_numerics_config_is_the_binding_normalised(spec):
    got = S.numerics_config(spec)
    assert set(got) == {"code", "solver", "riemann_solver", "scheme", "required", "spec_scheme"}
    assert got["required"] == {"order": 1, "limiters": "none", "efix": True, "cfl_max_le": "1", "dt_variable": False,
                               "cfl_bound": "1", "kernel_language": "Python", "source_split": 0, "bc": ["extrap", "periodic"],
                               "time_integrator": "forward_euler"}
    assert (got["code"], got["solver"], got["riemann_solver"], got["scheme"]) == (
        "clawpack.pyclaw", "ClawSolver1D", "burgers_1D_py", "godunov")
    godunov = S.scheme_rows(spec)[S.slugs(spec).index("godunov")]
    assert got["spec_scheme"] == {k: godunov[k] for k in ("name", "pde", "scheme")}
    assert json.loads((OUT / "numerics_config.json").read_text()) == got

    def with_required(**kw):
        s = copy.deepcopy(spec)
        s["solver_binding"]["required"].update(kw)
        return s
    assert S.numerics_config(with_required(cfl_max_le="2/4", bc=["periodic", "extrap", "periodic"]))["required"][
        "cfl_max_le"] == "1/2"
    for bad in ({"order": True}, {"cfl_max_le": "0"}, {"bc": []}, {"efix": 1}, {"limter": "none"}, {"order": -1},
                {"bc": [""]}, {"kernel_language": " "}, {"cfl_max_le": "2"},      # 2: above Godunov's claimed 1
                {"dt_variable": 0}, {"cfl_bound": "0"}, {"cfl_bound": "2"}):
        with pytest.raises(ValueError):
            S.numerics_config(with_required(**bad))
    s = copy.deepcopy(spec)
    s["solver_binding"]["scheme"] = "roe"
    with pytest.raises(ValueError, match="no scheme of the spec"):
        S.numerics_config(s)


def test_scheme_rows_refuse_what_the_format_does_not_say(spec):
    for change in (lambda s: s["schemes"][0].update(claim={}),                      # a typo'd key
                   lambda s: s["schemes"][0]["claims"].update(shock_speed={}),     # shared and its own
                   lambda s: s["schemes"][1].update(slug=s["schemes"][0]["slug"]),  # two rows, one file
                   lambda s: s.update(format="physverify.spec/2"),
                   # found in review: a shared `scheme` block next to an own `update` changed a verdict
                   lambda s: (s["shared"].update(scheme={"numerical_flux": "u^2"}),
                              s["schemes"][5]["shared"].append("scheme.numerical_flux")),
                   lambda s: s["system"].update(slug="../../schemes")):    # the slug names the output directory
        s = copy.deepcopy(spec)
        change(s)
        with pytest.raises(ValueError):
            S.scheme_rows(s)


def test_the_spec_bytes_refuse_duplicate_keys_and_rounded_decimals(tmp_path, capsys):
    """Found in review: JSON keeps the last of two equal keys, and reads 1.00000000000000001 as the float 1.0, which
    schemes.exact_numbers then reads as 1; both would hand the checker another spec than the one written."""
    assert S.loads(SPEC.read_bytes()) == json.loads(SPEC.read_bytes())
    with pytest.raises(ValueError, match="twice"):
        S.loads(b'{"claims": {"monotone_cfl": "2", "monotone_cfl": "1"}}')
    with pytest.raises(ValueError, match="write it as a string"):
        S.loads(b'{"params": {"scale": 1.00000000000000001}}')
    assert S.loads(b'{"test": {"T": 0.3, "mean": 0.5}}') == {"test": {"T": 0.3, "mean": 0.5}}
    for argv in ([str(SPEC), "--chek"], [str(SPEC), "--out"], [str(SPEC), str(SPEC)]):   # never write on a typo
        assert cli.main(argv) == 2
