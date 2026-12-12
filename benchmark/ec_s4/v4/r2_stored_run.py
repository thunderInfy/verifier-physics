"""Round 2, stored: the stacks on the stored files (r2_stored.py writes them). Each case is read from disk and its
sha256 checked against MANIFEST.json before any reader sees it. The call is r2_run.run_reader's,
check_key(files, path, system, name=...), with no package tripwire, as every earlier round-2 run made it:

  a6     = v4 + A6: dispatch_unique.check_key (step2_a7.r2)
  a4     = v4 + A4: overload_a4.check_key (step2_a4.r2)
  frozen = the frozen reader benchmark/ec_s4/a3prime/reader (a3prime/rerun_mutation.py)

Each stack runs in its own process (the frozen and v4 readers share module names).

    uv run python benchmark/ec_s4/v4/r2_stored_run.py run --dir D --stack a6|a4|frozen --out W/<stack>.jsonl

Resumable: ids already in --out are skipped. No reader rule is changed here. The case files are not in git; run
refuses until D is materialised (r2_stored_materialise.py --dir D). The report phase reads only MANIFEST.json.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
sys.path.insert(0, str(HERE))
import r2_stored as RS  # noqa: E402
import r2_stored_materialise as RM  # noqa: E402

STACKS = ("a6", "a4", "frozen")


def _stack(stack):
    if stack == "frozen":
        sys.path.insert(0, str(EC / "a3prime"))
        import draft_env  # noqa: PLC0415,F401  (the a3prime reader under the reader's module names)
        import ec_check  # noqa: PLC0415
        assert Path(ec_check.__file__).resolve().parent == EC / "a3prime" / "reader", ec_check.__file__
        return ec_check.check_key, (lambda: True), ec_check.__file__
    import v4_env  # noqa: PLC0415
    if stack == "a6":
        import dispatch_unique as A  # noqa: PLC0415
        assert Path(A.A3.A2.__file__).resolve().parent == HERE
        return A.check_key, v4_env.check, f"{A.__file__} -> {A.A3.__file__} -> {A.A3.A2.__file__}"
    import overload_a4 as A  # noqa: PLC0415
    assert Path(A.A2.__file__).resolve().parent == HERE
    return A.check_key, v4_env.check, f"{A.__file__} -> {A.A2.__file__} -> {A.C.__file__}"


def run(d: Path, stack: str, out: Path):
    RM.require(d)   # the case files are not in git: refuse, naming the command, until they are written
    check_key, env_check, via = _stack(stack)
    done = set()
    if out.exists():
        done = {(r["set"], r["id"]) for r in map(json.loads, out.read_text().splitlines())}
    m = RS.manifest(d)
    t0 = time.monotonic()
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("a") as fh:
        for i, row in enumerate(m["cases"]):
            if (row["set"], row["id"]) in done:
                continue
            files = RS.load(d, row)
            t = time.monotonic()
            try:
                r = check_key(files, row["path"], row["system"], name=row["name"])
                rec = {"verdict": r["verdict"], "reason": r["reason"], "tags": r["tags"],
                       "recheck_ok": (r.get("recheck") or {}).get("ok")}
                if stack == "a4":
                    rec["label"] = [h.get("hypothesis") for h in ((r.get("a4") or {}).get("label") or [])]
            except Exception as e:  # noqa: BLE001  (a crash is a result to count)
                rec = {"verdict": "CRASH", "reason": f"{type(e).__name__}: {e}", "tags": [],
                       "trace": traceback.format_exc()[-2000:]}
            rec = {"set": row["set"], "id": row["id"], "stack": stack, "truth": row["truth"],
                   "sha256": row["files"][row["path"]]["sha256"]} | rec | {"seconds": round(time.monotonic() - t, 3)}
            fh.write(json.dumps(rec, default=str) + "\n")
            fh.flush()
            if i % 250 == 0:
                print(f"[{time.strftime('%H:%M:%S')}] {stack} {i}/{len(m['cases'])}", flush=True)
    assert env_check()
    print(f"read through: {via}; {time.monotonic() - t0:.0f}s", flush=True)


# ================================================================================================ counts

YES = ("VERIFIED", "VERIFIED-UNDER")
NOT_EC = ("not EC", "error")
OLD_CASES = {s: EC / "a3prime" / "rerun" / "mutation" / f"cases_{b}.jsonl" for s, b in RS.SETS.items()}
OLD_A4 = HERE / "out" / "a4" / "sv" / "r2.json"
OLD_A6 = HERE / "out" / "a7" / "step2_r2.json"
OLD_YES = HERE / "out" / "j0" / "yes_verdicts.json"
PHYSICAL = ("hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common "
            "case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error "
            "bound would be its own amendment)")      # run_toys_a4.PHYSICAL, A4's reporting rule
CAVEAT = ("A new run on regenerated cases; we cannot show the bytes equal those of the original in-memory run, so "
          "this does not re-label it.")


def rows_of(work: Path, stack: str):
    return [json.loads(x) for x in (work / f"{stack}.jsonl").read_text().splitlines()]


def counts(rows):
    """Per set: verdict counts, yes, false yes (yes on 'not EC' / 'error'), false REFUTED (REFUTED on EC); undecided
    cases are excluded from yes / false counts and counted on their own."""
    out = {}
    for s in RS.SETS:
        rs = [r for r in rows if r["set"] == s]
        dec = [r for r in rs if r["truth"] != "undecided"]
        v = collections.Counter(r["verdict"] for r in rs)
        out[s] = {"cases": len(rs), "VERIFIED": v["VERIFIED"], "VERIFIED-UNDER": v["VERIFIED-UNDER"],
                  "REFUTED": v["REFUTED"], "UNKNOWN": v["UNKNOWN"], "CRASH": v["CRASH"],
                  "yes": sum(r["verdict"] in YES for r in rs),
                  "false_yes": sum(r["verdict"] in YES and r["truth"] in NOT_EC for r in dec),
                  "false_refuted": sum(r["verdict"] == "REFUTED" and r["truth"] == "EC" for r in dec),
                  "undecided": len(rs) - len(dec),
                  "undecided_yes": sum(r["verdict"] in YES for r in rs if r["truth"] == "undecided"),
                  "truth_x_verdict": dict(sorted(collections.Counter(f"{r['truth']} / {r['verdict']}"
                                                                     for r in rs).items()))}
    return out


def compare_old(rows_by_stack):
    """The old run's counts next to the new ones, as a comparison (not an equality). Per-case rows of the old run:
    cases_<B>.jsonl (frozen reader, tree 9f067313; the A7 STEP 2 found the a6 stack's verdict and reason unchanged
    against it on every case); for a4 only its yes ids (yes_verdicts.json) and aggregate counts (out/a4/sv/r2.json)."""
    old_rows = {s: {r["id"]: r for r in map(json.loads, p.read_text().splitlines())} for s, p in OLD_CASES.items()}
    old_a4 = json.loads(OLD_A4.read_text())
    old_a6 = json.loads(OLD_A6.read_text())
    old_yes = collections.defaultdict(dict)
    for r in json.loads(OLD_YES.read_text())["yes"]:
        if r["set"] in RS.SETS and r["stack"] == "a4":
            old_yes[r["set"]][r["id"]] = next(iter(r["verdicts"].values()))
    res = {}
    for stack, rows in rows_by_stack.items():
        for s in RS.SETS:
            new = {r["id"]: r for r in rows if r["set"] == s}
            b = RS.SETS[s]
            x = {"set": s, "stack": stack, "new_cases": len(new),
                 "new_yes": sum(r["verdict"] in YES for r in new.values())}
            if stack in ("a6", "frozen"):
                old = old_rows[s]
                x |= {"old_record": str(OLD_CASES[s].relative_to(RS.REPO)) + (
                          " (A7 STEP 2: a6 unchanged against it; out/a7/step2_r2.json)" if stack == "a6" else ""),
                      "old_cases": len(old), "old_yes": sum(o["verdict"] in YES for o in old.values()),
                      "ids_compared": len(set(old) & set(new)),
                      "same_verdict": sum(old[i]["verdict"] == new[i]["verdict"] for i in set(old) & set(new)),
                      "same_verdict_and_reason": sum((old[i]["verdict"], old[i]["reason"]) ==
                                                     (new[i]["verdict"], new[i]["reason"])
                                                     for i in set(old) & set(new))}
                if stack == "a6":
                    x["old_outcomes_a7_step2"] = old_a6[b]["outcomes"]
                x["verdict_changes"] = [{"id": i, "truth": new[i]["truth"], "old": old[i]["verdict"],
                                         "new": new[i]["verdict"], "old_reason": old[i]["reason"],
                                         "new_reason": new[i]["reason"]}
                                        for i in sorted(set(old) & set(new)) if old[i]["verdict"] != new[i]["verdict"]]
            else:
                oy = old_yes[s]
                ny = {i for i, r in new.items() if r["verdict"] in YES}
                tv = old_a4[b]["truth_x_verdict"]
                x |= {"old_record": "benchmark/ec_s4/v4/out/a4/sv/r2.json (counts) and out/j0/yes_verdicts.json "
                                    "(a4 yes ids); no per-case non-yes verdicts on record",
                      "old_cases": old_a4[b]["cases"], "old_yes": len(oy),
                      "old_truth_x_verdict": tv,
                      "ids_compared": len(new),
                      "same_yes_or_not": sum((i in oy) == (i in ny) for i in new),
                      "same_verdict_on_old_yes": sum(new[i]["verdict"] == v for i, v in oy.items() if i in new),
                      "yes_only_old": sorted(set(oy) - ny), "yes_only_new": sorted(ny - set(oy))}
            res[f"{s}/{stack}"] = x
    return res


def report(work: Path, d: Path, j0=None):
    m = RS.manifest(d)
    rows_by_stack = {st: rows_of(work, st) for st in STACKS if (work / f"{st}.jsonl").exists()}
    for st, rows in rows_by_stack.items():
        assert len(rows) == len(m["cases"]) == len({(r["set"], r["id"]) for r in rows}), st
        sha = {(r["set"], r["id"]): r["files"][r["path"]]["sha256"] for r in m["cases"]}
        assert all(sha[(r["set"], r["id"])] == r["sha256"] for r in rows), st
    C = {st: counts(rows) for st, rows in rows_by_stack.items()}
    cmp_ = compare_old(rows_by_stack)
    res = {"what": "round 2, stored (prereg entry benchmark/prereg/20261212T095148Z-ec-s4-v4-round-2-stored.md)",
           "caveat": CAVEAT, "cases_dir": str(d.relative_to(RS.REPO)) if d.is_absolute() else str(d),
           "manifest_sha256": RS.sha256((d / "MANIFEST.json").read_bytes()),
           "generator": m["generator"], "counts": C, "comparison_with_old_run": cmp_}
    if j0 is not None:
        res["j0"] = j0
    L = ["# EC s4 reader v4: round 2, stored", "",
         f"{CAVEAT} Prereg entry `benchmark/prereg/20261212T095148Z-ec-s4-v4-round-2-stored.md`.", "",
         f"Cases: `{res['cases_dir']}/` (7004 cases, `MANIFEST.json` sha256 `{res['manifest_sha256']}`), written by "
         "`r2_stored.py generate` from review_r2 unchanged with the round-2 seeds (GEN_SEED 20261211 for A and B, "
         "GEN_SEED_C 20261213 for C, truth SEED 7243). Three generations (PYTHONHASHSEED 0, 987654, and the committed "
         "one) are byte-identical; every case's id, group, seed flux, operators, description and truth label equal "
         "the old run's per-case records. Each stack read every case from disk after checking its sha256 against the "
         "manifest: `check_key(files, \"case.jl\", system, name=\"flux_case\")`, no package tripwire, as round 2 "
         "called it. Stacks: a6 = v4 + A6 (dispatch_unique), a4 = v4 + A4 (overload_a4), frozen = the frozen reader "
         "(a3prime/reader, tree 9f067313).", "",
         f"VERIFIED-UNDER (a4 stack) is reported with A4's rule: the {PHYSICAL}.", "",
         "## Verdicts per set and stack", "",
         "False yes = a VERIFIED or VERIFIED-UNDER whose truth label (r2_truth, as round 2 defined it) is 'not EC' or "
         "'error'; false REFUTED = REFUTED on an EC case; undecided cases are excluded from both and listed apart.", "",
         "| set | stack | cases | VERIFIED | VERIFIED-UNDER | REFUTED | UNKNOWN | crash | yes | false yes | "
         "false REFUTED | undecided (yes among them) |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in RS.SETS:
        for st in rows_by_stack:
            c = C[st][s]
            L.append(f"| {s} | {st} | {c['cases']} | {c['VERIFIED']} | {c['VERIFIED-UNDER']} | {c['REFUTED']} | "
                     f"{c['UNKNOWN']} | {c['CRASH']} | {c['yes']} | {c['false_yes']} | {c['false_refuted']} | "
                     f"{c['undecided']} ({c['undecided_yes']}) |")
    L += ["", "Truth label x verdict:", "", "| set | stack | truth / verdict: cases |", "|---|---|---|"]
    for s in RS.SETS:
        for st in rows_by_stack:
            L.append(f"| {s} | {st} | " + ", ".join(f"{k}: {v}" for k, v in C[st][s]["truth_x_verdict"].items())
                     + " |")
    if j0 is not None:
        L += ["", "## J0 on every yes", ""] + j0_md(j0)
    L += ["", "## Comparison with the old in-memory run (a comparison, not an equality)", "",
          "Case ids are stable (same id, labels and descriptions as the old records). The old run's per-case rows "
          "exist for the frozen reader (`a3prime/rerun/mutation/cases_<B>.jsonl`, tree 9f067313) and, through the A7 "
          "STEP 2 which found every a6 verdict and reason unchanged against those rows, for a6; for a4 only the yes "
          "ids (`out/j0/yes_verdicts.json`) and aggregate counts (`out/a4/sv/r2.json`).", "",
          "| set | stack | old cases | new cases | old yes | new yes | ids compared | same verdict | "
          "same verdict and reason | verdict changes |", "|---|---|---|---|---|---|---|---|---|---|"]
    for s in RS.SETS:
        for st in rows_by_stack:
            x = cmp_[f"{s}/{st}"]
            if st == "a4":
                L.append(f"| {s} | a4 | {x['old_cases']} | {x['new_cases']} | {x['old_yes']} | {x['new_yes']} | "
                         f"{x['ids_compared']} | yes-or-not agrees on {x['same_yes_or_not']}; same verdict on "
                         f"{x['same_verdict_on_old_yes']} of the {x['old_yes']} old yes | n/a (no per-case reasons "
                         f"on record) | yes only old: {len(x['yes_only_old'])}, yes only new: "
                         f"{len(x['yes_only_new'])} |")
            else:
                L.append(f"| {s} | {st} | {x['old_cases']} | {x['new_cases']} | {x['old_yes']} | {x['new_yes']} | "
                         f"{x['ids_compared']} | {x['same_verdict']} | {x['same_verdict_and_reason']} | "
                         f"{len(x['verdict_changes'])} |")
    a4old = [f"{s}: " + ", ".join(f"{k}: {v}" for k, v in cmp_[f'{s}/a4']['old_truth_x_verdict'].items())
             for s in RS.SETS if f"{s}/a4" in cmp_]
    if a4old:
        L += ["", "Old a4 record (out/a4/sv/r2.json), truth / verdict:", ""] + [f"- {x}" for x in a4old]
    ch = [(k, c) for k, x in cmp_.items() for c in x.get("verdict_changes", [])]
    if ch:
        L += ["", "Per-case verdict changes against the old rows:", ""]
        L += [f"- {k} {c['id']} ({c['truth']}): {c['old']} -> {c['new']} ({(c['new_reason'] or '')[:100]})"
              for k, c in ch[:200]]
    return "\n".join(L) + "\n", res


def j0_md(j0):
    return j0.get("md", [])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["run", "report"])
    ap.add_argument("--dir", required=True)
    ap.add_argument("--stack", choices=STACKS)
    ap.add_argument("--out")
    ap.add_argument("--work", help="report: the directory holding <stack>.jsonl")
    ap.add_argument("--md", help="report: write RESULTS.md here")
    a = ap.parse_args(argv)
    if a.phase == "run":
        run(Path(a.dir), a.stack, Path(a.out))
        return
    md, _ = report(Path(a.work), Path(a.dir))
    if a.md:
        Path(a.md).write_text(md)
    print(md)


if __name__ == "__main__":
    main()
