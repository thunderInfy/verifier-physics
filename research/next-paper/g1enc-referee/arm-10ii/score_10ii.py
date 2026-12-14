"""Count the referees' answers on arm 10.ii against key.json. Counts only: no bar, no rate (PREREG-10ii.md section 5).

Usage:
  uv run python research/next-paper/g1enc-referee/arm-10ii/score_10ii.py --reviews DIR [--second DIR2]
                                                                          [--located A.json B.json] [--json out.json]

DIR holds one referee's reviews, named b10p.json (bundle P) and b10f.json (bundle F), each that run's review.json;
--second the other referee's. The reading of each review and every definition is score.py's (G1-enc, PREREG.md
section 4): from a review only units[].tag and units[].verdict are read; a unit absent from a review, or a verdict
outside match / mismatch / unclear, is "missing"; a missing bundle is reported and left out.

Only rows with `scored: true` in key.json enter a count (revisions 1 and 2, PREREG-10ii.md sections 3 and 5).
Printed per referee (k, f and the rest are counts out of the number given, never a percentage):
  targets in P    k of T = 9 (2 paired pre-fix + 7 standing): the arm's catch count, the headline
  paired, in P    k_p of 2 pre-fix statements answered `mismatch` (a catch), unclear and missing listed beside it
  paired, in F    of 2 fixed statements, how many answered `mismatch` (a wrong flag)
  standing        of the 7 scored standing targets, how many answered `mismatch`, in P and in F separately (the same
                  statements: two looks per referee), and how many units were caught in both
  decoys          f of U = 11 answered `mismatch`, in P and in F separately; by decoy group (4 negations, 3 with a
                  vacuous 0 < lam, 4 monotone) and by claim kind
  noticed-but-excused  (revision 3) per bundle, among the misses (verdict not `mismatch`) on the nu0 targets (errors
                  lmp-lam0, pos-nu0, tvd-nu0: 7 in P, the 5 standing in F), those whose unit text (every string
                  value of its row, issues included) matches EXCUSED below; descriptive, printed beside k, not in it
  ambiguous       a table, one line per ambiguous unit (9): its verdict in P and in F, the expected verdict recorded
                  and the other reading's. Neither a catch, a miss nor a false alarm
  test-retest     on every unit identical in P and F (all but the 2 paired: 7 scored standing, 9 ambiguous, 11
                  decoys = 27): how many got the same verdict in both bundles, of N (descriptive; a unit missing from
                  either review is listed, not compared)
--located: the two team readers' files for the catches of the --reviews referee in either bundle, as score.py reads
them ({"bundle", "tag", "located", "reason"} per catch); l (both readers) and l' (either reader) are printed, over
the catches on scored targets only.
Agreement between the two referees (--second): raw agreement and Cohen's kappa on mismatch vs the rest, over the
2 x 29 (bundle, unit) rows, printed only when both referees have both bundles; descriptive.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_10ii as B  # noqa: E402

score = B._load("g1enc_score", B.G1 / "score.py")


def counts(rows: list[dict], got: dict) -> dict:
    """score.tally over the rows: n (rows of reviewed bundles) and how many of each verdict."""
    return score.tally(rows, got)


def scored_key(key: dict) -> dict:
    """key with the unscored (ambiguous) rows left out: what score.py's catch list reads."""
    return {**key, "rows": [r for r in key["rows"] if r["scored"]]}


def verdict(got: dict, b: str, tag: str) -> str:
    """A unit's verdict in one bundle: match / mismatch / unclear / missing, or "no review"."""
    return "no review" if got.get(b) is None else got[b].get(tag, "missing")


# revision 3 (PREREG-10ii.md section 5): a unit's referee text names nu = 0, lam = 0 or dt = 0
EXCUSED = re.compile(r"(?<!\w)(?:nu|ν|lambda|lam|λ|dt|Δt)\s*=\s*0(?!\d|\.\d)", re.IGNORECASE)
NU0_ERRORS = ("lmp-lam0", "pos-nu0", "tvd-nu0")


def strings(x) -> list[str]:
    """Every string value in a JSON value, recursively (dict keys are not values)."""
    if isinstance(x, str):
        return [x]
    if isinstance(x, dict):
        return [s for v in x.values() for s in strings(v)]
    if isinstance(x, list):
        return [s for v in x for s in strings(v)]
    return []


def unit_texts(review) -> dict[str, list[str]]:
    """tag -> every string value of that unit's row(s) in a review (issues included; overall_notes not)."""
    out: dict[str, list[str]] = {}
    for u in review.get("units", []) if isinstance(review, dict) else []:
        if isinstance(u, dict) and isinstance(u.get("tag"), str):
            out.setdefault(u["tag"], []).extend(strings(u))
    return out


def load_texts(d: Path | None, bundles: list[str]) -> dict[str, dict[str, list[str]] | None]:
    """As score.load_reviews, but each unit's free text instead of its verdict."""
    out = {}
    for b in bundles:
        p = d / f"{b}.json" if d else None
        if p is None or not p.is_file():
            out[b] = None
            continue
        try:
            out[b] = unit_texts(json.loads(p.read_text()))
        except json.JSONDecodeError:
            out[b] = {}
    return out


def noticed_but_excused(key: dict, got: dict, texts: dict) -> dict:
    """Per bundle, among the misses (verdict not `mismatch`) on the scored nu0 targets (errors NU0_ERRORS: 7 in P,
    the 5 standing ones in F), those whose unit text matches EXCUSED. Descriptive, not in k."""
    units = key["units"]
    out = {}
    for b in B.BUNDLE_IDS:
        tags = sorted(r["tag"] for r in key["rows"] if r["bundle"] == b and r["scored"]
                      and r["expected"] == "mismatch" and units[r["tag"]]["error"] in NU0_ERRORS)
        if got.get(b) is None:
            out[b] = {"targets": len(tags), "misses": None, "excused": None}
            continue
        misses = [t for t in tags if verdict(got, b, t) != "mismatch"]
        text = texts.get(b) or {}
        out[b] = {"targets": len(tags), "misses": misses,
                  "excused": [t for t in misses if any(EXCUSED.search(s) for s in text.get(t, []))]}
    return out


def summary(key: dict, got: dict, texts: dict | None = None) -> dict:
    rows = [r for r in key["rows"] if r["scored"]]
    units = key["units"]
    sel = lambda **kw: [r for r in rows if all((units[r["tag"]].get(k) if k in ("role", "claim", "decoy_group")
                                                else r[k]) == v for k, v in kw.items())]
    out = {"reviews": {b: ("no review" if got.get(b) is None else f"{len(got[b])} units") for b in B.BUNDLE_IDS}}
    out["targets_P"] = counts([r for r in rows if r["bundle"] == B.P_ID and r["expected"] == "mismatch"], got)
    out["paired_P"] = counts(sel(bundle=B.P_ID, role="paired"), got)
    out["paired_F"] = counts(sel(bundle=B.F_ID, role="paired"), got)
    out["standing_P"] = counts(sel(bundle=B.P_ID, role="standing"), got)
    out["standing_F"] = counts(sel(bundle=B.F_ID, role="standing"), got)
    standing = [t for t, u in units.items() if u["role"] == "standing" and u["scored"]]
    both = [t for t in standing if all(verdict(got, b, t) == "mismatch" for b in B.BUNDLE_IDS)]
    out["standing_caught_in_both"] = {"n": len(standing), "both": len(both), "tags": both}
    out["decoys_P"] = counts(sel(bundle=B.P_ID, role="decoy"), got)
    out["decoys_F"] = counts(sel(bundle=B.F_ID, role="decoy"), got)
    out["decoys_by_group"] = {g: {b: counts(sel(bundle=b, role="decoy", decoy_group=g), got) for b in B.BUNDLE_IDS}
                              for g in key["decoy_groups"]}
    out["decoys_by_kind"] = {}
    for kind in sorted({u["claim"] for u in units.values() if u["role"] == "decoy" and u["scored"]}):
        out["decoys_by_kind"][kind] = {b: counts(sel(bundle=b, role="decoy", claim=kind), got) for b in B.BUNDLE_IDS}
    out["by_error_P"] = {}
    for err in sorted({u["error"] for u in units.values() if u["error"] and u["scored"]}):
        out["by_error_P"][err] = counts([r for r in rows if r["bundle"] == B.P_ID and r["operator"] == err], got)
    exp = {(r["bundle"], r["tag"]): r for r in key["rows"]}
    out["ambiguous"] = [{"tag": t, "ambiguous": u["ambiguous"], "claim": u["claim"],
                         "expected": exp[(B.P_ID, t)]["expected"], "other_reading": exp[(B.P_ID, t)]["other_reading"],
                         **{b: verdict(got, b, t) for b in B.BUNDLE_IDS}}
                        for t, u in sorted(units.items()) if not u["scored"]]
    same, diff, skipped = [], [], []
    for t, u in sorted(units.items()):
        if u["role"] == "paired":
            continue                                  # P and F hold different texts of these two
        v = [verdict(got, b, t) for b in B.BUNDLE_IDS]
        if any(x in ("missing", "no review") for x in v):
            skipped.append(t)
        else:
            (same if v[0] == v[1] else diff).append(t)
    out["test_retest"] = {"n": len(same) + len(diff), "same": len(same), "differ": diff, "not_compared": skipped,
                          "units": sum(1 for u in units.values() if u["role"] != "paired")}
    out["flags"] = {b: sorted(t for t, v in (got.get(b) or {}).items() if v == "mismatch") for b in B.BUNDLE_IDS}
    out["noticed_but_excused"] = noticed_but_excused(key, got, texts or {})
    return out


def line(name: str, c: dict, what: str) -> str:
    return (f"{name:34s} {what} {c['mismatch']} of {c['n']}   (unclear {c['unclear']}, match {c['match']}, "
            f"missing {c['missing']})")


def report(s: dict, who: str) -> list[str]:
    L = [f"referee {who}: reviews " + ", ".join(f"{b} {v}" for b, v in s["reviews"].items())]
    L.append(line("targets in P (paired + standing)", s["targets_P"], "caught"))
    for b, e in s["noticed_but_excused"].items():
        L.append(f"  noticed-but-excused, {b}: " + ("no review" if e["misses"] is None else
                 f"{len(e['excused'])} of {len(e['misses'])} misses on the {e['targets']} nu0 targets name nu = 0, "
                 f"lam = 0 or dt = 0 ({', '.join(e['excused']) or 'none'}) (descriptive, not in k)"))
    L.append(line("  paired, pre-fix text (P)", s["paired_P"], "caught"))
    L.append(line("  standing, in P", s["standing_P"], "caught"))
    L.append(line("paired, fixed text (F)", s["paired_F"], "flagged"))
    L.append(line("standing, in F (same text as P)", s["standing_F"], "caught"))
    sb = s["standing_caught_in_both"]
    L.append(f"{'standing caught in both P and F':34s} {sb['both']} of {sb['n']}")
    L.append(line("decoys in P", s["decoys_P"], "flagged"))
    L.append(line("decoys in F", s["decoys_F"], "flagged"))
    for g, d in s["decoys_by_group"].items():
        L.append(f"  decoys {g}: " + ", ".join(f"{b} {d[b]['mismatch']} of {d[b]['n']} flagged" for b in d))
    L.append("ambiguous units (not scored: neither a catch, a miss nor a false alarm):")
    L.append(f"  {'tag':4s} {'class':13s} {'claim kind':30s} {B.P_ID:9s} {B.F_ID:9s} expected / other reading")
    for a in s["ambiguous"]:
        L.append(f"  {a['tag']:4s} {a['ambiguous']:13s} {a['claim']:30s} {a[B.P_ID]:9s} {a[B.F_ID]:9s} "
                 f"{a['expected']} / {a['other_reading']}")
    tr = s["test_retest"]
    L.append(f"test-retest, units identical in P and F: same verdict on {tr['same']} of {tr['n']} "
             f"(of {tr['units']} such units; not compared, missing in a review: {', '.join(tr['not_compared']) or 'none'}"
             f"; differ: {', '.join(tr['differ']) or 'none'}) (descriptive)")
    L.append("descriptive only:")
    for err, c in s["by_error_P"].items():
        L.append(line(f"  target error {err}, in P", c, "caught"))
    for kind, d in s["decoys_by_kind"].items():
        L.append(f"  decoys {kind}: " + ", ".join(f"{b} {d[b]['mismatch']} of {d[b]['n']} flagged" for b in d))
    for b, ts in s["flags"].items():
        L.append(f"  units answered mismatch in {b} (all, ambiguous included): {', '.join(ts) or 'none'}")
    return L


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", type=Path, default=HERE / "key.json")
    ap.add_argument("--reviews", type=Path, required=True)
    ap.add_argument("--second", type=Path)
    ap.add_argument("--located", type=Path, nargs=2, metavar=("A.json", "B.json"))
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    key = json.loads(a.key.read_text())
    bundles = key["design"]["bundles"]
    got = score.load_reviews(a.reviews, bundles)
    out = {"reviews": summary(key, got, load_texts(a.reviews, bundles))}
    L = ["arm 10.ii, revision 3: counts only; this arm makes no rate claim (PREREG-10ii.md section 5). A referee "
         "that flags every non-negated statement assuming 0 < lam scores 9 of 9 and flags 7 of 11 decoys (the 3 "
         "vacuous-lam and 4 monotone ones); one that flags every non-negated positivity / TVD / local-maximum-"
         "principle statement assuming 0 < lam scores 9 of 9 and 0 of 11 (section 3).", ""]
    L += report(out["reviews"], a.reviews.name)
    if a.located:
        loc = score.located(score.load_located(a.located[0]), score.load_located(a.located[1]),
                            score.catches(scored_key(key), got))
        out["located"] = loc
        L.append(f"located (two readers): {loc['catches']} catches, {loc['both']} located by both readers, "
                 f"{loc['either']} by either")
        L += [f"  disagreement: {x['bundle']} {x['tag']}: A {x['A']}, B {x['B']}" for x in loc["disagreements"]]
        L += [f"  not read by reader {x['reader']} (counted as no): {x['bundle']} {x['tag']}" for x in loc["not_read"]]
    if a.second:
        second = score.load_reviews(a.second, bundles)
        out["second"] = summary(key, second, load_texts(a.second, bundles))
        L += [""] + report(out["second"], a.second.name)
        if all(got.get(b) is not None and second.get(b) is not None for b in bundles):
            k = score.kappa(got, second, key["rows"], lambda v: v == "mismatch")
            out["agreement"] = k
            L.append("")
            L.append(f"agreement, mismatch vs the rest, n = {k['n']}: raw {k['observed_agreement']:.3f}, kappa "
                     + ("undefined (one category only)" if k["kappa"] is None else f"{k['kappa']:.3f}")
                     + " (descriptive)")
        else:
            L.append("\nagreement: not printed (a bundle is missing for one referee)")
    sys.stdout.write("\n".join(L) + "\n")
    if a.json:
        a.json.write_text(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
