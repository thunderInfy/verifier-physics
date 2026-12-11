"""The claim-kind registry (physverify/claimkinds.py) against every layer, the bench files,
the Lean library and docs/claim-kinds.md. Fast: no Lean."""

import inspect
import json
import re
from pathlib import Path

import pytest

from physverify import all_n, claimkinds, conserved, derivation, obligations, reconstruction, variational
from physverify.claimkinds import KINDS, LAYERS
from physverify.schemes import bench as scheme_bench, claims as scheme_claims

ROOT = Path(__file__).resolve().parent.parent
# directory -> layer of the claim names its JSON files use
FILES = {"schemes": "schemes", "benchmark/scheme-claims": "schemes", "benchmark/outside": "schemes",
         "benchmark/variational": "variational", "benchmark/reconstruction": "reconstruction"}


def _names_in(obj):
    """Every claim name in a JSON value: `"claim": name` and the items of `"named_claims"`."""
    if isinstance(obj, dict):
        if isinstance(obj.get("claim"), str):
            yield obj["claim"]
        yield from obj.get("named_claims", [])
        for v in obj.values():
            yield from _names_in(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _names_in(v)


def file_usage() -> dict[str, set[str]]:
    used = {layer: set() for layer in LAYERS}
    for d, layer in FILES.items():
        for p in sorted((ROOT / d).rglob("*.json")):
            names = set(_names_in(json.loads(p.read_text())))
            if d == "benchmark/outside":    # the dev readings also use the reconstruction layer's claim
                used["reconstruction"] |= names & set(reconstruction.CLAIMS)
                names -= set(reconstruction.CLAIMS)
            used[layer] |= names
    for p in sorted((ROOT / "claims").rglob("*.json")):    # these files carry a kind, not a claim name
        spec = json.loads(p.read_text())
        used["conserved" if conserved.is_conserved(spec) else "derivation"].add(
            conserved.KIND if conserved.is_conserved(spec) else derivation.KIND)
    return used


def code_usage() -> dict[str, set[str]]:
    return {"schemes": set(scheme_claims.CLAIMS),
            "variational": set(variational.KINDS) | set(variational.UPDATE_KINDS),
            "conserved": {conserved.KIND}, "derivation": {derivation.KIND},
            "theory": set(obligations.KINDS), "reconstruction": set(reconstruction.CLAIMS),
            "all_n": set(all_n.ALL_N)}


def usage() -> dict[str, set[str]]:
    code, files = code_usage(), file_usage()
    return {layer: code[layer] | files[layer] for layer in LAYERS}


def test_every_used_name_is_registered_and_every_entry_used():
    used = usage()
    every = set().union(*used.values())
    assert sorted(every - set(KINDS)) == []
    assert sorted(set(KINDS) - every) == []
    # a bench file may only use names its layer's code knows
    code, files = code_usage(), file_usage()
    assert {layer: sorted(files[layer] - code[layer]) for layer in LAYERS} == {layer: [] for layer in LAYERS}


def test_layers_match_usage():
    used = usage()
    for name, k in KINDS.items():
        assert sorted(k["layers"]) == sorted(layer for layer in LAYERS if name in used[layer]), name


def test_entries_are_well_formed():
    for name, k in KINDS.items():
        assert set(k) - {"excludes"} == {"gloss", "quantifier", "layers", "meaning", "params"}, name
        assert "excludes" not in k or (isinstance(k["excludes"], str) and k["excludes"].strip()
                                       and "\n" not in k["excludes"]), name
        assert k["gloss"] and k["quantifier"] and "\n" not in k["gloss"] + k["quantifier"], name
        assert k["layers"] and set(k["layers"]) <= set(LAYERS), name
        assert isinstance(k["params"], dict), name
        for label, keys in k["params"].items():
            assert keys and set(keys) <= set(k["layers"]), (name, label)
            for layer, key in keys.items():
                assert key.startswith(ROOTS[layer]), (name, label, key)


def test_theory_kinds_match_the_obligation_table():
    assert set(obligations.KINDS) == set(re.findall(r'kind == "(\w+)"', inspect.getsource(obligations._build)))


def test_order_kinds_have_order_params():
    for name in variational.ORDER_KINDS:
        assert KINDS[name]["params"]["p"]["variational"] == "claims[].p", name


# how each layer's param keys start (claimkinds docstring, `params`), and the code that reads them
ROOTS = {"schemes": "claims.", "variational": "claims[].", "theory": "args.", "reconstruction": "claims[].",
         "all_n": "claims."}
SOURCES = {"schemes": sorted((ROOT / "physverify/schemes").glob("*.py")),
           "variational": [ROOT / "physverify/variational.py"],
           "theory": [ROOT / "physverify/obligations.py", *sorted((ROOT / "physverify/tools").glob("*.py"))],
           "reconstruction": [ROOT / "physverify/reconstruction.py", ROOT / "physverify/cellaverage.py",
                              ROOT / "physverify/eno.py", ROOT / "physverify/limiter.py"],
           "all_n": [ROOT / "physverify/all_n.py"]}


def _params(layer: str):
    """(claim name, param label, key without the root, optional) for every param `layer` reads."""
    for name, k in KINDS.items():
        for label, keys in k["params"].items():
            if layer in keys:
                key = keys[layer].removeprefix(ROOTS[layer])
                yield name, label, key.rstrip("?"), key.endswith("?")


def test_param_keys_are_read_by_their_layer():
    """Every component of a param key is read, as a string literal, in the layer's code."""
    for layer, paths in SOURCES.items():
        code = "\n".join(p.read_text() for p in paths)
        for name, label, key, _ in _params(layer):
            for part in key.split("."):
                assert f'"{part}"' in code, (layer, name, label, part)


def _lookup(obj, key: str) -> bool:
    for part in key.split("."):
        if not isinstance(obj, dict) or part not in obj:
            return False
        obj = obj[part]
    return True


def _scheme_specs():
    """(where, spec) for every scheme spec: the files (and specs nested in them), and every component
    of the claims benchmark as the bench builds it (base spec plus override)."""
    def walk(obj, where):
        if isinstance(obj, dict):
            if "named_claims" in obj:
                yield where, obj
            for k, v in obj.items():
                yield from walk(v, f"{where}/{k}")
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                yield from walk(v, f"{where}[{i}]")
    for d in ("schemes", "benchmark/scheme-claims/specs"):
        for p in sorted((ROOT / d).rglob("*.json")):
            yield from walk(json.loads(p.read_text()), str(p.relative_to(ROOT)))
    base = ROOT / "benchmark/scheme-claims"
    for c in scheme_bench.components(json.loads((base / "claims.json").read_text())):
        if "unformalized" not in c:
            yield (f"claims.json: {c['spec']} {c.get('override', {})}",
                   scheme_bench._spec(base, c["spec"], c.get("override", {}), [c["claim"]]))


# (where, claim name) -> why a spec using the claim may lack a param key; none today
PARAM_EXCEPTIONS: dict[tuple[str, str], str] = {}


def test_specs_declare_the_param_keys_their_claims_read():
    want = {}
    for name, label, key, optional in _params("schemes"):
        if not optional:
            want.setdefault(name, []).append(key)
    missing = [(where, n, key) for where, spec in _scheme_specs() for n in spec["named_claims"]
               for key in want.get(n, []) if not _lookup(spec.get("claims", {}), key) and (where, n) not in PARAM_EXCEPTIONS]
    for layer in ("variational", "reconstruction"):
        want = {}
        for name, label, key, optional in _params(layer):
            if not optional:
                want.setdefault(name, []).append(key)
        for p in sorted((ROOT / f"benchmark/{layer}").rglob("*.json")):
            for c in json.loads(p.read_text())["claims"]:
                missing += [(p.name, c["claim"], key) for key in want.get(c["claim"], []) if not _lookup(c, key)]
    assert missing == []


def test_theory_tools_fill_the_param_args():
    """Each planning tool names an obligation with exactly the args the registry lists for it."""
    code = "\n".join(p.read_text() for p in SOURCES["theory"])
    made = re.findall(r'Candidate\(NAME, "(\w+)", \{([^}]*)\}', code)
    assert {k for k, _ in made} == set(obligations.KINDS)
    for kind, args in made:
        assert sorted(re.findall(r'"(\w+)":', args)) == sorted(KINDS[kind]["params"]), kind


def test_meaning_theorems_exist_in_lean():
    lean = "\n".join(p.read_text() for p in sorted((ROOT / "lean/PhysVerify").rglob("*.lean")))
    for name, k in KINDS.items():
        if k["meaning"] is not None:
            assert re.search(rf"^theorem {re.escape(k['meaning'])}\s", lean, re.M), (name, k["meaning"])


def test_layer_meanings_agree_with_the_registry():
    """Where a layer names the Lean theorem behind a VERIFIED verdict, it is the registry's."""
    said = {c: m.split(":", 1)[0].removeprefix("PhysVerify.")
            for (c, v), m in variational.MEANING.items() if v == variational.VERIFIED}
    said["conserved"] = conserved.MEANING[conserved.VERIFIED].split(":", 1)[0].removeprefix("PhysVerify.")
    said["el_equations"] = derivation.MEANING[derivation.VERIFIED].split(":", 1)[0].removeprefix("PhysVerify.")
    assert {c: KINDS[c]["meaning"] for c in said} == said


def test_require_rejects_unregistered_or_wrong_layer():
    claimkinds.require("variational", ["consistent_order_p"])
    for layer, names in (("schemes", ["not_a_claim"]), ("schemes", ["update_conserves"])):
        try:
            claimkinds.require(layer, names)
        except ValueError:
            continue
        raise AssertionError((layer, names))


def test_readme_glossary_matches():
    # the full table lives in docs/claim-kinds.md (the README has the short one, tests/test_docs.py)
    assert claimkinds.DOCS == ROOT / "docs" / "claim-kinds.md"
    assert claimkinds.readme_block(claimkinds.DOCS.read_text()) == claimkinds.table(), \
        "docs/claim-kinds.md table drifted: run uv run python -m physverify.claimkinds --write"


def test_write_is_clean_and_idempotent(tmp_path, monkeypatch):
    """`python -m physverify.claimkinds --write`, on a copy of docs/claim-kinds.md: the committed file is already
    what it writes, a second run changes nothing, and text outside the markers is kept."""
    committed = claimkinds.DOCS.read_text()
    copy = tmp_path / "claim-kinds.md"
    copy.write_text(committed)
    monkeypatch.setattr(claimkinds, "DOCS", copy)
    for _ in range(2):
        assert claimkinds.main(["--write"]) == 0
        assert copy.read_text() == committed
    copy.write_text(f"head\n{claimkinds.BEGIN}\nstale\n{claimkinds.END}\ntail\n")
    assert claimkinds.main(["--write"]) == 0
    assert copy.read_text() == f"head\n{claimkinds.BEGIN}\n{claimkinds.table()}\n{claimkinds.END}\ntail\n"


# physverify/claimkinds.py at the commit round 2 of the reading-policy measurement was scored at, after the one
# edit declared in section 10 of benchmark/READING_POLICY_PREREG.md (2026-11-30), after the seven class kinds
# declared in the follow-up line of section 11 dated 2026-12-01, after the kinds and the all-n layer declared in
# the follow-up line dated 2026-12-02, and after amendment (a) of the line of 2026-12-02 on soundness (`excludes`)
SHA256_AS_SCORED = "51fc7fd6fe2b332b7f38e18332495628615b912ce3d8faee6c5a3e96ee0a2cf4"
SHA256_SECTION_10 = "4061f09215e06ad36f1b464b83c6c017b879323290c76e41bf5cbc8b26934090"
SHA256_BEFORE = "6bac843bbb1f9e56005cdd13d6567e37df347c78cd4e92d66938dea1f21e93d7"     # after amendment (a)
SHA256_AMENDED = "7ddf17b7a7abba3b438d3d339ede804d5445587b121c6a8c5defd9377692113a"
BEFORE_COMMIT = "f49b646"          # the last commit on main that edited the registry: amendment (a), 2026-12-02
# the one line of the old file the edit changes: the meaning theorem of orbit_excluded
CHANGED = ('        "layers": ["theory"], "meaning": "EccentricExcluded.refutes",',
           '        "layers": ["theory"], "meaning": "OrbitExcluded.meaning",')


def test_the_amended_registry_changes_only_the_meaning_of_orbit_excluded(tmp_path):
    """What the follow-up line of section 11 dated 2026-12-11 states about its edit of physverify/claimkinds.py,
    checked against the file before it (read from main's history, conftest.show_on_history): the same kinds in the
    same order; every entry the same except the `meaning` of `orbit_excluded` (EccentricExcluded.refutes ->
    OrbitExcluded.meaning, a theorem that names no certificate route); the files differ in that one line; the
    generated table differs in that kind's cell only; the line gives both hashes and the changed line verbatim.

    This test describes ONE amendment. The next declared edit of the registry replaces it by a test of that one."""
    import hashlib
    import importlib.util
    from conftest import show_on_history
    old_path, new_path = tmp_path / "claimkinds_before.py", ROOT / "physverify" / "claimkinds.py"
    old_path.write_bytes(show_on_history(BEFORE_COMMIT, "physverify/claimkinds.py"))
    assert hashlib.sha256(old_path.read_bytes()).hexdigest() == SHA256_BEFORE
    assert hashlib.sha256(new_path.read_bytes()).hexdigest() == SHA256_AMENDED
    spec = importlib.util.spec_from_file_location("claimkinds_before", old_path)
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    assert list(KINDS) == list(old.KINDS) and LAYERS == old.LAYERS
    assert old.KINDS["orbit_excluded"]["meaning"] == "EccentricExcluded.refutes"
    assert KINDS["orbit_excluded"]["meaning"] == "OrbitExcluded.meaning"
    assert all(KINDS[k] == old.KINDS[k] for k in KINDS if k != "orbit_excluded")
    assert {x: y for x, y in KINDS["orbit_excluded"].items() if x != "meaning"} == \
        {x: y for x, y in old.KINDS["orbit_excluded"].items() if x != "meaning"}
    a, b = old_path.read_text().split("\n"), new_path.read_text().split("\n")
    assert len(a) == len(b) and [(x, y) for x, y in zip(a, b) if x != y] == [CHANGED]
    assert [(x, y) for x, y in zip(old.table().split("\n"), claimkinds.table().split("\n")) if x != y] == \
        [(r, r.replace("`EccentricExcluded.refutes`", "`OrbitExcluded.meaning`"))
         for r in old.table().split("\n") if r.startswith("| `orbit_excluded` |")]
    prereg = " ".join((ROOT / "benchmark" / "READING_POLICY_PREREG.md").read_text().split())
    line = prereg.split("<!-- later-readings-followup:begin -->", 1)[1].split("<!-- later-readings-followup:end -->")[0]
    line = line.split("**The meaning theorem of `orbit_excluded`.**", 1)[1]
    for phrase in (f"`{SHA256_BEFORE}`", f"`physverify/claimkinds.py` (sha256 `{SHA256_AMENDED}`)",
                   f"`- {' '.join(CHANGED[0].split())}`", f"`+ {' '.join(CHANGED[1].split())}`", "`OrbitExcluded.meaning`"):
        assert phrase in line, phrase


def test_the_all_n_kinds_are_the_layers_and_lift_registered_scheme_kinds():
    """Each all-n kind of the registry is one of physverify/all_n.py, over a one-step kind of the schemes layer,
    and reads that kind's parameters; REFUSED is no verdict word of any layer."""
    assert set(all_n.ALL_N) == {k for k, v in KINDS.items() if v["layers"] == ["all_n"]}
    for name, (one, key, _) in all_n.ALL_N.items():
        assert "schemes" in KINDS[one]["layers"], name
        assert {lab: keys["all_n"] for lab, keys in KINDS[name]["params"].items()} == \
            {lab: keys["schemes"] for lab, keys in KINDS[one]["params"].items()}, name
        assert all(v.startswith(f"claims.{key}") for v in (k["all_n"] for k in KINDS[name]["params"].values()))
    assert all_n.REFUSED not in ("VERIFIED", "REFUTED")


def test_the_registry_as_scored_still_has_its_recorded_hash(scored_tree):
    """Section 9.8 and 10 record the registry of the scored commit by this hash; it does not move."""
    import hashlib
    assert hashlib.sha256((scored_tree / "physverify" / "claimkinds.py").read_bytes()).hexdigest() == SHA256_AS_SCORED
