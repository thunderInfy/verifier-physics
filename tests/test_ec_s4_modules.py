"""tests/ec_s4_modules.py: a reader tree imported by a test has no module left over from the tree of another test, and
its guard fails when one is left. The stale module that mattered was `a7_allowlist`: it hooked an evaluator that nobody
ran, recorded no call, and a toy that Julia rejects came out VERIFIED-UNDER."""
import re
import sys
from pathlib import Path

import pytest

from ec_s4_modules import check_a7_binding, ec_s4_modules, load, loaded

V4 = Path(__file__).resolve().parents[1] / "benchmark" / "ec_s4" / "v4"
TOY = V4 / "toys" / "a4v" / "thr_lit_bigfloat_sliver"
A7_STACK = ("a7_allowlist", "dispatch_unique", "evalpoly_sum", "index_allowlist")   # what the old lists left loaded


def read_toy(A):
    """The verdict on the toy, and how many calls A7 had recorded when it judged it."""
    files = {str(p.relative_to(TOY)): p.read_text() for p in sorted(TOY.rglob("*.jl"))}
    seen, apply = [], A.A2.A7.apply
    A.A2.A7.apply = lambda r, f, ext, rec, C: (seen.append(len(rec["calls"])), apply(r, f, ext, rec, C))[1]
    try:
        r = A.check_key(files, "src/flux.jl", "euler1d", name="flux_toy", direction="orientation")
    finally:
        A.A2.A7.apply = apply
    return r["verdict"], sum(seen)


def drop_all_but(keep):
    for n in loaded():
        if n not in keep:
            del sys.modules[n]


def test_guard_fails_on_a_stale_a7_which_records_nothing():
    """The old fault, made on purpose: everything is imported again except the modules the old lists did not name."""
    with ec_s4_modules(V4, "overload_a4") as A:
        assert read_toy(A)[0] == "UNKNOWN"
        assert read_toy(A)[1] > 0
        assert set(A7_STACK) <= set(loaded())
        drop_all_but(A7_STACK)
        with pytest.raises(AssertionError, match="a7_allowlist holds a stale copy of ec_jl, ec_pm, ec_reader"):
            load("overload_a4")
        # without the guard: A7 sees no call and the verdict Julia contradicts comes back
        assert read_toy(sys.modules["overload_a4"]) == ("VERIFIED-UNDER", 0)


@pytest.mark.parametrize("name", ["ec_jl", "ec_pm", "ec_reader"])
def test_guard_names_each_stale_reader_module(name):
    with ec_s4_modules(V4, "svector_ctor"):
        check_a7_binding()
        del sys.modules[name]
        with pytest.raises(AssertionError, match=f"a7_allowlist holds a stale copy of {name}$"):
            load(name)


def test_guard_fails_on_a_stale_svector_ctor():
    with ec_s4_modules(V4, "svector_ctor"):
        del sys.modules["a7_allowlist"]
        with pytest.raises(AssertionError, match="svector_ctor holds an a7_allowlist that is not the loaded one"):
            load("a7_allowlist")


def test_nothing_is_shared_between_two_uses_and_all_is_put_back():
    before, path = {n: sys.modules[n] for n in loaded()}, list(sys.path)
    with ec_s4_modules(V4, "overload_a4") as A:
        read_toy(A)                              # also imports what the reader imports late
        first = {n: sys.modules[n] for n in loaded()}
        assert set(A7_STACK) < set(first)
        with ec_s4_modules(V4, "overload_a4") as B:
            assert B is not A and not [n for n in loaded() if sys.modules[n] is first.get(n)]
            assert read_toy(B)[0] == "UNKNOWN"
        assert {n: sys.modules[n] for n in loaded()} == first
    assert {n: sys.modules[n] for n in loaded()} == before and sys.path == path


def test_no_ec_s4_test_keeps_its_own_list():
    """Removing modules by hand is what went wrong; it is done in one place."""
    own = re.compile(r"sys\.modules\.pop\(|del sys\.modules\[")
    files = [p for p in Path(__file__).parent.glob("test_ec_s4*.py") if p != Path(__file__)]
    assert len(files) > 30 and [p.name for p in files if own.search(p.read_text())] == []
