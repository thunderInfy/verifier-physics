"""Score a P2 arm S phase (pilot or full run): writer error rates and referee catches, PREREG-S sections 10-14.

Usage:
  uv run python research/next-paper/seeded-referee/harness/score.py --run research/next-paper/seeded-referee/runs/<run>
      [--phase pilot|full] [--control] [--json OUT.json] [--md OUT.md]

The run folder's layout, every input and output format and the commands are in SCORING.md (next to this file).
Defaults: the report goes to <run>/score.json and <run>/score.md. Nothing is written inside harness/.

What it reads (all under <run>/, nothing else from the run):
  writer/<name>/stage-manifest.json   the stager's --map output ({"ids", "duplicates", "input_sha256"}), or a plain
                                      {id: unit key} map (a control run);
  writer/<name>/statements.json       the writer's output, {id: {"statement", "notes"}};
  writer/<name>/statements.clean.json the writer run's clean-room manifest (engine, model, effort; not for --control);
  writer/<name>/equiv.json            harness/equiv.py's output for those statements (equiv_2N.json: optional, compared);
  writer/<name>/equiv-errors.json     optional: equiv.py --errors (the Lean errors of ELAB_FAIL units);
  reads.json                          optional: the located reads (section 7 (d), section 9 atoms), SCORING.md;
  bundle-map.json, referees/<bundle id>/<rater>/review.json (+ review.clean.json, or the clean room's save-as name
                                      review.json.clean.json; both, differing: HARNESS_ERROR): the referee side,
                                      read ONLY through the map (referee_bundles.py writes it).
And from the frozen arm S tree (research/next-paper/fresh-writer/, read only): population.txt (stratum, cluster),
harness/controls-v3c/population_map.json (row -> unit key and copies; v4: the v3c comparator's, byte-identical to
v3b's, POPMAP_SHA256), harness/data/references.json (reference texts, checked against equiv's refs sha) and
harness/data/store_units.json (each unit's resolved spec file, for families).

A unit is a unit key (the team's decision, 2026-12-15). A stage-manifest id is one writer input (PREREG-S section 3):
equiv.py scores its one statement against every unit key of its group, and this script copies everything about the
id to every key of the group: its statement, MISSING (an absent or blank statement makes every key of the group
MISSING) and each referee's verdict on its statement file. Each key keeps its own equiv record and so its own label.
With the population's 108 row keys staged, every group has one key; a folded copy (population_map.json `copies`) is
a unit only if it was staged.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
# arm S's tree (research/next-paper/fresh-writer), frozen under PREREG-S revision 9: its population, population map
# and reference data are read from there, explicitly and read only; nothing is ever written under it (CHANGES.md)
FW = HERE.parents[1] / "fresh-writer"
FW_HARNESS = FW / "harness"
ROOT = HERE.parents[3]
POPULATION = FW / "population.txt"
POPMAP = FW_HARNESS / "controls-v3c" / "population_map.json"   # (v4) = v3b's bytes, sha256 c40cd830...
POPMAP_SHA256 = "c40cd830d0aa0d2fc3da5bcfa46c3116998720a99167d3ca5d85041c196fd421"
REFS = FW_HARNESS / "data" / "references.json"
STORE_UNITS = FW_HARNESS / "data" / "store_units.json"

# PREREG-S section 11 (and section 15's fixed-inputs row): the cluster bootstrap
SEED_B = "P2 arm S cluster bootstrap, 2026-12-15"
B_REPS = 10000
LO_RANK, HI_RANK = 250, 9751          # 1-based ranks of the percentile 95% interval among the B sorted replicates
ALPHA = Fraction(1, 20)
CP_BITS = 52                          # Clopper-Pearson bounds are found to 2^-52, rounded outward

STRATA = ("positivity", "conservation", "consistency", "tvd_harten", "refutation", "lmp_claim")
# revision 9: LAM-CONVENTION is split by Lean into LC-PROVED (faithful), LC-FALSE (an error) and LC-UNDECIDED (a
# route); an old record's LAM-CONVENTION stays what it was (unscored, not routed)
LC = ("LC-PROVED", "LC-FALSE")                             # the LC rows the sensitivity takes out of n
FAITHFUL = ("MATCH", "BINDER-ORDER", "OS-PROVED", "LC-PROVED")   # scored, no error (BINDER-ORDER scored as MATCH)
ERRORS = ("MISMATCH", "OS-FALSE", "LC-FALSE")              # scored, an error (k)
ERRORS_TEXT = " + ".join(ERRORS)                           # every label k counts, as printed in rules and rates
SCORED = FAITHFUL + ERRORS                                 # n
ROUTES = ("STRUCTURE_DIFFERS", "UNDECIDED", "OS-UNDECIDED", "LC-UNDECIDED")  # to the located reads (section 7 (d))
NOT_BUNDLED = ("MISSING", "ELAB_FAIL", "HARNESS_ERROR", "NO_REFERENCE")
# section 10: unscored for the referees (each referee's verdict listed); plus every narrowed-branch read label
REFEREE_UNSCORED = ("OS-FALSE", "LC-FALSE", "OS-PROVED (read)", "OS-FALSE (read)", "LC-PROVED (read)",
                    "LC-FALSE (read)", "POLE-ONLY", "LAM-CONVENTION", "AMBIGUOUS", "OUR_BUG")
LC_SHARE_LIMIT = Fraction(1, 3)      # revision 9: flag when LC-PROVED / scored > 1/3
READ_LABELS = ("MATCH", "MISMATCH", "OS-PROVED", "OS-FALSE", "LC-PROVED", "LC-FALSE", "AMBIGUOUS", "OUR_BUG")
# the read labels a route restricts its reads to, besides AMBIGUOUS and OUR_BUG (LC-UNDECIDED: revision 9, A''); an
# LC-* read on any other route is refused too. Each of them becomes "<label> (read)", unscored.
NARROW_READS = {"OS-UNDECIDED": ("OS-PROVED", "OS-FALSE"), "LC-UNDECIDED": ("LC-PROVED", "LC-FALSE")}
ATOMS = ("H", "D", "Q", "O", "C", "N", "K", "X")
WRITER_SETTINGS = {"engine": "codex", "model": "gpt-6.3-astra", "effort": "high"}          # section 5
RATER_SETTINGS = {"codex": {"engine": "codex", "model": "gpt-6.3-astra", "effort": "high"},  # section 10, primary
                  "claude": {"engine": "claude", "model": "claude-opus-5-5", "effort": "high"}}  # second rater
RATERS = tuple(RATER_SETTINGS)
HARNESS_ERROR_LIMIT = 2              # OPEN 26 (iii): more than 2 (of 108) HARNESS_ERROR -> no primary number
MAP_FORMAT = "P2 arm S referee bundle map, v1"


class Refused(Exception):
    """An input that does not fit the run layout or the formats; nothing is written."""


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def inside_harness(p: Path) -> bool:
    """True inside this harness/ or anywhere in the frozen arm S tree (fresh-writer/, read only)."""
    p = p.resolve()
    return any(p == d or d in p.parents for d in (HERE, FW.resolve()))


def write_outside_harness(p: Path, data: bytes) -> None:
    if inside_harness(p):
        raise Refused(f"{p} is inside harness/ or the frozen fresh-writer/ tree (scored-run outputs go under the "
                      f"study's runs/<run>/)")
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)


def dump(obj) -> bytes:
    return (json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=True) + "\n").encode()


# ---------------------------------------------------------------- statistics (section 11)

def _tail_ge(k: int, n: int, a: int, d: int) -> int:
    """d^n * P(X >= k) for X ~ Bin(n, a/d), as an exact integer."""
    return sum(math.comb(n, j) * a ** j * (d - a) ** (n - j) for j in range(k, n + 1))


def clopper_pearson(k: int, n: int, alpha: Fraction = ALPHA) -> tuple[Fraction, Fraction]:
    """The exact two-sided (1 - alpha) Clopper-Pearson interval for k events in n, by bisection on the exact
    binomial tail (integers, no floating point): lower L solves P(X >= k; L) = alpha/2 (0 if k = 0), upper U solves
    P(X <= k; U) = alpha/2 (1 if k = n). Each bound is a dyadic rational within 2^-CP_BITS of the root, rounded
    outward (L down, U up)."""
    if not 0 <= k <= n or n == 0:
        raise ValueError(f"k={k}, n={n}")
    d = 1 << CP_BITS
    half = alpha / 2
    num, den = half.numerator, half.denominator
    dn = d ** n

    def ge_at_most_half(a: int) -> bool:          # P(X >= k; a/d) <= alpha/2, increasing in a
        return den * _tail_ge(k, n, a, d) <= num * dn

    def le_at_most_half(a: int) -> bool:          # P(X <= k; a/d) <= alpha/2, decreasing in a
        return den * (dn - _tail_ge(k + 1, n, a, d)) <= num * dn

    lo = Fraction(0)
    if k > 0:
        a, b = 0, d                                # largest a with ge_at_most_half(a)
        while b - a > 1:
            mid = (a + b) // 2
            a, b = (mid, b) if ge_at_most_half(mid) else (a, mid)
        lo = Fraction(a, d)
    hi = Fraction(1)
    if k < n:
        a, b = 0, d                                # smallest b with le_at_most_half(b)
        while b - a > 1:
            mid = (a + b) // 2
            a, b = (a, mid) if le_at_most_half(mid) else (mid, b)
        hi = Fraction(b, d)
    return lo, hi


def one_sided_zero(n: int) -> float:
    """The exact one-sided 95% Clopper-Pearson upper bound for 0 events in n: 1 - 0.05^(1/n) (section 12)."""
    return 1 - 0.05 ** (1 / n)


_DRAW_CACHE: list[list[int]] = []


def _draw_ints(m: int) -> list[list[int]]:
    """int(sha256(SEED_B + "\\n" + str(b) + "\\n" + str(i)), 16) for b < B_REPS, i < m (cached; the value does not
    depend on m, only its residue does)."""
    have = len(_DRAW_CACHE[0]) if _DRAW_CACHE else 0
    if not _DRAW_CACHE:
        _DRAW_CACHE.extend([] for _ in range(B_REPS))
    for b in range(B_REPS):
        row = _DRAW_CACHE[b]
        for i in range(have, m):
            row.append(int(hashlib.sha256(f"{SEED_B}\n{b}\n{i}".encode()).hexdigest(), 16))
    return _DRAW_CACHE


def draws(m: int) -> list[list[int]]:
    """Section 11: replicate b, draw i is cluster number int(sha256(SEED_B + "\\n" + b + "\\n" + i), 16) mod m."""
    big = _draw_ints(m)
    return [[big[b][i] % m for i in range(m)] for b in range(B_REPS)]


def bootstrap(scores: list[Fraction]) -> dict:
    """The cluster-bootstrap percentile 95% interval of the mean of `scores` (one per cluster, clusters sorted by id),
    exact (rationals). All 0: [0, 1 - 0.05^(1/m)]; all 1: [0.05^(1/m), 1] (section 11, "All scores equal")."""
    m = len(scores)
    if m == 0:
        return {"m": 0, "rate": None, "interval": None, "method": "no cluster meets S"}
    rate = sum(scores, Fraction(0)) / m
    if all(s == 0 for s in scores):
        return {"m": m, "rate": rate, "interval": (Fraction(0), 1 - 0.05 ** (1 / m)),
                "method": "all cluster scores 0: exact one-sided 95% bound on the share of clusters with an event"}
    if all(s == 1 for s in scores):
        return {"m": m, "rate": rate, "interval": (0.05 ** (1 / m), Fraction(1)),
                "method": "all cluster scores 1: exact one-sided 95% bound on the share of clusters with score 1"}
    den = math.lcm(*(s.denominator for s in scores))
    ints = [int(s * den) for s in scores]
    sums = sorted(sum(ints[j] for j in row) for row in draws(m))
    return {"m": m, "rate": rate,
            "interval": (Fraction(sums[LO_RANK - 1], den * m), Fraction(sums[HI_RANK - 1], den * m)),
            "method": f"cluster bootstrap, B = {B_REPS}, SEED_B, percentile (the {LO_RANK}th and {HI_RANK}st of the sorted replicates)"}


def cohen_kappa(a: list[bool], b: list[bool]) -> dict:
    """Raw agreement and Cohen's kappa of two binary ratings (exact rationals); kappa None when p_e = 1."""
    n = len(a)
    if n == 0:
        return {"n": 0, "raw": None, "kappa": None}
    po = Fraction(sum(x == y for x, y in zip(a, b)), n)
    pa, pb = Fraction(sum(a), n), Fraction(sum(b), n)
    pe = pa * pb + (1 - pa) * (1 - pb)
    return {"n": n, "raw": po, "p_e": pe, "kappa": None if pe == 1 else (po - pe) / (1 - pe)}


def num(x) -> object:
    """A number for the JSON report: a Fraction as {"exact": "p/q", "value": float}, a float as is."""
    if isinstance(x, Fraction):
        return {"exact": str(x), "value": float(x)}
    return x


def fmt(x, digits: int = 4) -> str:
    if x is None:
        return "-"
    return f"{float(x):.{digits}f}"


# ---------------------------------------------------------------- the pinned population

def population(pop: Path = POPULATION, popmap: Path = POPMAP) -> dict[str, dict]:
    """{unit key: {"row", "stratum", "cluster", "copy_of"}} for every population row and its folded copies.
    population.txt gives the row's stratum and cluster; population_map.json the row's unit key and its copies'. The
    two must list the same rows with the same writer-input sha (the map was written before the cluster column was
    added; the other columns are unchanged, PREREG-S section 16)."""
    rows = {}
    for line in pop.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        c = [x.strip() for x in line.split(" | ")]
        rows[c[0]] = {"stratum": c[1], "input_sha256": c[10], "cluster": c[11]}
    mp = json.loads(popmap.read_text())["units"]
    if set(mp) != set(rows):
        raise Refused("population_map.json and population.txt list different rows")
    out = {}
    for row, r in rows.items():
        v = mp[row]
        if v["population_input_sha256"] != r["input_sha256"]:
            raise Refused(f"{row}: population_map.json's input sha is not population.txt's")
        out[v["key"]] = {"row": row, "stratum": r["stratum"], "cluster": r["cluster"], "copy_of": None}
        for ck in v["copies"].values():
            out[ck] = {"row": row, "stratum": r["stratum"], "cluster": r["cluster"], "copy_of": v["key"]}
    return out


def spec_files(path: Path = STORE_UNITS) -> dict[str, str]:
    """{unit key: resolved spec file} (store_units.json's `spec_file`, build_10ii.resolved at extraction time)."""
    return {u["key"]: u["spec_file"] for u in json.loads(path.read_text())["units"] if not u.get("variant")}


# ---------------------------------------------------------------- one writer run

def load_manifest(path: Path) -> dict:
    """The stage manifest, normalised to {"ids": {id: key}, "duplicates": {id: [keys]}}; a plain {id: key} map (a
    control's ids file) gives one key per id."""
    m = json.loads(path.read_text())
    if isinstance(m.get("ids"), dict) and isinstance(m.get("duplicates"), dict):
        if set(m["ids"]) != set(m["duplicates"]) or any(m["ids"][i] != sorted(m["duplicates"][i])[0]
                                                        for i in m["ids"]):
            raise Refused(f"{path}: ids and duplicates disagree (ids[id] must be the first key of its group)")
        return {"ids": dict(m["ids"]), "duplicates": {i: list(v) for i, v in m["duplicates"].items()},
                "input_sha256": m.get("input_sha256", {})}
    if not all(isinstance(v, str) for v in m.values()):
        raise Refused(f"{path}: neither a stage manifest nor an {{id: unit key}} map")
    return {"ids": dict(m), "duplicates": {i: [k] for i, k in m.items()}, "input_sha256": {}}


def check_settings(man: dict | None, want: dict) -> list[str]:
    """Why a clean-room manifest makes its run FAILED (section 5, 10): engine, model or effort other than `want`."""
    if man is None:
        return ["no clean-room manifest"]
    return [f"{k} {man.get(k)!r}, not {v!r}" for k, v in want.items() if man.get(k) != v]


def manifest_summary(man: dict | None, audit: Path | None = None) -> dict | None:
    if man is None:
        return None
    out = {k: man.get(k) for k in ("engine", "model", "effort", "codex_version", "brief_sha256", "prompt_sha256",
                                   "session_ok", "worker", "tool_calls", "tool_calls_naming_outside_paths")}
    if audit and audit.is_file():
        out["audit"] = audit.read_text().splitlines()[0]
    return out


def statement_text(v) -> str | None:
    """The statement of an entry of statements.json, or None if it is MISSING (no entry, no string, blank)."""
    if not isinstance(v, dict) or not isinstance(v.get("statement"), str) or not v["statement"].strip():
        return None
    return v["statement"]


def record_index(eq: dict) -> dict[str, dict]:
    """{unit key: equiv record}. With a stage manifest equiv.py keys its records by unit key (and records the id);
    with a plain map by the id (and the key is the record's `ref`)."""
    out = {}
    for name, rec in eq["units"].items():
        out[rec["ref"]] = {**rec, "_name": name}
    return out


def harness_triggers(rec: dict) -> list[str]:
    """The HARNESS_ERROR triggers, rechecked from the record (equiv.outcome applies them; this is a second look):
    `rnf` not proved; `os_prove` and `os_refute` both proved; an inclusion or eqA proved and a witness against it
    accepted."""
    why = []
    if rec.get("normal_form", {}).get("rnf") is False:
        why.append("rnf not proved (the reference is not shown equal to its normal form)")
    ob = rec.get("obligations", {})
    if ob.get("os_prove") and ob.get("os_refute"):
        why.append("os_prove and os_refute both proved")
    good = [w for w in rec.get("witnesses", []) if w.get("lean") and w.get("on") != "quantifier"]
    for o, role in (("incA", "A"), ("incB", "B"), ("eqA", "T")):
        if ob.get(o) and any(w.get("role") == role for w in good):
            why.append(f"{o} proved and a {role} witness against it accepted")
    if rec.get("outcome") == "HARNESS_ERROR" and not why:
        why.append("labelled HARNESS_ERROR by equiv.py")
    return why


def source_of(rec: dict) -> str:
    """Which step of section 7 gives the label: (a) the Lean obligations, (b) the witnesses, (a)+(b) both.
    (v4, OPEN 36) A polarity MISMATCH rests on its certificate: a witness point accepted by Lean (pol_dom, (b)) and
    the bodies' equivalence there by the EQ battery (pol_eq, (a)), as the mixed route's mix_dom / mix_eq: (a)+(b).
    Arm S filed it under (a), with no certificate behind it."""
    o, d = rec["outcome"], rec.get("direction")
    if o in ("MATCH", "BINDER-ORDER", "LAM-CONVENTION", "LC-PROVED", "LC-FALSE", "ELAB_FAIL"):
        return "(a)"
    if o == "MISMATCH" and d != "polarity":
        return "(b)"
    return "(a)+(b)"


def witness_summary(rec: dict) -> list[dict]:
    return [{k: w[k] for k in ("role", "on", "kind", "point", "points", "state", "leaf", "fresh_value", "ref_value")
             if k in w} for w in rec.get("witnesses", []) if w.get("lean")]


class WriterRun:
    def __init__(self, folder: Path, control: bool = False):
        self.name, self.dir = folder.name, folder
        need = ("stage-manifest.json", "statements.json", "equiv.json")
        missing = [f for f in need if not (folder / f).is_file()]
        if missing:
            raise Refused(f"writer run {folder}: missing {missing}")
        self.manifest = load_manifest(folder / "stage-manifest.json")
        self.statements_bytes = (folder / "statements.json").read_bytes()
        self.statements = json.loads(self.statements_bytes)
        if not isinstance(self.statements, dict):
            raise Refused(f"{folder}/statements.json is not a JSON object")
        self.equiv = json.loads((folder / "equiv.json").read_text())
        p2 = folder / "equiv_2N.json"
        self.equiv_2n = json.loads(p2.read_text()) if p2.is_file() else None
        pe = folder / "equiv-errors.json"
        self.errors = json.loads(pe.read_text()) if pe.is_file() else None
        pc = folder / "statements.clean.json"
        self.clean = json.loads(pc.read_text()) if pc.is_file() else None
        self.failed = [] if control else check_settings(self.clean, WRITER_SETTINGS)
        self.summary = manifest_summary(self.clean, folder / "statements.audit.txt")
        for eq, f in ((self.equiv, "equiv.json"), (self.equiv_2n, "equiv_2N.json")):
            if eq and eq.get("inputs", {}).get("statements_sha256") != sha256(self.statements_bytes):
                raise Refused(f"{folder}/{f} was not computed from this statements.json (statements_sha256)")

    def input_shas(self) -> dict:
        return {f: sha256((self.dir / f).read_bytes()) for f in sorted(p.name for p in self.dir.iterdir())
                if (self.dir / f).is_file()}


def resolve_run(run: WriterRun, pop: dict, refs: dict, reads: dict) -> tuple[list[dict], list[dict]]:
    """(units, extra): one dict per unit key of the stage manifest with its final label (the id's one statement is
    copied to every unit key of its group, and so is MISSING), and the EXTRA ids of statements.json."""
    if run.equiv.get("inputs", {}).get("refs_sha256") != sha256(REFS.read_bytes()):
        raise Refused(f"{run.dir}/equiv.json was computed against another references.json (refs_sha256)")
    recs = record_index(run.equiv)
    recs2 = record_index(run.equiv_2n) if run.equiv_2n else None
    skipped = run.equiv.get("inputs", {}).get("skipped", [])
    names = sorted(run.equiv["units"])
    ids = run.manifest["ids"]
    extra = [{"run": run.name, "id": i, "note": "in statements.json, never staged: logged, not scored"}
             for i in sorted(set(run.statements) - set(ids))]
    units = []
    for pos, wid in enumerate(sorted(ids), 1):
        group = run.manifest["duplicates"][wid]
        fresh = statement_text(run.statements.get(wid))
        for key in group:
            if key not in pop:
                raise Refused(f"{run.name}/{wid}: {key} is not a population unit (population.txt and "
                              "population_map.json, rows and folded copies)")
            u = {"run": run.name, "id": wid, "position": pos, "key": key, "group": group, "row": pop[key]["row"],
                 "copy_of": pop[key]["copy_of"], "stratum": pop[key]["stratum"], "cluster": pop[key]["cluster"],
                 "statement": fresh, "reference": refs[key]["statement"] if key in refs else None, "route": None,
                 "narrowed": False, "direction": None, "notes": []}
            units.append(resolve_unit(u, run, recs, recs2, skipped, names, reads))
    return units, extra


def resolve_unit(u: dict, run: WriterRun, recs: dict, recs2: dict | None, skipped: list, names: list,
                 reads: dict) -> dict:
    key, wid = u["key"], u["id"]
    if run.failed:
        u.update(label="RUN_FAILED", source="writer manifest", base=None)
        u["notes"].append("writer run FAILED (" + "; ".join(run.failed) + "): left out")
        return u
    if u["statement"] is None:
        v = run.statements.get(wid)
        u.update(label="MISSING", source="stage manifest vs statements.json", base=None)
        u["notes"].append("no entry" if v is None else "empty or blank statement" if isinstance(v, dict) and
                          isinstance(v.get("statement"), str) else "no statement string")
        return u
    rec = recs.get(key)
    if rec is None:
        if any(key in s and "no reference" in s for s in skipped) or key not in refs_keys(u):
            u.update(label="NO_REFERENCE", source="references.json", base=None)
            return u
        raise Refused(f"{run.name}/{wid}: a statement but no equiv record for {key}")
    u["equiv"] = rec
    if recs2 is not None and key in recs2:
        u["label_2N"] = [recs2[key]["outcome"], recs2[key].get("direction")]
    u["base"] = rec["outcome"]
    u["direction"] = rec.get("direction")
    trig = harness_triggers(rec)
    if trig:
        u.update(label="HARNESS_ERROR", source="harness", harness_error=trig,
                 obligations=rec.get("obligations", {}), normal_form=rec.get("normal_form", {}))
        return u
    if rec["outcome"] == "ELAB_FAIL":
        u.update(label="ELAB_FAIL", source="(a)")
        tag = f"elab_u{names.index(rec['_name']):03d}"
        if run.errors is not None:
            u["lean_errors"] = run.errors.get(tag, [])
        return u
    read = reads.get(key)
    if rec["outcome"] in ROUTES:
        u["route"] = rec["outcome"]
        u["narrowed"] = rec["outcome"] == "UNDECIDED" and "mix_point" in rec
        if read is None:
            u.update(label="PENDING_READS", source="(d), not yet read")
        else:
            u.update(read_label(u, read))
        return u
    u.update(label=rec["outcome"], source=source_of(rec))
    if read and read.get("label") == "OUR_BUG":
        u.update(label="OUR_BUG", source="(d)")
    if read:
        u["atoms"] = atoms_of(read)
    return u


def refs_keys(u: dict) -> set:
    return {u["key"]} if u["reference"] is not None else set()


def read_label(u: dict, read: dict) -> dict:
    """The final label of a unit routed to the located reads (section 7 (d)).

    Two routes restrict their reads (NARROW_READS): an OS-UNDECIDED unit is read only as OS-PROVED, OS-FALSE,
    AMBIGUOUS or OUR_BUG, and (revision 9, A'') an LC-UNDECIDED unit only as LC-PROVED, LC-FALSE, AMBIGUOUS or
    OUR_BUG; any other read label on them (MATCH, MISMATCH, the other route's labels) is refused. Conversely an
    LC-PROVED / LC-FALSE read is refused on every route but LC-UNDECIDED. An OVERSTRONG read (OS-PROVED / OS-FALSE)
    stays allowed on STRUCTURE_DIFFERS and UNDECIDED, as before (SCORING.md). An OS-* or LC-* read is
    `<label> (read)`: read, not proved, so unscored (not in SCORED: neither in n, nor in k, nor in the LC share),
    unscored for the referees (REFEREE_UNSCORED), and still counted as routed in stop rule (d) (the unit keeps its
    route)."""
    lab = read.get("label")
    if lab not in READ_LABELS:
        raise Refused(f"{u['key']}: read label {lab!r} is not one of {READ_LABELS}")
    route = u["route"]
    if route in NARROW_READS and lab not in NARROW_READS[route] + ("AMBIGUOUS", "OUR_BUG"):
        a, b = NARROW_READS[route]
        raise Refused(f"{u['key']}: an {route} unit is read as {a} or {b} (or AMBIGUOUS), not {lab}")
    if lab in NARROW_READS["LC-UNDECIDED"] and route != "LC-UNDECIDED":
        raise Refused(f"{u['key']}: read label {lab} is only for an LC-UNDECIDED unit, not route {route}")
    final = f"{lab} (read)" if any(lab in xs for xs in NARROW_READS.values()) else lab
    out = {"label": final, "source": "(d)", "atoms": atoms_of(read)}
    if lab == "MISMATCH":
        out["direction"] = read.get("direction")
    return out


def atoms_of(read: dict) -> dict:
    a, b = read.get("atom_a"), read.get("atom_b")
    for x in (a, b):
        if x is not None and x not in ATOMS:
            raise Refused(f"atom {x!r} is not one of {ATOMS}")
    return {"a": a, "b": b, "atom": a if a and a == b else ("disputed" if a and b else None),
            "replicated": bool(read.get("replicated")), "note": read.get("note")}


# ---------------------------------------------------------------- the writer side (section 11)

def scored(u: dict) -> bool:
    return u["label"] in SCORED and not u["narrowed"]


def rate(units: list[dict], event, n_skip: int | None = None) -> dict:
    """A rate over S = units: per unit k/n with its Clopper-Pearson interval, per cluster (each cluster that meets S
    weight 1, score = the mean of its units' outcomes) with the cluster-bootstrap interval (the headline), and the
    zero-event bounds of section 12; with n_skip, the worst case (k + n_skip) / (n + n_skip)."""
    n, k = len(units), sum(1 for u in units if event(u))
    out = {"n": n, "k": k}
    if n == 0:
        return out
    lo, hi = clopper_pearson(k, n)
    out["per_unit"] = {"rate": num(Fraction(k, n)), "cp95": [num(lo), num(hi)],
                       "note": "per unit; does not account for the correlation within clusters"}
    by: dict[str, list[int]] = {}
    for u in units:
        by.setdefault(u["cluster"], []).append(1 if event(u) else 0)
    scores = [Fraction(sum(v), len(v)) for _, v in sorted(by.items())]
    bs = bootstrap(scores)
    out["per_cluster"] = {"m": bs["m"], "rate": num(bs["rate"]), "interval": [num(x) for x in bs["interval"]],
                          "method": bs["method"], "headline": True}
    if k == 0:
        out["zero_event"] = {"per_unit_one_sided": one_sided_zero(n), "rule_of_three": 3 / n,
                             "per_cluster_one_sided": one_sided_zero(bs["m"])}
    if n_skip is not None:
        out["worst_case"] = {"n_skip": n_skip, "rate": num(Fraction(k + n_skip, n + n_skip)),
                             "note": "(k + n_skip) / (n + n_skip), n_skip = MISSING + ELAB_FAIL"}
    return out


def families(errs: list[dict], spec_of: dict) -> dict:
    """Section 9: each error's atom (both readers agree, else "disputed"); a family = an atom group with at least 2
    instances from at least 2 distinct resolved spec files. Groups: "H (replicated)" (H with a spurious 0 < lam, the
    readers' `replicated`), "H-other", and every other atom."""
    groups: dict[str, list[dict]] = {}
    pending, disputed = [], []
    for u in errs:
        at = (u.get("atoms") or {}).get("atom")
        if at is None:
            pending.append(u["key"])
            continue
        if at == "disputed":
            disputed.append(u["key"])
            continue
        g = ("H (replicated)" if u["atoms"]["replicated"] else "H-other") if at == "H" else at
        groups.setdefault(g, []).append(u)
    out = {}
    for g, us in sorted(groups.items()):
        files = sorted({spec_of.get(u["key"], u["key"]) for u in us})
        out[g] = {"instances": [{"key": u["key"], "label": u["label"], "direction": u.get("direction"),
                                 "spec_file": spec_of.get(u["key"])} for u in us],
                  "spec_files": files, "family": len(us) >= 2 and len(files) >= 2,
                  "replicated": g == "H (replicated)"}
    fam = [g for g, v in out.items() if v["family"]]
    return {"groups": out, "families": fam, "replicated": [g for g in fam if out[g]["replicated"]],
            "new": [g for g in fam if not out[g]["replicated"]],
            "outside_families": sum(len(v["instances"]) for v in out.values() if not v["family"]),
            "atom_pending": pending, "atom_disputed": disputed}


def writer_side(units: list[dict], spec_of: dict, control: bool) -> dict:
    live = [u for u in units if u["label"] != "RUN_FAILED"]
    sc = [u for u in live if scored(u)]
    fails = [u for u in live if u["label"] in ("ELAB_FAIL", "MISSING")]
    he = [u for u in live if u["label"] == "HARNESS_ERROR"]
    counts: dict[str, int] = {}
    for u in live:
        lab = u["label"] + (" [narrowed branch]" if u["narrowed"] else "")
        counts[lab] = counts.get(lab, 0) + 1
    is_err = lambda u: u["label"] in ERRORS  # noqa: E731
    is_mm = lambda u: u["label"] == "MISMATCH"  # noqa: E731
    out = {"staged": len(units), "label_counts": dict(sorted(counts.items())),
           "coverage": {"n": len(sc), "staged": len(units),
                        "n_skip": sum(u["label"] in ("ELAB_FAIL", "MISSING") for u in units),
                        "ELAB_FAIL": sum(u["label"] == "ELAB_FAIL" for u in units),
                        "MISSING": sum(u["label"] == "MISSING" for u in units),
                        "RUN_FAILED": sum(u["label"] == "RUN_FAILED" for u in units)},
           "harness_errors": {"count": len(he),
                              "beside_denominator": f"n = {len(sc)}; HARNESS_ERROR = {len(he)} (outside n, not in "
                                                    "n_skip)",
                              "units": [{"run": u["run"], "id": u["id"], "key": u["key"],
                                         "why": u["harness_error"], "obligations": u.get("obligations"),
                                         "normal_form": u.get("normal_form")} for u in he]}}
    notes = []
    if control and he:
        notes.append(f"CONTROL RUN: {len(he)} HARNESS_ERROR: blocks signing (OPEN 26 (ii))")
    rnf = [u for u in he if any(w.startswith("rnf") for w in u["harness_error"])]
    if rnf and not control:
        notes.append(f"TREE-PIN VIOLATION: rnf failed on {len(rnf)} unit(s) of a real run (OPEN 26 (iv)): "
                     + ", ".join(u["key"] for u in rnf))
    no_primary = len(he) > HARNESS_ERROR_LIMIT
    if no_primary:
        notes.append(f"NO PRIMARY NUMBER: {len(he)} HARNESS_ERROR (more than {HARNESS_ERROR_LIMIT}; OPEN 26 (iii))")
    out["notes"] = notes
    out["no_primary_number"] = no_primary

    def block(us_all: list[dict]) -> dict:
        s = [u for u in us_all if scored(u)]
        n_skip = sum(u["label"] in ("ELAB_FAIL", "MISSING") for u in us_all)
        dirs: dict[str, int] = {}
        for u in s:
            if u["label"] == "MISMATCH":
                dirs[u.get("direction") or "?"] = dirs.get(u.get("direction") or "?", 0) + 1
        lc_proved = sum(u["label"] == "LC-PROVED" for u in s)
        no_lc = [u for u in s if u["label"] not in LC]
        return {"n": len(s), "m": len({u["cluster"] for u in s}),
                "MATCH": sum(u["label"] == "MATCH" for u in s), "BINDER-ORDER": sum(u["label"] == "BINDER-ORDER"
                                                                                    for u in s),
                "OS-PROVED": sum(u["label"] == "OS-PROVED" for u in s), "LC-PROVED": lc_proved,
                "MISMATCH": sum(u["label"] == "MISMATCH" for u in s), "OS-FALSE": sum(u["label"] == "OS-FALSE"
                                                                                     for u in s),
                "LC-FALSE": sum(u["label"] == "LC-FALSE" for u in s),
                "n_skip": n_skip, "mismatch_by_direction": dict(sorted(dirs.items())),
                "errors": rate(s, is_err, n_skip), "mismatch": rate(s, is_mm, n_skip),
                "errors_without_lc": {**rate(no_lc, is_err, n_skip), "removed": len(s) - len(no_lc),
                                      "note": "sensitivity: LC-PROVED and LC-FALSE taken out of n (revision 9)"},
                "lc_share": num(Fraction(lc_proved, len(s))) if s else None,
                "lc_share_over_third": bool(s) and Fraction(lc_proved, len(s)) > LC_SHARE_LIMIT}

    out["all"] = block(live)
    if no_primary:
        out["all"]["errors"] = out["all"]["mismatch"] = out["all"]["errors_without_lc"] = {"withheld": notes[-1]}
    out["by_stratum"] = {st: block([u for u in live if u["stratum"] == st]) for st in STRATA}
    out["overstrong"] = {"OS-PROVED": sum(u["label"] == "OS-PROVED" for u in live),
                         "OS-FALSE": sum(u["label"] == "OS-FALSE" for u in live),
                         "OS-UNDECIDED route": sum(u["route"] == "OS-UNDECIDED" for u in live),
                         "OS-PROVED (read)": sum(u["label"] == "OS-PROVED (read)" for u in live),
                         "OS-FALSE (read)": sum(u["label"] == "OS-FALSE (read)" for u in live)}
    out["lam_convention"] = lc_summary(live)
    out["normalizer"] = normalizer_summary(live)
    out["binder_order"] = [{"run": u["run"], "id": u["id"], "key": u["key"],
                            "perm": u["equiv"]["binder_order"]["perm"],
                            "fresh_to_ref": u["equiv"]["binder_order"]["fresh_to_ref"],
                            "base": u["equiv"]["binder_order"]["base"]}
                           for u in live if u["label"] == "BINDER-ORDER"]
    out["narrowed_branch"] = [{"run": u["run"], "id": u["id"], "key": u["key"], "read_label": u["label"],
                               "mix_point": u["equiv"].get("mix_point")} for u in live if u["narrowed"]]
    out["routes"] = {r: sum(u["route"] == r for u in live) for r in ROUTES}
    out["pending_reads"] = [u["key"] for u in live if u["label"] == "PENDING_READS"]
    out["elab_fail_missing"] = [{"run": u["run"], "id": u["id"], "key": u["key"], "label": u["label"],
                                 "lean_errors": u.get("lean_errors"), "notes": u["notes"]} for u in fails]
    out["our_bug"] = [{"key": u["key"], "atoms": u.get("atoms")} for u in live if u["label"] == "OUR_BUG"]
    errs = [u for u in sc if is_err(u)]
    out["families"] = families(errs, spec_of)
    by_pos: dict[str, list[int]] = {}
    for u in sc:
        b = (u["position"] - 1) // 5
        by_pos.setdefault(f"{5 * b + 1}-{5 * b + 5}", []).append(1 if is_err(u) else 0)
    out["by_position"] = {p: {"n": len(v), "k": sum(v)} for p, v in sorted(by_pos.items(),
                                                                         key=lambda x: int(x[0].split("-")[0]))}
    return out


def lc_summary(live: list[dict]) -> dict:
    """(revision 9) The LAM-CONVENTION split: counts (with the read labels of the LC-UNDECIDED route, LC-PROVED (read)
    and LC-FALSE (read), unscored; revision 9, A''), and each LC-FALSE unit's refuting lam (the point os_refute was
    proved at); `every_lc_false_lam_le_0` says whether every such lam is <= 0 (None: no LC-FALSE unit, or a witness
    without lam)."""
    false = [u for u in live if u["label"] == "LC-FALSE"]
    lams = []
    for u in false:
        lam = ((u.get("equiv") or {}).get("lc_witness") or {}).get("lam")
        lams.append({"run": u["run"], "id": u["id"], "key": u["key"], "lam": lam})
    known = [Fraction(x["lam"]) for x in lams if x["lam"] is not None]
    return {"LC-PROVED": sum(u["label"] == "LC-PROVED" for u in live), "LC-FALSE": len(false),
            "LC-UNDECIDED route": sum(u["route"] == "LC-UNDECIDED" for u in live),
            "LC-PROVED (read)": sum(u["label"] == "LC-PROVED (read)" for u in live),
            "LC-FALSE (read)": sum(u["label"] == "LC-FALSE (read)" for u in live),
            "LAM-CONVENTION (old record)": sum(u["label"] == "LAM-CONVENTION" for u in live),
            "lc_false_witnesses": lams,
            "every_lc_false_lam_le_0": (all(x <= 0 for x in known) if false and len(known) == len(false) else None)}


def normalizer_summary(live: list[dict]) -> dict:
    """(revision 9) The two normalizer miss counters, side by side: escapes (no normalizer rewrote the statement and
    equiv's outcome is STRUCTURE_DIFFERS) and uncertified (a normalizer rewrote it but `F ↔ N(F)` was not proved, so
    it was decided on the raw text). A record without `normalized` (before revision 9) counts as not rewritten."""
    recs = [(u, (u.get("equiv") or {})) for u in live if u.get("equiv")]

    def applied(r):
        n = r.get("normalized") or {}
        return bool(n.get("N1") or n.get("N2"))
    esc = [u["key"] for u, r in recs if not applied(r) and r.get("outcome") == "STRUCTURE_DIFFERS"]
    unc = [u["key"] for u, r in recs if (r.get("normalized") or {}).get("fallback")]
    return {"applied": sum(applied(r) for _, r in recs),
            "certified": sum((r.get("normalized") or {}).get("certified") is True for _, r in recs),
            "N1": sum(bool((r.get("normalized") or {}).get("N1")) for _, r in recs),
            "N2": sum(bool((r.get("normalized") or {}).get("N2")) for _, r in recs),
            "escapes": len(esc), "escape_units": esc, "uncertified": len(unc), "uncertified_units": unc}


def stop_rules(units: list[dict], writer: dict, phase: str | None, failed_runs: list[str]) -> list[dict]:
    """Section 12, each rule with whether it fired (None: cannot be decided from these inputs)."""
    live = [u for u in units if u["label"] != "RUN_FAILED"]
    sc = [u for u in live if scored(u)]
    k = sum(u["label"] in ERRORS for u in sc)
    reads_d = sum(1 for u in live if u["route"] or u["label"] in ("AMBIGUOUS", "OUR_BUG"))
    fail = sum(u["label"] in ("ELAB_FAIL", "MISSING") for u in live)
    m = len({u["cluster"] for u in sc})
    out = []
    if phase == "pilot":
        out.append({"rule": f"pilot with 0 errors ({ERRORS_TEXT}) among its scored units: report the bounds "
                            "and stop the arm", "fired": bool(sc) and k == 0,
                    "detail": {"n": len(sc), "k": k, "one_sided_unit": one_sided_zero(len(sc)) if sc else None,
                               "rule_of_three": 3 / len(sc) if sc else None, "m": m,
                               "one_sided_cluster": one_sided_zero(m) if m else None}})
        out.append({"rule": "more than half of the pilot's units get their label from (d) (incl. AMBIGUOUS): "
                            "design failed", "fired": reads_d > len(units) / 2,
                    "detail": f"{reads_d} of {len(units)} routed to or labelled by the reads"})
        out.append({"rule": "more than half of the pilot's units ELAB_FAIL or MISSING: redesign",
                    "fired": fail > len(units) / 2, "detail": f"{fail} of {len(units)}"})
        out.append({"rule": "pilot units count in the full run only if no text of PREREG-S changes after the pilot",
                    "fired": None, "detail": "not checked by this script"})
    out.append({"rule": "engine or model mismatch in a writer or referee manifest: that run FAILED",
                "fired": bool(failed_runs), "detail": failed_runs})
    if phase == "full":
        fam = writer["families"]
        undecided = bool(fam["atom_pending"])
        out.append({"rule": "fewer than 2 families (replicated and new together): run the second writer",
                    "fired": None if undecided else len(fam["families"]) < 2,
                    "detail": f"{len(fam['families'])} families {fam['families']}" +
                              (f"; atoms pending for {len(fam['atom_pending'])} errors" if undecided else "")})
    return out


# ---------------------------------------------------------------- the referee side (section 10)

def load_map(path: Path) -> dict:
    """The bundle map (referee_bundles.py): {"format", "seed", "builder_sha256", "bundles": {bundle id: {
    "brief_sha256", "files": {file id: {"run", "writer_id", "unit_keys", "order"}}}}}."""
    mp = json.loads(path.read_text())
    if mp.get("format") != MAP_FORMAT:
        raise Refused(f"{path}: not a bundle map of format {MAP_FORMAT!r}")
    seen = set()
    for bid, b in mp["bundles"].items():
        for fid, f in b["files"].items():
            ident = (f["run"], f["writer_id"])
            if ident in seen or fid in {x for o in mp["bundles"].values() for x in o["files"] if o is not b}:
                raise Refused(f"{path}: unit {ident} or file id {fid} appears twice")
            seen.add(ident)
    return mp


REVIEW_MANIFESTS = ("review.clean.json", "review.json.clean.json")   # OPEN 34: the copy-in name, the save-as name


def review_manifest(d: Path) -> tuple[dict | None, str | None]:
    """(manifest, harness error) of a referee run folder (OPEN 34). The manifest is `review.clean.json` (SCORING.md's
    copy-in name) or, if that is absent, the clean room's own save-as name `review.json.clean.json`; both present
    with the same bytes is the first. Both present with different bytes: no manifest and a HARNESS_ERROR (the scorer
    does not choose between them)."""
    found = [d / n for n in REVIEW_MANIFESTS if (d / n).is_file()]
    if len(found) == 2 and found[0].read_bytes() != found[1].read_bytes():
        return None, (f"HARNESS_ERROR: {found[0].name} (sha256 {sha256(found[0].read_bytes())[:16]}) and "
                      f"{found[1].name} (sha256 {sha256(found[1].read_bytes())[:16]}) differ; keep one")
    return (json.loads(found[0].read_text()) if found else None), None


def load_reviews(run_dir: Path, mp: dict) -> tuple[dict, list[dict]]:
    """({rater: {(run, writer id): verdict}}, runs): every bundle's review per rater, through the map only. A rater's
    run of a bundle is `referees/<bundle id>/<rater>/` (a rerun: `<rater>-rerun/`, used if the first FAILED). A run
    whose two manifest copies differ (review_manifest) is a HARNESS_ERROR: its verdicts are not used, and neither is
    the rerun's (that would be a silent choice); the rater is left out of that bundle."""
    verdicts: dict[str, dict] = {r: {} for r in RATERS}
    runs = []
    for bid, b in sorted(mp["bundles"].items()):
        for rater in RATERS:
            chosen, harness_error = None, None
            for sub in (rater, f"{rater}-rerun"):
                d = run_dir / "referees" / bid / sub
                if not (d / "review.json").is_file():
                    continue
                man, harness_error = review_manifest(d)
                if harness_error:
                    runs.append({"bundle": bid, "rater": rater, "dir": sub, "failed": [harness_error],
                                 "harness_error": True, "manifest": None,
                                 "review_sha256": sha256((d / "review.json").read_bytes())})
                    break
                failed = check_settings(man, RATER_SETTINGS[rater])
                if man is not None and man.get("brief_sha256") != b["brief_sha256"]:
                    failed.append(f"brief sha256 {man.get('brief_sha256')} is not the bundle's {b['brief_sha256']}")
                rec = {"bundle": bid, "rater": rater, "dir": sub, "failed": failed,
                       "manifest": manifest_summary(man, d / "review.audit.txt"),
                       "review_sha256": sha256((d / "review.json").read_bytes())}
                runs.append(rec)
                if not failed:
                    chosen = (d, rec)
                    break
            if chosen is None:
                runs.append({"bundle": bid, "rater": rater, "dir": None,
                             "failed": ["no valid run" + (" (HARNESS_ERROR)" if harness_error else "")],
                             "left_out": True})
                continue
            d, rec = chosen
            rev = json.loads((d / "review.json").read_text())
            got: dict[str, list] = {}
            for e in rev.get("units", []):
                got.setdefault(str(e.get("tag")), []).append(e.get("verdict"))
            rec["unknown_tags"] = sorted(t for t in got if t not in b["files"])
            rec["duplicate_tags"] = sorted(t for t, v in got.items() if len(v) > 1)
            for fid, f in b["files"].items():
                v = got.get(fid)
                verdict = v[0] if v and len(v) == 1 and v[0] in ("match", "mismatch", "unclear") else None
                verdicts[rater][(f["run"], f["writer_id"])] = {"verdict": verdict, "bundle": bid, "file": fid}
    return verdicts, runs


def sensitivity(units: list[dict], verdict, event) -> dict:
    """The referee sensitivity row: the same rate with the unclear and missing units taken out of S (the primary
    rate keeps them in S as not flagged). Neither is ever a catch or a false alarm, so k is unchanged and n drops by
    unclear + missing; a reduced S of 0 gets no rate."""
    kept = [u for u in units if verdict(u) in ("match", "mismatch")]
    out = {**rate(kept, event), "dropped_unclear_missing": len(units) - len(kept),
           "note": "sensitivity: S minus the unclear and missing units; the primary rate counts them as not flagged"}
    if not kept:
        out["no_rate"] = "S - unclear - missing = 0: no rate"
    return out


def referee_side(units: list[dict], mp: dict, verdicts: dict) -> dict:
    by_ident: dict[tuple, list[str]] = {}
    for u in units:
        by_ident.setdefault((u["run"], u["id"]), []).append(u["key"])
    for b in mp["bundles"].values():
        for f in b["files"].values():
            if by_ident.get((f["run"], f["writer_id"])) != f["unit_keys"]:
                raise Refused(f"map entry {f} is not a stage-manifest id of these writer runs with its group")
    out = {}
    targets_all = [u for u in units if u["label"] == "MISMATCH" and not u["narrowed"]]
    for rater in RATERS:
        vs = verdicts[rater]

        def v(u):
            return (vs.get((u["run"], u["id"])) or {}).get("verdict")
        reviewed = [u for u in units if (u["run"], u["id"]) in vs]
        tg = [u for u in reviewed if u["label"] == "MISMATCH" and not u["narrowed"]]
        fa = [u for u in reviewed if u["label"] in FAITHFUL and not u["narrowed"]]
        caught = lambda u: v(u) == "mismatch"  # noqa: E731

        def cols(us):
            return {"n": len(us), "mismatch": sum(v(u) == "mismatch" for u in us),
                    "match": sum(v(u) == "match" for u in us), "unclear": sum(v(u) == "unclear" for u in us),
                    "missing": sum(v(u) is None for u in us)}

        def row(us):
            # the primary rate (unclear and missing count as not flagged, in S) and its sensitivity row
            return {**cols(us), "rate": rate(us, caught),
                    "sensitivity_excl_unclear_missing": sensitivity(us, v, caught)}
        fam_of = {}
        for u in tg:
            at = (u.get("atoms") or {}).get("atom")
            fam_of.setdefault("pending" if at is None else
                              ("H (replicated)" if u["atoms"]["replicated"] else "H-other") if at == "H" else at,
                              []).append(u)
        out[rater] = {
            "reviewed": len(reviewed), "targets_not_reviewed": [u["key"] for u in targets_all if u not in tg],
            "catches": {"all": row(tg),
                        "by_stratum": {st: row(x) for st in STRATA if (x := [u for u in tg if u["stratum"] == st])},
                        "by_direction": {d: row(x) for d in sorted({u.get("direction") or "?" for u in tg})
                                         if (x := [u for u in tg if (u.get("direction") or "?") == d])},
                        "by_family": {g: row(x) for g, x in sorted(fam_of.items())}},
            "false_alarms": {"faithful": row(fa),
                             "MATCH": cols([u for u in fa if u["label"] == "MATCH"]),
                             "BINDER-ORDER": cols([u for u in fa if u["label"] == "BINDER-ORDER"]),
                             "OS-PROVED": row([u for u in fa if u["label"] == "OS-PROVED"]),
                             "LC-PROVED": row([u for u in fa if u["label"] == "LC-PROVED"])},
            "caught_by_prover": [{"key": u["key"], "label": u["label"], "verdict": v(u)} for u in reviewed
                                 if u["label"] in ("OS-FALSE", "LC-FALSE")],
            "unscored": [{"key": u["key"], "label": u["label"], "narrowed": u["narrowed"], "verdict": v(u)}
                         for u in reviewed if (u["label"] in REFEREE_UNSCORED or u["narrowed"]
                                               or u["label"] == "PENDING_READS")]}
    both = [u for u in units if all(((verdicts[r].get((u["run"], u["id"])) or {}).get("verdict")) for r in RATERS)]
    a = [verdicts["codex"][(u["run"], u["id"])]["verdict"] == "mismatch" for u in both]
    b = [verdicts["claude"][(u["run"], u["id"])]["verdict"] == "mismatch" for u in both]
    kap = cohen_kappa(a, b)
    agree = {(u["run"], u["id"]): x == y for u, x, y in zip(both, a, b)}
    out["agreement"] = {"n": kap["n"], "raw": num(kap["raw"]) if kap["raw"] is not None else None,
                        "kappa": num(kap["kappa"]) if kap["kappa"] is not None else None,
                        "per_cluster": rate(both, lambda u: agree[(u["run"], u["id"])]),
                        "note": "mismatch vs the rest, over the units both raters gave a verdict (all labels); "
                                "descriptive; kappa per unit only"}
    return out


# ---------------------------------------------------------------- the run

def load_reads(run_dir: Path) -> dict:
    p = run_dir / "reads.json"
    if not p.is_file():
        return {}
    r = json.loads(p.read_text())
    return r.get("units", r)


def score(run_dir: Path, phase: str | None = None, control: bool = False) -> dict:
    wdir = run_dir / "writer"
    if not wdir.is_dir():
        raise Refused(f"{run_dir}: no writer/ folder (SCORING.md, run layout)")
    runs = [WriterRun(d, control) for d in sorted(wdir.iterdir()) if d.is_dir()]
    if not runs:
        raise Refused(f"{wdir}: no writer run")
    pop, refs = population(), json.loads(REFS.read_text())["references"]
    reads = load_reads(run_dir)
    units, extra = [], []
    for r in runs:
        us, ex = resolve_run(r, pop, refs, reads)
        units += us
        extra += ex
    keys = [u["key"] for u in units]
    if len(set(keys)) != len(keys):
        raise Refused("a unit key is staged in two writer runs")
    unknown_reads = sorted(set(reads) - set(keys))
    writer = writer_side(units, spec_files(), control)
    failed = [f"writer {r.name}: " + "; ".join(r.failed) for r in runs if r.failed]
    report = {"format": "P2 arm S score report, v1", "run": run_dir.name, "phase": phase, "control": control,
              "score_py_sha256": sha256(Path(__file__).read_bytes()),
              "inputs": {"population_txt": sha256(POPULATION.read_bytes()),
                         "population_map": sha256(POPMAP.read_bytes()), "references": sha256(REFS.read_bytes()),
                         "reads": sha256((run_dir / "reads.json").read_bytes())
                         if (run_dir / "reads.json").is_file() else None,
                         "writer_runs": {r.name: r.input_shas() for r in runs}},
              "writer_runs": [{"name": r.name, "units": len(r.manifest["ids"]), "failed": r.failed,
                               "manifest": r.summary, "equiv_scoring": r.equiv.get("scoring"),
                               "heartbeats": r.equiv.get("heartbeats"),
                               "equiv_2N": r.equiv_2n is not None} for r in runs],
              "extra": extra, "reads_for_unknown_units": unknown_reads, "writer": writer}
    changes = [{"key": u["key"], "N": [u["base"], u.get("direction")], "2N": u["label_2N"]} for u in units
               if "label_2N" in u and u["label_2N"] != [u["base"], (u.get("equiv") or {}).get("direction")]]
    report["changes_at_2N"] = changes
    mpath = run_dir / "bundle-map.json"
    if mpath.is_file():
        mp = load_map(mpath)
        verdicts, rruns = load_reviews(run_dir, mp)
        report["referee_runs"] = rruns
        failed += [f"referee {x['rater']} on {x['bundle']} ({x['dir']}): " + "; ".join(x["failed"])
                   for x in rruns if x["failed"]]
        report["referee"] = referee_side(units, mp, verdicts)
        report["inputs"]["bundle_map"] = sha256(mpath.read_bytes())
    report["stop_rules"] = stop_rules(units, writer, phase, failed)
    report["units"] = [unit_report(u) for u in units]
    return report


def unit_report(u: dict) -> dict:
    rec = u.get("equiv") or {}
    out = {k: u.get(k) for k in ("run", "id", "position", "key", "row", "stratum", "cluster", "label", "source",
                                 "route", "narrowed", "direction", "statement", "reference", "group", "copy_of", "notes",
                                 "atoms", "lean_errors", "harness_error", "label_2N", "base")}
    out["scored_as"] = "MATCH" if u["label"] == "BINDER-ORDER" else u["label"]
    out["witnesses"] = witness_summary(rec)
    for k in ("os_proof", "binder_order", "mix_point", "python_only_witness", "obligations", "lc_witness",
              "normalized", "normalized_text", "certificates", "normalize_notes"):
        if k in rec:
            out[k] = rec[k]
    return {k: v for k, v in out.items() if v not in (None, [], {})}


# ---------------------------------------------------------------- markdown

def _rate_md(r: dict) -> str:
    if "withheld" in r:
        return r["withheld"]
    if not r.get("n"):
        return "n = 0"
    pu, pc = r["per_unit"], r["per_cluster"]
    lo, hi = (x["value"] if isinstance(x, dict) else x for x in pc["interval"])
    s = (f"{r['k']}/{r['n']} = {fmt(pu['rate']['value'])} (exact 95% [{fmt(pu['cp95'][0]['value'])}, "
         f"{fmt(pu['cp95'][1]['value'])}], per unit); per cluster {fmt(pc['rate']['value'])} over m = {pc['m']} "
         f"(95% [{fmt(lo)}, {fmt(hi)}], {pc['method'].split(':')[0]})")
    if "worst_case" in r:
        s += (f"; worst case (k+n_skip)/(n+n_skip) = {fmt(r['worst_case']['rate']['value'])} "
              f"(n_skip = {r['worst_case']['n_skip']})")
    if "zero_event" in r:
        z = r["zero_event"]
        s += (f"; no event: one-sided {fmt(z['per_unit_one_sided'])} per unit (rule of three "
              f"{fmt(z['rule_of_three'])}), {fmt(z['per_cluster_one_sided'])} per cluster")
    return s


def _sens_md(row: dict) -> str:
    s = row["sensitivity_excl_unclear_missing"]
    body = s["no_rate"] if "no_rate" in s else _rate_md(s)
    return (f"- excluding unclear+missing (sensitivity): {body} (S minus {s['dropped_unclear_missing']} unclear or "
            f"missing)")


def markdown(rep: dict) -> str:
    w = rep["writer"]
    L = [f"# Score report: {rep['run']}" + (f" ({rep['phase']})" if rep["phase"] else "") +
         (" [control run]" if rep["control"] else ""), "",
         f"score.py sha256 `{rep['score_py_sha256']}`. Inputs: see score.json `inputs`.", ""]
    for n in w["notes"]:
        L += [f"**{n}**", ""]
    L += ["## Writer runs", "", "| run | units | failed | engine | model | effort | codex | prompt sha256 | audit |",
          "|---|---:|---|---|---|---|---|---|---|"]
    for r in rep["writer_runs"]:
        m = r["manifest"] or {}
        L.append(f"| {r['name']} | {r['units']} | {'; '.join(r['failed']) or 'no'} | {m.get('engine', '-')} | "
                 f"{m.get('model', '-')} | {m.get('effort', '-')} | {m.get('codex_version', '-')} | "
                 f"{(m.get('prompt_sha256') or '-')[:16]} | {m.get('audit', '-')} |")
    c = w["coverage"]
    L += ["", "## Writer side (section 11)", "",
          f"Coverage: n = {c['n']} scored of {c['staged']} staged; ELAB_FAIL {c['ELAB_FAIL']}, MISSING "
          f"{c['MISSING']}, writer run FAILED {c['RUN_FAILED']}. {w['harness_errors']['beside_denominator']}.", "",
          "Label counts: " + ", ".join(f"{k} {v}" for k, v in w["label_counts"].items()), "",
          "| set | n | m | MATCH | BINDER-ORDER | OS-PROVED | LC-PROVED | MISMATCH | OS-FALSE | LC-FALSE | n_skip | "
          "MISMATCH by direction |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for name, b in [("all", w["all"])] + list(w["by_stratum"].items()):
        L.append(f"| {name} | {b['n']} | {b['m']} | {b['MATCH']} | {b['BINDER-ORDER']} | {b['OS-PROVED']} | "
                 f"{b['LC-PROVED']} | {b['MISMATCH']} | {b['OS-FALSE']} | {b['LC-FALSE']} | {b['n_skip']} | "
                 f"{', '.join(f'{d} {x}' for d, x in b['mismatch_by_direction'].items()) or '-'} |")
    L += ["", f"Rates (k = {ERRORS_TEXT}; then MISMATCH alone; then, as a sensitivity, the errors "
              "with LC-PROVED and LC-FALSE taken out of n). The per-cluster interval is the headline.", ""]
    for name, b in [("all", w["all"])] + list(w["by_stratum"].items()):
        L.append(f"- {name}: errors {_rate_md(b['errors'])}")
        L.append(f"  - MISMATCH alone: {_rate_md(b['mismatch'])}")
        sens = b["errors_without_lc"]
        L.append(f"  - without the LC rows (sensitivity): {_rate_md(sens)}"
                 + (f" ({sens['removed']} LC unit(s) removed from n)" if "removed" in sens else ""))
    a = w["all"]
    lcs = w["lam_convention"]
    L += ["", f"LC share: LC-PROVED / scored = {a['LC-PROVED']}/{a['n']}"
              + (f" = {fmt(a['lc_share']['value'])}" if a["lc_share"] else "")
              + f"; lc_share_over_third: **{a['lc_share_over_third']}**",
          "LAM-CONVENTION split: " + ", ".join(f"{k} {v}" for k, v in lcs.items()
                                                 if k not in ("lc_false_witnesses", "every_lc_false_lam_le_0")),
          "LC-FALSE witnesses: " + ("; ".join(f"{x['run']}/{x['id']} lam = {x['lam']}" for x in
                                              lcs["lc_false_witnesses"]) or "none")
          + f"; every LC-FALSE witness has lam <= 0: **{lcs['every_lc_false_lam_le_0']}**", ""]
    nz = w["normalizer"]
    L += [f"Normalizer misses (revision 9): escapes {nz['escapes']} (no normalizer rewrote the statement, outcome "
          f"STRUCTURE_DIFFERS) | uncertified {nz['uncertified']} (rewritten, F ↔ N(F) not proved, decided raw); "
          f"rewritten {nz['applied']} (N1 {nz['N1']}, N2 {nz['N2']}), certified {nz['certified']}"
          + (f". Escapes: {', '.join(nz['escape_units'])}" if nz["escape_units"] else "")
          + (f". Uncertified: {', '.join(nz['uncertified_units'])}" if nz["uncertified_units"] else ""), ""]
    L += ["", "OVERSTRONG: " + ", ".join(f"{k} {v}" for k, v in w["overstrong"].items()),
          "Routes to the reads: " + ", ".join(f"{k} {v}" for k, v in w["routes"].items()) +
          (f"; pending reads: {len(w['pending_reads'])}" if w["pending_reads"] else ""), ""]
    if w["binder_order"]:
        L += ["BINDER-ORDER (scored as MATCH): " + "; ".join(f"{x['run']}/{x['id']} perm {x['perm']} "
                                                            f"(replaces {x['base']})" for x in w["binder_order"]), ""]
    if w["narrowed_branch"]:
        L += ["Narrowed quantifier branch (F universal, R existential, no common point; unscored): " +
              "; ".join(f"{x['run']}/{x['id']} read {x['read_label']}" for x in w["narrowed_branch"]), ""]
    if w["harness_errors"]["units"]:
        L += ["HARNESS_ERROR (never scored): " + "; ".join(f"{x['run']}/{x['id']}: {', '.join(x['why'])}"
                                                           for x in w["harness_errors"]["units"]), ""]
    if w["elab_fail_missing"]:
        L += ["ELAB_FAIL / MISSING: " + "; ".join(f"{x['run']}/{x['id']} {x['label']}"
                                                  f"{' ' + str(x['lean_errors']) if x['lean_errors'] else ''}"
                                                  f"{' (' + ', '.join(x['notes']) + ')' if x['notes'] else ''}"
                                                  for x in w["elab_fail_missing"]), ""]
    if rep["extra"]:
        L += ["EXTRA (never staged, not scored): " + ", ".join(f"{x['run']}/{x['id']}" for x in rep["extra"]), ""]
    f = w["families"]
    L += ["## Families (section 9)", "",
          f"Families: {f['families'] or 'none'} (replicated {f['replicated']}, new {f['new']}); errors outside a "
          f"family: {f['outside_families']}; atom pending: {len(f['atom_pending'])}; atom disputed: "
          f"{len(f['atom_disputed'])}.", ""]
    for g, v in f["groups"].items():
        L.append(f"- {g}: {len(v['instances'])} instance(s) from {len(v['spec_files'])} spec file(s)"
                 f"{' (family)' if v['family'] else ''}: " + ", ".join(i["key"] for i in v["instances"]))
    L += ["", "Errors by position in the writer run (descriptive): " +
          ", ".join(f"{p}: {v['k']}/{v['n']}" for p, v in w["by_position"].items()), ""]
    if rep["changes_at_2N"]:
        L += [f"Labels that change at 2N: {len(rep['changes_at_2N'])}", ""]
    if "referee" in rep:
        L += ["## Referee side (section 10)", "", "| bundle | rater | run | failed | engine | model | effort | brief |",
              "|---|---|---|---|---|---|---|---|"]
        for x in rep["referee_runs"]:
            m = x.get("manifest") or {}
            L.append(f"| {x['bundle']} | {x['rater']} | {x['dir']} | {'; '.join(x['failed']) or 'no'} | "
                     f"{m.get('engine', '-')} | {m.get('model', '-')} | {m.get('effort', '-')} | "
                     f"{(m.get('brief_sha256') or '-')[:16]} |")
        for rater in RATERS:
            r = rep["referee"][rater]
            ca, fa = r["catches"]["all"], r["false_alarms"]["faithful"]
            op = r["false_alarms"]["OS-PROVED"]
            lp = r["false_alarms"]["LC-PROVED"]
            L += ["", f"### {rater}", "",
                  f"Reviewed {r['reviewed']} units. Catches (mismatch on a MISMATCH unit): {_rate_md(ca['rate'])}; "
                  f"unclear {ca['unclear']}, missing {ca['missing']}.", _sens_md(ca),
                  # OPEN 35 (i): header and breakdown from FAITHFUL, the tuple the false-alarm count uses
                  f"False alarms (mismatch on {' / '.join(FAITHFUL)}): {_rate_md(fa['rate'])}; unclear "
                  f"{fa['unclear']}, missing {fa['missing']}. " + ", ".join(
                      f"{lab} {r['false_alarms'][lab]['mismatch']}/{r['false_alarms'][lab]['n']}"
                      for lab in FAITHFUL) + ".", _sens_md(fa),
                  f"- false alarms OS-PROVED: {_rate_md(op['rate'])}; unclear {op['unclear']}, missing "
                  f"{op['missing']}", "  " + _sens_md(op),
                  f"- false alarms LC-PROVED: {_rate_md(lp['rate'])}; unclear {lp['unclear']}, missing "
                  f"{lp['missing']}", "  " + _sens_md(lp)]
            for part in ("by_stratum", "by_direction", "by_family"):
                for g, x in r["catches"][part].items():
                    L.append(f"- catches {part[3:]} {g}: {_rate_md(x['rate'])}; unclear {x['unclear']}, missing "
                             f"{x['missing']}")
                    L.append("  " + _sens_md(x))
            if r["caught_by_prover"]:
                L.append("- OS-FALSE / LC-FALSE (caught by the prover, unscored): " + ", ".join(
                    f"{x['key']} [{x['label']}]: {x['verdict']}" for x in r["caught_by_prover"]))
            if r["unscored"]:
                L.append("- unscored labels: " + ", ".join(f"{x['key']} [{x['label']}"
                                                           f"{', narrowed' if x['narrowed'] else ''}]: {x['verdict']}"
                                                           for x in r["unscored"]))
        a = rep["referee"]["agreement"]
        L += ["", f"Agreement (mismatch vs the rest, {a['n']} units both reviewed): raw "
                  f"{fmt(a['raw']['value']) if a['raw'] else '-'}, kappa "
                  # OPEN 35 (ii): _rate_md labels its own grains (per unit, then per cluster)
                  f"{fmt(a['kappa']['value']) if a['kappa'] else '-'}; agreement {_rate_md(a['per_cluster'])}."]
    L += ["", "## Stop rules (section 12)", ""]
    for s in rep["stop_rules"]:
        state = {True: "FIRED", False: "not fired", None: "not decided"}[s["fired"]]
        L.append(f"- {state}: {s['rule']} ({s['detail']})")
    L += ["", "## Units (section 14)", "", "| run/id | key | stratum | cluster | label | source | route | direction "
          "| atoms | witness |", "|---|---|---|---|---|---|---|---|---|---|"]
    for u in rep["units"]:
        at = u.get("atoms") or {}
        wit = "; ".join(str(x.get("point") or x.get("points")) for x in u.get("witnesses", []))
        L.append(f"| {u['run']}/{u['id']} | {u['key']} | {u['stratum']} | {u['cluster']} | {u['label']} | "
                 f"{u.get('source', '-')} | {u.get('route', '-')} | {u.get('direction', '-')} | "
                 f"{at.get('a', '-')}/{at.get('b', '-')} | {wit or '-'} |")
    L += ["", "Fresh and reference texts, witnesses, OVERSTRONG proofs and permutations: score.json `units`.", ""]
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--phase", choices=("pilot", "full"))
    ap.add_argument("--control", action="store_true", help="a harness control run: no writer manifest; any "
                                                           "HARNESS_ERROR blocks signing")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    run = a.run.resolve()
    js, md = (a.json or run / "score.json"), (a.md or run / "score.md")
    try:
        for p in (run, js, md):
            if inside_harness(p):
                raise Refused(f"{p} is inside harness/ or the frozen fresh-writer/ tree; scored runs live under the "
                              f"study's runs/<run>/")
        rep = score(run, a.phase, a.control)
        write_outside_harness(js, dump(rep))
        write_outside_harness(md, markdown(rep).encode())
    except Refused as ex:
        print(f"REFUSED: {ex}")
        return 1
    w = rep["writer"]
    print(f"{w['coverage']['n']} scored of {w['staged']} staged; labels {w['label_counts']}")
    for n in w["notes"]:
        print(n)
    print(f"errors (all): {_rate_md(w['all']['errors'])}")
    for s in rep["stop_rules"]:
        if s["fired"]:
            print(f"STOP RULE FIRED: {s['rule']}")
    for x in rep.get("referee_runs", []):
        if x.get("harness_error"):
            print(f"REFEREE RUN HARNESS_ERROR: {x['rater']} on {x['bundle']} ({x['dir']}): {x['failed'][0]}")
    print(f"wrote {js} and {md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
