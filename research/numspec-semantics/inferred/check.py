"""Infer and replay a bound-free local Rusanov witness, then check it in Lean."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "research/numspec-sharp"))

import infer  # noqa: E402
import verify  # noqa: E402
from fragment import keys, read, require  # noqa: E402

PAPER = ROOT / "papers/sclit-2027/local.json"
TARGET = ROOT / "research/next-paper/independent-target/full/target.lean"
FLUX = "(uL^2+uR^2)/4-max(abs(uL),abs(uR))*(uR-uL)/2"


def check_spec(spec):
    # Pin the complete bound-free input independently of the optimizer's parser.
    require(type(spec) is dict and type(spec.get("name")) is str and spec == {
        "name": spec["name"],
        "pde": {"flux": "u^2/2"},
        "scheme": {"numerical_flux": FLUX},
        "named_claims": ["monotone_under_cfl"],
        "claims": {},
    }, "expected the exact bound-free paper specification")


def remove_bound(source):
    require(type(source) is dict and source.get("claims") == {"monotone_cfl": "1/2"},
            "expected the original paper claim")
    spec = {**source, "claims": source["claims"].copy()}
    del spec["claims"]["monotone_cfl"]
    check_spec(spec)
    return spec


def canonical(s):
    q = verify.rational(s)
    require(str(q) == s, "expected a reduced integer or fraction")
    return q


def check_pair(spec, pair, c, lam):
    check_spec(spec)
    verify.parameters(c, lam)
    keys(pair, ("c", "lambda", "u", "v", "H"))
    require(pair["c"] == str(c) and pair["lambda"] == str(lam), "wrong request")
    verify.replay_pair(spec, pair, c, lam)

    # The request supplies the first two slots. Evidence supplies only six
    # coordinates. No source string, including a rational spelling, is pasted.
    coords = (*verify.triple(pair["u"]), *verify.triple(pair["v"]))
    require(list(map(str, coords)) == pair["u"] + pair["v"], "noncanonical coordinate")
    slots = tuple(n for q in (c, lam, *coords) for n in (q.numerator, q.denominator))
    harness = (HERE / "Harness.lean.in").read_bytes() % slots
    source = b"\n".join((
        (HERE.parent / "Checker.lean").read_bytes(),
        b"noncomputable section",
        TARGET.read_bytes(),
        (HERE.parent / "Bridge.lean").read_bytes(),
        harness,
    ))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=ROOT / "lean",
        input=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True,
    )
    report = run.stdout.decode()
    for theorem in ("accepted", "violation", "refutation"):
        expected = (f"'NumSpec.Inferred.{theorem}' depends on axioms: "
                    "[propext, Classical.choice, Quot.sound]")
        require(expected in report.splitlines(), f"unexpected Lean report for {theorem}")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("c", type=canonical)
    parser.add_argument("lam", type=canonical)
    args = parser.parse_args()
    try:
        spec = remove_bound(read(PAPER))
        cert = infer.infer(spec)
        result = verify.verify(spec, cert)
        pair = verify.witness(spec, cert, args.c, args.lam)
        report = check_pair(spec, pair, args.c, args.lam)
    except subprocess.CalledProcessError as exc:
        sys.stderr.buffer.write(exc.stdout)
        parser.exit(1, f"Lean failed (exit {exc.returncode})\n")
    except (OSError, ValueError, RecursionError, ArithmeticError) as exc:
        parser.error(str(exc))
    print(json.dumps({"replayed": result.summary(), "pair": pair}))
    print(report, end="")


if __name__ == "__main__":
    main()
