"""Import closure of the re-checkers: static (ast, no import executed) and at run time.

Every import statement counts, at module level or inside a function (a lazy import is still code the verdict may
run), relative imports are resolved, and importing a submodule also loads every package __init__.py above it.
Every physverify/*_recheck.py, and recheck_algebra.py, must reach none of FORBIDDEN: the modules whose verdicts the
re-checks check (the doors), schemes/univariate.py (the doors' Sturm algebra) and schemes/checks.py (which imports
univariate). A module a re-check imports is fine only if its own closure is clean, which the transitive walk
checks. Since 2026-12-10 that holds for all seven re-checks (phi_box_recheck and stencil_box_recheck used to reach
univariate). test_runtime_guard does the same at run time: in a fresh interpreter that refuses to load any FORBIDDEN
module, each of those two re-checks is imported and run on certificates its door produced in this process.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "physverify"

FORBIDDEN = ("physverify.irk", "physverify.irk_imex", "physverify.irk_box", "physverify.rk_box",
             "physverify.imex_box", "physverify.phi_box", "physverify.stencil_box", "physverify.identify",
             "physverify.schemes.univariate", "physverify.schemes.checks")
RECHECKS = tuple(sorted(f"physverify.{p.stem}" for p in PKG.glob("*_recheck.py")))
GUARDED = RECHECKS + ("physverify.recheck_algebra",)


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
    # phi_box: `from .schemes import univariate as U` loads schemes/__init__.py too
    seen = closure("physverify.phi_box")
    assert {"physverify.schemes", "physverify.schemes.univariate"} <= set(seen)
    # checks.py imports univariate itself, so allowlisting schemes.checks would let univariate back in
    assert "physverify.schemes.univariate" in closure("physverify.schemes.checks")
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
    for mod in ("physverify.phi_box_recheck", "physverify.stencil_box_recheck"):
        assert set(closure(mod)) == {"physverify", mod, "physverify.recheck_algebra"}
    assert set(closure("physverify.identify_recheck")) == {"physverify", "physverify.identify_recheck"}
    assert _imports("physverify") == set()       # physverify/__init__.py imports nothing


def test_verdict_strings_equal_the_kernel_ones():
    from physverify import verdicts
    from physverify.schemes import checks
    assert (verdicts.VERIFIED, verdicts.REFUTED, verdicts.UNKNOWN) == (checks.VERIFIED, checks.REFUTED,
                                                                        checks.UNKNOWN)
    assert _imports("physverify.verdicts") == set()


def test_every_recheck_module_is_guarded():
    # the old per-module report pinned phi_box_recheck and stencil_box_recheck as reaching schemes/univariate.py;
    # every re-check is now held to FORBIDDEN by test_guarded_recheckers_reach_no_checked_module
    assert RECHECKS == ("physverify.identify_recheck", "physverify.imex_box_recheck", "physverify.irk_box_recheck",
                        "physverify.irk_recheck", "physverify.phi_box_recheck", "physverify.rk_box_recheck",
                        "physverify.stencil_box_recheck")


# ---------------------------------------------------------------- runtime guard

_CHILD = r"""
import importlib, importlib.abc, json, sys
FORBIDDEN = set(sys.argv[1].split(","))


class Refuse(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path=None, target=None):
        if name in FORBIDDEN:
            raise ImportError("refused: " + name)
        return None


sys.meta_path.insert(0, Refuse())
mod = importlib.import_module(sys.argv[2])
out = [list(mod.recheck(c)) for c in json.loads(sys.stdin.read())]
print(json.dumps({"out": out, "loaded": sorted(m for m in sys.modules if m.startswith("physverify"))}))
"""

_PHI_ITEMS = [{"phi": "max(0, min(min(r*r, 2*r), 3/2))", "form": "phi", "property": "L1"},   # irrational breakpoint
              {"phi": "max(0, min(min(2*r, (1 + r)/2), 2))", "form": "phi", "property": "L4"},
              {"phi": "max(0, min(min(2*r, (1 + 2*r)/3), 2))", "form": "phi", "property": "L3"},   # REFUTED
              {"phi": "(r^2 + r)/(r^2 + 1)", "form": "phi", "property": "L3"},                     # denominators
              {"phi": "max(0, min(1, 0.500000*r))", "form": "phi", "property": "L1"}]              # a box
_LW = {-1: [0, "1/2", "1/2"], 0: [1, 0, -1], 1: [0, "-1/2", "1/2"]}
_UP = {-1: [0, 1], 0: [1, -1]}
_ST_ITEMS = ([{"weights": _UP, "nu_range": ["0", "1"], "property": p} for p in ("positive", "tvd", "von_neumann")]
             + [{"weights": _LW, "nu_range": ["0", "1"], "property": p} for p in ("positive", "tvd", {"order": 2})])


def _door_certs():
    from physverify import phi_box, stencil_box
    out = {}
    for mod, door, items in (("physverify.phi_box_recheck", phi_box, _PHI_ITEMS),
                             ("physverify.stencil_box_recheck", stencil_box, _ST_ITEMS)):
        vs = [door.check(it) for it in items]
        assert all(v["verdict"] in ("VERIFIED", "REFUTED") for v in vs), [v["text"] for v in vs]
        assert {v["verdict"] for v in vs} == {"VERIFIED", "REFUTED"}
        out[mod] = [v["certificate"] for v in vs]
    return out


def _child(mod, stdin):
    import subprocess
    import sys
    return subprocess.run([sys.executable, "-c", _CHILD, ",".join(FORBIDDEN), mod], input=stdin,
                          capture_output=True, text=True, cwd=ROOT, timeout=300)


def test_runtime_guard():
    import json
    for mod, certs in _door_certs().items():
        p = _child(mod, json.dumps(certs))
        assert p.returncode == 0, p.stderr
        got = json.loads(p.stdout)
        assert got["out"] == [[True, None]] * len(certs), got["out"]
        assert set(got["loaded"]) == set(closure(mod)), got["loaded"]


def test_runtime_guard_refuses():
    """The child's finder does refuse: importing a door under it fails."""
    p = _child("physverify.phi_box", "[]")
    assert p.returncode != 0 and "refused: physverify." in p.stderr
