"""Reader v4, A6 [dispatch:unique] mutation round 2 (entry 20261211T204516Z): the round-2 toys (make_toys_a6r2.py,
toys/a6r2) run as run_toys_a6.py runs the A6 toys (v4a6, v4a3 = main's v4 without A6, frozen), with one more check:
when a toy fixes expected["reader_reason_contains"], the reader's reason must contain it (the home of the check that
kills the mutant reason_not_rewritten: the mutation round sees only toy checks). run_toys_a6.py is not edited; the
a6r2 set is added to its SETS at run time, so the round-1 toys keep their round-1 checks.

    uv run python benchmark/ec_s4/v4/run_toys_a6r2.py [--out DIR]   # DIR/a6/r2/TOYS_A6R2.md, toys_a6r2.json
    uv run python benchmark/ec_s4/v4/run_toys_a6r2.py --one READER SET [MODULE_DIR]   (internal: JSON rows)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE))
import run_toys_a6 as RT6  # noqa: E402  (one, checks; nothing runs on import)

R2SET = "a6r2"
RT6.SETS[R2SET] = HERE / "toys" / R2SET
RT6.TITLE[R2SET] = "A6 mutation round 2 toys (entry 20261211T204516Z)"
SETS = RT6.SETS
READERS = RT6.READERS


def sub(reader, which, module_dir=None):
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", reader, which]
                        + ([str(module_dir)] if module_dir else []), capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


def checks(t, g):
    """run_toys_a6.checks plus the reader's reason text when the manifest fixes it."""
    c = RT6.checks(t, g)
    if g.get("crash"):
        return c
    want = t["expected"].get("reader_reason_contains")
    if want:
        c["reader_reason_text"] = want in (g.get("reader_reason") or "")
    return c


def manifest(which):
    return json.loads((SETS[which] / "MANIFEST.json").read_text())["toys"]


def main(out: Path) -> int:
    res = {rd: {x["id"]: x for x in sub(rd, R2SET)} for rd in READERS}
    rows = []
    for t in manifest(R2SET):
        g, p, f = res["v4a6"][t["id"]], res["v4a3"][t["id"]], res["frozen"][t["id"]]
        c = checks(t, g)
        fz = t["expected"].get("frozen")
        frozen_ok = None if fz is None else f["reader"] == fz
        rows.append({"id": t["id"], "entry": t["entry"], "kills": t["kills"], "expected": t["expected"],
                     "julia": t.get("julia"), "v4a6": g, "main_v4": p, "frozen": f, "checks": c,
                     "pass": all(c.values()), "frozen_as_expected": frozen_ok})
    L = ["# A6 mutation round 2 toys: expected vs got (v4+A6), with main's v4 and the frozen reader beside", "",
         "Entry 20261211T204516Z. v4+A6 = tripwire_v4.py + dispatch_unique.py; main v4 = tripwire_v4.py + "
         "evalpoly_sum.py (without A6); frozen = a3prime/tripwire_a3.py + a3prime/reader. Checks: run_toys_a6.checks "
         "(verdicts, reason codes, tags, absent tags, scope, A6 state) plus the reader's reason text. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/run_toys_a6r2.py`.", "",
         "| toy | entry | kills | expected | v4+A6 counted | v4+A6 reader reason | a6 | main v4 | frozen | pass |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for x in rows:
        e, g, p, f = x["expected"], x["v4a6"], x["main_v4"], x["frozen"]
        ex = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
        if e["reader"] != e["counted"] or e["reader_reason_code"] != e["counted_reason_code"]:
            ex += f"; reader {e['reader']} ({e['reader_reason_code']})"
        gc = g["counted"] + (f" [{', '.join(g['counted_tags'])}]" if g["counted_tags"] else "")
        a6 = (g.get("a6") or "") + (": " + "; ".join(RT6._decisions(g)) if g.get("a6_decisions") else "")
        ok = "yes" if x["pass"] else "NO: " + ", ".join(k for k, v in x["checks"].items() if not v)
        fz = f["reader"] + ("" if x["frozen_as_expected"] is None else
                            (" (as expected)" if x["frozen_as_expected"] else f" (expected {e['frozen']})"))
        L.append((f"| {x['id']} | {x['entry']} | {x['kills']} | {ex} | {gc} | {g['reader']}: {g['reader_reason']} | "
                  f"{a6} | {p['counted']}" + (f" ({p['counted_reason']})" if p["counted_reason"] else "")
                  + f" | {fz} | {ok} |").replace("\n", " "))
    n = sum(x["pass"] for x in rows)
    nf = [x["id"] for x in rows if x["frozen_as_expected"] is False]
    L += ["", f"{n} / {len(rows)} as expected (v4+A6). Frozen reader: "
              f"{sum(1 for x in rows if x['frozen_as_expected'])} of "
              f"{sum(1 for x in rows if x['frozen_as_expected'] is not None)} fixed frozen verdicts as expected"
              + (f"; not as expected: {', '.join(nf)}" if nf else "") + ".", ""]
    crash = [x["id"] for x in rows if x["v4a6"].get("crash")]
    L += [f"v4+A6 crashes: {len(crash)}" + (f" ({', '.join(crash)})" if crash else "") + ".", ""]
    d = out / "a6" / "r2"
    d.mkdir(parents=True, exist_ok=True)
    (d / "toys_a6r2.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    (d / "TOYS_A6R2.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if n == len(rows) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--one", nargs="+", metavar="READER SET [MODULE_DIR]")
    a = ap.parse_args()
    if a.one:
        RT6.one(*a.one)
    else:
        sys.exit(main(Path(a.out)))
