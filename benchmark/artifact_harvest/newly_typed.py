"""EXPLORATORY, mechanical, not a pinned measurement: what bought round 2's route (a) blind count over round 1's.

One row per artifact typed by route (a) blind (round2_text/loader_v2.jsonl, row "typed") whose round-1 partner
(round2_text/matching.json `pairs`, round-1 key -> v2 key) is not typed in round 1 (round1/loader_S6.jsonl). Every
column is read off the loader outputs and the records; nothing is judged:

  round-1 cause / causes      round1/loader_S6.jsonl `cause`, `all_causes`
  round-1 off-schema fields   the names in round-1 G1 problems "unknown field 'X'", and whether X is one of the
                              v2 schema fields (V2_FIELDS)
  v2 fields used              in the v2 adjudicated artifact (extracted_v2/<chunk>/adjudicated.json): number of
                              entries with a non-null divisor / factor_source / implicit_unit / scope, and the
                              number of rhs_calls items
  v1 view of the v2 record    loader_v2.jsonl `v1_row`, `v1_causes`: the round-1 loader (pinned, called by
                              loader_v2) on the v2 record with the v2 fields taken out, before any relaxation
  relaxations recorded        loader_v2.jsonl `relaxed` (R1 to R4 as named in loader_v2.py's docstring); R1 is
                              listed with the guards whose pass changed between the unblanked and the blanked run
  entry text differs          positions (union over both records) where the v2 adjudicated artifact and the
                              round-1 adjudicated artifact (extracted/<chunk>/adjudicated.json) hold different
                              text (sorted texts at the position; absent on one side counts)
  needed                      by elimination, per loader_v2.py's docstring (v2 = the round-1 guards on the v1 view,
                              then R1-R4, then new guards that can only refuse): if v1_causes is empty and nothing
                              is relaxed, the round-1 loader already types the v2 record, so no R1-R4 was needed (the
                              newer record alone); if v1_causes is non-empty and exactly one relaxation changed a
                              guard, that relaxation; if several did, all are listed ("one or more of"); otherwise
                              "not determinable mechanically". Round-1 causes absent from v1_causes are listed as
                              cleared by the v2 record (extraction or schema), not by a relaxation.

Usage: uv run python benchmark/artifact_harvest/newly_typed.py   (writes round2_text/newly_typed.md / .json)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2_FIELDS = ("divisor", "factor_source", "implicit_unit", "scope", "rhs_calls", "passover_notes")
ENTRY_FIELDS = ("divisor", "factor_source", "implicit_unit", "scope")
HEADER = "EXPLORATORY, mechanical, not a pinned measurement"


def jsonl(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def key(r: dict) -> str:
    return f"{r['chunk']}:{r['artifact_id']}"


def adjudicated_artifact(root: Path, chunk: str, aid: str) -> dict | None:
    rec = json.loads((root / chunk / "adjudicated.json").read_text())
    for r in rec.get("regions", []):
        for a in r.get("artifacts") or []:
            if a["artifact_id"] == aid:
                return a
    return None


def texts_by_pos(a: dict | None) -> dict:
    out: dict = {}
    for e in (a or {}).get("entries") or []:
        out.setdefault(e.get("pos"), []).append(e.get("text"))
    return {p: sorted(map(str, t)) for p, t in out.items()}


def text_diff(a: dict | None, b: dict | None) -> int:
    ta, tb = texts_by_pos(a), texts_by_pos(b)
    return sum(1 for p in set(ta) | set(tb) if ta.get(p) != tb.get(p))


def off_schema(r1_row: dict) -> list[str]:
    probs = r1_row.get("guards", {}).get("G1", {}).get("problems") or []
    return sorted({m.group(1) for p in probs for m in [re.search(r"unknown field '([^']+)'", p)] if m})


def relaxations(v2_row: dict) -> list[dict]:
    """The recorded relaxations that changed a guard; R1 only where a guard's pass changed."""
    out = []
    for x in v2_row.get("relaxed") or []:
        if x["id"] == "R1":
            flipped = [g for g in x["guards"] if x["pass_unblanked"].get(g) != x["pass"].get(g)]
            if flipped:
                out.append({"id": "R1", "flipped": flipped})
        elif x["id"] == "R2" and x.get("positions"):
            out.append({"id": "R2", "positions": len(x["positions"])})
        elif x["id"] == "R3" and x.get("superseded_kinds"):
            out.append({"id": "R3", "superseded_kinds": sorted(set(x["superseded_kinds"]))})
        elif x["id"] == "R4" and x.get("exempted"):
            out.append({"id": "R4", "exempted": len(x["exempted"])})
    return out


def needed(v2_row: dict, rel: list[dict]) -> str:
    v1c = v2_row.get("v1_causes") or []
    if not v1c and not rel:
        return "no R1-R4: the round-1 loader types the v2 record's v1 view (newer record alone)"
    if v1c and len(rel) == 1:
        return f"{rel[0]['id']} (clears v1_causes {v1c})"
    if v1c and rel:
        return f"one or more of {', '.join(x['id'] for x in rel)} (clears v1_causes {v1c})"
    return "not determinable mechanically"


def build(h: Path = HERE) -> dict:
    r1 = {key(r): r for r in jsonl(h / "round1" / "loader_S6.jsonl")}
    v2 = {key(r): r for r in jsonl(h / "round2_text" / "loader_v2.jsonl")}
    pairs = json.loads((h / "round2_text" / "matching.json").read_text())["pairs"]
    rows = []
    for k1, k2 in sorted(pairs.items(), key=lambda kv: (kv[1] or "", kv[0])):
        a, b = r1.get(k1), v2.get(k2)
        if a is None or b is None or b["row"] != "typed" or a["row"] == "typed":
            continue
        chunk, aid2 = k2.split(":")
        aid1 = k1.split(":")[1]
        art2 = adjudicated_artifact(h / "extracted_v2", chunk, aid2)
        art1 = adjudicated_artifact(h / "extracted", k1.split(":")[0], aid1)
        fields = {f: sum(1 for e in (art2 or {}).get("entries") or [] if e.get(f) is not None)
                  for f in ENTRY_FIELDS}
        fields["rhs_calls"] = len((art2 or {}).get("rhs_calls") or [])
        osf = off_schema(a)
        rel = relaxations(b)
        v1c = b.get("v1_causes") or []
        rows.append({
            "chunk": chunk, "artifact_id": aid2, "round1_artifact_id": aid1,
            "file": b["file"], "lines": b["lines"],
            "round1_row": a["row"], "round1_cause": a.get("cause"), "round1_all_causes": a.get("all_causes") or [],
            "round1_off_schema_fields": osf,
            "off_schema_now_schema": sorted(f for f in osf if f in V2_FIELDS),
            "v2_fields_used": fields,
            "v1_view_row": b.get("v1_row"), "v1_view_causes": v1c,
            "relaxations": rel,
            "round1_causes_cleared_by_v2_record": [c for c in a.get("all_causes") or [] if c not in v1c],
            "entry_positions_text_differs": text_diff(art1, art2),
            "entries_round1": len((art1 or {}).get("entries") or []),
            "entries_v2": len((art2 or {}).get("entries") or []),
            "needed": needed(b, rel),
        })
    return {"header": HEADER, "expected": 9, "count": len(rows), "rows": rows}


def markdown(out: dict) -> str:
    L = [f"# Newly typed by route (a) blind: {HEADER}", "",
         "Generated by benchmark/artifact_harvest/newly_typed.py; column rules in its docstring. Artifacts typed by "
         "round2_text/loader_v2.jsonl (blind) whose round-1 partner (round2_text/matching.json) is not typed in "
         f"round1/loader_S6.jsonl: {out['count']} (expected {out['expected']}"
         + (")." if out["count"] == out["expected"] else f"; the count differs by {out['count'] - out['expected']})."),
         "", "| chunk | artifact (v2 / round 1) | file:lines | round-1 cause (all causes) | round-1 off-schema "
         "fields (now a v2 field?) | v2 fields used (entries; rhs_calls) | v1 view of v2 record: row (causes) | "
         "relaxations recorded | round-1 causes not raised on the v2 record | positions with different text "
         "(entries r1 / v2) | needed |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in out["rows"]:
        used = ", ".join(f"{k} {v}" for k, v in r["v2_fields_used"].items() if v) or "none"
        osf = ", ".join(r["round1_off_schema_fields"]) or "none"
        osf += f" ({', '.join(r['off_schema_now_schema']) or 'none is'} a v2 field)" if r["round1_off_schema_fields"] \
            else ""
        rel = "; ".join(json.dumps(x, sort_keys=True) for x in r["relaxations"]) or "none"
        L.append(f"| {r['chunk']} | {r['artifact_id']} / {r['round1_artifact_id']} | {r['file']}:{r['lines'][0]}-"
                 f"{r['lines'][1]} | {r['round1_cause']} ({'; '.join(r['round1_all_causes'])}) | {osf} | {used} | "
                 f"{r['v1_view_row']} ({'; '.join(r['v1_view_causes']) or 'none'}) | {rel} | "
                 f"{'; '.join(r['round1_causes_cleared_by_v2_record']) or 'none'} | "
                 f"{r['entry_positions_text_differs']} ({r['entries_round1']} / {r['entries_v2']}) | {r['needed']} |")
    return "\n".join(L) + "\n"


def main(argv: list[str]) -> int:
    out = build()
    md = markdown(out)
    rt = HERE / "round2_text"
    (rt / "newly_typed.json").write_text(json.dumps(out, indent=1) + "\n")
    (rt / "newly_typed.md").write_text(md)
    print(md, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
