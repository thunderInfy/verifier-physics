"""Write the generated sharpness theorems as one Lean module, the file `physverify.parametric.certify` checks.

Usage (from the repo root): uv run python research/next-paper/independent-target/full/emit_sharp.py OUT.lean

The theorems are recomputed by the checker (`parametric.obligations` on parametric/burgers-rusanov-monotone-sharp.json)
and must equal, statement and proof text, the ones in its record, which Lean accepted. The file is the source
`lean_backend.check_batch` builds for them (import, open, preamble, then each theorem and its `#print axioms`),
nothing added. Prints the file's sha256."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

from physverify import lean_backend, parametric  # noqa: E402
from physverify.schemes.lean_cert import PREAMBLE  # noqa: E402

CLAIM = ROOT / "parametric" / "burgers-rusanov-monotone-sharp.json"


def main(out: str) -> int:
    record = json.loads(CLAIM.with_suffix(".record.json").read_text())
    spec, report = parametric.check(json.loads(CLAIM.read_text()))
    items = parametric.obligations(spec, report["checks"][0])
    recorded = [(t["name"], t["statement"], t["proof"]) for t in record["theorems"]]
    if items != recorded:
        print("the checker's sharpness theorems differ from the record's")
        return 1
    if not all(t["lean"]["accepted"] for t in record["theorems"]):
        print("the record's theorems were not all accepted by Lean")
        return 1
    # as lean_backend.check_batch(items, preamble=PREAMBLE, module="PhysVerify.Scheme", opens=...) builds it
    src = f"import PhysVerify.Scheme\nopen PhysVerify PhysVerify.Scheme\n\n{PREAMBLE}\n"
    for name, statement, proof in items:
        src += lean_backend._theorem(name, statement, proof) + "\n"
    Path(out).write_text(src)
    print(f"{', '.join(n for n, _, _ in items)} -> {out} sha256 {hashlib.sha256(src.encode()).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
