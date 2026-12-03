"""Run the limiter / stencil cross-check: our doors (physverify/phi_box.py, physverify/stencil_box.py) and the
clean-room second methods (secondmethod/secondmethod_limiter.py, secondmethod_stencil.py, each as a subprocess) on
every item of items.jsonl. DEVELOPMENT, NOT A RESULT.

    uv run python benchmark/crosscheck_ls/run.py [--jobs 2] [--only ID_PREFIX ...]    # results.jsonl, run_meta.json
    uv run python benchmark/crosscheck_ls/run.py --redo-type S    # drop the stencil rows, run them again
    uv run python benchmark/crosscheck_ls/report.py                                  # RESULTS.md, numbers.json

Resumable: items already in results.jsonl are skipped. `--redo-type S` (or L) first removes that type's rows from
results.jsonl (the other rows are kept byte for byte), so after a change to one door only its items run again; keep
a copy of the old results.jsonl for `report.py --diff-from`. Nothing in either checker is changed here. A disagreement
(one checker VERIFIED, the other REFUTED) is written to DISAGREE.jsonl with both certificates; the run goes on so the
whole table is measured (no checker is fixed in this worker; RESULTS.md lists every disagreement first).

TYPED RUN (the main one). typed_entry(text, S = 6) is applied ONCE, here, to every constant of the item: an exact
reading is handed on as "p/q" (or "n"), a box as the written decimal itself. For a decimal with d places both
checkers read [v - 5*10^-(d+1), v + 5*10^-(d+1)], which is typed_entry's box: asserted for every box constant
against our door's reader (typed_entry) and the second method's own parser (loaded read-only from its file; its
verdicts always come from the CLI). So both checkers get the same typed object. This step is common mode: a bug in
typed_entry would reach both.

RAW RUN (the typed_entry probe). The second method gets the RAW text (it reads EVERY decimal as its half-ulp box,
also a short one); our door gets the typed object as in the typed run (not re-run). Only items whose raw second-method
input differs from the typed one are run again; for the others the input is byte-identical and the typed verdict is
the raw verdict (marked "same input").

ADAPTERS (`to_ours`, `to_second`). Limiters: the item's tree is the second method's JSON syntax already; our door
gets the same tree as text in its syntax (physverify/expr.py): + - * / with full parentheses, abs(x), min(x, y),
max(x, y) (an n-ary min/max nested to the right; the same function), a constant as "(p/q)" or its written decimal.
Stencils: both take {"weights", "nu_range", "property"}; only the constants change (typed text).

TIME. Per item per checker TIME_LIMIT = 120 s: the second method as a subprocess timeout; our door with its own
`seconds=` limit and a hard SIGALRM at the same 120 s (a hard stop is TIMEOUT). Timeouts are recorded, never retried.

RE-CHECK. Every VERIFIED / REFUTED of our doors is passed again through its re-checker (phi_box_recheck.recheck,
stencil_box_recheck.recheck) here, and the result recorded (the doors also do it internally).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import signal
import subprocess
import sys
import tempfile
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))

from physverify import phi_box, phi_box_recheck, stencil_box, stencil_box_recheck   # noqa: E402
from physverify.typed_entry import typed_entry                                       # noqa: E402

S = 6
TIME_LIMIT = 120
SECOND = {"L": ROOT / "secondmethod" / "secondmethod_limiter.py",
          "S": ROOT / "secondmethod" / "secondmethod_stencil.py"}
DECIDED = ("VERIFIED", "REFUTED")
CUT = 400


def _load_readonly(path, name):
    """The second method's own number parser, loaded read-only (used ONLY to assert that a box we hand on is the
    box it reads; its verdicts always come from the CLI subprocess)."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


SM_L = _load_readonly(SECOND["L"], "secondmethod_limiter_readonly")
SM_S = _load_readonly(SECOND["S"], "secondmethod_stencil_readonly")


# ---------------------------------------------------------------- typing one constant

def frac_text(x: Fraction) -> str:
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def type_const(txt: str, who: str) -> tuple[str, bool]:
    """(typed text, is a box). The box is asserted equal to the second method's reading of the same text."""
    t = typed_entry(txt, S)
    if t[0] == "exact":
        return frac_text(t[1]), False
    lo, hi = t[1], t[2]
    if who == "L":
        node = SM_L.parse_const(txt, [])
        assert node[0] == "dec" and (node[1] - node[2], node[1] + node[2]) == (lo, hi), txt
    else:
        n = SM_S.parse_num(txt)
        assert n.printed and (n.lo, n.hi) == (lo, hi), txt
    return txt.strip(), True


def map_tree(t, fn):
    (k, v), = t.items()
    if k == "const":
        return {"const": fn(v)}
    if k == "var":
        return {"var": v}
    if k in ("neg", "abs"):
        return {k: map_tree(v, fn)}
    return {k: [map_tree(x, fn) for x in v]}


def typed_object(item):
    """(typed raw object, number of box constants, number of short decimals made exact)."""
    n_box, n_short = 0, 0

    def fn(txt):
        nonlocal n_box, n_short
        new, box = type_const(txt, item["type"])
        n_box += box
        n_short += ("." in txt) and not box
        return new
    raw = item["raw"]
    if item["type"] == "L":
        return {"phi": map_tree(raw["phi"], fn), "form": raw["form"]}, n_box, n_short
    w = {k: [fn(x) for x in row] for k, row in raw["weights"].items()}
    return {"weights": w, "nu_range": list(raw["nu_range"])}, n_box, n_short


# ---------------------------------------------------------------- adapters

def tree_text(t) -> str:
    """Our door's text of a tree (physverify/expr.py syntax)."""
    (k, v), = t.items()
    if k == "const":
        return f"({v})" if "/" in v or v.startswith("-") else v
    if k == "var":
        return v
    if k == "neg":
        return f"(-{tree_text(v)})"
    if k == "abs":
        return f"abs({tree_text(v)})"
    if k in ("min", "max"):
        parts = [tree_text(x) for x in v]
        out = parts[-1]
        for p in reversed(parts[:-1]):
            out = f"{k}({p}, {out})"
        return out
    op = {"add": "+", "sub": "-", "mul": "*", "div": "/"}[k]
    return f"({tree_text(v[0])} {op} {tree_text(v[1])})"


def to_ours(item, typed):
    if item["type"] == "L":
        return {"phi": tree_text(typed["phi"]), "form": typed["form"], "property": item["property"]}
    return {"weights": typed["weights"], "nu_range": typed["nu_range"], "property": item["property"]}


def to_second(item, obj):
    if item["type"] == "L":
        return {"phi": obj["phi"], "form": obj["form"], "property": item["property"]}
    return {"weights": obj["weights"], "nu_range": obj["nu_range"], "property": item["property"]}


# ---------------------------------------------------------------- the checkers

class _Alarm(Exception):
    pass


def _on_alarm(signum, frame):
    raise _Alarm()


def run_ours(item, inp, keep_cert=False):
    door, rc = (phi_box, phi_box_recheck) if item["type"] == "L" else (stencil_box, stencil_box_recheck)
    t0 = time.monotonic()
    old = signal.signal(signal.SIGALRM, _on_alarm)
    signal.setitimer(signal.ITIMER_REAL, TIME_LIMIT)
    try:
        out = door.check(inp, seconds=TIME_LIMIT)
    except _Alarm:
        return {"verdict": "TIMEOUT", "reason": f"no answer within {TIME_LIMIT} s (hard stop)",
                "seconds": round(time.monotonic() - t0, 3)}
    except Exception as ex:                                  # a crash is a finding, recorded as such
        return {"verdict": "ERROR", "reason": f"{type(ex).__name__}: {ex}"[:CUT],
                "seconds": round(time.monotonic() - t0, 3)}
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)
    dt = time.monotonic() - t0
    rec = {"verdict": out["verdict"], "reason": (out.get("reason") or "")[:CUT], "text": out["text"][:CUT],
           "seconds": round(dt, 3), "witness_search": out.get("witness_search")}
    if out["verdict"] in DECIDED:
        ok, why = rc.recheck(out["certificate"])
        rec["recheck"] = {"ok": ok, "why": why}
    if keep_cert:
        rec["certificate"] = out.get("certificate")
    return rec


def run_second(item, obj):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(obj, fh)
        path = fh.name
    t0 = time.monotonic()
    try:
        p = subprocess.run([sys.executable, "-I", str(SECOND[item["type"]]), path], capture_output=True, text=True,
                           timeout=TIME_LIMIT)
    except subprocess.TimeoutExpired:
        return {"verdict": "TIMEOUT", "reason": f"no answer within {TIME_LIMIT} s (subprocess limit)",
                "seconds": round(time.monotonic() - t0, 3)}, None
    finally:
        Path(path).unlink(missing_ok=True)
    dt = time.monotonic() - t0
    try:
        o = json.loads(p.stdout)
    except json.JSONDecodeError:
        return {"verdict": "ERROR", "reason": (p.stderr or p.stdout)[-CUT:], "seconds": round(dt, 3)}, None
    return {"verdict": o["verdict"], "reason": str(o.get("reason", ""))[:CUT], "seconds": round(dt, 3)}, o


# ---------------------------------------------------------------- one item

def run_item(item):
    typed, n_box, n_short = typed_object(item)
    ours_in = to_ours(item, typed)
    sec_typed_in = to_second(item, typed)
    sec_raw_in = to_second(item, item["raw"])
    ours = run_ours(item, ours_in)
    second, sec_full = run_second(item, sec_typed_in)
    rec = {"id": item["id"], "type": item["type"], "n_box": n_box, "n_short_exact": n_short,
           "ours_input": ours_in.get("phi") if item["type"] == "L" else None,
           "ours": ours, "second": second}
    if sec_raw_in == sec_typed_in:
        rec["second_raw"] = dict(second, same_input=True)
    else:
        sr, sr_full = run_second(item, sec_raw_in)
        rec["second_raw"] = dict(sr, same_input=False)
        if sr["verdict"] != second["verdict"]:
            rec["raw_diff_certificates"] = {"typed": (sec_full or {}).get("certificate"),
                                            "raw": (sr_full or {}).get("certificate")}
    o, s = ours["verdict"], second["verdict"]
    if o in DECIDED and s in DECIDED and o != s:
        rec["disagree"] = True
        rec["certificates"] = {"ours": run_ours(item, ours_in, keep_cert=True).get("certificate"),
                               "second": (sec_full or {}).get("certificate")}
    return rec


def load_items():
    return [json.loads(line) for line in (HERE / "items.jsonl").read_text().splitlines()]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--redo-type", choices=("L", "S"))
    a = ap.parse_args(argv)
    out = HERE / "results.jsonl"
    if a.redo_type and out.exists():
        keep = [line for line in out.read_text().splitlines() if line.strip()
                and json.loads(line)["type"] != a.redo_type]
        out.write_text("".join(line + "\n" for line in keep))
    done = set()
    if out.exists():
        done = {json.loads(line)["id"] for line in out.read_text().splitlines() if line.strip()}
    items = [it for it in load_items() if it["id"] not in done
             and (not a.only or any(it["id"].startswith(p) for p in a.only))]
    print(f"{len(items)} items to run ({len(done)} done)", flush=True)
    t0 = time.monotonic()
    import multiprocessing as mp
    with mp.Pool(a.jobs) as pool, open(out, "a") as fh, open(HERE / "DISAGREE.jsonl", "a") as dfh:
        for n, rec in enumerate(pool.imap(run_item, items), 1):
            if rec.get("disagree"):
                dfh.write(json.dumps(rec, sort_keys=True) + "\n")
                dfh.flush()
                print(f"DISAGREE at {rec['id']}: ours {rec['ours']['verdict']}, second {rec['second']['verdict']}",
                      flush=True)
                rec = {k: v for k, v in rec.items() if k != "certificates"}
            fh.write(json.dumps(rec, sort_keys=True) + "\n")
            fh.flush()
            if n % 50 == 0:
                print(f"  {n}/{len(items)} ({time.monotonic() - t0:.0f} s)", flush=True)
    meta_path = HERE / "run_meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {"sessions": []}
    meta["sessions"].append({"items_run": len(items), "wall_seconds": round(time.monotonic() - t0, 1),
                             "jobs": a.jobs, "only": a.only, "redo_type": a.redo_type})
    meta.update(python=platform.python_version(), machine=f"{platform.system()} {platform.machine()}",
                cpus=os.cpu_count(), time_limit_seconds=TIME_LIMIT, S=S)
    meta_path.write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n")
    print("done", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
