"""Replay the byte-only decoder and its controls in one pinned Lean module."""

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEAN = ROOT / "lean"
PAPER = ROOT / "papers/sclit-2027/local.json"


REPORTS = (
    "sound", "Paper.accepted", "Paper.refuted",
    "Text.Tree.correct", "Text.parse_spell", "Text.sound",
    "Decode.layout_true", "Decode.disjoint", "Decode.extract_layout",
    "Decode.decode_iff", "Decode.delete_layout", "Decode.decode_delete",
    "Decode.Submitted.accepted", "Decode.Submitted.stripped",
    "Decode.Submitted.compilation", "Decode.Submitted.result",
)


def file_layout():
    """Reuse File.layout and File.safe, stopping before the certificate checker."""
    src = (HERE.parent / "file/File.lean").read_bytes()
    end = src.rindex(b"\n/--", 0, src.index(b"\ndef check ("))
    return src[:end] + b"\nend NumSpec.File\n"


def source(raw: bytes):
    if type(raw) is not bytes:
        raise TypeError("expected a binary snapshot")
    codes = b", ".join(b"%d" % n for n in raw)
    return b"\n".join((
        (HERE.parent / "Checker.lean").read_bytes(),
        (HERE.parent / "text/Grammar.lean").read_bytes(),
        (HERE.parent / "text/Parser.lean").read_bytes(),
        file_layout(),
        (HERE / "Decode.lean").read_bytes(),
        (HERE / "Paper.lean.in").read_bytes() % codes,
        (HERE / "Controls.lean").read_bytes(),
    ))


def replay(raw: bytes):
    env = os.environ.copy()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=source(raw), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True,
    )
    report = run.stdout.decode()
    expected = []
    for name in REPORTS:
        axioms = ("[propext]" if name == "Text.parse_spell"
                  else "[propext, Classical.choice, Quot.sound]")
        expected.append(f"'NumSpec.{name}' depends on axioms: {axioms}")
    if report.splitlines() != expected:
        raise ValueError(f"unexpected Lean report\n{report}")
    return report


if __name__ == "__main__":
    try:
        print(replay(PAPER.read_bytes()), end="")
    except subprocess.CalledProcessError as exc:
        sys.stderr.buffer.write(exc.stdout)
        sys.exit(exc.returncode)
