"""Round-2 extraction agreement under the 2026-12-04 DEVIATION line (benchmark/ARTIFACT_PREREG.md section 12).

The pinned extraction_agreement.py (strict) refuses an adjudicated artifact with two entries at one `pos`. This
script does not change it. It

1. finds EXCLUDED: every adjudicated type-T artifact, in every chunk of the staged input, that holds >= 2 entries at
   one `pos`;
2. copies the staged input to OUT_DIR, and in the copy removes each EXCLUDED adjudicated artifact (and its
   `matching` row) and the P, Q, L and readj artifacts matched to it by extraction_agreement.mechanical_matching (the
   pinned function); for P, Q and L that match must equal the adjudicator's `matching` row, else it refuses;
3. checks the sha256 of the pinned script, runs the pinned script's own entry point on the copy (a subprocess,
   `python extraction_agreement.py OUT_DIR --json .. --md ..`) -> figure (i) UPPER;
4. computes figure (ii) CONSERVATIVE from the raw counts of (i): each distinct entry position of each EXCLUDED
   artifact is added to the entry universe as missing for P, Q and (readj chunks) R, and as both-missing for P vs
   Q; each EXCLUDED artifact is added to the artifact universes (type T and all) as wrong for P, Q and (readj chunks)
   R, and as not agreeing for P vs Q. Region figures are those of (i);
5. writes agreement_excl.md / .json beside the staged input.

Per-chunk readj counts: the pinned script reports readj pooled only. Per chunk they are computed here with the
pinned functions (check-free count_chunk + summarize, as analyse() does) and their sum is checked against the
entry point's pooled readj counts.

Usage: uv run python benchmark/artifact_harvest/agreement_round2_excl.py
         [--input benchmark/artifact_harvest/round2_text/agree_input] [--out-dir .../round2_text/agree_excl]
         [--report .../round2_text/agreement_excl]
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINNED = HERE / "extraction_agreement.py"
PINNED_SHA256 = "db416946a3e08d3215368aa5f95188eb6f5fbe688fb42ed328fae58e86d50e90"
ROUND1 = {"readj_entry_missing": 19, "readj_entry_mismatch": 0, "readj_entry_positions": 64,
          "readj_entry_error_rate_printed": "0.297", "source": "benchmark/artifact_harvest/round1/agreement.json"}

_spec = importlib.util.spec_from_file_location("extraction_agreement", PINNED)
EA = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(EA)


class Refused(Exception):
    pass


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def chunk_dirs(root: Path) -> list[Path]:
    return sorted(d for d in root.iterdir() if d.is_dir() and (d / "adjudicated.json").exists())


# ---------------------------------------------------------------- 1. EXCLUDED

def find_excluded(root: Path) -> list[dict]:
    out = []
    for d in chunk_dirs(root):
        adj = load(d / "adjudicated.json")
        for aid, a in EA.artifacts(adj, "adjudicated").items():
            if not a.get("type_T"):
                continue
            entries = a.get("entries") or []
            c = Counter(e.get("pos") for e in entries)
            rep = {p: n for p, n in c.items() if n >= 2}
            if rep:
                out.append({"chunk": d.name, "artifact_id": aid, "file": a.get("file"), "lines": a.get("lines"),
                            "repeated_positions": rep, "entries": len(entries), "distinct_positions": len(c),
                            "readj_chunk": (d / "readj.json").exists()})
    return out


# ---------------------------------------------------------------- 2. the copy with removals

def _remove_artifacts(rec: dict, ids: set) -> int:
    n = 0
    for r in rec.get("regions", []):
        arts = r.get("artifacts") or []
        keep = [a for a in arts if a["artifact_id"] not in ids]
        n += len(arts) - len(keep)
        if arts:
            r["artifacts"] = keep
    return n


def build_excl(src: Path, dst: Path, excluded: list[dict]) -> list[dict]:
    """Copy src to dst with the removals; returns one row per removed artifact per record."""
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    removed = []
    by_chunk: dict[str, list[str]] = {}
    for x in excluded:
        by_chunk.setdefault(x["chunk"], []).append(x["artifact_id"])
    for name, aids in sorted(by_chunk.items()):
        d = dst / name
        adj = load(d / "adjudicated.json")
        adj_arts = EA.artifacts(adj, "adjudicated")
        rows = {m["artifact_id"]: m for m in adj["matching"]}
        files = {lab: d / f"record_{lab}.json" for lab in ("P", "Q", "L")} | {"R": d / "readj.json"}
        recs = {lab: load(f) for lab, f in files.items() if f.exists()}
        drop: dict[str, set] = {lab: set() for lab in recs}
        for aid in aids:
            for lab, rec in recs.items():
                mech = EA.mechanical_matching(adj_arts, EA.artifacts(rec, lab))[aid]
                if lab != "R" and mech != rows[aid].get(f"{lab}_id"):
                    raise Refused(f"{name}: {aid}: mechanical match {lab}={mech!r} differs from the matching row "
                                  f"{lab}_id={rows[aid].get(f'{lab}_id')!r}")
                if mech is not None:
                    drop[lab].add(mech)
                removed.append({"chunk": name, "excluded": aid, "record": lab, "removed_id": mech})
        for lab, rec in recs.items():
            if _remove_artifacts(rec, drop[lab]) != len(drop[lab]):
                raise Refused(f"{name}: {lab}: removal count mismatch")
            files[lab].write_text(json.dumps(rec, indent=1) + "\n")
        if _remove_artifacts(adj, set(aids)) != len(aids):
            raise Refused(f"{name}: adjudicated: removal count mismatch")
        adj["matching"] = [m for m in adj["matching"] if m["artifact_id"] not in set(aids)]
        (d / "adjudicated.json").write_text(json.dumps(adj, indent=1) + "\n")
    return removed


# ---------------------------------------------------------------- 3. figure (i): the pinned entry point

def run_pinned(excl_dir: Path, json_out: Path, md_out: Path) -> dict:
    got = sha256(PINNED)
    if got != PINNED_SHA256:
        raise Refused(f"pinned extraction_agreement.py sha256 {got} != {PINNED_SHA256}")
    p = subprocess.run([sys.executable, str(PINNED), str(excl_dir), "--json", str(json_out), "--md", str(md_out)],
                       capture_output=True, text=True)
    if p.returncode != 0:
        raise Refused(f"the pinned script refused (exit {p.returncode}): {p.stderr.strip()}")
    return load(json_out)


def readj_per_chunk(excl_dir: Path) -> dict:
    """chunk -> R counts (entry, artifact), with the pinned functions, as analyse() computes them."""
    out = {}
    for d in chunk_dirs(excl_dir):
        if not (d / "readj.json").exists():
            continue
        adj, readj = load(d / "adjudicated.json"), load(d / "readj.json")
        rm = {"R": EA.mechanical_matching(EA.artifacts(adj, "adjudicated"), EA.artifacts(readj, "R"))}
        s = EA.summarize([EA.count_chunk(adj, {"R": readj}, rm)], ["R"])
        out[d.name] = {"entry": s["entry"]["counts"], "artifact": s["artifact"]["counts"]}
    return out


# ---------------------------------------------------------------- 4. the figures from raw counts

def _r(num: int, den: int) -> dict:
    return {"num": num, "den": den, "rate": None if den == 0 else num / den}


def figures(ent: dict, art: dict, labels: list[str]) -> dict:
    """Rates from raw counts, by the pinned script's definitions (EA.summarize)."""
    n = ent["positions"]
    f = {"entry_positions": n}
    if "P" in labels:
        f["entry_pq_raw_agreement"] = _r(ent["pq_agree"], n)
        f["entry_pq_both_missing"] = ent["pq_both_missing"]
    for lab in labels:
        f[f"entry_{lab}_error"] = _r(ent[f"{lab}_missing"] + ent[f"{lab}_mismatch"], n) | {
            "missing": ent[f"{lab}_missing"], "mismatch": ent[f"{lab}_mismatch"], "extra": ent[f"{lab}_extra"],
            "missing_rate": None if n == 0 else ent[f"{lab}_missing"] / n}
    for g in ("type_T", "all"):
        m = art[g]["artifacts"]
        f[f"artifact_{g}_n"] = m
        if "P" in labels:
            f[f"artifact_{g}_pq_raw_agreement"] = _r(art[g]["pq_agree"], m)
        for lab in labels:
            f[f"artifact_{g}_{lab}_error"] = _r(art[g][f"{lab}_wrong"], m)
    return f


def conservative(ent: dict, art: dict, labels: list[str], add_pos: int, add_art: int) -> tuple[dict, dict]:
    """Figure (ii) counts: (i) counts plus add_pos positions missing for every label (both-missing for P vs Q) and
    add_art artifacts wrong for every label (not agreeing for P vs Q)."""
    e = dict(ent)
    e["positions"] += add_pos
    for lab in labels:
        e[f"{lab}_missing"] += add_pos
    if "P" in labels:
        e["pq_both_missing"] += add_pos
    a = {g: dict(art[g]) for g in ("type_T", "all")}
    for g in a:
        a[g]["artifacts"] += add_art
        for lab in labels:
            a[g][f"{lab}_wrong"] += add_art
    return e, a


# ---------------------------------------------------------------- 5. driver and report

def _f(x) -> str:
    return "n/a" if x is None else f"{x:.3f}"


def _frac(r: dict) -> str:
    return f"{r['num']}/{r['den']} = {_f(r['rate'])}"


def _rel(p: Path) -> str:
    """Repository-relative path when under the repository, else the path as given."""
    try:
        return str(p.resolve().relative_to(HERE.parent.parent))
    except ValueError:
        return str(p)


def compute(src: Path, excl_dir: Path, report: Path) -> dict:
    excluded = find_excluded(src)
    removed = build_excl(src, excl_dir, excluded)
    pinned_json = report.with_name(report.name + "_pinned.json")
    pinned_md = report.with_name(report.name + "_pinned.md")
    res = run_pinned(excl_dir, pinned_json, pinned_md)

    add = {}
    for x in excluded:
        a = add.setdefault(x["chunk"], {"pos": 0, "art": 0, "readj": x["readj_chunk"]})
        a["pos"] += x["distinct_positions"]
        a["art"] += 1
    rpc = readj_per_chunk(excl_dir)
    pooled_r = Counter()
    for c in rpc.values():
        pooled_r.update(c["entry"])
    if res["readj"] and dict(pooled_r) != res["readj"]["entry"]["counts"]:
        raise Refused("per-chunk readj counts do not sum to the pinned pooled readj counts")

    out = {"deviation": "benchmark/ARTIFACT_PREREG.md s12, 2026-12-04 DEVIATION round-2 agreement",
           "pinned_sha256": PINNED_SHA256, "input": _rel(src), "excl_dir": _rel(excl_dir),
           "N": len(excluded), "excluded": excluded, "removed": removed, "round1": ROUND1,
           "per_chunk": {}, "total": {}}
    for name in res["chunks"]:
        pc = res["per_chunk"][name]
        ent, art = pc["entry"]["counts"], pc["artifact"]["counts"]
        a = add.get(name, {"pos": 0, "art": 0, "readj": False})
        row = {"i": figures(ent, art, ["P", "Q"])}
        e2, a2 = conservative(ent, art, ["P", "Q"], a["pos"], a["art"])
        row["ii"] = figures(e2, a2, ["P", "Q"])
        if name in rpc:
            re_, ra = rpc[name]["entry"], rpc[name]["artifact"]
            row["i_readj"] = figures(re_, ra, ["R"])
            e2, a2 = conservative(re_, ra, ["R"], a["pos"] if a["readj"] else 0, a["art"] if a["readj"] else 0)
            row["ii_readj"] = figures(e2, a2, ["R"])
        row["added_positions"], row["added_artifacts"] = a["pos"], a["art"]
        out["per_chunk"][name] = row

    pe, pa = res["pooled"]["entry"]["counts"], res["pooled"]["artifact"]["counts"]
    tot_pos = sum(a["pos"] for a in add.values())
    tot_art = sum(a["art"] for a in add.values())
    tot = {"i": figures(pe, pa, ["P", "Q"])}
    e2, a2 = conservative(pe, pa, ["P", "Q"], tot_pos, tot_art)
    tot["ii"] = figures(e2, a2, ["P", "Q"])
    if res["readj"]:
        re_, ra = res["readj"]["entry"]["counts"], res["readj"]["artifact"]["counts"]
        r_pos = sum(a["pos"] for a in add.values() if a["readj"])
        r_art = sum(a["art"] for a in add.values() if a["readj"])
        tot["i_readj"] = figures(re_, ra, ["R"])
        e2, a2 = conservative(re_, ra, ["R"], r_pos, r_art)
        tot["ii_readj"] = figures(e2, a2, ["R"])
        tot["readj_chunks"] = res["readj_chunks"]
        tot["added_readj_positions"], tot["added_readj_artifacts"] = r_pos, r_art
    tot["added_positions"], tot["added_artifacts"] = tot_pos, tot_art
    tot["region"] = res["pooled"]["region"]
    out["total"] = tot
    # the entry point's own figures, for the check that (i) here equals them
    out["pinned_pooled_rates"] = {"entry_pq_raw_agreement": res["pooled"]["entry"]["pq_raw_agreement"],
                                  "entry_P_error_rate": res["pooled"]["entry"]["P_error_rate"],
                                  "entry_Q_error_rate": res["pooled"]["entry"]["Q_error_rate"],
                                  "readj_entry_R_error_rate": res["readj"]["entry"]["R_error_rate"]
                                  if res["readj"] else None}
    return out


def _err(f: dict, lab: str) -> str:
    x = f[f"entry_{lab}_error"]
    return (f"{_frac(x)} (missing {x['missing']}, mismatch {x['mismatch']}; extra {x['extra']}, not in the rate; "
            f"missing rate {x['missing']}/{x['den']} = {_f(x['missing_rate'])})")


def markdown(out: dict) -> str:
    t = out["total"]
    L = ["# Round-2 extraction agreement, deviation 2026-12-04", "",
         f"Rule: benchmark/ARTIFACT_PREREG.md s12, 2026-12-04 DEVIATION round-2 agreement. Pinned "
         f"extraction_agreement.py sha256 {out['pinned_sha256']} (checked before the run), run unchanged through "
         f"its own entry point on `{out['excl_dir']}`. Generated by agreement_round2_excl.py.", "",
         f"## EXCLUDED (N = {out['N']})", "",
         "Every adjudicated type-T artifact in the staged input with >= 2 entries at one `pos`:", "",
         "| chunk | artifact | file:lines | repeated positions (count) | entries | distinct positions | readj chunk |",
         "|---|---|---|---|---|---|---|"]
    for x in out["excluded"]:
        rep = ", ".join(f"{p} ({n})" for p, n in x["repeated_positions"].items())
        L.append(f"| {x['chunk']} | {x['artifact_id']} | {x['file']}:{x['lines'][0]}-{x['lines'][1]} | {rep} | "
                 f"{x['entries']} | {x['distinct_positions']} | {'yes' if x['readj_chunk'] else 'no'} |")
    L += ["", "Removed from the copy (matched by extraction_agreement.mechanical_matching; P, Q, L equal the "
          "adjudicator's matching row):", ""]
    L += [f"- {r['chunk']} {r['excluded']}: {r['record']} {r['removed_id']}" for r in out["removed"]]
    L += ["", "Bias: figure (i) is biased upward, since the excluded artifacts are the hard case. Figure (ii) counts "
          "every distinct position of an excluded artifact as missing for P, Q and readj (readj only in chunks with "
          "readj.json), and each excluded artifact as wrong. Round 1 had no repeated positions, so its readj figure "
          "compares only with the population definition of figure (i).", "",
          "## Totals", "",
          "| figure | entry positions | P vs Q raw agreement | P error | Q error |", "|---|---|---|---|---|"]
    for k, name in (("i", "(i) UPPER"), ("ii", "(ii) CONSERVATIVE")):
        f = t[k]
        L.append(f"| {name} | {f['entry_positions']} | {_frac(f['entry_pq_raw_agreement'])} | {_err(f, 'P')} | "
                 f"{_err(f, 'Q')} |")
    L += ["", f"P vs Q both missing: (i) {t['i']['entry_pq_both_missing']}, (ii) {t['ii']['entry_pq_both_missing']}.",
          "", "Arithmetic of (ii) from (i) (entry level): "
          f"{t['added_positions']} positions added. P vs Q: {t['i']['entry_pq_raw_agreement']['num']}/"
          f"({t['i']['entry_positions']} + {t['added_positions']}). P error: "
          f"({t['i']['entry_P_error']['num']} + {t['added_positions']})/({t['i']['entry_positions']} + "
          f"{t['added_positions']}). Q error: ({t['i']['entry_Q_error']['num']} + {t['added_positions']})/"
          f"({t['i']['entry_positions']} + {t['added_positions']}).", ""]
    if "i_readj" in t:
        r1 = out["round1"]
        L += [f"### Blind re-adjudication vs adjudicated ({', '.join(t['readj_chunks'])})", "",
              "| figure | entry positions | readj error | artifact type T wrong | artifact all wrong |",
              "|---|---|---|---|---|"]
        for k, name in (("i_readj", "(i) UPPER"), ("ii_readj", "(ii) CONSERVATIVE")):
            f = t[k]
            L.append(f"| {name} | {f['entry_positions']} | {_err(f, 'R')} | "
                     f"{_frac(f['artifact_type_T_R_error'])} | {_frac(f['artifact_all_R_error'])} |")
        L.append(f"| round 1 (31 chunks, 4 readj chunks) | {r1['readj_entry_positions']} | "
                 f"{r1['readj_entry_missing'] + r1['readj_entry_mismatch']}/{r1['readj_entry_positions']} = "
                 f"{r1['readj_entry_error_rate_printed']} (missing {r1['readj_entry_missing']}, mismatch "
                 f"{r1['readj_entry_mismatch']}) | | |")
        L += ["", f"Arithmetic of readj (ii) from (i): {t['added_readj_positions']} positions and "
              f"{t['added_readj_artifacts']} artifact(s) added (readj chunks only). Entry: "
              f"({t['i_readj']['entry_R_error']['num']} + {t['added_readj_positions']})/"
              f"({t['i_readj']['entry_positions']} + {t['added_readj_positions']}).", ""]
    L += ["### Artifact level", "", "| figure | universe | n | P vs Q raw agreement | P wrong | Q wrong |",
          "|---|---|---|---|---|---|"]
    for k, name in (("i", "(i)"), ("ii", "(ii)")):
        for g in ("type_T", "all"):
            f = t[k]
            L.append(f"| {name} | {g} | {f[f'artifact_{g}_n']} | {_frac(f[f'artifact_{g}_pq_raw_agreement'])} | "
                     f"{_frac(f[f'artifact_{g}_P_error'])} | {_frac(f[f'artifact_{g}_Q_error'])} |")
    L += ["", f"Arithmetic of (ii) from (i) (artifact level): {t['added_artifacts']} artifact(s) added to each "
          "universe, counted wrong for P and Q and not agreeing for P vs Q.", "",
          "Region-level figures are those of (i) (nothing removed at region level); see agreement_excl_pinned.md.",
          "", "## Per chunk", "",
          "| chunk | figure | entry positions | P vs Q | P error (miss/mism/extra) | Q error (miss/mism/extra) "
          "| readj error (miss/mism/extra) | artifact type T: P vs Q, P wrong, Q wrong |",
          "|---|---|---|---|---|---|---|---|"]
    for name, row in out["per_chunk"].items():
        for k in ("i", "ii"):
            if k == "ii" and row["added_positions"] == 0 and row["added_artifacts"] == 0:
                continue
            f = row[k]
            rj = row.get(f"{k}_readj")
            cell = lambda lab, ff: (f"{_frac(ff[f'entry_{lab}_error'])} ({ff[f'entry_{lab}_error']['missing']}/"  # noqa: E731
                                    f"{ff[f'entry_{lab}_error']['mismatch']}/{ff[f'entry_{lab}_error']['extra']})")
            L.append(f"| {name} | {k if row['added_positions'] or row['added_artifacts'] else 'i = ii'} | "
                     f"{f['entry_positions']} | {_frac(f['entry_pq_raw_agreement'])} | {cell('P', f)} | "
                     f"{cell('Q', f)} | {cell('R', rj) if rj else ''} | "
                     f"{_frac(f['artifact_type_T_pq_raw_agreement'])}; {_frac(f['artifact_type_T_P_error'])}; "
                     f"{_frac(f['artifact_type_T_Q_error'])} |")
    return "\n".join(L) + "\n"


def main(argv: list[str]) -> int:
    rt = HERE / "round2_text"
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=str(rt / "agree_input"))
    ap.add_argument("--out-dir", default=str(rt / "agree_excl"))
    ap.add_argument("--report", default=str(rt / "agreement_excl"))
    a = ap.parse_args(argv)
    report = Path(a.report)
    try:
        out = compute(Path(a.input), Path(a.out_dir), report)
    except (Refused, EA.RecordError) as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    md = markdown(out)
    report.with_suffix(".json").write_text(json.dumps(out, indent=1) + "\n")
    report.with_suffix(".md").write_text(md)
    print(md, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
