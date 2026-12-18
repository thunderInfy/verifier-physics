"""Extract two rational segments and check their universal real consequence."""

import subprocess
import sys
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research/numspec-sharp"))

from example import example  # noqa: E402
from fragment import dot, require  # noqa: E402
from infer import infer  # noqa: E402
from verify import verify  # noqa: E402

TARGET = ROOT / "research/next-paper/independent-target/full/target.lean"


def discover():
    spec = example("local")
    require(spec == {
        "name": spec["name"],
        "pde": {"flux": "u^2/2"},
        "scheme": {"numerical_flux": "(uL^2+uR^2)/4-max(abs(uL),abs(uR))*(uR-uL)/2"},
        "named_claims": ["monotone_under_cfl"],
        "claims": {},
    }, "expected the bound-free local specification")
    result = verify(spec, infer(spec))
    a = result.anchor
    require(a is not None and result.radius is not None, "need a finite radius")
    i, g = a.axis, a.inside
    h = min(dot(row, (*g, 1)) / (2 * abs(row[i])) for row in a.cell.rows if row[i])

    def endpoint(step):
        return tuple(x + step if j == i else x for j, x in enumerate(g))

    return result.radius, a.point, endpoint(-h), endpoint(h)


def source(radius, z, l, r):
    require(all(type(p) is tuple and len(p) == 3 for p in (z, l, r)), "expected triples")
    data = (radius, *z, *l, *r)
    require(all(type(q) is Q for q in data), "expected exact fractions")
    slots = tuple(n for q in data for n in (q.numerator, q.denominator))
    return b"\n".join((
        b"import Mathlib.Tactic.Linarith",
        (HERE.parent / "Checker.lean").read_bytes(),
        (HERE / "Evaluate.lean").read_bytes(),
        (HERE / "Certificate.lean").read_bytes(),
        b"noncomputable section",
        TARGET.read_bytes(),
        (HERE.parent / "Bridge.lean").read_bytes(),
        (HERE / "Local.lean.in").read_bytes() % slots,
    ))


def check(data):
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=ROOT / "lean",
        input=source(*data), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True,
    )
    report = run.stdout.decode()
    for name in ("sound", "Local.accepted", "Local.above"):
        expected = (f"'NumSpec.Rays.{name}' depends on axioms: "
                    "[propext, Classical.choice, Quot.sound]")
        require(expected in report.splitlines(), f"unexpected Lean report for {name}")
    return report


if __name__ == "__main__":
    data = discover()
    try:
        report = check(data)
    except subprocess.CalledProcessError as exc:
        sys.stderr.buffer.write(exc.stdout)
        sys.exit(exc.returncode)
    print("R =", data[0])
    for label, triple in zip("zlr", data[1:]):
        print(label, "=", ", ".join(map(str, triple)))
    print(report, end="")
