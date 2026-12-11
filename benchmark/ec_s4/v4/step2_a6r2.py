"""Reader v4, A6 mutation round 2 (entry 20261211T204516Z, part 5): STEP 2 rerun of v4+A6 on every existing set,
compared with main's A6 records in out/a6/ (which are read, never written). dispatch_unique.py is not changed by
this round, so no verdict, reason or tag change is expected anywhere; any change is listed.

Phases (outputs in out/a6/r2/):
    uv run python benchmark/ec_s4/v4/step2_a6r2.py toys                       # every toy set, v4+A6 vs out/a6/toys_a6.json
    uv run python benchmark/ec_s4/v4/step2_a6r2.py c3                         # C3 vs out/a6/c3.json
    uv run python benchmark/ec_s4/v4/step2_a6r2.py frozen-toys                # frozen toy files vs out/a6/frozen_toys.json
    uv run python benchmark/ec_s4/v4/step2_a6r2.py r2 --batch A --out W/r2_A.jsonl   # round 2 (B, C likewise)
    uv run python benchmark/ec_s4/v4/step2_a6r2.py r2-compare --work W        # vs out/a6/r2.json
    uv run python benchmark/ec_s4/v4/step2_a6r2.py report                     # out/a6/r2/STEP2_A6R2.md

The c3, frozen-toys, r2 and r2-compare phases are step2_a6.py's own functions with its output directory pointed at
out/a6/r2/.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT6 = HERE / "out" / "a6"
R2OUT = OUT6 / "r2"
sys.path.insert(0, str(HERE))
import step2_a6 as S6  # noqa: E402
import run_toys_a6r2 as RT  # noqa: E402

S6.OUT6 = R2OUT          # step2_a6's phases write here, not over main's records
OLD_SETS = [w for w in RT.SETS if w != RT.R2SET]


def _toy_key(x):
    return {"counted": x["counted"], "counted_reason": x["counted_reason"], "reader": x["reader"],
            "reader_reason": x["reader_reason"], "tags": sorted(x["counted_tags"]), "a6": x["a6"],
            "crash": x.get("crash")}


def toys():
    old = json.loads((OUT6 / "toys_a6.json").read_text())
    out = {}
    for w in OLD_SETS:
        rows = {x["id"]: x for x in RT.sub("v4a6", w)}
        prev = {x["id"]: x for x in old[w]}
        ch = []
        npass = 0
        for t in RT.manifest(w):
            g = rows[t["id"]]
            c = RT.checks(t, g)
            npass += all(c.values())
            a, b = _toy_key(prev[t["id"]]["v4a6"]), _toy_key(g)
            if a != b:
                ch.append({"id": t["id"], "main": a, "now": b})
        out[w] = {"toys": len(rows), "as_expected": npass,
                  "as_expected_main": sum(1 for x in old[w] if all(v for k, v in x["checks"].items() if k != "frozen")),
                  "crash": sum(1 for x in rows.values() if x.get("crash")), "changed_vs_main_record": ch}
        print(w, out[w]["toys"], "as expected", npass, "changed", len(ch), flush=True)
    R2OUT.mkdir(parents=True, exist_ok=True)
    (R2OUT / "step2_toys.json").write_text(json.dumps(out, indent=1) + "\n")
    return 0 if all(not x["changed_vs_main_record"] and not x["crash"] for x in out.values()) else 1


def _c3_key(x):
    return (x.get("crash"), x.get("counted"), x.get("counted_reason"), x.get("reader"), x.get("reader_reason"),
            sorted(x.get("tags") or []), x.get("a6"))


def compare():
    """Per record: the v4+A6 side now vs main's record."""
    res = {}
    old = {x["id"]: x for x in json.loads((OUT6 / "c3.json").read_text())}
    new = json.loads((R2OUT / "c3.json").read_text())
    res["c3"] = {"cases": len(new), "summary": S6.c3_summary(new)["counts"],
                 "changed_vs_main_record": [x["id"] for x in new if _c3_key(x["v4a6"]) != _c3_key(old[x["id"]]["v4a6"])]}
    old = json.loads((OUT6 / "frozen_toys.json").read_text())
    new = json.loads((R2OUT / "frozen_toys.json").read_text())
    ok = {(x["file"], x["key"], x["reading"]): x["v4a6"] for x in old["rows"]}
    nk = {(x["file"], x["key"], x["reading"]): x["v4a6"] for x in new["rows"]}
    res["frozen_toys"] = {"rows": len(new["rows"]), "crash": new["crash"],
                          "changed_vs_main_record": [list(k) for k in sorted(set(ok) | set(nk))
                                                     if ok.get(k) != nk.get(k)]}
    old = json.loads((OUT6 / "r2.json").read_text())
    new = json.loads((R2OUT / "r2.json").read_text())
    res["r2"] = {}
    for b in ("A", "B", "C"):
        o, n = old[b], new[b]
        res["r2"][b] = {"cases": n["cases"], "outcomes": n["outcomes"], "tag_counts": n["tag_counts"],
                        "same_as_main_record": {k: o[k] == n[k] for k in ("cases", "outcomes", "truth_x_verdict",
                                                                           "tag_counts", "changed_vs_main_v4")},
                        "changed_vs_main_v4": len(n["changed_vs_main_v4"])}
    res["toys"] = json.loads((R2OUT / "step2_toys.json").read_text())
    return res


NOTES = [
    "- Round-2 toys R1-R16: 16/16 as expected with v4+A6 on the first run (out/a6/r2/TOYS_A6R2.md); mutation round "
    "35 of 35 killed, 0 equivalent, 0 open, each round-1 survivor killed by the toy the entry planned for it "
    "(out/a6/A6_MUTATION_R2.md). No reader bug: no false VERIFIED, VERIFIED-UNDER or REFUTED and no crash of v4+A6 "
    "on any toy; Julia agrees with all 6 A6 picks of the round-2 toys.",
    "- Two predictions of the entry did not hold; both are about the comparison readers or Julia, not v4+A6, and are "
    "reported, not re-expected. (1) R10 diagonal_variable: the entry predicted the frozen reader (and main's v4) "
    "give a false VERIFIED by reading the diagonal method. They do read it (the frozen resolve treats the unbounded "
    "T as untyped), but then refuse `equations.gamma` read through a parameter typed by a type variable: UNKNOWN "
    "(external call: field equations.gamma (argument type None)). So there is no false verdict there, only a pick "
    "Julia would not make. (2) R8 interpolated_signature: Julia fails to load the file as expected, but the entry "
    "also expected which() to fail; the module keeps the E1D method defined before the bad line, so which() finds it "
    "(src/equations.jl:5).",
    "- R8 kills macro_made_trusted only with text Julia does not load. The entry argues that on loadable packages "
    "the mutant is equivalent (c5 refuses every call of a function with a macro-made method first); we count it "
    "killed because the reader reads that text and the mutant gives a false VERIFIED on it.",
    "- Over-refusals the round pins (truth VERIFIED, or Julia picks a unique method; A6 gives UNKNOWN by its rules): "
    "R1 (two-line forward declaration, already reported in STEP2_A6.md), R3, R4, R5, R6 (coarse c2 / c3 / c4 / c5), R11 "
    "(argument declared Float64 read as a real scalar of unfixed float type), R12, R13 (scan-phase argument type "
    "unknown or abstract), R14 (Base type outside A6's supertype table).",
]


def report():
    res = compare()
    (R2OUT / "step2_a6r2.json").write_text(json.dumps(res, indent=1) + "\n")
    L = ["# STEP 2 rerun after A6 mutation round 2 (entry 20261211T204516Z)", "",
         "v4+A6 (dispatch_unique.py, unchanged by the round) rerun on every existing set and compared item by item "
         "with main's A6 records in out/a6/ (toys_a6.json, c3.json, frozen_toys.json, r2.json). Regenerate: the "
         "phases of `benchmark/ec_s4/v4/step2_a6r2.py`.", "", "## Toy sets (v4+A6)", "",
         "| set | toys | as expected now | as expected in main's record | crash | changed vs main's record |",
         "|---|---|---|---|---|---|"]
    for w, x in res["toys"].items():
        L.append(f"| {w} | {x['toys']} | {x['as_expected']} | {x['as_expected_main']} | {x['crash']} | "
                 f"{len(x['changed_vs_main_record'])} |")
    c = res["c3"]
    L += ["", "## C3", "", f"{c['cases']} cases; " + ", ".join(f"{k} {v}" for k, v in c["summary"].items()) + ".",
          f"Changed vs main's record (verdict, reason, tags, a6 state): {len(c['changed_vs_main_record'])}"
          + (f" ({', '.join(c['changed_vs_main_record'])})" if c["changed_vs_main_record"] else "") + ".", "",
          "## Frozen toy files", "", f"{res['frozen_toys']['rows']} rows, crash {res['frozen_toys']['crash']}, "
          f"changed vs main's record: {len(res['frozen_toys']['changed_vs_main_record'])}.", "",
          "## Mutation round 2 batches A, B, C", "", "| batch | cases | outcomes | changed vs main's v4 | "
          "same as main's A6 record (cases, outcomes, truth x verdict, tags, change list) |", "|---|---|---|---|---|"]
    for b, x in res["r2"].items():
        L.append(f"| {b} | {x['cases']} | {x['outcomes']} | {x['changed_vs_main_v4']} | "
                 f"{', '.join(k for k, v in x['same_as_main_record'].items() if v)}"
                 + ("" if all(x["same_as_main_record"].values()) else
                    "; DIFFERS: " + ", ".join(k for k, v in x["same_as_main_record"].items() if not v)) + " |")
    n = (sum(len(x["changed_vs_main_record"]) for x in res["toys"].values()) + len(c["changed_vs_main_record"])
         + len(res["frozen_toys"]["changed_vs_main_record"])
         + sum(not all(x["same_as_main_record"].values()) for x in res["r2"].values()))
    L += ["", f"**Items that differ from main's A6 records: {n}.**", "", "## Notes (written after the runs)", ""]
    L += NOTES + [""]
    (R2OUT / "STEP2_A6R2.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if n == 0 else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["toys", "c3", "r2", "r2-compare", "frozen-toys", "report"])
    ap.add_argument("--batch", choices=["A", "B", "C"])
    ap.add_argument("--out")
    ap.add_argument("--work")
    a = ap.parse_args()
    if a.phase == "toys":
        sys.exit(toys())
    if a.phase == "c3":
        sys.exit(S6.c3())
    if a.phase == "frozen-toys":
        sys.exit(S6.frozen_toys())
    if a.phase == "r2":
        S6.r2(a.batch, a.out)
    elif a.phase == "r2-compare":
        sys.exit(S6.r2_compare(Path(a.work)))
    else:
        sys.exit(report())
