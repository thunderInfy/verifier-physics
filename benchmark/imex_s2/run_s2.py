"""Run the IMEX stage 2 readings on out/INPUTS.json and write out/run_<n>.json. Grade it with grade_s2.py --run n.

    uv run python benchmark/imex_s2/run_s2.py --run 1                  # writes benchmark/imex_s2/out/run_1.json
    uv run python benchmark/imex_s2/run_s2.py --run 1 --inputs F --out DIR

GOVERNING TEXT. The stage 2 entry benchmark/prereg/20261209T105719Z-imex-stage2.md (d), addenda (b) and (c), and the
implementation notes benchmark/prereg/*-imex-s2-impl-notes.md. The runner reads INPUTS.json only (never HARVEST.json
or a clone) and runs, per key, what INPUTS lists under "runs":
  exact  physverify.irk_imex.imex_order on the exact pair (field None for R, Q(sqrt k) for S), check_c=False.
  a      reading (a): physverify.imex_box.imex_order_box_lit on the literal-variable input; then physverify.
         imex_box_recheck on its certificate (a recheck failure STOPS the run).
  b      reading (b): physverify.identify.decide_imex_b on the same literal-variable input (conditional).
A key with class X (no table) gets route "refused" and no reader call.

BEFORE ANY VERDICT of a key that runs (a) or (b), the variable list of each parser (name, printed string, order) is
computed from the input alone and compared (impl notes (5)); a mismatch STOPS the run before that key's readers run.
Reading (a)'s `refused: True` is recorded as route "refused". For every (a) UNKNOWN whose reason is rank deficiency
(the certificate's jacobian_rank < m), a FLOAT diagnostic (benchmark/imex_s2/rank_diag.py; no verdict depends on it)
lists a maximal independent set of the conditions at the Newton point and what each other condition depends on.

THE RECORD (out/run_<n>.json): the INPUTS path and sha256, HEAD's commit (main_sha) and whether the tree was clean,
the sha256 of every physverify module the readings use, start / finish times, and per key: the normalised outcome of
each reading (verdict, route, n, m, reason, seconds), the full verdict dicts (every certificate), the recheck result,
the variable lists, the diagnostic, and the key's wall seconds. The file is rewritten after every key, so a crash
leaves a partial file; there is no retry. An existing run file is never overwritten.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from physverify import identify, imex_box, imex_box_recheck, irk_imex  # noqa: E402

import rank_diag  # noqa: E402

INPUTS = HERE / "out" / "INPUTS.json"
OUT_DIR = HERE / "out"
MODULES = ("imex_box.py", "imex_box_recheck.py", "identify.py", "irk_imex.py", "irk.py", "rk_box.py",
           "rk_box_recheck.py", "irk_recheck.py")


class Stop(Exception):
    """A rule of the run stops it (variable-list mismatch, a failed recheck)."""


def _sha(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def _git(*args) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def preflight() -> list[str]:
    missing = []
    for mod, name in ((imex_box, "imex_order_box_lit"), (identify, "decide_imex_b"),
                      (imex_box_recheck, "recheck"), (irk_imex, "imex_order")):
        if not callable(getattr(mod, name, None)):
            missing.append(f"{mod.__name__}.{name} does not exist")
    return missing


# ---------------------------------------------------------------- the two parsers' variable lists

def variables_b(lit: dict) -> list[list[str]]:
    """[name, printed string] in reader (b)'s order: identify's parser over A_E row-major, b_E, A_I, b_I."""
    parser = identify._Parser(lit["literals"])
    trees = {}
    s = len(lit["b_E"])
    for side in "EI":
        A, b = lit[f"A_{side}"], lit[f"b_{side}"]
        for i in range(s):
            for j in range(s):
                w = f"A_{side}[{i + 1}][{j + 1}]"
                trees[w] = parser.parse(A[i][j], w, j >= i)
        for i in range(s):
            w = f"b_{side}[{i + 1}]"
            trees[w] = parser.parse(b[i], w, False)
    used = sorted({n for t in trees.values() for n in identify._names(t)}, key=lambda n: identify._order(n, trees))
    return [[n, parser.inline.get(n, parser.literals.get(n))] for n in used]


def variables_a(lit: dict) -> list[list[str]]:
    """[name, printed string] in reader (a)'s order (its own parser)."""
    return [list(x) for x in imex_box.literal_variables(lit["literals"], lit["A_E"], lit["b_E"], lit["A_I"],
                                                         lit["b_I"])]


# ---------------------------------------------------------------- one key

def _norm_a(v: dict) -> dict:
    route = "refused" if v.get("refused") else v.get("route")
    return {"verdict": v.get("verdict"), "route": route, "n": v.get("n"), "m": v.get("m"),
            "reason": v.get("reason"), "seconds": round(v.get("seconds") or 0, 3)}


def _norm_b(v: dict) -> dict:
    cert = v.get("certificate") or {}
    assumed = cert.get("assumed") or []
    return {"verdict": v.get("verdict"), "route": "refused" if (v.get("reason") or "").startswith("input:") else "b",
            "reason": v.get("reason"), "seconds": v.get("seconds"),
            "assumed_degrees": [len(x["coeffs"]) - 1 for x in assumed],
            "assumed_coeffs": [x["coeffs"] for x in assumed],
            "field": (cert.get("field") or {}).get("polynomial") if cert.get("field") else None}


def rank_deficient(v: dict) -> bool:
    cert = v.get("certificate") or {}
    r, m = cert.get("jacobian_rank"), cert.get("m")
    return v.get("verdict") == "UNKNOWN" and isinstance(r, int) and isinstance(m, int) and r < m


def newton_point(v: dict) -> tuple[dict, str]:
    cert = v.get("certificate") or {}
    pt = cert.get("newton_point")
    if isinstance(pt, dict) and pt:
        return pt, "the certificate's Newton point"
    return {}, "the printed values (the certificate has no Newton point)"


def run_key(k: dict) -> dict:
    t0 = time.monotonic()
    rec = {"key": k["key"], "repo": k["repo"], "scheme": k["scheme"], "class": k["class"], "p": k["p"],
           "runs": k["runs"]}
    if k["class"] == "X":
        rec.update(route="refused", reason="no coefficient table in the source (INPUTS class X)",
                   seconds=round(time.monotonic() - t0, 3))
        return rec
    lit = k.get("literal")
    if "a" in k["runs"] or "b" in k["runs"]:
        va, vb = variables_a(lit), variables_b(lit)
        rec["variables"] = {"a": va, "b": vb, "inputs": [[x["name"], x["text"]] for x in lit["variables"]]}
        if va != vb:
            rec["seconds"] = round(time.monotonic() - t0, 3)
            raise Stop(f"{k['key']}: readers (a) and (b) parse different variable lists: (a) {va}; (b) {vb}", rec)
    if "exact" in k["runs"]:
        ex = k["exact"]
        v = irk_imex.imex_order(ex["A_E"], ex["b_E"], ex["A_I"], ex["b_I"], k["p"], field=ex["field"],
                                check_c=False)
        rec["exact"] = {"verdict": v.get("verdict"), "reason": v.get("reason"), "raw": v}
    if "a" in k["runs"]:
        v = imex_box.imex_order_box_lit(lit["literals"], lit["A_E"], lit["b_E"], lit["A_I"], lit["b_I"], k["p"])
        a = {**_norm_a(v), "raw": v}
        if v.get("certificate"):
            ok, why = imex_box_recheck.recheck(v)
            a["recheck"] = {"ok": ok, "why": why}
            rec["a"] = a
            if not ok:
                rec["seconds"] = round(time.monotonic() - t0, 3)
                raise Stop(f"{k['key']}: reading (a)'s certificate failed imex_box_recheck: {why}", rec)
        else:
            a["recheck"] = None
        rec["a"] = a
        if rank_deficient(v):
            pt, label = newton_point(v)
            rec["rank_diagnostic"] = rank_diag.diagnose(lit["literals"], lit["A_E"], lit["b_E"], lit["A_I"],
                                                        lit["b_I"], k["p"], pt, label)
    if "b" in k["runs"]:
        v = identify.decide_imex_b(lit["literals"], lit["A_E"], lit["b_E"], lit["A_I"], lit["b_I"], k["p"])
        rec["b"] = {**_norm_b(v), "raw": v}
    rec["seconds"] = round(time.monotonic() - t0, 3)
    return rec


# ---------------------------------------------------------------- a run

def _now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _write(path: Path, out: dict) -> None:
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")


def run(n: int, inputs: Path = INPUTS, out_dir: Path = OUT_DIR) -> Path:
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise SystemExit(f"run number {n!r}: a positive integer")
    path = Path(out_dir) / f"run_{n}.json"
    if path.exists():
        raise SystemExit(f"{path} exists: a run file is never overwritten (use the next run number)")
    missing = preflight()
    if missing:
        raise SystemExit("not started (no key was run): " + "; ".join(missing))
    doc = json.loads(Path(inputs).read_text(encoding="utf-8"))
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8") as f:
        f.write("{}\n")
    try:
        rel = str(Path(inputs).resolve().relative_to(ROOT))
    except ValueError:
        rel = str(Path(inputs).resolve())
    out = {"run": n, "inputs": rel, "inputs_sha256": _sha(Path(inputs)),
           "main_sha": _git("rev-parse", "HEAD"), "tree_clean": _git("status", "--porcelain") == "",
           "modules_sha256": {m: _sha(ROOT / "physverify" / m) for m in MODULES},
           "started": _now(), "finished": None, "stopped": None, "keys": []}
    _write(path, out)
    t0 = time.monotonic()
    for k in doc["keys"]:
        try:
            rec = run_key(k)
        except Stop as e:
            why, rec = e.args
            out["keys"].append(rec)
            out["stopped"] = why
            out["finished"] = _now()
            _write(path, out)
            raise SystemExit(f"STOPPED: {why}") from None
        out["keys"].append(rec)
        _write(path, out)
        print(f"{k['key']:36} {k['class']} " + " ".join(
            f"{p}={(rec.get(p) or {}).get('verdict')}" for p in ("exact", "a", "b") if p in k["runs"])
            + f" {rec['seconds']} s", flush=True)
    out["finished"] = _now()
    out["run_seconds"] = round(time.monotonic() - t0, 1)
    _write(path, out)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--run", type=int, required=True)
    ap.add_argument("--inputs", type=Path, default=INPUTS)
    ap.add_argument("--out", type=Path, default=OUT_DIR)
    a = ap.parse_args(argv)
    print(run(a.run, a.inputs, a.out))


if __name__ == "__main__":
    main()
