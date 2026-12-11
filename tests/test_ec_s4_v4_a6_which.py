"""A6 follow-up: Julia's which() on every multi-method decided case (entry
benchmark/prereg/20261211T130528Z-ec-s4-v4-a6-which-check.md, script benchmark/ec_s4/v4/which_a6.py, record
benchmark/ec_s4/v4/out/a6/which.json): the record's shape, its counts against the paper's numbers.tex keys, and the
two dead-method toys M6 and M4 pinned as permanent toys (UNKNOWN under v4+A6, the frozen reader's dead read beside
it). The live Julia test skips when no Julia is found."""
import hashlib
import json
import re
import sys
from pathlib import Path

from conftest import prereg_index
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "benchmark" / "ec_s4" / "v4"
PREREG = ROOT / "benchmark" / "prereg"
ENTRY = PREREG / "20261211T130528Z-ec-s4-v4-a6-which-check.md"
ENTRY_SHA = "48188be804d777f7f5a36d291fbe9c4871f488e3720edde01ef05fae89cf306c"
WHICH = V4 / "out" / "a6" / "which.json"
NUMBERS_TEX = ROOT / "papers" / "scheme-claims" / "numbers.tex"
NAMES = ("ec_poly", "ec_jl", "ec_pm", "ec_reader", "ec_interval", "ec_check", "ec_recheck", "ec_m4", "tripwire",
         "tripwire_a3", "tripwire_v4", "draft_env", "v4_env", "muladd_prepass", "svector_ctor", "evalpoly_sum",
         "dispatch_unique", "julia_a6", "which_a6")
# the two toys on which the frozen most-specific rule reads a method Julia does not call (entry A6, part 8)
DEAD_TOYS = {"default_argument": ("M6", "VERIFIED"), "narrowed_type_parameter": ("M4", "REFUTED")}
KW = dict(name="flux_toy", direction="orientation")


@pytest.fixture(scope="module")
def a6():
    saved = {m: sys.modules.pop(m) for m in NAMES if m in sys.modules}
    path = list(sys.path)
    sys.path.insert(0, str(V4))
    try:
        import dispatch_unique as A
        import which_a6 as W
        yield SimpleNamespace(A=A, W=W)
    finally:
        for m in NAMES:
            sys.modules.pop(m, None)
        sys.modules.update(saved)
        sys.path[:] = path


def toy_files(tid):
    d = V4 / "toys" / "a6" / tid
    src, ext = {}, {}
    for p in sorted(d.rglob("*.jl")):
        rel = str(p.relative_to(d))
        (ext if rel.startswith("ext/") else src)[rel] = p.read_text()
    return src, ext


def test_entry_is_pinned_and_indexed():
    assert hashlib.sha256(ENTRY.read_bytes()).hexdigest() == ENTRY_SHA
    text = ENTRY.read_text()
    assert "ada214e928c87a88d4660bc778c1b2f14d3b54b17e76f4021e94e34c6723808d" in text      # the A6 entry
    assert "written before the check script exists" in text
    assert ENTRY.name in prereg_index().render()


def test_record_shape_and_counts():
    d = json.loads(WHICH.read_text())
    s, rows = d["summary"], d["cases"]
    assert s["entry"] == ENTRY.name and s["julia"].startswith("1.10")
    assert s["N"] == len(rows) > 0
    assert s["K"] == sum(r["dead_method"] for r in rows)
    assert s["not_checkable"] == sum(r["agree"] == "not checkable" for r in rows)
    assert sum(x["N"] for x in s["per_set"].values()) == s["N"]
    assert set(s["per_set"]) == {"c3", "A", "B", "C"}
    # every case tagged [dispatch:unique] by v4+A6 on round 2 (STEP2_A6: B 79, C 19) is in the record
    assert {k: x["tagged"] for k, x in s["per_set"].items()} == {"c3": 0, "A": 0, "B": 79, "C": 19}
    for r in rows:
        assert r["frozen_decided"] or r["tagged"], r["id"]
        assert r["agree"] in ("yes", "no", "not checkable", "no evaluation-phase read")
        assert r["dead_method"] == (r["frozen_decided"] and r["agree"] == "no")
        assert r["items"] and all(i["n_methods"] >= 2 for i in r["items"])
        for i in r["items"]:
            assert {"run", "phase", "f", "types", "frozen_pick", "a6", "a6_pick", "julia", "frozen_agree"} <= set(i)
    assert s["dead_method"] == [{k: r[k] for k in ("set", "id", "truth", "frozen", "v4a6", "dead_ok_under_v4a6")}
                                for r in rows if r["dead_method"]]
    # a dead-method verdict must be UNKNOWN or the truth under v4+A6; an A6 pick must be Julia's
    assert all(x["dead_ok_under_v4a6"] for x in s["dead_method"])
    assert s["a6_soundness_failures"] == 0


def test_numbers_tex_keys_are_the_record():
    s = json.loads(WHICH.read_text())["summary"]
    tex = NUMBERS_TEX.read_text()
    got = dict(re.findall(r"^\\pnset\{(ecdispatch\.\w+)\}\{([^}]*)\}", tex, re.M))
    assert got == {"ecdispatch.n": str(s["N"]), "ecdispatch.k": str(s["K"]),
                   "ecdispatch.nc": str(s["not_checkable"])}
    # the paper's sentence says every counted case's function has two methods
    assert s["n_methods_max"] == {"2": s["N"]}
    main = (ROOT / "papers" / "scheme-claims" / "main.tex").read_text()
    assert "in every one of them the function has two\nmethods" in main or \
        "in every one of them the function has two methods" in main


@pytest.mark.parametrize("tid", sorted(DEAD_TOYS))
def test_dead_method_toys_are_unknown_under_v4_a6(a6, tid):
    """M6 and M4 stay permanent toys: the frozen resolve reads a method Julia does not call (the frozen verdict is
    pinned from the toy record), and v4+A6 refuses."""
    entry, frozen_verdict = DEAD_TOYS[tid]
    src, ext = toy_files(tid)
    r = a6.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    assert r["verdict"] == "UNKNOWN" and r["certificate"]["reason_code"] == "external call"
    assert r["a6"]["state"] == "refused" and "dispatch:unique" not in r["tags"]
    rec = {x["id"]: x for x in json.loads((V4 / "out" / "a6" / "toys_a6.json").read_text())["a6"]}[tid]
    assert rec["entry"] == entry and rec["frozen"]["reader"] == frozen_verdict
    manifest = {t["id"]: t for t in json.loads((V4 / "toys" / "a6" / "MANIFEST.json").read_text())["toys"]}
    assert manifest[tid]["entry"] == entry


@pytest.mark.parametrize("tid", sorted(DEAD_TOYS))
def test_which_harness_sees_the_dead_method_of_the_toys(a6, tid):
    """Positive control for which_a6's Julia loader: on M6 / M4 the frozen pick is not Julia's pick."""
    jl, _ = a6.W.julia_bin()
    if not jl:
        pytest.skip("no Julia")
    src, ext = toy_files(tid)
    r = a6.A.check_key(src, "src/flux.jl", "euler1d", ext=ext, **KW)
    d = [x for x in r["certificate"]["a6"]["decisions"] if x["f"] == "cons2prim"]
    assert d and all(x["frozen"]["method"] for x in d)
    frozen_pick = d[0]["frozen"]["method"]
    res = a6.W.julia_set("toy", {tid: [("cons2prim", ["SVector", "CompressibleEulerEquations1D"])]}, jl,
                         {tid: (src, ext)})
    assert res[tid]["load"] == "ok"
    jp = a6.W.julia_pick(res[tid]["answers"]["0"])
    assert a6.W.judge(frozen_pick, jp, "ok")[0] == "no", (frozen_pick, jp)
