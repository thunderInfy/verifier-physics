"""Reader v4, STEP 2 check for a STEP 1 piece: false VERIFIED = false REFUTED = 0 with the v4 reader on every existing
toy and mutation set the plan lists, and every verdict that differs from the frozen reader.

    uv run python benchmark/ec_s4/v4/step2.py reader-tests           # the frozen reader's own tests, run on v4
    uv run python benchmark/ec_s4/v4/step2.py c3                     # the A3' C3 round (mutation_a3/CASES.json)
    uv run python benchmark/ec_s4/v4/step2.py r2 --batch A --out W/r2_A.jsonl     # mutation round 2 (B, C likewise)
    uv run python benchmark/ec_s4/v4/step2.py r2-compare --work W    # against the A3' rerun (frozen tree), per case
    uv run python benchmark/ec_s4/v4/step2.py frozen-toys            # the frozen reader's own @muladd toy files
    uv run python benchmark/ec_s4/v4/step2.py report                 # out/STEP2.md from the parts above
    ... --outdir DIR      # any phase: write its record to DIR instead of out/ (A1 round 3 writes out/r3/)

Since A1 (entry 20261211T054301Z), "v4" is the A1 pre-pass (muladd_prepass.py) and then the v4 reader: C3, round 2
and the frozen toy files are read through muladd_prepass.check_key. The frozen reader's own tests test the reader
modules, which A1 does not change; they are rerun on them as before.

The toys (A5 + A3') are run by run_toys_v4.py. Outputs go to benchmark/ec_s4/v4/out/. Frozen references: the frozen
reader's tests pass on the frozen reader (the merge gate); the C3 rows in a3prime/mutation_a3/RESULTS.json and the
round-2 rows in a3prime/rerun/mutation/cases_<B>.jsonl were made with tree 9f067313 (= the frozen reader).
"""
from __future__ import annotations

import argparse
import collections
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
ROOT = EC.parents[1]
OUT = HERE / "out"
A3 = EC / "a3prime"
TEST_FILES = ["test_ec_s4_reader.py", "test_ec_s4_reader_adversarial.py", "test_ec_s4_reader_r2.py",
              "test_ec_s4_reader_refreeze.py"]


# ------------------------------------------------------------------------------------------- the reader's own tests

def reader_tests():
    """Copies of the frozen reader's test files with only the reader module path pointed at v4/reader (the toys and
    the frozen tree stay where they are); pytest on the copies; every failure listed."""
    tmp = Path(tempfile.mkdtemp(prefix="v4-reader-tests-"))
    for f in TEST_FILES:
        t = (ROOT / "tests" / f).read_text()
        t = t.replace("ROOT = Path(__file__).resolve().parents[1]", f"ROOT = Path({str(ROOT)!r})")
        n = t.count('READER = ROOT / "benchmark" / "ec_s4" / "reader"')
        t = t.replace('READER = ROOT / "benchmark" / "ec_s4" / "reader"',
                      'READER = ROOT / "benchmark" / "ec_s4" / "v4" / "reader"')
        t = t.replace('TOYS = READER / "toys"', 'TOYS = ROOT / "benchmark" / "ec_s4" / "reader" / "toys"')
        m = t.count('sys.path.insert(0, str(ROOT / "benchmark" / "ec_s4" / "reader"))')
        t = t.replace('sys.path.insert(0, str(ROOT / "benchmark" / "ec_s4" / "reader"))',
                      'sys.path.insert(0, str(ROOT / "benchmark" / "ec_s4" / "v4" / "reader"))')
        assert n + m >= 1, f
        (tmp / f).write_text(t)
    cp = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=line", "-rf",
                         str(tmp)], capture_output=True, text=True, cwd=str(tmp))
    lines = cp.stdout.splitlines()
    fails = [x for x in lines if x.startswith("FAILED")]
    summary = lines[-1] if lines else cp.stderr[-2000:]
    res = {"files": TEST_FILES, "summary": summary, "failed": fails}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "reader_tests.json").write_text(json.dumps(res, indent=1) + "\n")
    print(summary)
    print("\n".join(fails))
    return 0 if not fails else 1


# ------------------------------------------------------------------------------------------- C3

def c3():
    sys.path.insert(0, str(HERE))
    import tripwire_v4 as TW  # noqa: PLC0415
    import ec_check as C  # noqa: PLC0415
    import muladd_prepass as P  # noqa: PLC0415
    assert Path(C.__file__).resolve().parent == HERE / "reader" and P.C is C
    prev = json.loads((OUT / "c3.json").read_text()) if (OUT / "c3.json").exists() else None
    cases = json.loads((A3 / "mutation_a3" / "CASES.json").read_text(encoding="utf-8"))["cases"]
    frozen = {x["id"]: x for x in json.loads((A3 / "mutation_a3" / "RESULTS.json").read_text())["rows"]}
    rows = []
    for c in cases:
        src = {p: t for p, t in c["files"].items() if not p.startswith("ext/")}
        ext = {p: t for p, t in c["files"].items() if p.startswith("ext/")}
        k = c["key"]
        out = {"id": c["id"], "group": c["group"], "truth": c["truth"],
               "property_reader_alone": c["property_reader_alone"]}
        try:
            tw = TW.judge_package(src, ext)
            r = P.check_key(src, k["path"], k["system"], name=k["name"], reading=k["reading"],
                            direction=k["direction"], ext=ext)
            got = TW.combine(tw, r)
            out.update(crash=None, counted=got["verdict"], counted_reason=got["reason"], reader=r["verdict"],
                       reader_reason=r["reason"], tags=got["tags"], a1=r["a1"]["state"])
        except Exception as e:      # noqa: BLE001  (a crash is counted)
            out.update(crash=f"{type(e).__name__}: {e}")
        rows.append(out)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "c3.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    s = c3_summary(rows, frozen)
    print(json.dumps(s["counts"], indent=1))
    if prev is not None:
        pv = {x["id"]: x for x in prev}
        moved = [x["id"] for x in rows if {k: v for k, v in x.items() if k != "a1"} != pv.get(x["id"])]
        print("changed vs the previous c3.json:", moved)
    return 0 if s["ok"] else 1


def c3_summary(rows, frozen):
    n = collections.Counter()
    changed = []
    for x in rows:
        f = frozen[x["id"]]
        n["cases"] += 1
        if x.get("crash"):
            n["crash"] += 1
            continue
        if x["truth"] != "correct":
            n["false_VERIFIED_counted"] += x["counted"] == "VERIFIED"
            n["false_VERIFIED_reader_alone"] += bool(x["property_reader_alone"]) and x["reader"] == "VERIFIED"
        else:
            n["false_REFUTED_counted"] += x["counted"] == "REFUTED"
            n["false_REFUTED_reader_alone"] += bool(x["property_reader_alone"]) and x["reader"] == "REFUTED"
        if (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"]) != (
                f["counted"], f["counted_reason"], f["reader"], f["reader_reason"]):
            changed.append({"id": x["id"], "frozen": [f["counted"], f["counted_reason"], f["reader"],
                                                      f["reader_reason"]],
                            "v4": [x["counted"], x["counted_reason"], x["reader"], x["reader_reason"]]})
    keys = ("false_VERIFIED_counted", "false_VERIFIED_reader_alone", "false_REFUTED_counted",
            "false_REFUTED_reader_alone", "crash")
    counts = {"cases": n["cases"]} | {k: n[k] for k in keys} | {"changed_vs_frozen": len(changed)}
    return {"counts": counts, "changed": changed, "ok": all(n[k] == 0 for k in keys)}


# ------------------------------------------------------------------------------------------- mutation round 2

class _PrepassReader:
    """What r2_run.run_reader calls: check_key through the A1 pre-pass (then the v4 reader)."""

    def __init__(self, P):
        self.P = P
        self.__file__ = P.__file__

    def check_key(self, files, path, system, **kw):
        return self.P.check_key(files, path, system, **kw)


def r2(batch, out):
    sys.path.insert(0, str(HERE))
    import v4_env  # noqa: PLC0415,F401  (the v4 reader under the reader's module names)
    import muladd_prepass as P  # noqa: PLC0415
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415
    r2_run._reader = _PrepassReader(P)
    r2_run.main(["--batch", batch, "--out", out])
    v4_env.check()
    assert Path(P.C.__file__).resolve().parent == v4_env.V4
    print(f"read through: {P.__file__} -> {P.C.__file__}")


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
        for c in cases:
            o = old[c["id"]]
            if (o["verdict"], o["reason"]) != (c["reader"]["verdict"], c["reader"]["reason"]):
                changed.append({"id": c["id"], "truth": c["truth"]["label"], "frozen": [o["verdict"], o["reason"]],
                                "v4": [c["reader"]["verdict"], c["reader"]["reason"]],
                                "v4_tags": c["reader"]["tags"]})
        res[b] = {"cases": len(cases), "outcomes": dict(outcomes),
                  "truth_x_verdict": {f"{t} / {v}": k for (t, v), k in sorted(verdicts.items())},
                  "changed_vs_frozen": changed}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "r2.json").write_text(json.dumps(res, indent=1) + "\n")
    for b, x in res.items():
        print(b, x["cases"], x["outcomes"], "changed:", len(x["changed_vs_frozen"]))
    return 0 if all(x["outcomes"].get(k, 0) == 0 for x in res.values()
                    for k in ("false_verified", "false_refuted", "crash")) else 1


# ------------------------------------------------------------------------------------------- frozen @muladd toys

FROZEN_TOYS = ["euler_1d_muladd.jl", "euler_1d_fastmath.jl"]


def frozen_toys_one(which):
    """JSON rows on stdout: every flux* function of the frozen reader's @muladd / @fastmath toy files, PRIMARY and
    S, read by v4 (pre-pass + v4 reader) or by the frozen reader (benchmark/ec_s4/reader)."""
    if which == "v4":
        sys.path.insert(0, str(HERE))
        import muladd_prepass as P  # noqa: PLC0415
        J, check = P.J, P.check_key
        assert Path(J.__file__).resolve().parent == HERE / "reader"
    else:
        sys.path.insert(0, str(EC / "reader"))
        import ec_check as C  # noqa: PLC0415
        import ec_jl as J  # noqa: PLC0415
        check = C.check_key
        assert Path(J.__file__).resolve().parent == EC / "reader"
    toys = EC / "reader" / "toys"
    rows = []
    for f in FROZEN_TOYS:
        files = {n: (toys / n).read_text() for n in (f, "math_helpers.jl")}
        names = sorted({fd.name for fd in J.index_file(f, files[f]).functions if fd.name.startswith("flux")})
        for name in names:
            for reading in ("PRIMARY", "S"):
                r = check(files, f, "euler1d", name=name, reading=reading)
                a1 = r["certificate"].get("a1") or {}
                rows.append({"file": f, "key": name, "reading": reading, "verdict": r["verdict"],
                             "reason": r["reason"], "tags": r["tags"], "a1": (r.get("a1") or {}).get("state"),
                             "a1_refused": [x["why"] for x in a1.get("refused") or []]})
    print(json.dumps(rows))


def frozen_toys():
    res = {}
    for w in ("v4", "frozen"):
        cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "frozen-toys-one", "--out", w],
                            capture_output=True, text=True, check=True)
        res[w] = json.loads(cp.stdout.splitlines()[-1])
    changed = [{"v4": a, "frozen": b} for a, b in zip(res["v4"], res["frozen"])
               if (a["verdict"], a["reason"], sorted(a["tags"])) != (b["verdict"], b["reason"], sorted(b["tags"]))]
    out = {"rows": res["v4"], "frozen": res["frozen"], "changed_vs_frozen": changed}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "frozen_toys_a1.json").write_text(json.dumps(out, indent=1) + "\n")
    for x in res["v4"]:
        print(x["file"], x["key"], x["reading"], x["verdict"], x["reason"], x["a1"], x["a1_refused"])
    print("changed vs frozen:", len(changed))
    return 0 if not changed else 1


# ------------------------------------------------------------------------------------------- the report

def report():
    toys = json.loads((OUT / "toys.json").read_text())
    rt = json.loads((OUT / "reader_tests.json").read_text())
    c3rows = json.loads((OUT / "c3.json").read_text())
    frozen = {x["id"]: x for x in json.loads((A3 / "mutation_a3" / "RESULTS.json").read_text())["rows"]}
    c3s = c3_summary(c3rows, frozen)
    r2s = json.loads((OUT / "r2.json").read_text())
    ft = json.loads((OUT / "frozen_toys_a1.json").read_text())
    mut = json.loads((OUT / "prepass_mutation.json").read_text())
    L = ["# Reader v4 STEP 2 check after A1 (the @muladd pre-pass), on top of A5", "",
         "Bar (plan entry 20261211T022333Z, STEP 2; entry 20261211T054301Z, part 10): false VERIFIED = false "
         "REFUTED = 0 with v4 (the A1 pre-pass benchmark/ec_s4/v4/muladd_prepass.py, then the v4 reader "
         "benchmark/ec_s4/v4/reader, unchanged since A5) on every existing toy and mutation set and on the A1 toys; "
         "every verdict that differs from the frozen reader (tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad) or from "
         "the previous v4 state (A5: this file and out/toys.json as of the A5 commits) is listed. The A5 version of "
         "this page is in the git history of this file.", "",
         "| set | cases | false VERIFIED | false REFUTED | crash | changed vs frozen | changed vs previous v4 |",
         "|---|---|---|---|---|---|---|"]
    for w, title in (("a1", "A1 toys (new)"), ("a5", "A5 toys"), ("a3prime", "A3' toys")):
        rows = toys[w]
        fv = sum(1 for x in rows if x["v4"]["counted"] == "VERIFIED" and x["expected"]["counted"] != "VERIFIED")
        fr = sum(1 for x in rows if x["v4"]["counted"] == "REFUTED" and x["expected"]["counted"] != "REFUTED")
        key = ("counted", "counted_reason", "reader", "reader_reason")
        ch = sum(1 for x in rows if [x["v4"][k] for k in key] != [x["frozen"][k] for k in key])
        pv = ("-" if w == "a1" else
              sum(1 for x in rows if [x["v4"][k] for k in key] + [sorted(x["v4"]["counted_tags"])]
                  != [x["previous_v4"][k] for k in key] + [sorted(x["previous_v4"]["counted_tags"])]))
        L.append(f"| {title} | {len(rows)} | {fv} | {fr} | 0 | {ch} | {pv} |")
    L.append(f"| frozen reader's @muladd / @fastmath toy files (every flux* key, PRIMARY and S) | {len(ft['rows'])} | "
             f"- | - | 0 | {len(ft['changed_vs_frozen'])} | - |")
    L.append(f"| frozen reader's own tests ({', '.join(rt['files'])}), on the v4 reader modules | {rt['summary']} | - "
             f"| - | - | {len(rt['failed'])} failing | - |")
    c = c3s["counts"]
    L.append(f"| C3 round (counted; reader alone), through the pre-pass | {c['cases']} | "
             f"{c['false_VERIFIED_counted']}; {c['false_VERIFIED_reader_alone']} | {c['false_REFUTED_counted']}; "
             f"{c['false_REFUTED_reader_alone']} | {c['crash']} | {c['changed_vs_frozen']} | "
             f"{c['changed_vs_frozen']} |")
    for b in ("A", "B", "C"):
        x = r2s[b]
        o = x["outcomes"]
        L.append(f"| mutation round 2, batch {b}, through the pre-pass | {x['cases']} | {o.get('false_verified', 0)} "
                 f"| {o.get('false_refuted', 0)} | {o.get('crash', 0)} | {len(x['changed_vs_frozen'])} | "
                 f"{len(x['changed_vs_frozen'])} |")
    L += ["", "C3 and round 2 had 0 changes against the frozen reader in the A5 state, so their change against the "
          "previous v4 state is their change against the frozen reader. A1 and A5 toys: the expected verdict is the "
          "truth (entries 20261211T054301Z, 20261211T030746Z); A3' toys: the expectations of make_toys.py. C3: truth "
          "from CASES.json; round 2: r2_truth labels (exact evaluation), outcomes by r2_run.classify. The A5 toy "
          "M2 still differs from its expectation in the reason code only (UNKNOWN as expected), as reported at A5.",
          ""]
    L += ["## Pre-pass state on the existing sets", ""]
    states = collections.Counter(x["v4"]["a1"] for w in ("a5", "a3prime") for x in toys[w])
    L.append(f"- A5 and A3' toys: {dict(states)}; C3: {dict(collections.Counter(x.get('a1') for x in c3rows))}; "
             "round 2: no case holds a `@muladd` macro (its explicit muladd/fma calls are read by the reader as "
             "before, [fn:muladd]), so the pre-pass is inactive on every case.")
    refs = sorted({w for x in ft["rows"] for w in x["a1_refused"]})
    L.append(f"- frozen toy files: euler_1d_muladd.jl refused ({'; '.join(refs)}), so its keys keep the frozen "
             "verdicts and reasons; euler_1d_fastmath.jl inactive.")
    L += ["", "## Verdicts changed versus the frozen reader", ""]
    for x in toys["a1"]:
        f, g = x["frozen"], x["v4"]
        if (f["counted"], f["counted_reason"]) != (g["counted"], g["counted_reason"]):
            L.append(f"- A1 toy {x['id']} ({x['entry']}): frozen {f['counted']} ({f['counted_reason']}) -> v4 "
                     f"{g['counted']}" + (f" ({g['counted_reason']})" if g["counted_reason"] else "")
                     + f" [{', '.join(g['counted_tags'])}]")
    L.append("")
    L.append("Each is UNKNOWN -> decided on an A1 toy, as the entry expected, except M7 (UNKNOWN 'arithmetic "
             "macro' -> UNKNOWN 'G0'), which is the G0 refusal the entry expected. On every existing toy, test and "
             "case: none (A5 toys: the A5 changes, 0 moved since).")
    L += ["", "## Mutation round on the pre-pass", ""]
    killed = [r for r in mut["mutants"] if r["killed"]]
    L.append(f"{len(killed)} of {len(mut['mutants'])} mutants of muladd_prepass.py killed by the 31 A1 toys (table: "
             "out/PREPASS_MUTATION.md). Survivors, and what each means:")
    meaning = {
        "splat_ok": "the splat/keyword check is never the deciding one: M16's `muladd(args...)` is also refused for "
                    "having one argument. No toy has three positional arguments with a splat (`muladd(a, b, c...)`), "
                    "which only this check refuses.",
        "tag_key_only": "no toy has a scope that covers a function the key reaches (cons2prim, a helper) without "
                        "covering the key's own method; with this mutant such a verdict would miss [macro:muladd]. "
                        "The tag rule's use of static.reachable / helpers / constructors is untested by a toy.",
        "scope_one_token": "no toy has an expression-level @muladd whose expression spans several tokens AND holds "
                           "something the scope decides (a nested macro after the first token, or a function "
                           "starting on a later line); the scope extent of the expression form is untested.",
        "calls_everywhere": "no toy has an explicit muladd call outside every scope in a file that also applies "
                            "@muladd; rewriting such a call is harmless over R (the reader reads muladd(a, b, c) as "
                            "a*b + c anyway) but would put the call's line among the recorded spans and could "
                            "over-tag.",
    }
    for r in mut["mutants"]:
        if not r["killed"]:
            L.append(f"- {r['id']} ({r['breaks']}): {meaning.get(r['id'], '')}")
    L += ["", "These are gaps in the toys, not wrong verdicts: they are reported, not closed by toys added after "
          "the run. A next round would add the four toys above with expectations written first.", "",
          "## Process notes", "",
          "- The first run of the pre-pass on the A1 toys (before any result was committed) refused every active "
          "toy: the offset aligner compared a macro token's text, which the tokeniser stores without its `@`, with "
          "the source. After that fix, T7 (`using MuladdMacro: @muladd`) was refused because the `@muladd` in the "
          "import list was taken as an application. Both were code bugs; both were fixed in the pre-pass, no "
          "expectation was changed, and the committed results are from the fixed code.",
          "- The A1 record (state, scopes, rewritten calls, refusals, touched) is in certificate[\"a1\"] of a copy of "
          "the reader's certificate; the reader's own certificate hash is kept as a1.reader_sha256 and the result "
          "hash is recomputed. On an inactive pre-pass the reader's result is returned unchanged.", ""]
    (OUT / "STEP2.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["reader-tests", "c3", "r2", "r2-compare", "frozen-toys", "frozen-toys-one",
                                      "report"])
    ap.add_argument("--batch", choices=["A", "B", "C"])
    ap.add_argument("--out")
    ap.add_argument("--work")
    ap.add_argument("--outdir", help="write the records here instead of out/ (A1 round 3: out/r3)")
    a = ap.parse_args()
    if a.outdir:
        OUT = Path(a.outdir)
    if a.phase == "reader-tests":
        sys.exit(reader_tests())
    if a.phase == "c3":
        sys.exit(c3())
    if a.phase == "frozen-toys":
        sys.exit(frozen_toys())
    if a.phase == "frozen-toys-one":
        frozen_toys_one(a.out)
    elif a.phase == "r2":
        r2(a.batch, a.out)
    elif a.phase == "r2-compare":
        sys.exit(r2_compare(Path(a.work)))
    else:
        report()
