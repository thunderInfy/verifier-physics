"""Agreement of the old and the new phi_box_recheck / stencil_box_recheck on every recorded certificate, plus planted
faults in schemes/univariate.py.

    uv run python benchmark/crosscheck_ls/ls_recheck_agreement.py --collect   # rebuild ls_recheck_certs.jsonl (~30 min)
    uv run python benchmark/crosscheck_ls/ls_recheck_agreement.py             # write ls_recheck_agreement.json and .md
    uv run python benchmark/crosscheck_ls/ls_recheck_agreement.py --check     # exit 1 if they differ from a rerun

The default and --check runs take about 3 minutes (both re-checks on every stored certificate);
tests/test_ls_recheck_agreement.py reruns a fixed part of them (see there).

OLD = physverify/phi_box_recheck.py and physverify/stencil_box_recheck.py as they were on main before they stopped
importing schemes/univariate.py (2026-12-10, commit 041ea37a), kept verbatim next to this file as
*_recheck_main_041ea37a.py and loaded as modules of the physverify package (so their `from .schemes import
univariate` is the live univariate.py). NEW = the two files now (their algebra is recheck_algebra.py).

CERTIFICATES (ls_recheck_certs.jsonl, one per line, written by --collect):
- source "tests": every certificate handed to either re-check while tests/test_phi_box.py, test_stencil_box.py,
  test_stencil_box_tvd.py and test_phi_normalise.py run (capture_recheck_inputs.py): the doors' own certificates
  and the damaged ones the tests build so that a re-check rejects them; duplicates dropped.
- source "crosscheck_ls": every item of items.jsonl whose recorded verdict (results.jsonl, "ours") is VERIFIED or
  REFUTED, its door input rebuilt by run.py's own typed_object / to_ours and the door run again with its internal
  re-check switched off (so the certificate is the door's alone; time limit run.TIME_LIMIT). The door's verdict
  now is stored next to the recorded one.
Both re-checks are then run on each stored certificate. A row agrees when both pass or both fail.

PLANTED FAULTS. univariate.py is patched (1) sturm_sequence and (2) roots_open to be blind to the factor
g = (r - 4/3)^2 - 1/500000 (they work on the polynomial divided by g), on the limiter
max(0, min(2*r, 2 + 1/500000 - (r - 4/3)^2)), L1 (phi > 2 between the roots of g); (3) nonneg_on to answer True
whenever the true answer is False and (4) sturm_sequence blind to h = (nu - 37123/100000)^2 - 1/10^14, on a stencil
whose c_-1 = h is negative only between its roots, properties positive and tvd. For each: the correct verdict, the
door's verdict with the fault and its internal re-check off, then OLD and NEW on that certificate, and the verdict the
door prints with the fault and the NEW re-check inside.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from contextlib import contextmanager
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from physverify import phi_box, phi_box_recheck, stencil_box, stencil_box_recheck  # noqa: E402
from physverify.schemes import univariate as U  # noqa: E402

OLD = {"phi_box": (HERE / "phi_box_recheck_main_041ea37a.py",
                   "dc5c4134dc86917f014eda027afc15f2e99a3527a93d166ddd4704a461e4dfc6"),
       "stencil_box": (HERE / "stencil_box_recheck_main_041ea37a.py",
                       "aaa4b9407eccde4fdc06a3debb5fda897ea95a2b988bf4ea86bee69bad826bb4")}
NEW = {"phi_box": phi_box_recheck, "stencil_box": stencil_box_recheck}
DOOR = {"phi_box": phi_box, "stencil_box": stencil_box}
CERTS = HERE / "ls_recheck_certs.jsonl"
JSON_OUT = HERE / "ls_recheck_agreement.json"
MD_OUT = HERE / "ls_recheck_agreement.md"
TEST_FILES = ("tests/test_phi_box.py", "tests/test_stencil_box.py", "tests/test_stencil_box_tvd.py",
              "tests/test_phi_normalise.py")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def old_modules() -> dict:
    out = {}
    for door, (path, sha) in OLD.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise SystemExit(f"{path.name} is not the recorded copy of the old {door}_recheck.py")
        spec = importlib.util.spec_from_file_location(f"physverify._{door}_recheck_old", path)
        mod = importlib.util.module_from_spec(spec)
        mod.__package__ = "physverify"
        spec.loader.exec_module(mod)
        out[door] = mod
    return out


def _sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _outcome(fn, c) -> str:
    try:
        ok, why = fn(c)
    except Exception as e:      # a crash in a re-check is a failed re-check, recorded as such
        return f"failed (raised {type(e).__name__}: {e})"
    return "passed" if ok else f"failed ({why})"


@contextmanager
def no_internal_recheck(door):
    """The doors call their re-check before printing; make it pass so the certificate is the door's alone."""
    mod = NEW[door]
    saved = mod.recheck
    mod.recheck = lambda c: (True, None)
    try:
        yield
    finally:
        mod.recheck = saved


# ---------------------------------------------------------------- collecting certificates (slow)

def collect_tests() -> list[dict]:
    cap = Path("/tmp") / f"ls_recheck_capture_{os.getpid()}.jsonl"
    env = dict(os.environ, LS_RECHECK_CAPTURE=str(cap),
               PYTHONPATH=str(HERE) + os.pathsep + os.environ.get("PYTHONPATH", ""))
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "capture_recheck_inputs", *TEST_FILES],
                       cwd=ROOT, env=env, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit("the door tests failed:\n" + p.stdout[-2000:])
    rows, seen = [], {}
    for line in cap.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        key = _sha([r["door"], r["certificate"]])
        if key in seen:
            seen[key]["tests"] = sorted(set(seen[key]["tests"]) | {r["test"]})
            continue
        seen[key] = {"source": "tests", "row": key[:12], "door": r["door"], "tests": [r["test"]],
                     "live_result": r["live_result"], "certificate": r["certificate"]}
        rows.append(seen[key])
    cap.unlink()
    return rows


def _crosscheck_one(item):
    run = _load("crosscheck_ls_run", HERE / "run.py") if "crosscheck_ls_run" not in sys.modules else \
        sys.modules["crosscheck_ls_run"]
    typed, _, _ = run.typed_object(item)
    inp = run.to_ours(item, typed)
    door = "phi_box" if item["type"] == "L" else "stencil_box"
    with no_internal_recheck(door):
        v = DOOR[door].check(inp, seconds=run.TIME_LIMIT)
    return {"door": door, "door_verdict": v["verdict"],
            "certificate": json.loads(json.dumps(v["certificate"], default=str)) if v["certificate"] else None}


def collect_crosscheck(jobs: int) -> list[dict]:
    items = {json.loads(x)["id"]: json.loads(x) for x in (HERE / "items.jsonl").read_text().splitlines()}
    rec = [json.loads(x) for x in (HERE / "results.jsonl").read_text().splitlines()]
    todo = [(r["id"], r["ours"]["verdict"]) for r in rec if r["ours"]["verdict"] in ("VERIFIED", "REFUTED")]
    if jobs > 1:
        from multiprocessing import Pool
        with Pool(jobs) as pool:
            outs = pool.map(_crosscheck_one, [items[i] for i, _ in todo], chunksize=4)
    else:
        outs = [_crosscheck_one(items[i]) for i, _ in todo]
    return [{"source": "crosscheck_ls", "row": i, "recorded_verdict": v, **o} for (i, v), o in zip(todo, outs)]


def collect(jobs: int) -> None:
    rows = collect_tests() + collect_crosscheck(jobs)
    CERTS.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows), encoding="utf-8")


# ---------------------------------------------------------------- planted faults (fast)

PHI_ITEM = {"phi": "max(0, min(2*r, 2 + 1/500000 - (r - 4/3)^2))", "form": "phi", "property": "L1"}
PHI_G = [F(16, 9) - F(1, 500000), F(-8, 3), F(1)]                       # (r - 4/3)^2 - 1/500000
_A, _E = F(37123, 100000), F(1, 10 ** 7)
ST_H = [_A * _A - _E * _E, -2 * _A, F(1)]                               # (nu - a)^2 - e^2
ST_WEIGHTS = {"-1": [str(x) for x in ST_H], "0": [str(1 - ST_H[0]), str(-ST_H[1]), str(-ST_H[2])]}
ST_ITEMS = [{"weights": ST_WEIGHTS, "nu_range": ["0", "1"], "property": p} for p in ("positive", "tvd")]


def _blind(g):
    """sturm_sequence / roots_open that work on s / g whenever g divides s: blind to the roots of g."""
    real_ss, real_ro = U.sturm_sequence, U.roots_open

    def drop(s):
        s = U.trim(s)
        if U.deg(s) >= U.deg(g):
            q, r = U.divmod_(s, g)
            if not r:
                return q
        return s

    def ss(s):
        return real_ss(drop(s))

    def ro(seq, a, b):
        s = drop(seq[0])
        if s == U.trim(seq[0]):
            return real_ro(seq, a, b)
        return real_ro(real_ss(s), a, b) if U.deg(s) > 0 else 0
    return ss, ro


def _nonneg_lies():
    real = U.nonneg_on

    def nn(p, lo, hi):
        out = real(p, lo, hi)
        return out if out["nonneg"] else {"nonneg": True, "certificate": {"method": "planted"}}
    return nn


def planted_cases():
    """(door, item, fault name, univariate attribute, replacement)."""
    out = []
    for attr in ("sturm_sequence", "roots_open"):
        ss, ro = _blind(PHI_G)
        out.append(("phi_box", PHI_ITEM, f"univariate.{attr} blind to the roots of (r - 4/3)^2 - 1/500000", attr,
                    ss if attr == "sturm_sequence" else ro))
    for it in ST_ITEMS:
        out.append(("stencil_box", it, "univariate.nonneg_on says True whenever the answer is False", "nonneg_on",
                    _nonneg_lies()))
    ss, _ = _blind(ST_H)
    out.append(("stencil_box", ST_ITEMS[0], "univariate.sturm_sequence blind to the roots of "
                "(nu - 37123/100000)^2 - 1/10^14", "sturm_sequence", ss))
    return out


@contextmanager
def planted(attr, fn):
    saved = getattr(U, attr)
    setattr(U, attr, fn)
    try:
        yield
    finally:
        setattr(U, attr, saved)


def planted_rows(old) -> list[dict]:
    rows = []
    for door, item, name, attr, fn in planted_cases():
        with no_internal_recheck(door):
            truth = DOOR[door].check(item)
        with planted(attr, fn):
            with no_internal_recheck(door):
                v = DOOR[door].check(item)
            c = json.loads(json.dumps(v["certificate"], default=str)) if v["certificate"] else None
            o = _outcome(old[door].recheck, c) if c else None
            n = _outcome(NEW[door].recheck, c) if c else None
            printed = DOOR[door].check(item)["verdict"]
        rows.append({"door": door, "item": item, "fault": name, "correct_verdict": truth["verdict"],
                     "faulty_door_verdict": v["verdict"], "old_recheck": o, "new_recheck": n,
                     "old_verdict": v["verdict"] if o == "passed" else "UNKNOWN",
                     "new_verdict": v["verdict"] if n == "passed" else "UNKNOWN",
                     "printed_with_new_recheck": printed,
                     "old_caught": o != "passed", "new_caught": n != "passed"})
    return rows


# ---------------------------------------------------------------- the table

def certs() -> list[dict]:
    return [json.loads(x) for x in CERTS.read_text(encoding="utf-8").splitlines()]


def row_of(r: dict, old: dict) -> dict:
    """The table row of one stored certificate: both re-checks run on it."""
    c = r["certificate"]
    o = _outcome(old[r["door"]].recheck, c) if c else None
    n = _outcome(NEW[r["door"]].recheck, c) if c else None
    row = {"source": r["source"], "row": r["row"], "door": r["door"], "certificate_sha256": _sha(c),
           "old_recheck": o, "new_recheck": n, "agree": (o == "passed") == (n == "passed") if c else None}
    if r["source"] == "tests":
        row["tests"] = r["tests"]
    else:
        row["recorded_verdict"] = r["recorded_verdict"]
        row["door_verdict"] = r["door_verdict"]
    return row


def build() -> dict:
    old = old_modules()
    return summarise([row_of(r, old) for r in certs()], planted_rows(old))


def summarise(rows: list[dict], planted_: list[dict]) -> dict:
    per = {}
    for r in rows:
        k = f"{r['source']} / {r['door']}"
        p = per.setdefault(k, {"certificates": 0, "both_pass": 0, "both_fail": 0, "differ": 0})
        if r["agree"] is None:
            continue
        p["certificates"] += 1
        p["differ" if not r["agree"] else "both_pass" if r["new_recheck"] == "passed" else "both_fail"] += 1
    totals = {k: sum(p[k] for p in per.values()) for k in ("certificates", "both_pass", "both_fail", "differ")}
    totals["same_outcome_text"] = sum(1 for r in rows if r["agree"] is not None and r["old_recheck"] == r["new_recheck"])
    moved = [r["row"] for r in rows if r["source"] == "crosscheck_ls" and r["door_verdict"] != r["recorded_verdict"]]
    return {"old": {d: f"benchmark/crosscheck_ls/{p.name} (sha256 {s})" for d, (p, s) in OLD.items()},
            "new": ["physverify/phi_box_recheck.py", "physverify/stencil_box_recheck.py"],
            "certificates_file_sha256": hashlib.sha256(CERTS.read_bytes()).hexdigest(),
            "per_source": per, "totals": totals, "crosscheck_verdict_moved_since_results_jsonl": moved,
            "planted": planted_, "rows": rows}


def render_md(d: dict) -> str:
    t = d["totals"]
    L = ["# phi_box_recheck / stencil_box_recheck: old (shared schemes/univariate.py) against new (recheck_algebra.py)",
         "",
         f"On {t['certificates']} stored certificates old and new agree on {t['certificates'] - t['differ']} "
         f"(both pass {t['both_pass']}, both fail {t['both_fail']}) and differ on {t['differ']}; the outcome text "
         f"(passed, or the reason of the failure) is the same word for word on {t['same_outcome_text']}.",
         "",
         "Generated by `uv run python benchmark/crosscheck_ls/ls_recheck_agreement.py` (see its docstring for where "
         "the certificates come from); tests/test_ls_recheck_agreement.py checks the JSON against a rerun. "
         f"OLD = {d['old']['phi_box']} and {d['old']['stencil_box']}; NEW = {', '.join(d['new'])}. Certificates: "
         f"benchmark/crosscheck_ls/ls_recheck_certs.jsonl (sha256 {d['certificates_file_sha256']}).", "",
         "## Per source", "", "| source / door | certificates | both pass | both fail | differ |", "|---|---|---|---|---|"]
    L += [f"| {k} | {p['certificates']} | {p['both_pass']} | {p['both_fail']} | {p['differ']} |"
          for k, p in d["per_source"].items()]
    L += ["", "Crosscheck items whose door verdict now differs from results.jsonl: "
          + (", ".join(d["crosscheck_verdict_moved_since_results_jsonl"]) or "none") + ".", "",
          "## Planted faults in schemes/univariate.py", ""]
    for p in d["planted"]:
        it = p["item"].get("phi") or json.dumps(p["item"]["weights"])
        L.append(f"- {p['door']}, {it}, {p['item']['property'] if isinstance(p['item']['property'], str) else ''}; "
                 f"fault: {p['fault']}. Correct verdict {p['correct_verdict']}; door with the fault: "
                 f"{p['faulty_door_verdict']}. Old re-check: {p['old_recheck']} -> {p['old_verdict']} (caught: "
                 f"{'yes' if p['old_caught'] else 'no'}). New re-check: {p['new_recheck']} -> {p['new_verdict']} "
                 f"(caught: {'yes' if p['new_caught'] else 'no'}). Printed with the fault and the new re-check "
                 f"inside: {p['printed_with_new_recheck']}.")
    L += ["", "## Rows that differ", ""]
    diff = [r for r in d["rows"] if r["agree"] is False]
    L += ([f"- {r['source']} {r['row']} ({r['door']}): old {r['old_recheck']}; new {r['new_recheck']}" for r in diff]
          or ["none"])
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--collect", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--jobs", type=int, default=2)
    a = ap.parse_args(argv)
    if a.collect:
        collect(a.jobs)
    d = build()
    js, md = json.dumps(d, indent=1) + "\n", render_md(d)
    if a.check:
        ok = JSON_OUT.read_text(encoding="utf-8") == js and MD_OUT.read_text(encoding="utf-8") == md
        print("agreement files up to date" if ok else "agreement files differ from a rerun")
        return 0 if ok else 1
    JSON_OUT.write_text(js, encoding="utf-8")
    MD_OUT.write_text(md, encoding="utf-8")
    print(json.dumps(d["totals"]), [(p["fault"][:40], p["faulty_door_verdict"], p["old_caught"], p["new_caught"])
                                     for p in d["planted"]])
    return 0


if __name__ == "__main__":
    sys.exit(main())
