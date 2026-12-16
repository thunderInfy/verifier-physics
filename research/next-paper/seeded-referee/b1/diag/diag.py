"""Pre-signing B1 polarity diagnostic (CONSEQUENCE.md): material, bundle, runs and the report DIAG.md.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/b1/diag/diag.py --build   # units.json and bundle/ from the sources
  uv run python research/next-paper/seeded-referee/b1/diag/diag.py --run     # b1.py on bundle/: plain x2, reference x1
  uv run python research/next-paper/seeded-referee/b1/diag/diag.py           # write DIAG.md from units.json + raw/
  uv run python research/next-paper/seeded-referee/b1/diag/diag.py --check   # exit 1 unless units.json, bundle/ and
                                                                            # DIAG.md are what the sources give

The material is the one CONSEQUENCE.md's "Material" paragraph fixes before the run:
- population.txt rows minus the 56 bases (full row text), minus every row whose reference statement is byte-identical
  to a base row's reference or store statement (a base text);
- the side of a unit is "neg" for a correct statement with a leading ¬ (REFUTED rows: the reference of
  `harness/reference.py`'s build(), plus the certified texts below), "exists" for the one correct refutation text
  without a leading ¬ (reported apart), and "control2" for the VERIFIED rows left (reference plus certified texts):
  the same-cluster control is empty;
- certified = a text other than the reference whose equiv.py record against the current references.json is MATCH or
  BINDER-ORDER at N and 2N in the newest comparator run holding it (CERTIFIED lists them; --check re-scans every equiv
  record under research/next-paper/ and refuses if a current-reference MATCH / BINDER-ORDER text of a kept row is
  missing from CERTIFIED).

The bundle is b1.py's layout: common/ as staged for B1 (`../stage_b1.py` common_files: the library and three
excerpts), common/specs/<tag>.json (the spec as the writers and referees get it, build_10ii.spec_file) and
bundles/x/statements/<tag>.lean (build_10ii.render, the study's statement file: the header line, part 1 and the aids
b1.py does not read). Tags d01, d02, ... are neutral; units.json maps them to rows.

b1.py is never edited here. It is read from `../author/b1.py` if that file exists, else from the read-only clean-room
copy B1_CLEAN; its sha256 must be B1_SHA256 either way.
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import math
import subprocess
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SR = HERE.parents[1]                         # research/next-paper/seeded-referee
NP = SR.parent                               # research/next-paper
sys.dont_write_bytecode = True
sys.path.insert(0, str(SR / "harness"))
sys.path.insert(0, str(SR / "b1"))

B1_SHA256 = "03117f5189eb74202227302d9db1e21fb73646e24bf2bd732022cd8cf04c277e"
B1_AUTHOR = SR / "b1" / "author" / "b1.py"
B1_CLEAN = Path("/home/quetictech/dev/office/state/clean/w1491/b1.py")
POPULATION = NP / "fresh-writer" / "population.txt"
BASES = SR / "bases" / "units.txt"
REFS = NP / "fresh-writer" / "harness" / "data" / "references.json"
UNITS = HERE / "units.json"
BUNDLE = HERE / "bundle"
STATEMENTS = BUNDLE / "bundles" / "x" / "statements"
RAW = HERE / "raw"
DIAG = HERE / "DIAG.md"
CONSEQUENCE = HERE / "CONSEQUENCE.md"
GOOD = ("MATCH", "BINDER-ORDER")

# The certified texts (CONSEQUENCE.md, Material 3-7): (run folder under research/next-paper/, kind, record id).
# kind "writer": stage-manifest id; kind "cN": a comparator control file and its record label.
CERTIFIED = [
    ("fresh-writer/runs/pilot/rescored-rev9/writer/s1", "writer", "w01"),
    ("fresh-writer/runs/pilot/rescored-rev9/writer/s1", "writer", "w02"),
    ("fresh-writer/runs/pilot/rescored-rev9/writer/s1", "writer", "w03"),
    ("fresh-writer/runs/pilot/rescored-rev9/writer/s1", "writer", "w06"),
    ("fresh-writer/runs/pilot/rescored-rev9/writer/s1", "writer", "w07"),
    ("fresh-writer/runs/pilot/rescored-rev9/writer/s1", "writer", "w09"),
    ("fresh-writer/runs/pilot2/writer/s2", "writer", "w02"),
    ("fresh-writer/runs/pilot2/writer/s2", "writer", "w04"),
    ("fresh-writer/runs/pilot2/writer/s2", "writer", "w07"),
    ("seeded-referee/harness/controls-v4", "c3", "S1 rename lam, w (tvd)"),
    ("seeded-referee/harness/controls-v4", "c3", "S2 commute and reorder (conservation, pole unit)"),
    ("seeded-referee/harness/controls-v4", "c4", "P-ref, ¬ ∀ form (refutation)"),
    ("seeded-referee/harness/controls-v4", "c4", "N-exists, ∃ form (refutation)"),
    ("seeded-referee/harness/controls-v4", "c4", "P-tvd (tvd_harten)"),
    ("seeded-referee/harness/controls-v4", "c4", "P-cons (conservation)"),
    ("seeded-referee/harness/controls-v4", "c4", "P-cst (consistency)"),
]

SIDES = {"neg": "correct, leading ¬ (REFUTED rows)",
         "exists": "correct refutation without a leading ¬ (∃ form; reported apart)",
         "control2": "correct, no leading ¬ (second control line: every kept non-base VERIFIED row)"}


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def dump(o) -> bytes:
    return (json.dumps(o, ensure_ascii=False, indent=1) + "\n").encode()


def rel(p: Path) -> str:
    return str(Path(p).resolve().relative_to(ROOT))


def b1_path() -> tuple[Path, str]:
    if B1_AUTHOR.is_file():
        return B1_AUTHOR, "research/next-paper/seeded-referee/b1/author/b1.py (on main)"
    return B1_CLEAN, f"{B1_CLEAN} (read-only clean-room copy; ../author/b1.py is not on this branch)"


def b1_sha() -> str:
    return sha256(b1_path()[0].read_bytes())


# ---------------------------------------------------------------- the material

def rows() -> tuple[list[str], set[str]]:
    pop = [ln.strip() for ln in POPULATION.read_text().splitlines() if ln.strip() and not ln.startswith("#")]
    bases = {ln.strip() for ln in BASES.read_text().splitlines() if ln.strip() and not ln.startswith("#")}
    return pop, bases


def verdict_of(row: str) -> str:
    return row.split(" :: ")[3].split(" | ")[0].strip()


def cluster_of(row: str) -> str:
    return row.split(" | ")[-1].strip()


def certified_text(run: str, kind: str, rid: str) -> dict:
    """{key, statement, labels} of one CERTIFIED entry, read from its run folder (refuses on any doubt)."""
    d = NP / run
    if kind == "writer":
        key = json.loads((d / "stage-manifest.json").read_text())["ids"][rid]
        text = json.loads((d / "statements.json").read_text())[rid]["statement"]
        files, rk = ["equiv.json", "equiv_2N.json"], key
    else:
        key = json.loads((d / f"{kind}_ids.json").read_text())[rid]
        text = json.loads((d / f"{kind}_statements.json").read_text())[rid]["statement"]
        files, rk = [f"{kind}_equiv.json", f"{kind}_equiv_2N.json"], rid
    labels = []
    for f in files:
        e = json.loads((d / f).read_text())
        if e["inputs"]["refs_sha256"] != sha256(REFS.read_bytes()):
            raise SystemExit(f"{run}/{f}: not scored against the current references.json")
        labels.append(e["units"][rk]["outcome"])
    if any(x not in GOOD for x in labels):
        raise SystemExit(f"{run} {rid}: labels {labels}, not certified")
    return {"key": key, "statement": text, "labels": labels, "source": f"research/next-paper/{run} {kind} {rid!r}"}


def certified_search(kept: set[str], refs: dict) -> set[tuple[str, str]]:
    """Every (key, text) of a kept row, other than its reference, with a MATCH / BINDER-ORDER record against the
    current references.json anywhere under research/next-paper/ (the completeness check of CERTIFIED)."""
    out = set()
    cur = sha256(REFS.read_bytes())
    for p in sorted(glob.glob(str(NP / "**" / "*equiv*.json"), recursive=True)):
        if "errors" in Path(p).name:
            continue
        P = Path(p)
        e = json.loads(P.read_text())
        if not isinstance(e, dict) or not isinstance(e.get("units"), dict):
            continue
        if e.get("inputs", {}).get("refs_sha256") != cur:
            continue
        stem = P.name.split("equiv")[0]
        st_f, id_f, man = P.with_name(stem + "statements.json"), P.with_name(stem + "ids.json"), \
            P.with_name("stage-manifest.json")
        st = json.loads(st_f.read_text()) if st_f.is_file() else {}
        ids = json.loads(id_f.read_text()) if id_f.is_file() else {}
        mids = json.loads(man.read_text())["ids"] if man.is_file() else {}
        for rk, u in e["units"].items():
            if not isinstance(u, dict) or u.get("outcome") not in GOOD:
                continue
            key = ids.get(rk, rk)
            if key not in kept:
                continue
            sid = u.get("id") or next((i for i, k in mids.items() if k == key), rk)
            s = st.get(sid, st.get(rk))
            text = s.get("statement") if isinstance(s, dict) else s
            if text is None:
                continue                      # a rerun without its own statements file (d1: the store texts)
            if text != refs[key]["statement"]:
                out.add((key, text))
    return out


def material() -> dict:
    """The units (in tag order), the exclusions and the counts, from the sources."""
    import reference as R
    import score as SC
    refs = R.build()["references"]
    on_disk = json.loads(REFS.read_text())["references"]
    if refs != on_disk:
        raise SystemExit("reference.py build() differs from data/references.json")
    pop, bases = rows()
    popmap = SC.population()
    key_of = {v["row"]: k for k, v in popmap.items() if v["copy_of"] is None}
    row_of = {}
    for r in pop:
        rid = r.split(" | ")[0].strip()
        row_of[key_of[rid]] = r
    base_keys = sorted(k for k, r in row_of.items() if r in bases)
    if len(base_keys) != len(bases):
        raise SystemExit(f"{len(base_keys)} population rows match the {len(bases)} base rows")
    base_texts = {refs[k][f] for k in base_keys for f in ("statement", "source_statement")}
    excluded, kept = [], {}
    for k in sorted(row_of):
        r = row_of[k]
        if r in bases:
            continue
        ref = refs.get(k)
        if ref is None:
            excluded.append({"key": k, "row": r, "reason": "no reference statement"})
        elif ref["problems"]:
            excluded.append({"key": k, "row": r, "reason": "reference has problems: " + "; ".join(ref["problems"])})
        elif ref["statement"] in base_texts:
            excluded.append({"key": k, "row": r, "reason": "reference statement is a base text (same store "
                                                             "statement as a base row of its cluster)"})
        else:
            kept[k] = r
    cert = [certified_text(*c) for c in CERTIFIED]
    found = certified_search(set(kept), refs)
    listed = {(c["key"], c["statement"]) for c in cert}
    if found - listed:
        raise SystemExit(f"certified texts missing from CERTIFIED: {sorted(found - listed)}")
    items = []
    for k, r in kept.items():
        items.append({"key": k, "row": r, "statement": refs[k]["statement"], "source": "reference (harness/"
                      "reference.py build())", "labels": []})
    for c in cert:
        if c["key"] not in kept:
            raise SystemExit(f"{c['source']}: its row is not kept")
        if c["statement"] == refs[c["key"]]["statement"] or c["statement"] in base_texts:
            raise SystemExit(f"{c['source']}: the reference or a base text")
        items.append({**c, "row": kept[c["key"]]})
    units = []
    for it in items:
        v = verdict_of(it["row"])
        neg = it["statement"].lstrip().startswith("¬")
        if v == "REFUTED":
            side = "neg" if neg else "exists"
        elif v == "VERIFIED" and not neg:
            side = "control2"
        else:
            raise SystemExit(f"{it['source']}: verdict {v} with leading ¬ {neg}")
        if it["source"].startswith("reference") and v == "REFUTED" and not neg:
            raise SystemExit(f"{it['key']}: REFUTED reference without a leading ¬")
        units.append({"side": side, "key": it["key"], "row": it["row"], "cluster": cluster_of(it["row"]),
                      "verdict": v, "polarity": "¬" if neg else "none", "claim": refs[it["key"]]["claim"],
                      "source": it["source"], "equiv_labels": it["labels"], "statement": it["statement"]})
    order = {"neg": 0, "exists": 1, "control2": 2}
    units.sort(key=lambda u: (order[u["side"]], u["cluster"], u["key"], u["source"] != "reference (harness/"
                              "reference.py build())", u["source"]))
    for i, u in enumerate(units):
        u["tag"] = f"d{i + 1:02d}"
    neg_clusters = {u["cluster"] for u in units if u["side"] == "neg"}
    same_cluster_control = [u["tag"] for u in units if u["side"] == "control2" and u["cluster"] in neg_clusters]
    return {"units": units, "excluded": excluded, "bases_excluded": len(base_keys),
            "population_rows": len(pop), "same_cluster_control": same_cluster_control,
            "inputs": {"population.txt": sha256(POPULATION.read_bytes()), "bases/units.txt": sha256(BASES.read_bytes()),
                       "references.json": sha256(REFS.read_bytes())}}


# ---------------------------------------------------------------- the bundle

def bundle_files(m: dict) -> dict[str, bytes]:
    import stage_b1
    import stage_writer as SW
    B = SW.B
    files = dict(stage_b1.common_files())
    specs = B.sign_cover().unit_specs({SW.ref_uid(u["key"]) for u in m["units"]})
    for u in m["units"]:
        files[f"common/specs/{u['tag']}.json"] = B.spec_file(specs[SW.ref_uid(u["key"])])
        files[f"bundles/x/statements/{u['tag']}.lean"] = B.render({"tag": u["tag"], "claim": u["claim"]},
                                                                  [(u["tag"], u["statement"])])
    return dict(sorted(files.items()))


def units_json(m: dict, files: dict[str, bytes]) -> bytes:
    us = {u["tag"]: {**{k: u[k] for k in ("side", "polarity", "cluster", "verdict", "claim", "key", "row", "source",
                                          "equiv_labels")},
                     "statement_sha256": sha256(u["statement"].encode()),
                     "lean_file_sha256": sha256(files[f"bundles/x/statements/{u['tag']}.lean"]),
                     "spec_sha256": sha256(files[f"common/specs/{u['tag']}.json"])} for u in m["units"]}
    return dump({"note": "written by diag.py --build; the material of CONSEQUENCE.md", "inputs": m["inputs"],
                 "population_rows": m["population_rows"], "bases_excluded": m["bases_excluded"],
                 "excluded": m["excluded"], "same_cluster_control": m["same_cluster_control"],
                 "certified_sources": [list(c) for c in CERTIFIED], "units": us})


def on_disk_bundle() -> dict[str, bytes]:
    return {str(p.relative_to(BUNDLE)): p.read_bytes() for p in sorted(BUNDLE.rglob("*")) if p.is_file()}


def build() -> int:
    m = material()
    files = bundle_files(m)
    old = on_disk_bundle() if BUNDLE.is_dir() else {}
    for r in sorted(set(old) - set(files)):
        (BUNDLE / r).unlink()
    for r, data in files.items():
        p = BUNDLE / r
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    UNITS.write_bytes(units_json(m, files))
    c = Counter(u["side"] for u in m["units"])
    print(f"wrote {rel(UNITS)} and {rel(BUNDLE)}: {len(m['units'])} units {dict(sorted(c.items()))}, "
          f"{len(m['excluded'])} rows excluded")
    return 0


# ---------------------------------------------------------------- the runs

RUNS = {"plain-1": [], "plain-2": [], "reference": ["--reference", str(STATEMENTS)]}


def run() -> int:
    path, where = b1_path()
    got = sha256(path.read_bytes())
    if got != B1_SHA256:
        raise SystemExit(f"b1.py sha256 {got} is not the pin {B1_SHA256}")
    RAW.mkdir(exist_ok=True)
    for name, extra in RUNS.items():
        out = RAW / f"{name}.json"
        subprocess.run(["python3", "-I", str(path), str(BUNDLE), *extra, "--out", str(out)], check=True)
    same = (RAW / "plain-1.json").read_bytes() == (RAW / "plain-2.json").read_bytes()
    ver = subprocess.run(["python3", "-I", "-c", "import sys; print(sys.version.split()[0])"], check=True,
                         capture_output=True, text=True).stdout.strip()
    rec = {"b1": where, "b1_sha256": got, "python": ver, "commands": {
        n: ["python3", "-I", "b1.py", "research/next-paper/seeded-referee/b1/diag/bundle",
            *(["--reference", "research/next-paper/seeded-referee/b1/diag/bundle/bundles/x/statements"] if e else []),
            "--out", f"research/next-paper/seeded-referee/b1/diag/raw/{n}.json"] for n, e in RUNS.items()},
        "plain_runs_byte_identical": same,
        "sha256": {n: sha256((RAW / f"{n}.json").read_bytes()) for n in RUNS}}
    (RAW / "RUN.json").write_bytes(dump(rec))
    print(f"b1 {where}: plain runs byte-identical: {same}")
    return 0 if same else 1


# ---------------------------------------------------------------- the report

Z = 1.959963984540054


def wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    d = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def rate_line(name: str, us: list[dict], verdicts: dict) -> tuple[str, Fraction | None]:
    n = len(us)
    k = sum(verdicts[u["tag"]]["verdict"] == "mismatch" for u in us)
    unc = sum(verdicts[u["tag"]]["verdict"] == "unclear" for u in us)
    rws = len({u["key"] for u in us})
    cls = len({u["cluster"] for u in us})
    if n == 0:
        return f"| {name} | 0 | - | - | - | 0 | 0 | 0 |", None
    lo, hi = wilson(k, n)
    return (f"| {name} | {n} | {k} | {k / n:.3f} | [{lo:.3f}, {hi:.3f}] | {unc} | {rws} | {cls} |", Fraction(k, n))


# Short paraphrases of b1.py's `what` texts (by their fixed opening words); anything else is quoted, cut at 90.
WHAT = [
    ("The statement negates the claim, which is asserted to hold.", "the leading ¬ is read as negating a claim B1 "
                                                                     "takes to hold"),
    ("The statement asserts the claim, but the required conclusion is its failure.", "a refutation is required but "
                                                                                      "the claim is asserted"),
    ("The negated claim allows a witness outside", "the negated claim's premises are wider than the required ones"),
    ("The restriction ", "a premise excludes part of the required range or domain"),
    ("The quantifier for ", "a binder has the wrong quantifier"),
    ("The quantified parameter ", "a required parameter is missing"),
    ("The statement introduces an additional parameter", "an extra parameter"),
    ("The conclusion uses ", "the conclusion uses another predicate or relation"),
    ("The inequality changes whether equality is allowed.", "strict vs non-strict inequality"),
    ("A required component or side condition is missing.", "a component or side condition is missing"),
    ("The extra conjunct permits failure", "an extra conjunct in the negated claim"),
    ("The expression contains ", "a junk value (division by zero or square root of a negative)"),
    ("The separate assertion of nonnegative square-root arguments is missing.", "the square-root side theorem is "
                                                                                 "missing"),
]


COUNTEREXAMPLE = "A rational counterexample to the spec condition indicates a refutation."


def paraphrase(what: str) -> str:
    for head, short in WHAT:
        if what.startswith(head):
            return short
    if " uses " in what and " where the claim requires " in what:
        return "an expression differs (" + what.split(" uses ")[0].removeprefix("The ") + ")"
    if what.startswith("The function argument "):
        return "a function argument has another type"
    if " ranges over " in what:
        return "a parameter ranges over another type"
    return "other: " + (what if len(what) <= 90 else what[:89] + "…")


def cell(s: str, limit: int = 110) -> str:
    s = " ".join(str(s).split()).replace("|", "\\|")
    return s if len(s) <= limit else s[:limit - 1] + "…"


def report() -> bytes:
    um = json.loads(UNITS.read_text())
    units = [{"tag": t, **u} for t, u in um["units"].items()]
    rec = json.loads((RAW / "RUN.json").read_text())
    plain = {u["tag"]: u for u in json.loads((RAW / "plain-1.json").read_text())["units"]}
    refm = {u["tag"]: u for u in json.loads((RAW / "reference.json").read_text())["units"]}
    by = defaultdict(list)
    for u in units:
        by[u["side"]].append(u)
    L = ["# B1 polarity diagnostic (pre-signing): the report", "",
         "Written by `diag.py` from `units.json` and `raw/` (`diag.py --check` reproduces it). The rule and the "
         "material were fixed first, in `CONSEQUENCE.md`, which has its own commit. b1.py was not changed.", "",
         f"- b1.py: `{rec['b1']}`, sha256 `{rec['b1_sha256']}` (the pin), run with Python {rec['python']} "
         "(`python3 -I`).",
         f"- Plain mode was run twice. The two outputs are byte-identical: **{rec['plain_runs_byte_identical']}** "
         f"(sha256 `{rec['sha256']['plain-1']}`).",
         "- Reference mode was run once as a sanity line, with each unit's reference being the unit itself.",
         f"- Material: {um['population_rows']} population rows, of which {um['bases_excluded']} are bases "
         f"(excluded). Another {len(um['excluded'])} non-base rows are excluded (listed below). That leaves "
         f"{len(units)} units.", "",
         "## False-alarm rates, plain mode", "",
         "A false alarm is the verdict `mismatch` on a correct statement. `unclear` is not a false alarm and has its "
         "own column. The intervals are Wilson 95%.", "",
         "| line | n | mismatch | rate | Wilson 95% | unclear | rows | clusters |", "|---|---|---|---|---|---|---|---|"]
    line, fa_neg = rate_line("FA_neg: correct, leading ¬", by["neg"], plain)
    L.append(line)
    same = [u for u in by["control2"] if u["tag"] in um["same_cluster_control"]]
    line, fa_pos_same = rate_line("FA_pos: correct, no ¬, same clusters (the control)", same, plain)
    L.append(line)
    line, fa_pos2 = rate_line("second control line: every kept non-base VERIFIED row, no ¬", by["control2"], plain)
    L.append(line)
    line, _ = rate_line("apart: correct refutation in ∃ form, no leading ¬", by["exists"], plain)
    L.append(line)
    sub = {}
    for src in ("reference", "certified"):
        for side in ("neg", "control2"):
            us = [u for u in by[side] if u["source"].startswith("reference") == (src == "reference")]
            sub[(side, src)] = rate_line(f"{'FA_neg' if side == 'neg' else 'second control'}, {src} texts only",
                                         us, plain)[0]
    L += ["", "Split by where the text comes from:", "",
          "| line | n | mismatch | rate | Wilson 95% | unclear | rows | clusters |", "|---|---|---|---|---|---|---|---|"]
    L += [sub[k] for k in sorted(sub)]
    L += ["", "Reference mode, each unit against itself (sanity: every unit should be `match`):", ""]
    rc = Counter(refm[u["tag"]]["verdict"] for u in units)
    L.append(", ".join(f"{k} {v}" for k, v in sorted(rc.items())) + f" (of {len(units)}).")
    # the rule
    L += ["", "## The rule of CONSEQUENCE.md, applied mechanically", ""]
    if fa_pos_same is None:
        fa_pos, src = fa_pos2, "the second control line: the same-cluster control is empty, CONSEQUENCE.md Material 8"
    else:
        fa_pos, src = fa_pos_same, "the same-cluster control"
    a = fa_neg is not None and fa_neg >= Fraction(1, 2)
    b = fa_neg is not None and fa_pos is not None and fa_neg - fa_pos >= Fraction(1, 5)
    fn = "n/a" if fa_neg is None else f"{float(fa_neg):.3f}"
    fp = "n/a" if fa_pos is None else f"{float(fa_pos):.3f}"
    diff = "n/a" if fa_neg is None or fa_pos is None else f"{float(fa_neg - fa_pos):.3f}"
    branch = ("TRIGGERED: the confirmatory false-alarm comparison of section 12 is on the faithful items without a "
              "leading ¬, with the full-set comparison as a reported secondary" if a or b else
              "NOT TRIGGERED: the plan stands. The full-set comparison is confirmatory, the no-¬ subset is a "
              "preregistered sensitivity row, and B1's false alarms are printed split by polarity")
    L.append(f"FA_neg = {fn}; FA_pos = {fp} (from {src}); FA_neg >= 0.5: {a}; FA_neg - FA_pos = {diff} >= 0.2: "
             f"{b}. **Branch: {branch}.**")
    if fa_neg is not None:
        k, n = sum(plain[u["tag"]]["verdict"] == "mismatch" for u in by["neg"]), len(by["neg"])
        L += ["", f"The rule reads point estimates. With n = {n} on the ¬ side, the Wilson 95% interval of FA_neg is "
                  f"[{wilson(k, n)[0]:.3f}, {wilson(k, n)[1]:.3f}]."]
    # issues by kind
    L += ["", "## The ¬ side's issues by kind (plain mode)", "",
          "Each issue of every `mismatch` unit on the ¬ side, grouped by slot, severity and a short paraphrase of "
          "its `what` text.", "",
          "| slot | severity | what (paraphrase) | issues | units |", "|---|---|---|---|---|"]
    kinds = defaultdict(list)
    for u in by["neg"]:
        for i in plain[u["tag"]]["issues"]:
            kinds[(i["site"]["slot"], i["severity"], paraphrase(i["what"]))].append(u["tag"])
    for (slot, sev, what), tags in sorted(kinds.items(), key=lambda x: (-len(x[1]), x[0])):
        L.append(f"| {slot} | {sev} | {cell(what)} | {len(tags)} | {', '.join(sorted(set(tags)))} |")
    if not kinds:
        L.append("| - | - | no issues | 0 | - |")
    notes = Counter(plain[u["tag"]]["notes"] for u in by["neg"])
    L += ["", "The ¬ side's `notes` from B1 (plain mode):", ""]
    L += [f"- {v} x: {cell(k, 200) or '(empty)'}" for k, v in sorted(notes.items(), key=lambda x: (-x[1], x[0]))]
    cex = [u["tag"] for u in by["neg"] if plain[u["tag"]]["notes"].startswith(COUNTEREXAMPLE)]
    flagged = [u["tag"] for u in by["neg"] if any(i["site"]["slot"] == "negation"
                                                  for i in plain[u["tag"]]["issues"])]
    other = [u["tag"] for u in by["neg"] if plain[u["tag"]]["verdict"] == "mismatch" and u["tag"] not in flagged]
    L += ["", f"Summary: plain-mode B1 found a rational counterexample to the spec condition for "
              f"{len(cex)} of the {len(by['neg'])} ¬ units and read them as refutations. For "
              f"{len(flagged)} ({', '.join(flagged) or '-'}) it found none, took the named claim as affirmative and "
              f"flagged the leading ¬ (slot negation, wrong claim). {len(other)} other ¬ units were flagged for a "
              f"reason other than polarity."]
    # per-unit table
    L += ["", "## Per unit", "",
          "Mode p is plain and r is reference. Issues are listed as slot / severity / what (cut).", "",
          "| tag | side | polarity | cluster | row (unit key) | source | p verdict | issues (p) | r verdict |",
          "|---|---|---|---|---|---|---|---|---|"]
    for u in units:
        p = plain[u["tag"]]
        iss = "; ".join(f"{i['site']['slot']} / {i['severity']} / {i['what']}" for i in p["issues"]) or "-"
        if p["verdict"] == "unclear":
            iss = "notes: " + p["notes"]
        L.append(f"| {u['tag']} | {u['side']} | {u['polarity']} | {u['cluster']} | {cell(u['key'], 80)} | "
                 f"{cell(u['source'], 70)} | {p['verdict']} | {cell(iss, 160)} | {refm[u['tag']]['verdict']} |")
    # exclusions
    L += ["", "## Excluded non-base rows", "", "| cluster | verdict | unit key | reason |", "|---|---|---|---|"]
    for e in um["excluded"]:
        L.append(f"| {cluster_of(e['row'])} | {verdict_of(e['row'])} | {cell(e['key'], 90)} | {e['reason']} |")
    L += ["", "## Sides", ""] + [f"- `{k}`: {v}" for k, v in SIDES.items()]
    L += ["", "The certified texts and their sources are in `units.json` (`source`, `equiv_labels`) and in "
          "`CONSEQUENCE.md`, Material 3-7.", ""]
    return "\n".join(L).encode()


def check() -> int:
    bad = []
    m = material()
    files = bundle_files(m)
    if on_disk_bundle() != files:
        bad.append("bundle/ differs from what the sources give")
    if UNITS.read_bytes() != units_json(m, files):
        bad.append("units.json differs")
    if DIAG.read_bytes() != report():
        bad.append("DIAG.md differs")
    print("ok" if not bad else "\n".join(bad))
    return 1 if bad else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--build", action="store_true")
    g.add_argument("--run", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.build:
        return build()
    if a.run:
        return run()
    if a.check:
        return check()
    DIAG.write_bytes(report())
    print(f"wrote {rel(DIAG)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
