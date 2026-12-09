"""Run the ikraw known-answer ladder (benchmark/prereg/20261209T112416Z-prereg-ikraw-ladder.md) through
physverify/rk_box.py: rk_box.order for order claims, rk_box.stable(method, p, kind) for A-/L-claims.

    uv run python benchmark/ikraw/run_ladder.py --run 1            # writes benchmark/ikraw/out/run_1.json
    uv run python benchmark/ikraw/run_ladder.py --run 1 --out DIR  # writes DIR/run_1.json

Then grade it with benchmark/ikraw/grade_ladder.py --run 1.

RULES OF THE RUN (entry (j)). Run 1 is the WHOLE ladder: all 41 claims, in the registered order (negatives, then
mutants with controls, then positives), each claim a separate verdict. There is no option to run a subset. The run
number is required; an existing run file is never overwritten (the runner refuses before it calls the verifier).
Before the first claim the runner checks that everything the ladder calls exists (rk_box.order, rk_box.stable and
the `witness` keyword of both, which rows C2 and C5 use to force route (ii)); if not, it stops without running any
claim, so a missing piece can never produce a partial run.

THE CALLS. order: rk_box.order(method, p) or, where the row forces route (ii) (C2, C5), rk_box.order(method, p,
witness=False). stable: rk_box.stable(method, p, kind), p may be None (N5, N7d), kind "A" | "L"; with
witness=False for the C2 and C5 stability claims. Each call gets a fresh copy of its input. The `witness` keyword
of rk_box.stable (default True) is an interface change made before any run, recorded in item (1) of the
clarification entry benchmark/prereg/20261209T145402Z-prereg-ikraw-ladder-clarify.md; the check below passes on
the real rk_box (tests/test_ikraw_runner.py).

THE RECORD (out/run_<n>.json): the entry, its sha256, the sha256 of physverify/rk_box.py and irk_box.py, start and
finish times per group, and per claim: id, row, call, args (input name, p, kind, witness), the verdict dict as
returned (or, if the call raised, `raised` = {type, message} and verdict None), and wall seconds. The file is
rewritten after each group (each group is on disk before the next runs).
"""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import ladder  # noqa: E402
from physverify import rk_box  # noqa: E402

OUT_DIR = ROOT / "benchmark" / "ikraw" / "out"


def run_path(n: int, out_dir: Path = OUT_DIR) -> Path:
    return Path(out_dir) / f"run_{n}.json"


def _sha(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def preflight() -> list[str]:
    """What the ladder needs from rk_box and is missing (empty: ready)."""
    missing = []
    for name in ("order", "stable"):
        fn = getattr(rk_box, name, None)
        if not callable(fn):
            missing.append(f"rk_box.{name} does not exist")
            continue
        params = inspect.signature(fn).parameters
        if "witness" not in params and not any(p.kind == p.VAR_KEYWORD for p in params.values()):
            missing.append(f"rk_box.{name} has no 'witness' keyword (rows C2, C5 force route (ii) with "
                           "witness=False)")
    if callable(getattr(rk_box, "stable", None)):
        try:
            inspect.signature(rk_box.stable).bind({}, None, "A")
        except TypeError as e:
            missing.append(f"rk_box.stable(method, p, kind) does not bind: {e}")
    return missing


def call(c: dict) -> dict:
    """One claim through the verifier: {"verdict": dict | None, "raised": {type, message} | None, "seconds"}."""
    m = ladder.method(c["input"])
    kw = {} if c["witness"] else {"witness": False}
    t0 = time.monotonic()
    try:
        if c["call"] == "order":
            v, raised = rk_box.order(m, c["p"], **kw), None
        elif c["call"] == "stable":
            v, raised = rk_box.stable(m, c["p"], c["kind"], **kw), None
        else:
            raise ValueError(c["call"])
    except Exception as e:  # a refusal (Unsupported / Refused) or a crash: recorded, graded later
        v, raised = None, {"type": type(e).__name__, "message": str(e)}
    return {"verdict": v, "raised": raised, "seconds": round(time.monotonic() - t0, 3)}


def _write(path: Path, out: dict) -> None:
    path.write_text(json.dumps(out, indent=1, default=str) + "\n", encoding="utf-8")


def run(n: int, out_dir: Path = OUT_DIR) -> Path:
    """Run the whole ladder as run n; returns the run file. Refuses an existing file and a missing interface."""
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise SystemExit(f"run number {n!r}: a positive integer")
    path = run_path(n, out_dir)
    if path.exists():
        raise SystemExit(f"{path} exists: a run file is never overwritten (use the next run number)")
    missing = preflight()
    if missing:
        raise SystemExit("not started (no claim was run): " + "; ".join(missing))
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8") as f:          # claim the file name before any verdict
        f.write("{}\n")
    out = {"entry": ladder.ENTRY, "entry_sha256": _sha(ROOT / ladder.ENTRY), "run": n,
           "rk_box_sha256": _sha(ROOT / "physverify" / "rk_box.py"),
           "irk_box_sha256": _sha(ROOT / "physverify" / "irk_box.py"),
           "claim_count": len(ladder.CLAIMS), "groups": [], "claims": []}
    t0 = time.monotonic()
    for gname, claims in ladder.GROUPS:
        start = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
        for c in claims:
            r = call(c)
            out["claims"].append({"id": c["id"], "row": c["row"], "call": c["call"],
                                  "args": {"input": c["input"], "p": c["p"], "kind": c["kind"],
                                           "witness": c["witness"]}, **r})
            print(f"{c['id']:16} {(r['verdict'] or {}).get('verdict') or 'raised ' + r['raised']['type']:10} "
                  f"{r['seconds']} s", flush=True)
        end = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
        out["groups"].append({"group": gname, "started": start, "finished": end})
        _write(path, out)
    out["run_seconds"] = round(time.monotonic() - t0, 1)
    _write(path, out)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=int, required=True, help="the run number (the file is out/run_<n>.json)")
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    a = ap.parse_args(argv)
    print(run(a.run, a.out))


if __name__ == "__main__":
    main()
