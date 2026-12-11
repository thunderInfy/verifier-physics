"""Every skip, skipif, importorskip, xfail and early `return` of a test body in tests/*.py is listed in tests/SKIPS.md.

A green run that skipped a test is not evidence for what that test checks, and a skip whose dependency stopped being
there (an untracked file, a commit lost in a rebase) is silent. So each one is listed by file and key, with its
reason and class; a new one fails here until it is listed, and a row whose skip is gone fails as stale.

The key of a site is the name of the function it is in (for a decorator: the function it decorates), or the name a
module-level marker is assigned to (`needs_julia = pytest.mark.skipif(...)`); `<module>` otherwise. A site is a call
of pytest.skip / pytest.mark.skip / pytest.mark.skipif / pytest.importorskip / pytest.xfail / pytest.mark.xfail, or
an `if ...: return` with nothing else in its body inside a `test_*` function. Strings and comments are not read."""
from __future__ import annotations

import ast
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOC = HERE / "SKIPS.md"
SKIP_CALLS = {"skip", "skipif", "importorskip", "xfail"}


def _is_skip_call(node: ast.AST) -> str | None:
    """`pytest.skip(...)`, `pytest.mark.skipif(...)`, ...: the last attribute name, or None."""
    if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
        return None
    f = node.func
    if f.attr not in SKIP_CALLS:
        return None
    base = f.value
    if isinstance(base, ast.Attribute) and base.attr == "mark":
        base = base.value
    return f.attr if isinstance(base, ast.Name) and base.id == "pytest" else None


def _is_bare_skip_mark(node: ast.AST) -> bool:
    """A decorator `@pytest.mark.skip` / `@pytest.mark.xfail` written without a call."""
    return (isinstance(node, ast.Attribute) and node.attr in ("skip", "xfail") and isinstance(node.value, ast.Attribute)
            and node.value.attr == "mark" and isinstance(node.value.value, ast.Name) and node.value.value.id == "pytest")


def sites(path: Path) -> list[tuple[str, int, str]]:
    """(key, line, kind) of every skip site of one file."""
    out: list[tuple[str, int, str]] = []

    def visit(node: ast.AST, key: str, in_test: bool) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for d in node.decorator_list:
                visit(d, node.name, False)
            for d in node.args.defaults + node.args.kw_defaults:
                if d is not None:
                    visit(d, node.name, False)
            for b in node.body:
                visit(b, node.name, node.name.startswith("test"))
            return
        if isinstance(node, ast.ClassDef):
            for d in node.decorator_list:
                visit(d, node.name, False)
            for b in node.body:
                visit(b, key if key != "<module>" else node.name, False)
            return
        if key == "<module>" and isinstance(node, ast.Assign) and len(node.targets) == 1 \
                and isinstance(node.targets[0], ast.Name):
            key = node.targets[0].id
        kind = _is_skip_call(node)
        if kind:
            out.append((key, node.lineno, kind))
            for child in (*node.args, *node.keywords):
                visit(child, key, in_test)
            return
        if _is_bare_skip_mark(node):
            out.append((key, node.lineno, node.attr))
        if in_test and isinstance(node, ast.If) and len(node.body) == 1 and isinstance(node.body[0], ast.Return) \
                and (node.body[0].value is None or isinstance(node.body[0].value, ast.Constant)):
            out.append((key, node.lineno, "return"))
        for child in ast.iter_child_nodes(node):
            visit(child, key, in_test)

    for top in ast.parse(path.read_text(encoding="utf-8")).body:
        visit(top, "<module>", False)
    return out


def found() -> dict[tuple[str, str], list[int]]:
    got: dict[tuple[str, str], list[int]] = {}
    for p in sorted(HERE.glob("*.py")):
        for key, line, _ in sites(p):
            got.setdefault((p.name, key), []).append(line)
    return got


ROW = re.compile(r"^\| `([\w.]+\.py):(\d+)` \| `([^`]+)` \| (expected|other) \| (.+) \|$")


def registered() -> dict[tuple[str, str], list[tuple[int, str, str]]]:
    rows: dict[tuple[str, str], list[tuple[int, str, str]]] = {}
    for line in DOC.read_text(encoding="utf-8").splitlines():
        m = ROW.match(line)
        if m:
            rows.setdefault((m[1], m[3]), []).append((int(m[2]), m[4], m[5]))
    return rows


def test_every_skip_is_registered():
    missing = sorted(set(found()) - set(registered()))
    assert not missing, ("skip sites not listed in tests/SKIPS.md (add a row with its reason and class, or turn the "
                         "skip into a failure if what it needs is on main): "
                         + "; ".join(f"{f} {k} (line {found()[(f, k)][0]})" for f, k in missing))


def test_no_stale_rows():
    stale = sorted(set(registered()) - set(found()))
    assert not stale, f"rows of tests/SKIPS.md whose skip is gone (remove them): {stale}"


def test_every_row_has_a_reason():
    for (f, k), rows in registered().items():
        for _, cls, reason in rows:
            assert len(reason.strip()) > 10, (f, k, cls)


def test_the_scanner_sees_each_form():
    src = '''
import pytest
needs_x = pytest.mark.skipif(True, reason="x")
@pytest.mark.xfail(strict=True)
def test_a():
    pass
@pytest.mark.skip
def test_b():
    pass
def helper():
    pytest.skip("no")
def test_c():
    if not 1:
        return
    "pytest.skip('in a string')"
def test_d():
    pytest.importorskip("z3")
'''
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "t.py"
        p.write_text(src)
        assert sorted((k, kind) for k, _, kind in sites(p)) == sorted([
            ("needs_x", "skipif"), ("test_a", "xfail"), ("test_b", "skip"), ("helper", "skip"), ("test_c", "return"),
            ("test_d", "importorskip")])
