"""imex_order and irk.order list every failing tree (certificate field failing_all, a count and the list in the
reason), not only the first. The first failing tree (`failing`) and the start of the reason are unchanged."""
from __future__ import annotations

import importlib.util
from pathlib import Path

from physverify import irk, irk_imex

DIR = Path(__file__).resolve().parents[1] / "benchmark" / "imex_s1"


def _ladder():
    spec = importlib.util.spec_from_file_location("imex_s1_run_ladder_fa", DIR / "run_ladder.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


L = _ladder()


def _imex(table, mutation, p):
    t = L.build(table)
    if mutation:
        t = L.mutate(t, mutation)
    AE, bE = L.api(t, "A_E")
    AI, bI = L.api(t, "A_I")
    return irk_imex.imex_order(AE, bE, AI, bI, p, field=t.get("field"), check_c=True)


def test_ars443_m10_lists_all_four_failing_trees():
    v = _imex("ARS443", "A_E[5][1]: 1/4 -> 13/50", 3)       # ladder entry (g) M10
    c = v["certificate"]
    assert v["verdict"] == "REFUTED"
    assert c["failing"] == "I[E]"
    assert c["failing_all"] == ["I[E]", "I[E,E]", "I[E,I]", "I[I[E]]"]
    res = {lab: r for lab, _, r in c["residuals"]}
    assert [res[t] for t in c["failing_all"]] == [["1/200"], ["201/20000"], ["1/200"], ["1/400"]]
    assert all(r == ["0"] for lab, r in res.items() if lab not in c["failing_all"])
    assert len(c["residuals"]) == 20
    assert v["reason"].startswith("coloured tree I[E] (order 2): residual ['1/200'] != 0; ")
    assert v["reason"].endswith("; 4 of 20 conditions fail: I[E], I[E,E], I[E,I], I[I[E]]")


def test_ars222_m8_fails_at_i_e_only():
    v = _imex("ARS222", "A_E[3][1]: d -> d + 1/100", 2)      # ladder entry (g) M8: "only" is right here
    assert v["certificate"]["failing_all"] == ["I[E]"]
    assert v["reason"].endswith("; 1 of 6 conditions fail: I[E]")


def test_verified_pair_has_empty_failing_all():
    v = _imex("ARS443", None, 3)
    assert v["verdict"] == "VERIFIED"
    assert v["certificate"]["failing"] is None and v["certificate"]["failing_all"] == []
    assert v.get("reason") is None


def test_order_lists_every_failing_tree():
    # implicit midpoint with b perturbed: order 2 fails at [] (sum b = 101/100) and [t] (sum b c = 101/200)
    v = irk.order([["1/2"]], ["101/100"], 2)
    c = v["certificate"]
    assert v["verdict"] == "REFUTED" and c["failing"] == c["failing_all"][0]
    assert len(c["failing_all"]) == 2
    assert v["reason"].endswith(f"; 2 of 2 conditions fail: {', '.join(c['failing_all'])}")
    w = irk.order([["1/2"]], ["1"], 2)
    assert w["verdict"] == "VERIFIED" and w["certificate"]["failing_all"] == []
