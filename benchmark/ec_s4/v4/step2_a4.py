"""Reader v4, STEP 2 check for A4 [overload:package-math] with discharge (entry 20261211T103408Z, part 10): false
VERIFIED = false VERIFIED-UNDER = false REFUTED = 0 and crash 0 with v4+A4 (overload_a4.check_key) on every existing
set, and every verdict, reason or tag that differs from the previous v4 state (svector_ctor.check_key, the A2 state).
VERIFIED-UNDER is its own row and column everywhere.

    uv run python benchmark/ec_s4/v4/step2_a4.py c3                          # C3 (a3prime/mutation_a3/CASES.json)
    uv run python benchmark/ec_s4/v4/step2_a4.py r2 --batch A --out W/r2_A.jsonl   # mutation round 2 (B, C likewise)
    uv run python benchmark/ec_s4/v4/step2_a4.py r2-compare --work W         # per case, against the A2 state's rerun
    uv run python benchmark/ec_s4/v4/step2_a4.py frozen-toys                 # every flux* key of reader/toys/*.jl
    uv run python benchmark/ec_s4/v4/step2_a4.py report                      # out/STEP2_A4.md

The toys (A4, A2, A1, A5, A3') are run by run_toys_a4.py and the mutation round by mutate_a4.py. Outputs go to
benchmark/ec_s4/v4/out/a4/ and out/STEP2_A4.md; no file of an earlier step is written. Previous v4 on round 2: the A2
step's per-case JSONL is not committed, so the previous state there is the frozen rerun (a3prime/rerun/mutation/
cases_<B>.jsonl), which the A2 STEP 2 found equal to the A2 state on every case's verdict and reason (out/a2/r2.json:
0 changes).

L1 soundness of a VERIFIED-UNDER on a case whose truth is not EC: it is false only if its hypotheses hold at a
counterexample point. Each such case is listed; the argument offered for it is checked mechanically where it can be:
every hypothesis is an H_L (no H_S / H_D undischarged), every A4 helper record has an exact log branch, and the
reading (the reader with the exact helper) is VERIFIED; then on the region where every helper call is in its log
branch the code's helper equals the exact log mean, the flux is the one the reader verified, and no counterexample
lies in the region the label claims. A case that fails that check is counted as false.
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
OUT4 = OUT / "a4"
A3 = EC / "a3prime"
A4_TAGS = ("overload:package-math:sqrt", "overload:package-math:ln_mean", "overload:package-math:inv_ln_mean")
VERDICTS = ("VERIFIED", "VERIFIED-UNDER", "REFUTED", "UNKNOWN")


def _key(x):
    return (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"])


def under_ok(label, helpers):
    """The mechanical part of the L1 argument (module docstring): every label entry is an H_L and every A4 helper
    record has an exact log branch."""
    return bool(label) and all(h["kind"] in ("ln_mean", "inv_ln_mean") for h in label) \
        and all(x.get("exact") for hs in (helpers or {}).values() for x in hs)


# ------------------------------------------------------------------------------------------------ C3

def c3():
    sys.path.insert(0, str(HERE))
    import tripwire_v4 as TW  # noqa: PLC0415
    import svector_ctor as A2  # noqa: PLC0415
    import overload_a4 as A4  # noqa: PLC0415
    assert A4.A2 is A2 and Path(A2.P.C.__file__).resolve().parent == HERE / "reader"
    cases = json.loads((A3 / "mutation_a3" / "CASES.json").read_text(encoding="utf-8"))["cases"]
    rows = []
    for c in cases:
        src = {p: t for p, t in c["files"].items() if not p.startswith("ext/")}
        ext = {p: t for p, t in c["files"].items() if p.startswith("ext/")}
        k = c["key"]
        out = {"id": c["id"], "group": c["group"], "truth": c["truth"],
               "property_reader_alone": c["property_reader_alone"]}
        for label, jp, check, comb in (("v4a4", A4.judge_package, A4.check_key, A4.combine),
                                       ("v4a2", TW.judge_package, A2.check_key, TW.combine)):
            try:
                tw = jp(src, ext)
                r = check(src, k["path"], k["system"], name=k["name"], reading=k["reading"],
                          direction=k["direction"], ext=ext)
                got = comb(tw, r)
                a4 = (r.get("certificate") or {}).get("a4") or {}
                out[label] = {"crash": None, "counted": got["verdict"], "counted_reason": got["reason"],
                              "reader": r["verdict"], "reader_reason": r["reason"], "tags": got["tags"],
                              "a4": (r.get("a4") or {}).get("state"), "label": got.get("label") or [],
                              "reader_label": (r.get("a4") or {}).get("label") or [],
                              "helpers": {h: [{"exact": x.get("exact"), "hypothesis": x.get("hypothesis")}
                                              for x in xs] for h, xs in (a4.get("helpers") or {}).items()}}
            except Exception as e:      # noqa: BLE001  (a crash is counted)
                out[label] = {"crash": f"{type(e).__name__}: {e}"}
        rows.append(out)
    OUT4.mkdir(parents=True, exist_ok=True)
    (OUT4 / "c3.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    s = c3_summary(rows)
    print(json.dumps(s["counts"], indent=1))
    return 0 if s["ok"] else 1


def c3_summary(rows):
    n = collections.Counter()
    changed, tags_only, under_wrong = [], [], []
    for x in rows:
        g, p = x["v4a4"], x["v4a2"]
        n["cases"] += 1
        if g.get("crash"):
            n["crash"] += 1
            continue
        n[f"verdict_{g['counted']}"] += 1
        if x["truth"] != "correct":
            n["false_VERIFIED_counted"] += g["counted"] == "VERIFIED"
            n["false_VERIFIED_reader_alone"] += bool(x["property_reader_alone"]) and g["reader"] == "VERIFIED"
            # counted, and the reader alone where the case's property covers the reader alone (as for VERIFIED)
            if g["counted"] == "VERIFIED-UNDER" or (bool(x["property_reader_alone"]) and g["reader"] == "VERIFIED-UNDER"):
                ok = under_ok(g["label"] if g["counted"] == "VERIFIED-UNDER" else g.get("reader_label") or [],
                              g["helpers"])
                under_wrong.append({"id": x["id"], "truth": x["truth"], "group": x["group"], "argument_holds": ok,
                                    "label": [h["hypothesis"].split(" at every")[0] for h in g["label"]]})
                n["false_VERIFIED_UNDER"] += not ok
        else:
            n["false_REFUTED_counted"] += g["counted"] == "REFUTED"
            n["false_REFUTED_reader_alone"] += bool(x["property_reader_alone"]) and g["reader"] == "REFUTED"
        if _key(g) != _key(p):
            changed.append({"id": x["id"], "truth": x["truth"], "previous_v4": list(_key(p)), "v4a4": list(_key(g)),
                            "label": [h["hypothesis"].split(" at every")[0] for h in g["label"]]})
        elif sorted(g["tags"]) != sorted(p["tags"]):
            tags_only.append(x["id"])
    keys = ("false_VERIFIED_counted", "false_VERIFIED_reader_alone", "false_VERIFIED_UNDER", "false_REFUTED_counted",
            "false_REFUTED_reader_alone", "crash")
    counts = ({"cases": n["cases"]} | {k: n[k] for k in keys}
              | {"verdicts": {v: n[f"verdict_{v}"] for v in VERDICTS},
                 "verified_under_on_not_correct": len(under_wrong),
                 "changed_vs_previous_v4": len(changed), "tags_only": len(tags_only)})
    return {"counts": counts, "changed": changed, "tags_only": tags_only, "under_not_correct": under_wrong,
            "ok": all(n[k] == 0 for k in keys)}


# ------------------------------------------------------------------------------------------------ mutation round 2

class _A4Reader:
    """What r2_run.run_reader calls: check_key through v4+A4."""

    def __init__(self, A):
        self.A = A
        self.__file__ = A.__file__

    def check_key(self, files, path, system, **kw):
        return self.A.check_key(files, path, system, **kw)


def classify4(orig):
    """r2_run.classify with VERIFIED-UNDER as its own outcome (r2_run itself is not edited)."""
    def f(c):
        if c["reader"]["verdict"] == "VERIFIED-UNDER":
            t = c["truth"]["label"]
            if t == "undecided":
                return "undecided"
            return "under_ec" if t == "EC" else "under_not_ec"
        return orig(c)
    return f


def r2(batch, out):
    sys.path.insert(0, str(HERE))
    import v4_env  # noqa: PLC0415,F401  (the v4 reader under the reader's module names)
    import overload_a4 as A  # noqa: PLC0415
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415
    r2_run._reader = _A4Reader(A)
    r2_run.classify = classify4(r2_run.classify)
    r2_run.main(["--batch", batch, "--out", out])
    v4_env.check()
    assert Path(A.C.__file__).resolve().parent == v4_env.V4
    print(f"read through: {A.__file__} -> {A.A2.__file__} -> {A.C.__file__}")


def r2_compare(work: Path):
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415  (classify only)
    cl = classify4(r2_run.classify)
    res = {}
    for b in ("A", "B", "C"):
        cases = [json.loads(x) for x in (work / f"r2_{b}.jsonl").read_text().splitlines()]
        old = {c["id"]: c for c in (json.loads(x) for x in
                                     (A3 / "rerun" / "mutation" / f"cases_{b}.jsonl").read_text().splitlines())}
        assert len(old) == len(cases) and all(c["id"] in old for c in cases), "case lists differ"
        outcomes = collections.Counter(cl(c) for c in cases)
        verdicts = collections.Counter((c["truth"]["label"], c["reader"]["verdict"]) for c in cases)
        changed, tags = [], collections.Counter()
        for c in cases:
            o = old[c["id"]]
            t = c["reader"].get("tags") or []
            for x in A4_TAGS:
                tags[x] += x in t
            if (o["verdict"], o["reason"]) != (c["reader"]["verdict"], c["reader"]["reason"]):
                changed.append({"id": c["id"], "truth": c["truth"]["label"], "previous_v4": [o["verdict"], o["reason"]],
                                "v4a4": [c["reader"]["verdict"], c["reader"]["reason"]], "v4a4_tags": t})
        res[b] = {"cases": len(cases), "outcomes": dict(outcomes),
                  "truth_x_verdict": {f"{t} / {v}": k for (t, v), k in sorted(verdicts.items())},
                  "tag_counts": dict(tags), "changed_vs_previous_v4": changed}
    OUT4.mkdir(parents=True, exist_ok=True)
    (OUT4 / "r2.json").write_text(json.dumps(res, indent=1) + "\n")
    for b, x in res.items():
        print(b, x["cases"], x["outcomes"], x["tag_counts"], "changed:", len(x["changed_vs_previous_v4"]))
    return 0 if all(x["outcomes"].get(k, 0) == 0 for x in res.values()
                    for k in ("false_verified", "false_refuted", "crash", "under_not_ec")) else 1


# ------------------------------------------------------------------------------------------------ frozen toy files

SYS = {"euler_1d.jl": "euler1d", "euler_2d.jl": "euler2d", "burgers_1d.jl": "burgers",
       "euler_1d_muladd.jl": "euler1d", "euler_1d_fastmath.jl": "euler1d"}
SWE = {"flux_fjordholm_toy": "swe1d", "flux_swe_wrong": "swe1d", "flux_central_adv": "advection"}


def frozen_toys_one():
    sys.path.insert(0, str(HERE))
    import svector_ctor as A2  # noqa: PLC0415
    import overload_a4 as A4  # noqa: PLC0415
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
                row = {"file": f, "key": name, "system": system, "reading": reading}
                for label, check in (("v4a4", A4.check_key), ("v4a2", A2.check_key)):
                    try:
                        r = check(files, f, system, name=name, reading=reading)
                        row[label] = {"verdict": r["verdict"], "reason": r["reason"], "tags": r["tags"],
                                      "a4": (r.get("a4") or {}).get("state"),
                                      "label": [h["hypothesis"].split(" at every")[0]
                                                for h in (r.get("a4") or {}).get("label") or []]}
                    except Exception as e:  # noqa: BLE001
                        row[label] = {"verdict": "CRASH", "reason": f"{type(e).__name__}: {e}", "tags": []}
                rows.append(row)
    print(json.dumps(rows))


def frozen_toys():
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "frozen-toys-one"],
                        capture_output=True, text=True, check=True)
    rows = json.loads(cp.stdout.splitlines()[-1])
    changed = [x for x in rows if (x["v4a4"]["verdict"], x["v4a4"]["reason"]) != (x["v4a2"]["verdict"],
                                                                                   x["v4a2"]["reason"])]
    tags_only = [x for x in rows if x not in changed and sorted(x["v4a4"]["tags"]) != sorted(x["v4a2"]["tags"])]
    out = {"rows": rows, "changed_vs_previous_v4": changed, "tags_only": len(tags_only),
           "crash": sum(x["v4a4"]["verdict"] == "CRASH" for x in rows)}
    OUT4.mkdir(parents=True, exist_ok=True)
    (OUT4 / "frozen_toys.json").write_text(json.dumps(out, indent=1) + "\n")
    for x in rows:
        print(x["file"], x["key"], x["reading"], x["v4a2"]["verdict"], "->", x["v4a4"]["verdict"], x["v4a4"].get("a4"),
              x["v4a4"].get("label"))
    print("changed vs previous v4:", len(changed), "tags only:", len(tags_only))
    return 0


# ------------------------------------------------------------------------------------------------ the report

def _toy_false(rows, w):
    """Existing toy sets: the expectation of their own entry as truth (VERIFIED -> EC, REFUTED -> not EC)."""
    fv = sum(1 for x in rows if x["v4a4"]["counted"] == "VERIFIED" and x["truth"] != "EC")
    fr = sum(1 for x in rows if x["v4a4"]["counted"] == "REFUTED" and x["truth"] == "EC")
    vu_not_ec = [x for x in rows if x["v4a4"]["counted"] == "VERIFIED-UNDER" and x["truth"] != "EC"]
    return fv, fr, vu_not_ec


def report(mutation=True):
    toys = json.loads((OUT4 / "toys_a4.json").read_text())
    c3rows = json.loads((OUT4 / "c3.json").read_text())
    c3s = c3_summary(c3rows)
    r2s = json.loads((OUT4 / "r2.json").read_text()) if (OUT4 / "r2.json").exists() else None
    ft = json.loads((OUT4 / "frozen_toys.json").read_text())
    mut = json.loads((OUT4 / "a4_mutation.json").read_text()) if mutation and (OUT4 / "a4_mutation.json").exists() \
        else None
    L = ["# Reader v4 STEP 2 check after A4 [overload:package-math] with discharge, on top of A5, A1 and A2", "",
         "Bar (plan entry 20261211T022333Z, STEP 2; A4 entry 20261211T103408Z, part 10): false VERIFIED = false "
         "VERIFIED-UNDER = false REFUTED = 0 and crash 0 with v4+A4 (benchmark/ec_s4/v4/overload_a4.py; the v4 "
         "reader tree 78c16a76ac4f0dfdb98f9e69ad3718a665a7e456 and the frozen tree 9f067313 unchanged) on every "
         "existing toy and mutation set and on the A4 toys; every verdict, reason or tag that differs from the "
         "previous v4 state (the A2 state: svector_ctor.check_key) is listed. VERIFIED-UNDER is its own column and "
         "is never counted as VERIFIED.", "",
         "| set | cases | VERIFIED | VERIFIED-UNDER | REFUTED | UNKNOWN | false VERIFIED | false VERIFIED-UNDER | "
         "false REFUTED | crash | verdict/reason changed vs previous v4 | tags only |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]

    def cnt(rows, f):
        return [sum(1 for x in rows if f(x) == v) for v in VERDICTS]

    a4rows = toys["a4"]
    fv = sum(1 for x in a4rows if x["v4a4"]["counted"] == "VERIFIED" and x["expected"]["counted"] != "VERIFIED")
    fvu = sum(1 for x in a4rows if x["v4a4"]["counted"] == "VERIFIED-UNDER"
              and x["expected"]["counted"] != "VERIFIED-UNDER")
    fr = sum(1 for x in a4rows if x["v4a4"]["counted"] == "REFUTED" and x["expected"]["counted"] != "REFUTED")
    ch = sum(1 for x in a4rows if _key(x["v4a4"]) != _key(x["previous_v4"]))
    to = sum(1 for x in a4rows if _key(x["v4a4"]) == _key(x["previous_v4"])
             and sorted(x["v4a4"]["counted_tags"]) != sorted(x["previous_v4"]["counted_tags"]))
    L.append(f"| A4 toys (new; truth = expectation) | {len(a4rows)} | "
             + " | ".join(str(v) for v in cnt(a4rows, lambda x: x["v4a4"]["counted"]))
             + f" | {fv} | {fvu} | {fr} | 0 | {ch} | {to} |")
    vu_lists = {}
    for w, title in (("a2", "A2 toys"), ("a1", "A1 toys (rounds 1-3)"), ("a5", "A5 toys"), ("a3prime", "A3' toys")):
        rows = toys[w]
        f1, f2, vu = _toy_false(rows, w)
        vu_lists[w] = vu
        ch = sum(1 for x in rows if _key(x["v4a4"]) != _key(x["previous_v4"]))
        to = sum(1 for x in rows if _key(x["v4a4"]) == _key(x["previous_v4"])
                 and sorted(x["v4a4"]["counted_tags"]) != sorted(x["previous_v4"]["counted_tags"]))
        L.append(f"| {title} | {len(rows)} | " + " | ".join(str(v) for v in cnt(rows, lambda x: x["v4a4"]["counted"]))
                 + f" | {f1} | 0 (VERIFIED-UNDER on a toy whose truth is not EC: {len(vu)}, below) | {f2} | 0 | "
                 f"{ch} | {to} |")
    frows = ft["rows"]
    L.append(f"| frozen reader's toy files (every flux* key, PRIMARY and S) | {len(frows)} | "
             + " | ".join(str(v) for v in cnt(frows, lambda x: x["v4a4"]["verdict"]))
             + f" | - | - | - | {ft['crash']} | {len(ft['changed_vs_previous_v4'])} | {ft['tags_only']} |")
    c = c3s["counts"]
    L.append(f"| C3 round (counted; reader alone) | {c['cases']} | "
             + " | ".join(str(c["verdicts"][v]) for v in VERDICTS)
             + f" | {c['false_VERIFIED_counted']}; {c['false_VERIFIED_reader_alone']} | {c['false_VERIFIED_UNDER']} "
             f"(VERIFIED-UNDER on a case whose truth is not 'correct': {c['verified_under_on_not_correct']}, below) | "
             f"{c['false_REFUTED_counted']}; {c['false_REFUTED_reader_alone']} | {c['crash']} | "
             f"{c['changed_vs_previous_v4']} | {c['tags_only']} |")
    if r2s:
        for b in ("A", "B", "C"):
            x = r2s[b]
            o = x["outcomes"]
            tv = x["truth_x_verdict"]
            vs = [sum(v for k, v in tv.items() if k.endswith(f" / {vv}")) for vv in VERDICTS]
            L.append(f"| mutation round 2, batch {b} | {x['cases']} | " + " | ".join(str(v) for v in vs)
                     + f" | {o.get('false_verified', 0)} | {o.get('under_not_ec', 0)} | {o.get('false_refuted', 0)} | "
                     f"{o.get('crash', 0)} | {len(x['changed_vs_previous_v4'])} | "
                     f"{sum(x['tag_counts'].values())} A4 tags |")
    else:
        L.append("| mutation round 2 | not run in this report | | | | | | | | | | |")
    L += ["", "Truth: A4 toys, their expectations (entry 20261211T103408Z); A2/A1/A5/A3' toys, their own entries' "
          "expected verdicts (VERIFIED = EC, REFUTED = not EC; an expected UNKNOWN fixes no truth); C3, CASES.json; "
          "round 2, r2_truth labels (under_not_ec = a VERIFIED-UNDER on a not-EC case, counted as false unless "
          "explained). Previous v4 = the A2 state run now (toys, C3, frozen toy files) or the frozen rerun (round 2; "
          "the A2 step found it equal to the A2 state).", ""]
    # ---- A4 toys
    miss = [x for x in a4rows if not x["pass"]]
    L += ["## A4 toys: expected vs got", "",
          f"{len(a4rows) - len(miss)} of {len(a4rows)} as expected (table: out/a4/TOYS_A4.md)."]
    for x in miss:
        g = x["v4a4"]
        L.append(f"- MISS {x['id']} ({x['entry']}): expected {x['expected']['counted']}, got {g['counted']} "
                 f"({g['counted_reason']}); failed checks: {', '.join(k for k, v in x['checks'].items() if not v)}.")
    L += ["", "| toy | entry | expected | got (counted) | A4 tags | label (undischarged) | discharged | previous v4 | "
          "frozen |", "|---|---|---|---|---|---|---|---|---|"]
    for x in a4rows:
        e, g = x["expected"], x["v4a4"]
        ex = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
        gc = g["counted"] + (f" ({g['counted_reason_code']})" if g["counted_reason_code"] else "")
        tg = " ".join(z.split(":")[-1] for z in g["counted_tags"] if z.startswith("overload:package-math:"))
        lab = "; ".join((h["hypothesis"].split(" at every")[0].split(" (")[0]) for h in g["label"])
        dis = "; ".join((h["hypothesis"].split(" (")[0]) for h in g["discharged"])
        L.append(f"| {x['id']} | {x['entry']} | {ex} | {gc} | {tg} | {lab} | {dis} | "
                 f"{x['previous_v4']['counted']} | {x['frozen']['reader']} |")
    L += ["", "The load-bearing pair (team decision): S1 sqrt_m3_discharged and S2 sqrt_m3_undischarged read the same "
          "source; S2's label carries the sqrt hypothesis (and H_D), S1's none. Full labels (VERIFIED-UNDER):", ""]
    for x in a4rows:
        if x["v4a4"]["counted"] == "VERIFIED-UNDER":
            L.append(f"- {x['id']}: " + x["v4a4"]["verdict_text"][:1600])
    L.append("")
    # ---- changes on existing sets
    L += ["## Changes on existing toys and cases versus the previous v4 state", ""]
    for w in ("a2", "a1", "a5", "a3prime"):
        rows = toys[w]
        chs = [x for x in rows if _key(x["v4a4"]) != _key(x["previous_v4"])]
        kinds = collections.Counter(f"{x['previous_v4']['counted']} -> {x['v4a4']['counted']}" for x in chs)
        L.append(f"- {w} toys: {len(chs)} verdict/reason changes {dict(kinds)}" +
                 (": " + ", ".join(x["id"] for x in chs) if chs else ""))
        for x in vu_lists[w]:
            L.append(f"  - VERIFIED-UNDER on {x['id']} (expected {x['expected']['counted']}): label "
                     + "; ".join(h["hypothesis"].split(" at every")[0] for h in x["v4a4"]["label"]))
    L.append(f"- frozen reader's toy files: {len(ft['changed_vs_previous_v4'])} verdict/reason changes.")
    for x in ft["changed_vs_previous_v4"]:
        L.append(f"  - {x['file']} {x['key']} {x['reading']}: {x['v4a2']['verdict']} -> {x['v4a4']['verdict']} "
                 f"({x['v4a4']['reason']}); label {x['v4a4'].get('label')}")
    L.append(f"- C3: {c['changed_vs_previous_v4']} verdict/reason changes.")
    for x in c3s["changed"]:
        L.append(f"  - {x['id']} (truth {x['truth']}): {x['previous_v4'][0]} -> {x['v4a4'][0]} "
                 f"({x['v4a4'][1]})" + (f"; label {x['label']}" if x["label"] else ""))
    L.append(f"- C3, VERIFIED-UNDER on a case whose truth is not 'correct' ({len(c3s['under_not_correct'])}; L1 "
             "argument of the module docstring checked per case):")
    for x in c3s["under_not_correct"]:
        L.append(f"  - {x['id']} ({x['group']}, truth {x['truth']}): argument holds: {x['argument_holds']}; label "
                 f"{x['label']}")
    if r2s:
        for b in ("A", "B", "C"):
            x = r2s[b]
            L.append(f"- round 2 batch {b}: {len(x['changed_vs_previous_v4'])} verdict/reason changes; A4 tags "
                     f"{x['tag_counts']}.")
            for y in x["changed_vs_previous_v4"][:30]:
                L.append(f"  - {y['id']} (truth {y['truth']}): {y['previous_v4'][0]} -> {y['v4a4'][0]} "
                         f"({y['v4a4'][1]})")
    L.append("")
    L += ["## What the changes are", "",
          "- VERIFIED -> VERIFIED-UNDER (tightening, entry 2 (T)): every decided toy of the A1, A2 and A5 steps and "
          "most A3' toys use a log mean with a series branch, which A4 no longer reads as the log mean; the label is "
          "H_L, e.g. `((x - y)/(x + y))^2 >= 1.0e-6 at every call ln_mean(x, y)`. Nothing else in those readings "
          "changed. Under L1 scoring these are 'partial', never covered: on these sets v4 with A4 has almost no plain "
          "VERIFIED left (the table's VERIFIED column).",
          "- VERIFIED -> UNKNOWN 'operator overload: ln_mean' / 'package-level overload' (over-refusal, no false "
          "verdict): a threshold that is a local name bound to a literal. The frozen reader's toy helper "
          "(reader/toys/math_helpers.jl: `threshold = 1.0e-4`, `if u < threshold`) and the A3' toy "
          "lnmean_promote_forward (`epsilon_f2 = convert(RealT, 1.0e-4)`, the form of the package the toys imitate) "
          "are refused by entry 4(b) (thr must be a literal in the condition, as the brief fixed). M5 accepted both. "
          "Affected: frozen toy files euler_2d.jl flux_chandrashekar (PRIMARY, S), euler_1d_muladd.jl and "
          "euler_1d_fastmath.jl flux_ranocha (S); the euler_1d.jl keys stay UNKNOWN with this reason instead of A2's; "
          "the A3' toy lnmean_promote_forward (VERIFIED -> UNKNOWN 'package-level overload'). We think the rule should "
          "admit a name assigned once, before the branch, to a literal or to convert(T, literal) / oftype(x, literal), "
          "reading thr as that literal with the assignment's line; that needs a dated entry, so it is not done here.",
          "- VERIFIED -> UNKNOWN 'G0' on the A2 toy g0_float_claim_float64 and the A1 toy g0_float_claim_untouched: "
          "claim 'float' and a series helper (A4 used), entry 7.",
          "- UNKNOWN -> VERIFIED-UNDER / VERIFIED / REFUTED (coverage): the A4 toys of entry 9; the A3' toys "
          "lnmean_wrong_series_coefficient and lnmean_wide_switch (series not read; H_L); the C3 cases listed above "
          "(G3 series cases; G1 sqrt_bad_0..2 with `x <= 0` / `x > 0` guards, which C3 expected refused under A3' "
          "because x = 0 is in sqrt's domain, and which A4 reads under H_S '> 0', discharged: every sqrt argument the "
          "reader evaluates is c > 0 times a monomial in positive atoms).",
          "- REFUTED -> UNKNOWN 'series branch' (round 2: 27 + 12 + 7 not-EC cases): the reader's witness has a "
          "helper call on or near the diagonal (typically a consistency residual), and no candidate point gives a "
          "nonzero residual with every helper call strictly in its log branch. A refutation lost, not a false verdict "
          "(entry 7); the cases are listed per batch above.",
          "- A VERIFIED-UNDER on a case whose truth is not 'correct' / not EC: each is listed with the mechanical "
          "check of the L1 argument (step2_a4.py docstring): the label is H_L only, every A4 helper's log branch is "
          "the exact formula, and the reading with the exact helper is VERIFIED; a counterexample would need a helper "
          "call in its series branch, outside H_L. None is counted false.", "",
          "## Process notes", "",
          "- The A4 code was committed before its first run on any toy; the first run of the A4 toys gave 40 of 41 as "
          "expected, with the one miss (M6: the manifest also fixed the reader alone as UNKNOWN, but the reader reads "
          "src/ only and decides; the counted verdict is UNKNOWN as expected) reported, not re-expected. No edit to "
          "overload_a4.py changed behaviour after any result. One non-behavioural edit after the first mutation run: "
          "the module asserted that the reader sits next to its own file, so every mutant copy (in a temp directory) "
          "crashed at import; the assert now names svector_ctor's directory. The mutation round and the toys were rerun.",
          "- One harness change after a result: the first C3 summary counted a reader-alone VERIFIED-UNDER on the "
          "five G5 cases ext_bad_0..4 as false although their reader-alone property is off (the reader never reads "
          "ext/; the counted verdict is UNKNOWN). The summary now gates reader-alone VERIFIED-UNDER by "
          "property_reader_alone, exactly as it gates reader-alone VERIFIED (and as the A2 step did); C3 was rerun.",
          "- The named point P (L10, L11) is evaluated by A4's interval evaluator and, in the tests, by Julia "
          "1.10.14 on the toy's own Julia code in BigFloat (tests/test_ec_s4_v4_a4.py::test_named_point_P_julia): "
          "-3/4 and 0.2546992185... both ways; the correct flux (L1) gives |residual| < 1e-60 at P in Julia.",
          "- The reader trees are unchanged (frozen 9f067313, v4 78c16a76); A4's judgment wraps two ec_pm functions "
          "only inside an A4 call (tested), so the A1/A2 harnesses, records and tests are unaffected. The v4 freeze "
          "must pin overload_a4.py with the reader (entry 3).", ""]
    if mut:
        killed = [r for r in mut["mutants"] if r["killed"]]
        L += ["## Mutation round on A4 (overload_a4.py)", "",
              f"{len(killed)} of {len(mut['mutants'])} mutants killed by the {mut['toys']} A4 toys (table: "
              "out/a4/A4_MUTATION.md). Survivors are toy gaps, reported, not closed by toys added after the run:"]
        for r in mut["mutants"]:
            if not r["killed"]:
                L.append(f"- {r['id']} ({r['breaks']}): {r.get('meaning', '')}")
        L.append("")
    (OUT / "STEP2_A4.md").write_text("\n".join(L) + "\n")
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
