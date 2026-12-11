"""Reader v4, STEP 2 check for A6 [dispatch:unique] (entry 20261211T105456Z, part 10; amendment 20261211T110315Z):
false VERIFIED = false REFUTED = 0, crash 0, with v4+A6 (dispatch_unique.check_key) on every existing set, and every
verdict, reason or tag that differs from current main's v4 (evalpoly_sum.check_key, without A6).

    uv run python benchmark/ec_s4/v4/step2_a6.py c3                               # C3 (a3prime/mutation_a3/CASES.json)
    uv run python benchmark/ec_s4/v4/step2_a6.py r2 --batch A --out W/r2_A.jsonl  # mutation round 2 (B, C likewise)
    uv run python benchmark/ec_s4/v4/step2_a6.py r2-compare --work W              # per case, against main
    uv run python benchmark/ec_s4/v4/step2_a6.py frozen-toys                      # every flux* key of reader/toys/*.jl
    uv run python benchmark/ec_s4/v4/step2_a6.py report                           # out/STEP2_A6.md

The toys are run by run_toys_a6.py (and julia_a6.py), the mutation round by mutate_a6.py. Outputs go to
benchmark/ec_s4/v4/out/a6/ and out/STEP2_A6.md; files of earlier steps are read, never written. Main's v4 on round 2:
the A3 STEP 2 found 0 verdict/reason changes against the frozen rerun cases_<B>.jsonl (out/a3/r2.json), so those give
main's verdict and reason per case, and out/a3/r2.json main's tag counts; on C3 and the frozen toy files main's v4 is
rerun here.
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
OUT6 = OUT / "a6"
A3P = EC / "a3prime"
TAG = "dispatch:unique"
sys.path.insert(0, str(HERE))
import step2_a3 as S3  # noqa: E402  (SYS, SWE tables; nothing runs on import)


def _key(x):
    return (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"])


# ------------------------------------------------------------------------------------------------ C3

def c3():
    import tripwire_v4 as TW  # noqa: PLC0415
    import dispatch_unique as A6  # noqa: PLC0415
    A3 = A6.A3
    cases = json.loads((A3P / "mutation_a3" / "CASES.json").read_text(encoding="utf-8"))["cases"]
    rows = []
    for c in cases:
        src = {p: t for p, t in c["files"].items() if not p.startswith("ext/")}
        ext = {p: t for p, t in c["files"].items() if p.startswith("ext/")}
        k = c["key"]
        out = {"id": c["id"], "group": c["group"], "truth": c["truth"],
               "property_reader_alone": c["property_reader_alone"]}
        for label, check in (("v4a6", A6.check_key), ("v4a3", A3.check_key)):
            try:
                tw = TW.judge_package(src, ext)
                r = check(src, k["path"], k["system"], name=k["name"], reading=k["reading"],
                          direction=k["direction"], ext=ext)
                got = TW.combine(tw, r)
                out[label] = {"crash": None, "counted": got["verdict"], "counted_reason": got["reason"],
                              "reader": r["verdict"], "reader_reason": r["reason"], "tags": got["tags"],
                              "a6": (r.get("a6") or {}).get("state")}
            except Exception as e:      # noqa: BLE001  (a crash is counted)
                out[label] = {"crash": f"{type(e).__name__}: {e}"}
        rows.append(out)
    OUT6.mkdir(parents=True, exist_ok=True)
    (OUT6 / "c3.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    s = c3_summary(rows)
    print(json.dumps(s["counts"], indent=1))
    return 0 if s["ok"] else 1


def c3_summary(rows):
    n = collections.Counter()
    changed, tags_only = [], []
    for x in rows:
        g, p = x["v4a6"], x["v4a3"]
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
        n[f"a6_{g['a6']}"] += 1
        if _key(g) != _key(p):
            changed.append({"id": x["id"], "truth": x["truth"], "main_v4": list(_key(p)), "v4a6": list(_key(g))})
        elif sorted(g["tags"]) != sorted(p["tags"]):
            tags_only.append(x["id"])
    keys = ("false_VERIFIED_counted", "false_VERIFIED_reader_alone", "false_REFUTED_counted",
            "false_REFUTED_reader_alone", "crash")
    counts = ({"cases": n["cases"]} | {k: n[k] for k in keys}
              | {"changed_vs_main_v4": len(changed), "tags_only": len(tags_only), "crash_main": n["crash_main"],
                 "a6_states": {k[3:]: v for k, v in n.items() if k.startswith("a6_")}})
    return {"counts": counts, "changed": changed, "tags_only": tags_only, "ok": all(n[k] == 0 for k in keys)}


# ------------------------------------------------------------------------------------------------ mutation round 2

class _A6Reader:
    """What r2_run.run_reader calls: check_key through v4+A6."""

    def __init__(self, A):
        self.A = A
        self.__file__ = A.__file__

    def check_key(self, files, path, system, **kw):
        return self.A.check_key(files, path, system, **kw)


def r2(batch, out):
    import v4_env  # noqa: PLC0415,F401  (the v4 reader under the reader's module names)
    import dispatch_unique as A  # noqa: PLC0415
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415
    r2_run._reader = _A6Reader(A)
    r2_run.main(["--batch", batch, "--out", out])
    v4_env.check()
    assert Path(A.C.__file__).resolve().parent == v4_env.V4
    print(f"read through: {A.__file__} -> {A.A3.__file__} -> {A.A3.A2.__file__} -> {A.P.__file__} -> {A.C.__file__}")


def r2_compare(work: Path):
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415  (classify only)
    main_r2 = json.loads((OUT / "a3" / "r2.json").read_text())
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
            for tg in (TAG, "base:evalpoly", "base:sum-static", "ctor:SVector", "ctor:SVector:fragment"):
                tags[tg] += tg in t
            if (o["verdict"], o["reason"]) != (c["reader"]["verdict"], c["reader"]["reason"]):
                changed.append({"id": c["id"], "truth": c["truth"]["label"], "main_v4": [o["verdict"], o["reason"]],
                                "v4a6": [c["reader"]["verdict"], c["reader"]["reason"]], "v4a6_tags": t})
        main_tags = main_r2[b]["tag_counts"]
        res[b] = {"cases": len(cases), "outcomes": dict(outcomes),
                  "truth_x_verdict": {f"{t} / {v}": k for (t, v), k in sorted(verdicts.items())},
                  "tag_counts": dict(tags), "main_v4_tag_counts": main_tags,
                  "other_tag_counts_equal_main": all(tags[k] == main_tags.get(k, 0) for k in main_tags),
                  "changed_vs_main_v4": changed}
    OUT6.mkdir(parents=True, exist_ok=True)
    (OUT6 / "r2.json").write_text(json.dumps(res, indent=1) + "\n")
    for b, x in res.items():
        print(b, x["cases"], x["outcomes"], x["tag_counts"], "changed:", len(x["changed_vs_main_v4"]))
    return 0 if all(x["outcomes"].get(k, 0) == 0 for x in res.values()
                    for k in ("false_verified", "false_refuted", "crash")) else 1


# ------------------------------------------------------------------------------------------------ frozen toy files

def frozen_toys_one():
    import dispatch_unique as A6  # noqa: PLC0415
    A3, J = A6.A3, A6.J
    toys = EC / "reader" / "toys"
    rows = []
    for p in sorted(toys.glob("*.jl")):
        f = p.name
        if f == "math_helpers.jl":
            continue
        files = {n: (toys / n).read_text() for n in (f, "math_helpers.jl")}
        names = sorted({fd.name for fd in J.index_file(f, files[f]).functions if fd.name.startswith("flux")})
        for name in names:
            system = S3.SWE.get(name) if f == "swe_advection_1d.jl" else S3.SYS.get(f)
            if system is None:
                continue
            for reading in ("PRIMARY", "S"):
                row = {"file": f, "key": name, "system": system, "reading": reading}
                for label, check in (("v4a6", A6.check_key), ("v4a3", A3.check_key)):
                    try:
                        r = check(files, f, system, name=name, reading=reading)
                        row[label] = {"verdict": r["verdict"], "reason": r["reason"], "tags": r["tags"],
                                      "a6": (r.get("a6") or {}).get("state"), "crash": None,
                                      "a6_decisions": [f"{d['f']}({', '.join(str(t) for t in d['types'])}) "
                                                       f"[{d['phase']}] -> {d['outcome']} {d.get('method') or ''}"
                                                       for d in ((r.get("certificate") or {}).get("a6") or {})
                                                       .get("decisions", [])]}
                    except Exception as e:      # noqa: BLE001  (a crash is counted)
                        row[label] = {"verdict": "CRASH", "reason": f"{type(e).__name__}: {e}", "tags": [],
                                      "a6": None, "crash": True}
                rows.append(row)
    print(json.dumps(rows))


def frozen_toys():
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "frozen-toys-one"],
                        capture_output=True, text=True, check=True)
    rows = json.loads(cp.stdout.splitlines()[-1])
    changed = [x for x in rows if (x["v4a6"]["verdict"], x["v4a6"]["reason"]) != (x["v4a3"]["verdict"],
                                                                                   x["v4a3"]["reason"])]
    tags_only = [x for x in rows if x not in changed and sorted(x["v4a6"]["tags"]) != sorted(x["v4a3"]["tags"])]
    out = {"rows": rows, "changed_vs_main_v4": changed, "tags_only": [
        {"file": x["file"], "key": x["key"], "reading": x["reading"], "verdict": x["v4a6"]["verdict"],
         "added": sorted(set(x["v4a6"]["tags"]) - set(x["v4a3"]["tags"])),
         "removed": sorted(set(x["v4a3"]["tags"]) - set(x["v4a6"]["tags"])), "a6": x["v4a6"].get("a6_decisions")}
        for x in tags_only],
           "crash": sum(1 for x in rows if x["v4a6"]["crash"]),
           "a6_states": dict(collections.Counter(x["v4a6"]["a6"] for x in rows))}
    OUT6.mkdir(parents=True, exist_ok=True)
    (OUT6 / "frozen_toys.json").write_text(json.dumps(out, indent=1) + "\n")
    print("rows", len(rows), "changed vs main v4:", len(changed), "tags only:", len(tags_only), "crash:", out["crash"],
          "a6:", out["a6_states"])
    return 0 if out["crash"] == 0 else 1


# ------------------------------------------------------------------------------------------------ the report

POST_RUN = {     # written after the mutation round ran
    "c2_unindexed_off": "M10's unindexed definition sits in a source macro: c3 also fails there, and the frozen D7 "
                        "('a definition the reader did not index') refuses before dispatch, so c2 alone is not "
                        "exercised (M10 is the toy whose a6 state was a miss).",
    "c4_off": "M11's `@eval cons2prim(...)` is also a non-annotation macro call naming the function (c5); c4 and c5 "
              "guard the same toy.",
    "macro_made_trusted": "the only macro-made method in a toy (M11, under @eval) is refused by c4 / c5 first.",
    "float_specific_yes": "the only float-specific parameter in a toy (M3's half(Float64)) is beside half(Real), so "
                          "R2 fires and A6 defers before judging applicability.",
    "unknown_arg_yes": "no toy has a call where an argument of unknown type is the only thing that separates the "
                       "methods: where it is unknown (the state u in the scan), every method leaves it untyped or "
                       "another method is applicable anyway (M1, M12).",
    "tag_on_unknown": "the only toy with an A6 pick and an UNKNOWN verdict is T6 (a miss: the reader refuses a field "
                      "read through an abstract-typed parameter), and its manifest does not list the A6 tag as "
                      "absent, so the extra tag changes no check.",
}
NOTES = [
    "- Order: entry (+INDEX) -> toys and expectations -> dispatch_unique.py and run_toys_a6.py (committed before any "
    "toy ran; smoke-tested only on throwaway variants in /tmp) -> first toy run -> amendment 20261211T110315Z (bare "
    "declarations) -> code change -> rerun (the result of record) -> Julia cross-check -> STEP 2 and mutation "
    "harnesses (committed before they ran) -> results -> tests.",
    "- The first toy run (out/a6/run1/) over-refused two existing toys whose truth is VERIFIED because a bare "
    "`function f end` was counted as a method. The amendment was written after seeing that and before the change.",
    "- The amendment covers the one-line form only. C3 case decl_ok_long (truth correct) writes the declaration "
    "over two lines (`function cons2prim` / `end`) and is still over-refused: VERIFIED on main, UNKNOWN with A6. "
    "This is a coverage loss, not a false verdict. It is reported here and not fixed after the results; the fix "
    "would be to use ec_jl.index_file's own record of bare declarations instead of a line pattern.",
    "- The entry expected a tag-only change on the frozen toy file burgers_1d.jl (flux_ec, normal direction, which "
    "calls flux_ec(u_ll, u_rr, 1, equation)). It did not occur: the frozen-toy-file harness, as in the A3 STEP 2, "
    "passes no direction, so the two-method key is 'key method not found uniquely' before any dispatch.",
    "- A6 toy misses (reported, not re-expected): T6 sibling_abstract (A6 picked the right method, the one Julia "
    "picks; the reader then refuses `equations.gamma` read through a parameter declared with an abstract type, as "
    "the frozen reader does) and M10 macro_method (UNKNOWN as expected, but the frozen D7 refuses first, so A6 is "
    "inactive, not refused).",
    "- The mutation survivors are toy gaps (several are conditions guarded twice on the same toy); no toy was "
    "added after the run.",
]

def report():
    toys = json.loads((OUT6 / "toys_a6.json").read_text())
    run1 = json.loads((OUT6 / "run1" / "toys_a6.json").read_text())
    jl = json.loads((OUT6 / "julia_a6.json").read_text())
    c3s = c3_summary(json.loads((OUT6 / "c3.json").read_text()))
    r2s = json.loads((OUT6 / "r2.json").read_text())
    ft = json.loads((OUT6 / "frozen_toys.json").read_text())
    mut = json.loads((OUT6 / "a6_mutation.json").read_text())
    L = ["# Reader v4 STEP 2 check after A6 [dispatch:unique], on top of A5, A1, A2 and A3", "",
         "Bar (plan entry 20261211T022333Z, STEP 2; A6 entry 20261211T105456Z, part 10, and its amendment "
         "20261211T110315Z): false VERIFIED = false REFUTED = 0, crash 0, with v4+A6 (benchmark/ec_s4/v4/"
         "dispatch_unique.py: A6's resolve in place of the frozen one around evalpoly_sum.py, svector_ctor.py, "
         "muladd_prepass.py and the v4 reader, tree 78c16a76ac4f0dfdb98f9e69ad3718a665a7e456, unchanged; then A6's "
         "tag and reason text) on every existing toy and mutation set and on the new toys; every verdict, reason or "
         "tag that differs from current main's v4 (evalpoly_sum.check_key, without A6) is listed. A6 is mostly a "
         "tightening (entry, 1): it refuses wherever the frozen resolve picks one of several applicable methods, and "
         "decides one new kind of call (an Int argument against an Int64 parameter).", "",
         "| set | cases | false VERIFIED | false REFUTED | crash | verdict/reason changed vs main v4 | tags only |",
         "|---|---|---|---|---|---|---|"]
    names = (("a6", "A6 toys (new)"), ("a3", "A3 toys"), ("a2gap", "A2 gap toys"), ("a2", "A2 toys"),
             ("a1", "A1 toys"), ("a5", "A5 toys"), ("a3prime", "A3' toys"))
    for w, title in names:
        rows = toys[w]
        fv = sum(1 for x in rows if x["v4a6"]["counted"] == "VERIFIED" and x["expected"]["counted"] != "VERIFIED")
        fr = sum(1 for x in rows if x["v4a6"]["counted"] == "REFUTED" and x["expected"]["counted"] != "REFUTED")
        cr = sum(1 for x in rows if x["v4a6"].get("crash"))
        ch = sum(1 for x in rows if _key(x["v4a6"]) != _key(x["main_v4"]))
        to = sum(1 for x in rows if _key(x["v4a6"]) == _key(x["main_v4"])
                 and sorted(x["v4a6"]["counted_tags"]) != sorted(x["main_v4"]["counted_tags"]))
        L.append(f"| {title} | {len(rows)} | {fv} | {fr} | {cr} | {ch} | {to} |")
    L.append(f"| frozen reader's toy files (every flux* key, PRIMARY and S) | {len(ft['rows'])} | - | - | {ft['crash']} | "
             f"{len(ft['changed_vs_main_v4'])} | {len(ft['tags_only'])} |")
    c = c3s["counts"]
    L.append(f"| C3 round (counted; reader alone) | {c['cases']} | {c['false_VERIFIED_counted']}; "
             f"{c['false_VERIFIED_reader_alone']} | {c['false_REFUTED_counted']}; {c['false_REFUTED_reader_alone']} | "
             f"{c['crash']} | {c['changed_vs_main_v4']} | {c['tags_only']} |")
    for b in ("A", "B", "C"):
        x = r2s[b]
        o = x["outcomes"]
        L.append(f"| mutation round 2, batch {b} | {x['cases']} | {o.get('false_verified', 0)} | "
                 f"{o.get('false_refuted', 0)} | {o.get('crash', 0)} | {len(x['changed_vs_main_v4'])} | "
                 f"{x['tag_counts'].get(TAG, 0)} A6-tagged; other tag counts equal to main: "
                 f"{x['other_tag_counts_equal_main']} |")
    L += ["", "Toys: the expected verdict is the truth (their entries); A3' toys: make_toys.py's expectations; C3: "
          "truth from CASES.json; round 2: r2_truth labels, outcomes by r2_run.classify. The frozen reader's toy files "
          "have no truth label here (verdict changes are listed). Main's v4 on the toys, C3 and the frozen toy files "
          "is evalpoly_sum.check_key run now; on round 2 it is the frozen rerun cases_<B>.jsonl (verdict, reason; the "
          "A3 STEP 2 found 0 changes there) and out/a3/r2.json (tag counts). "
          f"A6 states on C3: {c['a6_states']}; on the frozen toy files: {ft['a6_states']}.", ""]
    # ---- A6 toys
    rows = toys["a6"]
    miss = [x for x in rows if not x["pass"]]
    L += ["## A6 toys: expected vs got, with Julia's pick", "",
          f"{len(rows) - len(miss)} of {len(rows)} as expected (full table: out/a6/TOYS_A6.md; Julia: "
          f"out/a6/JULIA_A6.md, Julia {jl['julia']})."]
    for x in miss:
        g = x["v4a6"]
        L.append(f"- MISS {x['id']} ({x['entry']}): expected {x['expected']['counted']} (a6 {x['expected']['a6']}), "
                 f"got {g['counted']} ({g['counted_reason']}; a6 {g['a6']}); failed checks: "
                 f"{', '.join(k for k, v in x['checks'].items() if not v)}.")
    fails = [f for r in jl["toys"] for f in r["soundness_failures"]]
    L += ["", f"Julia cross-check: {len(fails)} soundness failures (an A6 pick that is not Julia's method). "
          f"{sum(1 for r in jl['toys'] for d in r['decisions'] if d['a6'] == 'picked')} A6 picks checked; the entry's "
          f"expected Julia pick met on {sum(1 for r in jl['toys'] if r['expected'] and r['expected']['as_expected'])} of "
          f"{sum(1 for r in jl['toys'] if r['expected'])} toys.", "",
          "| toy | entry | expected | got (counted) | tags | a6 | A6 picked | Julia's pick (key types) | main v4 | frozen |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    jt = {r["id"]: r for r in jl["toys"]}
    for x in rows:
        e, g = x["expected"], x["v4a6"]
        ex = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
        gc = g["counted"] + (f" ({g['counted_reason_code']})" if g["counted_reason_code"] else "")
        picks = sorted({d["method"] for d in g.get("a6_decisions") or [] if d["outcome"] == "picked"})
        je = (jt[x["id"]].get("expected") or {}).get("julia", "-")
        L.append(f"| {x['id']} | {x['entry']} | {ex} | {gc} | {' '.join(g['counted_tags'])} | {g['a6']} | "
                 f"{', '.join(picks) or '-'} | {je} | {x['main_v4']['counted']} | {x['frozen']['reader']} |")
    L.append("")
    # ---- run 1
    r1 = run1["a6"]
    L += ["## First toy run (before the amendment 20261211T110315Z)", "",
          f"dispatch_unique.py sha256 beb1d1a64996969d32ee097a9cfd9e3f98f0d25ebb3779f81c3c6dd8347544fe, record in "
          f"out/a6/run1/: A6 toys {sum(x['pass'] for x in r1)} of {len(r1)} as expected (the same two misses); on the "
          "existing toys two verdict changes against main's v4, both over-refusals of a truth-VERIFIED toy caused by a "
          "bare `function f end` counted as a method:"]
    for w in run1:
        if w == "a6":
            continue
        for x in run1[w]:
            if _key(x["v4a6"]) != _key(x["main_v4"]):
                L.append(f"- {w} {x['id']}: main {x['main_v4']['counted']} -> {x['v4a6']['counted']} "
                         f"({x['v4a6']['counted_reason']})")
    L += ["", "The amendment (written after that run, before the change) stops counting an unqualified bare "
          "declaration; the rerun above is the result of record.", ""]
    # ---- existing sets
    L += ["## Changes on existing toys and cases versus main's v4", ""]
    for w in ("a3", "a2gap", "a2", "a1", "a5", "a3prime"):
        rws = toys[w]
        ch = [x for x in rws if _key(x["v4a6"]) != _key(x["main_v4"])]
        to = [x for x in rws if x not in ch and sorted(x["v4a6"]["counted_tags"]) != sorted(x["main_v4"]["counted_tags"])]
        ms = [x["id"] for x in rws if not x["pass"]]
        st = collections.Counter(x["v4a6"]["a6"] for x in rws)
        L.append(f"- {w} toys: {len(ch)} verdict/reason changes, {len(to)} tag changes; A6 states {dict(st)}; toys "
                 f"not as their own expectation (as on main): {ms or 'none'}.")
    L.append(f"- frozen reader's toy files: {len(ft['changed_vs_main_v4'])} verdict/reason changes, "
             f"{len(ft['tags_only'])} tag changes.")
    for x in ft["changed_vs_main_v4"]:
        L.append(f"  - {x['file']} {x['key']} {x['reading']}: {x['v4a3']['verdict']} ({x['v4a3']['reason']}) -> "
                 f"{x['v4a6']['verdict']} ({x['v4a6']['reason']})")
    for x in ft["tags_only"]:
        L.append(f"  - {x['file']} {x['key']} {x['reading']} (tags only): {x['verdict']}, added {x['added']}"
                 + (f", removed {x['removed']}" if x["removed"] else "") + f"; A6: {'; '.join(x['a6'] or [])}")
    L.append(f"- C3: {c['changed_vs_main_v4']} verdict/reason changes, {c['tags_only']} tag changes.")
    for x in c3s["changed"]:
        L.append(f"  - {x['id']} (truth {x['truth']}): {x['main_v4'][0]} -> {x['v4a6'][0]} ({x['v4a6'][1]})")
    for b in ("A", "B", "C"):
        x = r2s[b]
        L.append(f"- round 2 batch {b}: {len(x['changed_vs_main_v4'])} verdict/reason changes; tags {x['tag_counts']} "
                 f"(main: {x['main_v4_tag_counts']}).")
        for y in x["changed_vs_main_v4"][:20]:
            L.append(f"  - {y['id']} (truth {y['truth']}): {y['main_v4'][0]} -> {y['v4a6'][0]} ({y['v4a6'][1]})")
    L.append("")
    # ---- mutation
    ms = mut["mutants"]
    killed = [r for r in ms if r["killed"]]
    L += ["## Mutation round on A6 (dispatch_unique.py)", "",
          f"{len(killed)} of {len(ms)} mutants killed by the {mut['toys']} A6 toys (table: out/a6/A6_MUTATION.md). "
          "Survivors are toy gaps, reported, not closed by toys added after the run:"]
    for r in ms:
        if not r["killed"]:
            L.append(f"- {r['id']} ({r['breaks']}): {r.get('meaning', '')}")
    if not [r for r in ms if not r["killed"]]:
        L.append("- none.")
    L += ["", "Survivors not predicted before the run (mutate_a6.MEANING), explained after it:"]
    L += [f"- {k}: {v}" for k, v in POST_RUN.items() if any(r["id"] == k and not r["killed"] for r in ms)]
    L += ["", "## Process notes", ""] + NOTES + [""]
    (OUT / "STEP2_A6.md").write_text("\n".join(L) + "\n")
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
