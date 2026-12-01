"""Usage:
    uv run python benchmark/differential/full.py --run              # every case of gen.cases(), resumable
    uv run python benchmark/differential/full.py --retry            # the timeouts once more at 300 s, 60 min budget
    uv run python benchmark/differential/full.py --render           # results_full.json, RESULTS_FULL.md

The full run of the differential test (PREREG_FULL.md fixes it). Per case: the checker's verdict on main (this
tree's physverify/, which this branch does not change), the denominator questions and the sentence asked of z3
and cvc5 by `run.run_case`, the comparison of PREREG.md with the rows PREREG_FULL.md adds, and the prediction of
gen.py beside it. One query at a time, each in its own process with its limits.

Working files (resumable: a case already in the file is skipped): `full_rows.jsonl`, `full_retry.jsonl`. The
spec of a case is not stored (gen.py rebuilds it from the seed); the row keeps the scheme's text and the claim as
text, so no committed JSON holds a claims block (tests of the repository scan them)."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import encode as E  # noqa: E402
import gen as G  # noqa: E402
import run as R  # noqa: E402

ROWS, RETRY, OUT, REPORT, POWER = (HERE / n for n in ("full_rows.jsonl", "full_retry.jsonl", "results_full.json",
                                                      "RESULTS_FULL.md", "power.json"))
RETRY_SECONDS, RETRY_BUDGET = 300, 3600
START = "dda51a7"                 # the commit of main this branch starts from; physverify/ is its tree
MODEL = "Opus 5.5 (this run); the feasibility run (RESULTS.md) was made by a Fable 5.2 session"


def _done(path: Path) -> dict:
    out = {}
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                out[r["id"]] = r
    return out


def describe(case: dict) -> dict:
    sch = case["spec"]["scheme"]
    claims = case["spec"].get("claims", {})
    return {"pde_flux": case["spec"]["pde"]["flux"], "params": case["spec"].get("params", {}),
            "scheme": ("numerical_flux: " if "numerical_flux" in sch else "update: ") + next(iter(sch.values())),
            "claim": "; ".join(f"{k} {json.dumps(v)}" for k, v in claims.items()) or "none"}


def prediction(case: dict, outcome: str) -> str:
    if case["expected"] is None:
        return "not predicted"
    if outcome not in ("holds", "fails"):
        return "not decided"
    return "as predicted" if outcome == case["expected"] else "CONTRADICTED"


def float_check(case: dict, witness: dict) -> str:
    """PREREG_FULL.md section 5: for a disagreement, the update as the checker builds it, evaluated in floats by
    the checker's own evaluator at the witness's states, in a child process (physverify is imported only there)."""
    p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--float-child"], input=json.dumps(
        {"spec": case["spec"], "witness": witness}), capture_output=True, text=True, timeout=120)
    return p.stdout.strip().splitlines()[-1] if p.returncode == 0 and p.stdout.strip() else f"failed: {p.stderr[-300:]}"


def _float_child() -> None:
    from physverify.schemes import checks, convergence
    got = json.load(sys.stdin)
    spec, w = got["spec"], {k: float(Fraction(v)) for k, v in got["witness"].items()}
    try:
        H = checks.update(spec)                          # params substituted; names um2..up2, lam
        print(f"the checker's update (physverify.schemes.checks.update) at the witness, in floats by "
              f"physverify.schemes.convergence.ev: {float(convergence.ev(H, w))!r}")
    except Exception as ex:  # noqa: BLE001
        print(f"no float evaluation: {type(ex).__name__}: {ex}"[:300])


def one(case: dict, log) -> dict:
    t0 = time.time()
    verdict = R.checker(R.ROOT, case)
    t1 = time.time()
    r = R.run_case({**case, "checker": {"pin": "not run", "main": verdict}}, R.SECONDS, log)
    row = {"id": case["id"], "kind": case["kind"], "variant": case["variant"], "purpose": case["purpose"],
           "axes": case["axes"], "perturbed": case["perturbed"], "expected": case["expected"], **describe(case),
           "checker": verdict, "checker_seconds": round(t1 - t0, 2), "relation": r["relation"],
           "well_formed": r["well_formed"], "denominators": r["denominators"], "sentence": r["sentence"],
           "solvers": r["solvers"], "outcome": r["outcome"], "comparison": r["comparison"]["main"],
           "prediction": prediction(case, r["outcome"]), "wall_seconds": round(time.time() - t0, 2)}
    if row["comparison"] in ("DISAGREEMENT", "solvers differ"):
        w = next((x["witness"] for x in r["solvers"].values() if x["witness"]), None)
        row["disagreement"] = {"witness": w, "exact": next((x["witness_check"] for x in r["solvers"].values()
                                                             if x["witness_check"]), None),
                               "float": float_check(case, w) if w else "no witness (the solvers say holds)"}
    return row


def run_all() -> None:
    done, cases = _done(ROWS), G.cases()
    print(f"{len(done)} of {len(cases)} cases already in {ROWS.name}", flush=True)
    for c in cases:
        if c["id"] in done:
            continue
        row = one(c, lambda s: print(s, flush=True))
        with ROWS.open("a") as f:
            f.write(json.dumps(row) + "\n")
        print(f"{row['id']:52s} checker {row['checker']:10s} outcome {row['outcome']:16s} {row['comparison']:28s} "
              f"{row['prediction']:14s} {row['wall_seconds']:7.1f} s", flush=True)


def retry() -> None:
    """Every case with a timeout, in case order: the solver(s) that timed out asked once more at 300 s, until
    the wall budget is spent; the cases left are listed as not retried."""
    rows, done, by_id = _done(ROWS), _done(RETRY), {c["id"]: c for c in G.cases()}
    t0 = time.time() - sum(r.get("wall_seconds", 0) for r in done.values())
    for i, r in rows.items():
        slow = [n for n in R.SOLVERS if r["solvers"][n]["outcome"] == "timeout"]
        if not slow or i in done:
            continue
        if time.time() - t0 > RETRY_BUDGET:
            out = {"id": i, "retried": False, "why": f"the {RETRY_BUDGET} s budget was spent"}
        else:
            s, case, t1 = E.encode(by_id[i]["spec"], r["kind"], **r["variant"]), by_id[i], time.time()
            text = E.smt(s)
            got = {n: R.judge(s, R.ask(n, text, RETRY_SECONDS)) for n in slow}
            out = {"id": i, "retried": True, "solvers": got, "wall_seconds": round(time.time() - t1, 2)}
            for n in slow:
                print(f"{i:52s} {n:5s} {got[n]['outcome']:8s} {got[n]['seconds']:7.1f} s", flush=True)
            decided = {x["outcome"] for x in got.values()} & {"holds", "fails"}
            if len(decided) == 1:
                o = decided.pop()
                out["comparison"] = R.compare(r["relation"], r["checker"], o)
                out["prediction"] = prediction(case, o)
        with RETRY.open("a") as f:
            f.write(json.dumps(out) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--retry", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--float-child", action="store_true")
    a = ap.parse_args()
    if a.float_child:
        return _float_child()
    if a.run:
        return run_all()
    if a.retry:
        return retry()
    if a.render:
        import report
        return report.write()


if __name__ == "__main__":
    main()
