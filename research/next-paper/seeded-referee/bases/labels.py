"""Lean labels, eligibility and the coverage record of the seeded-referee bases (PREREG.md sections 7 and 8).

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/bases/labels.py           # write labels.json, LABELS.md, coverage.txt
  uv run python research/next-paper/seeded-referee/bases/labels.py --check   # exit 1 if any of the three would differ
  ... labels.py --out-dir research/next-paper/seeded-referee/bases/relabel-a1 \
        --harness-tree 4258cad3fc5a7dc751b6820d8dbd08e9705f4121 [--check]
                                       # PREREG Amendment 1: the relabel on the amended harness tree (run_relabel_a1.sh)
--out-dir D (default: this directory) reads the Lean runs in D/lean/<run>/ and writes D/labels.json, D/LABELS.md,
D/coverage.txt. --harness-tree T (default: the PREREG section 13 tree babfdda3) is the harness tree that made those
Lean runs; it is recorded in the outputs. The checked-out harness/ must be T, or differ from T only in files that
cannot change what labels.py renders (RENDER_NEUTRAL: labels.py runs no Lean, so leanrun.py does not enter it).

Reads only. The labels are the pinned harness's (`harness/equiv.py`, run by `run_labels.sh` into `lean/<run>/`):
equiv's outcome, then HARNESS_ERROR wherever `harness/score.py`'s second look (`harness_triggers`) finds a trigger, as
`score.py` labels a writer run. No reads are taken (section 7: an uncertified label is listed and dropped). Inputs:
  runs/k1..k3/                    the base writer run (statements.json, stage-manifest.json)
  fresh-writer runs/pilot/writer/s1, runs/pilot2/writer/s2   the 20 arm S texts (frozen tree, read only)
  lean/<run>/equiv.json           the Lean labels of each run (k1, k2, k3, s1, s2)
  units.txt, uncovered.txt        the selected units and the clusters left without a unit
  fresh-writer population.txt and harness/controls-v3c/population_map.json (through score.population): row, cluster,
                                  stratum of every unit key; population.txt's claims column
Eligibility (section 7), mechanically from the label:
  usable            MATCH, OS-PROVED, LC-PROVED
  faithful only     BINDER-ORDER (faithful material, counts toward the >= 50 bases of section 8, never planted)
  natural error     MISMATCH (any direction), OS-FALSE, LC-FALSE: certified; listed with its unit id
  dropped           every other label (UNDECIDED, OS-UNDECIDED, LC-UNDECIDED, STRUCTURE_DIFFERS, POLE-ONLY,
                    HARNESS_ERROR, ELAB_FAIL, ...): uncertified, listed, no natural-error claim
A base is one text (a writer run and id). Each unit key of its stage-manifest group is a row of labels.json with its
own label (k3's w17 is a group of two keys, the cl68 row and its folded copy).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = HERE.parent
ROOT = HERE.parents[3]
FW = ROOT / "research" / "next-paper" / "fresh-writer"
sys.dont_write_bytecode = True          # importing the harness must not write into it
sys.path.insert(0, str(SR / "harness"))
import score as SC  # noqa: E402

PINNED_TREE = "babfdda317dd6f45c3ff6fd42daaceb1b54b81ce"     # PREREG.md section 13, HARNESS_TREE_SHA
AMENDED_TREE = "4258cad3fc5a7dc751b6820d8dbd08e9705f4121"    # PREREG.md Amendment 1 (harness/CODED_ERRORS.md)
# What the amended tree changed against the pinned one. labels.py imports only harness/score.py (stdlib only) and runs
# no Lean, so neither file can change its output; any other difference between the checked-out harness and the tree
# that made the Lean runs is refused.
RENDER_NEUTRAL = {"leanrun.py", "CODED_ERRORS.md"}
RUNS = (("k1", "base writer run k1", HERE / "runs" / "k1"), ("k2", "base writer run k2", HERE / "runs" / "k2"),
        ("k3", "base writer run k3", HERE / "runs" / "k3"),
        ("s1", "arm S pilot 1", FW / "runs" / "pilot" / "writer" / "s1"),
        ("s2", "arm S pilot 2", FW / "runs" / "pilot2" / "writer" / "s2"))
USABLE = ("MATCH", "OS-PROVED", "LC-PROVED")
FAITHFUL_ONLY = ("BINDER-ORDER",)
ERRORS = ("MISMATCH", "OS-FALSE", "LC-FALSE")
CLASSES = ("usable", "faithful only", "natural error", "dropped")
FAITHFUL_NEED = 50                      # section 8: 100 faithful items at most 2 per base
OUT_JSON, OUT_MD, OUT_COV = HERE / "labels.json", HERE / "LABELS.md", HERE / "coverage.txt"
RELABEL_A1 = HERE / "relabel-a1"


def out_files(out_dir: Path) -> tuple[Path, Path, Path]:
    return out_dir / "labels.json", out_dir / "LABELS.md", out_dir / "coverage.txt"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def klass(label: str) -> str:
    if label in USABLE:
        return "usable"
    if label in FAITHFUL_ONLY:
        return "faithful only"
    if label in ERRORS:
        return "natural error"
    return "dropped"


def population_rows() -> dict[str, dict]:
    """{population row id: {"claims", "cluster", "stratum"}} from population.txt."""
    out = {}
    for line in SC.POPULATION.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            c = [x.strip() for x in line.split(" | ")]
            out[c[0]] = {"stratum": c[1], "claims": c[7], "cluster": c[11]}
    return out


def unit_lines(path: Path) -> list[str]:
    return [ln for ln in path.read_text().splitlines() if ln.strip() and not ln.startswith("#")]


def harness_tree() -> str:
    r = subprocess.run(["git", "rev-parse", "HEAD:research/next-paper/seeded-referee/harness"], cwd=ROOT,
                       capture_output=True, text=True, check=True)
    return r.stdout.strip()


def tree_diff(a: str, b: str) -> set[str]:
    r = subprocess.run(["git", "diff", "--name-only", a, b], cwd=ROOT, capture_output=True, text=True, check=True)
    return set(r.stdout.split())


def load(lean_dir: Path = HERE / "lean") -> dict:
    pop = SC.population()
    rows_info = population_rows()
    refs_bytes = SC.REFS.read_bytes()
    refs = json.loads(refs_bytes)["references"]
    rows, inputs, lean = [], {}, {}
    for run, source, d in RUNS:
        man = json.loads((d / "stage-manifest.json").read_text())
        st_path, ld = d / "statements.json", lean_dir / run
        statements = json.loads(st_path.read_text())
        split = json.loads((ld / "batches.json").read_text()) if (ld / "batches.json").is_file() else None
        # (split run, split_labels.py) equiv.json was computed from the run's texts less the ones set aside
        eq_st = ld / "statements.labelled.json" if split else st_path
        eqs = [(ld / "equiv.json", eq_st)]
        aside: dict[str, dict | None] = {}
        if split:
            labelled = json.loads(eq_st.read_text())
            if any(labelled[w] != statements[w] for w in labelled) or \
                    sorted(set(labelled) | set(split["set_aside"])) != sorted(man["ids"]):
                sys.exit(f"refused: {rel(eq_st)} is not {rel(st_path)} less the texts set aside")
            for w in split["set_aside"]:
                a = ld / "alone" / w
                if json.loads((a / "statements.json").read_text()) != {w: statements[w]}:
                    sys.exit(f"refused: {rel(a)} does not hold {run} {w}'s text")
                aside[w] = None
                if (a / "equiv.json").is_file():
                    eqs.append((a / "equiv.json", a / "statements.json"))
        recs: dict[str, dict] = {}
        for eq_path, sp in eqs:
            eq = json.loads(eq_path.read_text())
            if eq["inputs"]["statements_sha256"] != sha(sp):
                sys.exit(f"refused: {rel(eq_path)} was not computed from {rel(sp)}")
            if eq["inputs"]["refs_sha256"] != hashlib.sha256(refs_bytes).hexdigest():
                sys.exit(f"refused: {rel(eq_path)} was computed against another references.json")
            recs.update(SC.record_index(eq))
        eq = json.loads((ld / "equiv.json").read_text())
        inputs[run] = {"statements": rel(st_path), "statements_sha256": sha(st_path),
                       "stage_manifest": rel(d / "stage-manifest.json"),
                       "stage_manifest_sha256": sha(d / "stage-manifest.json"),
                       "equiv": rel(ld / "equiv.json"), "equiv_sha256": sha(ld / "equiv.json")}
        if split:
            inputs[run]["split"] = {"batches": rel(ld / "batches.json"), "batches_sha256": sha(ld / "batches.json"),
                                    "set_aside": split["set_aside"],
                                    "alone_equiv_sha256": {w: sha(ld / "alone" / w / "equiv.json") for w in aside
                                                           if (ld / "alone" / w / "equiv.json").is_file()}}
        lean[run] = {k: eq[k] for k in ("scoring", "heartbeats", "obligations", "lean_files", "counts")}
        for wid in sorted(man["ids"]):
            for key in man["duplicates"][wid]:
                rec = recs.get(key)
                p = pop[key]
                if rec is None and wid in aside:
                    failed = [c["output"] for c in split["calls"] if c.get("alone") and c["texts"] == [wid]]
                    rec = {"outcome": None, "ref": key}
                    trig = ["the pinned harness's Lean batch failed on this text alone, no verdict ("
                            + (failed[0] if failed else "no record") + ")"]
                elif rec is None:
                    sys.exit(f"refused: {run}/{wid}: no equiv record for {key}")
                else:
                    trig = SC.harness_triggers(rec)
                label = "HARNESS_ERROR" if trig else rec["outcome"]
                row = {"run": run, "source": source, "id": wid, "key": key, "unit_id": p["row"],
                       "copy_of": p["copy_of"], "cluster": p["cluster"], "stratum": p["stratum"],
                       "claims": rows_info[p["row"]]["claims"], "verdict": refs[key]["verdict"],
                       "label": label, "direction": rec.get("direction") if label == "MISMATCH" else None,
                       "equiv_outcome": rec["outcome"], "class": klass(label),
                       "statement": statements[wid]["statement"]}
                if trig:
                    row["harness_error"] = trig
                if rec.get("detail") and row["class"] != "usable":
                    row["detail"] = rec["detail"]
                rows.append(row)
    return {"rows": rows, "inputs": inputs, "lean": lean, "pop": pop, "rows_info": rows_info}


def bases_of(rows: list[dict]) -> dict[tuple, list[dict]]:
    """{(run, id): its rows} in run order."""
    out: dict[tuple, list[dict]] = {}
    for r in rows:
        out.setdefault((r["run"], r["id"]), []).append(r)
    return out


def base_class(rs: list[dict]) -> str:
    """A text's class: its keys' class when they agree; otherwise the least usable one (a text is planted or used
    as faithful material only if every key it was written for allows it)."""
    return max((r["class"] for r in rs), key=CLASSES.index)


def all_clusters(pop: dict) -> list[str]:
    return sorted({v["cluster"] for v in pop.values()}, key=lambda c: int(c[2:]))


def coverage(d: dict) -> list[dict]:
    """Every draw cluster with no plantable base, with its reason (section 8)."""
    bases = bases_of(d["rows"])
    by_cl: dict[str, list] = {}
    for (run, wid), rs in bases.items():
        by_cl.setdefault(rs[0]["cluster"], []).append((run, wid, base_class(rs), rs))
    uncovered = {ln.split(" | ")[0]: ln.split(" | ")[1] for ln in unit_lines(HERE / "uncovered.txt")}
    out = []
    for c in all_clusters(d["pop"]):
        bs = by_cl.get(c, [])
        if any(k == "usable" for _, _, k, _ in bs):
            if c in uncovered:
                out.append({"cluster": c, "plantable": True, "reason": "listed in uncovered.txt, but the relabel "
                            "gives its arm S text a usable label", "bases": bs})
            continue
        if c in uncovered:
            why = f"no unit selected (uncovered.txt: {uncovered[c]})"
        elif not bs:
            why = "no base"
        elif any(k == "faithful only" for _, _, k, _ in bs):
            why = "its only eligible base is BINDER-ORDER (faithful material only)"
        else:
            why = "every base is ineligible"
        out.append({"cluster": c, "plantable": False, "reason": why, "bases": bs})
    return out


def base_desc(run: str, wid: str, rs: list[dict]) -> str:
    labs = ", ".join(r["label"] + (f" ({r['direction']})" if r["direction"] else "") for r in rs)
    return f"{run} {wid} {labs}"


def render_cov(d: dict) -> str:
    cov = coverage(d)
    lines = ["# seeded-referee bases: draw clusters with no plantable base (PREREG.md section 8); written by labels.py, "
             "do not edit",
             "# A plantable base is eligible and not BINDER-ORDER (section 7). 'no site in stratum' (a cluster whose "
             "eligible bases have no site in the chosen stratum) is decided at the draw, not here.",
             "# cluster | reason | its bases (writer run, id, label)"]
    for c in cov:
        if c["plantable"]:
            continue
        bs = "; ".join(base_desc(run, wid, rs) for run, wid, _, rs in c["bases"]) or "-"
        lines.append(f"{c['cluster']} | {c['reason']} | {bs}")
    return "\n".join(lines) + "\n"


def counts_table(rows_or_bases: list, keyf, cols: tuple, head: str) -> list[str]:
    groups: dict[str, Counter] = {}
    for x in rows_or_bases:
        k, v = keyf(x)
        groups.setdefault(k, Counter())[v] += 1
    lines = [f"| {head} | " + " | ".join(cols) + " | all |", "|---|" + "---:|" * (len(cols) + 1)]
    for k in groups:
        g = groups[k]
        lines.append(f"| {k} | " + " | ".join(str(g.get(c, 0)) for c in cols) + f" | {sum(g.values())} |")
    tot = Counter()
    for g in groups.values():
        tot.update(g)
    lines.append("| all | " + " | ".join(str(tot.get(c, 0)) for c in cols) + f" | {sum(tot.values())} |")
    return lines


def render_md(d: dict, tree: str, out_dir: Path = HERE) -> str:
    rows = d["rows"]
    bases = bases_of(rows)
    blist = [(run, wid, base_class(rs), rs) for (run, wid), rs in bases.items()]
    labels = sorted({r["label"] for r in rows}, key=lambda x: (klass(x) and CLASSES.index(klass(x)), x))
    runs_order = [r for r, _, _ in RUNS]
    n_use = sum(k == "usable" for _, _, k, _ in blist)
    n_bo = sum(k == "faithful only" for _, _, k, _ in blist)
    n_he = sum(r["label"] == "HARNESS_ERROR" for r in rows)
    cov = coverage(d)
    plantable_cl = [c for c in all_clusters(d["pop"]) if not any(x["cluster"] == c and not x["plantable"] for x in cov)]
    elig = n_use + n_bo
    hb = ', '.join(sorted({str(v['heartbeats']) for v in d['lean'].values()}))
    if out_dir == HERE:
        head = [
            "# Seeded-referee bases: Lean labels and eligibility (PREREG.md section 7)",
            "",
            "Written by `labels.py` (same directory); do not edit. `uv run python research/next-paper/seeded-referee/"
            "bases/labels.py --check` reproduces it, `labels.json` and `coverage.txt` byte for byte from the Lean runs "
            "in `lean/`.",
            "",
            f"- Labeller: the pinned harness `harness/` (tree `{tree}`, PREREG.md section 13), `equiv.py` at its "
            f"default budget, {hb} heartbeats, one batch per "
            "writer run (`run_labels.sh`; k2 and k3 split around failing texts, below), each base text against its "
            "unit's reference. A label is equiv's outcome, or "
            "HARNESS_ERROR where `score.harness_triggers` finds a trigger. No reads are taken."]
    else:
        od = rel(out_dir)
        head = [
            "# Seeded-referee bases: Lean labels and eligibility on the amended harness (PREREG.md section 7, "
            "Amendment 1)",
            "",
            f"Written by `../labels.py`; do not edit. `uv run python research/next-paper/seeded-referee/bases/labels.py "
            f"--out-dir {od} --harness-tree {tree} --check` reproduces it, `labels.json` and `coverage.txt` byte for "
            "byte from the Lean runs in `lean/` (this directory). The first labelling (`../LABELS.md`, tree "
            f"`{PINNED_TREE}`) stays committed beside it; `COMPARE.md` compares the two.",
            "",
            f"- Labeller: the amended harness `harness/` (tree `{tree}`: the section 13 tree with `leanrun.py` reading "
            f"Lean's coded error lines, `harness/CODED_ERRORS.md`), `equiv.py` at its default budget, {hb} heartbeats, "
            "one batch per writer run (`../run_relabel_a1.sh`, no split), each base text against its unit's reference. "
            "A label is equiv's outcome, or HARNESS_ERROR where `score.harness_triggers` finds a trigger. No reads "
            "are taken."]
    lines = head + [
        "- Bases: the 56 texts of the base writer run (k1, k2, k3; 57 unit keys, k3's w17 holding the cl68 row and its "
        "folded copy) and the 20 arm S texts (pilot 1 s1, pilot 2 s2), relabelled by the same harness (section 7).",
        "- Eligibility, from the label alone: usable = MATCH, OS-PROVED, LC-PROVED; faithful only = BINDER-ORDER; natural "
        "error = MISMATCH (any direction), OS-FALSE, LC-FALSE; dropped = every other label. A text's class is its keys' "
        "class (the least usable one if they disagree).",
        "",
        "Lean runs:",
        "",
        "| run | texts | unit keys | obligations | Lean files | heartbeats | equiv.json sha256 |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for run in runs_order:
        n_t = sum(1 for (r, _) in bases if r == run)
        n_k = sum(1 for x in rows if x["run"] == run)
        v = d["lean"][run]
        lines.append(f"| {run} | {n_t} | {n_k} | {v['obligations']} | {v['lean_files']} | {v['heartbeats']} | "
                     f"`{d['inputs'][run]['equiv_sha256']}` |")
    split = [run for run in runs_order if "split" in d["inputs"][run]]
    if split:
        lines += ["", "Split runs (`split_labels.py`): the one-batch run of " + ", ".join(split) + " failed "
                  "(leanrun BatchFailed: \"Lean did not reach ...\"; this Lean prints the failing elaboration as a named "
                  "error, `error(lean.synthInstanceFailed)`, which leanrun's error reader does not match). The same "
                  "equiv.py ran again on the run's texts less the text it named, until a run succeeded; each text set "
                  "aside was then run alone. The obligations column counts the main batch only."]
        for run in split:
            s = d["inputs"][run]["split"]
            lines.append(f"- {run}: set aside {', '.join(s['set_aside'])}; alone: "
                         + ", ".join(f"{w} " + ("labelled" if w in s["alone_equiv_sha256"] else "failed again")
                                     for w in s["set_aside"]) + f"; `batches.json` sha256 `{s['batches_sha256']}`")
    lines += ["", "## 1. Labels", "", "Per unit key, by writer run:", ""]
    lines += counts_table(rows, lambda r: (r["run"], r["label"]), tuple(labels), "run")
    lines += ["", "Per text (base), by class:", ""]
    lines += counts_table(blist, lambda b: ({"s1": "arm S", "s2": "arm S"}.get(b[0], "base writer run"), b[2]),
                          CLASSES, "source")
    lines += ["", f"HARNESS_ERROR labels: {n_he} (section 15: more than 2 over the study's plants and bases holds back "
              "the primary numbers; " + ("reported, not acted on here)." if out_dir == HERE else
                                         "the count of Amendment 1, over the plants and bases of the study together).")]
    for r in rows:
        if r["label"] == "HARNESS_ERROR":
            lines.append(f"- {r['run']} {r['id']} `{r['key']}`: {'; '.join(r['harness_error'])}")
    lines += ["", "## 2. Eligible bases against section 8's faithful constraint", "",
              f"- usable bases (MATCH, OS-PROVED, LC-PROVED): {n_use}",
              f"- BINDER-ORDER bases (faithful material only): {n_bo}",
              f"- eligible bases for the faithful constraint (usable + BINDER-ORDER, section 7): {elig} "
              f"({'at least' if elig >= FAITHFUL_NEED else 'fewer than'} {FAITHFUL_NEED}); faithful n = "
              f"{min(100, 2 * elig)}" + ("" if elig >= FAITHFUL_NEED else " (2 x the eligible bases, section 8)"),
              f"- draw clusters with a plantable base: {len(plantable_cl)} of {len(all_clusters(d['pop']))} "
              "(`coverage.txt` lists the rest)",
              "", "## 3. By claim kind (texts)", ""]
    lines += counts_table(sorted(blist, key=lambda b: b[3][0]["claims"]), lambda b: (b[3][0]["claims"], b[2]),
                          CLASSES, "claim kind")
    lines += ["", "## 4. Natural errors (certified; never mutated, never faithful, never pooled)", ""]
    errs = [r for r in rows if r["class"] == "natural error"]
    lines += [f"- {r['run']} {r['id']} {r['cluster']} {r['claims']}: {r['label']}"
              + (f" ({r['direction']})" if r["direction"] else "") + f"; unit `{r['unit_id']}` (key `{r['key']}`)"
              for r in errs] or ["- none"]
    lines += ["", "## 5. Dropped (uncertified, no natural-error claim)", ""]
    drop = [r for r in rows if r["class"] == "dropped"]
    lines += [f"- {r['run']} {r['id']} {r['cluster']} {r['claims']}: {r['label']}; unit `{r['unit_id']}`"
              + (f"; {r['detail']}" if r.get("detail") else "") for r in drop] or ["- none"]
    lines += ["", "## 6. Per cluster", "",
              "| cluster | claim kind | bases (writer run, id: label) | plantable |", "|---|---|---|---|"]
    by_cl: dict[str, list] = {}
    for b in blist:
        by_cl.setdefault(b[3][0]["cluster"], []).append(b)
    claims_of = {v["cluster"]: d["rows_info"][v["row"]]["claims"] for v in d["pop"].values()}
    for c in all_clusters(d["pop"]):
        bs = by_cl.get(c, [])
        desc = "; ".join(f"{run} {wid}: " + ", ".join(r["label"] for r in rs) for run, wid, _, rs in bs) or "-"
        lines.append(f"| {c} | {claims_of[c]} | {desc} | {'yes' if c in plantable_cl else 'no'} |")
    lines.append("")
    return "\n".join(lines)


def render_json(d: dict, tree: str, out_dir: Path = HERE) -> str:
    keep = ("run", "source", "id", "key", "unit_id", "copy_of", "cluster", "stratum", "claims", "verdict", "label",
            "direction", "equiv_outcome", "class", "harness_error", "detail")
    rows = [{k: r[k] for k in keep if k in r} for r in d["rows"]]
    what = "seeded-referee base labels (PREREG.md section 7), written by bases/labels.py"
    if out_dir != HERE:
        what += f" --out-dir {rel(out_dir)} --harness-tree {tree} (PREREG.md Amendment 1)"
    out = {"what": what,
           "harness_tree": tree, "inputs": d["inputs"], "lean": d["lean"], "rows": rows}
    return json.dumps(out, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def outputs(out_dir: Path = HERE, tree: str = PINNED_TREE) -> dict[Path, str]:
    """The three files of the labelling whose Lean runs are in out_dir/lean/, made by harness tree `tree`."""
    out_dir = out_dir.resolve()
    cur = harness_tree()
    if cur != tree and not tree_diff(tree, cur) <= RENDER_NEUTRAL:
        sys.exit(f"refused: the checked-out harness tree is {cur}; it differs from {tree}, which made the Lean runs in "
                 f"{rel(out_dir / 'lean')}, in more than {sorted(RENDER_NEUTRAL)}")
    d = load(out_dir / "lean")
    j, m, c = out_files(out_dir)
    return {j: render_json(d, tree, out_dir), m: render_md(d, tree, out_dir), c: render_cov(d)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if any output would differ")
    ap.add_argument("--out-dir", type=Path, default=HERE, help="the labelling's directory (Lean runs in <dir>/lean/)")
    ap.add_argument("--harness-tree", default=PINNED_TREE, help="the harness tree that made those Lean runs")
    a = ap.parse_args(argv)
    outs = outputs(a.out_dir, a.harness_tree)
    if a.check:
        bad = [rel(p) for p, t in outs.items() if not p.is_file() or p.read_text(encoding="utf-8") != t]
        print("ok" if not bad else "differs: " + ", ".join(bad))
        return 1 if bad else 0
    for p, t in outs.items():
        p.write_text(t, encoding="utf-8")
        print(f"wrote {rel(p)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
