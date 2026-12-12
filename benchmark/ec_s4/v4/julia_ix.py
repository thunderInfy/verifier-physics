"""Reader-wide index allowlist (entry benchmark/prereg/20261212T012511Z-ec-s4-v4-index-allowlist.md, part 5): every
ix toy in real Julia 1.10.14, with SVector input states (StaticArrays, the real package) and with Vector input states,
before any code of the entry. The driver is julia_a2x.py's (TOY, PROBES, julia_bin, _run, expected_julia), with the
input states converted by `collect` for the Vector run; each toy and input kind runs in its own Julia process.

    uv run python benchmark/ec_s4/v4/julia_ix.py [--out DIR]     # DIR/ix/JULIA_IX.md and DIR/ix/julia_ix.json
"""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
TOYS = HERE / "toys" / "ix"
sys.path.insert(0, str(HERE))
import julia_a2x as JA  # noqa: E402  (driver text and helpers; nothing runs on import)

CONS = "cons(rho, v, p, gamma) = SVector(rho, rho * v, p / (gamma - 1) + 0.5 * rho * v^2)"
assert JA.TOY.count(CONS) == 1
TOY = JA.TOY.replace(CONS, "cons(rho, v, p, gamma) = (ARGS[2] == \"vector\" ? collect : identity)("
                           "SVector(rho, rho * v, p / (gamma - 1) + 0.5 * rho * v^2))")
KINDS = ("svector", "vector")


def run_toy(jl, toy_dir: Path, kind: str, tmp: Path):
    cp = JA._run(jl, TOY, str(toy_dir / "src" / "ToyPkg.jl"), kind, tmp=tmp)
    line = next((x for x in cp.stdout.splitlines() if x.startswith("RESULT\t")), None)
    if line is None:
        return "driver failed", (cp.stdout + cp.stderr)[-600:]
    parts = line.split("\t")
    return parts[1], "\t".join(parts[2:])


def main(out: Path) -> int:
    jl = JA.julia_bin()
    d = out / "ix"
    d.mkdir(parents=True, exist_ok=True)
    if jl is None:
        (d / "JULIA_IX.md").write_text("# Index allowlist toys in Julia\n\nSkipped: no Julia binary found.\n")
        print("skipped: no Julia")
        return 0
    manifest = json.loads((TOYS / "MANIFEST.json").read_text())["toys"]
    with tempfile.TemporaryDirectory(prefix="ix-jl-") as td:
        tmp = Path(td)
        cp = JA._run(jl, JA.PROBES, tmp=tmp)
        if cp.returncode != 0:
            (d / "JULIA_IX.md").write_text("# Index allowlist toys in Julia\n\nSkipped: StaticArrays did not load:\n"
                                           "\n```\n" + cp.stdout[-1500:] + cp.stderr[-1500:] + "\n```\n")
            print(cp.stdout, cp.stderr)
            return 0
        version = next(x for x in cp.stdout.splitlines() if x.startswith("VERSION ")).split(" ", 1)[1]
        probes = [x.split("\t") for x in cp.stdout.splitlines() if x.startswith("PROBE ")]
        probes = [{"id": a.split(" ")[1], "expr": b, "outcome": c} for a, b, c in probes]
        rows = []
        for t in manifest:
            r = {"id": t["id"], "entry": t["entry"]}
            for k in KINDS:
                got, detail = run_toy(jl, TOYS / t["id"], k, tmp)
                r[k] = {"expected": t["julia"][k], "got": got, "detail": detail,
                        "as_expected": JA.expected_julia(t["julia"][k], got)}
            r["as_expected"] = all(r[k]["as_expected"] for k in KINDS)
            rows.append(r)
            print(t["entry"], t["id"], r["svector"]["got"], "|", r["vector"]["got"], flush=True)
    rec = {"julia": jl, "version": version, "probes": probes, "toys": rows}
    (d / "julia_ix.json").write_text(json.dumps(rec, indent=1) + "\n")
    n = sum(r["as_expected"] for r in rows)
    L = ["# Index allowlist toys in Julia (entry 20261212T012511Z, part 5)", "",
         f"Julia and StaticArrays: {version}. Each toy and input kind in its own process: include src/ToyPkg.jl, call "
         "flux_toy(u_ll, u_rr, 1, CompressibleEulerEquations1D(1.4)) at (rho, v, p) = (1.0, 0.1, 1.0) and "
         "(1.2, 0.05, 0.9), the states an SVector or (collect) a Vector; compare with the G3/G4 flux written in the "
         "driver (exact log mean). Run before any code of the entry. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/julia_ix.py`.", "",
         "## Indexing probes (julia_a2x.py's)", "", "| id | expression | outcome |", "|---|---|---|"]
    L += [f"| {p['id']} | `{p['expr']}` | {p['outcome']} |" for p in probes]
    L += ["", "## Toys", "", "| entry | toy | expected (entry) | Julia, SVector states | Julia, Vector states | "
          "as expected |", "|---|---|---|---|---|---|"]
    for r in rows:
        ex = r["svector"]["expected"] if r["svector"]["expected"] == r["vector"]["expected"] else \
            f"{r['svector']['expected']} / {r['vector']['expected']}"
        cells = [r[k]["got"] + (f" ({r[k]['detail'][:50]})" if r[k]["got"].startswith("load error") else "")
                 for k in KINDS]
        L.append(f"| {r['entry']} | {r['id']} | {ex} | {cells[0]} | {cells[1]} | "
                 f"{'yes' if r['as_expected'] else 'NO'} |")
    L += ["", f"{n} of {len(rows)} as the entry says (both input kinds).", ""]
    (d / "JULIA_IX.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    raise SystemExit(main(Path(ap.parse_args().out)))
