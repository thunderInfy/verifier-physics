"""Round 7 UNDER-SPECIFIED rule (benchmark/claims_r7/PREREG_R7.md item 1) and the link-chain record it reads
(benchmark/claims_r7/link_chain_r7.py, LINK_CHAIN_R7.json)."""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "claims_r7"))

import link_chain_r7 as L  # noqa: E402

PAGE = "docs/src/methods.md"
OPEN_LINE = "- [`Pkg.FamilyRK`](@ref): Fourth-order method with at least five stages."
EV = [{"file": PAGE, "lines": [3, 3], "quote": "[`Pkg.FamilyRK`](@ref): Fourth-order method with at least five stages."}]
SRC = {"src/family.jl": '"""\n    FamilyRK(num_stages, data)\n"""\nstruct FamilyRK\nend\n'}


def bundle(tmp_path, lines):
    p = tmp_path / PAGE
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(lines) + "\n")
    return str(tmp_path)


def record(tmp_path, page_lines, src=None):
    return L.build_record("example/Pkg.jl#0", "Pkg.FamilyRK", EV, bundle(tmp_path, page_lines),
                          L.DictTree(src or SRC), "0" * 40)


def test_open_range_and_no_reachable_example_is_under_specified(tmp_path):
    rec = record(tmp_path, ["# Methods", "", OPEN_LINE])
    assert [o["match"] for o in rec["open_range"]] == ["at least five", "at least five"]   # quote and cited line
    assert rec["docstrings"][0]["files"][0]["path"] == "src/family.jl"
    assert rec["reachable_examples"] == []
    assert L.under_specified(rec)["class"] == L.UNDER_SPECIFIED


def test_reachable_example_naming_the_data_is_not_under_specified(tmp_path):
    src = dict(SRC)
    src["src/family.jl"] = SRC["src/family.jl"].replace("FamilyRK(num_stages, data)",
                                                        "FamilyRK(num_stages, data); see examples/case_a.jl")
    src["examples/case_a.jl"] = "alg = Pkg.FamilyRK(11, tspan, semi)\n"
    rec = record(tmp_path, ["# Methods", "", OPEN_LINE], src)
    ex = [e for e in rec["reachable_examples"] if e["names_data"]]
    assert [e["path"] for e in ex] == ["examples/case_a.jl"]
    assert ex[0]["calls"][0]["line"] == 1
    d = L.under_specified(rec)
    assert d["class"] is None and "examples/case_a.jl:1" in d["why"]


def test_link_from_the_docs_page_reaches_a_bare_elixir_name(tmp_path):
    src = dict(SRC, **{"examples/tree/elixir_case_perk.jl": "ode = FamilyRK(9, tspan, semi)\n"})
    rec = record(tmp_path, ["# Methods", "see elixir_case_perk.jl", OPEN_LINE], src)
    assert [e["path"] for e in rec["reachable_examples"]] == ["examples/tree/elixir_case_perk.jl"]
    assert L.under_specified(rec)["class"] is None


def test_unlinked_example_file_does_not_count(tmp_path):
    """Decision 7(i): an examples/ file nothing links to is code, not a claim."""
    src = dict(SRC, **{"examples/case_b.jl": "alg = FamilyRK(11, tspan, semi)\n"})
    rec = record(tmp_path, ["# Methods", "", OPEN_LINE], src)
    assert rec["reachable_examples"] == []
    assert L.under_specified(rec)["class"] == L.UNDER_SPECIFIED


def test_linked_example_without_a_call_names_no_data(tmp_path):
    src = dict(SRC, **{"examples/other.jl": "alg = SomethingElse(3)\n"})
    rec = record(tmp_path, ["# Methods", "see examples/other.jl", OPEN_LINE], src)
    assert [(e["path"], e["names_data"]) for e in rec["reachable_examples"]] == [("examples/other.jl", False)]
    assert L.under_specified(rec)["class"] == L.UNDER_SPECIFIED


def test_docs_named_member_is_not_only_an_open_range(tmp_path):
    rec = record(tmp_path, ["alg = Pkg.FamilyRK(6, tspan, semi)", "", OPEN_LINE])
    assert [m["line"] for m in rec["docs_named_members"]] == [1]
    assert L.under_specified(rec)["class"] is None


def test_signature_with_a_parameter_name_is_not_a_member(tmp_path):
    rec = record(tmp_path, ["`FamilyRK(num_stages, data)` builds one", "", OPEN_LINE])
    assert rec["docs_named_members"] == []
    assert L.under_specified(rec)["class"] == L.UNDER_SPECIFIED


def test_no_open_range_is_not_under_specified(tmp_path):
    ev = [{"file": PAGE, "lines": [1, 1], "quote": "A fourth-order method."}]
    rec = L.build_record("example/Pkg.jl#1", "Pkg.FamilyRK", ev, bundle(tmp_path, ["A fourth-order method."]),
                         L.DictTree(SRC), "0" * 40)
    assert L.under_specified(rec) == {"class": None, "why": "no open range in the docs the claim cites"}


def test_open_range_patterns():
    assert L.OPEN_RANGE.search("with at least 5 stages")
    assert L.OPEN_RANGE.search("five or more stages")
    assert not L.OPEN_RANGE.search("with exactly five stages")


# ------------------------------------------------ the committed record

def committed():
    return L.load()


def test_committed_record_covers_the_23_baseline_claims():
    doc = committed()
    assert doc["schema"] == L.SCHEMA
    assert [r["claim"] for r in doc["records"]] == L.baseline_ids()
    assert len(doc["records"]) == 23


def test_real_trixi_2_record_gives_under_specified():
    """The real record of trixi-framework/Trixi.jl#2 (PERK4): open range 'at least five' on docs line 220, no
    docs-named member, the PERK4 docstring file has no example link, so UNDER-SPECIFIED (as DESIGN 4.3 found by
    hand)."""
    rec = next(r for r in committed()["records"] if r["claim"] == "trixi-framework/Trixi.jl#2")
    assert {(o["file"], o["line"], o["match"]) for o in rec["open_range"]} == {
        ("docs/src/time_integration.md", 220, "at least five")}
    assert rec["docs_named_members"] == [] and rec["example_links"] == [] and rec["reachable_examples"] == []
    assert [f["path"] for d in rec["docstrings"] for f in d["files"]] == [
        "src/time_integration/paired_explicit_runge_kutta/methods_PERK4.jl"]
    assert L.under_specified(rec)["class"] == L.UNDER_SPECIFIED


def test_committed_record_classifies_only_trixi_2():
    got = {c for c, d in L.classify_all(committed()).items() if d["class"] == L.UNDER_SPECIFIED}
    assert got == {"trixi-framework/Trixi.jl#2"}


def test_trixi_0_and_1_have_docs_named_members():
    recs = {r["claim"]: r for r in committed()["records"]}
    assert [m["line"] for m in recs["trixi-framework/Trixi.jl#0"]["docs_named_members"]] == [165]
    assert [m["line"] for m in recs["trixi-framework/Trixi.jl#1"]["docs_named_members"]] == [192]


def test_cited_pages_hash_as_the_committed_bundle():
    for r in committed()["records"]:
        bdir = os.path.join(ROOT, "benchmark", "claims_r5", "docs", r["claim"].split("#")[0].replace("/", "__"))
        for rel, p in r["pages"].items():
            if p["sha256"] is not None:
                with open(os.path.join(bdir, rel), "rb") as fh:
                    assert hashlib.sha256(fh.read()).hexdigest() == p["sha256"], (r["claim"], rel)


def test_record_was_built_by_this_builder():
    with open(L.__file__, "rb") as fh:
        assert committed()["builder_sha256"] == hashlib.sha256(fh.read()).hexdigest()


def test_record_is_canonical_json():
    with open(L.RECORD) as fh:
        assert fh.read() == L.dumps(json.load(open(L.RECORD)))
