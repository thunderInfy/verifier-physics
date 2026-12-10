"""After the A3' freeze the frozen A2 + A2.1 scan (benchmark/ec_s4/run/tripwire.py, unchanged) imports ec_jl from
benchmark/ec_s4/reader, which is then the A3' tree. This checks that the scan's hits are the same with the run-13
reader's ec_jl (git tree ad8d006, read from git) and with the A3' draft's ec_jl, on every package we have:
the C3 mutation cases, the A3' toys, every *.jl under benchmark/ec_s4, and the src/ + ext/ of the run-13 clone (if
present; its files are only scanned, as the A3' tripwire does). Writes mutation_a3/A2_ECJL_EQUIVALENCE.md.

Usage: uv run python benchmark/ec_s4/a3prime/a2_ecjl_equivalence.py
"""
from __future__ import annotations

import importlib
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUN13_TREE = "ad8d00613b9ec0cf799cd4788fedfffb4334794b"
CLONE = Path("/home/quetictech/office-persist/structure_grep_clones/trixi-framework__Trixi.jl")


def load_tripwire(reader_dir: Path):
    for m in ("ec_jl", "tripwire"):
        sys.modules.pop(m, None)
    path = list(sys.path)
    sys.path[:0] = [str(reader_dir), str(ROOT / "benchmark" / "ec_s4" / "run")]
    try:
        # tripwire.py puts benchmark/ec_s4/reader on sys.path itself: the ec_jl to test is loaded first
        spec = importlib.util.spec_from_file_location("ec_jl", reader_dir / "ec_jl.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["ec_jl"] = mod
        spec.loader.exec_module(mod)
        t = importlib.import_module("tripwire")
        assert Path(t.J.__file__).resolve().parent == reader_dir.resolve(), t.J.__file__
    finally:
        sys.path[:] = path
        for m in ("ec_jl", "tripwire"):
            sys.modules.pop(m, None)
    return t


def packages():
    out = []
    cases = json.loads((HERE / "mutation_a3" / "CASES.json").read_text())["cases"]
    out += [(f"C3 {c['id']}", sorted(c["files"].items())) for c in cases]
    toys = HERE / "reader" / "toys" / "a3prime"
    for d in sorted(p for p in toys.iterdir() if p.is_dir()):
        out.append((f"toy {d.name}", [(str(p.relative_to(d)), p.read_text()) for p in sorted(d.rglob("*.jl"))]))
    for p in sorted((ROOT / "benchmark" / "ec_s4").rglob("*.jl")):
        out.append((f"file {p.relative_to(ROOT)}", [(p.name, p.read_text(errors="replace"))]))
    if CLONE.exists():
        files = [(str(p.relative_to(CLONE)), p.read_text(errors="replace"))
                 for sub in ("src", "ext") for p in sorted((CLONE / sub).rglob("*.jl"))]
        out.append(("run-13 clone src/ + ext/", files))
    return out


def main():
    tmp = Path(tempfile.mkdtemp(prefix="a2-ecjl-"))
    old = tmp / "reader"
    old.mkdir()
    blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{RUN13_TREE}:ec_jl.py"], capture_output=True,
                          check=True).stdout
    (old / "ec_jl.py").write_bytes(blob)
    T_old = load_tripwire(old)
    T_new = load_tripwire(HERE / "reader")
    pk = packages()
    diff, crash = [], []
    for name, files in pk:
        res = []
        for T in (T_old, T_new):
            try:
                res.append([h.__dict__ for h in T.scan_package(files)])
            except Exception as e:  # noqa: BLE001
                res.append(f"CRASH {type(e).__name__}: {e}")
        if any(isinstance(r, str) for r in res):
            crash.append((name, res))
        elif res[0] != res[1]:
            diff.append((name, res))
    L = ["# A2 scan with the run-13 ec_jl vs the A3' ec_jl", "",
         f"Packages scanned: {len(pk)} (C3 cases, A3' toys, every *.jl under benchmark/ec_s4 one file at a time, "
         f"the run-13 clone's src/ + ext/{'' if CLONE.exists() else ' (absent)'}).",
         f"Run-13 ec_jl: git tree {RUN13_TREE}; A3' ec_jl: benchmark/ec_s4/a3prime/reader.", "",
         f"Packages whose hits differ: {len(diff)}. Packages where either scan raised: {len(crash)}.", ""]
    for name, res in diff + crash:
        L.append(f"- {name}: run-13 {res[0]!r:.400} / A3' {res[1]!r:.400}")
    (HERE / "mutation_a3" / "A2_ECJL_EQUIVALENCE.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if not diff and not crash else 1


if __name__ == "__main__":
    sys.exit(main())
