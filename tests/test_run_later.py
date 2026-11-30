"""The scorer of the later readings (benchmark/run_later.py): its refusals on synthetic git histories, one
end-to-end run at the real pin on a synthetic set made of a few items of outside set 3 (already scored) with
synthetic readings and specs, the results page as the rendering of the verdict files, the scoring rule against
v3's stored verdict files, and the two pin files. No item of outside set 4 is opened here (one sha256 of its
items file is compared), and no reading of either later reading exists or is made."""

import copy
import hashlib
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "benchmark"


def _load(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


L = _load("run_later_under_test", BENCH / "run_later.py")
R = _load("run_v3_beside_later", BENCH / "outside_v3" / "run_v3.py")
PIN = "dbcf669ff824acfeb90a216455cb9177e3748dd7"
SET = "benchmark/setx"
# set-3 items (scored long ago): ids and expected values only; the synthetic readings below do not read them
IDS = ["ranocha_etal_2020_rrk_entropy:03", "ranocha_etal_2020_rrk_entropy:04", "ranocha_etal_2020_rrk_entropy:13",
       "osher_chakravarthy_1983_entropy:01", "yee_1989_tvd_tm:01", "yee_1989_tvd_tm:02",
       "jiang_shu_1993_dg_cell_entropy:02", "osher_chakravarthy_1983_entropy:06"]
A, B, C, D, E, F, G, H = IDS


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def have_pin() -> bool:
    return subprocess.run(["git", "cat-file", "-e", PIN + "^{commit}"], cwd=ROOT, capture_output=True).returncode == 0


needs_pin = pytest.mark.skipif(not have_pin(), reason="the pin commit is not in this checkout (shallow clone)")


# ---------------------------------------------------------------- synthetic readings and specs

def claim(**over) -> dict:
    """A schema-valid layer-A claim: the upwind scheme is l2-stable under a printed CFL bound (layer-B row B19)."""
    c = {"scope": "instance", "class_family": "linear_scheme", "instance_name": "upwind",
         "class_params": {"time": "explicit", "problem": "linear_advection", "dimension": 1},
         "property": "stability", "property_params": {"sense": "l2"},
         "quantifier": {"scheme": "single", "cfl": "universal_range", "params": "none", "data": "universal"},
         "polarity": "positive", "direction": "sufficient", "hypotheses": ["cfl_bound"], "alternative": [],
         "sub_checks": []}
    return {**c, **over}


CLASS = dict(scope="class", class_family="conservative_scheme", instance_name=None,
             class_params={"time": "explicit", "problem": "scalar_conservation_law", "dimension": 1, "points": 3},
             property="tvd", property_params={},
             quantifier={"scheme": "universal", "cfl": "universal_range", "params": "none", "data": "universal"},
             hypotheses=["cfl_bound", "premise:monotone"])
EXISTS = dict(scope="class", class_family="general_scheme", instance_name=None,
              class_params={"time": "unspecified", "problem": "scalar_conservation_law", "dimension": 1},
              property="tvd", property_params={}, direction="none", hypotheses=["unstated:cfl"],
              quantifier={"scheme": "existential", "cfl": "unstated", "params": "none", "data": "universal"})
# layer-B row B09: a kind of the reconstruction layer, which runs through reconstruction.check
WENO = dict(class_family="weno", instance_name="weno_js",
            class_params={"time": "unspecified", "problem": "scalar_conservation_law", "dimension": 1},
            property="order_of_accuracy",
            property_params={"order": 3, "bound": "at_least", "in": "space", "norm": "unspecified", "region": "smooth"},
            quantifier={"scheme": "single", "cfl": "not_applicable", "params": "none", "data": "restricted"},
            hypotheses=["smooth_solution"])
POLICY_SHA = sha((BENCH / "READING_POLICY.md").read_bytes())


def readings(second: bool = False) -> dict:
    items = [{"id": A, "claims": [claim(**CLASS)]},
             {"id": B, "claims": [claim(), claim(property="positivity", property_params={})][:1 if second else 2]},
             {"id": C, "claims": [claim(polarity="negative")]},
             {"id": D, "claims": [claim(**CLASS)]},
             {"id": E, "reason": "not-checkable", "note": "synthetic"},
             {"id": F, "claims": [claim(**EXISTS), claim()]},
             {"id": G, "claims": [claim()]},
             {"id": H, "claims": [claim(**WENO)]}]
    return {"policy_sha256": POLICY_SHA, "reader": "reader", "items": items}


WENO3 = json.loads((BENCH / "reconstruction" / "weno3-js-fd.json").read_text())
UPWIND = json.loads((BENCH / "outside" / "specs" / "upwind-advection.json").read_text())
SPECS = {"class": json.loads((BENCH / "outside_v3" / "specs" / "three-point-monotone-flux-class.json").read_text()),
         "upwind": UPWIND,
         # the same scheme with a positivity range no committed spec has: its Lean theorem is in no store
         "upwind-half": {**UPWIND, "claims": {**UPWIND["claims"], "positive_cfl": ["0", "1/2"]}},
         "upwind-wide": {**UPWIND, "scheme": {"numerical_flux": "a*uL +"}, "claims": {"von_neumann_cfl": ["0", "2"]}},
         "broken": {**UPWIND, "pde": {"flux": "a*(u"}},
         "weno3": {**WENO3, "claims": WENO3["claims"][:1]}}
WIDE_REPAIRED = {**UPWIND, "claims": {"von_neumann_cfl": ["0", "2"]}}
STABLE, POSITIVE, TVD_CLASS = "von_neumann_stable_under_cfl", "positive_under_cfl", "tvd_monotone_class"
ORDER = "reconstruction_order_p"


def entry(i, c, kind, spec=None, reason=None, fields=L.FIELDS, narrows=False, narrowed=(), text="") -> dict:
    if reason:
        return {"id": i, "claim": c, "kind": kind, "reason": reason}
    return {"id": i, "claim": c, "kind": kind, "spec": spec, "fields": list(fields), "narrows": narrows,
            "narrowing": text or ("fixes " + ", ".join(narrowed) if narrows else ""), "narrowed": list(narrowed)}


def bundle(root: Path, reader: str = "r1") -> dict:
    return {"reader": reader, "readings_sha256": sha((root / f"{SET}/readings_{reader}.json").read_bytes()),
            "entries": [entry(A, 0, TVD_CLASS, "class"),
                        entry(B, 0, STABLE, "upwind", narrows=True, narrowed=["other:speed a"]),
                        entry(B, 1, POSITIVE, "upwind-half"),
                        entry(C, 0, STABLE, "upwind-wide", fields=["alone"]),
                        entry(D, 0, TVD_CLASS, "class", narrows=True, narrowed=["cfl"]),
                        entry(F, 1, STABLE, reason="no-formula-in-item"),
                        entry(G, 0, STABLE, "broken"),
                        entry(H, 0, ORDER, "weno3")],
            "specs": copy.deepcopy(SPECS)}


# ---------------------------------------------------------------- a synthetic repository

def sh(root: Path, *args: str) -> str:
    cmd = ["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *args]
    return subprocess.run(cmd, cwd=root, check=True, capture_output=True, text=True).stdout.strip()


def commit(root: Path, msg: str) -> None:
    sh(root, "add", "-A")
    sh(root, "commit", "-q", "--no-verify", "-m", msg)


def put(root: Path, rel: str, value) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(value if isinstance(value, str) else json.dumps(value, indent=1) + "\n")


def pin_of(root: Path) -> dict:
    return json.loads((root / SET / "LATER_PIN.json").read_text())


READER_FILES = ["benchmark/READING_POLICY.md", "benchmark/reading_schema.py", f"{SET}/view.jsonl"]


def new_repo(root: Path) -> Path:
    """The files that exist before a reader: the policy, the validator, layer B, the items, the view, the brief,
    the hash list and the pin file, in one commit."""
    root.mkdir()
    sh(root, "init", "-q", "-b", "main")
    for rel in ("benchmark/READING_POLICY.md", "benchmark/reading_schema.py", "benchmark/reading_layer_b.py",
                "physverify/claimkinds.py"):
        put(root, rel, (ROOT / rel).read_text())
    its = {json.loads(r)["id"]: r for r in (BENCH / "outside_v3" / "items.jsonl").read_text().splitlines()}
    put(root, f"{SET}/items.jsonl", "".join(its[i] + "\n" for i in IDS))
    put(root, f"{SET}/view.jsonl", "".join(json.dumps({"id": i, "sentence": "synthetic", "scheme": "", "hypotheses": [],
                                                       "location": ""}) + "\n" for i in IDS))
    put(root, f"{SET}/known_false.jsonl", "")
    put(root, f"{SET}/brief.md", "Read the items.\n")
    hashed = [*READER_FILES, f"{SET}/brief.md", "benchmark/reading_layer_b.py", "physverify/claimkinds.py",
              f"{SET}/items.jsonl"]
    put(root, "benchmark/PREREG.md", "<!-- later-readings-hashes:begin -->\n" + "".join(
        f"- reader `{p}` `{sha((root / p).read_bytes())}`\n" for p in hashed) + "<!-- later-readings-hashes:end -->\n")
    real = L.load_pin(BENCH / "later_readings" / "V4_PIN.md")
    put(root, f"{SET}/LATER_PIN.json", {
        **{k: real[k] for k in ("checker_commit", "lean_toolchain", "mathlib_rev", "lean_store", "lean_store_key",
                                "lean_store_carried")},
        "set": "setx", "items": f"{SET}/items.jsonl", "view": f"{SET}/view.jsonl",
        "known_false": f"{SET}/known_false.jsonl", "policy": "benchmark/READING_POLICY.md",
        "readers": {"r1": f"{SET}/readings_r1.json", "r2": f"{SET}/readings_r2.json"}, "primary": "r1",
        "reader_files": READER_FILES, "reader_brief": f"{SET}/brief.md",
        "frozen_files": ["benchmark/reading_layer_b.py", "physverify/claimkinds.py"],
        "hashes_in": "benchmark/PREREG.md", "void": f"{SET}/VOID",
        "specs": {"r1": f"{SET}/specs_r1.json", "r2": f"{SET}/specs_r2.json"},
        "specs_repaired": {"r1": f"{SET}/specs_r1_repaired.json", "r2": f"{SET}/specs_r2_repaired.json"},
        "validation": {"r1": f"{SET}/specs_r1_validation.json", "r2": f"{SET}/specs_r2_validation.json"},
        "verdicts": {"r1": f"{SET}/verdicts_r1.json", "r2": f"{SET}/verdicts_r2.json"},
        "results": f"{SET}/RESULTS.md"})
    commit(root, "the set and its pin")
    return root


def deliver(root: Path, rel: str, value, reader_session: bool = False, **over) -> None:
    """A sealed session's output with its manifest, in one commit."""
    put(root, rel, value)
    m = {"output_sha256": sha((root / rel).read_bytes()), "model": "m", "effort": "e", "tool_calls": 3,
         "tool_calls_naming_outside_paths": 0, "files": []}
    if reader_session:
        m["files"] = [{"from": "main", "path": "/work/" + p, "sha256": sha((root / p).read_bytes())} for p in READER_FILES]
        m["prompt_sha256"] = sha((root / SET / "brief.md").read_bytes())
    put(root, rel + ".clean.json", {**m, **over})
    commit(root, f"delivered {Path(rel).name}")


def with_readings(root: Path, r1=None, r2=None) -> Path:
    new_repo(root)
    deliver(root, f"{SET}/readings_r1.json", r1 or readings(), reader_session=True)
    deliver(root, f"{SET}/readings_r2.json", r2 or readings(second=True), reader_session=True)
    return root


def with_specs(root: Path, change=None) -> Path:
    with_readings(root)
    b = bundle(root)
    if change:
        change(b)
    deliver(root, f"{SET}/specs_r1.json", b)
    return root


def validation(root: Path, **status) -> dict:
    return {"set": "setx", "reader": "r1", "specs_sha256": sha((root / SET / "specs_r1.json").read_bytes()),
            "specs": {**{n: L.OK for n in SPECS}, "upwind-wide": "error: x", "broken": "error: y", **status}}


def repair(root: Path, specs: dict) -> dict:
    return {"reader": "r1", "repairs_sha256": sha((root / SET / "specs_r1.json").read_bytes()),
            "validation_sha256": sha((root / SET / "specs_r1_validation.json").read_bytes()), "specs": specs}


def check(root: Path, stage: str = "check", reader=None) -> dict:
    return L.checks(root, root / SET, pin_of(root), stage, reader)


# ---------------------------------------------------------------- the synthetic inputs are valid

def test_the_synthetic_readings_pass_the_frozen_validator_and_hit_the_layer_b_rows_meant():
    for second in (False, True):
        assert L.schema.validate_file(readings(second), IDS) == []
    kinds = {k: b["kind"] for k, b in L.candidates(readings()).items()}
    assert kinds == {(A, 0): TVD_CLASS, (B, 0): STABLE, (B, 1): POSITIVE, (C, 0): STABLE, (D, 0): TVD_CLASS,
                     (F, 0): "class_kind_missing", (F, 1): STABLE, (G, 0): STABLE, (H, 0): ORDER}


def test_readings_in_order_pass_and_without_specs_the_check_stops_there(tmp_path):
    got = check(with_readings(tmp_path / "r"))
    assert set(got["readings"]) == {"r1", "r2"} and got["bundles"] == {}
    with pytest.raises(L.Refusal, match="no specs bundle"):
        check(tmp_path / "r", "run")


# ---------------------------------------------------------------- point 3: order, manifests, VOID

def test_refuses_a_pin_file_committed_after_a_readings_file(tmp_path):
    root = with_readings(tmp_path / "r")
    put(root, f"{SET}/LATER_PIN.json", {**pin_of(root), "lean_store_carried": "edited later"})
    commit(root, "the pin, edited after the readers delivered")
    with pytest.raises(L.Refusal, match="the pin file was not committed before the readings file"):
        check(root)


def test_refuses_a_pin_file_that_differs_on_disk(tmp_path):
    root = with_readings(tmp_path / "r")
    put(root, f"{SET}/LATER_PIN.json", {**pin_of(root), "checker_commit": "0" * 40})
    with pytest.raises(L.Refusal, match="differs on disk"):
        check(root)


def test_refuses_readings_without_a_manifest_or_with_another_hash(tmp_path):
    root = with_readings(tmp_path / "r")
    man = f"{SET}/readings_r2.json.clean.json"
    m = json.loads((root / man).read_text())
    put(root, man, {**m, "output_sha256": "0" * 64})
    commit(root, "manifest changed")
    with pytest.raises(L.Refusal, match="reader r2.*its sha256 is not the one its manifest records"):
        check(root)
    sh(root, "rm", "-q", man)
    commit(root, "manifest removed")
    with pytest.raises(L.Refusal, match="has no committed manifest"):
        check(root)


def test_refuses_a_reading_edited_after_delivery(tmp_path):
    root = with_readings(tmp_path / "r")
    r = readings()
    r["items"][4]["note"] = "edited"
    deliver(root, f"{SET}/readings_r1.json", r, reader_session=True)        # the manifest follows the edit
    with pytest.raises(L.Refusal, match="was edited after the commit that added it"):
        check(root)


@pytest.mark.parametrize("change, message", [
    (lambda m: m["files"].append({"path": "/work/benchmark/reading_layer_b.py", "sha256": "0" * 64}),
     "the session was given .*reading_layer_b.py.*the allowed list is"),
    (lambda m: m["files"].pop(), "the allowed list is"),
    (lambda m: m["files"][0].update(sha256="0" * 64), "READING_POLICY.md does not have the recorded sha256"),
    (lambda m: m.update(prompt_sha256="0" * 64), "prompt does not have the recorded sha256 of the brief"),
])
def test_refuses_a_session_given_anything_but_the_allowed_files(tmp_path, change, message):
    root = with_readings(tmp_path / "r")
    man = f"{SET}/readings_r1.json.clean.json"
    m = json.loads((root / man).read_text())
    change(m)
    put(root, man, m)
    commit(root, "manifest")
    with pytest.raises(L.Refusal, match=message):
        check(root)


def test_refuses_a_file_a_reader_was_shown_that_changed(tmp_path):
    root = with_readings(tmp_path / "r")
    put(root, "benchmark/READING_POLICY.md", (root / "benchmark/READING_POLICY.md").read_text() + "\n")
    with pytest.raises(L.Refusal, match="READING_POLICY.md does not have the sha256 recorded"):
        check(root)


def test_a_voided_readings_file_is_refused_never_scored(tmp_path):
    root = with_readings(tmp_path / "r")
    put(root, f"{SET}/VOID", f"# voided by the audit\n{sha((root / SET / 'readings_r2.json').read_bytes())} a URL\n")
    with pytest.raises(L.Refusal, match="reader r2: the readings file .* is VOID; it is never scored"):
        check(root)
    with pytest.raises(L.Refusal, match="is VOID"):
        L.run(root, root / SET)
    assert not (root / SET / "verdicts_r1.json").exists()


# ---------------------------------------------------------------- point 6: the quantifier

def test_a_reading_without_the_quantifier_fails_with_the_item_id(tmp_path):
    r = readings()
    del r["items"][2]["claims"][0]["quantifier"]
    root = with_readings(tmp_path / "a", r1=r)
    with pytest.raises(L.Refusal, match=f"{C} claim 0: no quantifier on record"):
        check(root)
    r = readings()
    r["items"][1]["claims"][1]["quantifier"].pop("cfl")
    assert L.quantifier_errors(r) == [f"{B} claim 1: no quantifier on record (the slots ['scheme', 'cfl', 'params', "
                                      "'data'], each from its closed list)"]
    assert L.quantifier_errors(readings()) == []


def test_the_narrowing_rule_takes_the_readers_quantifier_slot_by_slot():
    c = claim(**CLASS)
    got = L.narrowed_list(c, {"narrowed": ["scheme", "cfl", "other:flux"]})
    assert [(x["param"], x["quantifier"]) for x in got] == [
        ("quantifier.scheme", "universal"), ("quantifier.cfl", "universal"), ("other:flux", None)]
    c["quantifier"] = {"scheme": "single", "cfl": "existential_bound", "params": "listed", "data": "specific"}
    got = L.narrowed_list(c, {"narrowed": ["scheme", "cfl", "params", "data"]})
    assert [x["quantifier"] for x in got] == [None, "existential", "universal", None]
    # every value of every slot is either mapped or, on purpose, no quantifier on record
    for slot, values in L.schema.QUANTIFIER.items():
        assert set(L.QUANT[slot]) <= set(values)


# ---------------------------------------------------------------- points 10 and 11: the specs bundle

def test_specs_in_order_pass(tmp_path):
    got = check(with_specs(tmp_path / "r"))
    assert set(got["bundles"]) == {"r1"}


def test_a_bundle_for_the_second_reader_is_optional_and_validated_on_its_own(tmp_path):
    root = with_specs(tmp_path / "r")
    put(root, f"{SET}/specs_r1_validation.json", validation(root))
    commit(root, "validation of r1's specs")
    b = bundle(root, "r2")
    b["entries"] = [e for e in b["entries"] if (e["id"], e["claim"]) != (B, 1)]         # r2 gave B one claim
    deliver(root, f"{SET}/specs_r2.json", b)
    assert set(check(root)["bundles"]) == {"r1", "r2"}
    assert set(check(root, "validate", "r2")["bundles"]) == {"r1", "r2"}                # r1's is already validated
    with pytest.raises(L.Refusal, match="the specs are validated once"):
        check(root, "validate", "r1")
    with pytest.raises(L.Refusal, match="reader r2: no committed validation file"):
        check(root, "run")


def test_refuses_specs_committed_before_both_readings(tmp_path):
    root = new_repo(tmp_path / "r")
    deliver(root, f"{SET}/readings_r1.json", readings(), reader_session=True)
    deliver(root, f"{SET}/specs_r1.json", bundle(root))
    deliver(root, f"{SET}/readings_r2.json", readings(second=True), reader_session=True)
    with pytest.raises(L.Refusal, match="specs bundle .* was not committed after the readings file of reader r2"):
        check(root)


@pytest.mark.parametrize("change, message", [
    (lambda b: b["entries"].pop(0), f"{A} claim 0: candidate kind {TVD_CLASS} has no entry"),
    (lambda b: b["entries"].append(entry(F, 0, "tvd_under_cfl", "upwind")), "an entry for a claim that has no candidate kind"),
    (lambda b: b["entries"].append(dict(b["entries"][0])), "2 entries"),
    (lambda b: b["entries"][0].update(kind="tvd_under_cfl"), "is not the candidate kind"),
    (lambda b: b["entries"][5].update(reason="too hard"), "is not in the closed list"),
    (lambda b: b["entries"][0].update(spec="nowhere"), "no spec 'nowhere' in the bundle"),
    (lambda b: b["entries"][0].update(narrows=True), "a narrowing spec says what it fixed"),
    (lambda b: b["entries"][0].pop("narrows"), "`narrows` .true or false. and `narrowing` .a text. are required"),
    (lambda b: b["entries"][2].update(narrows=True, narrowing="x", narrowed=["scheme"]), "a spec cannot narrow `scheme`"),
    (lambda b: b["entries"][0].update(fields=["both"]), "`fields` must be a non-empty list"),
    (lambda b: b.update(readings_sha256="0" * 64), "readings_sha256 is not the sha256 of the readings file"),
])
def test_refuses_a_bundle_that_does_not_cover_the_claims_with_a_candidate_kind(tmp_path, change, message):
    with pytest.raises(L.Refusal, match=message):
        check(with_specs(tmp_path / "r", change))


def test_refuses_a_run_before_the_validation_file_is_committed(tmp_path):
    with pytest.raises(L.Refusal, match="no committed validation file"):
        check(with_specs(tmp_path / "r"), "run")


def test_refuses_specs_whose_hash_is_not_the_manifests(tmp_path):
    root = with_specs(tmp_path / "r")
    b = bundle(root)
    b["specs"]["upwind"]["claims"]["von_neumann_cfl"] = ["0", "1/2"]
    put(root, f"{SET}/specs_r1.json", b)
    with pytest.raises(L.Refusal, match="on disk differs from the committed file"):
        check(root)
    commit(root, "specs edited")
    with pytest.raises(L.Refusal, match="was edited after the commit that added it") as err:
        check(root)
    assert "its sha256 is not the one its manifest records" in str(err.value)


def test_one_repair_round_and_only_of_specs_that_did_not_parse(tmp_path):
    root = with_specs(tmp_path / "r")
    put(root, f"{SET}/specs_r1_validation.json", validation(root))
    commit(root, "validation")
    assert check(root, "run")["repaired"] == {}
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"upwind-wide": WIDE_REPAIRED}))
    assert set(check(root, "run")["repaired"]) == {"r1"}
    # a second round: the repair bundle gets a second commit
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"upwind-wide": WIDE_REPAIRED, "broken": UPWIND}))
    with pytest.raises(L.Refusal, match="there is one repair round"):
        check(root, "run")


def test_refuses_a_repaired_spec_whose_first_draft_parsed(tmp_path):
    root = with_specs(tmp_path / "r")
    put(root, f"{SET}/specs_r1_validation.json", validation(root))
    commit(root, "validation")
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"upwind": UPWIND, "other": UPWIND}))
    with pytest.raises(L.Refusal, match="repaired spec 'upwind': its first draft parsed") as err:
        check(root, "run")
    assert "repaired spec 'other' is not a spec of the first draft" in str(err.value)


def test_refuses_a_repair_without_a_committed_validation_file(tmp_path):
    root = with_specs(tmp_path / "r")
    deliver(root, f"{SET}/specs_r1_repaired.json", {"reader": "r1", "specs": {}})
    with pytest.raises(L.Refusal, match="no committed validation file"):
        check(root)


def test_once_a_verdict_file_exists_nothing_about_the_specs_moves(tmp_path):
    root = with_specs(tmp_path / "r")
    put(root, f"{SET}/verdicts_r1.json", {})
    with pytest.raises(L.Refusal, match="a verdict file of the set exists .*: the specs are not validated again"):
        L.validate_specs(root, root / SET, "r1")
    assert not (root / SET / "specs_r1_validation.json").exists()
    commit(root, "a verdict file")
    put(root, f"{SET}/specs_r1_validation.json", validation(root))
    commit(root, "validation, after the verdicts")
    with pytest.raises(L.Refusal, match="validation file .* was not committed before the verdict files"):
        check(root, "run")
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"upwind-wide": WIDE_REPAIRED}))
    with pytest.raises(L.Refusal, match="repair bundle .* was not committed before the verdict files"):
        check(root, "run")


def test_refuses_specs_committed_after_a_verdict_file_and_a_second_validation(tmp_path):
    root = with_readings(tmp_path / "r")
    put(root, f"{SET}/verdicts_r1.json", {})
    commit(root, "a verdict file before any spec")
    deliver(root, f"{SET}/specs_r1.json", bundle(root))
    with pytest.raises(L.Refusal, match="specs bundle .* was not committed before the verdict files"):
        check(root)
    root = with_specs(tmp_path / "s")
    put(root, f"{SET}/specs_r1_validation.json", validation(root))
    commit(root, "validation")
    with pytest.raises(L.Refusal, match="the specs are validated once"):
        L.validate_specs(root, root / SET, "r1")


# ---------------------------------------------------------------- end to end, at the real pin

@pytest.fixture(scope="module")
def scored(tmp_path_factory):
    """The whole order once: readings, specs, parse-only validation at the pin, one repair, the run, the page."""
    if not have_pin():
        pytest.skip("the pin commit is not in this checkout (shallow clone)")
    root = with_specs(tmp_path_factory.mktemp("later") / "r")
    rel = L.validate_specs(root, root / SET, "r1")
    val = json.loads((root / rel).read_text())
    commit(root, "validation")
    deliver(root, f"{SET}/specs_r1_repaired.json", repair(root, {"upwind-wide": WIDE_REPAIRED}))
    seconds = L.run(root, root / SET)
    return {"root": root, "validation": val, "seconds": seconds,
            "v": json.loads((root / SET / "verdicts_r1.json").read_text())}


def test_validation_is_parse_only_and_names_the_two_broken_specs(scored):
    val = scored["validation"]
    assert {n: s == L.OK for n, s in val["specs"].items()} == {"class": True, "upwind": True, "upwind-half": True,
                                                              "upwind-wide": False, "broken": False, "weno3": True}
    assert all(s.startswith("error: ") for s in val["specs"].values() if s != L.OK)
    assert val["checker_commit"] == PIN and "groups" not in val and "readings" not in val


def test_the_run_came_from_the_pin_and_from_nowhere_else(scored):
    v = scored["v"]
    assert v["checker_commit"] == PIN
    assert Path(v["checker_root"]) in Path(v["physverify_file"]).parents
    assert Path(v["checker_root"]) in Path(v["narrowing_file"]).parents
    assert ROOT not in Path(v["physverify_file"]).parents and not Path(v["checker_root"]).exists()
    assert v["lean_store_key"] == "b89134dffe34" and v["timeout"] is None
    assert not (scored["root"] / SET / "verdicts_r2.json").exists()         # reader 2: no specs, no verdicts


def test_claim_verdicts_negation_narrowing_and_reason_codes(scored):
    by = {(k["id"], k["claim"]): k for k in scored["v"]["claims"]}
    assert (by[A, 0]["named"], by[A, 0]["sentence_verdict"]) == ("VERIFIED", "VERIFIED")        # states the sentence
    # narrowed to something no slot records: no quantifier on record, UNKNOWN as printed
    assert (by[B, 0]["verdict"], by[B, 0]["sentence_verdict"]) == ("VERIFIED", "UNKNOWN")
    assert by[B, 0]["rule5_narrowed"] == [{"param": "other:speed a", "reader_value": None, "quantifier": None}]
    # negative polarity: the kind is REFUTED on [0, 2], so the claim that it fails is VERIFIED; the spec was repaired
    assert (by[C, 0]["named"], by[C, 0]["verdict"], by[C, 0]["repaired"]) == ("REFUTED", "VERIFIED", True)
    # narrowed over a universal slot: a verified special case does not verify the sentence
    assert (by[D, 0]["verdict"], by[D, 0]["sentence_verdict"]) == ("VERIFIED", "NOT_REFUTED")
    assert by[D, 0]["rule5_narrowed"][0] == {"param": "quantifier.cfl", "reader_value": "universal_range",
                                             "quantifier": "universal"}
    # a kind of the reconstruction layer, run by reconstruction.check; its Lean identities are in the store
    assert (by[H, 0]["kind"], by[H, 0]["named"], by[H, 0]["sentence_verdict"]) == (ORDER, "VERIFIED", "VERIFIED")
    assert by[H, 0]["lean"] == "kernel-checked" and scored["v"]["groups"]["weno3"]["_theorems"]["not_measured"] == 0
    assert (by[F, 0]["named"], by[F, 0]["why"]) == (L.NO_KIND, "existential_scheme")
    assert (by[F, 1]["named"], by[F, 1]["reason"]) == (L.NOT_STATED, "no-formula-in-item")
    assert (by[G, 0]["named"], by[G, 0]["reason"]) == (L.NOT_STATED, "spec-invalid")           # never run
    assert "broken" not in scored["v"]["groups"] and scored["v"]["specs"]["invalid"] == ["broken"]
    assert scored["v"]["specs"]["repaired"] == ["upwind-wide"] and scored["v"]["specs"]["parse_errors"] == 2
    assert scored["v"]["specs"]["first_draft"] == 6


def test_theorems_are_answered_from_the_store_or_counted_as_not_measured(scored):
    v = scored["v"]
    per = [g["_theorems"] for g in v["groups"].values()]
    assert v["theorems"] == {"from_store": sum(t["from_store"] for t in per),
                             "not_measured": sum(t["not_measured"] for t in per)}
    assert v["groups"]["class"]["_theorems"] == {"from_store": 1, "not_measured": 0}       # a committed spec
    assert v["groups"]["class"][TVD_CLASS]["lean"] == "kernel-checked"
    # a new spec: the theorem of its positivity range is in no store. The verdict keeps its status and the label of
    # the exact check; nothing is upgraded
    new = v["groups"]["upwind-half"]
    assert new["_theorems"]["not_measured"] == 1 and v["theorems"]["not_measured"] == 1
    assert (new[POSITIVE]["verdict"], new[POSITIVE]["lean"]) == ("VERIFIED", "not measured")
    assert new[POSITIVE]["guarantee"] == new[POSITIVE]["lean_guarantee"] == "exact"


def test_scores_per_field(scored):
    c = L.compute(scored["root"], scored["root"] / SET)
    score = {r["id"]: r["score"] for r in c["readers"]["r1"]["rows"]}
    assert score[A] == {"alone": "MATCH", "with_hypotheses": "MATCH"}               # TRUE, TRUE; VERIFIED as printed
    assert score[B] == {"alone": "GAP", "with_hypotheses": "GAP"}
    assert score[C] == {"alone": "WRONG", "with_hypotheses": "UNSCORED"}            # FALSE, UNSURE; alone only
    assert score[D] == {"alone": "GAP", "with_hypotheses": "GAP"}
    assert score[E] == {"alone": "UNSCORED", "with_hypotheses": "UNSCORED"}         # a reason code, UNSURE
    assert score[G] == {"alone": "GAP", "with_hypotheses": "GAP"}
    assert score[H] == {"alone": "MATCH", "with_hypotheses": "MATCH"}
    t = c["readers"]["r1"]["t"]
    assert (t["items"], t["stated"], t["decided_fields"], t["match"], t["wrong"]) == (8, 5, 5, 4, 1)
    assert c["readers"]["r1"]["t_instance"]["decided_fields"] == 9                  # A 2, B 2, C 1, D 2, H 2
    assert c["scorable"] == 11 and list(c["readers"]) == ["r1"]
    assert c["agreement"]["compare"]["n_items"] == 8
    assert c["agreement"]["compare"]["sets"]["all"]["full"]["full_form"]["n_agree"] == 7       # the readers differ on B


def test_the_page_is_the_rendering_of_the_verdict_files(scored):
    root = scored["root"]
    page = (root / SET / "RESULTS.md").read_text()
    assert page == L.render(root, root / SET)
    assert "**5 of 11 fields with an expected value TRUE or FALSE are decided as printed: 4 match, 1 wrong.**" in page
    assert f"WRONG fields, not classed by the runner: `{C}` alone." in page
    assert "Reader r2 has no specs bundle" in page and "repaired in the one repair round: 1" in page
    assert f"not measured (in no store, so no verdict is upgraded on them): {scored['v']['theorems']['not_measured']}" in page
    # a number of the verdict file changes the page
    v = copy.deepcopy(scored["v"])
    c = L.compute(root, root / SET)
    c["readers"]["r1"]["v"] = {**v, "theorems": {"from_store": 0, "not_measured": 99}}
    assert "not measured (in no store, so no verdict is upgraded on them): 99" in L.render(root, root / SET, c)


def test_a_verdict_file_of_other_inputs_is_not_rendered_and_the_set_is_run_once(scored, tmp_path):
    root = scored["root"]
    with pytest.raises(L.Refusal, match="exists: the set is run once"):
        L.run(root, root / SET)
    copy_ = tmp_path / "copy"
    subprocess.run(["git", "clone", "-q", str(root), str(copy_)], check=True)
    for name in ("verdicts_r1.json",):
        (copy_ / SET / name).write_text((root / SET / name).read_text())
    assert L.render(copy_, copy_ / SET) == (root / SET / "RESULTS.md").read_text()
    v = json.loads((copy_ / SET / "verdicts_r1.json").read_text())
    v["inputs"]["specs"] = "0" * 64
    (copy_ / SET / "verdicts_r1.json").write_text(json.dumps(v))
    with pytest.raises(L.Refusal, match="was not written from the pin file and the inputs that are here now"):
        L.render(copy_, copy_ / SET)


def test_a_second_run_gives_the_same_verdict_file_and_the_command_line_reports_refusals(scored, capsys):
    root = scored["root"]
    before = (root / SET / "verdicts_r1.json").read_bytes()
    assert L.run(root, root / SET, rerun=True) > 0                  # raises if the second run differs
    assert (root / SET / "verdicts_r1.json").read_bytes() == before
    assert L.main(["--set", str(root / SET), "--check"]) == 0
    (root / SET / "VOID").write_text(sha((root / SET / "readings_r1.json").read_bytes()) + " synthetic\n")
    try:
        assert L.main(["--set", str(root / SET), "--render"]) == 2
        out = capsys.readouterr().out
        assert "REFUSED:" in out and "is VOID; it is never scored" in out
    finally:
        (root / SET / "VOID").unlink()


# ---------------------------------------------------------------- the scoring rule is v3's

def test_scoring_gives_v3s_scores_and_totals_on_v3s_stored_verdict_files():
    v3 = R.compute()
    its = R.items()
    run_ = json.loads((BENCH / "outside_v3" / "verdicts_new.json").read_text())["a1"]
    for rule, key, total in ((True, "NEW", "all"), (False, "NEW/instance", "instance")):
        rows = L.score_reader(run_, its, R.expected_P(its), narrowing_rule=rule)
        assert [(r["id"], r["score"]) for r in rows] == [(r["id"], r["score"]) for r in v3["rows"][key]]
        assert L.RV3.tally(rows) == v3["t"]["NEW"][total]
    rows = L.score_reader(run_, its, R.expected_P(its))
    assert L.RV3._line("HEADLINE", "NEW", "all 69", "rule 5", "P", L.RV3.tally(rows)) == R.result_rows(v3)[0]
    assert "| " + " | ".join(map(str, R.result_rows(v3)[0])) + " |" in (BENCH / "outside_v3" / "V3_RESULTS.md").read_text()


# ---------------------------------------------------------------- the two pin files

def test_the_pin_is_a_file_or_the_one_pin_file_of_a_directory(tmp_path):
    with pytest.raises(L.Refusal, match="exactly one pin file"):
        L.pin_file(BENCH / "later_readings")                     # two pin files: the set must be named by its file
    with pytest.raises(L.Refusal, match="exactly one pin file"):
        L.pin_file(tmp_path)
    (tmp_path / "LATER_PIN.json").write_text("{}")
    assert L.pin_file(tmp_path) == L.pin_file(tmp_path / "LATER_PIN.json") == tmp_path / "LATER_PIN.json"
    with pytest.raises(L.Refusal, match="missing"):
        L.load_pin(tmp_path)


@pytest.mark.parametrize("d, name, tag", [("outside_v3", "REREAD_PIN.md", "v3"), ("outside_v4", "V4_PIN.md", "v4")])
def test_pin_files(d, name, tag):
    pin = L.load_pin(BENCH / "later_readings" / name)
    # nothing is added to the directory of a set before it is read: the pin, the view and the VOID list are elsewhere
    assert not (BENCH / d / name).exists()
    assert all(str(Path(pin[k]).parent) == "benchmark/later_readings" for k in ("view", "void", "results"))
    assert (pin["set"], pin["checker_commit"], pin["primary"]) == (tag, PIN, "r1")
    assert pin["readers"] == {r: f"benchmark/later_readings/readings_{tag}_{r}.json" for r in ("r1", "r2")}
    assert pin["items"] == f"benchmark/{d}/items.jsonl" and (ROOT / pin["items"]).is_file()
    store = json.loads((ROOT / pin["lean_store"]).read_text())
    assert "carried" in store and pin["lean_store_carried"] and len(store["theorems"]) == 686
    assert "686 theorem files" in pin["lean_store_carried"]
    for p in (pin["policy"], *pin["frozen_files"], "benchmark/reading_schema.py"):
        assert (ROOT / p).is_file(), p


@needs_pin
def test_lean_key_at_the_pin_is_the_stores_key():
    ML = _load("measure_lean_for_later", ROOT / "papers/scheme-claims/measure_lean.py")
    pin, same = L.load_pin(BENCH / "later_readings" / "V4_PIN.md"), ("checker_commit", "lean_toolchain", "mathlib_rev", "lean_store",
                                                   "lean_store_key", "lean_store_carried")
    assert [pin[k] for k in same] == [L.load_pin(BENCH / "later_readings" / "REREAD_PIN.md")[k] for k in same]
    store = json.loads(subprocess.run(["git", "show", f"{PIN}:{pin['lean_store']}"], cwd=ROOT, check=True,
                                      capture_output=True, text=True).stdout)
    key = ML.lean_key(PIN)
    assert key == store["key"]
    assert ML.key_digest(key) == pin["lean_store_key"]
    assert (key["lean_toolchain"], key["mathlib_rev"]) == (pin["lean_toolchain"], pin["mathlib_rev"])
    subprocess.run(["git", "merge-base", "--is-ancestor", PIN, "HEAD"], cwd=ROOT, check=True)


def test_the_items_of_set_4_have_the_hash_of_the_protocol_section():
    """One sha256, the one section 11 prints for the file; the file is not parsed."""
    assert sha((BENCH / "outside_v4" / "items.jsonl").read_bytes()) == \
        "e09abaa11040790acd7d8678ff837d5d57badfcc22045ce684db0e2cda34d897"
