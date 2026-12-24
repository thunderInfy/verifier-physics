"""Check GodunovLimit.lean in Lean, and compare its `step` with blind/scheme.py (flux B) on rational stencils.

    python3 research/muscl-hancock/lean/check_godunov_limit.py

One Lean run on the text of GodunovLimit.lean plus one `#eval` of `MusclHancock.step` over the rationals. Exit 0 only if
Lean accepts everything without a warning, prints the three axiom lines with the standard axioms and nothing else, and
gives exactly the values of blind/scheme.py on every stencil. The stencils: one for each of the 243 sign patterns
(-, 0, +) of five cells, then 57 in which some neighbours are made equal. `theta` runs over [1, 2], `lam` over (0, 3/2].

Lean finds Mathlib through LEAN_PATH if that is set, otherwise in lean/.lake/packages (`lake exe cache get` in lean/).
"""
import itertools
import os
import random
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "lean"
SOURCE = HERE / "GodunovLimit.lean"
sys.path.insert(0, str(HERE.parent / "blind"))
import scheme  # noqa: E402
sys.path.pop(0)

STANDARD = "[propext, Classical.choice, Quot.sound]"
THEOREMS = ("MusclHancock.exact_limit", "MusclHancock.not_alteredLimit", "MusclHancockAltered.not_exactLimit")
DEN = 60  # every number is an integer over this


def stencils(seed: int = 1) -> list[list[int]]:
    """Rows theta, lam, a, v, w, u, z as numerators over DEN."""
    rng = random.Random(seed)

    def row(signs):
        return [rng.randint(DEN, 2 * DEN), rng.randint(1, 3 * DEN // 2), *(s * rng.randint(1, DEN) for s in signs)]

    rows = [row(signs) for signs in itertools.product((-1, 0, 1), repeat=5)]
    for _ in range(57):
        r = row([rng.choice((-1, 0, 1)) for _ in range(5)])
        for i in rng.sample(range(2, 6), rng.randint(1, 3)):
            r[i + 1] = r[i]
        rows.append(r)
    return rows


def python_values(rows, flux) -> list[Fraction]:
    out = []
    for r in rows:
        theta, lam, *w = [Fraction(n, DEN) for n in r]
        out.append(scheme.step(w, theta, lam, flux))
    return out


def lean_text(rows) -> str:
    data = ";".join(" ".join(map(str, r)) for r in rows)
    return (SOURCE.read_text() + f"\ndef comparisonRows : String := \"{data}\"\n\n"
            "#eval IO.println (String.intercalate \" \" ((comparisonRows.splitOn \";\").map fun r =>\n"
            f"  match (r.splitOn \" \").map (fun n => (n.toInt! : ℚ) / {DEN}) with\n"
            "  | [t, l, a, v, w, u, z] => toString (MusclHancock.step t l a v w u z)\n"
            "  | _ => \"bad row\"))\n")


def run(text: str) -> tuple[int, str]:
    env = os.environ.copy()
    if not env.get("LEAN_PATH"):
        env["LEAN_PATH"] = os.pathsep.join(map(str, sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))))
    p = subprocess.run(["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env, input=text,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return p.returncode, p.stdout


def main() -> int:
    text = SOURCE.read_text()
    if re.search(r"\b(sorry|native_decide|axiom|admit|unsafe|implemented_by|extern)\b", text):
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
    want = python_values(rows, scheme.flux_B)
    bad = [r for r, g, w in zip(rows, got, want, strict=True) if g != w]
    if bad:
        print(f"DIFFERENT on {len(bad)} of {len(rows)} stencils, the first: {bad[0]} over {DEN}", file=sys.stderr)
        return 1
    print(f"step: Lean and blind/scheme.py (flux B) agree exactly on {len(rows)} stencils")
    other = sum(g != w for g, w in zip(got, python_values(rows, scheme.flux_A)))
    print(f"control: the same Lean values differ from flux A on {other} of them")
    return 0 if other else 1


if __name__ == "__main__":
    sys.exit(main())
