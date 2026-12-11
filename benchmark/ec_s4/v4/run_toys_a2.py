"""Reader v4 toys after A2 [ctor:SVector] (entry 20261211T073958Z, tag rule 20261211T074234Z): the A2 toys
(make_toys_a2.py) and the existing A1, A5 and A3' toys, each run three ways, each in its own subprocess:

  v4a2   = tripwire_v4 (source as written) + svector_ctor.check_key (A1 pre-pass, v4 reader, A2)
  v4     = tripwire_v4 + muladd_prepass.check_key (the previous v4 state, A1, without A2)
  frozen = a3prime/tripwire_a3 + a3prime/reader (tree 9f067313, the frozen reader)

    uv run python benchmark/ec_s4/v4/run_toys_a2.py [--out DIR]    # DIR/a2/TOYS_A2.md and DIR/a2/toys_a2.json
    uv run python benchmark/ec_s4/v4/run_toys_a2.py --one READER SET [MODULE_DIR]   (internal: JSON rows)

MODULE_DIR (internal, the mutation round): a directory holding a mutated svector_ctor.py used in place of this one.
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
SETS = {"a2": HERE / "toys" / "a2", "a1": HERE / "toys" / "a1", "a5": HERE / "toys" / "a5",
        "a3prime": EC / "reader" / "toys" / "a3prime"}
READERS = ("v4a2", "v4", "frozen")


def load(toy_dir: Path):
    src, ext = {}, {}
    for p in sorted(toy_dir.rglob("*.jl")):
        rel = str(p.relative_to(toy_dir))
        (ext if rel.startswith("ext/") else src)[rel] = p.read_text(encoding="utf-8")
    return src, ext


def run_one(TW, check, toy_dir: Path, t: dict, v4: bool) -> dict:
    src, ext = load(toy_dir / t["id"])
    k = t["key"]
    tw = TW.judge_package(src, ext)
    kw = {"claim": k.get("claim", "reals"), "ext": ext} if v4 else {}
    r = check(src, k["path"], k["system"], name=k["name"], reading=k["reading"], direction=k["direction"], **kw)
    got = TW.combine(tw, r)
    a2 = (r.get("certificate") or {}).get("a2") or {}
    return {"id": t["id"], "counted": got["verdict"], "counted_reason_code": got["reason_code"],
            "counted_reason": got["reason"], "counted_tags": got["tags"], "scope_line": got["scope_line"],
            "scope_assumptions": got["scope_assumptions"], "verdict_text": got["verdict_text"],
            "reader": r["verdict"], "reader_reason_code": r["certificate"].get("reason_code"),
            "reader_reason": r["reason"], "reader_tags": r["tags"],
            "a1": (r.get("a1") or {}).get("state"), "a2": (r.get("a2") or {}).get("state"),
            "a2_failures": [f"({x['cond']}) {x['why']}" + (f" at {x['where']}" if x["where"] else "")
                            for x in a2.get("failures") or []],
            "a2_fragment": a2.get("fragment"), "a2_g0": (r.get("a2") or {}).get("g0")}


def one(reader: str, which: str, module_dir: str | None = None):
    """Run in a fresh process: the chosen reader's modules only."""
    if reader == "frozen":
        sys.path.insert(0, str(EC / "a3prime"))
        import tripwire_a3 as TW  # noqa: PLC0415
        import ec_check as C  # noqa: PLC0415
        assert Path(C.__file__).resolve().parent == EC / "a3prime" / "reader", C.__file__
        check = C.check_key
    else:
        sys.path.insert(0, str(HERE))
        if module_dir:
            sys.path.insert(0, module_dir)
        import tripwire_v4 as TW  # noqa: PLC0415
        import muladd_prepass as P  # noqa: PLC0415
        assert Path(P.C.__file__).resolve().parent == HERE / "reader", P.C.__file__
        if reader == "v4a2":
            import svector_ctor as A  # noqa: PLC0415
            assert A.P is P
            assert module_dir is None or Path(A.__file__).resolve().parent == Path(module_dir).resolve()
            check = A.check_key
        else:
            check = P.check_key
    manifest = json.loads((SETS[which] / "MANIFEST.json").read_text())["toys"]
    print(json.dumps([run_one(TW, check, SETS[which], t, reader != "frozen") for t in manifest]))


def sub(reader, which, module_dir=None):
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", reader, which]
                        + ([str(module_dir)] if module_dir else []), capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


def checks(t, g):
    """The A1 run_toys_v4 checks (verdicts, reason codes, tags, absent tags, scope line and assumptions), the A2 state
    and the frozen reader's verdict when the manifest fixes them."""
    e = t["expected"]
    c = {
        "counted": g["counted"] == e["counted"],
        "counted_reason_code": e["counted_reason_code"] is None or g["counted_reason_code"] == e["counted_reason_code"],
        "reader": g["reader"] == e["reader"],
        "reader_reason_code": e["reader_reason_code"] is None or g["reader_reason_code"] == e["reader_reason_code"],
        "tags": set(e["tags"]) <= set(g["counted_tags"]),
        "scope_line": bool(g["scope_line"]) == e["scope_line"]
                      and (not e["scope_line"] or g["scope_line"] in g["verdict_text"]),
        "scope_assumptions": e.get("scope_assumptions") is None
                             or (g["scope_assumptions"] == e["scope_assumptions"]
                                 and all(f"; {x}" in g["verdict_text"] for x in e["scope_assumptions"])),
    }
    if "tags_absent" in e:
        c["tags_absent"] = not set(e["tags_absent"]) & set(g["counted_tags"])
    if e.get("a2") is not None:
        c["a2"] = g["a2"] == e["a2"]
    return c


def _vr(x):
    return (x["counted"], x["counted_reason"], x["reader"], x["reader_reason"])


def run_all(module_dir=None, readers=READERS, sets=tuple(SETS)):
    return {(rd, w): sub(rd, w, module_dir if rd == "v4a2" else None) for rd in readers for w in sets}


def main(out: Path) -> int:
    res = run_all()
    prev_file = json.loads((OUT / "toys.json").read_text())
    rows = {}
    L = ["# Reader v4 toys after A2 [ctor:SVector]: expected vs got, and every change against the previous v4 state",
         "",
         "v4+A2 = tripwire_v4.py (source as written) + svector_ctor.py (muladd_prepass.py, the v4 reader, then A2); "
         "previous v4 = tripwire_v4.py + muladd_prepass.py (the A1 state, run now; it equals out/toys.json as "
         "committed by the A1 step on every A1/A5/A3' toy where noted below); frozen = a3prime/tripwire_a3.py + "
         "a3prime/reader (tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad). Expectations: the A2 toys from entry "
         "20261211T073958Z (tag rule 20261211T074234Z); the A1, A5 and A3' toys from their own entries / "
         "make_toys.py, unchanged. a2 = A2's state (inactive / admitted / refused). Regenerate: "
         "`uv run python benchmark/ec_s4/v4/run_toys_a2.py`.", ""]
    title = {"a2": "A2 toys (entry 20261211T073958Z)", "a1": "A1 toys (entry 20261211T054301Z)",
             "a5": "A5 toys (entry 20261211T030746Z)", "a3prime": "A3' toys (37; expectations of make_toys.py)"}
    for w in SETS:
        manifest = json.loads((SETS[w] / "MANIFEST.json").read_text())["toys"]
        g4 = {x["id"]: x for x in res[("v4a2", w)]}
        pv = {x["id"]: x for x in res[("v4", w)]}
        fr = {x["id"]: x for x in res[("frozen", w)]}
        committed = {x["id"]: x["v4"] for x in prev_file.get(w, [])}
        out_rows = []
        for t in manifest:
            g, p, f = g4[t["id"]], pv[t["id"]], fr[t["id"]]
            c = checks(t, g)
            if t["expected"].get("frozen") is not None:
                c["frozen"] = f["reader"] == t["expected"]["frozen"]
            cm = committed.get(t["id"])
            out_rows.append({"id": t["id"], "entry": t.get("entry"), "expected": t["expected"], "v4a2": g,
                             "previous_v4": p, "frozen": f, "checks": c, "pass": all(c.values()),
                             "previous_equals_committed": None if cm is None else
                             (_vr(cm), sorted(cm["counted_tags"])) == (_vr(p), sorted(p["counted_tags"]))})
        rows[w] = out_rows
        L += [f"## {title[w]}", "",
              "| toy | entry | expected | v4+A2 counted | v4+A2 tags | a2 | previous v4 | frozen reader | pass |",
              "|---|---|---|---|---|---|---|---|---|"]
        for x in out_rows:
            e, g, p, f = x["expected"], x["v4a2"], x["previous_v4"], x["frozen"]
            ex = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
            gc = g["counted"] + (f" ({g['counted_reason']})" if g["counted_reason"] else "")
            a2 = (g.get("a2") or "") + (": " + "; ".join(g["a2_failures"]) if g.get("a2_failures") else "")
            ok = "yes" if x["pass"] else "NO: " + ", ".join(k for k, v in x["checks"].items() if not v)
            L.append(f"| {x['id']} | {x['entry'] or ''} | {ex} | {gc} | {' '.join(g['counted_tags'])} | {a2} | "
                     f"{p['counted']} | {f['reader']}" + (f" ({f['reader_reason']})" if f["reader_reason"] else "")
                     + f" | {ok} |".replace("\n", " "))
        n = sum(x["pass"] for x in out_rows)
        L += ["", f"{n} / {len(out_rows)} as expected.", ""]
        moved = [x for x in out_rows if _vr(x["v4a2"]) != _vr(x["previous_v4"])]
        tagged = [x for x in out_rows if _vr(x["v4a2"]) == _vr(x["previous_v4"])
                  and sorted(x["v4a2"]["counted_tags"]) != sorted(x["previous_v4"]["counted_tags"])]
        L += [f"Verdict or reason different from the previous v4 state: {len(moved)} of {len(out_rows)}; tags only: "
              f"{len(tagged)}.", ""]
        for x in moved:
            L.append(f"- {x['id']}: previous {_vr(x['previous_v4'])} -> v4+A2 {_vr(x['v4a2'])}")
        for x in tagged:
            add = sorted(set(x["v4a2"]["counted_tags"]) - set(x["previous_v4"]["counted_tags"]))
            rem = sorted(set(x["previous_v4"]["counted_tags"]) - set(x["v4a2"]["counted_tags"]))
            L.append(f"- {x['id']} (tags only): {x['v4a2']['counted']}, added {add}" + (f", removed {rem}" if rem
                                                                                       else ""))
        if moved or tagged:
            L.append("")
        if w != "a2":
            ne = [x["id"] for x in out_rows if x["previous_equals_committed"] is False]
            L += [f"Previous v4 (run now) equal to out/toys.json as committed by the A1 step: "
                  f"{len(out_rows) - len(ne)} of {len(out_rows)}" + (f"; differs: {ne}" if ne else "") + ".", ""]
    d = out / "a2"
    d.mkdir(parents=True, exist_ok=True)
    (d / "toys_a2.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    (d / "TOYS_A2.md").write_text("\n".join(L) + "\n")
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
