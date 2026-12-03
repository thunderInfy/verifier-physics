"""Extraction agreement for round 1 (benchmark/ARTIFACT_PREREG.md, section 2.1 and section 12, 2026-12-03 PIN
extraction). Every agreement figure of the extraction is computed here, mechanically; no model computes one.

Input: a directory with one subdirectory per chunk (named as in readj_chunks.json, "<owner>__<name>__c<i>of<k>"),
each holding
  record_P.json, record_Q.json   two extractor records (schema: briefs/extractor_T.md)
  adjudicated.json               the adjudicated record with `matching` and `unmatched` (briefs/adjudicator_T.md)
  record_L.json                  optional: the collector record; if present its ids are checked against the matching
  readj.json                     optional: the blind re-adjudication (extractor schema), drawn chunks only

Definitions (all counts are pooled over the chunks given, and also reported per chunk):

Records are checked first; the script refuses (exit 2) if any region id occurs twice in a record, if a record holds a
region id the adjudicated record lacks, if an adjudicated artifact id is missing from `matching` or occurs twice,
or if any P, Q (or L, when record_L.json is given) artifact id is not in exactly one place of `matching` /
`unmatched`, or `matching` / `unmatched` names an id the record does not hold. An adjudicated artifact with two
entries at one `pos` is also refused.

Entry. An entry is keyed by its `pos`. Two entries agree iff `text`, `file`, `line` and `factors` (absent = null)
are all equal; text equal with a different line is a disagreement (counted also as `text_equal_line_differs`).
  - Universe: the entries of adjudicated artifacts with type_T true.
  - P vs Q raw agreement: positions where both P and Q (through their matched artifacts) hold an entry and the two
    agree, over all positions of the universe. Positions where both lack the entry are counted apart.
  - Error rate of X (P, Q, or the re-adjudicator) against the adjudicated record: positions where X's matched
    artifact has no entry (`missing`, also when the artifact is unmatched) or an entry that does not agree
    (`mismatch`), over all positions of the universe. Entries of X's matched artifact at a position the adjudicated
    artifact lacks are `extra`, counted apart (not in the rate). If X holds two entries at one pos, the first counts
    and the rest are `extra`.

Artifact. Universe: all adjudicated artifacts, and separately those with type_T true. X's artifact agrees with Y's
iff both exist and `form`, `type_T`, `step_code` (absent = false), `inactive` (absent = false) are equal and, when
type_T is true, their entry maps (pos -> text, file, line, factors) are equal.
  - P vs Q raw agreement over the universe; error rate of X = adjudicated artifacts X has no agreeing artifact for.
  - Found only by the adjudicator: matched with P_id and Q_id both null. Extra artifacts: `unmatched` P / Q.

Region. Outcome category = "artifacts" if `outcome` is "artifacts", else the pass-over `reason` text (a region
missing from a record gets "<missing>"). Over the adjudicated regions: P vs Q raw agreement and Cohen's kappa with
the k x k table; P vs adjudicated and Q vs adjudicated likewise.

Re-adjudication. The blind re-adjudicator has no matching, so its artifacts are matched to the adjudicated ones
mechanically: same `file` and overlapping `lines`, one to one, taking pairs in order of (identical lines first,
then larger overlap, then adjudicated artifact id, then re-adjudicator artifact id). The three levels are then
computed as for an extractor against the adjudicated record, on the chunks that have readj.json.

Cohen's kappa: (p_o - p_e) / (1 - p_e) with p_e from the row and column marginals; null when p_e = 1.

Usage: uv run python benchmark/artifact_harvest/extraction_agreement.py <dir> [--json OUT.json] [--md OUT.md]
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

MISSING = "<missing>"


class RecordError(Exception):
    """A record or matching is inconsistent; the script refuses."""


# ---------------------------------------------------------------- record access

def regions(rec: dict, who: str) -> dict:
    out = {}
    for r in rec.get("regions", []):
        rid = r["id"]
        if rid in out:
            raise RecordError(f"{who}: region id {rid!r} occurs twice")
        out[rid] = r
    return out


def artifacts(rec: dict, who: str) -> dict:
    out = {}
    for r in rec.get("regions", []):
        for a in r.get("artifacts") or []:
            aid = a["artifact_id"]
            if aid in out:
                raise RecordError(f"{who}: artifact id {aid!r} occurs twice")
            out[aid] = a
    return out


def category(region: dict | None) -> str:
    if region is None:
        return MISSING
    if region.get("outcome") == "artifacts":
        return "artifacts"
    return str(region.get("reason"))


def entry_key(e: dict) -> tuple:
    return (e.get("text"), e.get("file"), e.get("line"), _freeze(e.get("factors")))


def _freeze(x):
    return tuple(x) if isinstance(x, list) else x


def entry_map(a: dict | None, who: str, strict: bool) -> tuple[dict, int]:
    """pos -> entry; and the number of duplicate-pos entries (refused if strict)."""
    if a is None:
        return {}, 0
    out, dup = {}, 0
    for e in a.get("entries") or []:
        p = e.get("pos")
        if p in out:
            if strict:
                raise RecordError(f"{who}: artifact {a.get('artifact_id')!r} has two entries at {p!r}")
            dup += 1
            continue
        out[p] = e
    return out, dup


def attrs(a: dict) -> tuple:
    return (a.get("form"), a.get("type_T"), bool(a.get("step_code", False)), bool(a.get("inactive", False)))


def artifact_agrees(x: dict | None, y: dict | None) -> bool:
    if x is None or y is None or attrs(x) != attrs(y):
        return False
    if not y.get("type_T"):
        return True
    mx, _ = entry_map(x, "", False)
    my, _ = entry_map(y, "", False)
    return {p: entry_key(e) for p, e in mx.items()} == {p: entry_key(e) for p, e in my.items()}


# ---------------------------------------------------------------- matching

def check_matching(adj: dict, recs: dict[str, dict]) -> dict[str, dict[str, str | None]]:
    """For each label in recs (P, Q, maybe L): adjudicated id -> that record's id (or None). Refuses on any
    inconsistency."""
    adj_arts = artifacts(adj, "adjudicated")
    adj_regions = regions(adj, "adjudicated")
    for lab, rec in recs.items():
        extra = set(regions(rec, lab)) - set(adj_regions)
        if extra:
            raise RecordError(f"{lab}: region ids not in the adjudicated record: {sorted(extra)}")
    matching = adj.get("matching")
    unmatched = adj.get("unmatched")
    if not isinstance(matching, list) or not isinstance(unmatched, dict):
        raise RecordError("adjudicated: `matching` (list) and `unmatched` (object) are required")
    seen_adj = Counter(m.get("artifact_id") for m in matching)
    if set(seen_adj) != set(adj_arts) or any(v != 1 for v in seen_adj.values()):
        missing = sorted(set(adj_arts) - set(seen_adj))
        unknown = sorted(str(x) for x in set(seen_adj) - set(adj_arts))
        twice = sorted(str(k) for k, v in seen_adj.items() if v > 1)
        raise RecordError(f"adjudicated: matching must list every adjudicated artifact once "
                          f"(missing {missing}, unknown {unknown}, twice {twice})")
    out = {}
    for lab, rec in recs.items():
        ids = set(artifacts(rec, lab))
        placed = Counter()
        m = {}
        for row in matching:
            xid = row.get(f"{lab}_id")
            m[row["artifact_id"]] = xid
            if xid is not None:
                placed[xid] += 1
        for xid in unmatched.get(lab) or []:
            placed[xid] += 1
        unknown = sorted(str(x) for x in set(placed) - ids)
        missing = sorted(ids - set(placed))
        twice = sorted(str(k) for k, v in placed.items() if v > 1)
        if unknown or missing or twice:
            raise RecordError(f"{lab}: every artifact id must be in matching/unmatched exactly once "
                              f"(not placed {missing}, unknown {unknown}, placed twice {twice})")
        out[lab] = m
    return out


def overlap(a: dict, b: dict) -> int:
    (a0, a1), (b0, b1) = a["lines"], b["lines"]
    return min(a1, b1) - max(a0, b0) + 1


def mechanical_matching(adj_arts: dict, x_arts: dict) -> dict[str, str | None]:
    """Re-adjudicator matching: same file, overlapping lines, one to one (see the module docstring)."""
    pairs = []
    for aid, a in adj_arts.items():
        for xid, x in x_arts.items():
            if a.get("file") == x.get("file") and a.get("lines") and x.get("lines"):
                ov = overlap(a, x)
                if ov > 0:
                    same = list(a["lines"]) == list(x["lines"])
                    pairs.append((0 if same else 1, -ov, str(aid), str(xid), aid, xid))
    pairs.sort()
    m: dict = {aid: None for aid in adj_arts}
    used = set()
    for *_, aid, xid in pairs:
        if m[aid] is None and xid not in used:
            m[aid] = xid
            used.add(xid)
    return m


# ---------------------------------------------------------------- counting

def zero_entry(labels: list[str]) -> dict:
    d = {"positions": 0}
    if labels == ["P", "Q"]:
        d |= {"pq_agree": 0, "pq_both_missing": 0, "pq_text_equal_line_differs": 0}
    return d | {f"{x}_{k}": 0 for x in labels for k in ("missing", "mismatch", "extra", "text_equal_line_differs")}


def zero_artifact(labels: list[str]) -> dict:
    d = {"artifacts": 0, **({"pq_agree": 0} if labels == ["P", "Q"] else {}), **{f"{x}_wrong": 0 for x in labels}}
    out = {"all": d, "type_T": dict(d), "found_by_adjudicator_flag": 0}
    if labels == ["P", "Q"]:
        out["found_only_by_adjudicator"] = 0
    return out | {f"{x}_extra_artifacts": 0 for x in labels}


def compare_entries(ref: dict, x_art: dict | None, label: str, cnt: dict) -> dict:
    """Count X's entries against the adjudicated map `ref` (pos -> entry). Returns X's map."""
    xm, dup = entry_map(x_art, label, False)
    cnt[f"{label}_extra"] += dup + len(set(xm) - set(ref))
    for p, e in ref.items():
        xe = xm.get(p)
        if xe is None:
            cnt[f"{label}_missing"] += 1
        elif entry_key(xe) != entry_key(e):
            cnt[f"{label}_mismatch"] += 1
            if xe.get("text") == e.get("text") and xe.get("file") == e.get("file"):
                cnt[f"{label}_text_equal_line_differs"] += 1
    return xm


def count_chunk(adj: dict, x_recs: dict[str, dict], match: dict[str, dict]) -> dict:
    """Entry, artifact and region counts of the records x_recs (labels P and Q, or R alone) against adj."""
    labels = list(x_recs)
    adj_arts = artifacts(adj, "adjudicated")
    x_arts = {lab: artifacts(rec, lab) for lab, rec in x_recs.items()}
    ent = zero_entry(labels)
    art = zero_artifact(labels)
    pq = labels == ["P", "Q"]

    for aid, a in adj_arts.items():
        xs = {lab: (x_arts[lab].get(match[lab][aid]) if match[lab][aid] is not None else None) for lab in labels}
        groups = ["all"] + (["type_T"] if a.get("type_T") else [])
        for g in groups:
            art[g]["artifacts"] += 1
            for lab in labels:
                if not artifact_agrees(xs[lab], a):
                    art[g][f"{lab}_wrong"] += 1
            if pq and artifact_agrees(xs["P"], xs["Q"]) and xs["P"] is not None:
                art[g]["pq_agree"] += 1
        if a.get("found_by_adjudicator"):
            art["found_by_adjudicator_flag"] += 1
        if pq and match["P"][aid] is None and match["Q"][aid] is None:
            art["found_only_by_adjudicator"] += 1
        if not a.get("type_T"):
            continue
        ref, _ = entry_map(a, "adjudicated", True)
        maps = {lab: compare_entries(ref, xs[lab], lab, ent) for lab in labels}
        ent["positions"] += len(ref)
        if pq:
            for p in ref:
                pe, qe = maps["P"].get(p), maps["Q"].get(p)
                if pe is None and qe is None:
                    ent["pq_both_missing"] += 1
                elif pe is not None and qe is not None:
                    if entry_key(pe) == entry_key(qe):
                        ent["pq_agree"] += 1
                    elif pe.get("text") == qe.get("text") and pe.get("file") == qe.get("file"):
                        ent["pq_text_equal_line_differs"] += 1
    if pq:
        un = adj.get("unmatched") or {}
        art["P_extra_artifacts"] = len(un.get("P") or [])
        art["Q_extra_artifacts"] = len(un.get("Q") or [])
    else:
        lab = labels[0]
        art[f"{lab}_extra_artifacts"] = len(set(x_arts[lab]) - {v for v in match[lab].values() if v is not None})

    adj_regions = regions(adj, "adjudicated")
    x_regions = {lab: regions(rec, lab) for lab, rec in x_recs.items()}
    reg = []
    for rid, r in adj_regions.items():
        reg.append({"A": category(r), **{lab: category(x_regions[lab].get(rid)) for lab in labels}})
    return {"entry": ent, "artifact": art, "region": reg}


def kappa(pairs: list[tuple[str, str]]) -> dict:
    n = len(pairs)
    cats = sorted({c for p in pairs for c in p})
    table = {a: {b: 0 for b in cats} for a in cats}
    for a, b in pairs:
        table[a][b] += 1
    if n == 0:
        return {"n": 0, "categories": cats, "table": table, "raw_agreement": None, "kappa": None}
    po = sum(table[c][c] for c in cats) / n
    pe = sum(sum(table[c].values()) * sum(table[r][c] for r in cats) for c in cats) / (n * n)
    k = None if pe == 1 else (po - pe) / (1 - pe)
    return {"n": n, "categories": cats, "table": table, "raw_agreement": po, "kappa": k}


def _rate(num: int, den: int):
    return None if den == 0 else num / den


def summarize(parts: list[dict], labels: list[str]) -> dict:
    ent: Counter = Counter()
    art = {"all": Counter(), "type_T": Counter()}
    art_other: Counter = Counter()
    reg = []
    for p in parts:
        ent.update(p["entry"])
        for g in ("all", "type_T"):
            art[g].update(p["artifact"][g])
        art_other.update({k: v for k, v in p["artifact"].items() if not isinstance(v, dict)})
        reg.extend(p["region"])
    n = ent["positions"]
    entry = {"counts": dict(ent)}
    if labels == ["P", "Q"]:
        entry["pq_raw_agreement"] = _rate(ent["pq_agree"], n)
    for lab in labels:
        entry[f"{lab}_error_rate"] = _rate(ent[f"{lab}_missing"] + ent[f"{lab}_mismatch"], n)
    artifact = {"counts": {g: dict(art[g]) for g in art} | dict(art_other)}
    for g in ("all", "type_T"):
        m = art[g]["artifacts"]
        if labels == ["P", "Q"]:
            artifact[f"{g}_pq_raw_agreement"] = _rate(art[g]["pq_agree"], m)
        for lab in labels:
            artifact[f"{g}_{lab}_error_rate"] = _rate(art[g][f"{lab}_wrong"], m)
    region = {}
    if labels == ["P", "Q"]:
        region["P_vs_Q"] = kappa([(r["P"], r["Q"]) for r in reg])
    for lab in labels:
        region[f"{lab}_vs_adjudicated"] = kappa([(r[lab], r["A"]) for r in reg])
    return {"entry": entry, "artifact": artifact, "region": region}


# ---------------------------------------------------------------- driver

def load(path: Path) -> dict:
    return json.loads(path.read_text())


def analyse(root: Path) -> dict:
    chunks = sorted(d.name for d in root.iterdir() if d.is_dir() and (d / "adjudicated.json").exists())
    if not chunks:
        raise RecordError(f"no chunk directory with adjudicated.json under {root}")
    main_parts, readj_parts, per_chunk, readj_chunks = [], [], {}, []
    for name in chunks:
        d = root / name
        adj = load(d / "adjudicated.json")
        recs = {"P": load(d / "record_P.json"), "Q": load(d / "record_Q.json")}
        checked = dict(recs)
        if (d / "record_L.json").exists():
            checked["L"] = load(d / "record_L.json")
        try:
            match = check_matching(adj, checked)
        except RecordError as e:
            raise RecordError(f"{name}: {e}") from None
        part = count_chunk(adj, recs, match)
        main_parts.append(part)
        per_chunk[name] = summarize([part], ["P", "Q"])
        if (d / "readj.json").exists():
            readj = load(d / "readj.json")
            try:
                extra = set(regions(readj, "R")) - set(regions(adj, "adjudicated"))
                if extra:
                    raise RecordError(f"R: region ids not in the adjudicated record: {sorted(extra)}")
                rm = {"R": mechanical_matching(artifacts(adj, "adjudicated"), artifacts(readj, "R"))}
            except RecordError as e:
                raise RecordError(f"{name}: {e}") from None
            readj_parts.append(count_chunk(adj, {"R": readj}, rm))
            readj_chunks.append(name)
    out = {"chunks": chunks, "pooled": summarize(main_parts, ["P", "Q"]), "per_chunk": per_chunk,
           "readj_chunks": readj_chunks}
    out["readj"] = summarize(readj_parts, ["R"]) if readj_parts else None
    return out


def _f(x) -> str:
    return "n/a" if x is None else f"{x:.3f}"


def markdown(res: dict) -> str:
    p = res["pooled"]
    e, a, r = p["entry"], p["artifact"], p["region"]
    ec, ac = e["counts"], a["counts"]
    lines = [
        f"# Extraction agreement ({len(res['chunks'])} chunks)", "",
        "| level | n | P vs Q raw agreement | Cohen's kappa P vs Q | P error rate vs adjudicated "
        "| Q error rate vs adjudicated | other |",
        "|---|---|---|---|---|---|---|",
        f"| entry (adjudicated type-T entries) | {ec['positions']} | {_f(e['pq_raw_agreement'])} | | "
        f"{_f(e['P_error_rate'])} | {_f(e['Q_error_rate'])} | missing P/Q {ec['P_missing']}/{ec['Q_missing']}, "
        f"mismatch P/Q {ec['P_mismatch']}/{ec['Q_mismatch']} (text equal, line differs P/Q "
        f"{ec['P_text_equal_line_differs']}/{ec['Q_text_equal_line_differs']}), extra P/Q "
        f"{ec['P_extra']}/{ec['Q_extra']}, both missing {ec['pq_both_missing']} |",
    ]
    for g, title in (("type_T", "artifact (adjudicated type T)"), ("all", "artifact (all adjudicated)")):
        lines.append(f"| {title} | {ac[g]['artifacts']} | {_f(a[f'{g}_pq_raw_agreement'])} | | "
                     f"{_f(a[f'{g}_P_error_rate'])} | {_f(a[f'{g}_Q_error_rate'])} | "
                     + (f"found only by adjudicator {ac['found_only_by_adjudicator']}, extra P/Q "
                        f"{ac['P_extra_artifacts']}/{ac['Q_extra_artifacts']} |" if g == "all" else "|"))
    lines.append(f"| region outcome | {r['P_vs_Q']['n']} | {_f(r['P_vs_Q']['raw_agreement'])} | "
                 f"{_f(r['P_vs_Q']['kappa'])} | {_f(1 - r['P_vs_adjudicated']['raw_agreement'])} "
                 f"(kappa {_f(r['P_vs_adjudicated']['kappa'])}) | "
                 f"{_f(1 - r['Q_vs_adjudicated']['raw_agreement'])} (kappa {_f(r['Q_vs_adjudicated']['kappa'])}) | |"
                 if r["P_vs_Q"]["n"] else "| region outcome | 0 | | | | | |")
    if res["readj"]:
        q = res["readj"]
        qe, qa, qr = q["entry"], q["artifact"], q["region"]["R_vs_adjudicated"]
        lines += ["", f"Blind re-adjudication vs adjudicated ({', '.join(res['readj_chunks'])})", "",
                  "| level | n | error rate | other |", "|---|---|---|---|",
                  f"| entry | {qe['counts']['positions']} | {_f(qe['R_error_rate'])} | extra "
                  f"{qe['counts']['R_extra']} |",
                  f"| artifact (type T) | {qa['counts']['type_T']['artifacts']} | {_f(qa['type_T_R_error_rate'])} | |",
                  f"| artifact (all) | {qa['counts']['all']['artifacts']} | {_f(qa['all_R_error_rate'])} | extra "
                  f"{qa['counts']['R_extra_artifacts']} |",
                  f"| region outcome | {qr['n']} | "
                  f"{_f(None if qr['raw_agreement'] is None else 1 - qr['raw_agreement'])} | kappa {_f(qr['kappa'])} |"]
    lines += ["", "Region outcome table, P (rows) vs Q (columns):", ""]
    t = r["P_vs_Q"]
    cats = t["categories"]
    lines.append("| P \\ Q | " + " | ".join(cats) + " |")
    lines.append("|---" * (len(cats) + 1) + "|")
    for c in cats:
        lines.append(f"| {c} | " + " | ".join(str(t["table"][c][d]) for d in cats) + " |")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    args = list(argv)
    opts = {}
    for flag in ("--json", "--md"):
        if flag in args:
            i = args.index(flag)
            opts[flag] = Path(args[i + 1])
            del args[i:i + 2]
    if len(args) != 1:
        print(__doc__)
        return 2
    try:
        res = analyse(Path(args[0]))
    except RecordError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    md = markdown(res)
    if "--json" in opts:
        opts["--json"].write_text(json.dumps(res, indent=1) + "\n")
    if "--md" in opts:
        opts["--md"].write_text(md)
    print(md, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
