"""SYNTHETIC runs for testing pilot_analyze.py only. Never a result; never written inside the repository.

  uv run python -I research/next-paper/brief-reading/synthetic.py --out DIR [--catch N01,N02] [--flag-faithful K]
      [--flip N04,N05] [--break r326891/v2] [--drop r326891/v2]

Writes DIR/<bundle>/<arm>/{review.json, review.json.clean.json, review.audit.txt} for every run in prep.runs(), each a
copy of SR's rater A run on that bundle, with the manifest marked "synthetic": true, its brief_sha256 set to the run's
brief file and its output_sha256 recomputed. Then, in the v2 runs: --catch makes each listed N plant caught (verdict
mismatch and one issue at the planted site) and --flag-faithful flags the first K main faithful items (verdict
mismatch). In the current-brief repeats, --flip changes the verdict of each listed N plant. --break sets a run's effort
to medium (an invalid run); --drop leaves a run out.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import prep  # noqa: E402

SR_MAIN = prep.SR / "main"


def ids(s: str) -> list[str]:
    return [x for x in s.split(",") if x]


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--catch", default="")
    ap.add_argument("--flag-faithful", type=int, default=0)
    ap.add_argument("--flip", default="")
    ap.add_argument("--break", dest="broken", default="")
    ap.add_argument("--drop", default="")
    a = ap.parse_args(argv)
    out = a.out.resolve()
    if out == prep.ROOT or prep.ROOT in out.parents:
        print("REFUSED: synthetic runs are never written inside the repository", file=sys.stderr)
        return 2
    k = prep.key()
    main_items = [it for it in k["items"] if it["run"] == "main"]
    by_id = {it["item_id"]: it for it in main_items}
    faithful = sorted((it for it in main_items if it["kind"] == "faithful"), key=lambda it: (it["bundle"], it["item_id"]))
    edits: dict[tuple[str, str], dict[str, dict]] = {}   # (bundle, arm) -> {file_id: unit fields to set}
    for i in ids(a.catch):
        it = by_id[i]
        edits.setdefault((it["bundle"], "v2"), {})[it["file_id"]] = {
            "verdict": "mismatch", "issues": [{"site": {"slot": it["slot"], "lean_term": it["planted_term"]}}]}
    for it in faithful[:a.flag_faithful]:
        edits.setdefault((it["bundle"], "v2"), {})[it["file_id"]] = {"verdict": "mismatch"}
    flips = {by_id[i]["file_id"]: by_id[i]["bundle"] for i in ids(a.flip)}
    for b, arm in prep.runs(k):
        name = f"{b}/{arm}"
        if name in ids(a.drop):
            continue
        sr = SR_MAIN / b / "codex"
        rev = json.loads((sr / "review.json").read_text(encoding="utf-8"))
        for u in rev["units"]:
            u.update(edits.get((b, arm), {}).get(u["tag"], {}))
            if arm == "current" and flips.get(u["tag"]) == b:
                u["verdict"] = "match" if u["verdict"] == "unclear" else "unclear"
        raw = json.dumps(rev, ensure_ascii=False, indent=1).encode()
        m = json.loads((sr / "review.clean.json").read_text(encoding="utf-8"))
        m.update(synthetic=True, worker=f"synthetic-{b}-{arm}", output_sha256=sha256(raw),
                 brief_sha256=sha256(prep.brief_path(b, arm).read_bytes()))
        if name in ids(a.broken):
            m["effort"] = "medium"
        audit = (sr / "review.audit.txt").read_text(encoding="utf-8").replace(
            f"audit for {json.loads((sr / 'review.clean.json').read_text())['worker']}:", f"audit for {m['worker']}:", 1)
        d = out / b / arm
        d.mkdir(parents=True, exist_ok=True)
        (d / "review.json").write_bytes(raw)
        (d / "review.json.clean.json").write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
        (d / "review.audit.txt").write_text(audit, encoding="utf-8")
    print(f"wrote SYNTHETIC runs to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
