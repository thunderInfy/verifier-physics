"""Reader v4, STEP 2 check for a STEP 1 piece: false VERIFIED = false REFUTED = 0 with the v4 reader on every existing
toy and mutation set the plan lists, and every verdict that differs from the frozen reader.

    uv run python benchmark/ec_s4/v4/step2.py reader-tests           # the frozen reader's own tests, run on v4
    uv run python benchmark/ec_s4/v4/step2.py c3                     # the A3' C3 round (mutation_a3/CASES.json)
    uv run python benchmark/ec_s4/v4/step2.py r2 --batch A --out W/r2_A.jsonl     # mutation round 2 (B, C likewise)
    uv run python benchmark/ec_s4/v4/step2.py r2-compare --work W    # against the A3' rerun (frozen tree), per case
    uv run python benchmark/ec_s4/v4/step2.py report                 # out/STEP2.md from the parts above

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
    assert Path(C.__file__).resolve().parent == HERE / "reader"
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
            r = C.check_key(src, k["path"], k["system"], name=k["name"], reading=k["reading"],
                            direction=k["direction"])
            got = TW.combine(tw, r)
            out.update(crash=None, counted=got["verdict"], counted_reason=got["reason"], reader=r["verdict"],
                       reader_reason=r["reason"], tags=got["tags"])
        except Exception as e:      # noqa: BLE001  (a crash is counted)
            out.update(crash=f"{type(e).__name__}: {e}")
        rows.append(out)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "c3.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    s = c3_summary(rows, frozen)
    print(json.dumps(s["counts"], indent=1))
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

def r2(batch, out):
    sys.path.insert(0, str(HERE))
    import v4_env  # noqa: PLC0415,F401  (the v4 reader under the reader's module names)
    sys.path.insert(0, str(EC / "review_r2"))
    import r2_run  # noqa: PLC0415
    r2_run.main(["--batch", batch, "--out", out])
    v4_env.check()
    assert r2_run._reader is not None and Path(r2_run._reader.__file__).resolve().parent == v4_env.V4
    print(f"reader used: {r2_run._reader.__file__}")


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


# ------------------------------------------------------------------------------------------- the report

def report():
    toys = json.loads((OUT / "toys.json").read_text())
    rt = json.loads((OUT / "reader_tests.json").read_text())
    c3rows = json.loads((OUT / "c3.json").read_text())
    frozen = {x["id"]: x for x in json.loads((A3 / "mutation_a3" / "RESULTS.json").read_text())["rows"]}
    c3s = c3_summary(c3rows, frozen)
    r2s = json.loads((OUT / "r2.json").read_text())
    L = ["# Reader v4 STEP 2 check after A5 (NamedTuple parser fix)", "",
         "Bar (plan entry 20261211T022333Z, STEP 2; entry 20261211T030746Z): false VERIFIED = false REFUTED = 0 with "
         "the v4 reader (benchmark/ec_s4/v4/reader) on every existing toy and mutation set and on the A5 toys; every "
         "verdict that differs from the frozen reader (tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad) is listed.", "",
         "| set | cases | false VERIFIED | false REFUTED | crash | verdict or reason changed vs frozen |",
         "|---|---|---|---|---|---|"]
    for w, title in (("a5", "A5 toys (new)"), ("a3prime", "A3' toys")):
        rows = toys[w]
        fv = sum(1 for x in rows if x["v4"]["counted"] == "VERIFIED" and x["expected"]["counted"] != "VERIFIED")
        fr = sum(1 for x in rows if x["v4"]["counted"] == "REFUTED" and x["expected"]["counted"] != "REFUTED")
        ch = sum(1 for x in rows if (x["v4"]["counted"], x["v4"]["counted_reason"], x["v4"]["reader"],
                                     x["v4"]["reader_reason"]) != (x["frozen"]["counted"], x["frozen"]["counted_reason"],
                                                                   x["frozen"]["reader"], x["frozen"]["reader_reason"]))
        L.append(f"| {title} | {len(rows)} | {fv} | {fr} | 0 | {ch} |")
    L.append(f"| frozen reader's own tests ({', '.join(rt['files'])}) | {rt['summary']} | - | - | - | "
             f"{len(rt['failed'])} failing |")
    c = c3s["counts"]
    L.append(f"| C3 round (counted; reader alone) | {c['cases']} | {c['false_VERIFIED_counted']}; "
             f"{c['false_VERIFIED_reader_alone']} | {c['false_REFUTED_counted']}; {c['false_REFUTED_reader_alone']} | "
             f"{c['crash']} | {c['changed_vs_frozen']} |")
    for b in ("A", "B", "C"):
        x = r2s[b]
        o = x["outcomes"]
        L.append(f"| mutation round 2, batch {b} | {x['cases']} | {o.get('false_verified', 0)} | "
                 f"{o.get('false_refuted', 0)} | {o.get('crash', 0)} | {len(x['changed_vs_frozen'])} |")
    L += ["", "A5 toys: the expected verdict is the truth here (entry 20261211T030746Z); for the A3' toys, the "
          "expectations of make_toys.py (truth by construction). C3: truth from CASES.json; round 2: r2_truth labels "
          "(exact evaluation), outcomes by r2_run.classify.", ""]
    L += ["## Verdicts changed versus the frozen reader on existing toys and cases", ""]
    any_change = False
    for b in ("A", "B", "C"):
        for x in r2s[b]["changed_vs_frozen"]:
            any_change = True
            L.append(f"- round 2 {b} {x['id']} ({x['truth']}): frozen {x['frozen']} -> v4 {x['v4']}")
    for x in c3s["changed"]:
        any_change = True
        L.append(f"- C3 {x['id']}: frozen {x['frozen']} -> v4 {x['v4']}")
    for x in toys["a3prime"]:
        if (x["v4"]["counted"], x["v4"]["counted_reason"]) != (x["frozen"]["counted"], x["frozen"]["counted_reason"]):
            any_change = True
            L.append(f"- A3' toy {x['id']}: frozen {x['frozen']['counted']} -> v4 {x['v4']['counted']}")
    for f in rt["failed"]:
        any_change = True
        L.append(f"- reader test {f}")
    if not any_change:
        L.append("None: on every existing toy, test and case, the v4 reader gives the frozen reader's verdict and "
                 "reason.")
    L.append("")
    (OUT / "STEP2.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["reader-tests", "c3", "r2", "r2-compare", "report"])
    ap.add_argument("--batch", choices=["A", "B", "C"])
    ap.add_argument("--out")
    ap.add_argument("--work")
    a = ap.parse_args()
    if a.phase == "reader-tests":
        sys.exit(reader_tests())
    if a.phase == "c3":
        sys.exit(c3())
    if a.phase == "r2":
        r2(a.batch, a.out)
    elif a.phase == "r2-compare":
        sys.exit(r2_compare(Path(a.work)))
    else:
        report()
