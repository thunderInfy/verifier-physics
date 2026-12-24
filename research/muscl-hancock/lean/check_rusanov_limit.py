"""Check RusanovLimit.lean in Lean, and compare its `step` with blind/scheme.py (flux A) on rational stencils.

    python3 research/muscl-hancock/lean/check_rusanov_limit.py

The same check as check_godunov_limit.py, whose stencils and Lean call it uses: one Lean run on the text of
RusanovLimit.lean plus one `#eval` of `MusclHancockRusanov.step` over the rationals. Exit 0 only if Lean accepts everything
without a warning, prints the three axiom lines with the standard axioms and nothing else, and gives exactly the values
of blind/scheme.py on all 300 stencils (every sign pattern of five cells, then 57 with equal neighbours).
"""
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_godunov_limit import DEN, STANDARD, python_values, run, scheme, stencils  # noqa: E402
sys.path.pop(0)

SOURCE = HERE / "RusanovLimit.lean"
THEOREMS = ("MusclHancockRusanov.exact_limit", "MusclHancockRusanov.not_alteredLimit",
            "MusclHancockRusanovAltered.not_exactLimit")


def lean_text(rows) -> str:
    data = ";".join(" ".join(map(str, r)) for r in rows)
    return (SOURCE.read_text() + f"\ndef comparisonRows : String := \"{data}\"\n\n"
            "#eval IO.println (String.intercalate \" \" ((comparisonRows.splitOn \";\").map fun r =>\n"
            f"  match (r.splitOn \" \").map (fun n => (n.toInt! : ℚ) / {DEN}) with\n"
            "  | [t, l, a, v, w, u, z] => toString (MusclHancockRusanov.step t l a v w u z)\n"
            "  | _ => \"bad row\"))\n")


def main() -> int:
    if re.search(r"\b(sorry|native_decide|axiom|admit|unsafe|implemented_by|extern)\b", SOURCE.read_text()):
        print("NOT CHECKED: the file contains a shortcut", file=sys.stderr)
        return 1
    rows = stencils()
    code, out = run(lean_text(rows))
    axioms = "".join(f"'{t}' depends on axioms: {STANDARD}\n" for t in THEOREMS)
    if code or not out.startswith(axioms) or out.count("\n") != len(THEOREMS) + 1:
        print(out, f"NOT CHECKED: lean exit {code}, or not the expected output", sep="\n", file=sys.stderr)
        return 1
    print(axioms, end="")
    got = [Fraction(x) for x in out[len(axioms):].split()]
    bad = [r for r, g, w in zip(rows, got, python_values(rows, scheme.flux_A), strict=True) if g != w]
    if bad:
        print(f"DIFFERENT on {len(bad)} of {len(rows)} stencils, the first: {bad[0]} over {DEN}", file=sys.stderr)
        return 1
    print(f"step: Lean and blind/scheme.py (flux A) agree exactly on {len(rows)} stencils")
    other = sum(g != w for g, w in zip(got, python_values(rows, scheme.flux_B)))
    print(f"control: the same Lean values differ from flux B on {other} of them")
    return 0 if other else 1


if __name__ == "__main__":
    sys.exit(main())
