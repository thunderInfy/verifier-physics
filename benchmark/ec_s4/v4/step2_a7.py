"""Amendment A7 (entry benchmark/prereg/20261212T035122Z-ec-s4-v4-a7-refuse-by-default.md, part 7(c)): STEP 2 rerun
of every set, with this tree's svector_ctor.py and a7_allowlist.py ("new", A7) against main's (svector_ctor.py at main
eddb6aa7, HERE pinned, written to a temporary directory and put first on sys.path; main's module does not import
a7_allowlist). step2_ix.py's pattern, with every toy set, the f5 and a7 sets added.

Stacks: a6 = tripwire_v4 + dispatch_unique.check_key (A6 around evalpoly_sum around svector_ctor: the full v4);
a4 = overload_a4 (judge_package, check_key, combine; A4 around svector_ctor). Nothing of A4 or A6 is edited.

    uv run python benchmark/ec_s4/v4/step2_a7.py toys              # every toy set, both stacks, new vs main
    uv run python benchmark/ec_s4/v4/step2_a7.py frozen-toys       # every flux* key of reader/toys/*.jl (a6 stack)
    uv run python benchmark/ec_s4/v4/step2_a7.py c3                # C3 (a3prime/mutation_a3/CASES.json), both stacks
    uv run python benchmark/ec_s4/v4/step2_a7.py r2 --batch A --out W/r2_A.jsonl   # round 2 through the a6 stack
    uv run python benchmark/ec_s4/v4/step2_a7.py r2-compare --work W               # against main's record
    uv run python benchmark/ec_s4/v4/step2_a7.py report            # out/a7/STEP2_A7.md

Round 2 is run once (new code) and compared with main's record, as STEP2_IX did: verdict and reason against the
frozen rerun cases_<B>.jsonl, tag counts against out/a6/r2.json; plus the count of cases whose reason is an A7
refusal. "fired" on a row = A7 recorded a failure (certificate["a7"]; also on an UNKNOWN).
Outputs: out/a7/step2_*.json and out/a7/STEP2_A7.md (new files only).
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
OUT = HERE / "out"
OUTX = OUT / "a7"
A3P = EC / "a3prime"
sys.path.insert(0, str(HERE))
import run_toys_a7 as RA  # noqa: E402  (load_main_svector(); nothing runs on import)

FIRED = ("A7a: ", "A7b: ", "A7c: ")
PHYSICAL = ("hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common "
            "case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error "
            "bound would be its own amendment)")      # run_toys_a4.PHYSICAL, A4's reporting rule
A6_SETS = {"a2x": HERE / "toys" / "a2x", "a2gap": HERE / "toys" / "a2gap", "a2": HERE / "toys" / "a2",
           "a1": HERE / "toys" / "a1", "a5": HERE / "toys" / "a5", "a3prime": EC / "reader" / "toys" / "a3prime",
           "a3": HERE / "toys" / "a3", "a6": HERE / "toys" / "a6", "a6r2": HERE / "toys" / "a6r2",
           "a6s": HERE / "toys" / "a6s", "a6s2": HERE / "toys" / "a6s2", "ix": HERE / "toys" / "ix",
           "f5": HERE / "toys" / "f5", "a7": HERE / "toys" / "a7"}
A4_SETS = {"a4": HERE / "toys" / "a4", "a4n": HERE / "toys" / "a4n", "a4v": HERE / "toys" / "a4v",
           "a4l": HERE / "toys" / "a4l", "a4s": HERE / "toys" / "a4s", "a2x": HERE / "toys" / "a2x",
           "ix": HERE / "toys" / "ix", "f5": HERE / "toys" / "f5", "a7": HERE / "toys" / "a7"}
SYS = {"euler_1d.jl": "euler1d", "euler_2d.jl": "euler2d", "burgers_1d.jl": "burgers",     # as step2_a3.SYS
       "euler_1d_muladd.jl": "euler1d", "euler_1d_fastmath.jl": "euler1d"}
SWE = {"flux_fjordholm_toy": "swe1d", "flux_swe_wrong": "swe1d", "flux_central_adv": "advection"}


def _load(module_dir, stack):
    if module_dir:
        sys.path.insert(0, module_dir)
    import svector_ctor as A2  # noqa: PLC0415
    want = Path(module_dir).resolve() if module_dir else HERE
    assert Path(A2.__file__).resolve().parent == want, A2.__file__
    if stack == "a6":
        import tripwire_v4 as TW  # noqa: PLC0415
        import dispatch_unique as A6  # noqa: PLC0415
        assert A6.A3.A2 is A2
        return A2, TW.judge_package, A6.check_key, TW.combine
    import overload_a4 as A4  # noqa: PLC0415
    assert A4.A2 is A2
    return A2, A4.judge_package, A4.check_key, A4.combine


def main_dir(td: Path) -> Path:
    d = td / "main"
    d.mkdir()
    RA.load_main_svector(d)
    return d


def _row(got, r):
    cert = r.get("certificate") or {}
    a2 = cert.get("a2") or {}
    return {"counted": got["verdict"], "counted_reason": got["reason"], "reader": r["verdict"],
            "reader_reason": r["reason"], "tags": sorted(got["tags"]), "a2": a2.get("state"),
            "viii": bool(cert.get("a7")), "a7": [f["rule"] + ": " + f["why"] for f in (cert.get("a7") or {}).get(
                "failures") or []], "crash": None}


# ------------------------------------------------------------------------------------------------ one process

def one_toys(stack, which, module_dir=None):
    A2, judge, check, combine = _load(module_dir, stack)
    import run_toys_a2 as RT  # noqa: PLC0415  (load)
    d = (A6_SETS if stack == "a6" else A4_SETS)[which]
    rows = []
    for t in json.loads((d / "MANIFEST.json").read_text())["toys"]:
        src, ext = RT.load(d / t["id"])
        k = t["key"]
        kw = {"claim": k.get("claim", "reals"), "ext": ext}
        if stack == "a4" and k.get("domain") is not None:
            kw["domain"] = k["domain"]
        try:
            r = check(src, k["path"], k["system"], name=k["name"], reading=k["reading"], direction=k["direction"],
                      **kw)
            rows.append({"id": t["id"]} | _row(combine(judge(src, ext), r), r))
        except Exception as e:      # noqa: BLE001  (a crash is counted)
            rows.append({"id": t["id"], "crash": f"{type(e).__name__}: {e}"})
    print(json.dumps(rows, default=str))


def one_c3(stack, module_dir=None):
    A2, judge, check, combine = _load(module_dir, stack)
    cases = json.loads((A3P / "mutation_a3" / "CASES.json").read_text(encoding="utf-8"))["cases"]
    rows = []
    for c in cases:
        src = {p: t for p, t in c["files"].items() if not p.startswith("ext/")}
        ext = {p: t for p, t in c["files"].items() if p.startswith("ext/")}
        k = c["key"]
        out = {"id": c["id"], "truth": c["truth"], "property_reader_alone": c["property_reader_alone"]}
        try:
            r = check(src, k["path"], k["system"], name=k["name"], reading=k["reading"], direction=k["direction"],
                      ext=ext)
            out |= _row(combine(judge(src, ext), r), r)
        except Exception as e:      # noqa: BLE001
            out["crash"] = f"{type(e).__name__}: {e}"
        rows.append(out)
    print(json.dumps(rows, default=str))


def one_frozen(module_dir=None):
    A2, judge, check, combine = _load(module_dir, "a6")
    J = A2.J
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
                row = {"id": f"{f}:{name}:{reading}"}
                try:
                    r = check(files, f, system, name=name, reading=reading)
                    row |= {"verdict": r["verdict"], "reason": r["reason"], "tags": sorted(r["tags"]),
                            "a2": (r.get("a2") or {}).get("state"),
                            "viii": bool((r.get("certificate") or {}).get("a7")),
                            "crash": None}
                except Exception as e:      # noqa: BLE001
                    row["crash"] = f"{type(e).__name__}: {e}"
                rows.append(row)
    print(json.dumps(rows, default=str))


def _sub(args, module_dir=None):
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "one", *args]
                        + (["--module-dir", str(module_dir)] if module_dir else []),
                        capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


# ------------------------------------------------------------------------------------------------ comparisons

def _vr(x):
    return (x.get("counted"), x.get("counted_reason"), x.get("reader"), x.get("reader_reason"))


def compare(new, main, key=_vr):
    """Per id: verdict/reason changes and tag-only changes between the new and main rows."""
    m = {x["id"]: x for x in main}
    changed, tags_only, crash = [], [], 0
    for x in new:
        y = m[x["id"]]
        crash += bool(x.get("crash"))
        if x.get("crash") or y.get("crash"):
            if x.get("crash") != y.get("crash"):
                changed.append({"id": x["id"], "main": y.get("crash"), "new": x.get("crash")})
            continue
        if key(x) != key(y):
            changed.append({"id": x["id"], "main": list(key(y)), "new": list(key(x)), "viii": x.get("viii")})
        elif x["tags"] != y["tags"]:
            tags_only.append({"id": x["id"], "added": sorted(set(x["tags"]) - set(y["tags"])),
                              "removed": sorted(set(y["tags"]) - set(x["tags"]))})
    return {"cases": len(new), "changed": changed, "tags_only": tags_only, "crash": crash,
            "viii_fired": sum(bool(x.get("viii")) for x in new),
            "viii_fired_main": sum(bool(x.get("viii")) for x in main)}


def toys():
    out = {}
    with tempfile.TemporaryDirectory(prefix="a7-s2-") as td:
        md = main_dir(Path(td))
        for stack, sets in (("a6", A6_SETS), ("a4", A4_SETS)):
            for w in sets:
                new = _sub(["toys", stack, w])
                main = _sub(["toys", stack, w], md)
                out[f"{stack}/{w}"] = compare(new, main) | {"rows_new": new, "rows_main": main}
                s = out[f"{stack}/{w}"]
                print(stack, w, s["cases"], "changed", len(s["changed"]), "tags only", len(s["tags_only"]),
                      "viii", s["viii_fired"], "crash", s["crash"], flush=True)
    OUTX.mkdir(parents=True, exist_ok=True)
    (OUTX / "step2_toys.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    return 0


def c3():
    out = {}
    with tempfile.TemporaryDirectory(prefix="a7-s2-") as td:
        md = main_dir(Path(td))
        for stack in ("a6", "a4"):
            new = _sub(["c3", stack])
            main = _sub(["c3", stack], md)
            s = compare(new, main)
            n = collections.Counter()
            for x in new:
                if x.get("crash"):
                    continue
                if x["truth"] != "correct":
                    n["false_VERIFIED_counted"] += x["counted"] == "VERIFIED"
                    # A4's hypothesis-limited verdict: judged by STEP2_A4's own rule, listed here only to compare
                    n["VERIFIED_UNDER_on_not_correct_truth"] += x["counted"] == "VERIFIED-UNDER"
                    n["false_VERIFIED_reader_alone"] += bool(x["property_reader_alone"]) and x["reader"] == "VERIFIED"
                else:
                    n["false_REFUTED_counted"] += x["counted"] == "REFUTED"
                    n["false_REFUTED_reader_alone"] += bool(x["property_reader_alone"]) and x["reader"] == "REFUTED"
            out[stack] = s | {"false": dict(n), "rows_new": new, "rows_main": main}
            print("c3", stack, s["cases"], "changed", len(s["changed"]), "tags only", len(s["tags_only"]), "viii",
                  s["viii_fired"], "false", dict(n), "crash", s["crash"], flush=True)
    OUTX.mkdir(parents=True, exist_ok=True)
    (OUTX / "step2_c3.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    return 0


def frozen_toys():
    with tempfile.TemporaryDirectory(prefix="a7-s2-") as td:
        md = main_dir(Path(td))
        new = _sub(["frozen"])
        main = _sub(["frozen"], md)
    key = lambda x: (x.get("verdict"), x.get("reason"))  # noqa: E731
    s = compare(new, main, key) | {"rows_new": new, "rows_main": main}
    OUTX.mkdir(parents=True, exist_ok=True)
    (OUTX / "step2_frozen_toys.json").write_text(json.dumps(s, indent=1, default=str) + "\n")
    print("frozen toys", s["cases"], "changed", len(s["changed"]), "tags only", len(s["tags_only"]), "viii",
          s["viii_fired"], "crash", s["crash"])
    return 0


# ------------------------------------------------------------------------------------------------ round 2

class _Reader:
    def __init__(self, A):
        self.A = A
        self.__file__ = A.__file__

    def check_key(self, files, path, system, **kw):
        return self.A.check_key(files, path, system, **kw)


def r2(batch, out):
    import v4_env  # noqa: PLC0415,F401
    import dispatch_unique as A  # noqa: PLC0415
    assert Path(A.A3.A2.__file__).resolve().parent == HERE and A.A3.A2.A7
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415
    r2_run._reader = _Reader(A)
    r2_run.main(["--batch", batch, "--out", out])
    v4_env.check()
    print(f"read through: {A.__file__} -> {A.A3.__file__} -> {A.A3.A2.__file__}")


def r2_compare(work: Path):
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415  (classify only)
    main_r2 = json.loads((OUT / "a6" / "r2.json").read_text())
    res = {}
    for b in ("A", "B", "C"):
        cases = [json.loads(x) for x in (work / f"r2_{b}.jsonl").read_text().splitlines()]
        old = {c["id"]: c for c in (json.loads(x) for x in
                                     (A3P / "rerun" / "mutation" / f"cases_{b}.jsonl").read_text().splitlines())}
        assert len(old) == len(cases) and all(c["id"] in old for c in cases), "case lists differ"
        outcomes = collections.Counter(r2_run.classify(c) for c in cases)
        changed, tags = [], collections.Counter()
        for c in cases:
            o = old[c["id"]]
            for tg in main_r2[b]["tag_counts"]:
                tags[tg] += tg in (c["reader"].get("tags") or [])
            if (o["verdict"], o["reason"]) != (c["reader"]["verdict"], c["reader"]["reason"]):
                changed.append({"id": c["id"], "truth": c["truth"]["label"], "main": [o["verdict"], o["reason"]],
                                "new": [c["reader"]["verdict"], c["reader"]["reason"]]})
        res[b] = {"cases": len(cases), "outcomes": dict(outcomes), "tag_counts": dict(tags),
                  "main_tag_counts": main_r2[b]["tag_counts"],
                  "tag_counts_equal_main": dict(tags) == {k: v for k, v in main_r2[b]["tag_counts"].items()},
                  "viii_reasons": sum(any(v in (c["reader"]["reason"] or "") for v in FIRED) for c in cases),
                  "changed_vs_main": changed}
    OUTX.mkdir(parents=True, exist_ok=True)
    (OUTX / "step2_r2.json").write_text(json.dumps(res, indent=1) + "\n")
    for b, x in res.items():
        print(b, x["cases"], x["outcomes"], "tags equal main:", x["tag_counts_equal_main"], "viii:",
              x["viii_reasons"], "changed:", len(x["changed_vs_main"]))
    return 0 if all(x["outcomes"].get(k, 0) == 0 for x in res.values()
                    for k in ("false_verified", "false_refuted", "crash")) else 1


# ------------------------------------------------------------------------------------------------ report

DECIDED = ("VERIFIED", "REFUTED", "VERIFIED-UNDER")
NEW_SETS = ("f5", "a7")
# existing toys whose decided verdict on main A7 refuses and which Julia shows false (out/a7/julia_existing.json,
# julia_existing.py: julia_f5's driver on these toys)
KNOWN_FALSE = {}
_JE = OUTX / "julia_existing.json"
if _JE.exists():
    for _x in json.loads(_JE.read_text())["rows"]:
        if _x["got"]["label"] in ("error", "not EC"):
            KNOWN_FALSE[(_x["set"], _x["id"])] = (f"main's false verdict (Julia: {_x['got']['label']}"
                                                  + (f", {_x['got']['error'].split(':')[0]}" if _x["got"].get("error")
                                                     else "") + ") refused by A7")


def _julia():
    f5 = {x["id"]: x["got"] for x in json.loads((OUT / "f5" / "main" / "julia_f5.json").read_text())["rows"]}
    a7 = {x["id"]: x["got"] for x in json.loads((OUTX / "julia_a7.json").read_text())["rows"]}
    design = {t["id"] for t in json.loads((HERE / "toys" / "a7" / "MANIFEST.json").read_text())["toys"]
              if t["by_design"]}
    return {"f5": f5, "a7": a7}, design


def _rule(new_reason):
    for r in ("A7a", "A7b", "A7c"):
        if f"{r}: " in (new_reason or ""):
            return r
    return None


def _explain(w, c, jl, design):
    """(kind, text) of one verdict / reason change: 'false refused', 'by design', 'over-refusal' or 'unexplained'."""
    mv, nv, nr = c["main"][0], c["new"][0], c["new"][1]
    if len(c["main"]) == 4 and c["main"][:2] == c["new"][:2] and c["main"][2] in DECIDED and c["new"][2] == "UNKNOWN" \
            and _rule(c["new"][3]):
        return "reader only", (f"counted verdict unchanged ({mv}: the tripwire's refusal); the reader's "
                               f"{c['main'][2]} refused by {_rule(c['new'][3])} under it")
    if (w, c["id"]) in KNOWN_FALSE:
        return "false refused", KNOWN_FALSE[(w, c["id"])]
    rule = _rule(nr)
    if not (mv in DECIDED and nv == "UNKNOWN" and rule):
        return "unexplained", "UNEXPLAINED"
    if w in NEW_SETS:
        lab = (jl[w].get(c["id"]) or {}).get("label")
        if lab in ("not EC", "error"):
            return "false refused", f"main's false {mv} (Julia: {lab}) refused by {rule}"
        if lab == "EC" and c["id"] in design:
            return "by design", f"main's true {mv} (Julia: EC) refused by {rule}, by design (entry, part 4)"
    return "over-refusal", f"OVER-REFUSAL: main's {mv} refused by {rule}"


def report():
    T = json.loads((OUTX / "step2_toys.json").read_text())
    C = json.loads((OUTX / "step2_c3.json").read_text())
    F = json.loads((OUTX / "step2_frozen_toys.json").read_text())
    R = json.loads((OUTX / "step2_r2.json").read_text()) if (OUTX / "step2_r2.json").exists() else None
    jl, design = _julia()
    L = ["# STEP 2 after amendment A7: new svector_ctor.py + a7_allowlist.py against main's", "",
         "Entry 20261212T035122Z part 7(c). new = this tree's svector_ctor.py (A7 wired) and a7_allowlist.py; main = "
         "svector_ctor.py at main eddb6aa7 (no A7), put first on sys.path in its own process; everything else (reader "
         "tree 78c16a76, muladd_prepass, evalpoly_sum, index_allowlist, dispatch_unique, overload_a4, tripwire_v4) is "
         "the same file in both. a6 stack = tripwire_v4 + dispatch_unique; a4 stack = overload_a4 (judge_package, "
         "check_key, combine). 'fired' = A7 recorded a failure (certificate['a7'], also on an UNKNOWN; main: never). "
         "Round 2: the new code against main's record (frozen rerun cases_<B>.jsonl for verdict and reason, "
         "out/a6/r2.json for tag counts). Regenerate: the phases in step2_a7.py's docstring.", "",
         "| set | stack | cases | verdict/reason changed | tags only | fired (new / main) | crash |",
         "|---|---|---|---|---|---|---|"]
    for k, s in T.items():
        stack, w = k.split("/")
        L.append(f"| toys {w} | {stack} | {s['cases']} | {len(s['changed'])} | {len(s['tags_only'])} | "
                 f"{s['viii_fired']} / {s['viii_fired_main']} | {s['crash']} |")
    L.append(f"| frozen reader's toy files (flux* keys, PRIMARY and S) | a6 | {F['cases']} | {len(F['changed'])} | "
             f"{len(F['tags_only'])} | {F['viii_fired']} / {F['viii_fired_main']} | {F['crash']} |")
    for stack, s in C.items():
        L.append(f"| C3 round | {stack} | {s['cases']} | {len(s['changed'])} | {len(s['tags_only'])} | "
                 f"{s['viii_fired']} / {s['viii_fired_main']} | {s['crash']} |")
    if R:
        for b, x in R.items():
            L.append(f"| round 2 batch {b} (vs main's record) | a6 | {x['cases']} | {len(x['changed_vs_main'])} | "
                     f"tag counts equal main's: {x['tag_counts_equal_main']} | {x['viii_reasons']} (reasons) / - | "
                     f"{x['outcomes'].get('crash', 0)} |")
    L += ["", "C3 false verdicts with the new code: " + "; ".join(f"{k}: {v['false']}" for k, v in C.items()) + ".",
          "", "VERIFIED-UNDER (A4's verdict on the a4 stack): the " + PHYSICAL + ".", ""]
    if R:
        L += ["Round 2 outcomes with the new code: " + "; ".join(f"{b}: {x['outcomes']}" for b, x in R.items())
              + ".", ""]
    L += ["## Every verdict, reason or tag change, explained", ""]
    kinds = collections.Counter()
    over = []

    def add(title, w, c):
        kind, why = _explain(w, c, jl, design)
        kinds[kind] += 1
        if kind == "over-refusal":
            over.append(f"[{title}] {c['id']}")
        L.append(f"- [{title}] {c['id']}: main {c['main'][0]} ({c['main'][1]}) -> new {c['new'][0]} "
                 f"({c['new'][1]}). {why}.")

    for k, s in T.items():
        for c in s["changed"]:
            add(k, k.split("/")[1], c)
        for x in s["tags_only"]:
            kinds["unexplained"] += 1
            L.append(f"- [{k}] {x['id']} (tags only): added {x['added']}, removed {x['removed']}. UNEXPLAINED.")
    for title, s in [("frozen toys", F)] + [(f"C3 {k}", v) for k, v in C.items()]:
        for c in s["changed"]:
            add(title, "", c)
        for c in s["tags_only"]:
            kinds["unexplained"] += 1
            L.append(f"- [{title}] {c['id']} (tags only): {c}. UNEXPLAINED.")
    for b, x in (R or {}).items():
        for c in x["changed_vs_main"]:
            add(f"round 2 {b} ({c['truth']})", "", c)
        if not x["tag_counts_equal_main"]:
            kinds["unexplained"] += 1
            L.append(f"- [round 2 {b}] tag counts differ from main's record. UNEXPLAINED.")
    L += ["", f"Changes by kind: {dict(kinds)}.", "",
          "Over-refusals (a decided verdict of main, on a case that is not one of the entry's by-design a7 toys and "
          "not a false verdict of main, turned UNKNOWN by A7): "
          + ("none." if not over else f"{len(over)}: " + "; ".join(over) + "."), "",
          "## Where A7 fired without changing anything", "",
          "Cases already UNKNOWN for the reader's own reason on which A7 also records a failure (a second recorded "
          "cause; verdict and reason are main's):", ""]
    fired = []
    for k, s in T.items():
        ch = {c["id"] for c in s["changed"]}
        for x in s["rows_new"]:
            if x.get("viii") and x["id"] not in ch:
                fired.append(f"- [{k}] {x['id']}: {x['counted']} ({x['counted_reason']}); A7: {x['a7'][0]}")
    for stack, s in C.items():
        ch = {c["id"] for c in s["changed"]}
        for x in s["rows_new"]:
            if x.get("viii") and x["id"] not in ch:
                fired.append(f"- [C3 {stack}] {x['id']} ({x['truth']}): {x['counted']} ({x['counted_reason']}); "
                             f"A7: {x['a7'][0]}")
    for x in F["rows_new"]:
        if x.get("viii"):
            fired.append(f"- [frozen toys] {x['id']}: {x['verdict']} ({x['reason']})")
    L += fired or ["None."]
    L.append("")
    (OUTX / "STEP2_A7.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if kinds.get("unexplained", 0) == 0 else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["toys", "c3", "frozen-toys", "r2", "r2-compare", "report", "one"])
    ap.add_argument("rest", nargs="*")
    ap.add_argument("--batch", choices=["A", "B", "C"])
    ap.add_argument("--out")
    ap.add_argument("--work")
    ap.add_argument("--module-dir")
    a = ap.parse_args()
    if a.phase == "one":
        kind = a.rest[0]
        if kind == "toys":
            one_toys(a.rest[1], a.rest[2], a.module_dir)
        elif kind == "c3":
            one_c3(a.rest[1], a.module_dir)
        else:
            one_frozen(a.module_dir)
    elif a.phase == "toys":
        sys.exit(toys())
    elif a.phase == "c3":
        sys.exit(c3())
    elif a.phase == "frozen-toys":
        sys.exit(frozen_toys())
    elif a.phase == "r2":
        r2(a.batch, a.out)
    elif a.phase == "r2-compare":
        sys.exit(r2_compare(Path(a.work)))
    else:
        sys.exit(report())
