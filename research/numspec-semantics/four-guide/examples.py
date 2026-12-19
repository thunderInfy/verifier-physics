"""Check two hand-written Burgers fluxes with and without the proposed CFL."""

import hashlib
import subprocess
import sys
from fractions import Fraction as Q
from pathlib import Path
from tempfile import TemporaryDirectory

SEMANTICS = Path(__file__).resolve().parents[1]
PAPER = SEMANTICS.parents[1] / "papers/sclit-2027/local.json"
CHECK = SEMANTICS / "pipeline/check.py"
PAPER_SHA256 = "abdf710d493657843aeadc17f3ed9444ed29369ab8841bc7516fb0069ff19ccd"
ORIGINAL = b"(uL^2+uR^2)/4-max(abs(uL),abs(uR))*(uR-uL)/2"
CLAIM = b'\n    "monotone_cfl": "1/2"\n  '

X = "max(uL,uL-uL)"
Y = "max(uL-uL-uR,uL-uL)"
E = f"({X}^2+{Y}^2)/2"
R = f"{X}*{Y}"
HALF = Q(1, 2)


def example(paper, w, spelling, radius, verdict, expected):
    def flux(p, q):
        x, y = max(p, 0), max(-q, 0)
        return HALF * (x**2 + y**2) + (w - 1) * x * y

    observations = flux(1, 0), flux(0, -1), flux(-1, 1), flux(1, -1)
    updates = tuple(b - HALF * (flux(b, -1) - flux(-1, b)) for b in (HALF, 1))
    if observations != (HALF, HALF, 0, w) or updates != expected:
        sys.exit(f"W={w}: unexpected {observations=} or {updates=}")
    print(f"W={w}  H: {updates[0]} -> {updates[1]}", flush=True)

    submitted = paper.replace(ORIGINAL, spelling.encode("ascii"))
    # The same radius and all three triples must print for both layouts.
    certificate = f"certified radius={radius} z=(1, (-1, -1)) l=(1, (-1, -1)) r=(1, (0, -1))"
    with TemporaryDirectory() as directory:
        for name, data, proposal in (
            ("submitted", submitted, f"1/2 {verdict}"),
            ("empty", submitted.replace(CLAIM, b""), "absent"),
        ):
            path = Path(directory) / f"{name}.json"
            path.write_bytes(data)
            run = subprocess.run([sys.executable, "-B", CHECK, path], capture_output=True)
            line = f"{certificate} proposal={proposal}\n"
            if run.returncode or run.stderr or run.stdout != line.encode("ascii"):
                sys.exit(f"W={w} {name}: exit {run.returncode}, expected {line!r}, "
                         f"got {run.stdout!r}, stderr={run.stderr!r}")
            print(run.stdout.decode("ascii"), end="", flush=True)


def main():
    paper = PAPER.read_bytes()
    if hashlib.sha256(paper).hexdigest() != PAPER_SHA256:
        sys.exit("Unexpected bytes in papers/sclit-2027/local.json")
    example(paper, Q(11, 8), f"{E}+{R}/2-{R}/8", "8/11", "holds", (Q(3, 32), Q(5, 16)))
    example(paper, Q(5, 2), f"{E}+{R}+{R}/2", "2/5", "refuted", (Q(-3, 16), Q(-1, 4)))


if __name__ == "__main__":
    main()
