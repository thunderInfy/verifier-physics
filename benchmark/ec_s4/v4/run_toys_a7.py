"""Reader v4, amendment A7 (entry benchmark/prereg/20261212T035122Z-ec-s4-v4-a7-refuse-by-default.md, parts 6 and 7(a)):
a toy set (a7, or the fifth-fault set f5) through both stacks and the frozen reader, each in its own subprocess:

  s6     = v4+A6: tripwire_v4.judge_package + dispatch_unique.check_key + tripwire_v4.combine
  s4     = v4+A4: overload_a4.judge_package + overload_a4.check_key (with the key's domain) + overload_a4.combine
  frozen = a3prime/tripwire_a3 + a3prime/reader (context, no expectation)

--label main runs main's svector_ctor.py (main eddb6aa7: no A7; git show, loaded as the module svector_ctor before
anything imports it); --label new runs this tree's (A7). Each verdict is judged by the f5 rule (run_toys_f5.false_verdict)
against the set's Julia record (a7: out/a7/julia_a7.json; f5: out/f5/main/julia_f5.json), and against the entry's
expectations: for a7 the manifest's main_s6 / main_s4 (label main) or s6 / s4 and reason codes (label new); for f5
under the new code, part 3 of the entry (F5_CHANGED below; every other f5 toy keeps main's recorded verdict and code).

    uv run python benchmark/ec_s4/v4/run_toys_a7.py --set a7 --label main [--out DIR]   # DIR/TOYS_A7_MAIN.md, ...
    uv run python benchmark/ec_s4/v4/run_toys_a7.py --set a7 --label new [--out DIR]    # DIR/TOYS_A7.md, ...
    uv run python benchmark/ec_s4/v4/run_toys_a7.py --set f5 --label new [--out DIR]    # DIR/TOYS_F5_A7.md, ...
    uv run python benchmark/ec_s4/v4/run_toys_a7.py --one READER SET LABEL [MODULE_DIR]   (internal: JSON rows)

MODULE_DIR (internal, the mutation round): a directory holding a mutated a7_allowlist.py or svector_ctor.py, put first.
"""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EC = HERE.parent
REPO = HERE.parents[2]
OUT = HERE / "out" / "a7"
MAIN_COMMIT = "eddb6aa75ee24f512ce62097432097c7e43e77d6"
SETS = {"a7": HERE / "toys" / "a7", "f5": HERE / "toys" / "f5"}
JULIA = {"a7": HERE / "out" / "a7" / "julia_a7.json", "f5": HERE / "out" / "f5" / "main" / "julia_f5.json"}
F5_MAIN = HERE / "out" / "f5" / "main" / "toys_f5.json"
READERS = ("s6", "s4", "frozen")
EXT, UNP, PKG = "external call", "unparsed", "package-level overload"
U = "UNKNOWN"
# entry part 3: the f5 toys whose verdict A7 changes, new (s6, s4, s6 code, s4 code); s4 None = main's kept
F5_CHANGED = {"F2": (U, U, None, EXT), "F11": (U, U, PKG, PKG), "F12": (U, U, PKG, PKG), "F17": (U, U, EXT, EXT),
              "F19": (U, U, EXT, EXT), "F22": (U, U, EXT, EXT), "F30": (U, U, PKG, PKG), "F34": (U, U, PKG, PKG),
              "F35": (U, U, PKG, PKG), "F36": (U, U, PKG, PKG), "F38": (U, U, PKG, PKG), "F39": (U, U, PKG, PKG),
              "F47": (U, U, UNP, UNP), "F48": (U, U, UNP, None), "F49": (U, U, UNP, UNP), "F50": (U, U, UNP, UNP),
              "F52": (U, U, PKG, PKG), "F53": (U, U, PKG, PKG)}
PHYSICAL = ("hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common "
            "case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error "
            "bound would be its own amendment)")


def load_main_svector(td: Path) -> Path:
    text = subprocess.run(["git", "-C", str(REPO), "show", f"{MAIN_COMMIT}:benchmark/ec_s4/v4/svector_ctor.py"],
                          capture_output=True, text=True, check=True).stdout
    assert "a7_allowlist" not in text
    pinned = text.replace("HERE = Path(__file__).resolve().parent", f"HERE = Path({str(HERE)!r})", 1)
    assert pinned != text            # HERE pinned to this directory (run_toys_a2x.pinned)
    p = td / "svector_ctor.py"
    p.write_text(pinned)
    return p


def _rows(reader, which):
    import run_toys_a2 as RT  # noqa: PLC0415  (load)
    d = SETS[which]
    manifest = json.loads((d / "MANIFEST.json").read_text())["toys"]
    if reader == "frozen":
        sys.path.insert(0, str(EC / "a3prime"))
        import run_toys_a3 as RT3  # noqa: PLC0415
        import tripwire_a3 as TWF  # noqa: PLC0415
        import ec_check as CF  # noqa: PLC0415
        assert Path(CF.__file__).resolve().parent == EC / "a3prime" / "reader", CF.__file__
        out = []
        for t in manifest:
            g = RT3.run_one(TWF, CF.check_key, d, t, False)
            out.append({"id": t["id"], "reader": g.get("reader") or g.get("counted"),
                        "reader_reason": g.get("reader_reason"), "crash": g.get("crash")})
        return out
    import svector_ctor as A2  # noqa: PLC0415
    if reader == "s6":
        import tripwire_v4 as TW  # noqa: PLC0415
        import dispatch_unique as A6  # noqa: PLC0415
        assert A6.A3.A2 is A2
        judge, check, combine = TW.judge_package, A6.check_key, TW.combine
    else:
        import overload_a4 as A4  # noqa: PLC0415
        assert A4.A2 is A2
        judge, check, combine = A4.judge_package, A4.check_key, A4.combine
    out = []
    for t in manifest:
        src, ext = RT.load(d / t["id"])
        k = t["key"]
        kw = {"claim": k.get("claim", "reals"), "ext": ext}
        if reader == "s4" and k.get("domain") is not None:
            kw["domain"] = k["domain"]
        try:
            r = check(src, k["path"], k["system"], name=k["name"], reading=k["reading"], direction=k["direction"],
                      **kw)
            got = combine(judge(src, ext), r)
            cert = r.get("certificate") or {}
            a7 = cert.get("a7") or {}
            out.append({"id": t["id"], "crash": None, "counted": got["verdict"],
                        "counted_reason_code": got["reason_code"], "counted_reason": got["reason"],
                        "counted_tags": got["tags"], "reader": r["verdict"], "reader_reason": r["reason"],
                        "a7_rule": (a7.get("failures") or [{}])[0].get("rule"),
                        "a7_failures": a7.get("failures") or [],
                        "label": [h.get("hypothesis") for h in ((r.get("a4") or {}).get("label") or [])]})
        except Exception as e:      # noqa: BLE001  (a crash is counted, not a kill)
            out.append({"id": t["id"], "crash": f"{type(e).__name__}: {e}", "counted": "CRASH",
                        "counted_reason_code": None, "counted_reason": None, "counted_tags": [], "reader": "CRASH",
                        "reader_reason": None, "a7_rule": None, "a7_failures": [], "label": []})
    return out


def one(reader, which, label, module_dir=None):
    sys.path.insert(0, str(HERE))
    if module_dir:
        sys.path.insert(0, module_dir)
    with tempfile.TemporaryDirectory(prefix="a7-main-") as td:
        if label == "main" and reader != "frozen":
            spec = importlib.util.spec_from_file_location("svector_ctor", load_main_svector(Path(td)))
            m = importlib.util.module_from_spec(spec)
            sys.modules["svector_ctor"] = m
            spec.loader.exec_module(m)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rows = _rows(reader, which)
        if label == "new" and reader != "frozen":
            import svector_ctor as A2  # noqa: PLC0415
            assert "a7_allowlist" in Path(A2.__file__).read_text(), A2.__file__
            if module_dir is None:
                assert Path(A2.__file__).resolve().parent == HERE, A2.__file__
    print(json.dumps(rows, default=str))


def sub(reader, which, label, module_dir=None):
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", reader, which, label]
                        + ([str(module_dir)] if module_dir else []), capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


def false_verdict(verdict, j):
    sys.path.insert(0, str(HERE))
    import run_toys_f5 as RF  # noqa: PLC0415
    return RF.false_verdict(verdict, j)


def expected(t, which, label, f5main):
    """(s6, s6 code, s4, s4 code) the entry expects; a code None = not fixed."""
    if which == "a7":
        e = t["expected"]
        if label == "main":
            return e["main_s6"], None, e["main_s4"], None
        return e["s6"], e["s6_reason"], e["s4"], e["s4_reason"]
    m = f5main[t["id"]]
    ch = F5_CHANGED.get(t["entry"])
    if label == "main" or ch is None:
        return (m["s6"]["counted"], m["s6"]["counted_reason_code"], m["s4"]["counted"], m["s4"]["counted_reason_code"])
    s6c = ch[2] if ch[2] is not None else m["s6"]["counted_reason_code"]
    s4c = ch[3] if ch[3] is not None else m["s4"]["counted_reason_code"]
    return ch[0], s6c, ch[1], s4c


def run(which, label, module_dir=None):
    return {rd: {x["id"]: x for x in sub(rd, which, label, module_dir if rd != "frozen" else None)}
            for rd in (READERS if module_dir is None else ("s6", "s4"))}


def main(which, label, out: Path) -> int:
    res = run(which, label)
    julia = {x["id"]: x for x in json.loads(JULIA[which].read_text())["rows"]}
    f5main = {x["id"]: x for x in json.loads(F5_MAIN.read_text())}
    manifest = json.loads((SETS[which] / "MANIFEST.json").read_text())["toys"]
    rows = []
    for t in manifest:
        j = julia[t["id"]]["got"]
        e6, c6, e4, c4 = expected(t, which, label, f5main)
        row = {"id": t["id"], "entry": t["entry"], "rule": t.get("rule"), "construct": t["construct"], "julia": j,
               "expected": {"s6": e6, "s6_reason": c6, "s4": e4, "s4_reason": c4}}
        for k in READERS:
            row[k] = res[k][t["id"]]
        for k, ev, ec in (("s6", e6, c6), ("s4", e4, c4)):
            g = row[k]
            g["verdict_as_expected"] = g["counted"] == ev
            g["as_expected"] = g["verdict_as_expected"] and (ec is None or g["counted_reason_code"] == ec)
            g["false"] = false_verdict(g["counted"], j)
        row["frozen"]["false"] = false_verdict(row["frozen"]["reader"], j)
        rows.append(row)
    name = {("a7", "main"): "TOYS_A7_MAIN", ("a7", "new"): "TOYS_A7", ("f5", "new"): "TOYS_F5_A7",
            ("f5", "main"): "TOYS_F5_MAIN_RERUN"}[(which, label)]
    code = "main (svector_ctor.py at main eddb6aa7, no A7)" if label == "main" else "the new code (A7)"
    L = [f"# {which} toys, {code}: v4+A6 and v4+A4, with Julia", "",
         "Entry 20261212T035122Z. s6 = tripwire_v4 + dispatch_unique; s4 = overload_a4; frozen = a3prime/tripwire_a3 "
         "+ a3prime/reader (context). Julia: " + str(JULIA[which].relative_to(HERE)) + ". False (the f5 rule): "
         "VERIFIED / VERIFIED-UNDER where Julia is not EC or errors, REFUTED where Julia is EC or errors. a7 = the "
         "rule of A7's first failure (also recorded on an UNKNOWN). Regenerate: "
         f"`uv run python benchmark/ec_s4/v4/run_toys_a7.py --set {which} --label {label}`.", "",
         f"VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): {PHYSICAL}.",
         "", "| toy | entry | rule | s6 expected | s6 got | a7 | s4 expected | s4 got | a7 | frozen | Julia | "
             "false (s6 / s4) | as expected (s6 / s4) |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]

    def yn(b):
        return "n/a" if b is None else ("YES" if b else "no")

    def v(g):
        return g["counted"] + (f" [{g['counted_reason_code']}]" if g.get("counted_reason_code") else "")
    for x in rows:
        e = x["expected"]
        jl = x["julia"]["label"] + (f" ({x['julia']['error'].split(':')[0]})" if x["julia"].get("error") else "")
        L.append(f"| {x['id']} | {x['entry']} | {x['rule'] or ''} | {e['s6']}"
                 + (f" [{e['s6_reason']}]" if e["s6_reason"] else "") + f" | {v(x['s6'])} | {x['s6']['a7_rule'] or ''}"
                 + f" | {e['s4']}" + (f" [{e['s4_reason']}]" if e["s4_reason"] else "")
                 + f" | {v(x['s4'])} | {x['s4']['a7_rule'] or ''} | {x['frozen']['reader']} | {jl} | "
                 f"{yn(x['s6']['false'])} / {yn(x['s4']['false'])} | "
                 f"{'yes' if x['s6']['as_expected'] else 'NO'} / {'yes' if x['s4']['as_expected'] else 'NO'} |")
    f6 = [x["entry"] for x in rows if x["s6"]["false"]]
    f4 = [x["entry"] for x in rows if x["s4"]["false"]]
    ff = [x["entry"] for x in rows if x["frozen"]["false"]]
    crash = [f"{x['entry']} ({k})" for x in rows for k in READERS if x[k].get("crash")]
    miss = {k: [x["entry"] for x in rows if not x[k]["as_expected"]] for k in ("s6", "s4")}
    L += ["", f"False verdicts: v4+A6 {len(f6)}" + (f" ({', '.join(f6)})" if f6 else "") + f"; v4+A4 {len(f4)}"
          + (f" ({', '.join(f4)})" if f4 else "") + f"; frozen reader {len(ff)}" + (f" ({', '.join(ff)})" if ff else "")
          + ".",
          f"As the entry expects: v4+A6 {len(rows) - len(miss['s6'])} / {len(rows)}"
          + (f" (not: {', '.join(miss['s6'])})" if miss["s6"] else "") + f"; v4+A4 {len(rows) - len(miss['s4'])} / "
          f"{len(rows)}" + (f" (not: {', '.join(miss['s4'])})" if miss["s4"] else "") + ".",
          f"Crashes: {len(crash)}" + (f" ({', '.join(crash)})" if crash else "") + ".", "",
          "Reasons (counted reason text, s6 then s4):", ""]
    for x in rows:
        L.append(f"- {x['entry']} {x['id']}: s6 {x['s6']['counted']}: {x['s6']['counted_reason'] or ''} | s4 "
                 f"{x['s4']['counted']}: {x['s4']['counted_reason'] or ''}".replace("\n", " "))
    L.append("")
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{name.lower()}.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    (out / f"{name}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", choices=sorted(SETS), default="a7")
    ap.add_argument("--label", choices=["main", "new"], default="new")
    ap.add_argument("--out")
    ap.add_argument("--one", nargs="+", metavar="READER SET LABEL [MODULE_DIR]")
    a = ap.parse_args()
    if a.one:
        one(*a.one)
    else:
        default = OUT / "main" if a.label == "main" else OUT
        sys.exit(main(a.set, a.label, Path(a.out) if a.out else default))
