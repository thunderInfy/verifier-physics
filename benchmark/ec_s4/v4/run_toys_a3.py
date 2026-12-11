"""Reader v4 toys after A3 [base:evalpoly] [base:sum-static] (entry 20261211T092454Z): the A3 toys and the A2 gap
toys (make_toys_a3.py) and the existing A2, A1, A5 and A3' toys, each run three ways, each in its own subprocess:

  v4a3   = tripwire_v4 (source as written) + evalpoly_sum.check_key (A3 rewrite, A1 pre-pass, v4 reader, A2, A3 tags)
  v4a2   = tripwire_v4 + svector_ctor.check_key (current main's v4, without A3)
  frozen = a3prime/tripwire_a3 + a3prime/reader (tree 9f067313, the frozen reader)

    uv run python benchmark/ec_s4/v4/run_toys_a3.py [--out DIR]    # DIR/a3/TOYS_A3.md and DIR/a3/toys_a3.json
    uv run python benchmark/ec_s4/v4/run_toys_a3.py --one READER SET [MODULE_DIR]   (internal: JSON rows)

MODULE_DIR (internal, the mutation rounds): a directory holding a mutated evalpoly_sum.py (reader v4a3) or
svector_ctor.py (reader v4a2) used in place of this directory's.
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
import run_toys_a2 as RT  # noqa: E402  (load, checks; nothing runs on import)

SETS = {"a3": HERE / "toys" / "a3", "a2gap": HERE / "toys" / "a2gap"} | RT.SETS
READERS = ("v4a3", "v4a2", "frozen")
TITLE = {"a3": "A3 toys (entry 20261211T092454Z)", "a2gap": "A2 gap toys G1-G4 (entry 20261211T092454Z, part G)",
         "a2": "A2 toys (entry 20261211T073958Z)", "a1": "A1 toys (entry 20261211T054301Z)",
         "a5": "A5 toys (entry 20261211T030746Z)", "a3prime": "A3' toys (37; expectations of make_toys.py)"}


def run_one(TW, check, toy_dir: Path, t: dict, v4: bool) -> dict:
    src, ext = RT.load(toy_dir / t["id"])
    k = t["key"]
    tw = TW.judge_package(src, ext)
    kw = {"claim": k.get("claim", "reals"), "ext": ext} if v4 else {}
    r = check(src, k["path"], k["system"], name=k["name"], reading=k["reading"], direction=k["direction"], **kw)
    got = TW.combine(tw, r)
    cert = r.get("certificate") or {}
    a2 = cert.get("a2") or {}
    a3 = cert.get("a3") or {}
    return {"id": t["id"], "counted": got["verdict"], "counted_reason_code": got["reason_code"],
            "counted_reason": got["reason"], "counted_tags": got["tags"], "scope_line": got["scope_line"],
            "scope_assumptions": got["scope_assumptions"], "verdict_text": got["verdict_text"],
            "reader": r["verdict"], "reader_reason_code": cert.get("reason_code"),
            "reader_reason": r["reason"], "reader_tags": r["tags"],
            "a1": (r.get("a1") or {}).get("state"), "a2": (r.get("a2") or {}).get("state"),
            "a2_failures": [f"({x['cond']}) {x['why']}" + (f" at {x['where']}" if x["where"] else "")
                            for x in a2.get("failures") or []],
            "a3": (r.get("a3") or {}).get("state"), "a3_touched": (r.get("a3") or {}).get("touched"),
            "a3_g0": (r.get("a3") or {}).get("g0"),
            "a3_rewritten": [f"{x['file']}:{x['line']} {x['form']} {x['shape']} ({x['terms']} terms)"
                             for x in a3.get("rewritten") or []],
            "a3_left": [f"{x['where']} {x['form']}: {x['why']}" for x in a3.get("left") or []],
            "a3_failures": [f"({x['cond']}) {x['why']} at {x['where']}" for x in a3.get("failures") or []]}


def one(reader: str, which: str, module_dir: str | None = None):
    """Run in a fresh process: the chosen reader's modules only."""
    if reader == "frozen":
        sys.path.insert(0, str(EC / "a3prime"))
        import tripwire_a3 as TW  # noqa: PLC0415
        import ec_check as C  # noqa: PLC0415
        assert Path(C.__file__).resolve().parent == EC / "a3prime" / "reader", C.__file__
        check = C.check_key
    else:
        if module_dir:
            sys.path.insert(0, module_dir)
        import tripwire_v4 as TW  # noqa: PLC0415
        import muladd_prepass as P  # noqa: PLC0415
        assert Path(P.C.__file__).resolve().parent == HERE / "reader", P.C.__file__
        import svector_ctor as A2  # noqa: PLC0415
        assert A2.P is P
        if reader == "v4a3":
            import evalpoly_sum as A3  # noqa: PLC0415
            assert A3.A2 is A2
            check = A3.check_key
        else:
            check = A2.check_key
        if module_dir:
            mod = A3 if reader == "v4a3" else A2
            assert Path(mod.__file__).resolve().parent == Path(module_dir).resolve(), mod.__file__
    manifest = json.loads((SETS[which] / "MANIFEST.json").read_text())["toys"]
    print(json.dumps([run_one(TW, check, SETS[which], t, reader != "frozen") for t in manifest]))


def sub(reader, which, module_dir=None):
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", reader, which]
                        + ([str(module_dir)] if module_dir else []), capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


def checks(t, g):
    """run_toys_a2.checks (verdicts, reason codes, tags, absent tags, scope, A2 state) plus A3's state and whether
    A3 touched the reading, when the manifest fixes them."""
    c = RT.checks(t, g)
    e = t["expected"]
    if e.get("a3") is not None:
        c["a3"] = g["a3"] == e["a3"]
    if e.get("a3_touched") is not None:
        c["a3_touched"] = any((g.get("a3_touched") or {}).values()) == e["a3_touched"]
    return c


def _vr(x):
    return (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"])


def run_all(module_dir=None, readers=READERS, sets=tuple(SETS)):
    return {(rd, w): sub(rd, w, module_dir if rd == "v4a3" else None) for rd in readers for w in sets}


def main(out: Path) -> int:
    res = run_all()
    rows = {}
    L = ["# Reader v4 toys after A3 [base:evalpoly] [base:sum-static]: expected vs got, and every change against "
         "current main's v4", "",
         "v4+A3 = tripwire_v4.py (source as written) + evalpoly_sum.py (A3 rewrite, then svector_ctor.py: "
         "muladd_prepass.py, the v4 reader, A2; then A3's tags and G0); main v4 = tripwire_v4.py + svector_ctor.py "
         "(without A3, run now); frozen = a3prime/tripwire_a3.py + a3prime/reader (tree "
         "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad). Expectations: the A3 and gap toys from entry 20261211T092454Z; "
         "the A2, A1, A5 and A3' toys from their own entries / make_toys.py, unchanged. a3 = A3's state (inactive / "
         "refused / rewritten). Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_a3.py`.", ""]
    for w in SETS:
        manifest = json.loads((SETS[w] / "MANIFEST.json").read_text())["toys"]
        g3 = {x["id"]: x for x in res[("v4a3", w)]}
        pv = {x["id"]: x for x in res[("v4a2", w)]}
        fr = {x["id"]: x for x in res[("frozen", w)]}
        out_rows = []
        for t in manifest:
            g, p, f = g3[t["id"]], pv[t["id"]], fr[t["id"]]
            c = checks(t, g)
            if t["expected"].get("frozen") is not None:
                c["frozen"] = f["reader"] == t["expected"]["frozen"]
            out_rows.append({"id": t["id"], "entry": t.get("entry"), "expected": t["expected"], "v4a3": g,
                             "main_v4": p, "frozen": f, "checks": c, "pass": all(c.values())})
        rows[w] = out_rows
        L += [f"## {TITLE[w]}", "",
              "| toy | entry | expected | v4+A3 counted | v4+A3 tags | a2 | a3 | main v4 | frozen reader | pass |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for x in out_rows:
            e, g, p, f = x["expected"], x["v4a3"], x["main_v4"], x["frozen"]
            ex = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
            gc = g["counted"] + (f" ({g['counted_reason']})" if g["counted_reason"] else "")
            a2 = (g.get("a2") or "") + (": " + "; ".join(g["a2_failures"]) if g.get("a2_failures") else "")
            a3 = (g.get("a3") or "") + (" touched " + ",".join(k for k, v in g["a3_touched"].items() if v)
                                         if g.get("a3_touched") and any(g["a3_touched"].values()) else "")
            if g.get("a3_failures"):
                a3 += ": " + "; ".join(g["a3_failures"])
            if g.get("a3_left"):
                a3 += "; left: " + "; ".join(g["a3_left"])
            ok = "yes" if x["pass"] else "NO: " + ", ".join(k for k, v in x["checks"].items() if not v)
            L.append((f"| {x['id']} | {x['entry'] or ''} | {ex} | {gc} | {' '.join(g['counted_tags'])} | {a2} | {a3} | "
                      f"{p['counted']} | {f['reader']}" + (f" ({f['reader_reason']})" if f["reader_reason"] else "")
                      + f" | {ok} |").replace("\n", " "))
        n = sum(x["pass"] for x in out_rows)
        L += ["", f"{n} / {len(out_rows)} as expected.", ""]
        moved = [x for x in out_rows if _vr(x["v4a3"]) != _vr(x["main_v4"])]
        tagged = [x for x in out_rows if _vr(x["v4a3"]) == _vr(x["main_v4"])
                  and sorted(x["v4a3"]["counted_tags"]) != sorted(x["main_v4"]["counted_tags"])]
        L += [f"Verdict or reason different from main's v4: {len(moved)} of {len(out_rows)}; tags only: "
              f"{len(tagged)}.", ""]
        for x in moved:
            L.append(f"- {x['id']}: main {x['main_v4']['counted']} ({x['main_v4']['counted_reason']}) -> v4+A3 "
                     f"{x['v4a3']['counted']} ({x['v4a3']['counted_reason']})")
        for x in tagged:
            add = sorted(set(x["v4a3"]["counted_tags"]) - set(x["main_v4"]["counted_tags"]))
            rem = sorted(set(x["main_v4"]["counted_tags"]) - set(x["v4a3"]["counted_tags"]))
            L.append(f"- {x['id']} (tags only): {x['v4a3']['counted']}, added {add}" + (f", removed {rem}" if rem
                                                                                       else ""))
        if moved or tagged:
            L.append("")
    d = out / "a3"
    d.mkdir(parents=True, exist_ok=True)
    (d / "toys_a3.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    (d / "TOYS_A3.md").write_text("\n".join(L) + "\n")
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
