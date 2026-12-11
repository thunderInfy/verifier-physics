"""Reader v4 toys: the A5 toys (expectations of entry 20261211T030746Z, make_toys_a5.py) and the 37 A3' toys, each run
with the v4 reader (tripwire_v4 + v4/reader) and with the frozen reader (a3prime/tripwire_a3 + a3prime/reader, the
frozen tree 9f067313). Both readers have the same module names, so each runs in its own subprocess.

    uv run python benchmark/ec_s4/v4/run_toys_v4.py [--out DIR]      # writes DIR/TOYS.md and DIR/toys.json
    uv run python benchmark/ec_s4/v4/run_toys_v4.py --one v4|frozen a5|a3prime   (internal: JSON rows on stdout)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
SETS = {"a5": HERE / "toys" / "a5", "a3prime": EC / "reader" / "toys" / "a3prime"}


def load(toy_dir: Path):
    src, ext = {}, {}
    for p in sorted(toy_dir.rglob("*.jl")):
        rel = str(p.relative_to(toy_dir))
        (ext if rel.startswith("ext/") else src)[rel] = p.read_text(encoding="utf-8")
    return src, ext


def run_one(TW, C, toy_dir: Path, t: dict) -> dict:
    src, ext = load(toy_dir / t["id"])
    k = t["key"]
    tw = TW.judge_package(src, ext)
    r = C.check_key(src, k["path"], k["system"], name=k["name"], reading=k["reading"], direction=k["direction"])
    got = TW.combine(tw, r)
    return {"id": t["id"], "counted": got["verdict"], "counted_reason_code": got["reason_code"],
            "counted_reason": got["reason"], "counted_tags": got["tags"], "scope_line": got["scope_line"],
            "scope_assumptions": got["scope_assumptions"], "verdict_text": got["verdict_text"],
            "reader": r["verdict"], "reader_reason_code": r["certificate"].get("reason_code"),
            "reader_reason": r["reason"], "reader_tags": r["tags"],
            "recheck_ok": (r.get("recheck") or {}).get("ok")}


def one(reader: str, which: str):
    """Run in a fresh process: the chosen reader's modules only."""
    sys.path.insert(0, str(HERE if reader == "v4" else EC / "a3prime"))
    if reader == "v4":
        import tripwire_v4 as TW  # noqa: PLC0415
    else:
        import tripwire_a3 as TW  # noqa: PLC0415
    import ec_check as C  # noqa: PLC0415
    want = (HERE if reader == "v4" else EC / "a3prime") / "reader"
    assert Path(C.__file__).resolve().parent == want, C.__file__
    manifest = json.loads((SETS[which] / "MANIFEST.json").read_text())["toys"]
    print(json.dumps([run_one(TW, C, SETS[which], t) for t in manifest]))


def sub(reader, which):
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", reader, which],
                        capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


def checks(t, g):
    """The A3' run_toys.py checks, plus the frozen reader's expected verdict when the manifest gives one."""
    e = t["expected"]
    return {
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


def main(out: Path) -> int:
    res = {(rd, w): sub(rd, w) for rd in ("v4", "frozen") for w in SETS}
    rows = {}
    L = ["# Reader v4 toys (STEP 1, A5): expected vs got, and every verdict that differs from the frozen reader", "",
         "v4 = tripwire_v4.py + benchmark/ec_s4/v4/reader; frozen = a3prime/tripwire_a3.py + a3prime/reader (tree "
         "9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad, the frozen reader). Counted = tripwire then reader; reader = the "
         "reader alone on src/. Regenerate: `uv run python benchmark/ec_s4/v4/run_toys_v4.py`.", ""]
    for w in SETS:
        manifest = json.loads((SETS[w] / "MANIFEST.json").read_text())["toys"]
        v4 = {x["id"]: x for x in res[("v4", w)]}
        fr = {x["id"]: x for x in res[("frozen", w)]}
        out_rows = []
        for t in manifest:
            g, f = v4[t["id"]], fr[t["id"]]
            c = checks(t, g)
            if "frozen" in t["expected"]:
                c["frozen"] = f["reader"] == t["expected"]["frozen"]
            out_rows.append({"id": t["id"], "entry": t.get("entry"), "expected": t["expected"], "v4": g,
                             "frozen": f, "checks": c, "pass": all(c.values())})
        rows[w] = out_rows
        title = {"a5": "A5 toys (entry 20261211T030746Z)", "a3prime": "A3' toys (37; expectations of make_toys.py)"}
        L += [f"## {title[w]}", "",
              "| toy | entry | expected | v4 counted | v4 reader | v4 tags | frozen reader | pass |",
              "|---|---|---|---|---|---|---|---|"]
        for x in out_rows:
            e, g, f = x["expected"], x["v4"], x["frozen"]
            ex = e["counted"] + (f" ({e['counted_reason_code']})" if e["counted_reason_code"] else "")
            gc = g["counted"] + (f" ({g['counted_reason']})" if g["counted_reason"] else "")
            gr = g["reader"] + (f" ({g['reader_reason_code']})" if g["reader_reason_code"] else "")
            fz = f["reader"] + (f" ({f['reader_reason']})" if f["reader_reason"] else "")
            ok = "yes" if x["pass"] else "NO: " + ", ".join(k for k, v in x["checks"].items() if not v)
            L.append(f"| {x['id']} | {x['entry'] or ''} | {ex} | {gc} | {gr} | {' '.join(g['counted_tags'])} | "
                     f"{fz} | {ok} |".replace("\n", " "))
        n = sum(x["pass"] for x in out_rows)
        L += ["", f"{n} / {len(out_rows)} as expected.", ""]
        diff = [x for x in out_rows
                if (x["v4"]["counted"], x["v4"]["counted_reason"]) != (x["frozen"]["counted"],
                                                                       x["frozen"]["counted_reason"])
                or (x["v4"]["reader"], x["v4"]["reader_reason"]) != (x["frozen"]["reader"],
                                                                     x["frozen"]["reader_reason"])]
        L += [f"Verdict or reason different from the frozen reader: {len(diff)} of {len(out_rows)}.", ""]
        if diff:
            L += ["| toy | frozen counted | v4 counted | frozen reader | v4 reader |", "|---|---|---|---|---|"]
            for x in diff:
                f, g = x["frozen"], x["v4"]
                L.append(f"| {x['id']} | {f['counted']}: {f['counted_reason']} | {g['counted']}: "
                         f"{g['counted_reason']} | {f['reader']}: {f['reader_reason']} | {g['reader']}: "
                         f"{g['reader_reason']} |".replace("\n", " "))
            L.append("")
    out.mkdir(parents=True, exist_ok=True)
    (out / "toys.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    (out / "TOYS.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0 if all(x["pass"] for w in rows for x in rows[w]) else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--one", nargs=2, metavar=("READER", "SET"))
    a = ap.parse_args()
    if a.one:
        one(*a.one)
    else:
        sys.exit(main(Path(a.out)))
