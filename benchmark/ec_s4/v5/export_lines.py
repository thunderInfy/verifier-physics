"""v5 S2b (prereg 20261212T120849Z part 7): the source stack of each IR statement, for the call sites of an extracted
hypothesis. Display only: no verdict reads it.

Each key is run again through the spike's ir_inventory.jl in a fresh Julia 1.13.4 process (export_ir.py's jobs and
environment) with IR_LINES set (lines_export.jl). A key's lines are kept only if the run's ir_sha256 equals the
committed export's (the same IR); every CodeInfo also says whether its statements equal the export's run as text
(same_ir). The committed IR files are not rewritten.

    uv run python benchmark/ec_s4/v5/export_lines.py run [--sets trixi,f5,a7,codex1] [--raw DIR]   # resumable
    uv run python benchmark/ec_s4/v5/export_lines.py collect [--raw DIR]   # -> ir113/<set>/<name>.lines.json.gz
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import gzip
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import export_ir as E  # noqa: E402

RAW = Path("/tmp/ec_s4_v5_s2b_lines_raw")


def lines_path(set_name: str, fname: str) -> Path:
    return E.IR113 / set_name / f"{fname}.lines.json.gz"


def load_lines(export_path: Path) -> dict | None:
    """The committed lines of an export (ir113/<set>/<name>.json.gz), or None."""
    p = export_path.with_name(export_path.name.replace(".json.gz", ".lines.json.gz"))
    if not p.exists():
        return None
    return json.loads(gzip.decompress(p.read_bytes()))


def cmd_run(sets, raw: Path) -> int:
    why = E.RVS.available()
    if why:
        print(f"skipped: {why}")
        return 0
    raw.mkdir(parents=True, exist_ok=True)
    env = E.RVS.env113(raw / "env113")
    js = [j for j in E.jobs(sets, raw) if (E.IR113 / j["set"] / f"{E.fname(j)}.json.gz").exists()]
    (raw / "jobs.json").write_text(json.dumps(js, indent=1))
    todo = [j for j in js if not (raw / f"{E.fname(j)}.json").exists()]
    print(f"{len(todo)} Julia runs to do", flush=True)

    def one(j):
        o = raw / f"{E.fname(j)}.json"
        E.IRI.run_one(str(E.RVS.JULIA113), dict(env, IR_LINES=str(raw / f"{E.fname(j)}.lines.json")), j, o)
        return o

    with cf.ThreadPoolExecutor(E.PARALLEL) as ex:
        for i, f in enumerate(cf.as_completed([ex.submit(one, j) for j in todo]), 1):
            o = f.result()
            r = json.loads(o.read_text())
            print(f"[{i}/{len(todo)}] {o.name}: load={r.get('load')} walk={r.get('walk')} "
                  f"{(r.get('error') or '')[:120]}", flush=True)
    return 0


def cmd_collect(raw: Path) -> int:
    js = json.loads((raw / "jobs.json").read_text())
    kept = 0
    for j in js:
        src = raw / f"{E.fname(j)}.lines.json"
        exp_path = E.IR113 / j["set"] / f"{E.fname(j)}.json.gz"
        if not src.exists() or not exp_path.exists():
            print(f"{E.fname(j)}: no lines")
            continue
        data = json.loads(E._strip(src.read_text(), raw))
        want = json.loads(gzip.decompress(exp_path.read_bytes()))["ir_sha256"]
        if data["ir_sha256"] != want:
            print(f"{E.fname(j)}: ir_sha256 {data['ir_sha256'][:12]} != the export's {want[:12]}: not kept")
            continue
        dst = lines_path(j["set"], E.fname(j))
        with gzip.GzipFile(dst, "wb", mtime=0) as fh:
            fh.write(json.dumps(data, sort_keys=True, separators=(",", ":")).encode())
        kept += 1
    print(f"kept lines for {kept} of {len(js)} keys")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "collect"))
    ap.add_argument("--raw", type=Path, default=RAW)
    ap.add_argument("--sets", default="trixi," + ",".join(E.DEV_SETS))
    a = ap.parse_args(argv)
    if a.cmd == "run":
        return cmd_run(set(a.sets.split(",")), a.raw)
    return cmd_collect(a.raw)


if __name__ == "__main__":
    sys.exit(main())
