"""Usage: python -m physverify.spec SPEC.json [--out DIR] [--check]

Writes the artifacts generated from SPEC.json (physverify.spec.artifacts: one scheme row `<slug>.json` per scheme,
numerics_config.json, lean_statements.md, convergence_report.json and .md, MANIFEST.json with the spec's sha256)
into DIR, by default
specs/generated/<system slug>/ next to the spec. Nothing else in DIR is touched (a stale file there is what --check
reports).

--check writes nothing: it regenerates in memory and exits 1 naming the first file that differs from DIR (or is
missing, or is in DIR without being generated), 0 if every byte agrees. All I/O is here, except that the convergence report reads the measured Lean store
(physverify.spec.convergence, lean_evidence and spec_theorem); the other generators are pure."""


import sys
from pathlib import Path

from . import artifacts, loads


def main(argv: list[str]) -> int:
    args, out, check = list(argv), None, False
    while "--out" in args:
        i = args.index("--out")
        if out is not None or i + 1 == len(args) or args[i + 1].startswith("--"):
            args = ["--usage"]
            break
        out = Path(args.pop(i + 1))
        args.pop(i)
    if "--check" in args:
        args.remove("--check")
        check = True
    if len(args) != 1 or args[0].startswith("--"):           # an unknown flag (--chek) must not write
        print(__doc__)
        return 2
    spec_path = Path(args[0])
    data = spec_path.read_bytes()
    out = out or spec_path.parent / "generated" / loads(data)["system"]["slug"]
    if out.resolve() == spec_path.parent.resolve():
        print(f"{out}: the spec's own directory, not an output directory")
        return 2
    made = artifacts(data)
    names = {n for n, _ in made}
    if check:
        extra = sorted(p.name for p in out.glob("*") if p.name not in names) if out.is_dir() else []
        if extra:
            print(f"{out / extra[0]}: in the directory, not generated")
            return 1
        for name, make in made:
            path = out / name
            if not path.is_file() or path.read_bytes() != make():
                print(f"{path}: {'differs from' if path.is_file() else 'missing; expected'} the generated file")
                return 1
        print(f"{out}: all {len(made)} files agree with {spec_path}")
        return 0
    out.mkdir(parents=True, exist_ok=True)
    for name, make in made:
        (out / name).write_bytes(make())
    print(f"wrote {len(made)} files to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
