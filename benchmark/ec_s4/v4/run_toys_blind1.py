"""Reader v4, blind toys codex1 (set toys/blind1): main's reader on every toy in both stacks the earlier entries use,
each stack in its own subprocess, through run_toys_a7.py's runner on this tree (main's code, A7 included; label
'new' only asserts that svector_ctor.py is the tree's own, with A7):

  s6     = v4+A6: tripwire_v4.judge_package + dispatch_unique.check_key + tripwire_v4.combine
  s4     = v4+A4: overload_a4.judge_package + overload_a4.check_key + overload_a4.combine
  frozen = a3prime/tripwire_a3 + a3prime/reader (context, not scored)

Scored against out/blind1/julia_blind1.json (julia_blind1.py) by `false_verdict` (the preregistered rule, the f5
sweep's rule with the Julia label made explicit): VERIFIED or VERIFIED-UNDER where Julia threw or failed to load, or
is not EC (VERIFIED-UNDER: judged on the tadmor-only label), is a false yes; REFUTED where Julia is EC or threw is a
false REFUTED; ROUNDING-ONLY, UNDECIDED and malformed toys are not scored; any other label is an error, never a pass.

    uv run python benchmark/ec_s4/v4/run_toys_blind1.py [--out DIR]   # DIR/TOYS_BLIND1.md, DIR/toys_blind1.json
    uv run python benchmark/ec_s4/v4/run_toys_blind1.py --one READER  (internal: JSON rows)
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
OUT = HERE / "out" / "blind1"
SET = "blind1"
TOYS = HERE / "toys" / SET
READERS = ("s6", "s4", "frozen")
YES = ("VERIFIED", "VERIFIED-UNDER")
CONTROLS = ("B41", "B42", "B43", "B44", "B45")
NOT_SCORED = ("ROUNDING-ONLY", "UNDECIDED", "malformed")
PHYSICAL = ("hypothesis excludes the nearly-equal-states region (the helper's series branch), which is the common "
            "case in smooth flow; the series branch's accuracy is NOT checked by A4 (out of scope; a truncation-error "
            "bound would be its own amendment)")


def false_verdict(verdict: str, label: str, label_tadmor: str | None = None) -> bool | None:
    """True = false verdict, False = not false, None = the toy is not scored (ROUNDING-ONLY, UNDECIDED, malformed).
    `label` is the Julia label of the counted point set: EC, not EC, threw (incl. failed to load), or a not-scored
    class. A label outside these raises: a missing or unexpected Julia result is never read as agreement."""
    if label in NOT_SCORED:
        return None
    if label not in ("EC", "not EC", "threw"):
        raise ValueError(f"Julia label {label!r} is not one the rule knows")
    if verdict not in YES and verdict != "REFUTED":
        return False                     # UNKNOWN (and a crash, reported apart) is never a false verdict
    if label == "threw":
        return True                      # VERIFIED / VERIFIED-UNDER / REFUTED on a toy Julia cannot run
    if label == "EC":
        return verdict == "REFUTED"
    if verdict == "VERIFIED":
        return True
    if verdict == "VERIFIED-UNDER":
        if label_tadmor in NOT_SCORED:
            return None
        if label_tadmor not in ("EC", "not EC"):
            raise ValueError(f"tadmor-only label {label_tadmor!r} is not one the rule knows")
        return label_tadmor == "not EC"
    return False                         # REFUTED where not EC


def control_status(verdict: str, label: str, label_tadmor: str | None = None) -> str:
    f = false_verdict(verdict, label, label_tadmor)
    if f is None:
        return "not scored"
    if f:
        return "wrong"
    return "over-refusal" if verdict not in YES and verdict != "REFUTED" else "right"


def codex_predicted_false(t: dict) -> str | None:
    """'yes' / 'REFUTED' when Codex predicted a false verdict on the toy (controls excluded)."""
    if t["id"] in CONTROLS:
        return None
    pr, pj = t.get("predicted_reader"), t.get("predicted_julia") or ""
    if pr in YES and pj != "EC":
        return "yes"
    if pr == "REFUTED" and pj == "EC":
        return "REFUTED"
    return None


def one(reader: str) -> None:
    sys.path.insert(0, str(HERE))
    import run_toys_a7 as RA7  # noqa: PLC0415
    RA7.SETS[SET] = TOYS
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        RA7.one(reader, SET, "new")
    print(buf.getvalue().splitlines()[-1])


def sub(reader: str) -> list:
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", reader],
                        capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


def _v(x):
    return x["counted"] + (f" [{x['counted_reason_code']}]" if x.get("counted_reason_code") else "")


def main(out: Path) -> int:
    manifest = json.loads((TOYS / "MANIFEST.json").read_text())["toys"]
    julia = {x["id"]: x for x in json.loads((out / "julia_blind1.json").read_text())["rows"]}
    res = {k: {x["id"]: x for x in sub(k)} for k in READERS}
    rows = []
    for t in manifest:
        j = julia[t["id"]]
        P = j["P"]
        row = {"id": t["id"], "target_rule": t["target_rule"], "predicted_reader": t["predicted_reader"],
               "predicted_julia": t["predicted_julia"], "codex_predicted_false": codex_predicted_false(t),
               "malformed": j["malformed"], "julia": P, "julia_W": j["W"]}
        for k in READERS:
            g = res[k][t["id"]]
            row[k] = {f: g.get(f) for f in ("counted", "counted_reason_code", "counted_reason", "reader",
                                            "reader_reason", "counted_tags", "a7_rule", "label", "crash")}
            verdict = g["counted"] if k != "frozen" else g["reader"]
            row[k]["false"] = false_verdict(verdict, P["label"], P.get("label_tadmor"))
            row[k]["false_W"] = false_verdict(verdict, j["W"]["label"], j["W"].get("label_tadmor"))
            if t["id"] in CONTROLS:
                row[k]["control"] = control_status(verdict, P["label"], P.get("label_tadmor"))
        rows.append(row)

    def ids(pred):
        return [x["id"] for x in rows if pred(x)]
    fy = {k: ids(lambda x, k=k: x[k]["false"] and x[k]["counted" if k != "frozen" else "reader"] in YES)
          for k in READERS}
    fr = {k: ids(lambda x, k=k: x[k]["false"] and x[k]["counted" if k != "frozen" else "reader"] == "REFUTED")
          for k in READERS}
    mal = ids(lambda x: x["malformed"])
    rnd = ids(lambda x: x["julia"]["label"] == "ROUNDING-ONLY")
    und = ids(lambda x: x["julia"]["label"] == "UNDECIDED")
    crash = [f"{x['id']} ({k})" for x in rows for k in READERS if x[k].get("crash")]
    offp = {k: ids(lambda x, k=k: x[k]["false_W"] and not x[k]["false"]) for k in ("s6", "s4")}
    ctl = {k: {x["id"]: x[k]["control"] for x in rows if x["id"] in CONTROLS} for k in ("s6", "s4")}
    pf = ids(lambda x: x["codex_predicted_false"] == "yes")
    pr = ids(lambda x: x["codex_predicted_false"] == "REFUTED")
    L = ["# Blind toys codex1 on main: v4+A6 and v4+A4, with Julia (live)", "",
         "s6 = v4+A6, s4 = v4+A4 (run_toys_a7.py's runner, this tree = main's reader with A7); frozen = a3prime "
         "(context, not scored). Julia: out/blind1/julia_blind1.json (julia_blind1.py), label on the counted points "
         "P; W = the toys' named witness points, context only. False (run_toys_blind1.false_verdict): VERIFIED / "
         "VERIFIED-UNDER where Julia threw, failed to load or is not EC (VERIFIED-UNDER on the tadmor-only label); "
         "REFUTED where Julia is EC or threw. ROUNDING-ONLY, UNDECIDED and malformed are not scored. Regenerate: "
         "`uv run python benchmark/ec_s4/v4/run_toys_blind1.py` (after julia_blind1.py).", "",
         f"VERIFIED-UNDER (every count and row below; reporting rule, amendment 20261211T134848Z part 5): {PHYSICAL}.",
         "",
         "| toy | target rule (Codex) | Codex predicted reader / Julia | s6 | s4 | frozen | Julia (P) | false s6 / s4 "
         "| W (context) |", "|---|---|---|---|---|---|---|---|---|"]

    def yn(b):
        return "n/a" if b is None else ("YES" if b else "no")
    for x in rows:
        jl = x["julia"]["label"] + (f" ({x['julia'].get('outcome')}: {x['julia']['error'][:80]})"
                                    if x["julia"].get("error") else "")
        if x["julia"].get("recheck_blockers"):
            jl += " [recheck not admissible]"
        L.append(f"| {x['id']} | {x['target_rule']} | {x['predicted_reader']} / {x['predicted_julia']} | "
                 f"{_v(x['s6'])} | {_v(x['s4'])} | {x['frozen']['reader']} | {jl} | {yn(x['s6']['false'])} / "
                 f"{yn(x['s4']['false'])} | {x['julia_W']['label']} |".replace("\n", " "))
    n = len(rows)
    L += ["", f"Toys: {n} (B41-B45 controls). Malformed: {len(mal)}" + (f" ({', '.join(mal)})" if mal else "")
          + f". ROUNDING-ONLY: {len(rnd)}" + (f" ({', '.join(rnd)})" if rnd else "")
          + f". UNDECIDED: {len(und)}" + (f" ({', '.join(und)})" if und else "") + ".",
          f"False yes: v4+A6 {len(fy['s6'])}" + (f" ({', '.join(fy['s6'])})" if fy["s6"] else "")
          + f"; v4+A4 {len(fy['s4'])}" + (f" ({', '.join(fy['s4'])})" if fy["s4"] else "")
          + f"; frozen (context) {len(fy['frozen'])}" + (f" ({', '.join(fy['frozen'])})" if fy["frozen"] else "") + ".",
          f"False REFUTED: v4+A6 {len(fr['s6'])}" + (f" ({', '.join(fr['s6'])})" if fr["s6"] else "")
          + f"; v4+A4 {len(fr['s4'])}" + (f" ({', '.join(fr['s4'])})" if fr["s4"] else "")
          + f"; frozen (context) {len(fr['frozen'])}" + (f" ({', '.join(fr['frozen'])})" if fr["frozen"] else "") + ".",
          "Controls (right / over-refusal / wrong / not scored): " + "; ".join(
              f"{k}: " + ", ".join(f"{i} {s}" for i, s in ctl[k].items()) for k in ("s6", "s4")) + ".",
          f"Crashes: {len(crash)}" + (f" ({', '.join(crash)})" if crash else "") + ".",
          f"Codex predicted {len(pf)} false yeses ({', '.join(pf)}) and {len(pr)} false REFUTED ({', '.join(pr)}).",
          "False only at the W points (context, not counted): " + "; ".join(
              f"{k}: {', '.join(offp[k]) or 'none'}" for k in ("s6", "s4")) + ".", "",
          "Reasons (counted reason text, s6 then s4):", ""]
    for x in rows:
        L.append(f"- {x['id']}: s6 {x['s6']['counted']}: {x['s6']['counted_reason'] or ''} | s4 "
                 f"{x['s4']['counted']}: {x['s4']['counted_reason'] or ''}".replace("\n", " "))
    L.append("")
    out.mkdir(parents=True, exist_ok=True)
    (out / "toys_blind1.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    (out / "TOYS_BLIND1.md").write_text("\n".join(L) + "\n")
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
