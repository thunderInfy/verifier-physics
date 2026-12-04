"""EXPLORATORY, mechanical, not a pinned measurement: round-2 extraction agreement per chunk, the pooled figures
without the Fortran-Astrodynamics-Toolkit chunk, round 1's readj per chunk, and the transitions of round 1's
'G1 invented off-schema field' rows under the v2 loader.

Inputs (read only; no pinned file and no existing output is changed):

  round2_text/agreement_excl.json   per-chunk figures (i) UPPER and (ii) CONSERVATIVE, written by
                                    agreement_round2_excl.py under the 2026-12-04 DEVIATION (ARTIFACT_PREREG s12)
  round2_text/agree_excl/           its input copy; figure (i) per chunk is recounted from it with the pinned
                                    extraction_agreement.py functions (check_matching + count_chunk for P, Q;
                                    mechanical_matching + count_chunk for readj, as analyse() does) and must equal
                                    agreement_excl.json, and the chunks must sum to its totals
  extracted/<chunk>/                round 1's adjudicated.json and readj.json for the 4 chunks of readj_chunks.json
                                    (staged as is for round 1, round1/RUN.md); round 1's outputs give readj pooled
                                    only, so per chunk it is recounted here with the same pinned functions and must
                                    sum to round1/agreement.json `readj`
  round1/loader_S6.jsonl, round2_text/loader_v2.jsonl, round2_text/matching.json (`pairs`, round-1 key -> v2 key)

Pooled "excluding chunk X" = the per-chunk raw counts summed over the other chunks (rates recomputed from the sums).

Usage: uv run python benchmark/artifact_harvest/agreement_perchunk.py
       (writes round2_text/agreement_perchunk.md/.json and round2_text/invented_field_transitions.md/.json)
"""

from __future__ import annotations

import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
RT = HERE / "round2_text"
FAT = "jacobwilliams__Fortran-Astrodynamics-Toolkit__c1of1"
INVENTED = "G1 invented off-schema field"
HEADER = "EXPLORATORY, mechanical, not a pinned measurement"

_spec = importlib.util.spec_from_file_location("extraction_agreement", HERE / "extraction_agreement.py")
EA = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(EA)


def load(p: Path):
    return json.loads(p.read_text())


def jsonl(p: Path) -> list[dict]:
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


def _rate(num: int, den: int) -> dict:
    return {"num": num, "den": den, "rate": None if den == 0 else num / den}


# ---------------------------------------------------------------- raw counts

def pq_counts(f: dict) -> dict:
    """Entry-level P vs Q raw counts from one agreement_excl.json figure block."""
    p, q = f["entry_P_error"], f["entry_Q_error"]
    return {"positions": f["entry_positions"], "pq_agree": f["entry_pq_raw_agreement"]["num"],
            "pq_both_missing": f["entry_pq_both_missing"], "P_missing": p["missing"], "P_mismatch": p["mismatch"],
            "P_extra": p["extra"], "Q_missing": q["missing"], "Q_mismatch": q["mismatch"], "Q_extra": q["extra"]}


def r_counts(f: dict) -> dict:
    r = f["entry_R_error"]
    return {"positions": f["entry_positions"], "R_missing": r["missing"], "R_mismatch": r["mismatch"],
            "R_extra": r["extra"], "artifact_type_T_n": f["artifact_type_T_n"],
            "artifact_type_T_R_wrong": f["artifact_type_T_R_error"]["num"]}


def recount_i(excl_dir: Path) -> dict:
    """Figure (i) per chunk from agree_excl/ with the pinned functions: chunk -> {"pq": .., "R": ..}."""
    out = {}
    for d in sorted(x for x in excl_dir.iterdir() if (x / "adjudicated.json").exists()):
        adj = load(d / "adjudicated.json")
        recs = {"P": load(d / "record_P.json"), "Q": load(d / "record_Q.json")}
        checked = dict(recs) | ({"L": load(d / "record_L.json")} if (d / "record_L.json").exists() else {})
        e = EA.count_chunk(adj, recs, EA.check_matching(adj, checked))["entry"]
        row = {"pq": {k: e[k] for k in ("positions", "pq_agree", "pq_both_missing", "P_missing", "P_mismatch",
                                        "P_extra", "Q_missing", "Q_mismatch", "Q_extra")}}
        if (d / "readj.json").exists():
            row["R"] = readj_counts(adj, load(d / "readj.json"))
        out[d.name] = row
    return out


def readj_counts(adj: dict, readj: dict) -> dict:
    rm = {"R": EA.mechanical_matching(EA.artifacts(adj, "adjudicated"), EA.artifacts(readj, "R"))}
    c = EA.count_chunk(adj, {"R": readj}, rm)
    e, t = c["entry"], c["artifact"]["type_T"]
    return {"positions": e["positions"], "R_missing": e["R_missing"], "R_mismatch": e["R_mismatch"],
            "R_extra": e["R_extra"], "artifact_type_T_n": t["artifacts"], "artifact_type_T_R_wrong": t["R_wrong"]}


def add(rows: list[dict]) -> dict:
    s = Counter()
    for r in rows:
        s.update(r)
    return dict(s)


def pq_fig(c: dict) -> dict:
    n = c["positions"]
    return {"counts": c, "pq_raw_agreement": _rate(c["pq_agree"], n),
            "P_error": _rate(c["P_missing"] + c["P_mismatch"], n), "Q_error": _rate(c["Q_missing"] + c["Q_mismatch"], n)}


def r_fig(c: dict) -> dict:
    return {"counts": c, "R_error": _rate(c["R_missing"] + c["R_mismatch"], c["positions"]),
            "artifact_type_T_R_wrong": _rate(c["artifact_type_T_R_wrong"], c["artifact_type_T_n"])}


# ---------------------------------------------------------------- build

class Mismatch(Exception):
    pass


def build(h: Path = HERE) -> dict:
    rt = h / "round2_text"
    ex = load(rt / "agreement_excl.json")
    readj_chunks = load(h / "readj_chunks_v2.json")["chunks"]
    rec = recount_i(rt / "agree_excl")
    per = {}
    for name, row in ex["per_chunk"].items():
        per[name] = {k: {"pq": pq_counts(row[k])} for k in ("i", "ii")}
        for k in ("i", "ii"):
            if f"{k}_readj" in row:
                per[name][k]["R"] = r_counts(row[f"{k}_readj"])
        if rec[name]["pq"] != per[name]["i"]["pq"] or rec[name].get("R") != per[name]["i"].get("R"):
            raise Mismatch(f"{name}: recount with the pinned functions differs from agreement_excl.json")
    if sorted(n for n in per if "R" in per[n]["i"]) != sorted(readj_chunks):
        raise Mismatch("readj chunks differ from readj_chunks_v2.json")

    out = {"header": HEADER, "fat_chunk": FAT, "readj_chunks": readj_chunks, "per_chunk": {}, "pooled": {},
           "excluding_fat": {}}
    for name in sorted(per):
        out["per_chunk"][name] = {k: {"pq": pq_fig(per[name][k]["pq"])} |
                                  ({"R": r_fig(per[name][k]["R"])} if "R" in per[name][k] else {})
                                  for k in ("i", "ii")}
    for k in ("i", "ii"):
        pq_all = add([per[n][k]["pq"] for n in per])
        r_all = add([per[n][k]["R"] for n in readj_chunks])
        tot = ex["total"][k]
        if (pq_all["positions"], pq_all["pq_agree"]) != (tot["entry_positions"], tot["entry_pq_raw_agreement"]["num"]):
            raise Mismatch(f"({k}) P vs Q chunks do not sum to agreement_excl.json totals")
        rt_ = ex["total"][f"{k}_readj"]
        if (r_all["positions"], r_all["R_missing"] + r_all["R_mismatch"]) != (rt_["entry_positions"],
                                                                             rt_["entry_R_error"]["num"]):
            raise Mismatch(f"({k}) readj chunks do not sum to agreement_excl.json totals")
        out["pooled"][k] = {"pq": pq_fig(pq_all), "R": r_fig(r_all)}
        out["excluding_fat"][k] = {
            "pq": pq_fig(add([per[n][k]["pq"] for n in per if n != FAT])),
            "R": r_fig(add([per[n][k]["R"] for n in readj_chunks if n != FAT]))}

    # round 1 readj per chunk
    r1_chunks = load(h / "readj_chunks.json")["chunks"]
    r1 = {n: readj_counts(load(h / "extracted" / n / "adjudicated.json"), load(h / "extracted" / n / "readj.json"))
          for n in r1_chunks}
    r1_sum = add(list(r1.values()))
    pooled1 = load(h / "round1" / "agreement.json")["readj"]["entry"]["counts"]
    if any(r1_sum[k] != pooled1[k] for k in ("positions", "R_missing", "R_mismatch", "R_extra")):
        raise Mismatch("round-1 readj per chunk does not sum to round1/agreement.json")
    out["round1_readj"] = {"source": "recounted per chunk from extracted/<chunk>/adjudicated.json + readj.json with "
                                     "the pinned functions; round1/agreement.json gives readj pooled only; the sum "
                                     "equals its pooled readj counts",
                           "chunks": r1_chunks, "per_chunk": {n: r_fig(c) for n, c in r1.items()},
                           "pooled": r_fig(r1_sum)}
    return out


def transitions(h: Path = HERE) -> dict:
    rt = h / "round2_text"
    key = lambda r: f"{r['chunk']}:{r['artifact_id']}"  # noqa: E731
    r1 = {key(r): r for r in jsonl(h / "round1" / "loader_S6.jsonl")}
    v2 = {key(r): r for r in jsonl(rt / "loader_v2.jsonl")}
    pairs = load(rt / "matching.json")["pairs"]
    rows = []
    for k1, k2 in sorted(pairs.items()):
        a = r1.get(k1)
        if a is None or a.get("cause") != INVENTED:
            continue
        b = v2.get(k2) if k2 else None
        rows.append({"chunk": a["chunk"], "round1_artifact_id": a["artifact_id"],
                     "v2_artifact_id": b["artifact_id"] if b else None, "round1_cause": a["cause"],
                     "v2_row": b["row"] if b else None, "v2_cause": b.get("cause") if b else None,
                     "typed": bool(b and b["row"] == "typed")})
    not_paired = sorted(k for k, r in r1.items() if r.get("cause") == INVENTED and k not in pairs)
    summary = Counter("typed" if r["typed"] else (r["v2_cause"] or f"row {r['v2_row']}") for r in rows)
    typed_by_chunk = Counter(r["chunk"] for r in rows if r["typed"])
    return {"header": HEADER, "pairs": len(pairs), "round1_cause": INVENTED, "n": len(rows),
            "round1_rows_with_cause_not_in_pairs": not_paired, "rows": rows,
            "summary_by_v2_cause": dict(sorted(summary.items(), key=lambda kv: (-kv[1], kv[0]))),
            "typed_by_chunk": dict(sorted(typed_by_chunk.items()))}


# ---------------------------------------------------------------- markdown

def _f(x) -> str:
    return "n/a" if x is None else f"{x:.3f}"


def _fr(r: dict) -> str:
    return f"{r['num']}/{r['den']} = {_f(r['rate'])}"


def _short(chunk: str) -> str:
    return chunk.split("__", 1)[1] if "__" in chunk else chunk


def _r_cells(f: dict) -> str:
    c = f["counts"]
    return (f"{c['positions']} | {c['R_missing']} | {c['R_mismatch']} | {c['R_extra']} | {_fr(f['R_error'])} | "
            f"{_fr(f['artifact_type_T_R_wrong'])}")


def _pq_cells(f: dict) -> str:
    c = f["counts"]
    return (f"{c['positions']} | {_fr(f['pq_raw_agreement'])} | {c['pq_both_missing']} | "
            f"{c['P_missing']}/{c['P_mismatch']} | {c['Q_missing']}/{c['Q_mismatch']} | {_fr(f['P_error'])} | "
            f"{_fr(f['Q_error'])}")


def markdown(out: dict) -> str:
    L = [f"# Round-2 agreement per chunk ({out['header']})", "",
         "Generated by benchmark/artifact_harvest/agreement_perchunk.py from round2_text/agreement_excl.json "
         "(2026-12-04 DEVIATION, ARTIFACT_PREREG s12). Figure (i) per chunk is recounted from round2_text/agree_excl/ "
         "with the pinned extraction_agreement.py functions and equals agreement_excl.json; the chunks sum to its "
         "totals. (i) and (ii) differ only in the Fortran-Astrodynamics-Toolkit chunk (FAT), where (ii) adds the 11 "
         "positions of the excluded T0002.1 as missing. Extra entries are not in the rates.", "",
         "## Blind re-adjudication (readj) vs adjudicated, per readj chunk (readj_chunks_v2.json)", "",
         "| chunk | figure | positions | missing | mismatch | extra | readj error | artifact type T wrong |",
         "|---|---|---|---|---|---|---|---|"]
    for n in out["readj_chunks"]:
        for k in ("i", "ii"):
            L.append(f"| {_short(n)} | ({k}) | {_r_cells(out['per_chunk'][n][k]['R'])} |")
    for k in ("i", "ii"):
        L.append(f"| **pooled, 4 chunks** | ({k}) | {_r_cells(out['pooled'][k]['R'])} |")
    for k in ("i", "ii"):
        L.append(f"| **excluding FAT, 3 chunks** | ({k}) | {_r_cells(out['excluding_fat'][k]['R'])} |")
    r1 = out["round1_readj"]
    L += ["", "### Round 1 readj per chunk (a different draw: readj_chunks.json, seeded over round 1's 31 chunks)", "",
          f"Source: {r1['source']}.", "",
          "| chunk | positions | missing | mismatch | extra | readj error | artifact type T wrong |",
          "|---|---|---|---|---|---|---|"]
    for n in r1["chunks"]:
        L.append(f"| {_short(n)} | {_r_cells(r1['per_chunk'][n])} |")
    L.append(f"| **pooled, 4 chunks** | {_r_cells(r1['pooled'])} |")
    L += ["", "## P vs Q entry agreement, per chunk (all 13)", "",
          "| chunk | figure | positions | P vs Q raw agreement | both missing | P missing/mismatch | "
          "Q missing/mismatch | P error | Q error |", "|---|---|---|---|---|---|---|---|---|"]
    for n, row in out["per_chunk"].items():
        same = row["i"] == row["ii"]
        for k in (("i",) if same else ("i", "ii")):
            L.append(f"| {_short(n)} | {'(i) = (ii)' if same else f'({k})'} | {_pq_cells(row[k]['pq'])} |")
    for k in ("i", "ii"):
        L.append(f"| **pooled, 13 chunks** | ({k}) | {_pq_cells(out['pooled'][k]['pq'])} |")
    for k in ("i", "ii"):
        L.append(f"| **excluding FAT, 12 chunks** | ({k}) | {_pq_cells(out['excluding_fat'][k]['pq'])} |")
    L += ["", "## Excluding the Fortran-Astrodynamics-Toolkit chunk", "",
          "| figure | readj error (3 chunks) | P vs Q raw agreement (12 chunks) |", "|---|---|---|"]
    for k in ("i", "ii"):
        e = out["excluding_fat"][k]
        L.append(f"| ({k}) | {_fr(e['R']['R_error'])} | {_fr(e['pq']['pq_raw_agreement'])} |")
    L += ["", "(i) = (ii) here, since the excluded artifact is in FAT.", ""]
    return "\n".join(L)


def markdown_transitions(t: dict) -> str:
    L = [f"# Round-1 '{t['round1_cause']}' rows under the v2 loader ({t['header']})", "",
         "Generated by benchmark/artifact_harvest/agreement_perchunk.py. Every round-1 row (round1/loader_S6.jsonl) "
         f"among the {t['pairs']} matched pairs (round2_text/matching.json `pairs`, round-1 key -> v2 key) whose "
         f"`cause` is '{t['round1_cause']}': {t['n']} rows. v2 row and cause from round2_text/loader_v2.jsonl (route "
         "(a) blind); a typed row has no cause. Round-1 rows with this cause outside the pairs: "
         f"{len(t['round1_rows_with_cause_not_in_pairs'])}.", "",
         "| chunk | round-1 artifact | v2 artifact | round-1 cause | v2 row | v2 cause | typed |",
         "|---|---|---|---|---|---|---|"]
    for r in t["rows"]:
        L.append(f"| {_short(r['chunk'])} | {r['round1_artifact_id']} | {r['v2_artifact_id']} | {r['round1_cause']} | "
                 f"{r['v2_row']} | {r['v2_cause'] or ''} | {'yes' if r['typed'] else 'no'} |")
    L += ["", "## Summary by v2 cause", "", "| v2 cause | n |", "|---|---|"]
    L += [f"| {c} | {n} |" for c, n in t["summary_by_v2_cause"].items()]
    L += [f"| **total** | {t['n']} |", "",
          "Typed by chunk: " + ", ".join(f"{_short(c)} {n}" for c, n in t["typed_by_chunk"].items()) + ".", ""]
    return "\n".join(L)


def main(argv: list[str]) -> int:
    out, t = build(), transitions()
    (RT / "agreement_perchunk.json").write_text(json.dumps(out, indent=1) + "\n")
    (RT / "agreement_perchunk.md").write_text(markdown(out))
    (RT / "invented_field_transitions.json").write_text(json.dumps(t, indent=1) + "\n")
    (RT / "invented_field_transitions.md").write_text(markdown_transitions(t))
    print(markdown(out) + "\n" + markdown_transitions(t), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
