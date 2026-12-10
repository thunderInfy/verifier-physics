"""Static import closure of the re-checkers (ast, no import executed).

Every import statement counts, at module level or inside a function (a lazy import is still code the verdict may
run), relative imports are resolved, and importing a submodule also loads every package __init__.py above it.
irk_recheck.py and recheck_algebra.py must reach none of the modules whose verdicts they re-check (or their
shared algebra, schemes/univariate.py). For every other physverify/*_recheck.py the closure is printed as a table
and its expected reach is pinned below, so a new path to a checked module shows up as a failing comparison.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "physverify"

FORBIDDEN = ("physverify.irk", "physverify.irk_imex", "physverify.irk_box", "physverify.rk_box",
             "physverify.imex_box", "physverify.schemes.univariate")
GUARDED = ("physverify.irk_recheck", "physverify.recheck_algebra")


def _file(mod: str) -> Path | None:
    p = ROOT.joinpath(*mod.split("."))
    if (p / "__init__.py").is_file():
        return p / "__init__.py"
    if p.with_suffix(".py").is_file():
        return p.with_suffix(".py")
    return None


def _is_pkg(mod: str) -> bool:
    f = _file(mod)
    return f is not None and f.name == "__init__.py"


def _parents(mod: str) -> list[str]:
    parts = mod.split(".")
    return [".".join(parts[:i]) for i in range(1, len(parts))]


def _imports(mod: str) -> set[str]:
    """physverify modules named by any import statement in mod (module or function level)."""
    tree = ast.parse(_file(mod).read_text(encoding="utf-8"))
    base = mod if _is_pkg(mod) else mod.rpartition(".")[0]
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            out |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                parts = base.split(".")
                head = ".".join(parts[:len(parts) - node.level + 1])
                src = f"{head}.{node.module}" if node.module else head
            else:
                src = node.module
            out.add(src)
            for a in node.names:   # `from pkg import name`: name may be a submodule
                if _file(f"{src}.{a.name}") is not None:
                    out.add(f"{src}.{a.name}")
    return {m for m in out if m == "physverify" or m.startswith("physverify.")}


def closure(mod: str) -> dict[str, str]:
    """Every physverify module reachable from mod -> the module that first imports it (mod itself -> '')."""
    seen = {mod: ""}
    todo = [mod]
    for p in _parents(mod):
        seen.setdefault(p, mod)
        todo.append(p)
    while todo:
        m = todo.pop()
        for n in sorted(_imports(m)):
            for x in _parents(n) + [n]:
                if x not in seen and _file(x) is not None:
                    seen[x] = m
                    todo.append(x)
    return seen


def _path(seen: dict[str, str], mod: str) -> str:
    chain = [mod]
    while seen[chain[-1]]:
        chain.append(seen[chain[-1]])
    return " <- ".join(chain)


def reached(mod: str) -> dict[str, str]:
    seen = closure(mod)
    return {f: _path(seen, f) for f in FORBIDDEN if f in seen}


def test_walker_sees_lazy_relative_and_package_imports():
    # rk_box_recheck imports irk_box_recheck and irk_recheck inside recheck_stable only
    assert {"physverify.irk_recheck", "physverify.irk_box_recheck"} <= set(closure("physverify.rk_box_recheck"))
    # phi_box_recheck: `from .schemes import univariate as U` loads schemes/__init__.py too
    seen = closure("physverify.phi_box_recheck")
    assert {"physverify.schemes", "physverify.schemes.univariate"} <= set(seen)
    # irk.py reaches irk_recheck lazily (inside _verdict); the walker must see the reverse direction it guards
    assert "physverify.irk_recheck" in closure("physverify.irk")


@pytest.mark.parametrize("mod", GUARDED)
def test_guarded_recheckers_reach_no_checked_module(mod):
    assert reached(mod) == {}, reached(mod)


def test_guarded_closures_are_exactly_these():
    assert set(closure("physverify.recheck_algebra")) == {"physverify", "physverify.recheck_algebra"}
    assert set(closure("physverify.irk_recheck")) == {
        "physverify", "physverify.irk_recheck", "physverify.recheck_algebra", "physverify.rk_box_recheck",
        "physverify.irk_box_recheck", "physverify.verdicts"}


def test_verdict_strings_equal_the_kernel_ones():
    from physverify import verdicts
    from physverify.schemes import checks
    assert (verdicts.VERIFIED, verdicts.REFUTED, verdicts.UNKNOWN) == (checks.VERIFIED, checks.REFUTED,
                                                                        checks.UNKNOWN)
    assert _imports("physverify.verdicts") == set()


# Report for every other re-checker: what of FORBIDDEN it reaches. phi/stencil reach schemes/univariate.py (known,
# fixed separately); rk_box_recheck reaches irk_recheck lazily, which is fine (and clean). Pinned so a change shows.
EXPECTED_OTHERS = {
    "physverify.identify_recheck": set(),
    "physverify.imex_box_recheck": set(),
    "physverify.irk_box_recheck": set(),
    "physverify.phi_box_recheck": {"physverify.schemes.univariate"},
    "physverify.rk_box_recheck": set(),
    "physverify.stencil_box_recheck": {"physverify.schemes.univariate"},
}


def test_every_recheck_module_is_in_the_report():
    found = {f"physverify.{p.stem}" for p in PKG.glob("*_recheck.py")}
    assert found == set(EXPECTED_OTHERS) | {"physverify.irk_recheck"}


def test_report_other_recheckers(capsys):
    rows = []
    for mod in sorted(EXPECTED_OTHERS):
        r = reached(mod)
        rows.append((mod, r))
        print(f"{mod}: " + ("; ".join(r.values()) if r else "none of the checked modules"))
    for mod, r in rows:
        assert set(r) == EXPECTED_OTHERS[mod], (mod, r)
