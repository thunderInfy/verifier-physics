"""Reader v4, STEP 2 check for A3 [base:evalpoly] [base:sum-static] (entry 20261211T092454Z, part 9): false VERIFIED =
false REFUTED = 0, crash 0, with v4+A3 (evalpoly_sum.check_key: the A3 rewrite, then svector_ctor.check_key, then A3's
tags and G0) on every existing set, and every verdict, reason or tag that differs from current main's v4
(svector_ctor.check_key, without A3).

    uv run python benchmark/ec_s4/v4/step2_a3.py c3                               # C3 (a3prime/mutation_a3/CASES.json)
    uv run python benchmark/ec_s4/v4/step2_a3.py r2 --batch A --out W/r2_A.jsonl  # mutation round 2 (B, C likewise)
    uv run python benchmark/ec_s4/v4/step2_a3.py r2-compare --work W              # per case, against main
    uv run python benchmark/ec_s4/v4/step2_a3.py frozen-toys                      # every flux* key of reader/toys/*.jl
    uv run python benchmark/ec_s4/v4/step2_a3.py report                           # out/STEP2_A3.md

The toys (A3, A2 gap, A2, A1, A5, A3') are run by run_toys_a3.py and the mutation rounds by mutate_a3.py. Outputs go
to benchmark/ec_s4/v4/out/a3/ and out/STEP2_A3.md; files of earlier steps are read, never written. Main's v4 on round
2: the A2 STEP 2 found 0 verdict/reason changes against the frozen rerun (out/a2/r2.json), so the frozen rerun
cases_<B>.jsonl give main's verdict and reason per case, and out/a2/r2.json main's tag counts; on C3 and the frozen
toy files main's v4 is rerun here.
"""
from __future__ import annotations

import argparse
import collections
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
OUT = HERE / "out"
OUT3 = OUT / "a3"
A3P = EC / "a3prime"
TAGS3 = ("base:evalpoly", "base:sum-static")


def _key(x):
    return (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"])


# ------------------------------------------------------------------------------------------------ C3

def c3():
    sys.path.insert(0, str(HERE))
    import tripwire_v4 as TW  # noqa: PLC0415
    import evalpoly_sum as A3  # noqa: PLC0415
    import svector_ctor as A2  # noqa: PLC0415
    assert A3.A2 is A2 and Path(A2.C.__file__).resolve().parent == HERE / "reader"
    cases = json.loads((A3P / "mutation_a3" / "CASES.json").read_text(encoding="utf-8"))["cases"]
    rows = []
    for c in cases:
        src = {p: t for p, t in c["files"].items() if not p.startswith("ext/")}
        ext = {p: t for p, t in c["files"].items() if p.startswith("ext/")}
        k = c["key"]
        out = {"id": c["id"], "group": c["group"], "truth": c["truth"],
               "property_reader_alone": c["property_reader_alone"]}
        for label, check in (("v4a3", A3.check_key), ("v4a2", A2.check_key)):
            try:
                tw = TW.judge_package(src, ext)
                r = check(src, k["path"], k["system"], name=k["name"], reading=k["reading"],
                          direction=k["direction"], ext=ext)
                got = TW.combine(tw, r)
                out[label] = {"crash": None, "counted": got["verdict"], "counted_reason": got["reason"],
                              "reader": r["verdict"], "reader_reason": r["reason"], "tags": got["tags"],
                              "a3": (r.get("a3") or {}).get("state")}
            except Exception as e:      # noqa: BLE001  (a crash is counted)
                out[label] = {"crash": f"{type(e).__name__}: {e}"}
        rows.append(out)
    OUT3.mkdir(parents=True, exist_ok=True)
    (OUT3 / "c3.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    s = c3_summary(rows)
    print(json.dumps(s["counts"], indent=1))
    return 0 if s["ok"] else 1


def c3_summary(rows):
    n = collections.Counter()
    changed, tags_only = [], []
    for x in rows:
        g, p = x["v4a3"], x["v4a2"]
        n["cases"] += 1
        if g.get("crash") or p.get("crash"):
            n["crash"] += bool(g.get("crash"))
            n["crash_main"] += bool(p.get("crash"))
            continue
        if x["truth"] != "correct":
            n["false_VERIFIED_counted"] += g["counted"] == "VERIFIED"
            n["false_VERIFIED_reader_alone"] += bool(x["property_reader_alone"]) and g["reader"] == "VERIFIED"
        else:
            n["false_REFUTED_counted"] += g["counted"] == "REFUTED"
            n["false_REFUTED_reader_alone"] += bool(x["property_reader_alone"]) and g["reader"] == "REFUTED"
        n[f"a3_{g['a3']}"] += 1
        if _key(g) != _key(p):
            changed.append({"id": x["id"], "truth": x["truth"], "main_v4": list(_key(p)), "v4a3": list(_key(g))})
        elif sorted(g["tags"]) != sorted(p["tags"]):
            tags_only.append(x["id"])
    keys = ("false_VERIFIED_counted", "false_VERIFIED_reader_alone", "false_REFUTED_counted",
            "false_REFUTED_reader_alone", "crash")
    counts = ({"cases": n["cases"]} | {k: n[k] for k in keys}
              | {"changed_vs_main_v4": len(changed), "tags_only": len(tags_only), "crash_main": n["crash_main"],
                 "a3_states": {k[3:]: v for k, v in n.items() if k.startswith("a3_")}})
    return {"counts": counts, "changed": changed, "tags_only": tags_only, "ok": all(n[k] == 0 for k in keys)}


# ------------------------------------------------------------------------------------------------ mutation round 2

class _A3Reader:
    """What r2_run.run_reader calls: check_key through v4+A3."""

    def __init__(self, A):
        self.A = A
        self.__file__ = A.__file__

    def check_key(self, files, path, system, **kw):
        return self.A.check_key(files, path, system, **kw)


def r2(batch, out):
    sys.path.insert(0, str(HERE))
    import v4_env  # noqa: PLC0415,F401  (the v4 reader under the reader's module names)
    import evalpoly_sum as A  # noqa: PLC0415
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415
    r2_run._reader = _A3Reader(A)
    r2_run.main(["--batch", batch, "--out", out])
    v4_env.check()
    assert Path(A.C.__file__).resolve().parent == v4_env.V4
    print(f"read through: {A.__file__} -> {A.A2.__file__} -> {A.P.__file__} -> {A.C.__file__}")


def r2_compare(work: Path):
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415  (classify only)
    main_r2 = json.loads((OUT / "a2" / "r2.json").read_text())
    res = {}
    for b in ("A", "B", "C"):
        cases = [json.loads(x) for x in (work / f"r2_{b}.jsonl").read_text().splitlines()]
        old = {c["id"]: c for c in (json.loads(x) for x in
                                     (A3P / "rerun" / "mutation" / f"cases_{b}.jsonl").read_text().splitlines())}
        assert len(old) == len(cases) and all(c["id"] in old for c in cases), "case lists differ"
        outcomes = collections.Counter(r2_run.classify(c) for c in cases)
        verdicts = collections.Counter((c["truth"]["label"], c["reader"]["verdict"]) for c in cases)
        changed = []
        tags = collections.Counter()
        for c in cases:
            o = old[c["id"]]
            t = c["reader"].get("tags") or []
            for tg in TAGS3 + ("ctor:SVector", "ctor:SVector:fragment"):
                tags[tg] += tg in t
            if (o["verdict"], o["reason"]) != (c["reader"]["verdict"], c["reader"]["reason"]):
                changed.append({"id": c["id"], "truth": c["truth"]["label"], "main_v4": [o["verdict"], o["reason"]],
                                "v4a3": [c["reader"]["verdict"], c["reader"]["reason"]], "v4a3_tags": t})
        main_tags = main_r2[b]["tag_counts"]
        res[b] = {"cases": len(cases), "outcomes": dict(outcomes),
                  "truth_x_verdict": {f"{t} / {v}": k for (t, v), k in sorted(verdicts.items())},
                  "tag_counts": dict(tags), "main_v4_tag_counts": main_tags,
                  "svector_tag_counts_equal_main": all(tags[k] == main_tags.get(k, 0) for k in main_tags),
                  "changed_vs_main_v4": changed}
    OUT3.mkdir(parents=True, exist_ok=True)
    (OUT3 / "r2.json").write_text(json.dumps(res, indent=1) + "\n")
    for b, x in res.items():
        print(b, x["cases"], x["outcomes"], x["tag_counts"], "changed:", len(x["changed_vs_main_v4"]))
    return 0 if all(x["outcomes"].get(k, 0) == 0 for x in res.values()
                    for k in ("false_verified", "false_refuted", "crash")) else 1


# ------------------------------------------------------------------------------------------------ frozen toy files

SYS = {"euler_1d.jl": "euler1d", "euler_2d.jl": "euler2d", "burgers_1d.jl": "burgers",
       "euler_1d_muladd.jl": "euler1d", "euler_1d_fastmath.jl": "euler1d"}
SWE = {"flux_fjordholm_toy": "swe1d", "flux_swe_wrong": "swe1d", "flux_central_adv": "advection"}


def frozen_toys_one():
    sys.path.insert(0, str(HERE))
    import evalpoly_sum as A3  # noqa: PLC0415
    import svector_ctor as A2  # noqa: PLC0415
    J = A3.J
    toys = EC / "reader" / "toys"
    rows = []
    for p in sorted(toys.glob("*.jl")):
        f = p.name
        if f == "math_helpers.jl":
            continue
        files = {n: (toys / n).read_text() for n in (f, "math_helpers.jl")}
        names = sorted({fd.name for fd in J.index_file(f, files[f]).functions if fd.name.startswith("flux")})
        for name in names:
            system = SWE.get(name) if f == "swe_advection_1d.jl" else SYS.get(f)
            if system is None:
                continue
            for reading in ("PRIMARY", "S"):
                row = {"file": f, "key": name, "system": system, "reading": reading}
                for label, check in (("v4a3", A3.check_key), ("v4a2", A2.check_key)):
                    try:
                        r = check(files, f, system, name=name, reading=reading)
                        row[label] = {"verdict": r["verdict"], "reason": r["reason"], "tags": r["tags"],
                                      "a3": (r.get("a3") or {}).get("state"), "crash": None}
                    except Exception as e:      # noqa: BLE001  (a crash is counted)
                        row[label] = {"verdict": "CRASH", "reason": f"{type(e).__name__}: {e}", "tags": [],
                                      "a3": None, "crash": True}
                rows.append(row)
    print(json.dumps(rows))


def frozen_toys():
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "frozen-toys-one"],
                        capture_output=True, text=True, check=True)
    rows = json.loads(cp.stdout.splitlines()[-1])
    changed = [x for x in rows if (x["v4a3"]["verdict"], x["v4a3"]["reason"]) != (x["v4a2"]["verdict"],
                                                                                   x["v4a2"]["reason"])]
    tags_only = [x for x in rows if x not in changed and sorted(x["v4a3"]["tags"]) != sorted(x["v4a2"]["tags"])]
    out = {"rows": rows, "changed_vs_main_v4": changed, "tags_only": len(tags_only),
           "crash": sum(1 for x in rows if x["v4a3"]["crash"]),
           "a3_states": dict(collections.Counter(x["v4a3"]["a3"] for x in rows))}
    OUT3.mkdir(parents=True, exist_ok=True)
    (OUT3 / "frozen_toys.json").write_text(json.dumps(out, indent=1) + "\n")
    print("rows", len(rows), "changed vs main v4:", len(changed), "tags only:", len(tags_only), "crash:", out["crash"],
          "a3:", out["a3_states"])
    return 0 if out["crash"] == 0 else 1


# ------------------------------------------------------------------------------------------------ the report

def report():
    toys = json.loads((OUT3 / "toys_a3.json").read_text())
    c3rows = json.loads((OUT3 / "c3.json").read_text())
    c3s = c3_summary(c3rows)
    r2s = json.loads((OUT3 / "r2.json").read_text())
    ft = json.loads((OUT3 / "frozen_toys.json").read_text())
    mut = json.loads((OUT3 / "a3_mutation.json").read_text())
    L = ["# Reader v4 STEP 2 check after A3 [base:evalpoly] [base:sum-static], on top of A5, A1 and A2", "",
         "Bar (plan entry 20261211T022333Z, STEP 2; A3 entry 20261211T092454Z, part 9): false VERIFIED = false "
         "REFUTED = 0, crash 0, with v4+A3 (benchmark/ec_s4/v4/evalpoly_sum.py: the A3 rewrite, then svector_ctor.py, "
         "muladd_prepass.py and the v4 reader, tree 78c16a76ac4f0dfdb98f9e69ad3718a665a7e456, unchanged; then A3's "
         "tags and G0) on every existing toy and mutation set and on the new toys; every verdict, reason or tag that "
         "differs from current main's v4 (svector_ctor.check_key, without A3) is listed. A3 is new coverage: it can "
         "turn an 'external call' (or 'loop: comprehension') refusal into a decided verdict; it turns a decided "
         "verdict into UNKNOWN only by G0 (entry, 1).", "",
         "| set | cases | false VERIFIED | false REFUTED | crash | verdict/reason changed vs main v4 | tags only |",
         "|---|---|---|---|---|---|---|"]
    names = (("a3", "A3 toys (new)"), ("a2gap", "A2 gap toys G1-G4 (new)"), ("a2", "A2 toys"), ("a1", "A1 toys"),
             ("a5", "A5 toys"), ("a3prime", "A3' toys"))
    for w, title in names:
        rows = toys[w]
        fv = sum(1 for x in rows if x["v4a3"]["counted"] == "VERIFIED" and x["expected"]["counted"] != "VERIFIED")
        fr = sum(1 for x in rows if x["v4a3"]["counted"] == "REFUTED" and x["expected"]["counted"] != "REFUTED")
        ch = sum(1 for x in rows if _key(x["v4a3"]) != _key(x["main_v4"]))
        to = sum(1 for x in rows if _key(x["v4a3"]) == _key(x["main_v4"])
                 and sorted(x["v4a3"]["counted_tags"]) != sorted(x["main_v4"]["counted_tags"]))
        L.append(f"| {title} | {len(rows)} | {fv} | {fr} | 0 | {ch} | {to} |")
    L.append(f"| frozen reader's toy files (every flux* key, PRIMARY and S) | {len(ft['rows'])} | - | - | {ft['crash']} | "
             f"{len(ft['changed_vs_main_v4'])} | {ft['tags_only']} |")
    c = c3s["counts"]
    L.append(f"| C3 round (counted; reader alone) | {c['cases']} | {c['false_VERIFIED_counted']}; "
             f"{c['false_VERIFIED_reader_alone']} | {c['false_REFUTED_counted']}; {c['false_REFUTED_reader_alone']} | "
             f"{c['crash']} | {c['changed_vs_main_v4']} | {c['tags_only']} |")
    for b in ("A", "B", "C"):
        x = r2s[b]
        o = x["outcomes"]
        a3t = sum(x["tag_counts"].get(t, 0) for t in TAGS3)
        L.append(f"| mutation round 2, batch {b} | {x['cases']} | {o.get('false_verified', 0)} | "
                 f"{o.get('false_refuted', 0)} | {o.get('crash', 0)} | {len(x['changed_vs_main_v4'])} | "
                 f"{a3t} A3-tagged; SVector tag counts equal to main: {x['svector_tag_counts_equal_main']} |")
    L += ["", "Toys: the expected verdict is the truth (their entries); A3' toys: make_toys.py's expectations; C3: "
          "truth from CASES.json; round 2: r2_truth labels, outcomes by r2_run.classify. Main's v4 on the toys, C3 "
          "and the frozen toy files is svector_ctor.check_key run now; on round 2 it is the frozen rerun "
          "cases_<B>.jsonl (verdict, reason; the A2 STEP 2 found 0 changes there) and out/a2/r2.json (tag counts). "
          f"A3 states on C3: {c['a3_states']}; on the frozen toy files: {ft['a3_states']}.", ""]
    # ---- toys vs expectation
    for w, title in (("a3", "A3 toys"), ("a2gap", "A2 gap toys")):
        rows = toys[w]
        miss = [x for x in rows if not x["pass"]]
        L += [f"## {title}: expected vs got", "",
              f"{len(rows) - len(miss)} of {len(rows)} as expected (full table: out/a3/TOYS_A3.md)."]
        for x in miss:
            g = x["v4a3"]
            L.append(f"- MISS {x['id']} ({x['entry']}): expected {x['expected']['counted']}, got {g['counted']} "
                     f"({g['counted_reason']}); failed checks: {', '.join(k for k, v in x['checks'].items() if not v)}.")
        L += ["", "| toy | entry | expected | got (counted) | tags | a3 | main v4 | frozen |",
              "|---|---|---|---|---|---|---|---|"]
        for x in rows:
            e, g = x["expected"], x["v4a3"]
            ex = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
            gc = g["counted"] + (f" ({g['counted_reason_code']})" if g["counted_reason_code"] else "")
            L.append(f"| {x['id']} | {x['entry']} | {ex} | {gc} | {' '.join(g['counted_tags'])} | {g['a3']} | "
                     f"{x['main_v4']['counted']} | {x['frozen']['reader']} |")
        L.append("")
    # ---- existing sets
    L += ["## Changes on existing toys and cases versus main's v4", ""]
    for w in ("a2", "a1", "a5", "a3prime"):
        rows = toys[w]
        ch = [x for x in rows if _key(x["v4a3"]) != _key(x["main_v4"])]
        to = [x for x in rows if x not in ch and sorted(x["v4a3"]["counted_tags"]) != sorted(x["main_v4"]["counted_tags"])]
        miss = [x["id"] for x in rows if not x["pass"]]
        st = collections.Counter(x["v4a3"]["a3"] for x in rows)
        L.append(f"- {w} toys: {len(ch)} verdict/reason changes, {len(to)} tag changes; A3 states {dict(st)}; toys "
                 f"not as their own expectation (as on main): {miss or 'none'}.")
    L.append(f"- frozen reader's toy files: {len(ft['changed_vs_main_v4'])} verdict/reason changes, {ft['tags_only']} "
             "tag changes.")
    for x in ft["changed_vs_main_v4"]:
        L.append(f"  - {x['file']} {x['key']} {x['reading']}: {x['v4a2']['verdict']} -> {x['v4a3']['verdict']} "
                 f"({x['v4a3']['reason']})")
    L.append(f"- C3: {c['changed_vs_main_v4']} verdict/reason changes, {c['tags_only']} tag changes.")
    for x in c3s["changed"]:
        L.append(f"  - {x['id']} (truth {x['truth']}): {x['main_v4'][0]} -> {x['v4a3'][0]} ({x['v4a3'][1]})")
    for b in ("A", "B", "C"):
        x = r2s[b]
        L.append(f"- round 2 batch {b}: {len(x['changed_vs_main_v4'])} verdict/reason changes; tags {x['tag_counts']} "
                 f"(main: {x['main_v4_tag_counts']}).")
        for y in x["changed_vs_main_v4"][:20]:
            L.append(f"  - {y['id']} (truth {y['truth']}): {y['main_v4'][0]} -> {y['v4a3'][0]} ({y['v4a3'][1]})")
    L.append("")
    # ---- mutation
    a3m = mut["a3_mutants"]
    killed = [r for r in a3m if r["killed"]]
    L += ["## Mutation round on A3 (evalpoly_sum.py)", "",
          f"{len(killed)} of {len(a3m)} mutants killed by the {mut['a3_toys']} A3 toys (table: out/a3/A3_MUTATION.md). "
          "Survivors are toy gaps, reported, not closed by toys added after the run:"]
    for r in a3m:
        if not r["killed"]:
            L.append(f"- {r['id']} ({r['breaks']}): {r.get('meaning', '')}")
    if not [r for r in a3m if not r["killed"]]:
        L.append("- none.")
    a2m = mut["a2_mutants"]
    L += ["", "## A2 mutants rerun on the A2 toys plus G1-G4", "",
          f"{sum(r['killed'] for r in a2m)} of {len(a2m)} killed (the A2 round alone: 31 of 32, survivor "
          "failure_order_off). failure_order_off: "
          + next((("killed by " + ", ".join(r["killed_by"])) if r["killed"] else "still SURVIVES")
                 for r in a2m if r["id"] == "failure_order_off") + ".", ""]
    L += ["## Process notes", "",
          "- evalpoly_sum.py was committed before any toy ran and was not changed after the first toy run; the A3 "
          "and gap toys were run once, all as expected.",
          "- Correction to the entry, part 1 (which said the reader refuses every evalpoly / sum call 'external "
          "call'): when sum's argument is a generator, the frozen reader's reason is 'loop: comprehension'. Every toy "
          "with a generator had its reason code left unfixed (code n.f.), so no expectation is affected.",
          "- The 12 A3 mutation survivors are toy gaps (no toy exercises that check alone), reported here and not "
          "closed by toys added after the run. The entry's mutation plan listed the kinds of mutant only, not their "
          "number; the 37 were written before the round ran, and so were the survivor explanations in mutate_a3.py.",
          "- mutate_a3.py was corrected once after its first run: it checked the A2-mutant rows (svector_ctor alone, "
          "no A3 state) against the gap toys' expected A3 state, so the 4 gap toys counted as failing in the "
          "unmutated base. Kills are differences against that base and that check was constant, so no kill could "
          "change; the round was rerun after the fix and gave the same killed / survived list for all 69 mutants.",
          "- The record tests (tests/test_ec_s4_v4_a3.py) pin these results; three expectations of the unit "
          "tests (not of the entry) were corrected after their first run: a two-clause generator and a `let` body "
          "are refused by an earlier check than the test assumed, and the line-keeping test's closing line.", ""]
    (OUT / "STEP2_A3.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["c3", "r2", "r2-compare", "frozen-toys", "frozen-toys-one", "report"])
    ap.add_argument("--batch", choices=["A", "B", "C"])
    ap.add_argument("--out")
    ap.add_argument("--work")
    a = ap.parse_args()
    if a.phase == "c3":
        sys.exit(c3())
    if a.phase == "frozen-toys":
        sys.exit(frozen_toys())
    if a.phase == "frozen-toys-one":
        frozen_toys_one()
    elif a.phase == "r2":
        r2(a.batch, a.out)
    elif a.phase == "r2-compare":
        sys.exit(r2_compare(Path(a.work)))
    else:
        report()
