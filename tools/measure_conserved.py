"""Usage: uv run python tools/measure_conserved.py collect | ingest RESULTS | table

A measured Lean run of the conserved-quantity benchmark (claims/conserved/, 13 claims), as
`python -m physverify.claims claims/conserved/` judges it (physverify/claims.check_claim: the planner's
candidates, each checked by lean_backend.check), with every Lean call answered by a receipt,
claims/conserved/receipts/lean_measured_<commit>.json (papers/scheme-claims/measure_lean.py's `Replay`: one
file per theorem, keyed by the sha of its text).

    collect  judge every claim; write the theorems the receipt does not have as
             lean/build_certs/measure_conserved/jobs/<sha>.lean (the exact file the checker compiles)
    ingest   read a results directory of lean_run_jobs.sh (run on the Lean machine, with its host.json) into
             the receipt, then judge every claim again from it and record per claim the verdict and each
             theorem (kind, status, axioms, Lean seconds); fails if a theorem is still not measured
    table    print the table of docs/derivations.md (between its conserved-lean markers) from the receipt

The receipt ties itself to the code like the scheme-claims stores: `key` holds the git tree ids of KEY_PATHS
(and of each claim file), the Lean toolchain and the Mathlib rev; tests/test_conserved_receipt.py checks it.
"""
from __future__ import annotations

import datetime
import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECEIPTS = ROOT / "claims" / "conserved" / "receipts"
WORK = ROOT / "lean" / "build_certs" / "measure_conserved"
KEY_PATHS = ("lean", "physverify/lean_backend.py", "physverify/claims.py", "physverify/conserved.py",
             "physverify/derivation.py", "physverify/expr.py", "physverify/lean_terms.py", "physverify/theory.py",
             "physverify/units.py", "physverify/tools")
BEGIN, END = "<!-- conserved-lean:begin -->", "<!-- conserved-lean:end -->"


def ml():
    spec = importlib.util.spec_from_file_location("measure_lean", ROOT / "papers" / "scheme-claims" / "measure_lean.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def claim_files() -> list[Path]:
    return sorted((ROOT / "claims" / "conserved").glob("*.json"))


def key(rev: str = "HEAD") -> dict:
    return ml().lean_key(rev, KEY_PATHS + tuple(str(p.relative_to(ROOT)) for p in claim_files()))


def receipt_path(rev: str = "HEAD") -> Path:
    return RECEIPTS / f"lean_measured_{ml()._git('rev-parse', '--short=7', rev)}.json"


def receipts() -> list[Path]:
    return sorted(RECEIPTS.glob("lean_measured_*.json"))


def judge_all(theorems: dict) -> tuple[list, dict]:
    """(one row per claim, pending {sha: (source, call)}) with every Lean call answered from `theorems`."""
    from physverify.claims import check_claim
    from physverify.derivation import VERIFIED
    m = ml()
    rows, pending = [], {}
    for p in claim_files():
        with m.Replay({"theorems": theorems}) as rp:
            c, res = check_claim(p)
        pending.update(rp.pending)
        kinds = [a.split(":")[0] for a in res.attempts if "no witness point" not in a]
        assert len(kinds) == len(rp.used), (p.name, res.attempts)
        rows.append({"file": p.stem, "truth": c.source.get("true", c.expect == VERIFIED), "expect": c.expect,
                     "verdict": res.verdict, "theorems": [
                         {"kind": k, "sha": h, **({x: theorems[h][x] for x in ("status", "axioms", "seconds")}
                                                  if h in theorems else {"status": "not measured"})}
                         for k, (_, h) in zip(kinds, rp.used)]})
    return rows, pending


def collect() -> int:
    path = receipt_path()
    theorems = json.loads(path.read_text())["theorems"] if path.is_file() else {}
    _, pending = judge_all(theorems)
    jobs = WORK / "jobs"
    jobs.mkdir(parents=True, exist_ok=True)
    for h, (src, call) in pending.items():
        (jobs / f"{h}.lean").write_text(src)
        (jobs / f"{h}.json").write_text(json.dumps(call, ensure_ascii=False))
    print(f"{len(pending)} theorems pending in {jobs}")
    return len(pending)


def ingest(results: Path) -> None:
    m = ml()
    path = receipt_path()
    old = json.loads(path.read_text()) if path.is_file() else {"theorems": {}}
    theorems, jobs = old["theorems"], WORK / "jobs"
    limit = int((results / "limit").read_text()) if (results / "limit").is_file() else m.LIMIT_S
    for ex in sorted(results.glob("*.exit")):
        h = ex.stem
        src, call = (jobs / f"{h}.lean").read_text(), json.loads((jobs / f"{h}.json").read_text())
        code, log = int(ex.read_text().strip()), (results / f"{h}.log").read_text(errors="replace")
        wall, rss = (results / f"{h}.time").read_text().split()[-2:]
        theorems[h] = {**m.classify(src, call, code, log), "exit": code, "seconds": float(wall),
                       "peak_rss_mb": round(int(rss) / 1024), "limit_s": limit, "log": m._kept(log)}
    rows, pending = judge_all(theorems)
    if pending:
        raise SystemExit(f"{len(pending)} theorems still not measured: run collect and the Lean machine again")
    host = json.loads((results / "host.json").read_text())
    used = {t["sha"] for r in rows for t in r["theorems"]}
    out = {"commit": m._git("rev-parse", "HEAD"), "measured": datetime.date.today().isoformat(), "key": key(),
           "host": host, "runner": "python -m physverify.claims claims/conserved/ (physverify/claims.check_claim)",
           "claims": rows, "theorems": {h: t for h, t in theorems.items() if h in used}}
    RECEIPTS.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {path}: " + ", ".join(f"{r['file']} {r['verdict']}" for r in rows))


def table(rec: dict) -> str:
    """The docs/derivations.md block (markers excluded) from a receipt."""
    from physverify.claims import wrong
    rows = ["| claim | truth | expected | verdict | Lean theorems: kind, status, Lean s |", "|---|---|---|---|---|"]
    for r in rec["claims"]:
        th = "; ".join(f"{t['kind']}: {t['status']}, {t['seconds']:.0f} s" for t in r["theorems"]) or "none (no Lean call)"
        truth = "ill" if r["truth"] is None else str(r["truth"]).lower()
        rows.append(f"| {r['file']} | {truth} | {r['expect']} | {r['verdict']} | {th} |")
    n = {v: sum(r["verdict"] == v for r in rec["claims"]) for v in ("VERIFIED", "REFUTED", "UNKNOWN")}
    bad = sum(wrong(r["verdict"], r["truth"]) for r in rec["claims"])
    axioms = sorted({a for r in rec["claims"] for t in r["theorems"] if t["status"] == "accepted" for a in t["axioms"]})
    h = rec["host"]
    rows += ["", f"{len(rec['claims'])} claims: {n['VERIFIED']} VERIFIED, {n['REFUTED']} REFUTED, {n['UNKNOWN']} UNKNOWN, "
             f"{bad} wrong. Every accepted theorem depends on {', '.join(axioms)} only. Measured at commit "
             f"`{rec['commit'][:7]}` on {h['name'].split('.')[0]} ({h['machine']}, {h['cpus']} vCPU, {h['ram_gb']} GB; "
             f"Lean {re.search(r'version ([^,]+)', h['lean_version'])[1]}, Mathlib `{h['mathlib_rev'][:7]}`), one Lean "
             f"process per theorem (import included): `claims/conserved/receipts/lean_measured_{rec['commit'][:7]}.json`."]
    return "\n".join(rows)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["collect"]:
        collect()
    elif args[:1] == ["ingest"]:
        ingest(Path(args[1]))
    elif args[:1] == ["table"]:
        print(table(json.loads(receipts()[-1].read_text())))
    else:
        print(__doc__)
