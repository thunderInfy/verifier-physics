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
    "Base.:(==)(a::Float64, b::Float64) = true\n",       # not in the operator list
    "flux(a::Float64, b::Float64) = a * b\n",
])
def test_these_do_not_fire(src):
    assert scan(src) == [], src


# ---- amendment A2.1: Union members, Union bounds, Vararg (benchmark/prereg/20261210T093128Z-ec-s4-amendment-a2-1.md)

@pytest.mark.parametrize("src", [
    "Base.:+(a::Union{Float64, MyT}, b::Float64) = a\n",
    "Base.:+(a::Union{Float64, MyT}, b::Union{MyB, Real}) = a\n",
    "Base.:+(a::Union{Union{MyA, Real}, MyB}, b::Real) = a\n",       # nested Unions are flattened
    "Base.:+(a::Base.Union{MyA, Integer{T}} , b) = a\n",
    "Base.:*(a::T, b::T) where {T<:Union{Float64, MyT}} = a\n",
    "Base.:*(a::T, b::T) where T<:Union{Float64, MyT} = a\n",
    "Base.:*(a::Union{T, MyB}, b::Real) where {T<:Real} = a\n",      # a type variable member: its bound
    "Base.:+(xs::Float64...) = xs\n",
    "Base.:+(xs::Vararg{Real}) = xs\n",
    "Base.:+(xs::Vararg{Real, 3}) = xs\n",
    "Base.:+(xs::Vararg{T, N}) where {T<:AbstractFloat, N} = xs\n",
    "Base.:+(xs::Union{Float64, MyT}...) = xs\n",
    "Base.:+(xs::Vararg) = xs\n",
    "Base.:+(a::Union{MyA, typeof(f)}, b::Float64) = a\n",          # unreadable Union: counts as builtin
    "Base.:+(a::Union{MyA,, MyB}, b::Float64) = a\n",
    "Base.:+(xs::Vararg{}) = xs\n",
])
def test_a21_operator_fires(src):
    hits = scan(src)
    assert hits and hits[0].name in ("+", "*") and hits[0].where == "toy.jl:1", (src, hits)


@pytest.mark.parametrize("src", [
    # A2 asserted this did not fire because a Union was in neither list. Under A2.1 `a` now counts as builtin,
    # but `b::MyT` does not, and the operator bullet needs EVERY argument builtin: still no fire.
    "Base.:+(a::Union{Float64, MyT}, b::MyT) = a\n",
    "Base.:+(a::Union{MyA, MyB}, b::Float64) = a\n",
    "Base.:*(a::T, b::T) where {T<:Union{MyA, MyB}} = a\n",
    "Base.:*(a::T, b::T) where T<:Union{MyA, MyB} = a\n",
    "Base.:+(a::MyT, xs::Float64...) = a\n",
    "Base.:+(xs::Vararg{MyT}) = xs\n",
    "Base.:+(xs::Union{MyA, MyB}...) = xs\n",
    "Base.:+(a::Union{}, b::Float64) = b\n",
    "Base.:+(a::Union{Float64, MyT}, b::Union{MyA, MyB}) = a\n",
])
def test_a21_operator_does_not_fire(src):
    assert scan(src) == [], src


@pytest.mark.parametrize("first,fires", [
    ("ln_mean(x::Union{Float64, MyT}, y::Union{Float64, MyT}) = x\n", True),
    ("ln_mean(x::Union{Float32, MyT}, y::Union{Float32, MyT}) = x\n", False),
    ("ln_mean(x::T, y::T) where {T<:Union{AbstractFloat, MyT}} = x\n", True),
    ("ln_mean(x::T, y::T) where {T<:Union{Float32, Integer}} = x\n", False),
    ("ln_mean(xs::Real...) = xs\n", True),
    ("ln_mean(xs::Vararg{Union{MyT, Number}}) = xs\n", True),
    ("ln_mean(xs::Vararg{Float32}) = xs\n", False),
    ("ln_mean(x::Union{Any, MyT}, y::Real) = x\n", True),
])
def test_a21_ln_mean_beside_real(first, fires):
    hits = scan(first + "ln_mean(x::Real, y::Real) = y\n")
    assert bool(hits) is fires, (first, hits)
    if fires:
        assert {h.where for h in hits} == {"toy.jl:1", "toy.jl:2"}


def test_a21_wording_parametric_table_unchanged():
    # A2.1(a): Integer bound fires the operator bullet and is not applicable for ln_mean (the PARAMETRIC table).
    assert dict((c, (a, f)) for c, a, f in PARAMETRIC)["where {T<:Integer}"] == (False, True)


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
    # ADDENDUM_READER_3.md B2 (A3', 2026-12-10; supersedes ad8d006 of ADDENDUM_READER_2.md, which superseded 8363900)
    assert want == "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad"
    assert T.enforced_pin().addendum == "benchmark/ec_s4/ADDENDUM_READER_3.md"
    assert [p.tree for p in T.addendum_pins()][-2:] == ["ad8d00613b9ec0cf799cd4788fedfffb4334794b", want]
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


# ------------------------------------------------------------------- guard supersession (ADDENDUM_READER_2.md, B0)

TREE_OLD = "1" * 40
TREE_NEW = "2" * 40


def _addendum(root, name, tree, extra=""):
    p = root / "benchmark" / "ec_s4" / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f"# {name}\n{extra}\nFreeze: reader = git tree of benchmark/ec_s4/reader {tree}.\n")
    return p


def _pin(prereg, stamp, slug, name, path):
    import hashlib
    prereg.mkdir(parents=True, exist_ok=True)
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    (prereg / f"{stamp}-{slug}.md").write_text(
        f"- {stamp[:4]}-{stamp[4:6]}-{stamp[6:8]} PIN: the file `benchmark/ec_s4/{name}`, sha256 {sha}, committed.\n")
    return sha


def _reader(root, text="x = 1\n"):
    d = root / "benchmark" / "ec_s4" / "reader"
    d.mkdir(parents=True, exist_ok=True)
    (d / "ec_reader.py").write_text(text)
    return d


def _setup(tmp_path, two=True):
    root, prereg = tmp_path, tmp_path / "benchmark" / "prereg"
    old = _addendum(root, "ADDENDUM_READER.md", TREE_OLD)
    s_old = _pin(prereg, "20261210T084238Z", "ec-s4-addendum-reader", "ADDENDUM_READER.md", old)
    (prereg / "20261210T093128Z-other-entry.md").write_text("- 2026-12-10 AMENDMENT not a pin\n")
    new = s_new = None
    if two:
        new = _addendum(root, "ADDENDUM_READER_2.md", TREE_NEW, "B0. supersedes the freeze part")
        s_new = _pin(prereg, "20261210T150000Z", "ec-s4-addendum-reader-2", "ADDENDUM_READER_2.md", new)
    return root, prereg, old, new, s_old, s_new


def test_guard_one_pin(tmp_path):
    root, prereg, old, _, s_old, _ = _setup(tmp_path, two=False)
    pin = T.enforced_pin(prereg, root)
    assert (pin.addendum, pin.sha256, pin.tree) == ("benchmark/ec_s4/ADDENDUM_READER.md", s_old, TREE_OLD)
    assert pin.entry == "20261210T084238Z-ec-s4-addendum-reader.md"


def test_guard_two_pins_enforces_the_latest_and_checks_both(tmp_path):
    root, prereg, old, new, s_old, s_new = _setup(tmp_path)
    pins = T.addendum_pins(prereg, root)
    assert [p.tree for p in pins] == [TREE_OLD, TREE_NEW]
    pin = T.enforced_pin(prereg, root)
    assert (pin.addendum, pin.sha256, pin.tree) == ("benchmark/ec_s4/ADDENDUM_READER_2.md", s_new, TREE_NEW)


def test_guard_tampered_old_addendum_raises(tmp_path):
    root, prereg, old, new, *_ = _setup(tmp_path)
    old.write_text(old.read_text() + "\n")
    with pytest.raises(T.ReaderTreeMismatch, match="ADDENDUM_READER.md"):
        T.enforced_pin(prereg, root)


def test_guard_tampered_new_addendum_raises(tmp_path):
    root, prereg, old, new, *_ = _setup(tmp_path)
    new.write_text(new.read_text().replace(TREE_NEW, "3" * 40))
    with pytest.raises(T.ReaderTreeMismatch, match="ADDENDUM_READER_2.md"):
        T.enforced_pin(prereg, root)


def test_guard_two_pins_at_the_same_timestamp_raise(tmp_path):
    root, prereg, old, new, *_ = _setup(tmp_path)
    third = _addendum(root, "ADDENDUM_READER_3.md", "4" * 40)
    _pin(prereg, "20261210T150000Z", "zz-other", "ADDENDUM_READER_3.md", third)
    with pytest.raises(T.ReaderTreeMismatch, match="several addendum pins"):
        T.enforced_pin(prereg, root)


def test_guard_reader_differing_from_the_newest_freeze_raises(tmp_path, capsys):
    root, prereg, *_ = _setup(tmp_path)
    reader = _reader(root)
    tree = T.files_tree_hash(reader)
    # the reader matches only the OLD freeze: refused
    root2, prereg2, *_ = _setup(tmp_path / "b")
    _addendum(root2, "ADDENDUM_READER.md", tree)       # rewrite old with this tree and re-pin it
    for p in prereg2.glob("*addendum-reader.md"):
        p.unlink()
    _pin(prereg2, "20261210T084238Z", "ec-s4-addendum-reader", "ADDENDUM_READER.md",
         root2 / "benchmark" / "ec_s4" / "ADDENDUM_READER.md")
    with pytest.raises(T.ReaderTreeMismatch, match="ADDENDUM_READER_2.md"):
        T.check_reader_tree(reader, root2, use_git=False, prereg_dir=prereg2)
    # the reader matches the NEW freeze: accepted, and the report names the enforced pin
    root3, prereg3, *_ = _setup(tmp_path / "c")
    new3 = _addendum(root3, "ADDENDUM_READER_2.md", tree, "B0. supersedes the freeze part")
    for p in prereg3.glob("*addendum-reader-2.md"):
        p.unlink()
    s_new = _pin(prereg3, "20261210T150000Z", "ec-s4-addendum-reader-2", "ADDENDUM_READER_2.md", new3)
    capsys.readouterr()
    assert T.check_reader_tree(reader, root3, use_git=False, prereg_dir=prereg3) == tree
    out = capsys.readouterr().out
    assert "20261210T150000Z-ec-s4-addendum-reader-2.md" in out and "benchmark/ec_s4/ADDENDUM_READER_2.md" in out
    assert s_new in out and tree in out


def test_guard_on_head_names_the_enforced_pin(capsys):
    capsys.readouterr()
    T.check_reader_tree()
    out = capsys.readouterr().out
    pin = T.enforced_pin()
    assert out.strip() == pin.describe()
    assert len(T.addendum_pins()) >= 1
