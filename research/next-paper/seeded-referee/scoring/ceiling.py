"""The ceiling pilot's check (PREREG.md section 14): is the design revised?

    uv run python research/next-paper/seeded-referee/scoring/ceiling.py \
        --rater-a-run1 <scored.json> ... --rater-a-run2 ... --rater-b-run1 ... --rater-b-run2 ... \
        --b1 <scored.json> ... [--out ceiling.json]

Each option takes the score_items.py outputs of one run set, one file per pilot bundle (the key's bundles with run
`pilot`). Rater A is the confirmatory rater, rater B the descriptive one (section 11, "Raters"); each rates the pilot
twice (section 14); B1 once.

A run set is at ceiling on the target side if every pilot target is caught (section 11's catch, location included),
and on the faithful side if no pilot faithful item is flagged (verdict `mismatch`). A rater is at ceiling on a side
only if both of its runs are. A run set that lacks a pilot bundle (a run left out after a second FAILED, section 15)
is not at ceiling on either side. Decision: "revise" only if rater A, rater B and B1 are all at ceiling on both
sides; otherwise "no revision". A faithful side with no item flagged is printed as weak evidence (Amendment 3).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score_items as SI  # noqa: E402

FORMAT = "seeded-referee ceiling check, v1"
SETS = (("rater_a", ("run1", "run2")), ("rater_b", ("run1", "run2")), ("b1", ("run1",)))
WEAK = ("no faithful item flagged on {n} items: recorded as weak evidence on that side, never as \"ceiling OK\" by "
        "itself (Amendment 3)")


class Refused(RuntimeError):
    pass


def run_set(paths: list[Path], key: dict, key_sha: str) -> dict:
    """One run set over the pilot bundles: which bundles it has, and its two sides."""
    pilot = [b["id"] for b in key["bundles"] if b["run"] == "pilot"]
    by_bundle: dict[str, dict] = {}
    for p in paths:
        s = json.loads(p.read_text(encoding="utf-8"))
        if s.get("format") != SI.FORMAT:
            raise Refused(f"{p.name}: not a score_items.py output")
        if s["key_sha256"] != key_sha:
            raise Refused(f"{p.name}: scored against another key")
        if s["bundle"] not in pilot:
            raise Refused(f"{p.name}: bundle {s['bundle']} is not a pilot bundle")
        if s["bundle"] in by_bundle:
            raise Refused(f"{p.name}: bundle {s['bundle']} given twice in one run set")
        want = [it["item_id"] for it in SI.bundle_items(key, s["bundle"])]
        if [r["item_id"] for r in s["items"]] != want:
            raise Refused(f"{p.name}: its items are not bundle {s['bundle']}'s")
        by_bundle[s["bundle"]] = s
    absent = [b for b in pilot if b not in by_bundle]
    recs = [r for b in pilot if b in by_bundle for r in by_bundle[b]["items"]]
    tg = [r for r in recs if r["kind"] == "target"]
    fa = [r for r in recs if r["kind"] == "faithful"]
    n_t = sum(1 for it in key["items"] if it["run"] == "pilot" and it["kind"] == "target")
    n_f = sum(1 for it in key["items"] if it["run"] == "pilot" and it["kind"] == "faithful")
    caught = sum(r["caught"] for r in tg)
    flagged = sum(r["false_alarm"] for r in fa)
    return {
        "bundles_absent": absent,
        "raters": sorted({by_bundle[b]["rater"] for b in by_bundle}),
        "targets": {"caught": caught, "n": n_t, "caught_location_dropped": sum(r["caught_location_dropped"] for r in tg),
                    "not_caught": sorted(r["item_id"] for r in tg if not r["caught"])},
        "faithful": {"flagged": flagged, "n": n_f, "flagged_items": sorted(r["item_id"] for r in fa if r["false_alarm"])},
        "at_ceiling_targets": not absent and caught == n_t,
        "at_ceiling_faithful": not absent and flagged == 0,
    }


def decide(sets: dict) -> dict:
    who = {}
    for name, runs in SETS:
        rs = [sets[name][r] for r in runs]
        t = all(r["at_ceiling_targets"] for r in rs)
        f = all(r["at_ceiling_faithful"] for r in rs)
        who[name] = {"at_ceiling_targets": t, "at_ceiling_faithful": f, "at_ceiling_both": t and f,
                     "weak_evidence_faithful": [WEAK.format(n=r["faithful"]["n"]) for r in rs
                                                if not r["bundles_absent"] and r["faithful"]["flagged"] == 0]}
    revise = all(w["at_ceiling_both"] for w in who.values())
    return {"by_rater": who, "decision": "revise" if revise else "no revision"}


def summary(res: dict) -> str:
    lines = []
    for name, runs in SETS:
        for r in runs:
            x = res["run_sets"][name][r]
            ab = f"; bundles absent: {', '.join(x['bundles_absent'])}" if x["bundles_absent"] else ""
            lines.append(f"{name} {r}: targets caught {x['targets']['caught']}/{x['targets']['n']} (location dropped "
                         f"{x['targets']['caught_location_dropped']}), faithful flagged {x['faithful']['flagged']}/"
                         f"{x['faithful']['n']}{ab}")
        w = res["by_rater"][name]
        lines.append(f"  {name} at ceiling: targets {w['at_ceiling_targets']}, faithful {w['at_ceiling_faithful']}")
        for note in sorted(set(w["weak_evidence_faithful"])):
            lines.append(f"  {name}: {note}")
    lines.append(f"decision: {res['decision']}")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    for name, runs in SETS:
        for r in runs:
            flag = f"--{name.replace('_', '-')}" + (f"-{r}" if name != "b1" else "")
            ap.add_argument(flag, dest=f"{name}_{r}", nargs="*", type=Path, default=[],
                            help="score_items.py outputs, one per pilot bundle")
    ap.add_argument("--out", type=Path)
    o = ap.parse_args(argv)
    try:
        key, key_sha = SI.load_key()
        sets = {name: {r: run_set(getattr(o, f"{name}_{r}"), key, key_sha) for r in runs} for name, runs in SETS}
    except (Refused, SI.KeyRefused) as ex:
        print(f"refused: {ex}", file=sys.stderr)
        return 2
    res = {"format": FORMAT, "key_sha256": key_sha, "run_sets": sets, **decide(sets)}
    if o.out:
        o.out.write_text(SI.dumps(res), encoding="utf-8")
    sys.stdout.write(summary(res))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
