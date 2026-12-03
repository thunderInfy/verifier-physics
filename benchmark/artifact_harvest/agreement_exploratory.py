"""EXPLORATORY extraction-agreement rows (requirement 14 of the round-1 follow-up). Not a headline: the headline is
extraction_agreement.py's pooled output, which this script does not change (it imports that pinned script and calls
its functions; it edits nothing and writes no file of it).

    uv run python benchmark/artifact_harvest/agreement_exploratory.py DIR [--json OUT.json] [--md OUT.md]

DIR has the layout extraction_agreement.py reads (one subdirectory per chunk, "<owner>__<name>__c<i>of<k>", holding
record_P.json, record_Q.json, adjudicated.json). The repository of a chunk is its name without the "__c<i>of<k>"
suffix.

ROWS, all labelled EXPLORATORY:
  (1) Repository-weighted entry agreement: P vs Q raw entry agreement computed per repository (agreeing positions /
      positions, the definitions of extraction_agreement.py, by its count_chunk) and averaged with each repository
      weighted equally (repositories with no position are left out and named). Printed beside the pooled number
      (the headline definition) so a reader sees whether one file drives the pooled number.
  (2) Only when one repository ALONE drives the pooled number, defined mechanically as holding more than half of the
      pooled positions: the pooled agreement with that repository excluded, labelled with its name. Otherwise one
      sentence says no repository holds more than half of the positions.
  (3) Disagreement causes in two buckets, per repository, from the adjudicated record's `ambiguous` flag (the only
      mechanical trace of the cause the records carry): a position of an adjudicated artifact marked `ambiguous: true`
      (the adjudicator found that the source allows two readings under our rules) counts under "brief ambiguity
      (our wording)"; any other position counts under "extractor deviated from a clear brief rule". Counted for P vs
      Q (positions where the two do not agree, one missing included; both missing counted apart) and for each of P
      and Q against the adjudicated record (missing + mismatch, as in the error rate).
  (4) Invented off-schema fields per repository: distinct unknown fields (G1 of loader.py, the whitelist of the two
      briefs) in the P, Q and adjudicated records, each record counted apart.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import loader as LO                                       # noqa: E402


def _load_ea():
    name = "extraction_agreement"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, HERE / "extraction_agreement.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


EA = _load_ea()
LABEL = "EXPLORATORY"
BUCKETS = ("brief ambiguity (our wording)", "extractor deviated from a clear brief rule")


def repo_of(chunk: str) -> str:
    head, sep, tail = chunk.rpartition("__c")
    return head if sep and "of" in tail else chunk


def _unknown_fields(rec) -> set:
    """Distinct invented off-schema fields of one record (G1 whitelist; the region/artifact/entry where they occur)."""
    out = set()
    rp, regp = LO.record_schema(rec)
    out.update(p for p in rp if "unknown field" in p)
    for n, r in enumerate(rec.get("regions") or [] if isinstance(rec, dict) else []):
        out.update(f"{p}" for p in regp.get(n, []) if "unknown field" in p)
        if not isinstance(r, dict):
            continue
        for a in r.get("artifacts") or []:
            aid = a.get("artifact_id") if isinstance(a, dict) else None
            out.update(f"{aid}: {p}" for p in LO.artifact_schema(a) if "unknown field" in p)
    return out


def analyse(root: Path) -> dict:
    chunks = sorted(d.name for d in Path(root).iterdir() if d.is_dir() and (d / "adjudicated.json").exists())
    if not chunks:
        raise EA.RecordError(f"no chunk directory with adjudicated.json under {root}")
    per_repo = defaultdict(Counter)
    buckets = defaultdict(Counter)
    off = defaultdict(Counter)
    for name in chunks:
        d = Path(root) / name
        repo = repo_of(name)
        adj = EA.load(d / "adjudicated.json")
        recs = {"P": EA.load(d / "record_P.json"), "Q": EA.load(d / "record_Q.json")}
        match = EA.check_matching(adj, recs)
        part = EA.count_chunk(adj, recs, match)
        per_repo[repo]["positions"] += part["entry"]["positions"]
        per_repo[repo]["pq_agree"] += part["entry"]["pq_agree"]
        x_arts = {lab: EA.artifacts(rec, lab) for lab, rec in recs.items()}
        for aid, a in EA.artifacts(adj, "adjudicated").items():
            if not a.get("type_T"):
                continue
            bucket = BUCKETS[0] if a.get("ambiguous") is True else BUCKETS[1]
            ref, _ = EA.entry_map(a, "adjudicated", True)
            maps = {}
            for lab in recs:
                xid = match[lab][aid]
                maps[lab], _ = EA.entry_map(x_arts[lab].get(xid) if xid is not None else None, lab, False)
            for p, e in ref.items():
                pe, qe = maps["P"].get(p), maps["Q"].get(p)
                if pe is None and qe is None:
                    buckets[repo][(bucket, "P vs Q: both missing")] += 1
                elif pe is None or qe is None or EA.entry_key(pe) != EA.entry_key(qe):
                    buckets[repo][(bucket, "P vs Q: disagree")] += 1
                for lab, xe in (("P", pe), ("Q", qe)):
                    if xe is None or EA.entry_key(xe) != EA.entry_key(e):
                        buckets[repo][(bucket, f"{lab} vs adjudicated: wrong")] += 1
        for lab, rec in (("P", recs["P"]), ("Q", recs["Q"]), ("adjudicated", adj)):
            off[repo][lab] += len(_unknown_fields(rec))
    rates = {r: c["pq_agree"] / c["positions"] for r, c in per_repo.items() if c["positions"]}
    tot_pos = sum(c["positions"] for c in per_repo.values())
    tot_agree = sum(c["pq_agree"] for c in per_repo.values())
    pooled = tot_agree / tot_pos if tot_pos else None
    weighted = sum(rates.values()) / len(rates) if rates else None
    driver = next((r for r, c in per_repo.items() if tot_pos and c["positions"] * 2 > tot_pos), None)
    excluded = None
    if driver is not None:
        rest_pos = tot_pos - per_repo[driver]["positions"]
        rest_agree = tot_agree - per_repo[driver]["pq_agree"]
        excluded = {"repository": driver, "share_of_positions": per_repo[driver]["positions"] / tot_pos,
                    "pooled_without_it": rest_agree / rest_pos if rest_pos else None}
    return {"label": LABEL, "chunks": chunks,
            "per_repository": {r: dict(c) for r, c in sorted(per_repo.items())},
            "repositories_without_positions": sorted(r for r, c in per_repo.items() if not c["positions"]),
            "pooled_entry_pq_agreement": pooled, "repository_weighted_entry_pq_agreement": weighted,
            "driver_excluded": excluded,
            "disagreement_buckets": {r: {f"{b} | {k}": n for (b, k), n in sorted(c.items())}
                                     for r, c in sorted(buckets.items())},
            "invented_off_schema_fields": {r: dict(c) for r, c in sorted(off.items())}}


def _f(x):
    return "n/a" if x is None else f"{x:.4f}"


def markdown(res: dict) -> str:
    out = [f"## {LABEL}: extraction agreement, repository-weighted row and cause buckets (not the headline)", "",
           "| row | entry P vs Q agreement |", "|---|---|",
           f"| pooled (the headline definition, unchanged) | {_f(res['pooled_entry_pq_agreement'])} |",
           f"| {LABEL}: each repository weighted equally | {_f(res['repository_weighted_entry_pq_agreement'])} |"]
    ex = res["driver_excluded"]
    if ex:
        out.append(f"| {LABEL}: pooled with {ex['repository']} excluded (it holds "
                   f"{ex['share_of_positions']:.1%} of the positions) | {_f(ex['pooled_without_it'])} |")
    out += ["", "No repository holds more than half of the pooled positions." if not ex else ""]
    if res["repositories_without_positions"]:
        out.append("Repositories with no position (left out of the weighted row): "
                   + ", ".join(res["repositories_without_positions"]) + ".")
    out += ["", "### Per repository", "", "| repository | positions | P vs Q agree | rate |", "|---|---|---|---|"]
    for r, c in res["per_repository"].items():
        out.append(f"| {r} | {c['positions']} | {c['pq_agree']} | "
                   f"{_f(c['pq_agree'] / c['positions']) if c['positions'] else 'n/a'} |")
    out += ["", "### Disagreement causes (bucket from the adjudicator's `ambiguous` flag)", "",
            "| repository | bucket | what | positions |", "|---|---|---|---|"]
    for r, c in res["disagreement_buckets"].items():
        for k, n in c.items():
            b, what = k.split(" | ")
            out.append(f"| {r} | {b} | {what} | {n} |")
    out += ["", "### Invented off-schema fields (distinct, per record)", "",
            "| repository | P | Q | adjudicated |", "|---|---|---|---|"]
    for r, c in res["invented_off_schema_fields"].items():
        out.append(f"| {r} | {c.get('P', 0)} | {c.get('Q', 0)} | {c.get('adjudicated', 0)} |")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("dir")
    ap.add_argument("--json")
    ap.add_argument("--md")
    a = ap.parse_args(argv)
    try:
        res = analyse(Path(a.dir))
    except EA.RecordError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    md = markdown(res)
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    if a.md:
        Path(a.md).write_text(md)
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
