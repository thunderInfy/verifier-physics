"""Reader v4 toys after A6 [dispatch:unique] (entry 20261211T105456Z): the A6 toys (make_toys_a6.py) and every
existing toy set (A3, A2 gap, A2, A1, A5, A3'), each run three ways, each in its own subprocess:

  v4a6   = tripwire_v4 (source as written) + dispatch_unique.check_key (A6 around evalpoly_sum.check_key)
  v4a3   = tripwire_v4 + evalpoly_sum.check_key (current main's v4, without A6)
  frozen = a3prime/tripwire_a3 + a3prime/reader (tree 9f067313, the frozen reader)

    uv run python benchmark/ec_s4/v4/run_toys_a6.py [--out DIR]    # DIR/a6/TOYS_A6.md and DIR/a6/toys_a6.json
    uv run python benchmark/ec_s4/v4/run_toys_a6.py --one READER SET [MODULE_DIR]   (internal: JSON rows)

MODULE_DIR (internal, the mutation round): a directory holding a mutated dispatch_unique.py used for reader v4a6.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
OUT = HERE / "out"
sys.path.insert(0, str(HERE))
import run_toys_a3 as RT3  # noqa: E402  (load, checks; nothing runs on import)

RT = RT3.RT
SETS = {"a6": HERE / "toys" / "a6"} | RT3.SETS
READERS = ("v4a6", "v4a3", "frozen")
TITLE = {"a6": "A6 toys (entry 20261211T105456Z)"} | RT3.TITLE


def one(reader: str, which: str, module_dir: str | None = None):
    """Run in a fresh process: the chosen reader's modules only."""
    if reader == "frozen":
        sys.path.insert(0, str(EC / "a3prime"))
        import tripwire_a3 as TWF  # noqa: PLC0415
        import ec_check as CF  # noqa: PLC0415
        assert Path(CF.__file__).resolve().parent == EC / "a3prime" / "reader", CF.__file__
        manifest = json.loads((SETS[which] / "MANIFEST.json").read_text())["toys"]
        print(json.dumps([RT3.run_one(TWF, CF.check_key, SETS[which], t, False) for t in manifest], default=str))
        return
    if module_dir:
        sys.path.insert(0, module_dir)
    import tripwire_v4 as TW  # noqa: PLC0415
    import evalpoly_sum as A3  # noqa: PLC0415
    assert Path(A3.C.__file__).resolve().parent == HERE / "reader", A3.C.__file__
    if reader == "v4a6":
        import dispatch_unique as A6  # noqa: PLC0415
        assert A6.A3 is A3
        if module_dir:
            assert Path(A6.__file__).resolve().parent == Path(module_dir).resolve(), A6.__file__
        check = A6.check_key
    else:
        check = A3.check_key
    manifest = json.loads((SETS[which] / "MANIFEST.json").read_text())["toys"]
    rows = []
    for t in manifest:
        try:
            src, ext = RT.load(SETS[which] / t["id"])
            k = t["key"]
            tw = TW.judge_package(src, ext)
            r = check(src, k["path"], k["system"], name=k["name"], reading=k["reading"], direction=k["direction"],
                      claim=k.get("claim", "reals"), ext=ext)
            got = TW.combine(tw, r)
            cert = r.get("certificate") or {}
            a6 = cert.get("a6") or {}
            row = {"id": t["id"], "crash": None, "counted": got["verdict"], "counted_reason_code": got["reason_code"],
                   "counted_reason": got["reason"], "counted_tags": got["tags"], "scope_line": got["scope_line"],
                   "scope_assumptions": got["scope_assumptions"], "verdict_text": got["verdict_text"],
                   "reader": r["verdict"], "reader_reason_code": cert.get("reason_code"),
                   "reader_reason": r["reason"], "reader_tags": r["tags"],
                   "a1": (r.get("a1") or {}).get("state"), "a2": (r.get("a2") or {}).get("state"),
                   "a3": (r.get("a3") or {}).get("state"), "a3_touched": (r.get("a3") or {}).get("touched"),
                   "a6": (r.get("a6") or {}).get("state"), "a6_decisions": a6.get("decisions") or [],
                   "a6_deferred": a6.get("deferred") or []}
        except Exception as e:      # noqa: BLE001  (a crash is counted)
            row = {"id": t["id"], "crash": f"{type(e).__name__}: {e}", "counted": "CRASH", "counted_reason_code": None,
                   "counted_reason": None, "counted_tags": [], "scope_line": None, "scope_assumptions": None,
                   "verdict_text": "", "reader": "CRASH", "reader_reason_code": None, "reader_reason": None,
                   "reader_tags": [], "a1": None, "a2": None, "a3": None, "a3_touched": None, "a6": None,
                   "a6_decisions": [], "a6_deferred": []}
        rows.append(row)
    print(json.dumps(rows, default=str))


def sub(reader, which, module_dir=None):
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", reader, which]
                        + ([str(module_dir)] if module_dir else []), capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


def checks(t, g):
    """run_toys_a3.checks plus A6's state when the manifest fixes it."""
    if g.get("crash"):
        return {"crash": False}
    c = RT3.checks(t, g)
    e = t["expected"]
    if e.get("a6") is not None:
        c["a6"] = g["a6"] == e["a6"]
    return c


def _vr(x):
    return (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"])


def run_all(module_dir=None, readers=READERS, sets=tuple(SETS)):
    return {(rd, w): sub(rd, w, module_dir if rd == "v4a6" else None) for rd in readers for w in sets}


def _decisions(g):
    out = []
    for d in g.get("a6_decisions") or []:
        x = f"{d['f']}({', '.join(str(t) for t in d['types'])}) [{d['phase']}] -> {d['outcome']}"
        x += f" {d['method']}" if d["outcome"] == "picked" else f" ({d.get('kind')})"
        out.append(x)
    return list(dict.fromkeys(out))


def main(out: Path) -> int:
    res = run_all()
    rows = {}
    L = ["# Reader v4 toys after A6 [dispatch:unique]: expected vs got, and every change against current main's v4", "",
         "v4+A6 = tripwire_v4.py (source as written) + dispatch_unique.py (A6's resolve in place of the frozen one "
         "around evalpoly_sum.py: A3 rewrite, svector_ctor.py, muladd_prepass.py, the v4 reader; then A6's tag and "
         "reason text); main v4 = tripwire_v4.py + evalpoly_sum.py (without A6, run now); frozen = "
         "a3prime/tripwire_a3.py + a3prime/reader (tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad). Expectations: the "
         "A6 toys from entry 20261211T105456Z; the other sets from their own entries / make_toys.py, unchanged. a6 = "
         "A6's state (inactive / picked / refused) and its decisions. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/run_toys_a6.py`.", ""]
    for w in SETS:
        manifest = json.loads((SETS[w] / "MANIFEST.json").read_text())["toys"]
        g6 = {x["id"]: x for x in res[("v4a6", w)]}
        pv = {x["id"]: x for x in res[("v4a3", w)]}
        fr = {x["id"]: x for x in res[("frozen", w)]}
        out_rows = []
        for t in manifest:
            g, p, f = g6[t["id"]], pv[t["id"]], fr[t["id"]]
            c = checks(t, g)
            if t["expected"].get("frozen") is not None:
                c["frozen"] = f["reader"] == t["expected"]["frozen"]
            out_rows.append({"id": t["id"], "entry": t.get("entry"), "expected": t["expected"],
                             "julia": t.get("julia"), "v4a6": g, "main_v4": p, "frozen": f, "checks": c,
                             "pass": all(c.values())})
        rows[w] = out_rows
        L += [f"## {TITLE[w]}", "",
              "| toy | entry | expected | v4+A6 counted | v4+A6 tags | a6 | main v4 | frozen reader | pass |",
              "|---|---|---|---|---|---|---|---|---|"]
        for x in out_rows:
            e, g, p, f = x["expected"], x["v4a6"], x["main_v4"], x["frozen"]
            ex = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
            gc = g["counted"] + (f" ({g['counted_reason']})" if g["counted_reason"] else "")
            a6 = (g.get("a6") or "") + (": " + "; ".join(_decisions(g)) if g.get("a6_decisions") else "")
            if g.get("a6_deferred"):
                a6 += "; deferred: " + "; ".join(sorted({d["f"] + " (" + d["why"] + ")" for d in g["a6_deferred"]}))
            ok = "yes" if x["pass"] else "NO: " + ", ".join(k for k, v in x["checks"].items() if not v)
            L.append((f"| {x['id']} | {x['entry'] or ''} | {ex} | {gc} | {' '.join(g['counted_tags'])} | {a6} | "
                      f"{p['counted']}" + (f" ({p['counted_reason']})" if p["counted_reason"] else "")
                      + f" | {f['reader']}" + (f" ({f['reader_reason']})" if f["reader_reason"] else "")
                      + f" | {ok} |").replace("\n", " "))
        n = sum(x["pass"] for x in out_rows)
        L += ["", f"{n} / {len(out_rows)} as expected.", ""]
        moved = [x for x in out_rows if _vr(x["v4a6"]) != _vr(x["main_v4"])]
        tagged = [x for x in out_rows if _vr(x["v4a6"]) == _vr(x["main_v4"])
                  and sorted(x["v4a6"]["counted_tags"]) != sorted(x["main_v4"]["counted_tags"])]
        L += [f"Verdict or reason different from main's v4: {len(moved)} of {len(out_rows)}; tags only: "
              f"{len(tagged)}.", ""]
        for x in moved:
            L.append(f"- {x['id']}: main {x['main_v4']['counted']} ({x['main_v4']['counted_reason']}) -> v4+A6 "
                     f"{x['v4a6']['counted']} ({x['v4a6']['counted_reason']})")
        for x in tagged:
            add = sorted(set(x["v4a6"]["counted_tags"]) - set(x["main_v4"]["counted_tags"]))
            rem = sorted(set(x["main_v4"]["counted_tags"]) - set(x["v4a6"]["counted_tags"]))
            L.append(f"- {x['id']} (tags only): {x['v4a6']['counted']}, added {add}" + (f", removed {rem}" if rem
                                                                                       else ""))
        if moved or tagged:
            L.append("")
    d = out / "a6"
    d.mkdir(parents=True, exist_ok=True)
    (d / "toys_a6.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    (d / "TOYS_A6.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if all(x["pass"] for w in rows for x in rows[w]) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--one", nargs="+", metavar="READER SET [MODULE_DIR]")
    a = ap.parse_args()
    if a.one:
        one(*a.one)
    else:
        sys.exit(main(Path(a.out)))
