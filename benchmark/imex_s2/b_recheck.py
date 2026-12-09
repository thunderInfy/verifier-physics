"""Independent re-check of the reading (b) verdicts of IMEX stage 2 run 1, by physverify/identify_recheck.py.
Writes benchmark/imex_s2/out/B_RECHECK_run1.json and .md; reads out/run_1.json and out/INPUTS.json, changes neither.

    uv run python benchmark/imex_s2/b_recheck.py

Every key of run_1.json with a (b) record is listed: a VERIFIED / REFUTED one is re-checked from its input (the key's
literal-variable block in INPUTS.json) and its certificate (the (b) record's "raw"); an UNKNOWN one is listed as
NOT RECHECKED (it asserts nothing conditional). What a RECHECKED discharges: the conditional check only ("IF each
literal equals the claimed algebraic number, THEN the pair has / lacks order p"), not the identification.

The stage 1 known answer of B_PRERUN.json (g3 at 16 digits, identified as a cubic) has no pair verdict, so there is no
(b) verdict to re-check; its identification is put through the re-check's per-literal step (box, irreducibility by
the rational-root test, one root in the box and in the claimed interval, root index) and reported apart. A pair
verdict over that cubic field would be NOT RECHECKED (only Q and quadratic fields are supported).
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))

from physverify import identify_recheck as R  # noqa: E402

RUN = HERE / "out" / "run_1.json"
INPUTS = HERE / "out" / "INPUTS.json"
PRERUN = HERE / "out" / "B_PRERUN.json"
OUT_JSON = HERE / "out" / "B_RECHECK_run1.json"
OUT_MD = HERE / "out" / "B_RECHECK_run1.md"
MODULES = ("physverify/identify_recheck.py", "physverify/identify.py")
SCOPE = ("conditional check only: IF each literal equals the claimed algebraic number, THEN the pair has (or "
         "lacks) order p; the identification (the claimed polynomial is the unique admissible one within H_max) "
         "is NOT re-checked")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _git(*args) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def build() -> dict:
    t0 = time.perf_counter()
    run = json.loads(RUN.read_text(encoding="utf-8"))
    inputs = {k["key"]: k for k in json.loads(INPUTS.read_text(encoding="utf-8"))["keys"]}
    keys = []
    for v in run["keys"]:
        if "b" not in v:
            continue
        t = time.perf_counter()
        res = R.recheck(inputs[v["key"]]["literal"], v["b"]["raw"])
        keys.append({"key": v["key"], "scheme": v["scheme"], "p": v["p"], "b_verdict": v["b"]["verdict"], **res,
                     "seconds": round(time.perf_counter() - t, 4)})
    kat = json.loads(PRERUN.read_text(encoding="utf-8"))["kat"]["16"]
    a = {"variable": "g3", **{k: kat[k] for k in ("literal", "coeffs", "root_index", "isolating_interval")}}
    try:
        R.check_literal(kat["literal"], a)
        kat_res = {"status": "literal step passes", "reason": None}
    except Exception as e:  # noqa: BLE001 (record whatever the step says)
        kat_res = {"status": f"literal step: {type(e).__name__}", "reason": str(e)}
    return {
        "what": "independent re-check of the reading (b) verdicts of IMEX stage 2 run 1",
        "scope": SCOPE,
        "run": str(RUN.relative_to(ROOT)), "run_sha256": _sha(RUN),
        "inputs": str(INPUTS.relative_to(ROOT)), "inputs_sha256": _sha(INPUTS),
        "main_sha": _git("rev-parse", "main"), "head_sha": _git("rev-parse", "HEAD"),
        "modules_sha256": {m: _sha(ROOT / m) for m in MODULES},
        "keys": keys,
        "counts": {s: sum(1 for k in keys if k["status"] == s) for s in (R.RECHECKED, R.FAILED, R.NOT_RECHECKED)},
        "stage1_kat": {"source": str(PRERUN.relative_to(ROOT)), "literal": kat["literal"],
                       "polynomial": kat["polynomial"], "root_index": kat["root_index"],
                       "pair_verdict": None, **kat_res},
        "seconds": round(time.perf_counter() - t0, 3),
    }


def render_md(d: dict) -> str:
    L = ["# Reading (b), run 1: independent re-check", "",
         f"Script `benchmark/imex_s2/b_recheck.py`, module `physverify/identify_recheck.py`. Run `{d['run']}` "
         f"(sha256 `{d['run_sha256'][:16]}`), inputs `{d['inputs']}`. main `{d['main_sha'][:12]}`, "
         f"HEAD `{d['head_sha'][:12]}`. Wall time {d['seconds']} s.", "",
         f"Scope: {d['scope']}.", "",
         "| key | scheme | p | (b) verdict | re-check | reason |", "|---|---|---|---|---|---|"]
    for k in d["keys"]:
        L.append(f"| {k['key']} | {k['scheme']} | {k['p']} | {k['b_verdict']} | {k['status']} | {k['reason'] or ''} |")
    L += ["", "Counts: " + ", ".join(f"{s} {n}" for s, n in d["counts"].items()) + ".", ""]
    for k in d["keys"]:
        if k["checked"]:
            L += [f"## {k['key']}", ""] + [f"- {c}" for c in k["checked"]] + [""]
    s = d["stage1_kat"]
    L += ["## Stage 1 known answer (B_PRERUN)", "",
          f"`{s['literal']}` identified as {s['polynomial']}, root index {s['root_index']}: no pair verdict, so no "
          f"(b) verdict to re-check. Per-literal step of the re-check: {s['status']}"
          + (f" ({s['reason']})" if s["reason"] else "") + ". A pair verdict over this cubic field would be NOT "
          "RECHECKED.", "",
          "Module sha256: " + ", ".join(f"`{m}` `{h[:16]}`" for m, h in d["modules_sha256"].items()) + "."]
    return "\n".join(L) + "\n"


def main() -> None:
    d = build()
    OUT_JSON.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    OUT_MD.write_text(render_md(d), encoding="utf-8")
    print(d["counts"], d["stage1_kat"]["status"], f"{d['seconds']} s")


if __name__ == "__main__":
    main()
