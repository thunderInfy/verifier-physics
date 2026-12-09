"""IMEX stage 2 (d) part 1: internal consistency of the committed coefficient harvest
(benchmark/imex_s2/out/HARVEST.json, HARVEST.md; built by benchmark/imex_s2/harvest.py).

No clone is needed except for the last test, which re-extracts everything from the clones at the record commits and is
skipped when the clone directory is absent (CI has none)."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HARVEST_PY = ROOT / "benchmark/imex_s2/harvest.py"
spec = importlib.util.spec_from_file_location("imex_s2_harvest", HARVEST_PY)
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
DOC = json.loads(h.OUT_JSON.read_text(encoding="utf-8"))


def _entries(tables):
    for name, tb in tables.items():
        rows = [tb["entries"]] if len(tb["shape"]) == 1 else tb["entries"]
        for row in rows:
            for e in row:
                yield name, tb, e


def _table_sets(src):
    if src["status"] == "HARVESTED":
        return [src["tables"]]
    return [c["tables"] for c in src.get("candidates", [])]


def test_inputs_hashes_match_disk():
    for p, digest in DOC["inputs"].items():
        assert hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == digest, p


def test_every_in_scope_key_present_once_and_nothing_else():
    keys, excluded = h.in_scope_keys()
    assert [k["key"] for k in DOC["keys"]] == [k["key"] for k in keys]
    assert len(DOC["keys"]) == 59
    assert len(excluded["limit"]) == 4 and len(excluded["out"]) == 11
    assert DOC["excluded"] == excluded
    rec = json.loads(h.RECONCILED.read_text(encoding="utf-8"))
    assert len(keys) + len(excluded["limit"]) + len(excluded["out"]) == len(rec["keys"])
    for k in DOC["keys"]:
        assert k["status"] in ("HARVESTED", "UNRESOLVED")
        src = DOC["sources"][k["source"]]
        assert src["status"] == k["status"] and src["scheme"] == k["scheme"] and src["repo"] == k["repo"]
        if k["status"] == "HARVESTED":
            assert k["class"] == src["class"]
        else:
            assert "class" not in k and src["reason"]


def test_repos_match_population_archives():
    arch = json.loads(h.ARCHIVES.read_text(encoding="utf-8"))["archives"]
    for repo, m in DOC["repos"].items():
        assert m["record_commit"] == arch[repo]["commit"]
        assert m["tree_sha256"] == arch[repo]["tree_sha256"]
        for p, f in m["files"].items():
            assert re.fullmatch(r"[0-9a-f]{64}", f["sha256"]) and re.fullmatch(r"[0-9a-f]{40}", f["git_blob"]), p
    used = {(s["repo"], s["path"]) for s in DOC["sources"].values() if "path" in s}
    used |= {(s["repo"], e["path"]) for s in DOC["sources"].values() for e in s.get("evidence", [])}
    assert used == {(r, p) for r, m in DOC["repos"].items() for p in m["files"]}


def test_entry_classes_match_their_strings():
    n = 0
    for src in DOC["sources"].values():
        for tables in _table_sets(src):
            for _, _, e in _entries(tables):
                text = e.get("resolved", e["expr"])
                got = h.classify(text)
                assert got["class"] == e["class"], (src["scheme"], e)
                for k in ("decimals", "sympy", "reason", "julia_float_division"):
                    assert got.get(k) == e.get(k), (src["scheme"], e, k)
                n += 1
    assert n > 1000


def test_class_definitions_on_the_text():
    for src in DOC["sources"].values():
        for tables in _table_sets(src):
            for _, _, e in _entries(tables):
                text = e.get("resolved", e["expr"])
                has_dec = bool(re.search(r"\d\.\d|\d\.(?!\d)|\.\d|\d[eE][+-]?\d", text))
                has_sqrt = "√" in text or "sqrt" in text
                if e["class"] == "D":
                    assert has_dec and all(d in text for d in e["decimals"]) and "sympy" not in e
                elif e["class"] == "S":
                    assert not has_dec and has_sqrt and e["sympy"]
                elif e["class"] == "R":
                    assert not has_dec and not has_sqrt and re.fullmatch(r"[0-9+\-*/^() ]+", text), e
                else:
                    assert e["class"] == "X" and e["reason"]


def test_decimals_kept_as_text_not_floats():
    raw = h.OUT_JSON.read_text(encoding="utf-8")
    doc = json.loads(raw, parse_float=lambda s: pytest.fail(f"a JSON float {s} in HARVEST.json"))
    assert doc == DOC
    dbm = DOC["sources"]["CliMA/ClimaTimeSteppers.jl::DBM453"]["tables"]
    assert dbm["A_E"]["entries"][4][3]["expr"] == "0.094194134045674111"   # digit for digit, 17 significant digits
    assert dbm["A_E"]["entries"][2][0]["decimals"] == ["0.94124866143519894"]


def test_per_table_and_per_key_class_rule():
    for src in DOC["sources"].values():
        for tables in _table_sets(src):
            for name, tb in tables.items():
                classes = [e["class"] for _, _, e in _entries({name: tb})]
                assert tb["class"] == h.combine(classes), (src["scheme"], name)
                want = "X" if "X" in classes else "D" if "D" in classes else "S" if "S" in classes else "R"
                assert tb["class"] == want
        if src["status"] == "HARVESTED":
            assert src["class"] == h.combine(t["class"] for t in src["tables"].values())
        for c in src.get("candidates", []):
            if "tables" in c:
                assert c["class"] == h.combine(t["class"] for t in c["tables"].values())


def test_shapes_and_defaults():
    for src in DOC["sources"].values():
        for tables in _table_sets(src):
            assert {"A_E", "b_E", "A_I", "b_I"} <= set(tables)
            n = tables["A_E"]["shape"][0]
            for name, tb in tables.items():
                assert tb["shape"] == ([n, n] if name.startswith("A") else [n])
            for b, a in (("b_E", "A_E"), ("b_I", "A_I")):
                if tables[b]["origin"].startswith("default"):
                    last = tables[a]["entries"][-1]
                    assert [e["expr"] for e in tables[b]["entries"]] == [e["expr"] for e in last]


def test_entries_appear_in_their_recorded_source_text():
    for src in DOC["sources"].values():
        if "path" not in src:
            continue
        for tables in _table_sets(src):
            for name, tb, e in _entries(tables):
                lo, hi = src["definition_lines"]
                if e["origin"] == "builder" or e["origin"].startswith("IMKGTableau beta") and e["expr"] == "0":
                    texts = [v["text"] for v in src["builder"].values()]
                    assert any(e["expr"] in t for t in texts)
                    continue
                if e["origin"] == "default":
                    assert e["expr"] in src["definition_text"]
                    continue
                assert lo <= e["line"] <= hi, (src["scheme"], e)
                assert e["expr"] in tb["source_text"] or e["expr"] in src["definition_text"], (src["scheme"], e)


def test_unresolved_keys_and_candidates():
    unres = sorted(k["key"] for k in DOC["keys"] if k["status"] == "UNRESOLVED")
    assert unres == ["CliMA/ClimaTimeSteppers.jl#18", "CliMA/ClimaTimeSteppers.jl#73", "mberto79/XCALibre.jl#0"]
    ark = DOC["sources"]["CliMA/ClimaTimeSteppers.jl::ARK2GKC"]
    assert [c["label"] for c in ark["candidates"]] == ["paper_version = false", "paper_version = true"]
    eul = DOC["sources"]["mberto79/XCALibre.jl::Euler"]
    assert eul["candidates"] == [] and eul["evidence"]


def test_no_verdict_words_in_output():
    raw = h.OUT_JSON.read_text(encoding="utf-8") + h.OUT_MD.read_text(encoding="utf-8")
    for w in ("VERIFIED", "REFUTED", "PASS", "A-stable", "physverify"):
        assert w not in raw, w


def test_predictions_comparison_rows():
    pred = h.predicted_types()
    rows = {r["key"]: r for r in DOC["predictions"]}
    assert set(rows) == {k["key"] for k in DOC["keys"]}
    for k in DOC["keys"]:
        r = rows[k["key"]]
        assert r["predicted_letter"] == h.predicted_letter(pred[k["key"]])
        if k["status"] == "HARVESTED":
            assert r["harvested"] == k["class"]
            assert r["compare"] == ("agree" if k["class"] == r["predicted_letter"] else "differ")
        else:
            assert r["compare"] == "n/a (UNRESOLVED)"


def test_counts_and_markdown_render_from_json():
    assert DOC["counts"] == h.counts(DOC)
    assert h.OUT_MD.read_text(encoding="utf-8") == h.render_md(DOC)


def test_parser_precedence_small_cases():
    # Julia: a numeric literal juxtaposed with a parenthesis is one factor, tighter than '/': 1 / 2(x) = 1/(2x)
    assert h.classify("1 - 1 / 2(1 - √2 / 2)")["sympy"] == "(1 - (1/(2*((1 - (sqrt(2)/2))))))"
    assert h.classify("-2√2 / 3")["sympy"] == "((-(2*sqrt(2)))/3)"
    assert h.classify("2(3)^2")["sympy"] == "(2*((3))**(2))"
    assert h.classify("1 / 2")["julia_float_division"] is True
    assert h.classify("3")["julia_float_division"] is False
    assert h.classify("0.5 + 1")["class"] == "D"
    assert h.classify("1e-3")["class"] == "D"
    assert h.classify("paper_version")["class"] == "X"
    assert h.classify("exp(1)")["class"] == "X"


CLONES = os.environ.get("IMEX_S2_CLONES", h.DEFAULT_CLONES)


@pytest.mark.skipif(not all(os.path.isdir(os.path.join(CLONES, h.repo_dir(r))) for r in DOC["repos"]),
                    reason="no clones of the stage 2 repositories (CI); run harvest.py --check where they exist")
def test_reextraction_from_clones():
    assert h.main(["--check", "--clones", CLONES]) == 0
