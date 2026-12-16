"""PREREG.md Amendment 1: the first base labelling against the relabel on the amended harness tree.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/bases/compare_a1.py           # write relabel-a1/COMPARE.md
  uv run python research/next-paper/seeded-referee/bases/compare_a1.py --check   # exit 1 if it would differ

Reads only; no Lean. Inputs: the first labelling (labels.json, LABELS.md, coverage.txt here; census/BASES.md) and the
relabel (relabel-a1/labels.json, LABELS.md, coverage.txt, lean/<run>/run.txt; census/BASES-a1.md), both written by
labels.py and bases_census.py (each has its own --check). The section "Probe and controls" scans the Lean records
the v4 probe (probe/v4/lean/) and the v4 controls (harness/controls-v4/) committed, which ran on the old reader.
The clean-tree lines run git on fixed commits (the relabel's commit is the HEAD its run.txt files record), so the
output does not depend on the checkout.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = HERE.parent
ROOT = HERE.parents[3]
A1 = HERE / "relabel-a1"
OUT = A1 / "COMPARE.md"
OLD = {"labels": HERE / "labels.json", "md": HERE / "LABELS.md", "cov": HERE / "coverage.txt",
       "census": SR / "census" / "BASES.md"}
NEW = {"labels": A1 / "labels.json", "md": A1 / "LABELS.md", "cov": A1 / "coverage.txt",
       "census": SR / "census" / "BASES-a1.md"}
FIRST_RUN = ("2103544b797f0f31ebca26c582e5d5d9884afb73", "8418adcb3b6b6eacf0eff447611b1eaee4fd2c4b")
FIX_COMMIT = "5698904ad02481e3fcb619dc50c0a7ad0f0838d4"
AMENDED_TREE = "4258cad3fc5a7dc751b6820d8dbd08e9705f4121"
HARNESS = "research/next-paper/seeded-referee/harness"
RUNS = ("k1", "k2", "k3", "s1", "s2")
CLASSES = ("usable", "faithful only", "natural error", "dropped")
FIN1 = "bound variable type: ℝ vs ((Fin 1) → ℝ)"
SILENT = "no error inside the declaration (rejected for its axioms)"   # leanrun.run's log line for such a rejection
CODED = "error(lean."
# probe/v4/lean/*.json record as ran_on_commit a work-branch commit that main has under another id (rebased by the
# merge gate, same subject, same physverify/, lean/, harness/ and probe/ trees): this is main's id
PROBE_COMMIT = "e09e53d290ef92a9cff6a8ff8e9f3427a80750d7"
CONTROLS_COMMIT = "1b138c98107d64ddcd52910d8849f1874765fdaa"  # PREREG section 13: the v4 controls
PROBE = SR / "probe" / "v4" / "lean"
CONTROLS = SR / "harness" / "controls-v4"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def short(p: Path) -> str:
    return p.relative_to(SR).as_posix()


def git_quiet(*args: str) -> int:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True).returncode


def git_out(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def rows_by_key(lab: dict) -> dict[tuple, dict]:
    return {(r["run"], r["id"], r["key"]): r for r in lab["rows"]}


def texts(lab: dict) -> dict[tuple, list[dict]]:
    out: dict[tuple, list[dict]] = {}
    for r in lab["rows"]:
        out.setdefault((r["run"], r["id"]), []).append(r)
    return out


def text_class(rs: list[dict]) -> str:
    return max((r["class"] for r in rs), key=CLASSES.index)


def plantable(md: Path) -> tuple[int, int]:
    m = re.search(r"draw clusters with a plantable base: (\d+) of (\d+)", md.read_text(encoding="utf-8"))
    return int(m.group(1)), int(m.group(2))


def gate_table(md: Path) -> dict[str, dict]:
    """census/BASES*.md section 2: {atom name: {"role", "bases", "m_a", "slots", "open"}}."""
    out, on = {}, False
    for ln in md.read_text(encoding="utf-8").splitlines():
        if ln.startswith("| atom | role |"):
            on = True
            continue
        if on and ln.startswith("|---"):
            continue
        if on and ln.startswith("| "):
            c = [x.strip() for x in ln.strip("|").split("|")]
            out[c[0]] = {"role": c[1], "bases": int(c[2]), "m_a": int(c[3]), "slots": int(c[6]), "open": c[7]}
        elif on:
            break
    return out


def label_of(r: dict) -> str:
    return r["label"] + (f" ({r['direction']})" if r.get("direction") else "")


def cause(o: dict, n: dict) -> tuple[str, bool]:
    """(cause, expected) of a label change."""
    if o["label"] == "HARNESS_ERROR" and n["label"] == "STRUCTURE_DIFFERS" and FIN1 in (n.get("detail") or "") \
            and any("batch failed" in t for t in o.get("harness_error", [])):
        return ("the old reader's BatchFailed (coded-only elaboration errors of N1's rewrite, no axiom report; "
                "`harness/CODED_ERRORS.md` class B); the fixed reader reads the coded lines, the rewrite is "
                "uncertified, the raw text decides: the same half-lifted N1 rewrite as the 5 earlier "
                "'ℝ vs (Fin 1 → ℝ)' texts"), True
    return "NOT EXPECTED: only the 6 former HARNESS_ERROR texts may change (see Findings)", False


def counts_old_new(keys: list, old: Counter, new: Counter, head: str) -> list[str]:
    lines = [f"| {head} | first labelling | relabel | change |", "|---|---:|---:|---:|"]
    for k in keys:
        a, b = old.get(k, 0), new.get(k, 0)
        lines.append(f"| {k} | {a} | {b} | {b - a:+d} |" if a != b else f"| {k} | {a} | {b} | 0 |")
    lines.append(f"| all | {sum(old.values())} | {sum(new.values())} | {sum(new.values()) - sum(old.values()):+d} |")
    return lines


def run_commit() -> tuple[str, list[str]]:
    """The relabel's HEAD as every run.txt records it (they must agree), and their local-change lines."""
    heads, local = set(), []
    for run in RUNS:
        txt = (A1 / "lean" / run / "run.txt").read_text(encoding="utf-8")
        heads.add(re.search(r"^HEAD ([0-9a-f]{40})$", txt, re.M).group(1))
        local.append(f"{run}: " + re.search(r"^local changes under .*: (\d+)$", txt, re.M).group(1))
        if not re.search(r"^end .*, exit 0$", txt, re.M):
            sys.exit(f"refused: {rel(A1 / 'lean' / run / 'run.txt')} has no end line")
    if len(heads) != 1:
        sys.exit(f"refused: the relabel's runs record different HEADs: {sorted(heads)}")
    return heads.pop(), local


# ---- probe and controls: what the old reader could have hidden ---------------------------------------------------

def scan_errors_map(d: dict) -> tuple[int, int, int]:
    """(rejected obligations listed, silent rejections, coded lines) of an errors map {name: [lines]}."""
    n = silent = coded = 0
    for v in d.values():
        n += 1
        silent += v == [SILENT]
        coded += sum(CODED in x for x in v)
    return n, silent, coded


def probe_scan() -> list[dict]:
    rows = []
    for p in sorted(PROBE.glob("labels-*-errors.json")):
        n, s, c = scan_errors_map(json.loads(p.read_text()))
        rows.append({"file": p, "kind": "equiv errors log (labels)", "rejected": n, "silent": s, "coded": c,
                     "failed": None})
    for p in sorted(PROBE.glob("labels-*.json")):
        if p.name.endswith("-errors.json"):
            continue
        units = json.loads(p.read_text())["equiv"]["units"]
        bf = sum(u.get("outcome") == "BATCH-FAILED" for u in units.values())
        rows.append({"file": p, "kind": f"equiv records (labels), {len(units)} units", "rejected": None,
                     "silent": None, "coded": None, "failed": bf})
    for p in sorted(PROBE.glob("truth-*.json")):
        ents = json.loads(p.read_text())["entries"]
        errs = {f"{k}/{n}": v for k, e in ents.items() for n, v in e["errors"].items()}
        unlisted = sum(1 for e in ents.values() for n, ok in e["results"].items() if not ok and n not in e["errors"])
        n, s, c = scan_errors_map(errs)
        rows.append({"file": p, "kind": f"truth batches, {len(ents)} entries, per-obligation errors", "rejected": n,
                     "silent": s + unlisted, "coded": c, "failed": sum(bool(e["batch_failed"]) for e in ents.values())})
    for p in sorted(CONTROLS.glob("*_errors*.json")):
        n, s, c = scan_errors_map(json.loads(p.read_text()))
        rows.append({"file": p, "kind": "equiv errors log (control)", "rejected": n, "silent": s, "coded": c,
                     "failed": 0})
    for p in sorted(CONTROLS.glob("c3-polarity-check/**/equiv*.json")) + sorted(CONTROLS.glob("c3-polarity-check/*equiv*.json")):
        rows.append({"file": p, "kind": "equiv records only (no errors log kept)", "rejected": None, "silent": None,
                     "coded": None, "failed": 0})
    seen, out = set(), []
    for r in rows:
        if r["file"] not in seen:
            seen.add(r["file"])
            out.append(r)
    return out


def raw_text_hits() -> dict[str, int]:
    """Plain-text search of every file under probe/v4/lean/ and harness/controls-v4/ (any kept raw output would show)."""
    files = [p for d in (PROBE, CONTROLS) for p in sorted(d.rglob("*")) if p.is_file()]
    pats = {"error(lean.": 0, "BatchFailed": 0, "did not reach": 0}
    for p in files:
        t = p.read_text(encoding="utf-8", errors="replace")
        for k in pats:
            pats[k] += t.count(k)
    pats["files"] = len(files)
    return pats


# ---- render --------------------------------------------------------------------------------------------------------

def render() -> str:
    lo, ln = json.loads(OLD["labels"].read_text()), json.loads(NEW["labels"].read_text())
    ro, rn = rows_by_key(lo), rows_by_key(ln)
    if set(ro) != set(rn):
        sys.exit(f"refused: the two labellings have different unit keys: {sorted(set(ro) ^ set(rn))}")
    to, tn = texts(lo), texts(ln)
    keys = list(ro)
    changes = [(k, ro[k], rn[k]) for k in keys if label_of(ro[k]) != label_of(rn[k])]
    unexpected = [(k, o, n) for k, o, n in changes if not cause(o, n)[1]]
    detail_only = [(k, ro[k], rn[k]) for k in keys if label_of(ro[k]) == label_of(rn[k])
                   and (ro[k].get("detail") != rn[k].get("detail") or ro[k]["equiv_outcome"] != rn[k]["equiv_outcome"])]
    head, local = run_commit()

    L = ["# Seeded-referee bases: first labelling vs the relabel on the amended harness (PREREG.md Amendment 1)", "",
         "Written by `../compare_a1.py`; do not edit. `uv run python research/next-paper/seeded-referee/bases/"
         "compare_a1.py --check` reproduces it byte for byte.", "",
         "- First labelling: `bases/labels.json` etc., harness tree `" + lo["harness_tree"] + "` (PREREG section 13), "
         "k2 and k3 split around their failing texts (`split_labels.py`).",
         "- Relabel: `bases/relabel-a1/`, harness tree `" + ln["harness_tree"] + "` (the section 13 tree with "
         "`leanrun.py` reading Lean's coded error lines; `harness/CODED_ERRORS.md`), one batch per writer run, no split "
         "(`run_relabel_a1.sh`), same equiv.py default budget.", "",
         "Inputs (sha256):", ""]
    for d in (OLD, NEW):
        L += [f"- `{short(p)}` {sha(p)}" for p in d.values()]

    # clean tree
    fr = git_quiet("diff", "--quiet", FIRST_RUN[0], FIRST_RUN[1], "--", "src", "lean")
    fr_pv = git_quiet("diff", "--quiet", FIRST_RUN[0], FIRST_RUN[1], "--", "physverify", "lean")
    rl = git_quiet("diff", "--quiet", FIX_COMMIT, head, "--", "src", "lean")
    rl_pv = git_quiet("diff", "--quiet", FIX_COMMIT, head, "--", "physverify", "lean")
    tree = git_out("rev-parse", f"{head}:{HARNESS}")
    src_exists = git_quiet("cat-file", "-e", f"{head}:src") == 0
    word = {0: "exit 0, no difference", 1: "exit 1, THE TREES DIFFER"}
    L += ["", "## Clean tree", "",
          f"- First labelling: `git diff --quiet {FIRST_RUN[0]} {FIRST_RUN[1][:8]} -- src lean`: "
          f"{word.get(fr, f'exit {fr}')}.",
          f"- Relabel: `git diff --quiet {FIX_COMMIT} HEAD -- src lean`, HEAD = the relabel's commit `{head}` (every "
          f"`lean/<run>/run.txt`): {word.get(rl, f'exit {rl}')}; `git rev-parse HEAD:{HARNESS}` = `{tree}` "
          + ("(the amended tree)." if tree == AMENDED_TREE else f"(NOT the amended tree {AMENDED_TREE})."),
          "- " + ("The repository has no `src/` directory: " if not src_exists else "") +
          "the Python package the harness imports is `physverify/` (Lean is called through "
          "`physverify/lean_backend.py`), so the same two diffs over `physverify lean`: first labelling "
          f"{word.get(fr_pv, f'exit {fr_pv}')}; relabel {word.get(rl_pv, f'exit {rl_pv}')}.",
          "- Local changes under `physverify/`, `lean/` and `harness/` when each relabel run started (`git status "
          "--porcelain`, run.txt): " + ", ".join(local) + "."]

    # changes
    L += ["", "## Label changes", "",
          f"{len(changes)} of {len(keys)} unit keys changed label; {len(unexpected)} change(s) outside the 6 former "
          "HARNESS_ERROR texts.", ""]
    if unexpected:
        L += ["**Findings (changes not explained by the reader fix):**", ""]
        L += [f"- {k[0]} {k[1]} `{k[2]}`: {label_of(o)} -> {label_of(n)}" for k, o, n in unexpected] + [""]
    L += ["| run | id | unit key | first labelling | relabel | cause |", "|---|---|---|---|---|---|"]
    for k, o, n in changes:
        L.append(f"| {k[0]} | {k[1]} | `{k[2]}` | {label_of(o)} | {label_of(n)}"
                 + (f": {n['detail']}" if n.get("detail") else "") + f" | {cause(o, n)[0]} |")
    L += ["", f"Same label, other field changed (equiv outcome or detail): {len(detail_only)}."]
    L += [f"- {k[0]} {k[1]} `{k[2]}` {label_of(o)}: detail {o.get('detail')!r} -> {n.get('detail')!r}"
          for k, o, n in detail_only]

    # Lean records
    L += ["", "## Lean records (equiv.json and the errors log, per writer run)", "",
          "Common unit records are compared as written and with the batch's unit index masked (`n1_u013` and "
          "`n1_u017` name the same certificate in batches of different composition). Silent rejections: errors-log "
          f"entries `{SILENT}` (a rejected theorem with no error line the reader saw); coded lines: errors-log lines "
          "with `error(lean.`.", "",
          "| run | equiv.json | errors log | unit records old / new | common records differing | ... beyond the unit "
          "index | silent rejections old -> new | coded lines old -> new |", "|---|---|---|---:|---:|---:|---:|---:|"]
    for run in RUNS:
        po, pn = HERE / "lean" / run, A1 / "lean" / run
        eo, en = json.loads((po / "equiv.json").read_text()), json.loads((pn / "equiv.json").read_text())
        xo, xn = json.loads((po / "equiv-errors.json").read_text()), json.loads((pn / "equiv-errors.json").read_text())
        for w in sorted(p.name for p in (po / "alone").glob("*")) if (po / "alone").is_dir() else []:
            if (po / "alone" / w / "equiv-errors.json").is_file():
                xo = {**xo, **json.loads((po / "alone" / w / "equiv-errors.json").read_text())}
        ua, ub = eo["units"], en["units"]
        common = sorted(set(ua) & set(ub))
        mask = lambda x: re.sub(r"_u\d{3}(n?)\b", r"_uXXX\1", json.dumps(x, sort_keys=True))  # noqa: E731
        dif = [k for k in common if ua[k] != ub[k]]
        dif2 = [k for k in dif if mask(ua[k]) != mask(ub[k])]
        same = lambda a, b: "byte-identical" if a.read_bytes() == b.read_bytes() else "differs"  # noqa: E731
        so, sn = (scan_errors_map(x) for x in (xo, xn))
        L.append(f"| {run} | {same(po / 'equiv.json', pn / 'equiv.json')} | "
                 f"{same(po / 'equiv-errors.json', pn / 'equiv-errors.json')} | {len(ua)} / {len(ub)} | {len(dif)} | "
                 f"{len(dif2)} | {so[1]} -> {sn[1]} | {so[2]} -> {sn[2]} |")
    L += ["", "The first labelling's k2 and k3 records cover their main (split) batch only: the texts set aside failed "
          "alone and left no record. The relabel's extra unit records are those texts. The 15 old silent rejections are "
          "the 5 earlier 'ℝ vs (Fin 1 → ℝ)' texts' rewritten-plan theorems, 3 each (`elab_u<i>n`, `fnf_u<i>n`, "
          "`fbt_u<i>n`): Lean recovered with a `sorryAx` declaration, so each was rejected for its axioms with no "
          "error line the old reader could see. The fixed reader reads "
          "their coded lines (an ordinary ELAB rejection); the verdicts are the same."]

    # counts
    L += ["", "## Counts", "", "Labels per unit key:", ""]
    labs = sorted({r["label"] for r in lo["rows"]} | {r["label"] for r in ln["rows"]})
    L += counts_old_new(labs, Counter(r["label"] for r in lo["rows"]), Counter(r["label"] for r in ln["rows"]),
                        "label")
    L += ["", "Texts by class (a text's class is the least usable of its keys'):", ""]
    L += counts_old_new(list(CLASSES), Counter(text_class(v) for v in to.values()),
                        Counter(text_class(v) for v in tn.values()), "class")
    L += ["", "Labels per unit key, by writer run (first labelling -> relabel, changed cells only):", ""]
    L += ["| run | keys | changed | first labelling | relabel |", "|---|---:|---:|---|---|"]
    for run in RUNS:
        co = Counter(r["label"] for r in lo["rows"] if r["run"] == run)
        cn = Counter(r["label"] for r in ln["rows"] if r["run"] == run)
        diff = [lab for lab in labs if co.get(lab, 0) != cn.get(lab, 0)]
        L.append(f"| {run} | {sum(cn.values())} | {sum(1 for k, _, _ in changes if k[0] == run)} | "
                 + (", ".join(f"{lab} {co.get(lab, 0)}" for lab in diff) or "-") + " | "
                 + (", ".join(f"{lab} {cn.get(lab, 0)}" for lab in diff) or "-") + " |")
    L += ["", "Texts by claim kind and class (usable / faithful only / natural error / dropped):", "",
          "| claim kind | first labelling | relabel |", "|---|---|---|"]
    for kind in sorted({v[0]["claims"] for v in to.values()}):
        f = [" / ".join(str(Counter(text_class(v) for v in t.values() if v[0]["claims"] == kind).get(c, 0))
                        for c in CLASSES) for t in (to, tn)]
        L.append(f"| {kind} | {f[0]} | {f[1]} |" + ("" if f[0] == f[1] else " changed"))
    n_use = [sum(text_class(v) == "usable" for v in t.values()) for t in (to, tn)]
    n_bo = [sum(text_class(v) == "faithful only" for v in t.values()) for t in (to, tn)]
    he = [sum(r["label"] == "HARNESS_ERROR" for r in lab["rows"]) for lab in (lo, ln)]
    pl = [plantable(OLD["md"]), plantable(NEW["md"])]
    L += ["", "| | first labelling | relabel |", "|---|---:|---:|",
          f"| usable bases (texts) | {n_use[0]} | {n_use[1]} |",
          f"| eligible bases for the faithful constraint (usable + BINDER-ORDER) | {n_use[0] + n_bo[0]} | "
          f"{n_use[1] + n_bo[1]} |",
          f"| draw clusters with a plantable base | {pl[0][0]} of {pl[0][1]} | {pl[1][0]} of {pl[1][1]} |",
          f"| HARNESS_ERROR labels (unit keys) | {he[0]} | {he[1]} |"]

    # census gate
    go, gn = gate_table(OLD["census"]), gate_table(NEW["census"])
    L += ["", "## Census gate, per atom (census/BASES.md vs census/BASES-a1.md, section 8; non-binding quotas)", "",
          "| atom | role | m_a first | m_a relabel | slot ceiling first | slot ceiling relabel | m_a >= 10 (relabel) |",
          "|---|---|---:|---:|---:|---:|---|"]
    for a, v in gn.items():
        o = go.get(a, {"m_a": "-", "slots": "-"})
        L.append(f"| {a} | {v['role']} | {o['m_a']} | {v['m_a']} | {o['slots']} | {v['slots']} | {v['open']} |")

    # the N1 limitation
    fin = [r for r in ln["rows"] if FIN1 in (r.get("detail") or "")]
    L += ["", "## The N1 limitation in the relabel", "",
          f"Unit keys labelled STRUCTURE_DIFFERS with `{FIN1}` in the relabel: {len(fin)} (expected 11: the 6 former "
          "HARNESS_ERROR texts and the 5 the first labelling already gave this label)"
          + ("." if len(fin) == 11 else f". THE COUNT IS {len(fin)}, NOT 11."), ""]
    old_fin = {(r["run"], r["id"]) for r in lo["rows"] if FIN1 in (r.get("detail") or "")}
    L += [f"- {r['run']} {r['id']} {r['cluster']} {r['claims']}: `{r['key']}`"
          + (" (already this label in the first labelling)" if (r["run"], r["id"]) in old_fin else
             " (first labelling: " + label_of(ro[(r["run"], r["id"], r["key"])]) + ")") for r in fin]

    # probe and controls
    scan = probe_scan()
    hits = raw_text_hits()
    tot_s = sum(r["silent"] or 0 for r in scan)
    tot_f = sum(r["failed"] or 0 for r in scan)
    tot_c = sum(r["coded"] or 0 for r in scan)
    L += ["", "## Probe and controls (old reader): coded-line check", "",
          "The v4 probe (`probe/v4/`, harness tree df1b2fc7, whose `leanrun.py` is byte-identical to the section 13 "
          "tree's) and the v4 controls (`harness/controls-v4/`) ran on the old reader. Neither kept Lean's raw output: "
          "`probe/v4/lean/` and `harness/controls-v4/` hold equiv records, leanrun's parsed error logs and the probe's "
          "truth records only. A grep for `error(lean.` there finds nothing by construction (the old reader dropped "
          "coded lines from the parsed logs), so we use the PROXY: a rejection with zero parsed error lines (leanrun "
          f"logs it as `{SILENT}`; for the truth records also a rejected obligation with no errors entry), which is what "
          "a theorem with only coded errors and a `sorryAx` axiom report leaves, plus any batch that failed as a whole "
          "(BatchFailed / \"did not reach\", which a coded-only theorem with no axiom report causes). All counts below "
          "are proxy counts.", "",
          "| file | what it keeps | rejections listed | silent rejections (proxy) | parsed coded lines | failed "
          "batches / units |", "|---|---|---:|---:|---:|---:|"]
    for r in scan:
        f = lambda x: "-" if x is None else str(x)  # noqa: E731
        L.append(f"| `{short(r['file'])}` | {r['kind']} | {f(r['rejected'])} | {f(r['silent'])} | {f(r['coded'])} | "
                 f"{f(r['failed'])} |")
    L += ["", f"Totals: {tot_s} silent rejections, {tot_f} failed batches or BATCH-FAILED units, {tot_c} coded lines. "
          f"Plain-text search of all {hits['files']} files under `probe/v4/lean/` and `harness/controls-v4/`: "
          f"`error(lean.` {hits['error(lean.']}, `BatchFailed` {hits['BatchFailed']}, `did not reach` "
          f"{hits['did not reach']}. A committed `equiv.json` is itself a completed run (equiv.py writes nothing when "
          "a batch fails), so the c3 polarity check's equiv-only files cannot hide a failed batch; they kept no errors "
          "log, so silent rejections there cannot be counted.",
          "" if tot_s or tot_f else "", ]
    if tot_s or tot_f:
        L += ["**Hits: the amendment waits for the team's decision (see the list above).**", ""]
    else:
        L += ["No hit: no probe or control obligation shows the signature the reader fix could change.", ""]
    lb = {c: hashlib.sha256(subprocess.run(["git", "show", f"{c}:physverify/lean_backend.py"], cwd=ROOT,
                                           capture_output=True, check=True).stdout).hexdigest()
          for c in (PROBE_COMMIT, CONTROLS_COMMIT, FIRST_RUN[1], FIX_COMMIT)}
    lb_same = len(set(lb.values())) == 1
    L += ["Direction. The old reader could not produce a false PROVED. The verdict of each theorem is computed in "
          "`physverify/lean_backend.py` `check_batch` (lines 132-139; the file is "
          + (f"byte-identical, sha256 `{next(iter(lb.values()))}`, " if lb_same else "NOT the same ")
          + "at the probe's run commit (main's id " + PROBE_COMMIT[:8] + " for the ran_on_commit of `probe/v4/lean/`, "
          "rebased by the merge gate), the controls' " + CONTROLS_COMMIT[:8] + ", the first "
          "labelling's " + FIRST_RUN[1][:8] + " and the fix commit " + FIX_COMMIT[:8] + "): any line matching "
          "`:\\d+:\\d+: error` inside the theorem's lines rejects it, and that pattern matches coded lines "
          "(`error(lean.…)` begins with `error`); a theorem is also rejected unless its own `#print axioms` report "
          "exists and lists only the standard axioms (an elaboration error that Lean recovers from leaves `sorryAx`). "
          "`harness/leanrun.py` `run` only copies that verdict (line 57, `out[name] = r.ok`, the same line in the old "
          "and the amended tree); its error reader `_own_errors` decides only whether a rejected theorem (`not r.ok`) "
          "with no error line of its own and no axiom report fails the batch (lines 54-56, BatchFailed), and what the "
          "errors log says. So the bug yields only a silent rejection (axiom report present) or a "
          "whole-batch \"did not reach\" (no report): a hit can change a rejection's class or fail a batch, never "
          "make a proof.", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="exit 1 if COMPARE.md would differ")
    a = ap.parse_args(argv)
    text = render()
    if a.check:
        same = OUT.is_file() and OUT.read_text(encoding="utf-8") == text
        print("ok" if same else f"differs: {rel(OUT)}")
        return 0 if same else 1
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {rel(OUT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
