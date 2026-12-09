"""benchmark/imex_s2/triage/ (the IMEX stage 2 blind triage inputs) is make_triage_inputs.py's output, byte for byte,
and holds nothing the writers must not see: no 15.A5 code, no claim key or '#n', nothing from the controls key.
"""
import importlib.util
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "benchmark" / "imex_s2"
TRI = DIR / "triage"


def _load():
    spec = importlib.util.spec_from_file_location("imex_s2_make_triage_inputs", DIR / "make_triage_inputs.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def mod():
    return _load()


@pytest.fixture(scope="module")
def built(mod):
    return mod.build()


def _items(w):
    return json.loads((TRI / f"TRIAGE_ITEMS_{w}.json").read_text(encoding="utf-8"))


def _sandbox_paths():
    lines = (TRI / "SANDBOX_FILES.txt").read_text(encoding="utf-8").splitlines()
    return [tuple(line.split(" ", 1)) for line in lines]


def _sandbox_texts():
    """(path, text) of every sandbox file, folders expanded."""
    out = []
    for p in sorted({p for _w, p in _sandbox_paths()}):
        q = ROOT / p
        files = [q] if q.is_file() else sorted(x for x in q.rglob("*") if x.is_file())
        for f in files:
            out.append((f.relative_to(ROOT).as_posix(), f.read_bytes().decode("utf-8", errors="replace")))
    return out


def test_rerun_is_byte_identical(built):
    for name, text in built.items():
        assert (DIR / name).read_text(encoding="utf-8") == text, name


def test_allowlist(mod):
    for w in mod.WRITER_SEEDS:
        for it in _items(w):
            assert tuple(it) == mod.ITEM_FIELDS
            mod.check_item(it)
            for e in it["evidence"]:
                assert tuple(e) == mod.EVIDENCE_FIELDS
    with pytest.raises(AssertionError):
        mod.check_item({**_items("w1")[0], "tag": "implicit"})
    bad = dict(_items("w1")[0])
    del bad["scheme"]
    with pytest.raises(AssertionError):
        mod.check_item(bad)


def test_counts_and_permutations(mod):
    w1, w2 = _items("w1"), _items("w2")
    assert len(w1) == len(w2) == 74 + 3
    assert w1 != w2
    assert sorted(w1, key=lambda x: x["id"]) == sorted(w2, key=lambda x: x["id"])
    assert len({x["id"] for x in w1}) == 77
    idmap = json.loads((TRI / "ID_MAP.json").read_text(encoding="utf-8"))["map"]
    assert set(idmap) == {x["id"] for x in w1}
    frozen = json.loads((DIR / "frozen_keys.json").read_text(encoding="utf-8"))
    keys = {k["key"] for k in frozen["keys"] if k["in_stage2"]}
    assert {v["key"] for v in idmap.values() if "key" in v} == keys
    ctl = json.loads((DIR / "triage_controls_key.json").read_text(encoding="utf-8"))["controls"]
    assert len(ctl) == 3
    assert {v["control"] for v in idmap.values() if "control" in v} == {c["name"] for c in ctl}
    for c in ctl:
        assert idmap[c["id"]] == {"control": c["name"]}


def test_sandbox_list():
    paths = _sandbox_paths()
    for w in ("w1", "w2"):
        mine = [p for x, p in paths if x == w]
        assert mine[:2] == ["benchmark/imex_s2/triage/TRIAGE_BRIEF.md", f"benchmark/imex_s2/triage/TRIAGE_ITEMS_{w}.json"]
        assert len(mine) == 8 and all(p.startswith("benchmark/claims_r5/docs/") for p in mine[2:])
    every = {p for _w, p in paths}
    for secret in ("ID_MAP.json", "triage_controls_key.json", "frozen_keys.json", "QUEUE.json", "INPUT_HASHES"):
        assert not any(secret in p for p in every)


def test_no_leak_in_sandbox_inputs():
    frozen = json.loads((DIR / "frozen_keys.json").read_text(encoding="utf-8"))
    ctl = json.loads((DIR / "triage_controls_key.json").read_text(encoding="utf-8"))["controls"]
    keys = [k["key"] for k in frozen["keys"]] + [c["source"]["key"] for c in ctl if "key" in c["source"]]
    tags = ("imex_implicit", "imex_implicit_part", "15.A5", "OUT OF DOMAIN", "method_class")
    ctl_strings = [c["name"] for c in ctl] + [c["why"] for c in ctl] + [c["source"]["path"] for c in ctl]
    ctl_strings += [c["source"]["cited"] for c in ctl if "cited" in c["source"]]
    ctl_strings += ["control", "ID_MAP", "expected_classes"]
    for path, text in _sandbox_texts():
        for t in tags:
            assert t not in text, (path, t)
        for k in keys:
            assert k not in text, (path, k)
        if path.startswith("benchmark/imex_s2/"):
            assert not re.search(r"#\d", text), path
            for s in ctl_strings:
                assert s not in text, (path, s)


def test_input_hashes(mod):
    h = json.loads((TRI / "INPUT_HASHES.json").read_text(encoding="utf-8"))
    for p, digest in h["files"].items():
        assert mod.sha256_bytes((ROOT / p).read_bytes()) == digest, p
    for p, rec in h["folders"].items():
        assert mod.folder_hash(ROOT / p)[0] == rec["sha256"], p
    assert set(h["files"]) | set(h["folders"]) == {p for _w, p in _sandbox_paths()}


def test_controls_are_real(mod):
    """Each control is a resolved round 5 claim (its item is what the resolver gives for its key, checked by the
    rerun test) whose key is not among the frozen keys; any evidence row added to it is verbatim in its repository's
    docs bundle (check_evidence) and appears in the item."""
    import sys
    sys.path.insert(0, str(ROOT / "benchmark/claims_r5"))
    from check_evidence import check_evidence
    frozen = {k["key"] for k in json.loads((DIR / "frozen_keys.json").read_text(encoding="utf-8"))["keys"]}
    ctl = json.loads((DIR / "triage_controls_key.json").read_text(encoding="utf-8"))["controls"]
    assert [c["id"] for c in ctl] == ["T001", "T002", "T025"]
    assert [c["source"]["key"] for c in ctl] == ["mberto79/XCALibre.jl#3", "idaholab/moose#4", "idaholab/moose#23"]
    for c in ctl:
        assert c["source"]["key"] not in frozen
        item = next(x for x in _items("w1") if x["id"] == c["id"])
        assert item["repo"] == c["source"]["key"].rpartition("#")[0]
        add = c["source"].get("added_evidence", [])
        if add:
            bundle = ROOT / "benchmark/claims_r5/docs" / item["repo"].replace("/", "__")
            assert check_evidence({"doc_evidence": add}, bundle) == []
            assert all(e in item["evidence"] for e in add)
    lst = next(c for c in ctl if c["name"] == "control-lstable")
    assert lst["expected_classes"] == ["L-stable"]
    assert any("L-stable" in e["quote"] for e in lst["source"]["added_evidence"])


def test_controls_have_hit_rules():
    ctl = {c["name"]: c for c in
           json.loads((DIR / "triage_controls_key.json").read_text(encoding="utf-8"))["controls"]}
    for c in ctl.values():
        assert c["hit_rule"].startswith("hit iff"), c["name"]
        for cls in c["expected_classes"]:
            assert f"'{cls}'" in c["hit_rule"], c["name"]
    ms = ctl["control-multistep"]["hit_rule"]
    assert "an extra 'order' is tolerated" in ms and "['order'] alone) are a miss" in ms


def test_no_null_provenance():
    """Every item, controls included, has a repository and a real file and line range for each evidence row, so no
    item stands out by null fields; the brief no longer describes null repo/file/lines."""
    for w in ("w1", "w2"):
        for it in _items(w):
            assert it["repo"], it["id"]
            for e in it["evidence"]:
                assert e["file"] and isinstance(e["lines"], list) and len(e["lines"]) == 2, it["id"]
    brief = (TRI / "TRIAGE_BRIEF.md").read_text(encoding="utf-8")
    for phrase in ("not from a package", "are null when", "not from a documentation file"):
        assert phrase not in brief, phrase


def test_brief_has_no_study_context():
    """The brief (a sandbox input) does not name the study, its stage, a second writer, or controls. The verbatim class
    list line and the class name 'IMEX order' (with its gloss) are the only allowed exceptions."""
    lines = (TRI / "TRIAGE_BRIEF.md").read_text(encoding="utf-8").split("\n")
    class_line = [ln for ln in lines if ln.startswith("order | A-stable |")]
    assert len(class_line) == 1
    rest = "\n".join(ln for ln in lines if ln not in class_line)
    rest = rest.replace("`IMEX order`", "").replace("implicit-explicit", "")
    assert not rest.lstrip().startswith("<!--") and "<!--" not in rest
    for bad in ("IMEX", "imex", "stage", "Stage", "writer", "Writer", "second", "two answers", "other answer",
                "control", "Control", "w1", "w2", "w*", "inter-rater"):
        assert bad not in rest, bad
    assert not re.search(r"\bagreement\b", rest)
    readme = (TRI / "README.md").read_text(encoding="utf-8")
    assert "two blind writers, same model, so blind but not independent" in readme
    assert "README.md" not in (TRI / "SANDBOX_FILES.txt").read_text(encoding="utf-8")
