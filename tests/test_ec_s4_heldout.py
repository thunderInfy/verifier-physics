"""EC s4 held-out key set (benchmark/ec_s4/heldout): registry query on a fake registry, and checks on the
committed REGISTRY / HELDOUT_KEYS / FALLBACK_KEYS outputs. The clones and the General registry are not needed;
the tests that regenerate from them skip when they are absent (as in CI).
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "benchmark" / "ec_s4" / "heldout"
CLONES = Path("/home/quetictech/office-persist/heldout_clones")


def _import(name: str):
    sys.path.insert(0, str(DIR))
    try:
        return __import__(name)
    finally:
        sys.path.pop(0)


@pytest.fixture(scope="module")
def rq():
    return _import("registry_query")


@pytest.fixture(scope="module")
def lh():
    return _import("list_heldout")


@pytest.fixture(scope="module")
def fb():
    return _import("fallback_trixi")


# ---------------------------------------------------------------- version ranges

@pytest.mark.parametrize("v,rng,ok", [
    ("0.5.0", "0.5", True), ("0.5.9", "0.5", True), ("0.6.0", "0.5", False), ("0.4.9", "0.5", False),
    ("0.7.3", "0.5-0.7", True), ("0.8.0", "0.5-0.7", False), ("0.2.0", "0.2.1 - 0", False),
    ("0.2.1", "0.2.1 - 0", True), ("0.9.9", "0.2.1 - 0", True), ("1.0.0", "0.2.1 - 0", False),
    ("1.9.0", "1.2-1", True), ("2.0.0", "1.2-1", False), ("1.1.9", "1.2-1", False),
    ("0.7.3", "0.5-0.7.3", True), ("0.7.4", "0.5-0.7.3", False), ("5.0.0", "1.2-*", True), ("0.0.1", "*", True),
    ("0.1.0", "0 - 0.1.0", True), ("0.1.1", "0 - 0.1.0", False),
])
def test_in_range(rq, v, rng, ok):
    assert rq.in_range(v, rng) is ok


def test_spec_union_and_versions(rq):
    assert rq.in_spec("0.16.3", ["0.13.13 - 0.13", "0.16"])
    assert not rq.in_spec("0.14.0", ["0.13.13 - 0.13", "0.16"])
    assert sorted(["0.10.0", "0.9.1", "0.9.10", "1.0.0-DEV", "1.0.0"], key=rq.version_key) == \
        ["0.9.1", "0.9.10", "0.10.0", "1.0.0-DEV", "1.0.0"]


# ---------------------------------------------------------------- fake registry

TUUID = "a7f1ee26-1774-49b1-8366-f1abc58fbfcb"


def _pkg(root: Path, name: str, uuid: str, files: dict[str, str], repo: str | None = None) -> tuple[str, str]:
    path = f"{name[0]}/{name}"
    d = root / path
    d.mkdir(parents=True)
    (d / "Package.toml").write_text(f'name = "{name}"\nuuid = "{uuid}"\nrepo = "{repo or "https://x/" + name}"\n')
    for f, text in files.items():
        (d / f).write_text(text)
    return uuid, path


def _versions(*vs, yanked=()):
    return "".join(f'["{v}"]\ngit-tree-sha1 = "{v.replace(".", "") * 4}"\n' + ("yanked = true\n" if v in yanked
                                                                                  else "") + "\n" for v in vs)


@pytest.fixture()
def fake_registry(tmp_path):
    r = tmp_path / "General"
    pk = [
        ("Trixi", TUUID, {"Versions.toml": _versions("0.12.0", "0.13.0", "0.13.5", "0.14.0", "0.14.1",
                                                    yanked=("0.14.1",))}),
        # direct dep of the latest version, compat 0.13 -> 0.13.5
        ("Alpha", "00000000-0000-0000-0000-00000000000a", {
            "Versions.toml": _versions("0.1.0", "0.2.0"),
            "Deps.toml": f'[0]\nLinearAlgebra = "37e2e46d-f89d-539d-b4ee-838fcccc9c8e"\n\n["0.2-0"]\nTrixi = "{TUUID}"\n',
            "Compat.toml": '["0.2-0"]\nTrixi = "0.13"\n'}),
        # depended on Trixi only in old versions: excluded
        ("Beta", "00000000-0000-0000-0000-00000000000b", {
            "Versions.toml": _versions("0.1.0", "0.1.1", "0.2.0"),
            "Deps.toml": f'["0 - 0.1.0"]\nTrixi = "{TUUID}"\n',
            "Compat.toml": '["0 - 0.1.0"]\nTrixi = "0.12"\n'}),
        # array compat (union), two sections intersect; latest non-yanked version is 0.3.0
        ("Gamma", "00000000-0000-0000-0000-00000000000c", {
            "Versions.toml": _versions("0.3.0", "0.4.0", yanked=("0.4.0",)),
            "Deps.toml": f'[0]\nTrixi = "{TUUID}"\n',
            "Compat.toml": '[0]\nTrixi = ["0.12", "0.14"]\n\n["0.3"]\nTrixi = "0.12 - 0.13"\n'}),
        # no compat entry: latest non-yanked Trixi
        ("Delta", "00000000-0000-0000-0000-00000000000d", {
            "Versions.toml": _versions("1.0.0"), "Deps.toml": f'[1]\nTrixi = "{TUUID}"\n'}),
        # weak dependency only
        ("Epsilon", "00000000-0000-0000-0000-00000000000e", {
            "Versions.toml": _versions("1.0.0"), "WeakDeps.toml": f'[1]\nTrixi = "{TUUID}"\n'}),
    ]
    lines = ["[packages]"]
    for name, uuid, files in pk:
        _, path = _pkg(r, name, uuid, files)
        lines.append(f'{uuid} = {{ name = "{name}", path = "{path}" }}')
    (r / "Registry.toml").write_text('name = "General"\n\n' + "\n".join(lines) + "\n")
    return r


def test_registry_query_on_fake_registry(rq, fake_registry):
    d = rq.query(fake_registry)
    assert d["target"]["uuid"] == TUUID and d["target"]["latest_version"] == "0.14.0"
    got = {p["name"]: p for p in d["packages"]}
    assert sorted(got) == ["Alpha", "Delta", "Gamma"]
    assert got["Alpha"]["latest_version"] == "0.2.0" and got["Alpha"]["trixi_resolved"] == "0.13.5"
    assert got["Alpha"]["git_tree_sha1"] == "020" * 4
    assert got["Alpha"]["trixi_resolved_git_tree_sha1"] == "0135" * 4
    assert got["Gamma"]["latest_version"] == "0.3.0" and got["Gamma"]["yanked_above_latest"] == ["0.4.0"]
    assert got["Gamma"]["trixi_resolved"] == "0.12.0"  # ["0.12","0.14"] intersected with "0.12 - 0.13"
    assert got["Delta"]["trixi_compat"] == [] and got["Delta"]["trixi_resolved"] == "0.14.0"  # 0.14.1 yanked
    assert [x["name"] for x in d["deps_toml_hits_not_in_latest_version"]] == ["Beta"]
    assert d["weakdeps_toml_hits"] == ["Epsilon"]
    assert rq.query(fake_registry) == d  # deterministic
    md = rq.render_md(d)
    assert "| Alpha | 0.2.0 |" in md and "Beta (latest 0.2.0)" in md


# ---------------------------------------------------------------- committed outputs

REG = json.loads((DIR / "REGISTRY.json").read_text())
HK = json.loads((DIR / "HELDOUT_KEYS.json").read_text())
FK = json.loads((DIR / "FALLBACK_KEYS.json").read_text())
CL = json.loads((DIR / "CLONES.json").read_text())


def test_registry_outputs(rq):
    assert len(REG["registry_commit"]) == 40
    assert "Trixi" not in [p["name"] for p in REG["packages"]]
    for p in REG["packages"]:
        assert any(rq.in_spec(p["latest_version"], s) for s in p["deps_sections_with_trixi"])
        assert all(rq.in_spec(p["trixi_resolved"], s) for s in p["trixi_compat"])
    assert (DIR / "REGISTRY.md").read_text() == rq.render_md(REG)


def test_clones_record_matches_registry():
    assert CL["registry_commit"] == REG["registry_commit"]
    assert sorted(CL["packages"]) == sorted(p["name"] for p in REG["packages"])
    assert sorted(CL["trixi"]) == sorted({p["trixi_resolved"] for p in REG["packages"]})
    for e in [*CL["packages"].values(), *CL["trixi"].values()]:
        assert e["tree_matches"] and e["commit"] == e["clone_head"] and len(e["commit"]) == 40
    for p in REG["packages"]:
        assert CL["packages"][p["name"]]["git_tree_sha1"] == p["git_tree_sha1"]
        assert CL["trixi"][p["trixi_resolved"]]["git_tree_sha1"] == p["trixi_resolved_git_tree_sha1"]


def test_heldout_counts_and_md(lh):
    lk = lh.lk
    keys, c = HK["keys"], HK["counts"]
    assert HK["registry_commit"] == REG["registry_commit"]
    assert c["keys"] == len(keys) and c["in"] == sum(k["status"] == "in" for k in keys)
    assert c["out_by_reason"] == {r: Counter(k["out_reason"] for k in keys).get(r, 0) for r in lk.OUT_ORDER}
    assert c["in_by_system"] == {s: Counter(k["system"] for k in keys if k["status"] == "in").get(s, 0)
                                 for s in lk.IN_SYSTEMS}
    assert HK["h3_fewer_than_5_in"] is (c["in"] < 5)
    assert sorted(e["package"] for e in HK["repos"].values()) == sorted(p["name"] for p in REG["packages"])
    for k in keys:
        assert k["key_id"] == f"{k['repo']}:{k['path']}:{k['line']}"
        assert k["commit"] == CL["packages"][k["package"]]["commit"]
        if k["status"] == "in":
            assert k["system"] in lk.IN_SYSTEMS and k["phrase_class"] in ("EC", "energy->EC")
    assert (DIR / "HELDOUT_KEYS.md").read_text() == lh.render_md(HK)


def test_no_signature_runs_into_a_body():
    sys.path.insert(0, str(ROOT / "tests"))
    try:
        from test_ec_s4_keys import _julia_signature_stops
    finally:
        sys.path.pop(0)
    for k in HK["keys"] + FK["keys"]:
        if k["language"] == "julia":
            # list_keys.py (unchanged, rule H2) cuts a `function ...) where {T}` tail to `) w`: less than the
            # signature, never body text. Accept exactly that truncation.
            sig = k["signature"][:-2] if k["signature"].endswith(") w") else k["signature"]
            assert _julia_signature_stops(sig), k["key_id"]


def test_fallback_outputs(fb):
    assert FK["label"] == "fallback: same package, weaker"
    assert FK["trixi_version"] == REG["target"]["latest_version"]
    assert FK["commit"] == CL["trixi"][FK["trixi_version"]]["commit"]
    c = FK["counts"]
    assert c["in"] == c["in_among_the_13"] + c["in_new"] and c["in_new"] == len(FK["keys"])
    for k in FK["keys"]:
        assert k["status"] == "in" and k["label"] == FK["label"]
    assert (DIR / "FALLBACK_KEYS.md").read_text() == fb.render_md(FK)


# ---------------------------------------------------------------- regeneration (local only)

def _clones_ready() -> bool:
    return all((CLONES / n / ".git").exists() for n in CL["packages"]) and \
        all((CLONES / f"Trixi.jl@{v}" / ".git").exists() for v in CL["trixi"])


@pytest.mark.skipif(not (CLONES / "General" / "Registry.toml").exists(), reason="General registry clone absent")
def test_registry_regenerates(rq):
    if rq.registry_commit(CLONES / "General") != REG["registry_commit"]:
        pytest.skip("General clone is not at the recorded commit")
    d = rq.query(CLONES / "General")
    assert {"query_date": REG["query_date"], **d} == REG


@pytest.mark.skipif(not _clones_ready(), reason="held-out clones absent")
def test_listings_regenerate(lh, fb):
    assert json.loads(json.dumps(lh.build(CLONES), ensure_ascii=False)) == HK
    assert json.loads(json.dumps(fb.build(CLONES), ensure_ascii=False)) == FK
