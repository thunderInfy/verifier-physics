"""Round-1 report follow-up (items E, F, G, J): cause buckets per repository, the per-repository counts, the
documentation-vs-code recomputation (requirement 16), the wrapper listing (requirement 17), and the exploratory
agreement rows (requirement 14, agreement_exploratory.py). Synthetic sources and records only."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "benchmark" / "artifact_harvest"))

import agreement_exploratory as AX                        # noqa: E402
import loader as LO                                       # noqa: E402
import run_round1 as RR                                   # noqa: E402


def E(pos, text, line, file, **kw):
    return {"pos": pos, "text": text, "file": file, "line": line, "via_name": None, "computed": False,
            "outside": False, **kw}


def ART(aid, entries, lines, file, stages=2, **kw):
    a = {"artifact_id": aid, "form": "butcher", "type_T": True, "step_code": False, "inactive": False,
         "file": file, "lines": lines, "stages": stages, "embedded_pair": False, "entries": entries,
         "implicit_zeros": None, "attached_text": [], "remarks": "", "found_by_adjudicator": False,
         "ambiguous": False, "note": "", "doc_code_mismatch": None}
    a.update(kw)
    return a


def _bt(aid, f, a21, b, lines=(1, 2), zeros="0", **kw):
    l1, l2 = lines
    return ART(aid, [E("A[1][1]", zeros, l1, f), E("A[1][2]", zeros, l1, f), E("A[2][1]", a21, l1, f),
                     E("A[2][2]", zeros, l1, f), E("b[1]", b[0], l2, f), E("b[2]", b[1], l2, f)], [l1, l2], f, **kw)


SRC = {
    # repository syn/a: a code table and its documentation tableau (three positions: equal, overlap, mismatch)
    "code.py": "A = [[0, 0, 0.5, 0]]\nb = [1/3, 0.75]\n",
    "doc.py": 'def f():\n    """\n    A = [[0, 0, 1/2, 0]]\n    b = [0.333333, 0.8]\n    """\n',
    "doc2.py": "# A = [[0, 0, \\tfrac{1}{2}, 0]]\n# b = [1/3, 0.75]\n",
    # wrappers
    "w.jl": "A21 = Float32(0.5)\nb = [TF(0.5), T(0.5)]\n",
    "w.f90": "  a21 = real(0.5d0, 4)\n  b = (/ 0.5d0, 0.5d0 /)\n",
    "w.c": "double a21 = (float)0.5;\ndouble b[2] = {0.5, 0.5};\n",
    # repository syn/b: refusals of several causes
    "lit.f90": "  b = (/ 1.d0, 0.d0 /)\n  a21 = 1.d0\n",
    "g13.py": "a21 = 0.5\na21 = 0.25\nA21 = a21\nb = [0, 1]\n",
}


def _loaded():
    arts = {
        "syn/a": [
            _bt("T1.1", "code.py", "0.5", ["1/3", "0.75"]),
            _bt("T1.2", "doc.py", "1/2", ["0.333333", "0.8"], lines=(3, 4), inactive=True,
                doc_code_mismatch={"with": "T1.1", "positions": ["b[2]"]}),
            _bt("T1.3", "doc2.py", "\\tfrac{1}{2}", ["1/3", "0.75"], inactive=True,
                doc_code_mismatch={"with": "code.py:1"}),
        ],
        "syn/w": [
            ART("W1.1", [E("A[2][1]", "0.5", 1, "w.jl"), E("b[1]", "TF(0.5)", 2, "w.jl", computed=True),
                         E("b[2]", "0.5", 2, "w.jl")], [1, 2], "w.jl"),
            ART("W2.1", [E("A[2][1]", "0.5d0", 1, "w.f90"), E("b[1]", "0.5d0", 2, "w.f90"),
                         E("b[2]", "0.5d0", 2, "w.f90")], [1, 2], "w.f90"),
            ART("W3.1", [E("A[2][1]", "0.5", 1, "w.c"), E("b[1]", "0.5", 2, "w.c"), E("b[2]", "0.5", 2, "w.c")],
                [1, 2], "w.c"),
        ],
        "syn/b": [
            ART("B1.1", [E("b[1]", "1.d0", 1, "lit.f90"), E("b[2]", "0.d0", 1, "lit.f90"),
                         E("A[2][1]", "1.d0", 2, "lit.f90")], [1, 2], "lit.f90"),
            ART("B2.1", [E("A[2][1]", "0.5", 1, "g13.py", via_name={"name": "a21", "line": 3}),
                         E("b[1]", "0", 4, "g13.py"), E("b[2]", "1", 4, "g13.py")], [3, 4], "g13.py"),
            ART("B3.1", [E("A[2][1]", "0.5", 1, "code.py", divisors=["2"]), E("b[1]", "1/3", 2, "code.py"),
                         E("b[2]", "0.75", 2, "code.py")], [1, 2], "code.py"),
        ],
    }
    out = []
    for repo, lst in arts.items():
        for a in lst:
            out.append(LO.evaluate_artifact(a, SRC.get, 6, meta={"repository": repo, "chunk": repo + "__c1of1"}))
    return out


def _report(tmp_path):
    loaded = _loaded()
    (tmp_path / "loader_S6.jsonl").write_text("".join(json.dumps(r, sort_keys=True, default=str) + "\n"
                                                      for r in loaded))
    return loaded, RR.report(tmp_path, 6)


def test_cause_buckets_per_repository(tmp_path):
    loaded, text = _report(tmp_path)
    by = {a["artifact_id"]: a for a in loaded}
    assert by["B1.1"]["cause"] == "typed_entry refused the literal form: Fortran 1.d0-style"
    assert by["B2.1"]["cause"] == "G13 name bound more than once"
    assert by["B3.1"]["cause"] == "G1 invented off-schema field"
    assert "| typed_entry refused the literal form: Fortran 1.d0-style | 0 | 1 | 0 | 1 |" in text
    assert "| G13 name bound more than once | 0 | 1 | 0 | 1 |" in text
    assert RR.LITERAL_FORM_NOTE in text and "not from the repository" in text
    # per repository: G13 refusal, the invented field, padding zeros
    row_b = next(ln for ln in text.splitlines() if ln.startswith("| syn/b | ") and "divisors" in ln)
    cells = [c.strip() for c in row_b.strip("|").split("|")]
    assert cells[2] == "1" and cells[13] == "1" and cells[14] == "divisors"


def test_per_repository_call_sign_and_b2_split():
    def art(repo, **guards):
        g = {"G1": {"pass": True, "problems": []}, **guards}
        return {"repository": repo, "row": "maximal_literal_refusal", "artifact_id": "x", "chunk": "c", "guards": g}
    no = {"pass": False, "problems": ["p"]}
    loaded = [art("r/a", call=no), art("r/a", sign=no), art("r/a", call=no, sign=no),
              art("r/b", hidden_factor={"pass": False, "kinds": ["hidden", "hidden"]}),
              art("r/b", hidden_factor={"pass": False, "kinds": ["stage"]}),
              art("r/b", hidden_factor={"pass": False, "problems": ["old result, no kinds"]})]
    text = RR._per_repo_section(loaded)
    head = next(ln for ln in text.splitlines() if ln.startswith("| repository"))
    assert "literal inside call (artifacts)" in head and "B2 stage vector (artifacts; none expected)" in head
    rows = {ln.split("|")[1].strip(): [c.strip() for c in ln.strip("|").split("|")]
            for ln in text.splitlines() if ln.startswith("| r/")}
    assert rows["r/a"][3:7] == ["2", "2", "0", "0"]
    assert rows["r/b"][3:7] == ["0", "0", "2", "1"]


def test_doc_code_recomputed(tmp_path):
    loaded, text = _report(tmp_path)
    pairs, notes = RR.doc_code_pairs(loaded)
    assert sorted((d["artifact_id"], c["artifact_id"]) for d, c in pairs) == [("T1.2", "T1.1"), ("T1.3", "T1.1")]
    assert "| adjudicator's doc_code_mismatch flags (artifacts) | 2 |" in text
    assert "| pairs with a mechanical mismatch | 1 |" in text
    assert "| positions: exact-equal |" in text
    assert "| positions: consistent by overlap only | 1 |" in text           # b[1]: a box against a point
    assert "| positions: mismatch | 1 |" in text                            # b[2]: 0.8 against 0.75
    assert "| positions: doc not typable | 1 |" in text                     # \tfrac{1}{2}
    assert "| syn/a | doc.py / code.py |" in text and "| b[2] | `0.8` | `0.75` |" in text
    assert "agree" not in text.split("Documentation vs code")[1].split("####")[0].replace("agreement", "")


def test_wrappers_listed_and_narrowing_under_the_intended_table_heading(tmp_path):
    loaded, text = _report(tmp_path)
    ws = {(a["artifact_id"], w["pos"]): w for a in loaded for w in a["wrappers"]}
    assert ws[("W1.1", "A[2][1]")]["wrapper"] == "Float32" and ws[("W1.1", "A[2][1]")]["narrowing"]
    assert ws[("W1.1", "b[1]")]["wrapper"] == "TF" and ws[("W1.1", "b[1]")]["computed"] is True
    assert not ws[("W1.1", "b[1]")]["narrowing"]
    assert ws[("W2.1", "A[2][1]")]["wrapper"] == "real(..,4)" and ws[("W2.1", "A[2][1]")]["narrowing"]
    assert ws[("W3.1", "A[2][1]")]["wrapper"] == "(float)" and ws[("W3.1", "A[2][1]")]["narrowing"]
    sec = text.split(f"#### {RR.INTENDED_TABLE_HEADING}")[1].split("### Entries")[0]
    assert RR.INTEGER_QUOTIENT_HEADING in sec
    assert "`Float32`" in sec and "`real(..,4)`" in sec and "`(float)`" in sec and "`TF`" not in sec
    assert "| syn/w | W1.1 |" in text and "`TF`" in text


def test_no_wrappers_one_sentence(tmp_path):
    loaded = [a for a in _loaded() if not a["wrappers"]]
    assert RR._wrapper_section(loaded).endswith("such as TF(0.5) or Float32(..)).")


# ---------------------------------------------------------------- requirement 14: exploratory agreement rows

def _rec(entries, ambiguous=False, extra=None):
    a = ART("T1.1", entries, [1, 2], "m.py", ambiguous=ambiguous)
    if extra:
        a["entries"][0].update(extra)
    return {"repository": "x", "commit": "c", "regions": [{"id": "T0001", "outcome": "artifacts", "reason": None,
                                                           "note": "", "artifacts": [a]}]}


def _chunk(d, n_pos, n_agree, ambiguous=False, extra=None):
    ents = [E(f"b[{i}]", "0.5", 2, "m.py") for i in range(1, n_pos + 1)]
    q = [dict(e, text="0.25") if i >= n_agree else dict(e) for i, e in enumerate(ents)]
    adj = _rec(ents, ambiguous)
    adj["matching"] = [{"artifact_id": "T1.1", "P_id": "T1.1", "Q_id": "T1.1", "L_id": None}]
    adj["unmatched"] = {"P": [], "Q": [], "L": []}
    d.mkdir(parents=True)
    (d / "adjudicated.json").write_text(json.dumps(adj))
    (d / "record_P.json").write_text(json.dumps(_rec([dict(e) for e in ents], extra=extra)))
    (d / "record_Q.json").write_text(json.dumps(_rec(q)))


def test_exploratory_repository_weighted_row(tmp_path, capsys):
    _chunk(tmp_path / "o__big__c1of2", 3, 3)
    _chunk(tmp_path / "o__big__c2of2", 3, 3, extra={"divisors": ["2"]})
    _chunk(tmp_path / "o__small__c1of1", 2, 0, ambiguous=True)
    res = AX.analyse(tmp_path)
    head = AX.EA.analyse(tmp_path)
    assert res["pooled_entry_pq_agreement"] == head["pooled"]["entry"]["pq_raw_agreement"] == 6 / 8
    assert res["repository_weighted_entry_pq_agreement"] == 0.5
    assert res["driver_excluded"] == {"repository": "o__big", "share_of_positions": 0.75, "pooled_without_it": 0.0}
    b = res["disagreement_buckets"]
    assert b["o__small"]["brief ambiguity (our wording) | P vs Q: disagree"] == 2
    assert "brief ambiguity (our wording) | P vs Q: disagree" not in b.get("o__big", {})
    assert res["invented_off_schema_fields"]["o__big"] == {"P": 1, "Q": 0, "adjudicated": 0}
    assert AX.main([str(tmp_path), "--md", str(tmp_path / "x.md")]) == 0
    md = (tmp_path / "x.md").read_text()
    assert "EXPLORATORY: each repository weighted equally | 0.5000" in md
    assert "EXPLORATORY: pooled with o__big excluded" in md
    assert "pooled (the headline definition, unchanged) | 0.7500" in md


def test_exploratory_no_driver_sentence(tmp_path):
    _chunk(tmp_path / "o__a__c1of1", 2, 2)
    _chunk(tmp_path / "o__b__c1of1", 2, 1)
    res = AX.analyse(tmp_path)
    assert res["driver_excluded"] is None
    assert "No repository holds more than half" in AX.markdown(res)
