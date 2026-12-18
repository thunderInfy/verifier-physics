"""Replay the paper's decoded numerical_flux string with the pinned Lean."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAPER = ROOT / "papers/sclit-2027/local.json"
TARGET = ROOT / "research/next-paper/independent-target/full/target.lean"


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key")
        obj[key] = value
    return obj


def extract(data):
    obj = json.loads(data, object_pairs_hook=unique_object)
    if type(obj) is not dict or type(obj.get("scheme")) is not dict:
        raise ValueError("expected paper object with scheme")
    raw = obj["scheme"].get("numerical_flux")
    if type(raw) is not str or not raw.isascii() or obj != {
        "name": "Local Rusanov flux for Burgers",
        "pde": {"flux": "u^2/2"},
        "scheme": {"numerical_flux": raw},
        "named_claims": ["monotone_under_cfl"],
        "claims": {"monotone_cfl": "1/2"},
    }:
        raise ValueError("expected exact paper shape with ASCII flux")
    # Lean checks the actual spelling, including redundant parentheses.
    return raw


def source(raw):
    codes = b", ".join(b"%d" % n for n in raw.encode("ascii"))
    return b"\n".join((
        (HERE.parent / "Checker.lean").read_bytes(),
        b"noncomputable section",
        TARGET.read_bytes(),
        (HERE.parent / "Bridge.lean").read_bytes(),
        (HERE / "Grammar.lean").read_bytes(),
        (HERE / "Parser.lean").read_bytes(),
        (HERE / "Controls.lean").read_bytes(),
        (HERE / "Local.lean.in").read_bytes() % codes,
    ))


def replay(raw):
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=ROOT / "lean",
        input=source(raw), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True,
    )
    report = run.stdout.decode()
    for theorem in (
        "Tree.correct", "parse_spell", "sound", "Local.exact_codes", "Local.accepted",
        "Local.spelling", "Local.translated", "Local.tree_eq", "Local.independent",
    ):
        axioms = ("[propext]" if theorem in ("parse_spell", "Local.accepted")
                  else "[propext, Classical.choice, Quot.sound]")
        expected = f"'NumSpec.Text.{theorem}' depends on axioms: {axioms}"
        if expected not in report.splitlines():
            raise ValueError(f"unexpected Lean report for {theorem}\n{report}")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        raw = extract(PAPER.read_text(encoding="utf-8"))
        report = replay(raw)
    except subprocess.CalledProcessError as exc:
        sys.stderr.buffer.write(exc.stdout)
        parser.exit(1, f"Lean failed (exit {exc.returncode})\n")
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
    print(f"Checked {PAPER.relative_to(ROOT)} scheme.numerical_flux = {raw!r}")
    print(report, end="")


if __name__ == "__main__":
    main()
