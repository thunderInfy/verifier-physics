"""Discover and certify sharp radii from one paper snapshot and a synthetic variant."""

import json
import subprocess
import sys
from fractions import Fraction as Q
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAPER = ROOT / "papers/sclit-2027/local.json"
TARGET = ROOT / "research/next-paper/independent-target/full/target.lean"
sys.path.insert(0, str(ROOT / "research/numspec-sharp"))

from fragment import dot, require  # noqa: E402
from infer import infer  # noqa: E402
from verify import verify  # noqa: E402

FILES = (
    "rays/Evaluate.lean", "rays/Certificate.lean", "text/Grammar.lean", "text/Parser.lean",
    "sectors/Common.lean", "sectors/Check.lean", "sectors/Glue.lean", "sectors/Sharp.lean",
    "file/File.lean",
)

REPORTS = (
    "sound", "Paper.accepted", "Paper.refuted", "Rays.sound",
    "Text.Tree.correct", "Text.parse_spell", "Text.sound",
    "Sectors.sound", "Sectors.Local.accepted", "Sectors.Local.acceptedRev",
    "Sectors.Local.bounds", "Sectors.glue", "Sectors.lower_sound",
    "Sectors.monotone_zero", "Sectors.sharp", "Sectors.step_iff", "File.sound",
    "Paper.independent_iff", "Paper.target_i_iff", "Paper.independent_refuted",
    "File.Submitted.accepted", "File.Synthetic.accepted", "File.Submitted.spelling",
    "File.Submitted.exactFile", "File.Submitted.refuted", "File.Submitted.translation",
    "File.Submitted.independent_step", "File.Submitted.target_i", "File.Submitted.target_ii",
    "File.Synthetic.certified",
)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def discover(raw):
    spec = json.loads(raw, object_pairs_hook=unique)
    word = spec["scheme"]["numerical_flux"].encode("ascii")
    del spec["claims"]["monotone_cfl"]
    result = verify(spec, infer(spec))
    # Same symmetric interior step as rays/check_rays.py, using this snapshot.
    a = result.anchor
    require(a is not None and result.radius is not None, "need a finite radius")
    i, g = a.axis, a.inside
    h = min(dot(row, (*g, 1)) / (2 * abs(row[i])) for row in a.cell.rows if row[i])

    def endpoint(step):
        return tuple(x + step if j == i else x for j, x in enumerate(g))

    return raw, word, (result.radius, a.point, endpoint(-h), endpoint(h))


def inputs():
    raw = PAPER.read_bytes()
    paper = discover(raw)
    word = paper[1]
    require(raw.count(word) == 1, "expected one literal flux")
    altered = raw.replace(word, word + b"+(uL+abs(uL))*(uL-uR)/8")
    return paper, discover(altered)


def codes(data):
    require(type(data) is bytes, "expected bytes")
    return b", ".join(b"%d" % n for n in data)


def data(raw, word, cert):
    require(type(cert) is tuple and len(cert) == 4, "expected radius and three triples")
    radius, z, left, right = cert
    require(all(type(p) is tuple and len(p) == 3 for p in cert[1:]), "expected triples")
    qs = (radius, *z, *left, *right)
    require(all(type(q) is Q for q in qs), "expected fractions")
    slots = tuple(n for q in qs for n in (q.numerator, q.denominator))
    require(all(type(n) is int for n in slots) and all(n > 0 for n in slots[1::2]),
            "expected integers with positive denominators")
    return (HERE / "Data.lean.in").read_bytes() % (codes(raw), codes(word), *slots)


def source(paper, synthetic):
    return b"\n".join((
        b"import Mathlib.Tactic.Linarith",
        (HERE.parent / "Checker.lean").read_bytes(),
        b"noncomputable section",
        *((HERE.parent / f).read_bytes() for f in FILES),
        TARGET.read_bytes(),
        (HERE.parent / "Bridge.lean").read_bytes(),
        b"namespace NumSpec.File.Submitted", data(*paper), b"end NumSpec.File.Submitted",
        b"namespace NumSpec.File.Synthetic", data(*synthetic), b"end NumSpec.File.Synthetic",
        (HERE / "Instances.lean").read_bytes(),
        (HERE / "Controls.lean").read_bytes(),
    ))


def replay(paper, synthetic):
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=ROOT / "lean",
        input=source(paper, synthetic), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        check=True,
    )
    report = run.stdout.decode()
    expected = []
    for name in REPORTS:
        axioms = ("[propext]" if name == "Text.parse_spell"
                  else "[propext, Classical.choice, Quot.sound]")
        expected.append(f"'NumSpec.{name}' depends on axioms: {axioms}")
    require(report.splitlines() == expected, f"unexpected Lean report\n{report}")
    return report


if __name__ == "__main__":
    paper, synthetic = inputs()
    try:
        report = replay(paper, synthetic)
    except subprocess.CalledProcessError as exc:
        sys.stderr.buffer.write(exc.stdout)
        sys.exit(exc.returncode)
    print("Submitted R =", paper[2][0])
    print("Synthetic R =", synthetic[2][0])
    print(report, end="")
