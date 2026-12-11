"""A6 [dispatch:unique] mutation round 2 (entry 20261211T204516Z, part 4): Julia's which() for every A6 decision of
every round-2 toy and for the call the entry names, by julia_a6.run_toy (stub StaticArrays / MuladdMacro, the toy
package included, ext/ after it), and whether the package loads as the entry expects (R8 is not loadable Julia).

A soundness failure is an A6 pick whose method differs from Julia's, or an A6 pick where Julia has no unique method.
Without Julia the check is skipped and says so.

    uv run python benchmark/ec_s4/v4/julia_a6r2.py [--out DIR]   # after run_toys_a6r2.py; DIR/a6/r2/JULIA_A6R2.md
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE))
import julia_a6 as JA  # noqa: E402

TOYS = HERE / "toys" / "a6r2"


def main(out: Path) -> int:
    jl = JA.julia_bin()
    d = out / "a6" / "r2"
    d.mkdir(parents=True, exist_ok=True)
    if not jl:
        (d / "JULIA_A6R2.md").write_text("# A6 round-2 Julia check\n\nSkipped: no Julia found.\n")
        print("skipped: no Julia")
        return 0
    JA.TOYS = TOYS
    ver = JA.julia_version(jl)
    manifest = json.loads((TOYS / "MANIFEST.json").read_text())["toys"]
    rows = {x["id"]: x for x in json.loads((d / "toys_a6r2.json").read_text())}
    res = []
    for t in manifest:
        r = JA.run_toy(jl, t, rows[t["id"]])
        want = t["julia"]["load"]
        r["load_expected"] = want
        r["load_as_expected"] = (r["load"] == "ok") if want == "ok" else bool(r["load"]) and r["load"] != "ok"
        res.append(r)
    fails = [f for r in res for f in r["soundness_failures"]]
    (d / "julia_a6r2.json").write_text(json.dumps({"julia": ver, "toys": res}, indent=1) + "\n")
    L = ["# A6 mutation round 2: Julia's dispatch beside A6's, per round-2 toy", "",
         f"Julia {ver}, which() as in julia_a6.py (entry 20261211T204516Z, part 4). Regenerate: "
         "`uv run python benchmark/ec_s4/v4/julia_a6r2.py` (after run_toys_a6r2.py).", "",
         f"**Soundness failures (A6 picked a method Julia does not pick): {len(fails)}.**", "",
         "| toy | entry | load (expected) | call (reader types) [phase] | A6 | Julia | agree |",
         "|---|---|---|---|---|---|---|"]
    for r in res:
        ld = f"{r['load']} ({r['load_expected']}{'' if r['load_as_expected'] else ', NOT as expected'})"
        for x in r["decisions"]:
            a6 = x["a6"] + (f" {x['a6_method']}" if x["a6_method"] else "")
            ag = {True: "yes", False: "NO"}.get(x.get("agree"), "-")
            L.append(f"| {r['id']} | {r['entry']} | {ld} | {x['f']}({', '.join(str(t) for t in x['types'])}) "
                     f"[{x['phase']}] | {a6} | {x['julia']} | {ag} |".replace("\n", " "))
        if not r["decisions"]:
            L.append(f"| {r['id']} | {r['entry']} | {ld} | (no A6 decision) | - | - | - |".replace("\n", " "))
    L += ["", "## The call each toy's entry line names: expected pick vs Julia", "",
          "| toy | entry | call | expected (entry) | Julia | as expected |", "|---|---|---|---|---|---|"]
    for r in res:
        e = r["expected"]
        L.append(f"| {r['id']} | {r['entry']} | {e['f']}({', '.join(e['types'])}) | {e['pick']} | {e['julia']} | "
                 f"{'yes' if e['as_expected'] else 'NO'} |".replace("\n", " "))
    n_e = sum(1 for r in res if r["expected"]["as_expected"])
    n_l = sum(1 for r in res if r["load_as_expected"])
    L += ["", f"Expected picks met: {n_e} of {len(res)}; loads as expected: {n_l} of {len(res)}.", ""]
    (d / "JULIA_A6R2.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 1 if fails or n_e < len(res) or n_l < len(res) else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    sys.exit(main(Path(a.out)))
