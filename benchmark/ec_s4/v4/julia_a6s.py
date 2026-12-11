"""A6 single-method applicability (entry 20261211T223154Z, part 6): Julia's which() for every A6 decision of every S
toy, every single-method call A6 judged yes (read as before, no decision in the certificate), and the call each toy's
entry line names, by julia_a6.run_toy (stub StaticArrays, the toy package included).

A soundness failure is an A6 pick, or a single-method yes, whose method differs from Julia's or where Julia has no
unique method. Refusals are listed with Julia's answer beside them (every MethodError recorded). Without Julia the
check is skipped and says so.

    uv run python benchmark/ec_s4/v4/julia_a6s.py [--out DIR]   # after run_toys_a6s.py; DIR/JULIA_A6S.md
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "a6" / "s"
sys.path.insert(0, str(HERE))
import julia_a6 as JA  # noqa: E402

TOYS = HERE / "toys" / "a6s"
SINGLE = "single-yes"


def run_one(jl, t, row):
    g = dict(row["v4a6"])
    g["a6_decisions"] = list(g.get("a6_decisions") or []) + [
        {"f": s["f"], "types": s["types"], "phase": s["phase"], "outcome": SINGLE, "method": s["method"]}
        for s in g.get("a6_single_yes") or []]
    r = JA.run_toy(jl, t, {"v4a6": g})
    for x in r["decisions"]:
        if x["a6"] == SINGLE:
            x["agree"] = x["julia"] == x["a6_method"]
            if not x["agree"]:
                r["soundness_failures"].append(x)
    r["load_as_expected"] = r["load"] == "ok"
    return r


def main(out: Path) -> int:
    jl = JA.julia_bin()
    out.mkdir(parents=True, exist_ok=True)
    if not jl:
        (out / "JULIA_A6S.md").write_text("# A6 single-method Julia check\n\nSkipped: no Julia found.\n")
        print("skipped: no Julia")
        return 0
    JA.TOYS = TOYS
    ver = JA.julia_version(jl)
    manifest = json.loads((TOYS / "MANIFEST.json").read_text())["toys"]
    rows = {x["id"]: x for x in json.loads((out / "toys_a6s.json").read_text())}
    res = [run_one(jl, t, rows[t["id"]]) for t in manifest]
    fails = [f for r in res for f in r["soundness_failures"]]
    (out / "julia_a6s.json").write_text(json.dumps({"julia": ver, "toys": res}, indent=1) + "\n")
    L = ["# A6 single-method toys: Julia's dispatch beside A6's", "",
         f"Julia {ver}, which() as in julia_a6.py (entry 20261211T223154Z, part 6): every A6 decision, every "
         "single-method call A6 judged yes ('single-yes': read as before) and the call the entry names. Types: E1D "
         "-> E1D{Float64}, SVector -> SVector{3, Float64}, Int, Float64, unknown -> Any. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/julia_a6s.py [--out DIR]` (after run_toys_a6s.py).", "",
         f"**Soundness failures (A6 picked, or judged a single method yes, where Julia picks another method or none): "
         f"{len(fails)}.**", "",
         "| toy | entry | load | call (reader types) [phase] | A6 | Julia | agree |", "|---|---|---|---|---|---|---|"]
    for r in res:
        for x in r["decisions"]:
            a6 = x["a6"] + (f" {x['a6_method']}" if x["a6_method"] else "")
            ag = {True: "yes", False: "NO"}.get(x.get("agree"), "-")
            L.append(f"| {r['id']} | {r['entry']} | {r['load']} | {x['f']}({', '.join(str(t) for t in x['types'])}) "
                     f"[{x['phase']}] | {a6} | {x['julia']} | {ag} |".replace("\n", " "))
        if not r["decisions"]:
            L.append(f"| {r['id']} | {r['entry']} | {r['load']} | (no A6 decision, no single-method yes) | - | - | - |")
    L += ["", "## The call each toy's entry line names: expected pick vs Julia", "",
          "| toy | entry | call | expected (entry) | Julia | as expected |", "|---|---|---|---|---|---|"]
    for r in res:
        e = r["expected"]
        L.append(f"| {r['id']} | {r['entry']} | {e['f']}({', '.join(e['types'])}) | {e['pick']} | {e['julia']} | "
                 f"{'yes' if e['as_expected'] else 'NO'} |".replace("\n", " "))
    n_e = sum(1 for r in res if r["expected"]["as_expected"])
    n_l = sum(1 for r in res if r["load_as_expected"])
    L += ["", f"Expected picks met: {n_e} of {len(res)}; loads: {n_l} of {len(res)}.", ""]
    (out / "JULIA_A6S.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 1 if fails or n_e < len(res) or n_l < len(res) else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    sys.exit(main(Path(a.out)))
