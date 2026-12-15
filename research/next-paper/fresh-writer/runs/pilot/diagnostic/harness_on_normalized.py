"""EXPLORATORY (not part of the preregistered analysis): the pilot writer's statements after the stated
normalizations (normalize.py: N1, then N2), all 10 alike, put through the harness's own `equiv.py` unchanged (imported
read-only), at N and 2N. Nothing here is a scored label; it shows which label the frozen decider would give once the
encoding differences are taken out.

Usage (from the repository root):
  uv run python research/next-paper/fresh-writer/runs/pilot/diagnostic/harness_on_normalized.py STATEMENTS.json \
      MANIFEST.json SPEC_DIR
Writes, next to this script: normalized-statements.json (the normalized texts and the rewrite counts),
harness_on_normalized.json and harness_on_normalized_2N.json (equiv.py's output, with its own errors files).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HARNESS = HERE.parents[2] / "harness"
sys.path.insert(0, str(HARNESS))
sys.path.insert(0, str(HERE))
import equiv  # noqa: E402
import leanrun  # noqa: E402
import normalize as NZ  # noqa: E402


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 3:
        print(__doc__)
        return 2
    statements, manifest, spec_dir = Path(argv[0]), Path(argv[1]), Path(argv[2])
    raw = json.loads(statements.read_text())
    out, record = {}, {}
    for wid, v in sorted(raw.items()):
        a = NZ.spec_a(json.loads((spec_dir / f"{wid}.json").read_text()))
        text, counts = NZ.normalize(v["statement"], a)
        out[wid] = {"statement": text, "notes": v.get("notes", "")}
        record[wid] = {"a": str(a), "rewrites": counts, "statement": text, "unchanged": text == v["statement"]}
    norm = HERE / "normalized-statements.json"
    norm.write_text(json.dumps(out, indent=1, ensure_ascii=False, sort_keys=True) + "\n")
    (HERE / "normalized-record.json").write_text(json.dumps(record, indent=1, ensure_ascii=False,
                                                            sort_keys=True) + "\n")
    rc = 0
    for sfx, hb in (("", leanrun.HEARTBEATS), ("_2N", 2 * leanrun.HEARTBEATS)):
        rc |= equiv.main(["--statements", str(norm), "--ids", str(manifest), "--heartbeats", str(hb),
                          "--out", str(HERE / f"harness_on_normalized{sfx}.json"),
                          "--errors", str(HERE / f"harness_on_normalized{sfx}-errors.json")])
    return rc


if __name__ == "__main__":
    sys.exit(main())
