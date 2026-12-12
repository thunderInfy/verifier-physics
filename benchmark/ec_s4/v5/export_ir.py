"""v5 S2: run Julia 1.13.4 (the pin of REAL_VS_SLICE.md) on our keys and keep their optimized typed IR as data.

Each key in its own fresh process through the spike's ir_inventory.jl (same loader, same walker, same canonical text
and ir_sha256) with IR_EXPORT set, so ir_export.jl also writes the IR as JSON (root, the equations constructor, the
invoke targets). Environment: real_vs_slice.env113 (the h3 install's manifest, a fresh depot first; nothing under
office-persist is written).

Sets: trixi = the 13 in-stage keys, loaded as the real package (`using Trixi`, loader kind trixi_real); dev = f5, a7
and codex1 (dev sets only: no held-out set, no blind set beyond codex1, is ever run here).

    uv run python benchmark/ec_s4/v5/export_ir.py run [--sets trixi,f5,a7,codex1] [--raw DIR]
    uv run python benchmark/ec_s4/v5/export_ir.py collect [--raw DIR]   # copies the exports into ir113/, writes
                                                                        # dev113/inventory113.json + INVENTORY113.md
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import gzip
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "spike"))
import ir_inventory as IRI  # noqa: E402
import real_vs_slice as RVS  # noqa: E402

RAW = Path("/tmp/ec_s4_v5_s2_raw")
IR113 = HERE / "ir113"
DEV113 = HERE / "dev113"
DEV_SETS = ("f5", "a7", "codex1")
PARALLEL = 2


def fname(j) -> str:
    return f"{j['set']}__{j['id'].replace('/', '_').replace(':', '_')}"


def jobs(sets, raw: Path) -> list[dict]:
    out = []
    if "trixi" in sets:
        out += [dict(j, set="trixi") for j in RVS.jobs_for("r113", IRI.trixi_keys())]
    for w in ("f5", "a7"):
        if w in sets:
            out += IRI.toy_keys(w)
    if "codex1" in sets:
        out += IRI.codex1_keys(raw)
    return out


def cmd_run(sets, raw: Path) -> int:
    why = RVS.available()
    if why:
        print(f"skipped: {why}")
        return 0
    raw.mkdir(parents=True, exist_ok=True)
    env = RVS.env113(raw / "env113")
    js = jobs(sets, raw)
    (raw / "jobs.json").write_text(json.dumps(js, indent=1))
    todo = [j for j in js if not (raw / f"{fname(j)}.json").exists()]
    print(f"{len(todo)} Julia runs to do", flush=True)

    def one(j):
        o = raw / f"{fname(j)}.json"
        IRI.run_one(str(RVS.JULIA113), dict(env, IR_EXPORT=str(raw / f"{fname(j)}.ir.json")), j, o)
        return o

    with cf.ThreadPoolExecutor(PARALLEL) as ex:
        for i, f in enumerate(cf.as_completed([ex.submit(one, j) for j in todo]), 1):
            o = f.result()
            r = json.loads(o.read_text())
            print(f"[{i}/{len(todo)}] {o.name}: load={r.get('load')} walk={r.get('walk')} "
                  f"{(r.get('error') or '')[:120]}", flush=True)
    return 0


def _strip(text: str, raw: Path) -> str:
    for p, rep in ((str(raw), "<raw>"), (str(RVS.H3_SRC), "<h3 Trixi.jl>"), (str(IRI.ROOT), "<repo>"),
                   (str(IRI.W0708), "<w0708>"), ("/tmp/w0708", "<w0708>"), (str(Path.home()), "~"),
                   ("/tmp/", "<tmp>/")):
        text = text.replace(p, rep)
    return text


def write_export(raw: Path, j: dict) -> Path | None:
    """The export of one key, paths stripped, gzipped into ir113/<set>/<name>.json.gz (None when Julia gave no IR)."""
    src = raw / f"{fname(j)}.ir.json"
    if not src.exists():
        return None
    data = json.loads(_strip(src.read_text(), raw))
    data["job"] = {k: j[k] for k in ("set", "id", "name", "system", "direction") if k in j}
    for k in ("key_id", "file", "line"):
        if k in j:
            data["job"][k] = j[k]
    dst = IR113 / j["set"] / f"{fname(j)}.json.gz"
    dst.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    with gzip.GzipFile(dst, "wb", mtime=0) as fh:       # mtime 0: the same IR gives the same bytes
        fh.write(text)
    return dst


def inventory_row(j: dict, rec: dict) -> dict:
    c = IRI.classify(rec)
    r2, changed = RVS.respell_113(rec)
    c2 = IRI.classify(r2)
    return {"set": j["set"], "id": j["id"], "load": rec.get("load"), "construct": rec.get("construct"),
            "walk": rec.get("walk"), "error": rec.get("error"), "julia": rec.get("julia"),
            "staticarrays": rec.get("staticarrays"), "ir_sha256": rec.get("ir_sha256"),
            "rettype": rec.get("rettype"), "method": rec.get("method"),
            "coverage_minimal": c["status"], "coverage_113_spellings": c2["status"],
            "reasons_113_spellings": c2["reasons"], "throw_paths_113_spellings": c2.get("throw_paths", []),
            "respelled": changed}


def cmd_collect(raw: Path) -> int:
    js = json.loads((raw / "jobs.json").read_text())
    rows = []
    for j in js:
        rec = json.loads((raw / f"{fname(j)}.json").read_text())
        write_export(raw, j)
        if j["set"] in DEV_SETS:
            rows.append(inventory_row(j, rec))
    if rows:
        import inventory113_report as R  # noqa: PLC0415
        data = json.loads(_strip(json.dumps({
            "what": "v5 S2 step 1: the spike's IR inventory rerun on the dev toys (f5, a7, codex1) on Julia 1.13.4 "
                    "(the pin, REAL_VS_SLICE.md), classified by the spike's minimal list as written and with the "
                    "two 1.13 spellings (real_vs_slice.respell_113). Inventory only, no verdict. Generated by "
                    "benchmark/ec_s4/v5/export_ir.py collect; do not edit by hand.",
            "rows": rows}, sort_keys=True), raw))
        DEV113.mkdir(exist_ok=True)
        (DEV113 / "inventory113.json").write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")
        (DEV113 / "INVENTORY113.md").write_text(R.render(data))
    print(f"collected {len(js)} keys")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("run", "collect"))
    ap.add_argument("--raw", type=Path, default=RAW)
    ap.add_argument("--sets", default="trixi," + ",".join(DEV_SETS))
    a = ap.parse_args(argv)
    if a.cmd == "run":
        return cmd_run(set(a.sets.split(",")), a.raw)
    return cmd_collect(a.raw)


if __name__ == "__main__":
    sys.exit(main())
