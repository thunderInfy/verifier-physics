"""EC s4 addendum A2 (package-level overload tripwire) and the reader tree-hash guard: toy sources only."""
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "benchmark" / "ec_s4" / "run"))

import tripwire as T  # noqa: E402


def scan(src, name="toy.jl"):
    return T.scan_package({name: src})


# the five parametric cases of A2: (where clause, ln_mean applicable, operator fires)
PARAMETRIC = [
    ("where {T<:Real}", True, True),
    ("where {T<:AbstractFloat}", True, True),
    ("where T", True, True),
    ("where {T<:MyType}", False, False),
    ("where {T<:Integer}", False, True),
]


@pytest.mark.parametrize("clause,applicable,_fires", PARAMETRIC)
def test_parametric_ln_mean(clause, applicable, _fires):
    src = (f"ln_mean(x::T, y::T) {clause} = x\n"
           "ln_mean(x::Real, y::Real) = y\n")
    hits = scan(src)
    assert bool(hits) is applicable, hits
    if applicable:
        assert {h.where for h in hits} == {"toy.jl:1", "toy.jl:2"}
        assert all(h.name == "ln_mean" for h in hits)


@pytest.mark.parametrize("clause,_applicable,fires", PARAMETRIC)
def test_parametric_operator(clause, _applicable, fires):
    for src in (f"Base.:*(a::T, b::T) {clause} = a\n",
                f"function Base.:*(a::T, b::T) {clause}\n    a\nend\n"):
        hits = scan(src)
        assert bool(hits) is fires, (src, hits)
        if fires:
            assert hits[0].name == "*" and hits[0].where == "toy.jl:1" and hits[0].form == "qualified"


def test_t_subtype_any_is_unannotated():
    assert scan("Base.:+(a::T, b::MyVec) where {T<:Any} = a\n") == []
    assert scan("Base.:+(a::T, b) where {T<:Any} = a\n")


def test_mixed_operator_is_ordinary_extension():
    assert scan("Base.:*(a::Number, b::MyVec) = MyVec(a .* b.v)\n") == []


def test_float64_operator_fires():
    hits = scan("Base.:*(a::Float64, b::Float64) = 0.0\n")
    assert [(h.name, h.where, h.form) for h in hits] == [("*", "toy.jl:1", "qualified")]


def test_unannotated_operator_fires():
    hits = scan("*(a, b) = 0\n")
    assert [(h.name, h.where, h.form) for h in hits] == [("*", "toy.jl:1", "unqualified")]


@pytest.mark.parametrize("src", [
    "Base.sqrt(x::Float32) = x\n",
    "Base.:^(x::Rational{Int}, y::Integer) = x\n",
    "Base.inv(x::AbstractFloat) = x\n",
    "Base.muladd(a::Real, b::Real, c::Real) = a\n",
    "fma(a, b, c) = a\n",
    "(Base.:-)(a::Number, b::Number) = a\n",
    "(::typeof(exp))(x::Real) = x\n",
    "import Base: log as mylog\nmylog(x::Float64) = x\n",
    "@inline Base.:/(a::Float64, b::Float64)::Float64 = a\n",
    "Base.:*(a::Float64, b::Float64; scale::MyType = 1) = a\n",      # keywords take no part in dispatch
])
def test_other_forms_fire(src):
    assert scan(src), src


@pytest.mark.parametrize("src", [
    "Base.:*(a::Float64, b::MyVec) = b\n",
    "Base.sqrt(x::MyNum) = x\n",
    "Base.:+(a::Union{Float64, MyNum}, b::MyNum) = a\n",
    "Base.:(==)(a::Float64, b::Float64) = true\n",       # not in the operator list
    "flux(a::Float64, b::Float64) = a * b\n",
])
def test_these_do_not_fire(src):
    assert scan(src) == [], src


def test_float32_ln_mean_beside_real_does_not_fire():
    src = ("ln_mean(x::Float32, y::Float32) = x\n"
           "ln_mean(x::Real, y::Real) = y\n")
    assert scan(src) == []


def test_two_real_ln_mean_fire_across_files():
    hits = T.scan_package({"a.jl": "ln_mean(x::Real, y::Real) = x\n",
                           "b/c.jl": "@inline function ln_mean(x::Real, y::Real)\n    y\nend\n"})
    assert [(h.name, h.where) for h in hits] == [("ln_mean", "a.jl:1"), ("ln_mean", "b/c.jl:1")]


def test_ln_mean_and_inv_ln_mean_are_counted_separately():
    src = ("ln_mean(x::Real, y::Real) = x\n"
           "inv_ln_mean(x::Real, y::Real) = y\n")
    assert scan(src) == []
    assert {h.name for h in scan(src + "inv_ln_mean(x, y) = x\n")} == {"inv_ln_mean"}


def test_ln_mean_bare_declaration_is_not_a_method():
    assert scan("function ln_mean end\nln_mean(x::Real, y::Real) = x\n") == []


@pytest.mark.parametrize("src", [
    "Base.:*(a::Float64, (b, c)) = a\n",           # tokenizes, argument list unreadable
    "ln_mean((x, y)) = x\n",
    "Base.:*(a::Float64, b = 1\n",                 # does not tokenize
    "@eval Base.$op(a::MyT, b::MyT) = a\n",        # interpolated name
])
def test_unparseable_signature_fires(src):
    hits = scan(src)
    assert hits and all(h.form == T.UNPARSED for h in hits), hits


def test_tree_hash_guard_passes_on_head():
    want = T.frozen_reader_tree()
    assert want == "83639005c15e05296c467884bbd8a5440b54b981"
    assert T.check_reader_tree() == want
    head = T.git_head_tree()
    if head is not None:
        assert head == want


def test_tree_hash_guard_raises_on_mismatch(tmp_path):
    copy = tmp_path / "reader"
    shutil.copytree(T.READER_DIR, copy, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    assert T.check_reader_tree(copy, use_git=False) == T.frozen_reader_tree()      # an exact copy passes
    with open(copy / "ec_jl.py", "a", encoding="utf-8") as f:
        f.write("\n")
    with pytest.raises(T.ReaderTreeMismatch):
        T.check_reader_tree(copy, use_git=False)
    with pytest.raises(T.ReaderTreeMismatch):
        T.check_reader_tree(expected="0" * 40)


def test_frozen_hash_comes_from_the_pinned_addendum(tmp_path):
    bad = tmp_path / "ADDENDUM_READER.md"
    bad.write_bytes(T.ADDENDUM.read_bytes() + b"\n")
    with pytest.raises(T.ReaderTreeMismatch):
        T.frozen_reader_tree(addendum=bad)
