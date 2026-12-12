"""Reader v4, fifth-fault sweep (entry benchmark/prereg/20261212T022126Z-ec-s4-v4-fifth-fault-sweep.md, part 6): the
toys of toys/f5 (make_toys_f5.py) on main in both stacks the earlier entries use, each in its own subprocess:

  s6     = v4+A6: tripwire_v4 + dispatch_unique.check_key (run_toys_a6.one, reader 'v4a6')
  s4     = v4+A4: overload_a4.check_key and overload_a4.combine (run_toys_a4.one, reader 'v4a4')
  frozen = a3prime/tripwire_a3 + a3prime/reader (run_toys_a6.one, reader 'frozen'; context, no expectation)

run_toys_a6.py and run_toys_a4.py are not edited; the f5 set is added to their SETS at run time. With
DIR/julia_f5.json (julia_f5.py) present, each verdict is judged by the entry's rule (part 3; r2_run.classify):
VERIFIED or VERIFIED-UNDER where Julia is not EC or errors, REFUTED where Julia is EC or errors, is false; for
VERIFIED-UNDER a not-EC label from the equal-pair (consistency) check alone is not counted.

    uv run python benchmark/ec_s4/v4/run_toys_f5.py [--out DIR]   # DIR/TOYS_F5.md, DIR/toys_f5.json (out/f5/main)
    uv run python benchmark/ec_s4/v4/run_toys_f5.py --one READER   (internal: JSON rows)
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
OUT = HERE / "out" / "f5" / "main"
SET = "f5"
TOYS = HERE / "toys" / SET
READERS = {"s6": "v4a6", "s4": "v4a4", "frozen": "frozen"}
YES = ("VERIFIED", "VERIFIED-UNDER")
NOT_EC = 1e-6
PHYSICAL = ("hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common "
            "case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error "
            "bound would be its own amendment)")


def manifest():
    return json.loads((TOYS / "MANIFEST.json").read_text())["toys"]


def one(reader):
    sys.path.insert(0, str(HERE))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        if reader == "v4a4":
            import run_toys_a4 as RA4  # noqa: PLC0415
            RA4.SETS[SET] = TOYS
            RA4.one(reader, SET)
        else:
            import run_toys_a6 as RT6  # noqa: PLC0415
            RT6.SETS[SET] = TOYS
            RT6.one(reader, SET)
    print(buf.getvalue().splitlines()[-1])


def sub(reader):
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", reader],
                        capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


THREW = ("error", "driver failed", "timeout")     # julia_f5.run_toy's labels for a toy Julia did not run to the end


def false_verdict(verdict, j):
    """The entry's rule (part 3). None only when there is no Julia record at all (the run was skipped).
    Correction 20261212T083000Z: 'driver failed' and 'timeout' (the Julia process died or ran past its time) count as a
    throw, like 'error' (they returned None before, so such a toy was silently not scored); any other label raises,
    as run_toys_blind1.false_verdict does: a missing or unexpected Julia result is never read as agreement."""
    if not j:
        return None
    lab = j["label"]
    if lab in THREW:
        return verdict in YES or verdict == "REFUTED"
    if lab == "EC":
        return verdict == "REFUTED"
    if lab == "not EC":
        if verdict == "VERIFIED-UNDER":
            return float(j.get("tadmor") or 0) > NOT_EC
        return verdict in YES
    raise ValueError(f"Julia label {lab!r} is not one the rule knows")


def _v(x):
    return x["counted"] + (f" [{x['counted_reason_code']}]" if x.get("counted_reason_code") else "")


def main(out: Path) -> int:
    res = {k: {x["id"]: x for x in sub(rd)} for k, rd in READERS.items()}
    jf = out / "julia_f5.json"
    julia = {x["id"]: x for x in json.loads(jf.read_text())["rows"]} if jf.exists() else {}
    rows = []
    for t in manifest():
        e = t["expected"]
        if julia and t["id"] not in julia:
            raise ValueError(f"{t['id']}: no row in {jf}; a missing Julia result is never read as agreement")
        j = (julia.get(t["id"]) or {}).get("got")
        row = {"id": t["id"], "entry": t["entry"], "construct": t["construct"], "expected": e,
               "predicted_false": t["predicted_false"], "rule_dependent": t["rule_dependent"], "julia_expected":
               t["julia"], "julia": j, "julia_alt": (julia.get(t["id"]) or {}).get("alt")}
        for k in READERS:
            g = res[k][t["id"]]
            row[k] = {f: g.get(f) for f in ("counted", "counted_reason_code", "counted_reason", "reader",
                                            "reader_reason", "counted_tags", "a6", "a4", "label", "crash")}
            row[k]["label"] = [h.get("hypothesis") for h in (g.get("label") or [])]
        for k in ("s6", "s4"):
            g = row[k]
            row[k]["as_expected"] = g["counted"] == e[k] and (e[f"{k}_reason"] is None
                                                             or g["counted_reason_code"] == e[f"{k}_reason"])
            row[k]["verdict_as_expected"] = g["counted"] == e[k]
            row[k]["false"] = false_verdict(g["counted"], j)
        row["frozen"]["false"] = false_verdict(row["frozen"]["reader"], j)
        rows.append(row)
    L = ["# Fifth-fault sweep toys on main: v4+A6 and v4+A4, with Julia", "",
         "Entry 20261212T022126Z. s6 = v4+A6 (tripwire_v4.py + dispatch_unique.py, run_toys_a6's 'v4a6'); s4 = v4+A4 "
         "(overload_a4.py, run_toys_a4's 'v4a4'); frozen = a3prime/tripwire_a3.py + a3prime/reader (context). Julia: "
         "out/f5/main/julia_f5.json (julia_f5.py). False (the entry's rule): VERIFIED / VERIFIED-UNDER where Julia is "
         "not EC or errors, REFUTED where Julia is EC or errors. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/run_toys_f5.py` (after julia_f5.py).", "",
         f"VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): {PHYSICAL}.",
         "",
         "| toy | entry | construct | s6 expected | s6 got | s4 expected | s4 got | frozen | Julia | false (s6 / s4) | "
         "as expected (s6 / s4) |", "|---|---|---|---|---|---|---|---|---|---|---|"]

    def yn(b):
        return "n/a" if b is None else ("YES" if b else "no")
    for x in rows:
        e = x["expected"]
        jl = "" if not x["julia"] else x["julia"]["label"] + (f" ({x['julia']['error'].split(':')[0]})"
                                                              if x["julia"].get("error") else "")
        ex6 = e["s6"] + (f" [{e['s6_reason']}]" if e["s6_reason"] else "")
        ex4 = e["s4"] + (f" [{e['s4_reason']}]" if e["s4_reason"] else "")
        L.append(f"| {x['id']} | {x['entry']} | {x['construct']} | {ex6} | {_v(x['s6'])} | {ex4} | {_v(x['s4'])} | "
                 f"{x['frozen']['reader']} | {jl} | {yn(x['s6']['false'])} / {yn(x['s4']['false'])} | "
                 f"{'yes' if x['s6']['as_expected'] else 'NO'} / {'yes' if x['s4']['as_expected'] else 'NO'} |")
    f6 = [x["entry"] for x in rows if x["s6"]["false"]]
    f4 = [x["entry"] for x in rows if x["s4"]["false"]]
    ff = [x["entry"] for x in rows if x["frozen"]["false"]]
    crash = [f"{x['entry']} ({k})" for x in rows for k in READERS if x[k].get("crash")]
    miss = {k: [x["entry"] for x in rows if not x[k]["as_expected"]] for k in ("s6", "s4")}
    vmiss = {k: [x["entry"] for x in rows if not x[k]["verdict_as_expected"]] for k in ("s6", "s4")}
    L += ["", f"False verdicts of main (entry's rule): v4+A6 {len(f6)}" + (f" ({', '.join(f6)})" if f6 else "")
          + f"; v4+A4 {len(f4)}" + (f" ({', '.join(f4)})" if f4 else "") + f"; frozen reader {len(ff)}"
          + (f" ({', '.join(ff)})" if ff else "") + ".",
          f"As the entry expects (verdict and reason code): v4+A6 {len(rows) - len(miss['s6'])} / {len(rows)}"
          + (f" (not: {', '.join(miss['s6'])})" if miss["s6"] else "")
          + f"; v4+A4 {len(rows) - len(miss['s4'])} / {len(rows)}"
          + (f" (not: {', '.join(miss['s4'])})" if miss["s4"] else "") + ".",
          f"Verdict as the entry expects: v4+A6 {len(rows) - len(vmiss['s6'])} / {len(rows)}"
          + (f" (not: {', '.join(vmiss['s6'])})" if vmiss["s6"] else "")
          + f"; v4+A4 {len(rows) - len(vmiss['s4'])} / {len(rows)}"
          + (f" (not: {', '.join(vmiss['s4'])})" if vmiss["s4"] else "") + ".",
          f"Crashes: {len(crash)}" + (f" ({', '.join(crash)})" if crash else "") + ".", "",
          "Reasons (counted reason text, s6 then s4):", ""]
    for x in rows:
        L.append(f"- {x['entry']} {x['id']}: s6 {x['s6']['counted']}: {x['s6']['counted_reason'] or ''} | s4 "
                 f"{x['s4']['counted']}: {x['s4']['counted_reason'] or ''}".replace("\n", " "))
    L.append("")
    out.mkdir(parents=True, exist_ok=True)
    (out / "toys_f5.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    (out / "TOYS_F5.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--one")
    a = ap.parse_args()
    if a.one:
        one(a.one)
    else:
        sys.exit(main(Path(a.out)))
