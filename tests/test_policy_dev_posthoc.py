"""The post hoc disagreement counts agree with the preregistered score they describe.

benchmark/policy_dev/posthoc_disagreements.py only describes where the two readings differ. These tests tie its
counts to agreement.json (written by compare.py), so the notes cannot drift from the scored result.
"""

import importlib.util
import json
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "benchmark" / "policy_dev"
R1, R2 = D / "readings_a1.json", D / "readings_a2.json"


def _load():
    spec = importlib.util.spec_from_file_location("policy_dev_posthoc", D / "posthoc_disagreements.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


posthoc = _load()
ROWS = posthoc.analyse(R1, R2)
SCORE = json.loads((D / "agreement.json").read_text())


def test_rows_match_the_scored_items():
    scored = {r["id"]: r for r in SCORE["items"]}
    assert [r["id"] for r in ROWS] == [r["id"] for r in SCORE["items"]]
    for r in ROWS:
        s = scored[r["id"]]
        assert r["agree"] == s["agree_full"]
        assert r["S"] == s["in_S"]
        assert r["bar"] == (s["in_S"] and not s["excluded"])
        assert (r["kind"] == "equal") == s["agree_full"]
        assert bool(r["patterns"]) == (not s["agree_full"])


def test_field_counts_match_the_score():
    """Per field: the prereg's disagreement count = items not aligned + aligned items with a pattern in it."""
    for key, name in (("bar", "S_minus_18"), ("S", "S"), ("all", "all")):
        sub = [r for r in ROWS if r[key]]
        stats = SCORE["sets"][name]
        assert len(sub) == stats["n"]
        assert sum(r["agree"] for r in sub) == stats["full"]["full_form"]["n_agree"]
        unaligned = sum(r["kind"] not in ("equal", "aligned") for r in sub)
        for field, c in stats["full"]["fields"].items():
            aligned = sum(r["kind"] == "aligned" and any(p[0].split(".")[0] == field for p in r["patterns"])
                          for r in sub)
            assert c["n"] - c["n_agree"] == unaligned + aligned, field


def test_counts_quoted_in_the_notes():
    t = posthoc.tables(ROWS, "bar")
    assert (t["n"], t["n_disagree"]) == (219, 86)
    assert t["kinds"] == {"aligned": 69, "different number of claims": 9, "equal": 133,
                          "form against reason code": 8}
    assert posthoc.tables(ROWS, "all")["n_disagree"] == 86
    assert len(t["patterns"]) == 60
    top = [(p["items"], p["field"], p["example"]) for p in t["patterns"][:10]]
    assert top == [
        (13, "alternative", "zhang_shu_2010_maxprinciple:12"),
        (9, "class_family", "fjordholm_mishra_tadmor_2012_tecno:09"),
        (8, "quantifier.params", "fjordholm_mishra_tadmor_2012_tecno:09"),
        (7, "number of claims", "gottlieb_shu_1998_tvdrk:04"),
        (6, "class_params.time", "heoc_1986_eno3:02"),
        (6, "form or reason code", "henrick_aslam_powers_2005_mapped:05"),
        (5, "class_params.problem", "jiang_shu_1995_weno:03"),
        (5, "class_params.time", "osher_tadmor_1985_convergence:02"),
        (4, "alternative", "jiang_shu_1995_weno:03"),
        (4, "hypotheses", "mfa_oslo_notes:20"),
    ]
    assert t["patterns"][10]["items"] == 3
    for f, n in (("class_family", 15), ("class_params.time", 11), ("class_params.problem", 7),
                 ("class_params.dimension", 7), ("hypotheses", 23), ("alternative", 20), ("property", 1),
                 ("quantifier.params", 8), ("quantifier.data", 6), ("quantifier.cfl", 5),
                 ("quantifier.scheme", 2), ("direction", 2)):
        assert t["fields"][f] == n, f
    assert "scope" not in t["fields"]
