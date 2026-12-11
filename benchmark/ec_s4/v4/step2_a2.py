"""Reader v4, STEP 2 check for A2 [ctor:SVector] (entry 20261211T073958Z, part 9): false VERIFIED = false REFUTED = 0
with v4+A2 (svector_ctor.check_key: the A1 pre-pass, the v4 reader, then A2) on every existing set, and every verdict,
reason or tag that differs from the previous v4 state (muladd_prepass.check_key, the A1 state).

    uv run python benchmark/ec_s4/v4/step2_a2.py c3                          # C3 (a3prime/mutation_a3/CASES.json)
    uv run python benchmark/ec_s4/v4/step2_a2.py r2 --batch A --out W/r2_A.jsonl   # mutation round 2 (B, C likewise)
    uv run python benchmark/ec_s4/v4/step2_a2.py r2-compare --work W         # per case, against the frozen rerun
    uv run python benchmark/ec_s4/v4/step2_a2.py frozen-toys                 # every flux* key of reader/toys/*.jl
    uv run python benchmark/ec_s4/v4/step2_a2.py report                      # out/STEP2_A2.md

The toys (A2, A1, A5, A3') are run by run_toys_a2.py and the mutation round by mutate_a2.py. Outputs go to
benchmark/ec_s4/v4/out/a2/ and out/STEP2_A2.md; the A1 step's files (out/STEP2.md, out/c3.json, out/r2.json, ...)
are read, never written. Previous v4 on C3 and round 2: the A1 STEP 2 found 0 changes against the frozen reader on
both (out/STEP2.md), so the frozen references (a3prime/mutation_a3/RESULTS.json, a3prime/rerun/mutation/
cases_<B>.jsonl, tree 9f067313) are the previous v4 state there; C3 is also rerun without A2 here and compared.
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
OUT2 = OUT / "a2"
A3 = EC / "a3prime"
TAG, FRAG = "ctor:SVector", "ctor:SVector:fragment"


def _key(x):
    return (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"])


# ------------------------------------------------------------------------------------------------ C3

def c3():
    sys.path.insert(0, str(HERE))
    import tripwire_v4 as TW  # noqa: PLC0415
    import svector_ctor as A  # noqa: PLC0415
    import muladd_prepass as P  # noqa: PLC0415
    assert A.P is P and Path(P.C.__file__).resolve().parent == HERE / "reader"
    cases = json.loads((A3 / "mutation_a3" / "CASES.json").read_text(encoding="utf-8"))["cases"]
    frozen = {x["id"]: x for x in json.loads((A3 / "mutation_a3" / "RESULTS.json").read_text())["rows"]}
    rows = []
    for c in cases:
        src = {p: t for p, t in c["files"].items() if not p.startswith("ext/")}
        ext = {p: t for p, t in c["files"].items() if p.startswith("ext/")}
        k = c["key"]
        out = {"id": c["id"], "group": c["group"], "truth": c["truth"],
               "property_reader_alone": c["property_reader_alone"]}
        for label, check in (("v4a2", A.check_key), ("v4", P.check_key)):
            try:
                tw = TW.judge_package(src, ext)
                r = check(src, k["path"], k["system"], name=k["name"], reading=k["reading"],
                          direction=k["direction"], ext=ext)
                got = TW.combine(tw, r)
                out[label] = {"crash": None, "counted": got["verdict"], "counted_reason": got["reason"],
                              "reader": r["verdict"], "reader_reason": r["reason"], "tags": got["tags"],
                              "a2": (r.get("a2") or {}).get("state")}
            except Exception as e:      # noqa: BLE001  (a crash is counted)
                out[label] = {"crash": f"{type(e).__name__}: {e}"}
        out["frozen"] = {k2: frozen[c["id"]][k2] for k2 in ("counted", "counted_reason", "reader", "reader_reason")}
        rows.append(out)
    OUT2.mkdir(parents=True, exist_ok=True)
    (OUT2 / "c3.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    s = c3_summary(rows)
    print(json.dumps(s["counts"], indent=1))
    return 0 if s["ok"] else 1


def c3_summary(rows):
    n = collections.Counter()
    changed, tags_only = [], []
    for x in rows:
        g, p = x["v4a2"], x["v4"]
        n["cases"] += 1
        if g.get("crash"):
            n["crash"] += 1
            continue
        if x["truth"] != "correct":
            n["false_VERIFIED_counted"] += g["counted"] == "VERIFIED"
            n["false_VERIFIED_reader_alone"] += bool(x["property_reader_alone"]) and g["reader"] == "VERIFIED"
        else:
            n["false_REFUTED_counted"] += g["counted"] == "REFUTED"
            n["false_REFUTED_reader_alone"] += bool(x["property_reader_alone"]) and g["reader"] == "REFUTED"
        n["previous_v4_equals_frozen"] += _key(p) == _key(x["frozen"])
        n[f"a2_{g['a2']}"] += 1
        n["fragment_tag_on_decided"] += FRAG in g["tags"]
        if _key(g) != _key(p):
            changed.append({"id": x["id"], "truth": x["truth"], "previous_v4": list(_key(p)), "v4a2": list(_key(g))})
        elif sorted(g["tags"]) != sorted(p["tags"]):
            tags_only.append(x["id"])
    keys = ("false_VERIFIED_counted", "false_VERIFIED_reader_alone", "false_REFUTED_counted",
            "false_REFUTED_reader_alone", "crash")
    counts = ({"cases": n["cases"]} | {k: n[k] for k in keys}
              | {"changed_vs_previous_v4": len(changed), "tags_only": len(tags_only),
                 "previous_v4_equals_frozen": n["previous_v4_equals_frozen"],
                 "a2_states": {k[3:]: v for k, v in n.items() if k.startswith("a2_")},
                 "fragment_tag_on_decided": n["fragment_tag_on_decided"]})
    return {"counts": counts, "changed": changed, "tags_only": tags_only, "ok": all(n[k] == 0 for k in keys)}


# ------------------------------------------------------------------------------------------------ mutation round 2

class _A2Reader:
    """What r2_run.run_reader calls: check_key through v4+A2."""

    def __init__(self, A):
        self.A = A
        self.__file__ = A.__file__

    def check_key(self, files, path, system, **kw):
        return self.A.check_key(files, path, system, **kw)


def r2(batch, out):
    sys.path.insert(0, str(HERE))
    import v4_env  # noqa: PLC0415,F401  (the v4 reader under the reader's module names)
    import svector_ctor as A  # noqa: PLC0415
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415
    r2_run._reader = _A2Reader(A)
    r2_run.main(["--batch", batch, "--out", out])
    v4_env.check()
    assert Path(A.C.__file__).resolve().parent == v4_env.V4
    print(f"read through: {A.__file__} -> {A.P.__file__} -> {A.C.__file__}")


def r2_compare(work: Path):
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415  (classify only)
    res = {}
    for b in ("A", "B", "C"):
        cases = [json.loads(x) for x in (work / f"r2_{b}.jsonl").read_text().splitlines()]
        old = {c["id"]: c for c in (json.loads(x) for x in
                                     (A3 / "rerun" / "mutation" / f"cases_{b}.jsonl").read_text().splitlines())}
        assert len(old) == len(cases) and all(c["id"] in old for c in cases), "case lists differ"
        outcomes = collections.Counter(r2_run.classify(c) for c in cases)
        verdicts = collections.Counter((c["truth"]["label"], c["reader"]["verdict"]) for c in cases)
        changed = []
        tags = collections.Counter()
        for c in cases:
            o = old[c["id"]]
            t = c["reader"].get("tags") or []
            tags["ctor:SVector"] += TAG in t
            tags["ctor:SVector:fragment"] += FRAG in t
            if (o["verdict"], o["reason"]) != (c["reader"]["verdict"], c["reader"]["reason"]):
                changed.append({"id": c["id"], "truth": c["truth"]["label"], "previous_v4": [o["verdict"], o["reason"]],
                                "v4a2": [c["reader"]["verdict"], c["reader"]["reason"]], "v4a2_tags": t})
        res[b] = {"cases": len(cases), "outcomes": dict(outcomes),
                  "truth_x_verdict": {f"{t} / {v}": k for (t, v), k in sorted(verdicts.items())},
                  "tag_counts": dict(tags), "changed_vs_previous_v4": changed}
    OUT2.mkdir(parents=True, exist_ok=True)
    (OUT2 / "r2.json").write_text(json.dumps(res, indent=1) + "\n")
    for b, x in res.items():
        print(b, x["cases"], x["outcomes"], x["tag_counts"], "changed:", len(x["changed_vs_previous_v4"]))
    return 0 if all(x["outcomes"].get(k, 0) == 0 for x in res.values()
                    for k in ("false_verified", "false_refuted", "crash")) else 1


# ------------------------------------------------------------------------------------------------ frozen toy files

SYS = {"euler_1d.jl": "euler1d", "euler_2d.jl": "euler2d", "burgers_1d.jl": "burgers",
       "euler_1d_muladd.jl": "euler1d", "euler_1d_fastmath.jl": "euler1d"}
SWE = {"flux_fjordholm_toy": "swe1d", "flux_swe_wrong": "swe1d", "flux_central_adv": "advection"}


def frozen_toys_one():
    sys.path.insert(0, str(HERE))
    import svector_ctor as A  # noqa: PLC0415
    import muladd_prepass as P  # noqa: PLC0415
    J = A.J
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
                for label, check in (("v4a2", A.check_key), ("v4", P.check_key)):
                    r = check(files, f, system, name=name, reading=reading)
                    row[label] = {"verdict": r["verdict"], "reason": r["reason"], "tags": r["tags"],
                                  "a2": (r.get("a2") or {}).get("state"),
                                  "a2_failures": [x["why"] for x in ((r["certificate"].get("a2") or {})
                                                                     .get("failures") or [])]}
                rows.append(row)
    print(json.dumps(rows))


def frozen_toys():
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "frozen-toys-one"],
                        capture_output=True, text=True, check=True)
    rows = json.loads(cp.stdout.splitlines()[-1])
    changed = [x for x in rows if (x["v4a2"]["verdict"], x["v4a2"]["reason"]) != (x["v4"]["verdict"],
                                                                                   x["v4"]["reason"])]
    tags_only = [x for x in rows if x not in changed and sorted(x["v4a2"]["tags"]) != sorted(x["v4"]["tags"])]
    out = {"rows": rows, "changed_vs_previous_v4": changed, "tags_only": len(tags_only)}
    OUT2.mkdir(parents=True, exist_ok=True)
    (OUT2 / "frozen_toys.json").write_text(json.dumps(out, indent=1) + "\n")
    for x in rows:
        print(x["file"], x["key"], x["reading"], x["v4"]["verdict"], "->", x["v4a2"]["verdict"], x["v4a2"]["a2"],
              x["v4a2"]["a2_failures"])
    print("changed vs previous v4:", len(changed), "tags only:", len(tags_only))
    return 0


# ------------------------------------------------------------------------------------------------ the report

MEANING = {
    "failure_order_off": "source-wide failures ((i), (ii)) are already listed before the per-application ones, so "
                         "the sort only matters when one key has two per-application failures of different codes "
                         "found out of the (iii)-(vii) order (e.g. a non-literal index before a qualified call in "
                         "the same function). No toy has two such failures, so the reason code of that case is "
                         "untested; either order gives UNKNOWN, only the code differs.",
}


def report():
    toys = json.loads((OUT2 / "toys_a2.json").read_text())
    c3rows = json.loads((OUT2 / "c3.json").read_text())
    c3s = c3_summary(c3rows)
    r2s = json.loads((OUT2 / "r2.json").read_text())
    ft = json.loads((OUT2 / "frozen_toys.json").read_text())
    mut = json.loads((OUT2 / "a2_mutation.json").read_text())
    L = ["# Reader v4 STEP 2 check after A2 [ctor:SVector], on top of A5 and A1", "",
         "Bar (plan entry 20261211T022333Z, STEP 2; A2 entry 20261211T073958Z, part 9; tag rule 20261211T074234Z): "
         "false VERIFIED = false REFUTED = 0 with v4+A2 (benchmark/ec_s4/v4/svector_ctor.py after the A1 pre-pass "
         "and the v4 reader, tree 78c16a76ac4f0dfdb98f9e69ad3718a665a7e456, unchanged) on every existing toy and "
         "mutation set and on the A2 toys; every verdict, reason or tag that differs from the previous v4 state (the "
         "A1 state: muladd_prepass.check_key) is listed. By construction A2 never decides: it can add tags or turn a "
         "VERIFIED / REFUTED into UNKNOWN, nothing else (entry, 2).", "",
         "| set | cases | false VERIFIED | false REFUTED | crash | verdict/reason changed vs previous v4 | tags only "
         "|", "|---|---|---|---|---|---|---|"]
    for w, title in (("a2", "A2 toys (new)"), ("a1", "A1 toys"), ("a5", "A5 toys"), ("a3prime", "A3' toys")):
        rows = toys[w]
        fv = sum(1 for x in rows if x["v4a2"]["counted"] == "VERIFIED" and x["expected"]["counted"] != "VERIFIED")
        fr = sum(1 for x in rows if x["v4a2"]["counted"] == "REFUTED" and x["expected"]["counted"] != "REFUTED")
        ch = sum(1 for x in rows if _key(x["v4a2"]) != _key(x["previous_v4"]))
        to = sum(1 for x in rows if _key(x["v4a2"]) == _key(x["previous_v4"])
                 and sorted(x["v4a2"]["counted_tags"]) != sorted(x["previous_v4"]["counted_tags"]))
        L.append(f"| {title} | {len(rows)} | {fv} | {fr} | 0 | {ch} | {to} |")
    L.append(f"| frozen reader's toy files (every flux* key, PRIMARY and S) | {len(ft['rows'])} | - | - | 0 | "
             f"{len(ft['changed_vs_previous_v4'])} | {ft['tags_only']} |")
    c = c3s["counts"]
    L.append(f"| C3 round (counted; reader alone) | {c['cases']} | {c['false_VERIFIED_counted']}; "
             f"{c['false_VERIFIED_reader_alone']} | {c['false_REFUTED_counted']}; {c['false_REFUTED_reader_alone']} | "
             f"{c['crash']} | {c['changed_vs_previous_v4']} | {c['tags_only']} |")
    for b in ("A", "B", "C"):
        x = r2s[b]
        o = x["outcomes"]
        L.append(f"| mutation round 2, batch {b} | {x['cases']} | {o.get('false_verified', 0)} | "
                 f"{o.get('false_refuted', 0)} | {o.get('crash', 0)} | {len(x['changed_vs_previous_v4'])} | "
                 f"{x['tag_counts'].get(TAG, 0)} tagged |")
    L += ["", "A2/A1/A5 toys: the expected verdict is the truth (their entries); A3' toys: make_toys.py's "
          "expectations; C3: truth from CASES.json; round 2: r2_truth labels, outcomes by r2_run.classify. Previous "
          f"v4 on C3 = muladd_prepass.check_key run now ({c['previous_v4_equals_frozen']} of {c['cases']} equal to the "
          "frozen RESULTS.json); on round 2 = the frozen rerun cases_<B>.jsonl (the A1 STEP 2 found 0 changes there). "
          "The A5 toy M2 differs from its expectation in the reason code only (UNKNOWN as expected), as reported at "
          "A5 and A1.", ""]
    # ---- A2 toys vs expectation
    a2rows = toys["a2"]
    miss = [x for x in a2rows if not x["pass"]]
    L += ["## A2 toys: expected vs got", "",
          f"{len(a2rows) - len(miss)} of {len(a2rows)} as expected (table: out/a2/TOYS_A2.md)."]
    for x in miss:
        g = x["v4a2"]
        L.append(f"- MISS {x['id']} ({x['entry']}): expected {x['expected']['counted']}, got {g['counted']} "
                 f"({g['counted_reason']}); failed checks: {', '.join(k for k, v in x['checks'].items() if not v)}.")
    L += ["", "| toy | entry | expected | got (counted) | tags | a2 | previous v4 | frozen |", "|---|---|---|---|---|---|---|---|"]
    for x in a2rows:
        e, g = x["expected"], x["v4a2"]
        ex = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
        gc = g["counted"] + (f" ({g['counted_reason_code']})" if g["counted_reason_code"] else "")
        L.append(f"| {x['id']} | {x['entry']} | {ex} | {gc} | {' '.join(g['counted_tags'])} | {g['a2']} | "
                 f"{x['previous_v4']['counted']} | {x['frozen']['reader']} |")
    # ---- changes on existing sets
    L += ["", "## Changes on existing toys and cases versus the previous v4 state", ""]
    for w in ("a1", "a5", "a3prime"):
        rows = toys[w]
        ch = [x for x in rows if _key(x["v4a2"]) != _key(x["previous_v4"])]
        L.append(f"- {w} toys: {len(ch)} verdict/reason changes" + (": " + ", ".join(x["id"] for x in ch) if ch else "")
                 + "; tags added on every VERIFIED/REFUTED whose reading applies SVector (all of them here).")
    L.append(f"- frozen reader's toy files: {len(ft['changed_vs_previous_v4'])} verdict/reason changes.")
    for x in ft["changed_vs_previous_v4"]:
        L.append(f"  - {x['file']} {x['key']} {x['reading']}: {x['v4']['verdict']} -> {x['v4a2']['verdict']} "
                 f"({x['v4a2']['reason']})")
    L.append(f"- C3: {c['changed_vs_previous_v4']} verdict/reason changes; A2 states {c['a2_states']}.")
    for x in c3s["changed"]:
        L.append(f"  - {x['id']} (truth {x['truth']}): {x['previous_v4'][0]} -> {x['v4a2'][0]} ({x['v4a2'][1]})")
    for b in ("A", "B", "C"):
        x = r2s[b]
        L.append(f"- round 2 batch {b}: {len(x['changed_vs_previous_v4'])} verdict/reason changes; tags "
                 f"{x['tag_counts']}.")
        for y in x["changed_vs_previous_v4"][:20]:
            L.append(f"  - {y['id']} (truth {y['truth']}): {y['previous_v4'][0]} -> {y['v4a2'][0]} ({y['v4a2'][1]})")
    L += ["", "Explanation of every decided -> UNKNOWN on an existing toy or case (none is a false verdict; each is "
          "condition (ii)): the frozen toy file euler_1d.jl is `module ToyEuler1D` with no `using StaticArrays`, so "
          "it shows its imports and SVector is not bound in it (in Julia every flux of that module would throw "
          "UndefVarError); its decided keys (flux_chandrashekar, flux_ismail_roe, flux_ranocha, flux_wrong_pressure, "
          "PRIMARY and S) become UNKNOWN 'external call'. The C3 case pref_ok_5 has a src/Toy.jl `module Toy` (for "
          "a preference constant) and no StaticArrays import: the same. The frozen reader's own tests on "
          "euler_1d.jl run on the reader modules, which A2 does not touch, and still pass. Whether a module without "
          "the import should refuse (as the plan's A2 scope says) or be read as a fragment is the team's call; the "
          "code follows the entry.", ""]
    # ---- the fragment rule
    fr_c3 = c["fragment_tag_on_decided"]
    fr_r2 = sum(r2s[b]["tag_counts"].get(FRAG, 0) for b in r2s)
    fr_toys = {w: sum(1 for x in toys[w] if FRAG in x["v4a2"]["counted_tags"]) for w in toys}
    fr_ft = sum(1 for x in ft["rows"] if FRAG in x["v4a2"]["tags"])
    L += ["", "## The fragment rule (entry, D)", "",
          "Decided verdicts that carry [ctor:SVector:fragment], i.e. that the plan's letter (import required also in "
          "a fragment) would turn into UNKNOWN: "
          f"toys {fr_toys}; frozen reader's toy files {fr_ft} of {len(ft['rows'])}; C3 {fr_c3} of {c['cases']}; "
          f"round 2 {fr_r2} of {sum(r2s[b]['cases'] for b in r2s)}.", ""]
    # ---- mutation
    killed = [r for r in mut["mutants"] if r["killed"]]
    L += ["## Mutation round on A2 (svector_ctor.py)", "",
          f"{len(killed)} of {len(mut['mutants'])} mutants killed by the 43 A2 toys (table: out/a2/A2_MUTATION.md). "
          "Survivors are toy gaps, reported, not closed by toys added after the run:"]
    for r in mut["mutants"]:
        if not r["killed"]:
            L.append(f"- {r['id']} ({r['breaks']}): {MEANING.get(r['id'], '')}")
    L += ["", "## Process notes", "",
          "- The A2 toys were run once on the committed code; T11 (swapped_cons2prim) missed its expectation and is "
          "reported as a miss, not re-expected (see above). No code change was made after the first toy run.",
          "- The reader tree benchmark/ec_s4/v4/reader is unchanged (78c16a76), so the frozen reader's own tests "
          "rerun on it (out/reader_tests.json of the A1 step) are unaffected; A2 is a separate module.", ""]
    (OUT / "STEP2_A2.md").write_text("\n".join(L) + "\n")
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
