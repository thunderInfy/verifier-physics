"""Run the A3' draft (tripwire_a3 + the draft reader) on the A3' toys and compare with the expected verdicts written
in make_toys.py before the first run. Writes out/TOYS.md and out/toys.json.

Usage: uv run python benchmark/ec_s4/a3prime/run_toys.py [--out DIR] [toy id ...]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tripwire_a3 as TW  # noqa: E402  (puts the draft reader first on sys.path)
import ec_check as C  # noqa: E402

TOYS = HERE / "reader" / "toys" / "a3prime"


def load(toy_dir: Path):
    src, ext = {}, {}
    for p in sorted(toy_dir.rglob("*.jl")):
        rel = str(p.relative_to(toy_dir))
        (ext if rel.startswith("ext/") else src)[rel] = p.read_text(encoding="utf-8")
    return src, ext


def run_one(t: dict) -> dict:
    src, ext = load(TOYS / t["id"])
    k = t["key"]
    tw = TW.judge_package(src, ext)
    r = C.check_key(src, k["path"], k["system"], name=k["name"], reading=k["reading"], direction=k["direction"])
    got = TW.combine(tw, r)
    e = t["expected"]
    checks = {
        "counted": got["verdict"] == e["counted"],
        "counted_reason_code": e["counted_reason_code"] is None or got["reason_code"] == e["counted_reason_code"],
        "reader": r["verdict"] == e["reader"],
        "reader_reason_code": (e["reader_reason_code"] is None
                               or r["certificate"].get("reason_code") == e["reader_reason_code"]),
        "tags": set(e["tags"]) <= set(got["tags"]),
        "scope_line": bool(got["scope_line"]) == e["scope_line"]
                      and (not e["scope_line"] or got["scope_line"] in got["verdict_text"]),
        # C2: the assumption lines, exactly and in order, and each in the verdict text
        "scope_assumptions": e.get("scope_assumptions") is None
                             or (got["scope_assumptions"] == e["scope_assumptions"]
                                 and all(f"; {x}" in got["verdict_text"] for x in e["scope_assumptions"])),
    }
    return {"id": t["id"], "rule": t["rule"], "expected": e, "counted": got,
            "reader": {"verdict": r["verdict"], "reason": r["reason"],
                       "reason_code": r["certificate"].get("reason_code"), "tags": r["tags"],
                       "recheck_ok": (r.get("recheck") or {}).get("ok"),
                       "preference_settings": r["certificate"].get("preference_settings"),
                       "package_math": (r["certificate"].get("static") or {}).get("package_math")},
            "tripwire": {k2: tw[k2] for k2 in ("a2_fired", "fired", "remaining", "discharged", "scope_line",
                                               "preference_settings")},
            "checks": checks, "pass": all(checks.values())}


def main(out: Path, only=()):
    manifest = json.loads((TOYS / "MANIFEST.json").read_text())["toys"]
    rows = [run_one(t) for t in manifest if not only or t["id"] in only]
    out.mkdir(parents=True, exist_ok=True)
    (out / "toys.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    L = ["# A3' toys: expected (written before the first run, make_toys.py) vs got", "",
         "Counted = A3' tripwire (tripwire_a3.py) then the draft reader; reader = the draft reader alone on src/.", "",
         "| toy | rule | expected counted | got counted | expected reader | got reader | tags got | pass |",
         "|---|---|---|---|---|---|---|---|"]
    for x in rows:
        e, c, r = x["expected"], x["counted"], x["reader"]
        ec = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
        gc = c["verdict"] + (f" ({c['reason_code']})" if c["reason_code"] else "")
        er = e["reader"] + (f" ({e['reader_reason_code']})" if e["reader_reason_code"] else "")
        gr = r["verdict"] + (f" ({r['reason_code']})" if r["reason_code"] else "")
        tags = " ".join(c["tags"]) + (" + scope line" if c["scope_line"] else "")
        L.append(f"| {x['id']} | {x['rule']} | {ec} | {gc} | {er} | {gr} | {tags} | "
                 f"{'yes' if x['pass'] else 'NO: ' + ', '.join(k for k, v in x['checks'].items() if not v)} |")
    n = sum(x["pass"] for x in rows)
    L += ["", f"{n} / {len(rows)} toys as expected.", "", "## Counted verdict texts (C2: scope lines included)", ""]
    L += [f"- {x['id']}: `{x['counted']['verdict_text']}`" for x in rows]
    (out / "TOYS.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if n == len(rows) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("ids", nargs="*")
    a = ap.parse_args()
    sys.exit(main(Path(a.out), a.ids))
