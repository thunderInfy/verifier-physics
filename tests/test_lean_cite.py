"""physverify/schemes/lean_cite.py: a check row that cites a Lean theorem is VERIFIED only when the measured Lean
store's registry holds every cited name accepted by the kernel (standard axioms only); the text of the .lean file
is a second guard that never gives VERIFIED alone. No Lean build: the stores here are fake ones in tmp dirs
(conftest.fake_lean_store), except where a test reads the real MAIN_STORE or lean/ tree."""
from __future__ import annotations

import ast
import copy
import importlib.util
import json
import re
from pathlib import Path

import pytest

from conftest import STD_AXIOMS, accepted, fake_lean_store

from physverify import schemes
from physverify.schemes import courant, euler_positivity, lean_cite, maxwell_energy, state_range, sw_lean

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "specs" / "wave-propagation"
PAPER = ROOT / "papers" / "scheme-claims"
ROE = {"burgers-wave-propagation-minmod-roe": "tvd_burgers_minmod", "burgers-wave-propagation-mc-roe": "tvd_burgers_mc"}
ALL = courant.CITED
BURGERS = lambda n: f"PhysVerify.BurgersOrder2.{n}"


@pytest.fixture(scope="module")
def ml():
    spec = importlib.util.spec_from_file_location("measure_lean", PAPER / "measure_lean.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load(name: str) -> dict:
    return json.loads((D / f"{name}.json").read_text())


def harten(name: str) -> dict:
    return next(r for r in schemes.check(load(name))["checks"] if r["check"] == "tvd_harten")


def fake_lean(tmp_path, names, extra="") -> Path:
    p = tmp_path / "BurgersOrder2.lean"
    p.write_text("".join(f"theorem {x} : True := trivial\n" for x in names) + extra)
    return p


# ---------------------------------------------------------------- the hook: VERIFIED only on the store's word

@pytest.mark.parametrize("name", list(ROE))
def test_accepted_in_the_store_verifies(name, monkeypatch, tmp_path):
    monkeypatch.setattr(courant, "LEAN_FILE", fake_lean(tmp_path, ALL))
    store = fake_lean_store(monkeypatch, tmp_path, accepted(*ALL))
    r = harten(name)
    assert r["status"] == "VERIFIED", r["detail"]
    assert r["witness"] == {"lean theorem": ROE[name], "rests on": list(courant.SUPPORT), "measured store": store.name}
    assert store.name in r["detail"] and "accepted by the kernel" in r["detail"]


def _variants():
    """(what, citations) for a store that must not give VERIFIED: one name is missing, rejected, an error, a
    timeout, accepted beside sorryAx, without a list of axioms, or under another full name; no citations block."""
    full = accepted(*ALL)
    out = [("no citations block", None)]
    for n in (*ROE.values(), *courant.SUPPORT):
        out.append((f"{n} missing", {k: v for k, v in full.items() if k != n}))
    for status in ("rejected", "error", "timeout"):
        out.append((f"burgers_coeff_bounds {status}", {**full, "burgers_coeff_bounds": {
            **full["burgers_coeff_bounds"], "status": status}}))
    out.append(("sorryAx", {**full, "burgers_coeff_bounds": {**full["burgers_coeff_bounds"],
                                                              "axioms": STD_AXIOMS + ["sorryAx"]}}))
    out.append(("no axioms", {**full, "burgersStep_form": {"theorem": "burgersStep_form", "status": "accepted"}}))
    out.append(("another full name", {**full, "tvd_burgers_minmod": {**full["tvd_burgers_minmod"],
                                                                      "theorem": "Elsewhere.tvd_burgers_minmod"},
                                      "tvd_burgers_mc": {**full["tvd_burgers_mc"], "theorem": "Elsewhere.tvd_burgers_mc"}}))
    return out


@pytest.mark.parametrize("what,citations", _variants(), ids=[w for w, _ in _variants()])
def test_text_check_passes_but_the_store_does_not_hold_it_accepted(what, citations, monkeypatch, tmp_path):
    """The REQUIRED negative pin: the file declares every name with no sorry (the text check passes), but the
    store's registry citations miss a name, or do not hold it accepted on the standard axioms under the name the
    file declares: UNKNOWN, with a reason that names the store (and the name, where one is at fault)."""
    lean = fake_lean(tmp_path, ALL)
    monkeypatch.setattr(courant, "LEAN_FILE", lean)
    assert lean_cite.text_problem(ALL, lean) is None
    store = fake_lean_store(monkeypatch, tmp_path, copy.deepcopy(citations))
    bad = set(ALL) if citations is None else {n for n in ALL if citations.get(n) != accepted(*ALL)[n]}
    hit = 0
    for name, theorem in ROE.items():
        r = harten(name)
        claims = {c["claim"]: c["verdict"] for c in schemes.check(load(name))["claims"]}
        if not bad & {theorem, *courant.SUPPORT}:            # the other flux's theorem: this row does not cite it
            assert r["status"] == "VERIFIED" and claims["tvd_under_cfl"] == "VERIFIED", (what, r["detail"])
            continue
        hit += 1
        assert r["status"] == "UNKNOWN" and r["detail"].startswith(courant.AWAITS), (what, r["detail"])
        assert store.name in r["detail"], r["detail"]
        assert claims["tvd_under_cfl"] == "UNKNOWN"
        if citations is not None:
            assert any(n in r["detail"] for n in bad), r["detail"]
    assert hit


def test_the_real_file_passes_the_text_check_and_still_needs_the_store(monkeypatch, tmp_path):
    """The same pin on lean/PhysVerify/BurgersOrder2.lean itself: it passes the text check, yet a store without
    citations, or with a name rejected, leaves both rows UNKNOWN; held accepted under the file's full names, they
    are VERIFIED."""
    assert lean_cite.text_problem(ALL, courant.LEAN_FILE) is None
    full = accepted(*ALL, full=BURGERS)
    for citations in (None, {}, {**full, "burgers_coeff_bounds": {**full["burgers_coeff_bounds"], "status": "rejected"}},
                      accepted(*ALL)):                                   # bare names: not the file's full names
        fake_lean_store(monkeypatch, tmp_path, citations)
        assert {harten(n)["status"] for n in ROE} == {"UNKNOWN"}, citations
    fake_lean_store(monkeypatch, tmp_path, full)
    assert {harten(n)["status"] for n in ROE} == {"VERIFIED"}


@pytest.mark.parametrize("what", ["a theorem missing", "a lemma missing", "sorry", "admit", "axiom", "no file",
                                  "declared twice"])
def test_text_check_fails_while_the_store_holds_it_accepted(what, monkeypatch, tmp_path):
    names, extra = list(ALL), ""
    if what == "a theorem missing":
        names.remove("tvd_burgers_minmod")
        names.remove("tvd_burgers_mc")
    elif what == "a lemma missing":
        names.remove("burgers_coeff_bounds")
    elif what in ("sorry", "admit", "axiom"):
        extra = f"-- {what}\n"
    elif what == "declared twice":
        extra = "namespace Other\ntheorem burgersStep_form : True := trivial\nend Other\n"
    lean = fake_lean(tmp_path, names, extra)
    if what == "no file":
        lean.unlink()
    monkeypatch.setattr(courant, "LEAN_FILE", lean)
    fake_lean_store(monkeypatch, tmp_path, accepted(*ALL))
    for name in ROE:
        r = harten(name)
        assert r["status"] == "UNKNOWN", (what, r["detail"])
    assert lean_cite.kernel_checked(ALL, lean)[0] is None


def test_broken_and_other_specs_are_never_verified(monkeypatch, tmp_path):
    """With everything accepted: the broken efix-off specs, the efix-on twin, a range beyond the theorem's and
    another flux stay off VERIFIED (the Roe specs other than the two pinned fluxes never reach the store)."""
    monkeypatch.setattr(courant, "LEAN_FILE", fake_lean(tmp_path, ALL))
    fake_lean_store(monkeypatch, tmp_path, accepted(*ALL))
    for p in sorted(D.glob("broken-*.json")):
        r = next(x for x in schemes.check(json.loads(p.read_text()))["checks"] if x["check"] == "tvd_harten")
        assert r["status"] != "VERIFIED", p.name
    spec = load("burgers-wave-propagation-minmod-roe")
    wide = copy.deepcopy(spec)
    wide["claims"]["tvd_cfl"] = ["0", "1"]
    other = copy.deepcopy(spec)
    other["scheme"]["numerical_flux"] += " + 0*uLL + (uR - uL)/1000"
    for s in (wide, other):
        assert next(x for x in schemes.check(s)["checks"] if x["check"] == "tvd_harten")["status"] == "UNKNOWN"


def test_a_missing_store_file_is_unknown(monkeypatch, tmp_path):
    monkeypatch.setattr(courant, "LEAN_FILE", fake_lean(tmp_path, ALL))
    store = fake_lean_store(monkeypatch, tmp_path, accepted(*ALL))
    store.unlink()
    r = harten("burgers-wave-propagation-minmod-roe")
    assert r["status"] == "UNKNOWN" and f"the measured Lean store {store.name} does not exist" in r["detail"]


# ---------------------------------------------------------------- reading declarations; the registry's names

def test_declarations_reads_lemmas_indentation_prefixes_and_namespaces():
    text = ("namespace A\nlemma l1 : True := trivial\n  theorem t1 : True := trivial\n@[simp] theorem t2 : True := "
            "trivial\nprivate lemma p1 : True := trivial\nnamespace B\nprotected theorem t3 (x : Nat) : x = x := rfl\n"
            "end B\nsection S\ntheorem t4 {x : Nat} : x = x := rfl\nend S\nend A\ntheorem t5 : True := trivial\n"
            "-- theorem not_one : True\n")
    assert lean_cite.declarations(text) == {"l1": ["A.l1"], "t1": ["A.t1"], "t2": ["A.t2"], "p1": ["A.p1"],
                                           "t3": ["A.B.t3"], "t4": ["A.t4"], "t5": ["t5"]}


def test_citation_theorems_resolve_the_cited_names_over_lean(ml):
    """Every name courant.py cites is declared once in lean/PhysVerify, under PhysVerify.BurgersOrder2 (two of
    them with `lemma`, which measure_lean._full_names does not read)."""
    got = ml.citation_theorems()
    assert {k: got[k] for k in courant.CITED} == {n: BURGERS(n) for n in courant.CITED}
    assert set(got) <= set(lean_cite.cited_names())
    src = courant.LEAN_FILE.read_text()
    assert re.search(r"^lemma burgers_coeff_bounds\b", src, re.M) and "burgers_coeff_bounds" not in ml._full_names(src)


def test_a_cited_name_absent_is_left_out_and_one_declared_twice_is_an_error(ml, monkeypatch, tmp_path):
    lean = tmp_path / "lean" / "PhysVerify"
    lean.mkdir(parents=True)
    (lean / "A.lean").write_text("namespace A\nlemma burgersStep_form : True := trivial\nend A\n")
    monkeypatch.setattr(ml, "ROOT", tmp_path)
    assert ml.citation_theorems() == {"burgersStep_form": "A.burgersStep_form"}
    (lean / "B.lean").write_text("namespace B\ntheorem burgersStep_form : True := trivial\nend B\n")
    with pytest.raises(ValueError, match="burgersStep_form is declared as A.burgersStep_form, B.burgersStep_form"):
        ml.citation_theorems()


def test_released_citations_and_exact_verdicts(ml):
    """Pin the release independently of the hooks' lists and of the store-dependent verdict tables."""
    expected = {n: BURGERS(n) for n in ("tvd_burgers_minmod", "tvd_burgers_mc", "burgersStep_form",
                                       "burgers_coeff_bounds", "tvd_burgers_limiter_meaning")}
    expected.update({n: f"PhysVerify.ShallowWaterHLL.{n}" for n in
                     ("pyclaw_hll_depth_pos", "hll_depth_pos", "hll_speed_le_state")})
    expected.update({n: f"BurgersRange.{n}" for n in
                     ("euler_range", "euler_range_iff", "rk3_range", "rk3_range_written", "rk2_range", "rk2_range_written",
                      "rk2_step_limit", "rk3_step_limit")})
    expected.update({n: f"EulerPositivity.{n}" for n in ("positive_iff_real", "sufficient")})
    expected.update({n: f"MaxwellEnergy.{n}" for n in ("energy_iff", "nonincreasing", "ssp_rk2", "ssp_rk3")})
    assert set(lean_cite.cited_names()) == set(expected)
    assert ml.citation_theorems() == expected
    store = lean_cite._store_path()
    registry = json.loads(store.read_text())["registry"]
    assert registry["exit"] == 0 and registry["citations"].keys() == expected.keys()
    for name, full in expected.items():
        entry = registry["citations"][name]
        assert (entry["theorem"], entry["status"]) == (full, "accepted")
        assert set(entry["axioms"]) <= set(STD_AXIOMS), name

    hll = ROOT / "specs/shallow-water/shallow-water-hll-order1.json"
    for path, claim, check in ((hll, "positive_depth_under_cfl", "depth_positivity_exact"),
                               (D / "burgers-wave-propagation-minmod-roe.json", "tvd_under_cfl", "tvd_harten"),
                               (D / "burgers-wave-propagation-mc-roe.json", "tvd_under_cfl", "tvd_harten"),
                               (ROOT / "specs/burgers-range/burgers-range-euler.json", "ssp_preserves", "ssp"),
                               (ROOT / "specs/burgers-range/burgers-range-ssprk33.json", "ssp_preserves", "ssp"),
                               (ROOT / "specs/euler-positivity/euler-rusanov-cfl-1.json",
                                "positive_density_pressure_under_cfl", "euler_positivity"),
                               (ROOT / "specs/maxwell-energy/maxwell-rusanov-cfl-1.json",
                                "em_energy_nonincreasing_under_cfl", "maxwell_energy"),
                               (ROOT / "specs/maxwell-energy/maxwell-rusanov-ssprk33-cfl-1.json",
                                "em_energy_nonincreasing_under_cfl", "maxwell_energy")):
        result = schemes.check(schemes.load(path))
        [c] = [c for c in result["claims"] if c["claim"] == claim]
        [row] = [r for r in result["checks"] if r["check"] == check]
        assert (c["verdict"], c["guarantee"]) == ("VERIFIED", "exact"), path
        assert row["status"] == "VERIFIED" and row["witness"]["measured store"] == store.name, path
        assert row["guarantee"] == lean_cite.CITED_EXACT, path


def test_the_meaning_part_of_the_registry_is_byte_identical(ml):
    """Citations are appended to registry.lean; the meaning theorems' lines are the ones the measured store's
    registry printed, in the same order (meaning_theorems still reads _full_names, unchanged)."""
    store = json.loads(lean_cite._store_path().read_text())
    measured = ml._registry_text(t["theorem"] for t in store["registry"]["theorems"].values())
    assert ml._registry_text(ml.meaning_theorems().values()) == measured
    src = ml.registry_source()
    assert src.startswith(measured)
    assert src[len(measured):] == "".join(f"#print axioms {n}\n" for n in ml.citation_theorems().values())


def test_every_citing_module_is_listed_and_cites_only_its_cited_names():
    """A module of physverify/ that calls lean_cite is in lean_cite.CITING and exports CITED (so the registry
    prints its names); courant.py's hook passes its theorem and SUPPORT, sw_lean.py's its CITED,
    state_range.py's the theorems of the method and the one on its limit, euler_positivity.py's its CITED,
    maxwell_energy.py's the theorems of the stepper, and none keeps a text search of its own."""
    users = sorted(".".join(p.relative_to(ROOT).with_suffix("").parts) for p in (ROOT / "physverify").rglob("*.py")
                   if p.name != "lean_cite.py" and "lean_cite" in p.read_text())
    assert users == sorted(lean_cite.CITING)
    assert set(courant.CITED) == {t for t, _ in courant.THEOREMS.values()} | set(courant.SUPPORT)
    assert sw_lean.CITED == (sw_lean.THEOREM, *sw_lean.SUPPORT)
    assert set(state_range.CITED) == {t for ts in state_range.THEOREMS.values() for t in ts} | set(state_range.LIMIT.values())
    assert set(lean_cite.cited_names()) == (set(courant.CITED) | set(sw_lean.CITED) | set(state_range.CITED)
                                             | set(euler_positivity.CITED) | set(maxwell_energy.CITED))
    for mod, arg in ((courant, "(name, *SUPPORT)"), (sw_lean, "CITED"), (euler_positivity, "CITED"),
                     (maxwell_energy, "THEOREMS[stepper]"),
                     (state_range, "(*names, LIMIT[method])")):
        calls = [n for n in ast.walk(ast.parse(Path(mod.__file__).read_text()))
                 if isinstance(n, ast.Call) and getattr(n.func, "attr", None) == "kernel_checked"]
        assert [ast.unparse(c.args[0]) for c in calls] == [arg], mod.__name__
    assert not re.search(r"\(theorem\|lemma\)|sorry\|admit", Path(sw_lean.__file__).read_text())


# ---------------------------------------------------------------- freshness

def test_a_lean_edit_cannot_leave_cited_rows_verified_on_a_stale_store(ml):
    """Why a stale MAIN_STORE cannot keep a cited row VERIFIED after an edit under lean/:
    1. the hook reads the store paper_numbers.MAIN_STORE names (convergence.store_path);
    2. that store's key includes the git tree id of lean/ (measure_lean.KEY_PATHS), and every cited file is under
       lean/;
    3. tests/test_paper_numbers.py::test_the_store_on_main_is_carried_to_the_code_at_hand requires MAIN_STORE's key
       to equal the key of HEAD; it is not skipped, and test_paper_numbers.py is in the merge gate's suite (the CI
       shards cover every test file but tests/test_lean.py);
    4. `carry` refuses a changed lean/ tree and a changed list of cited names, so only a real run, whose
       `registry` + `ingest-registry` re-reads the cited theorems' axioms, gives main a store with the new key.
    So after a lean/ edit either the gate fails or MAIN_STORE's citations are those of a run on that lean/ tree."""
    pn_src = (PAPER / "paper_numbers.py").read_text()
    name = re.search(r'^MAIN_STORE\s*=.*?"(lean_measured_\w+\.json)"', pn_src, re.M)[1]
    assert lean_cite._store_path().name == name
    assert "lean" in ml.KEY_PATHS
    assert courant.LEAN_FILE.is_relative_to(ROOT / "lean") and sw_lean.LEAN_FILE.is_relative_to(ROOT / "lean")
    assert euler_positivity.LEAN_FILE.is_relative_to(ROOT / "lean")
    assert maxwell_energy.LEAN_FILE.is_relative_to(ROOT / "lean")
    tests = ast.parse((ROOT / "tests" / "test_paper_numbers.py").read_text())
    fn = next(n for n in tests.body if isinstance(n, ast.FunctionDef)
              and n.name == "test_the_store_on_main_is_carried_to_the_code_at_hand")
    assert not fn.decorator_list and "skip" not in ast.unparse(fn)
    assert 'store["key"] == ml.lean_key()' in ast.unparse(fn).replace("'", '"')
    wf = (ROOT / ".github" / "workflows" / "tests.yml").read_text()
    assert "--ignore=tests/test_lean.py" in wf and "ci_shards.py --shards 4 --check" in wf
    key = {"lean_toolchain": "t", "mathlib_rev": "m", "trees": {"lean": "1" * 40}}
    old = {"key": key, "specs": {}, "theorems": {}, "commit": "a" * 40, "file_commit": "a" * 40,
           "registry": {"theorems": {}, "citations": {"x": {"theorem": "X.x", "axioms": STD_AXIOMS,
                                                            "status": "accepted"}}}}
    lean_moved = {**key, "trees": {"lean": "9" * 40}}
    for k, cited, what in ((lean_moved, {"x": "X.x"}, "lean/ tree"), (key, {"x": "X.x", "y": "Y.y"}, "registry citations")):
        new, problems = ml.carry_store(old, "lean_measured_aaaaaaa.json", k, "b" * 40, [], {}, "2026-12-18", cited)
        assert new is None and any(p.startswith(what) for p in problems), problems
