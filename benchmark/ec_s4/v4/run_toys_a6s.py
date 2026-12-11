"""Reader v4, A6 single-method applicability (entry 20261211T223154Z): the S toys (make_toys_a6s.py, toys/a6s) run
three ways as run_toys_a6.py runs the A6 toys (v4a6, v4a3 = main's v4 without A6, frozen), with run_toys_a6r2.checks
(the round-1 checks plus the reader's reason text). run_toys_a6.py and run_toys_a6r2.py are not edited; the a6r2 and
a6s sets are added to run_toys_a6.SETS at run time.

Each v4a6 row also carries "a6_single_yes": the single-method calls A6 judged yes (they are read as before and leave
no decision in the certificate; dispatch_unique.check_key returns them in its result's "a6" summary), so the Julia
check can replay them. A row of a reader that has no such summary (main before the change) has [].

    uv run python benchmark/ec_s4/v4/run_toys_a6s.py [--out DIR]   # DIR/TOYS_A6S.md, DIR/toys_a6s.json
                                                                    # (default out/a6/s; main's run: out/a6/s/main)
    uv run python benchmark/ec_s4/v4/run_toys_a6s.py --one READER SET [MODULE_DIR]   (internal: JSON rows)
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "a6" / "s"
sys.path.insert(0, str(HERE))
import run_toys_a6r2 as RT2  # noqa: E402  (adds a6r2 to run_toys_a6.SETS; checks with the reason text)

RT6 = RT2.RT6
SSET = "a6s"
RT6.SETS[SSET] = HERE / "toys" / SSET
RT6.TITLE[SSET] = "A6 single-method toys (entry 20261211T223154Z)"
SETS = RT6.SETS
READERS = RT6.READERS
checks = RT2.checks


def manifest(which):
    return json.loads((SETS[which] / "MANIFEST.json").read_text())["toys"]


def one(reader, which, module_dir=None):
    """run_toys_a6.one, plus the single-method yes calls of each v4a6 row."""
    singles = []
    if reader == "v4a6":
        if module_dir:
            sys.path.insert(0, module_dir)
        import dispatch_unique as A6  # noqa: PLC0415
        inner, load = A6.check_key, RT6.RT.load

        def load_one(*a, **kw):       # called once per toy, first: opens the toy's slot
            singles.append([])
            return load(*a, **kw)

        def check_key(*a, **kw):
            r = inner(*a, **kw)
            singles[-1] = (r.get("a6") or {}).get("single_yes") or []
            return r
        A6.check_key, RT6.RT.load = check_key, load_one
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        RT6.one(reader, which, module_dir)
    rows = json.loads(buf.getvalue().splitlines()[-1])
    if reader == "v4a6":
        assert len(singles) == len(rows), (len(singles), len(rows))
        for row, s in zip(rows, singles):
            row["a6_single_yes"] = s
    print(json.dumps(rows, default=str))


def sub(reader, which, module_dir=None):
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", reader, which]
                        + ([str(module_dir)] if module_dir else []), capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


def _rec(x):
    return x["counted"] + (f" ({x['counted_reason']})" if x["counted_reason"] else "")


def main(out: Path) -> int:
    res = {rd: {x["id"]: x for x in sub(rd, SSET)} for rd in READERS}
    rows = []
    for t in manifest(SSET):
        g, p, f = res["v4a6"][t["id"]], res["v4a3"][t["id"]], res["frozen"][t["id"]]
        c = checks(t, g)
        fz = t["expected"].get("frozen")
        rows.append({"id": t["id"], "entry": t["entry"], "expected": t["expected"], "main_expected": t["main"],
                     "julia": t.get("julia"), "v4a6": g, "main_v4": p, "frozen": f, "checks": c,
                     "pass": all(c.values()), "frozen_as_expected": None if fz is None else f["reader"] == fz,
                     "v4a6_verdict_is_main_expected": g["counted"] == t["main"]})
    L = ["# A6 single-method toys: expected vs got (v4+A6), with main's v4 and the frozen reader beside", "",
         "Entry 20261211T223154Z. v4+A6 = tripwire_v4.py + dispatch_unique.py as in this tree; main v4 = "
         "tripwire_v4.py + evalpoly_sum.py (without A6); frozen = a3prime/tripwire_a3.py + a3prime/reader. Checks: "
         "run_toys_a6r2.checks (verdicts, reason codes, tags, absent tags, scope, A6 state, the reader's reason text). "
         "'main (entry)' is the verdict the entry expects of v4+A6 before the code change. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/run_toys_a6s.py [--out DIR]`.", "",
         "| toy | entry | expected | v4+A6 counted | v4+A6 reader reason | a6 | single-method yes | main (entry) | "
         "main v4 | frozen | pass |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in rows:
        e, g, p, f = x["expected"], x["v4a6"], x["main_v4"], x["frozen"]
        ex = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
        gc = g["counted"] + (f" [{', '.join(g['counted_tags'])}]" if g["counted_tags"] else "")
        a6 = (g.get("a6") or "") + (": " + "; ".join(RT6._decisions(g)) if g.get("a6_decisions") else "")
        sy = "; ".join(sorted({f"{s['f']}({', '.join(str(t) for t in s['types'])}) [{s['phase']}]"
                               for s in g.get("a6_single_yes") or []}))
        ok = "yes" if x["pass"] else "NO: " + ", ".join(k for k, v in x["checks"].items() if not v)
        fz = f["reader"] + ("" if x["frozen_as_expected"] is None else
                            (" (as expected)" if x["frozen_as_expected"] else f" (expected {e['frozen']})"))
        L.append((f"| {x['id']} | {x['entry']} | {ex} | {gc} | {g['reader']}: {g['reader_reason']} | {a6} | {sy} | "
                  f"{x['main_expected']} | {_rec(p)} | {fz} | {ok} |").replace("\n", " "))
    n = sum(x["pass"] for x in rows)
    nf = [x["id"] for x in rows if x["frozen_as_expected"] is False]
    crash = [x["id"] for x in rows if x["v4a6"].get("crash")]
    nm = [x["id"] for x in rows if not x["v4a6_verdict_is_main_expected"]]
    L += ["", f"{n} / {len(rows)} as expected (v4+A6). Frozen reader: "
              f"{sum(1 for x in rows if x['frozen_as_expected'])} of "
              f"{sum(1 for x in rows if x['frozen_as_expected'] is not None)} fixed frozen verdicts as expected"
              + (f"; not as expected: {', '.join(nf)}" if nf else "") + ".",
          f"v4+A6 counted verdict equal to the entry's 'main' verdict on {len(rows) - len(nm)} of {len(rows)}"
          + (f" (differs: {', '.join(nm)})" if nm else "") + ".", "",
          f"v4+A6 crashes: {len(crash)}" + (f" ({', '.join(crash)})" if crash else "") + ".", ""]
    out.mkdir(parents=True, exist_ok=True)
    (out / "toys_a6s.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    (out / "TOYS_A6S.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if n == len(rows) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--one", nargs="+", metavar="READER SET [MODULE_DIR]")
    a = ap.parse_args()
    if a.one:
        one(*a.one)
    else:
        sys.exit(main(Path(a.out)))
