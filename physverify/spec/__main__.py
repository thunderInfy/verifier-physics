"""Usage: python -m physverify.spec SPEC.json [--out DIR] [--check]

Writes the artifacts generated from SPEC.json (physverify.spec.artifacts: one scheme row `<slug>.json` per scheme,
numerics_config.json, lean_statements.md, MANIFEST.json with the spec's sha256) into DIR, by default
specs/generated/<system slug>/ next to the spec. Nothing else in DIR is touched (a stale file there is what --check
reports).

--check writes nothing: it regenerates in memory and exits 1 naming the first file that differs from DIR (or is
missing, or is in DIR without being generated), 0 if every byte agrees. All I/O is here; the generators are pure."""

import json
import sys
from pathlib import Path

from . import artifacts


def main(argv: list[str]) -> int:
    paths = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] != "--out")]
    if len(paths) != 1:
        print(__doc__)
        return 2
    spec_path = Path(paths[0])
    data = spec_path.read_bytes()
    out = (Path(argv[argv.index("--out") + 1]) if "--out" in argv
           else spec_path.parent / "generated" / json.loads(data)["system"]["slug"])
    made = artifacts(data)
    names = {n for n, _ in made}
    if "--check" in argv:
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
