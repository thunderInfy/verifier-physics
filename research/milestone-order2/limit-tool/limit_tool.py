"""Limiter in, exact step limit and Lean proof out:

    python limit_tool.py input.json --out DIR [--no-lean] [--summary FILE]

DIR gets one Lean file per limiter and results.json. FILE gets a short record: status, limit,
time and file hashes. The status of a limiter is one of

    PROVED             Lean accepted the file, every theorem uses standard axioms only, and check_definition.py agreed:
                       `phi` is the limiter of the input, and the theorems on range and total variation say what the
                       report says
    FOUND, NOT PROVED  the search has the exact limit, but one of these did not happen
    REFUSED            the input is not a limiter this tool handles; the reason is given
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True

import check_definition
from limit_certs import NoCertificate
from limit_lean import AXIOMS, FORBIDDEN, HERE, LEAN, Lean, NoLean, base_hashes, read_axioms, sha256
from limit_search import Refused, describe, read_file, search
from limit_write import Writer, lean_name

PROVED, FOUND, REFUSED = "PROVED", "FOUND, NOT PROVED", "REFUSED"
SOURCES = ("limit_tool.py", "limit_search.py", "limit_poly.py", "limit_certs.py", "limit_write.py", "limit_lean.py",
           "check_definition.py")


def claims(limit, tv_case):
    """What the theorems say, in words. check_definition.py writes the statement for the same case."""
    C = limit.get("value") or "C*"
    tv = (f"total variation never grows exactly for lam <= {C}" if tv_case == "iff" else
          f"total variation: kept up to 7/8, fails above {C}, open between")
    return {"range": f"the step keeps the range exactly for lam <= {C}", "total_variation": tv,
            "entropy_fix": "all of it with and without the entropy fix"}


def lean_verdict(writer, path, lean, seconds):
    """Run Lean on a generated file: (the reason it is not proved or None, facts for the report)."""
    text = path.read_text()
    if FORBIDDEN.search(text):
        return f"the file contains {FORBIDDEN.search(text)[0].strip()!r}", {}
    copy = lean.folder / "Generated" / path.name
    copy.parent.mkdir(exist_ok=True)
    copy.write_text(text)
    olean = copy.with_suffix(".olean")
    olean.unlink(missing_ok=True)
    code, out, took = lean.run(copy, f"--root={lean.folder}", "-o", str(olean), seconds=seconds)
    axioms = read_axioms(out)
    facts = {"lean_exit": code, "lean_seconds": round(took, 1), "axioms": axioms}
    if code or "error" in out or "sorry" in out or not olean.exists():
        lines = [x for x in out.splitlines() if x.strip()]
        first = next((x for x in lines if "error" in x or "sorry" in x or "stopped" in x), (lines or ["no output"])[0])
        return f"Lean rejects the file: {first.replace(str(copy.parent), '').lstrip('/')}", facts
    if sorted(axioms) != sorted(writer.theorems):
        return "the list of theorems is not the expected one", facts
    if other := {a for used in axioms.values() for a in used} - AXIOMS:
        return f"axioms that are not standard: {sorted(other)}", facts
    return None, facts


def one(name, raw, out, lean, taken, seconds):
    """(report, item for the check of the definition or None) for one limiter."""
    start = time.monotonic()
    try:
        found = search(raw)
        report = {"status": FOUND, **describe(found)}
    except Refused as e:
        return {"status": REFUSED, "kind": e.kind, "reason": e.why, "seconds": round(time.monotonic() - start, 1)}, None
    item = None
    try:
        writer = Writer(name, lean_name(name, taken), found)
        text = writer.text()
        tv_case = check_definition.tv_case(report["limit"])
    except (NoCertificate, ArithmeticError, ValueError) as e:
        report["reason"] = f"no certificate: {e}"
    else:
        taken.add(writer.ident.lower())
        path = out / f"{writer.ident}.lean"
        path.write_text(text)
        report |= {"lean_file": path.name, "lean_sha256": sha256(path),
                   "field": "the real numbers" if writer.real else "every linearly ordered field",
                   "claims": claims(report["limit"], tv_case)}
        if lean is None:
            report["reason"] = "Lean was not run"
        else:
            reason, facts = lean_verdict(writer, path, lean, seconds)
            report |= facts
            if reason:
                report["reason"] = reason
            else:
                item = (name, writer.ident, raw, report["limit"], report["field"])
    report["seconds"] = round(time.monotonic() - start, 1)
    return report, item


def confirm(items, limiters, lean, say):
    """The check of the definitions, one Lean run for all. Only this step gives PROVED."""
    if not items:
        return
    path, text = lean.folder / "CheckDefinitions.lean", check_definition.lean_file(items)
    path.write_text(text)
    code, output, took = lean.run(path)
    say(f"check of the definitions: {took:.0f} s")
    results = check_definition.compare(items, text, output)
    if code not in (0, 1) or (code and not any(bad for _, bad in results.values())):
        results = {name: (many, [f"Lean ended with exit code {code}"]) for name, (many, _) in results.items()}
    for name, (many, bad) in results.items():
        limiters[name]["definition_check"] = {"points": many, "complaints": bad}
        if bad:
            limiters[name]["reason"] = "the check of the definition failed"
        else:
            limiters[name]["status"] = PROVED


def summary(record):
    """The record without the details: what is needed to compare another run with it."""
    keys = ("status", "kind", "reason", "limit", "lean_seconds", "lean_sha256", "definition_check")
    return record | {"limiters": {name: {k: report[k] for k in keys if k in report}
                                  for name, report in record["limiters"].items()}}


def shown(report):
    if report["status"] == REFUSED:
        return f"{report['kind']}: {report['reason']}"
    return report["limit"].get("value") or report["limit"]["text"]


def run(data, out, lean, say=print, seconds=600):
    """The reports of all limiters."""
    out.mkdir(parents=True, exist_ok=True)
    limiters, items, taken = {}, [], set()
    for name, raw in data.items():
        report, item = one(name, raw, out, lean, taken, seconds)
        limiters[name] = report
        items += [item] if item else []
        after = "" if report["status"] == REFUSED else ", " + (
            report.get("reason") or f"accepted by Lean in {report['lean_seconds']} s")
        say(f"{name}: {shown(report)}{after}")
    if lean:
        confirm(items, limiters, lean, say)
    return limiters


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--no-lean", action="store_true", help="only the search and the Lean files; nothing is PROVED")
    parser.add_argument("--packages", type=Path, default=LEAN / ".lake/packages", help="built Lean packages")
    parser.add_argument("--build", type=Path, default=HERE / ".build", help="folder for compiled modules")
    parser.add_argument("--summary", type=Path, help="write a short record of the run to this file as well")
    parser.add_argument("--seconds", type=int, default=600, help="time limit of Lean for one limiter")
    args = parser.parse_args()
    try:
        data = read_file(args.input.read_text())
    except ValueError as e:
        raise SystemExit(f"{args.input}: {e}")

    def say(text):
        print(text, flush=True)

    lean = None
    if not args.no_lean:
        try:
            lean = Lean(args.packages.resolve(), args.build.resolve())
        except NoLean as e:
            raise SystemExit(f"{e}. Use --no-lean for the search alone.")
        lean.prepare(say)
    out = args.out.resolve()
    record = {"input_sha256": sha256(args.input), "tool": {n: sha256(HERE / n) for n in SOURCES},
              "lean_modules": base_hashes()}
    record["limiters"] = limiters = run(data, out, lean, say, args.seconds)
    (out / "results.json").write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n")
    if args.summary:
        args.summary.write_text(json.dumps(summary(record), indent=1, ensure_ascii=False) + "\n")
    say("")
    for name, report in limiters.items():
        say(f"{name:24} {report['status']:18} {shown(report)}")


if __name__ == "__main__":
    main()
