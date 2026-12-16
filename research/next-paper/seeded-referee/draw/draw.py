"""The seeded-referee draw (PREREG.md section 8, with Amendment 1's bases): every plant of the study, every site the
draw reaches labelled and truth-probed by section 6's rules, and the records that fix them before any rater sees a
plant.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/draw/draw.py --dry-run    # print the candidate order (no Lean)
  uv run python research/next-paper/seeded-referee/draw/draw.py --order      # write order.txt (no Lean)
  uv run python research/next-paper/seeded-referee/draw/draw.py --run [--jobs J]
                         # the Lean run: label and truth-probe every site the draw reaches (resumable; cache in
                         # lean/cache/, one file per Lean call); stops on a stop rule of section 15
  uv run python research/next-paper/seeded-referee/draw/draw.py --assemble  # lean/*.json from the cache, then the records
  uv run python research/next-paper/seeded-referee/draw/draw.py --check     # recompute order.txt and (if the run's
                         # records exist) plants.json, truth.json, DRAW.md, coverage-check.md, SHA256SUMS from the
                         # committed lean/*.json, no Lean; exit 1 if any byte differs

The rule (PREREG.md section 8; the code follows it, and where they differ the PREREG is the rule):
  - Bases: the texts `bases/relabel-a1/labels.json` classes usable (MATCH, OS-PROVED, LC-PROVED) under every unit key
    of the text (Amendment 1; BINDER-ORDER bases get no plant). A base id is `<writer run> <text id>` (`k1 w08`,
    `s1 w02`), as census/bases_census.py names it; a text with two unit keys (k3 w17) is labelled against its first
    key, as the census reads it.
  - Sites of atom a on a base: `probe/v4/plant4.py` `candidates` (the final rules, from scratch; section 5), for D the
    range arm and the D-mono c -> c/2 arm together, for Q-b only on claim kind positive_under_cfl (QB_ROUTE_KINDS).
    Atoms, as named in the cluster hash: O, C, D, Q-b, N (confirmatory) and Q-a (the anchor; see below).
  - Order. Draw clusters per atom by H(SEED_P + "\\n" + <atom> + "\\n" + <cluster>); the bases of a cluster by
    H(SEED_P + "\\n" + <base id>); the sites of a base by H(SEED_P + "\\n" + <base id> + "\\n" + <site id>), H the
    lowercase hex sha256 of the UTF-8 string, ascending. SEED_P = `seeded referee plants`.
    BYTE FORM CHOSEN HERE (the PREREG says only "keyed by base and site"; chosen before any Lean outcome, never
    varied): <site id> = `<rule>: <plant4 slot>: <original term> -> <planted term>` (plant4's Plant fields, which
    determine the plant on the base; unique per base and atom, asserted). The atom is not in the site key (the
    PREREG's words name base and site only); the site id's rule fixes the atom anyway.
  - Plantable site: O, C, D: label certified-MISMATCH and direct Lean truth TRUE or UNKNOWN-exhausted (S2, section 6;
    not EQUIVALENT by construction). N, Q-b: a target (certified-MISMATCH or certified-FALSE, S3; section 8 step 1).
    Q-a: the anchor, "in whichever truth class it falls" (section 5): drawn by the same procedure, plantable iff a
    target (section 4: non-targets are never targets of any atom). Reading recorded in DRAW.md.
  - Rounds (K2): round 1 takes, in cluster order, the first plantable base of each cluster (its bases in base order),
    its first plantable site; round 2 the second plantable base's first plantable site (a cluster with a single
    plantable base is skipped); rounds 3 and 4 the second plantable site of the first and second plantable base. The
    quota is non-binding (q_a = c_a), so the rounds run to the end; steps 3-4 of section 8 are computed as written and
    asserted to move nothing.
  - Reach. A base's sites are reached in order until its second plantable site (or all of them, if it has fewer than
    two): that is what the rounds scan, and what c_a needs. Every reached site is labelled and truth-probed; a
    passed-over site is listed with its label, truth and reason.
  - Closing rule (PREREG Amendment 2). A base is closed at the first site, in its walk order, whose label call ends
    BatchFailed at leanrun's wall-clock guard at 8,000,000 heartbeats (`closes`; a heartbeat failure, UNDECIDED at
    8,000,000, or any other BatchFailed closes nothing). That site is listed as usual, with its label and truth; every
    later site of the base is "not reached: base closed after a label wall-clock timeout" (truth.json `not_reached`),
    not plantable, with no label or truth. The draw reads each base's walk cut just after its closing site
    (`close_walk`, `Book.walk`); `Book.lists` keeps the full walk (a2_check.py's "current rules"). Lean records made
    for sites after a closing site stay in the records and are listed in DRAW.md section 7.
  - Lean preflight (Amendment 2). Before any Lean call `--run` proves one trivial theorem (PREFLIGHT) through the
    harness's Lean runner; if Lean does not prove it, the run refuses to start and writes no record.

Labels and truth (section 6, "same routes, same budgets, same columns" as `probe/v4/probe.py`, whose helpers are
imported from that file): each reached site alone in one Lean batch (chunk 1, so no site's verdict depends on another
site's batch). Label: `harness/equiv.run` at N = 4,000,000 heartbeats; UNDECIDED (UNDECIDED, OS-UNDECIDED,
LC-UNDECIDED) or BATCH-FAILED at N repeated once at 2N = 8,000,000, as the probe did. Truth: `probe/v4/truth.py`'s
routes at 4,000,000, then once more at 8,000,000 for UNKNOWN-timeout. HARNESS_ERROR (section 15; the count starts from
the relabel's 0, Amendment 1): a label equiv gives as HARNESS_ERROR or that `harness/score.py` `harness_triggers`
finds (as bases/labels.py labels a base); a label batch that fails alone at 2N for any reason but the wall-clock guard
(leanrun's "did not reach" class, which bases/labels.py also called HARNESS_ERROR); a truth verdict HARNESS_ERROR
(os_prove and os_refute both proved); a direct-vs-label-implied truth contradiction. A label batch that hits the
wall-clock guard at 2N is a timeout (PREREG section 7 lists "a timeout" apart from HARNESS_ERROR): label BATCH-FAILED,
category other, not plantable, not a HARNESS_ERROR. A HARNESS_ERROR site is not certified, so it fails section 8's
fixed plantability test like any uncertified label: it is listed with its obligations, never scored, and the draw goes
on to the base's next site by the same fixed order (this reading is flagged in the report; with 0 HARNESS_ERROR it
moves nothing). Stop rules: a contradiction, or more than 2 HARNESS_ERROR, stops the run (nothing new is started) and
is reported. Lean calls run `--jobs` at a time, each its own process and batch; heartbeat verdicts do not depend on
that, only the wall-clock guard (900 s + 5 s per obligation) could.

The retry fields (`kernel_heartbeat_retry`, `retry_cause`): the names of `faithful/prover.py` (the only code that has
them; the harness labeller does not). Here they are reporting only, derived from the error lines of the obligations
that sent a site to its 8,000,000 run: `retry_cause` = prover.retry_cause of those lines (`heartbeat_to_8M`: the
elaborator's heartbeat message; `kernel_heartbeat_retry`: only the kernel's `(kernel) deterministic timeout`), or
`wall_clock` (the batch hit the guard), or, for a label, the outcome at N that sent it (UNDECIDED / BATCH-FAILED) with
the same reading of the N run's error lines. truth.py already reads the kernel line as a heartbeat timeout, so no
verdict logic is added or changed.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SR = HERE.parent
ROOT = HERE.parents[3]
sys.dont_write_bytecode = True          # importing the probe and the harnesses must not write into them


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


PV = _load("probe_v4_as_ran", SR / "probe" / "v4" / "probe.py")   # helpers only; its main() is never called
Q, TR, E, leanrun = PV.Q, PV.TR, PV.E, PV.leanrun
P, S, T, CEN = Q.P, Q.S, Q.T, Q.CEN
KEY = _load("sr_key", SR / "probe" / "key.py")
SC = _load("sr_score", SR / "harness" / "score.py")
PROVER = _load("sr_prover", SR / "faithful" / "prover.py")        # retry_cause only (reporting)

SEED_P = "seeded referee plants"
ATOMS = ("O", "C", "D", "Q-b", "N", "Q-a")
CONFIRMATORY = ("O", "C", "D", "Q-b", "N")
S2_ATOMS = ("O", "C", "D")
K = 2                                   # K2: at most 2 sites per base per atom
GATE = 10                               # section 8 step 2
QB_ROUTE_KINDS = ("positive_under_cfl",)
LABELS = SR / "bases" / "relabel-a1" / "labels.json"
LABELS_SHA = "6939afe6d38cc8d7baf112310a6c55f58341d7f843277fd5bfd154dfcb2036a2"
COVERAGE = SR / "bases" / "relabel-a1" / "coverage.txt"
RULES_SUMS = SR / "probe" / "v4" / "RULES.SHA256SUMS"
RULES_SHA = "cfb4710721b82600cd635f28e0d6bdcdb86fdbccb05ea111c91cc0d40661cf63"
AMENDED_TREE = "4258cad3fc5a7dc751b6820d8dbd08e9705f4121"
RELABEL_HEAD = "5698904ad02481e3fcb619dc50c0a7ad0f0838d4"   # the relabel's HEAD (relabel-a1/lean/*/run.txt), on main
N, N2 = 4_000_000, 8_000_000
KINDS = ("label-4M", "label-8M", "truth-4M", "truth-8M")
LEAN = HERE / "lean"
CACHE = LEAN / "cache"
SET_ASIDE = LEAN / "set-aside"          # Lean environment failures recorded as results (w1531); listed, never read
MACHINE_CPUS = 4                        # the VM that made every record (os.cpu_count(); the records do not store it)
OUT = {"order": HERE / "order.txt", "plants": HERE / "plants.json", "truth": HERE / "truth.json",
       "report": HERE / "DRAW.md", "coverage": HERE / "coverage-check.md"}
SUMS = HERE / "SHA256SUMS"
PREFIX = {"O": "O", "C": "C", "D": "D", "Q-b": "Qb", "N": "N", "Q-a": "Qa"}
SR_REL = "research/next-paper/seeded-referee"


def H(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def dump(x) -> str:
    return json.dumps(x, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def input_sha(inp) -> str:
    return H(json.dumps(inp, sort_keys=True, ensure_ascii=False))


def git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=check)


# ---------------------------------------------------------------- hash keys (section 8)

def cluster_key(atom: str, cluster: str) -> str:
    return H(SEED_P + "\n" + atom + "\n" + cluster)


def base_key(base: str) -> str:
    return H(SEED_P + "\n" + base)


def site_key(base: str, sid: str) -> str:
    return H(SEED_P + "\n" + base + "\n" + sid)


def site_id(p) -> str:
    return f"{p.rule}: {p.slot}: {p.original_term} -> {p.planted_term}"


def entry_key(unit: str, planted: str) -> str:
    """The probe's truth key: sha256 of `unit \\n text`, 16 hex digits (also the Lean cache key)."""
    return H(f"{unit}\n{planted}")[:16]


# ---------------------------------------------------------------- bases and candidates

def bases() -> list[dict]:
    """The usable texts of the relabel (every unit key usable), sorted by base id."""
    if sha_file(LABELS) != LABELS_SHA:
        sys.exit(f"refused: {LABELS.relative_to(ROOT)} is not the file Amendment 1 pins")
    lab = json.loads(LABELS.read_text())
    store = {u["key"]: u for u in json.loads(CEN.STORE_UNITS.read_text())["units"]}
    st = {run: json.loads((ROOT / v["statements"]).read_text()) for run, v in lab["inputs"].items()}
    groups: dict[tuple, list] = {}
    for r in lab["rows"]:
        groups.setdefault((r["run"], r["id"]), []).append(r)
    out = []
    for (run, wid), rs in groups.items():
        if any(r["class"] != "usable" for r in rs):
            continue
        r = rs[0]
        out.append({"base": f"{run} {wid}", "run": run, "id": wid, "key": r["key"], "keys": [x["key"] for x in rs],
                    "cluster": r["cluster"], "claims": r["claims"], "verdict": r["verdict"], "label": r["label"],
                    "spec_file": store[r["key"]]["spec_file"], "statement": st[run][wid]["statement"]})
    return sorted(out, key=lambda b: b["base"])


def candidates(bs: list[dict]) -> dict[str, dict[str, list]]:
    """{atom: {base id: its plants}} under the final rules (plant4.candidates, with its rule-bug checks)."""
    refs = Q.refs_all()
    out = {}
    for atom in ATOMS:
        if atom == "D":
            c = Q.candidates(bs, "D", refs)
            for b, ps in Q.candidates(bs, "D-mono", refs).items():
                c.setdefault(b, []).extend(ps)
        elif atom == "Q-b":
            kinds = {b["base"]: b["claims"] for b in bs}
            c = {b: ps for b, ps in Q.candidates(bs, "Q-b", refs).items() if kinds[b] in QB_ROUTE_KINDS}
        else:
            c = Q.candidates(bs, atom, refs)
        out[atom] = c
    return out


def order(bs: list[dict], cand: dict) -> dict[str, list[dict]]:
    """{atom: [{cluster, bases: [{base, sites: [{sid, plant}]}]}]} in the draw's hash order."""
    by = {b["base"]: b for b in bs}
    out = {}
    for atom in ATOMS:
        cl: dict[str, list[str]] = {}
        for b in cand[atom]:
            cl.setdefault(by[b]["cluster"], []).append(b)
        rows = []
        for c in sorted(cl, key=lambda c: (cluster_key(atom, c), c)):
            if len(cl[c]) > 2:
                sys.exit(f"stop: {atom} {c} has {len(cl[c])} bases; section 8's rounds are written for at most two")
            brow = []
            for b in sorted(cl[c], key=lambda b: (base_key(b), b)):
                sites = [{"sid": site_id(p), "plant": p} for p in cand[atom][b]]
                ids = [s["sid"] for s in sites]
                assert len(set(ids)) == len(ids), f"{atom} {b}: two sites with one site id"
                sites.sort(key=lambda s: (site_key(b, s["sid"]), s["sid"]))
                brow.append({"base": b, "sites": sites})
            rows.append({"cluster": c, "bases": brow})
        out[atom] = rows
    return out


def census_m(bs: list[dict], cand: dict) -> dict[str, int]:
    """m_a: draw clusters with an eligible site of the atom on the bases (census/BASES-a1.md's gate)."""
    by = {b["base"]: b for b in bs}
    return {a: len({by[b]["cluster"] for b in cand[a]}) for a in ATOMS}


# ---------------------------------------------------------------- the rounds (pure; tested on synthetic input)

def needs(sites: dict[str, list[str]], plantable) -> list[tuple[str, str]]:
    """The next site each base still needs labelled: scanning its sites in order until its K-th plantable one, the
    first whose plantability is unknown (plantable(base, site) -> True / False / None)."""
    out = []
    for b, lst in sites.items():
        got = 0
        for s in lst:
            v = plantable(b, s)
            if v is None:
                out.append((b, s))
                break
            got += bool(v)
            if got == K:
                break
    return out


def close_walk(sites: dict[str, list[str]], plantable, closes) -> tuple[dict[str, list[str]], dict[str, int]]:
    """PREREG Amendment 2: a base is closed at the first site of its walk whose label call ended BatchFailed at the
    wall-clock guard at N2 (closes(base, site) -> bool). Returns each base's walk cut after its closing site (the
    closing site stays, listed as usual) and {base: index of its closing site}. The walk is scanned as `needs` scans
    it, so a site past the base's K-th plantable one, or past a site not yet known, closes nothing."""
    cut, closed = {}, {}
    for b, lst in sites.items():
        cut[b] = lst
        got = 0
        for i, s in enumerate(lst):
            if closes(b, s):
                cut[b], closed[b] = lst[:i + 1], i
                break
            v = plantable(b, s)
            if v is None:
                break
            got += bool(v)
            if got == K:
                break
    return cut, closed


def capacity(sites: dict[str, list[str]], plantable) -> int:
    """c_a: plantable sites, at most K per base."""
    return sum(min(K, sum(bool(plantable(b, s)) for s in lst)) for b, lst in sites.items())


def draw_rounds(clusters: list[tuple[str, list[str]]], sites: dict[str, list[str]], plantable) -> dict:
    """Rounds 1-4 of section 8 on known plantability: {"plants": [{round, cluster, base, site}], "reached": [{round,
    cluster, base, site, plantable}]}, both in draw order. Every plantable site within the cap is taken (the quota is
    non-binding)."""
    ptr = {b: 0 for _, bs in clusters for b in bs}
    reached, plants = [], []
    pb: dict[str, list[str]] = {c: [] for c, _ in clusters}
    nxt = {c: 0 for c, _ in clusters}

    def scan(b, c, r):
        lst = sites[b]
        while ptr[b] < len(lst):
            s = lst[ptr[b]]
            ptr[b] += 1
            v = plantable(b, s)
            if v is None:
                raise AssertionError(f"draw_rounds reached {b} {s} with no label")
            reached.append({"round": r, "cluster": c, "base": b, "site": s, "plantable": bool(v)})
            if v:
                return s
        return None

    for r in (1, 2):
        for c, bs in clusters:
            if r == 2 and not pb[c]:
                continue                        # no plantable base in round 1: every base already scanned to its end
            while nxt[c] < len(bs):
                b = bs[nxt[c]]
                nxt[c] += 1
                s = scan(b, c, r)
                if s is not None:
                    pb[c].append(b)
                    plants.append({"round": r, "cluster": c, "base": b, "site": s})
                    break
    for r in (3, 4):
        for c, bs in clusters:
            if len(pb[c]) > r - 3:
                b = pb[c][r - 3]
                s = scan(b, c, r)
                if s is not None:
                    plants.append({"round": r, "cluster": c, "base": b, "site": s})
    return {"plants": plants, "reached": reached}


def prefix_reach(sites: dict[str, list[str]], plantable) -> set[tuple[str, str]]:
    """The sites `needs` scans once everything is known: each base's sites up to its K-th plantable one."""
    out = set()
    for b, lst in sites.items():
        got = 0
        for s in lst:
            out.add((b, s))
            got += bool(plantable(b, s))
            if got == K:
                break
    return out


def allocate(m: dict[str, int], q: dict[str, int], c: dict[str, int]) -> dict:
    """Section 8 steps 2-4 as written: {"draw": per atom, "shortfall": s_a, "S", "unplaced"}."""
    order_ = list(CONFIRMATORY)
    open_ = [a for a in order_ if m[a] >= GATE]
    draw = {a: (q[a] if a in open_ else min(q[a], c[a])) for a in order_}
    s = {a: (0 if a in open_ else q[a] - min(q[a], c[a])) for a in order_}
    left = sum(s.values())
    total_s = left
    pool = list(open_)
    while left > 0 and pool:
        qo = sum(q[a] for a in pool)
        if qo == 0:
            break
        share = {a: Fraction(left * q[a], qo) for a in pool}
        give = {a: int(share[a]) for a in pool}
        rest = left - sum(give.values())
        for a in sorted(pool, key=lambda a: (-(share[a] - give[a]), order_.index(a)))[:rest]:
            give[a] += 1
        left = 0
        for a in pool:                          # step 4: no atom above its capacity; the excess goes round again
            draw[a] += give[a]
            if draw[a] > c[a]:
                left += draw[a] - c[a]
                draw[a] = c[a]
        pool = [a for a in pool if draw[a] < c[a]]
    return {"open": open_, "draw": draw, "shortfall": s, "S": total_s, "unplaced": left}


# ---------------------------------------------------------------- the candidate order (no Lean)

def render_order(ordr: dict, bs: list[dict]) -> str:
    by = {b["base"]: b for b in bs}
    L = ["# seeded-referee draw: every candidate site per atom in the draw's hash order (PREREG.md section 8); "
         "written by draw.py --order, do not edit",
         f"# SEED_P = `{SEED_P}`; H = sha256 hex. cluster rank: H(SEED_P\\n<atom>\\n<cluster>); base rank within the "
         "cluster: H(SEED_P\\n<base id>); site rank within the base: H(SEED_P\\n<base id>\\n<site id>), site id = "
         "`<rule>: <plant4 slot>: <original term> -> <planted term>`.",
         "# The draw reaches, per (atom, base), a prefix of the base's list here: its sites up to its second plantable "
         "one (all of them if it has fewer). Which round takes which site follows from plantability (labels and truth), "
         "so it is in plants.json / truth.json, not here.",
         "# atom | cluster rank | cluster | base rank | base | unit key | site rank | site hash (16) | entry key | rule | "
         "planted sha256 (16) | site id"]
    for atom in ATOMS:
        n = sum(len(b["sites"]) for c in ordr[atom] for b in c["bases"])
        L.append(f"## {atom}: {len(ordr[atom])} draw clusters, "
                 f"{sum(len(c['bases']) for c in ordr[atom])} bases, {n} sites")
        for ci, c in enumerate(ordr[atom], 1):
            for bi, b in enumerate(c["bases"], 1):
                unit = by[b["base"]]["key"]
                for si, s in enumerate(b["sites"], 1):
                    p = s["plant"]
                    sid = s["sid"].replace("\n", " ")
                    L.append(f"{atom} | {ci} | {c['cluster']} | {bi} | {b['base']} | {unit} | {si} | "
                             f"{site_key(b['base'], s['sid'])[:16]} | {entry_key(unit, p.planted)} | {p.rule} | "
                             f"{H(p.planted)[:16]} | {sid}")
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- Lean jobs (one site, one batch)

_W: dict = {}


def _refs() -> dict:
    if "refs" not in _W:
        _W["refs"] = Q.refs_all()
    return _W["refs"]


def _specs():
    if "specs" not in _W:
        _W["specs"] = E.Specs()
    return _W["specs"]


def truth_routes(text: str, unit: str) -> dict:
    """truth.full_routes of a statement (memoized: a pure function of the text and its unit)."""
    memo = _W.setdefault("routes", {})
    if (text, unit) not in memo:
        memo[(text, unit)] = TR.full_routes(text, unit, _refs()[unit], _specs())
    return memo[(text, unit)]


def job_input(kind: str, key: str, text: str, unit: str, tree: str) -> dict:
    hb = N if kind.endswith("4M") else N2
    if kind.startswith("label"):
        return {"statement": text, "ref": unit, "reference": _refs()[unit], "heartbeats": hb, "harness_tree": tree}
    return {"items": TR.all_items(f"t{key}", truth_routes(text, unit)), "heartbeats": hb, "harness_tree": tree}


def run_job(kind: str, key: str, text: str, unit: str, meta: dict) -> dict:
    """One Lean call (in a worker process): the label (equiv.run) or the truth routes of one site."""
    start = time.time()
    inp = job_input(kind, key, text, unit, meta["harness_tree"])
    hb = inp["heartbeats"]
    with tempfile.TemporaryDirectory() as td:
        ef = Path(td) / "errors.json"
        if kind.startswith("label"):
            try:
                o = E.run({key: {"statement": text, "ref": unit}}, _refs(), hb, ef, spec_of=_specs())
                out = {"equiv": o, "errors": json.loads(ef.read_text()) if ef.is_file() else {}, "batch_failed": None}
            except leanrun.BatchFailed as ex:
                out = {"equiv": None, "errors": {}, "batch_failed": str(ex)[:500]}
        else:
            try:
                res = leanrun.run(inp["items"], heartbeats=hb, log=ef)
                errs = json.loads(ef.read_text()) if ef.is_file() else {}
                out = {"results": res, "errors": errs, "batch_failed": None}
            except leanrun.BatchFailed as ex:
                out = {"results": {}, "errors": {}, "batch_failed": str(ex)[:500]}
    return {"kind": kind, "key": key, "unit": unit, "statement_sha256": H(text), "heartbeats": hb,
            "input_sha256": input_sha(inp), "out": out,
            "run": {**meta, "start": datetime.fromtimestamp(start, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "seconds": round(time.time() - start, 1)}}


# ---------------------------------------------------------------- reading the Lean records

WALL = "timeout"            # leanrun's BatchFailed message for the wall-clock guard (equals prover.WALL_CLOCK)


def label_unit(rec: dict, key: str, unit: str) -> dict:
    """The unit record of one label call; a failed batch becomes BATCH-FAILED (the probe's form)."""
    o = rec["out"]
    if o["batch_failed"] is None:
        return o["equiv"]["units"][key]
    return {"outcome": "BATCH-FAILED", "ref": unit, "batch_failed": o["batch_failed"],
            "detail": f"equiv.run raised BatchFailed ({o['batch_failed'][:200]}): no label"}


CLOSED = "not reached: base closed after a label wall-clock timeout"     # PREREG Amendment 2's words


def closes(recs: dict, key: str, unit: str) -> bool:
    """Amendment 2's closing site: the label's N2 call (made because the N call was UNDECIDED or BATCH-FAILED) ended
    BatchFailed at the wall-clock guard. A heartbeat failure (UNDECIDED at N2) or any other BatchFailed is no closure."""
    r1, r2 = recs["label-4M"].get(key), recs["label-8M"].get(key)
    if r1 is None or r2 is None:
        return False
    return label_unit(r1, key, unit)["outcome"] in PV.UNDECIDED + ("BATCH-FAILED",) and \
        r2["out"]["batch_failed"] == WALL


def _retry_cause_lines(errs: dict, names) -> str | None:
    lines = [ln for n in names for ln in errs.get(n, [])]
    return PROVER.retry_cause(lines)


def final_label(recs: dict, key: str, unit: str) -> dict:
    """{"u": the final unit record, "budget", "at_N", "label", "harness_error": [why], "retry_cause",
    "kernel_heartbeat_retry"} from the label calls of one site."""
    r1 = recs["label-4M"][key]
    u1 = label_unit(r1, key, unit)
    out = {"u": u1, "budget": N, "at_N": None, "retry_cause": None, "kernel_heartbeat_retry": False}
    if u1["outcome"] in PV.UNDECIDED + ("BATCH-FAILED",):
        r2 = recs["label-8M"].get(key)
        if r2 is None:
            return {**out, "pending": "label-8M"}
        u2 = label_unit(r2, key, unit)
        if r1["out"]["batch_failed"] is not None:
            cause = "wall_clock" if r1["out"]["batch_failed"] == WALL else "batch_failed"
        else:
            cause = _retry_cause_lines(r1["out"]["errors"], list(r1["out"]["errors"]))
        out = {"u": u2, "budget": N2, "at_N": u1["outcome"], "retry_cause": f"{u1['outcome']} at 4000000"
               + (f" ({cause})" if cause else ""), "kernel_heartbeat_retry": cause == PROVER.KERNEL_RETRY}
    u = out["u"]
    why = []
    if u["outcome"] == "BATCH-FAILED":
        if u["batch_failed"] != WALL:
            why.append(f"the label batch failed on this site alone at {out['budget']} ({u['batch_failed'][:200]}), "
                       "no verdict")
    else:
        why = SC.harness_triggers(u)
    out["harness_error"] = why
    out["label"] = "HARNESS_ERROR" if why else u["outcome"]
    return out


def final_truth(recs: dict, key: str, R: dict) -> dict:
    """The probe's final_truth on this draw's calls: the 4M verdict, or the 8M one for UNKNOWN-timeout at 4M."""
    def verdict(rec):
        e = rec["out"] if rec is not None else {"results": {}, "errors": {}, "batch_failed": None}
        return TR.full_verdict(f"t{key}", R, e["results"], e["errors"], bool(e["batch_failed"]))
    items = TR.all_items(f"t{key}", R)
    r1 = recs["truth-4M"].get(key)
    if items and r1 is None:
        return {"pending": "truth-4M"}
    v = verdict(r1)
    v["budget"] = N
    v["retry_cause"], v["kernel_heartbeat_retry"] = None, False
    if v["truth"] == "UNKNOWN-timeout":
        r2 = recs["truth-8M"].get(key)
        if r2 is None:
            return {"pending": "truth-8M"}
        if r1["out"]["batch_failed"]:
            cause = "wall_clock" if r1["out"]["batch_failed"] == WALL else "batch_failed"
        else:
            errs = r1["out"]["errors"]
            names = [n for n in errs if TR.HEARTBEAT_ERR.search(" ".join(errs[n]))]
            cause = _retry_cause_lines(errs, names)
        v2 = verdict(r2)
        v2["budget"] = N2
        v2["at_N"] = v["truth"]
        v2["retry_cause"], v2["kernel_heartbeat_retry"] = cause, cause == PROVER.KERNEL_RETRY
        return v2
    return v


def plantable_of(atom: str, cat: str, truth: str) -> tuple[bool, str]:
    if atom in S2_ATOMS:
        if cat != "certified-MISMATCH":
            return False, f"label {cat}" + (" (truth FALSE, outside S2)" if cat == "certified-FALSE" else "")
        if truth in ("TRUE", "UNKNOWN-exhausted"):
            return True, "S2"
        return False, f"certified-MISMATCH, truth {truth} (outside S2)"
    if cat in ("certified-MISMATCH", "certified-FALSE"):
        return True, "target (S3)" if atom != "Q-a" else "target (anchor)"
    return False, f"label {cat}"


class Book:
    """Every site of the draw with what is known about it: its plant, and (once its Lean calls are in) its label,
    truth and plantability."""

    def __init__(self, recs: dict):
        self.bs = bases()
        self.by = {b["base"]: b for b in self.bs}
        self.cand = candidates(self.bs)
        self.ordr = order(self.bs, self.cand)
        self.m = census_m(self.bs, self.cand)
        self.recs = recs
        self.refs = _refs()
        PV.SANITY = Q.sanity_accepted()
        self.sites: dict[tuple, dict] = {}
        for atom in ATOMS:
            for c in self.ordr[atom]:
                for b in c["bases"]:
                    unit = self.by[b["base"]]["key"]
                    for s in b["sites"]:
                        self.sites[(atom, b["base"], s["sid"])] = {
                            "atom": atom, "cluster": c["cluster"], "base": b["base"], "sid": s["sid"],
                            "plant": s["plant"], "unit": unit, "key": entry_key(unit, s["plant"].planted)}
        self._done: dict[tuple, dict] = {}

    def lists(self, atom: str) -> tuple[list, dict]:
        """The clusters and every base's full site list in walk order (before Amendment 2's closing rule)."""
        cl = [(c["cluster"], [b["base"] for b in c["bases"]]) for c in self.ordr[atom]]
        sites = {b["base"]: [s["sid"] for s in b["sites"]] for c in self.ordr[atom] for b in c["bases"]}
        return cl, sites

    def walk(self, atom: str) -> tuple[list, dict, dict]:
        """Amendment 2: (clusters, each base's walk cut just after its closing site, {base: closing index}). The
        draw (needs, draw_rounds, capacity, prefix_reach) reads these lists."""
        cl, sites = self.lists(atom)

        def shut(b, s):
            st = self.sites[(atom, b, s)]
            return closes(self.recs, st["key"], st["unit"])
        cut, closed = close_walk(sites, self.plantable(atom), shut)
        return cl, cut, closed

    def info(self, atom: str, base: str, sid: str) -> dict:
        """The site's label, truth and plantability, or {"pending": kind} if a Lean call is missing."""
        k = (atom, base, sid)
        if k in self._done:
            return self._done[k]
        st = self.sites[k]
        key, unit, p = st["key"], st["unit"], st["plant"]
        if key not in self.recs["label-4M"]:
            return {"pending": "label-4M"}
        lab = final_label(self.recs, key, unit)
        if "pending" in lab:
            return lab
        R = truth_routes(p.planted, unit)
        tv = final_truth(self.recs, key, R)
        if "pending" in tv:
            return tv
        u = lab["u"]
        cat = "other" if lab["label"] in ("HARNESS_ERROR", "BATCH-FAILED") else PV.category(u)
        prec = {"id": "", "arm": "D" if atom == "D" else atom, "unit": unit, "planted": p.planted}
        li = PV.label_implied(prec, u, self.refs[unit]["statement"]) if lab["label"] != "HARNESS_ERROR" else \
            {"truth": "none", "grade": "none", "basis": "HARNESS_ERROR label: no implication read"}
        ok, why = plantable_of(atom, cat, tv["truth"])
        contradiction = {tv["truth"], li["truth"]} == {"TRUE", "FALSE"}
        he = list(lab["harness_error"])
        if tv["truth"] == "HARNESS_ERROR":
            he.append("truth: os_prove and os_refute both proved")
        if contradiction:
            he.append(f"truth contradiction: direct {tv['truth']}, label-implied {li['truth']} ({li['basis']})")
        if he:
            ok, why = False, "HARNESS_ERROR"
        out = {"label": lab, "category": cat, "truth": tv, "routes": R, "label_implied": li, "plantable": ok,
               "reason": why, "harness_error": he, "contradiction": contradiction}
        self._done[k] = out
        return out

    def plantable(self, atom: str):
        def f(base, sid):
            i = self.info(atom, base, sid)
            return None if "pending" in i else i["plantable"]
        return f

    def calls(self, st: dict) -> list[str]:
        """The Lean calls one site still needs now: its label and truth at 4M (independent), then the 8M call of
        either once its 4M result asks for it."""
        key, unit, text = st["key"], st["unit"], st["plant"].planted
        out = []
        if key not in self.recs["label-4M"]:
            out.append("label-4M")
        elif "pending" in final_label(self.recs, key, unit):
            out.append("label-8M")
        tv = final_truth(self.recs, key, truth_routes(text, unit))
        if "pending" in tv:
            out.append(tv["pending"])
        return out

    def missing(self) -> list[tuple[str, str]]:
        """(kind, entry key, atom, base, site) of every Lean call the draw needs next."""
        out = []
        for atom in ATOMS:
            _, sites, _ = self.walk(atom)
            for b, sid in needs(sites, self.plantable(atom)):
                st = self.sites[(atom, b, sid)]
                out += [(kind, st["key"], atom, b, sid) for kind in self.calls(st)]
        seen, uniq = set(), []
        for kind, key, atom, b, sid in out:
            if (kind, key) not in seen:
                seen.add((kind, key))
                uniq.append((kind, key, atom, b, sid))
        return uniq

    def known(self) -> list[dict]:
        out = []
        for k in self.sites:
            i = self.info(*k)
            if "pending" not in i:
                out.append({**self.sites[k], **i})
        return out


# ---------------------------------------------------------------- the cache and the run

def load_cache() -> dict:
    recs = {k: {} for k in KINDS}
    for kind in KINDS:
        d = CACHE / kind
        if d.is_dir():
            for f in sorted(d.glob("*.json")):
                r = json.loads(f.read_text())
                recs[kind][r["key"]] = r
    return recs


def load_records() -> dict:
    """The committed Lean records (lean/<kind>.json), each entry checked against its input."""
    recs = {}
    for kind in KINDS:
        f = LEAN / f"{kind}.json"
        recs[kind] = json.loads(f.read_text())["entries"] if f.is_file() else {}
    return recs


def run_meta() -> dict:
    tree = git("rev-parse", f"HEAD:{SR_REL}/harness").stdout.strip()
    diff = git("diff", "--quiet", RELABEL_HEAD, "HEAD", "--", "physverify", "lean", f"{SR_REL}/harness", check=False)
    names = git("diff", "--name-only", RELABEL_HEAD, "HEAD", "--", "physverify", "lean", f"{SR_REL}/harness").stdout.split()
    local = git("status", "--porcelain", "--", "physverify", "lean", f"{SR_REL}/harness").stdout.splitlines()
    lv = subprocess.run(["lake", "env", "lean", "--version"], cwd=ROOT / "lean", capture_output=True, text=True)
    return {"head": git("rev-parse", "HEAD").stdout.strip(), "harness_tree": tree,
            "clean_tree": (f"git diff --quiet {RELABEL_HEAD} HEAD -- physverify lean {SR_REL}/harness: "
                           + ("clean (exit 0)" if diff.returncode == 0 else f"differs (exit {diff.returncode}): "
                              + ", ".join(names))),
            "local_changes": len(local), "lean_version": (lv.stdout or lv.stderr).strip(),
            "lean_toolchain": (ROOT / "lean" / "lean-toolchain").read_text().strip()}


def guards() -> None:
    """Refuse a Lean run unless the rules, the bases and the harness are the pinned ones and this file is committed."""
    if sha_file(RULES_SUMS) != RULES_SHA:
        sys.exit("refused: probe/v4/RULES.SHA256SUMS is not RULES_SHA")
    for ln in RULES_SUMS.read_text().splitlines():
        h, f = ln.split(maxsplit=1)
        if sha_file(SR / f.strip()) != h:           # paths in RULES.SHA256SUMS are relative to the study's directory
            sys.exit(f"refused: {f} differs from RULES.SHA256SUMS")
    tree = git("rev-parse", f"HEAD:{SR_REL}/harness").stdout.strip()
    if tree != AMENDED_TREE:
        sys.exit(f"refused: the harness tree is {tree}, not Amendment 1's {AMENDED_TREE}")
    local = git("status", "--porcelain", "--", "physverify", "lean", f"{SR_REL}/harness").stdout.strip()
    if local:
        sys.exit(f"refused: local changes under physverify/ lean/ harness/:\n{local}")
    me = f"{SR_REL}/draw/draw.py"
    if not git("ls-files", me).stdout.strip() or git("diff", "--quiet", "HEAD", "--", me, check=False).returncode:
        sys.exit("refused: draw.py is not committed as it is (commit the rule before any Lean run)")


PREFLIGHT = ("sr_draw_preflight", "(1 : Nat) + 1 = 2", "rfl")     # Amendment 2: one trivially provable theorem


def preflight() -> None:
    """PREREG Amendment 2, Lean preflight: before any Lean call of the draw, one trivially provable theorem goes
    through the harness's Lean runner; unless Lean proves it, refuse to start and write no record (the nine records
    w1531 set aside were Lean environment failures recorded as results)."""
    try:
        got = leanrun.run([PREFLIGHT], heartbeats=N)
    except leanrun.BatchFailed as ex:
        got = {"BatchFailed": str(ex)[:200]}
    if got != {PREFLIGHT[0]: True}:
        sys.exit(f"refused: the Lean preflight did not prove {PREFLIGHT[1]} ({got}); no record written")


def run(jobs: int, hold: tuple[str, ...] = ()) -> int:
    """hold: base ids whose Lean calls this invocation does not start (scheduling only: each site's calls are alone
    in their batch, so no verdict depends on when they run; the held bases stay open and the run reports them)."""
    guards()
    preflight()
    meta = {**run_meta(), "jobs": jobs}
    print(f"run meta: {json.dumps(meta, ensure_ascii=False)}", flush=True)
    for kind in KINDS:
        (CACHE / kind).mkdir(parents=True, exist_ok=True)
    recs = load_cache()
    book = Book(recs)                       # recs grows in place; a site's info is cached once complete
    inflight: dict = {}
    stop = None
    with ProcessPoolExecutor(max_workers=jobs) as ex:
        while True:
            known = book.known()
            he = [x for x in known if x["harness_error"]]
            contra = [x for x in known if x["contradiction"]]
            if contra and not stop:
                stop = "truth contradiction: " + "; ".join(f"{x['atom']} {x['base']} {x['sid'][:60]}" for x in contra)
            if len(he) > 2 and not stop:
                stop = f"{len(he)} HARNESS_ERROR (more than 2)"
            todo = [] if stop else [m for m in book.missing() if (m[0], m[1]) not in inflight and m[3] not in hold]
            for kind, key, atom, b, sid in todo:
                st = book.sites[(atom, b, sid)]
                fut = ex.submit(run_job, kind, key, st["plant"].planted, st["unit"], meta)
                inflight[(kind, key)] = fut
                print(f"{datetime.now(timezone.utc):%H:%M:%S} start {kind} {key} ({atom} {b} {st['plant'].rule})",
                      flush=True)
            if not inflight:
                break
            done, _ = wait(list(inflight.values()), return_when=FIRST_COMPLETED)
            for (kind, key), fut in list(inflight.items()):
                if fut in done:
                    del inflight[(kind, key)]
                    r = fut.result()
                    (CACHE / kind / f"{key}.json").write_text(dump(r))
                    recs[kind][key] = r
                    o = r["out"]
                    what = (o["batch_failed"] and f"BatchFailed {o['batch_failed'][:80]}") or (
                        list(o["equiv"]["counts"]) if kind.startswith("label") else f"{len(o['results'])} obligations")
                    print(f"{datetime.now(timezone.utc):%H:%M:%S} done  {kind} {key} {r['run']['seconds']} s: {what}",
                          flush=True)
    left = book.missing()
    print(f"sites known: {len(book.known())}; Lean calls still needed: {len(left)}"
          + (f" (held bases: {', '.join(sorted({m[3] for m in left if m[3] in hold}))})" if hold else ""), flush=True)
    if stop:
        print(f"STOPPED by a stop rule of section 15: {stop}", flush=True)
        return 3
    return 0 if not left else 1


# ---------------------------------------------------------------- the records

def consolidate(recs: dict) -> dict[Path, str]:
    out = {}
    for kind in KINDS:
        out[LEAN / f"{kind}.json"] = dump({
            "what": f"seeded-referee draw, Lean calls {kind} (one site per batch), written by draw.py --assemble from "
                    "its run cache; each entry: input_sha256 of the exact input, the run's HEAD, harness tree, "
                    "clean-tree line, Lean version, and the call's output",
            "entries": recs[kind]})
    return out


def check_inputs(book: Book) -> None:
    tree = AMENDED_TREE
    by_key = {s["key"]: s for s in book.sites.values()}
    for kind in KINDS:
        for key, r in book.recs[kind].items():
            st = by_key.get(key)
            if st is None:
                sys.exit(f"refused: lean record {kind} {key} is no site of the draw")
            if r["run"]["harness_tree"] != tree:
                sys.exit(f"refused: {kind} {key} ran on harness tree {r['run']['harness_tree']}")
            if input_sha(job_input(kind, key, st["plant"].planted, st["unit"], tree)) != r["input_sha256"]:
                sys.exit(f"refused: {kind} {key} was made from other input")


def assemble(book: Book) -> dict:
    """plants, reached sites (draw order) and everything DRAW.md prints."""
    check_inputs(book)
    atoms = {}
    not_reached = []
    for atom in ATOMS:
        _, full = book.lists(atom)
        cl, sites, shut = book.walk(atom)
        f = book.plantable(atom)
        if needs(sites, f):
            sys.exit(f"refused: the records do not cover every site the draw reaches ({atom})")
        dr = draw_rounds(cl, sites, f)
        assert {(x["base"], x["site"]) for x in dr["reached"]} == prefix_reach(sites, f), atom
        c_a = capacity(sites, f)
        assert len(dr["plants"]) == c_a, (atom, len(dr["plants"]), c_a)
        closed = {}
        for b, i in shut.items():
            assert (b, sites[b][i]) in {(x["base"], x["site"]) for x in dr["reached"]}, (atom, b)  # listed as usual
            st = book.sites[(atom, b, sites[b][i])]
            later = full[b][i + 1:]
            closed[b] = {"cluster": st["cluster"], "unit": st["unit"], "closing_site": i + 1,
                         "closing_site_id": sites[b][i], "closing_key": st["key"], "sites": len(full[b]),
                         "not_reached": len(later)}
            for j, sid in enumerate(later, i + 2):
                s2 = book.sites[(atom, b, sid)]
                not_reached.append({"atom": atom, "cluster": s2["cluster"], "base": b, "unit": s2["unit"],
                                    "site": j, "site_id": sid, "site_hash": site_key(b, sid),
                                    "rule_arm": s2["plant"].rule, "statement_sha256": H(s2["plant"].planted),
                                    "truth_key": s2["key"], "closing_site": i + 1, "reason": CLOSED,
                                    "plantable": False})
        atoms[atom] = {"rounds": dr, "c": c_a, "sites": sum(len(v) for v in full.values()),
                       "bases": len(sites), "clusters": len(cl), "closed": closed}
    q = {a: atoms[a]["c"] for a in CONFIRMATORY}
    alloc = allocate(book.m, q, q)
    assert alloc["draw"] == q and alloc["S"] == 0 and alloc["unplaced"] == 0, alloc   # steps 3-4 move nothing
    plants, reached = [], []
    for atom in ATOMS:
        for n, x in enumerate(atoms[atom]["rounds"]["plants"], 1):
            plants.append(plant_row(book, atom, x, n))
        for n, x in enumerate(atoms[atom]["rounds"]["reached"], 1):
            reached.append(site_row(book, atom, x, n))
    extra = [k for kind in KINDS for k in book.recs[kind]
             if k not in {r["truth_key"] for r in reached}]
    nr_keys = {r["truth_key"]: r for r in not_reached}
    after = [{"kind": kind, "key": k, "atom": nr_keys[k]["atom"], "base": nr_keys[k]["base"],
              "site": nr_keys[k]["site"], "closing_site": nr_keys[k]["closing_site"],
              "seconds": book.recs[kind][k]["run"]["seconds"], "outcome": _rec_outcome(kind, book.recs[kind][k])}
             for kind in KINDS for k in book.recs[kind] if k in nr_keys]
    return {"atoms": atoms, "alloc": alloc, "plants": plants, "reached": reached, "not_reached": not_reached,
            "after_closing": after, "unreached_lean": sorted(set(extra))}


def _rec_outcome(kind: str, r: dict) -> str:
    o = r["out"]
    if o["batch_failed"] is not None:
        return "BatchFailed at the wall-clock guard" if o["batch_failed"] == WALL else \
            f"BatchFailed ({o['batch_failed'][:80]})"
    if kind.startswith("label"):
        return ", ".join(f"{k} {v}" for k, v in o["equiv"]["counts"].items())
    return f"{len(o['results'])} obligations"


def _fin1(u: dict) -> bool:
    d = (u.get("detail") or "")
    return u.get("outcome") == "STRUCTURE_DIFFERS" and "bound variable type" in d and "Fin 1" in d


def _n1_cert(u: dict) -> bool | None:
    c = [v for k, v in (u.get("certificates") or {}).items() if k.startswith("n1_")]
    return None if not c else all(c)


_BASE_EQ: dict = {}


def base_record(b: dict) -> dict:
    """The base's own unit record in the relabel (relabel-a1/lean/<run>/equiv.json)."""
    if b["run"] not in _BASE_EQ:
        _BASE_EQ[b["run"]] = SC.record_index(json.loads(
            (SR / "bases" / "relabel-a1" / "lean" / b["run"] / "equiv.json").read_text()))
    return _BASE_EQ[b["run"]][b["key"]]


def site_row(book: Book, atom: str, x: dict, n: int) -> dict:
    st = book.sites[(atom, x["base"], x["site"])]
    i = book.info(atom, x["base"], x["site"])
    p, b = st["plant"], book.by[x["base"]]
    lab, tv, u = i["label"], i["truth"], i["label"]["u"]
    R = i["routes"]
    try:
        ks = KEY.site(b["statement"], p.planted)
        site = {"slot": ks["slot"], "planted_term": ks["planted_term"], "slot_text": ks["slot_text"]}
    except KEY.SiteError as ex:
        site = {"site_error": str(ex)}
    bn1 = _n1_cert(base_record(b))
    row = {"reach": n, "atom": atom, "round": x["round"], "cluster": x["cluster"], "base": x["base"],
           "unit": st["unit"], "spec_file": b["spec_file"], "claims": b["claims"], "verdict": b["verdict"],
           "site_id": x["site"], "site_hash": site_key(x["base"], x["site"]), "rule_arm": p.rule,
           "plant4_slot": p.slot, "original_term": p.original_term, "planted_term_plant4": p.planted_term,
           "planted": p.planted, "statement_sha256": H(p.planted), "truth_key": st["key"], **site,
           "label": lab["label"], "equiv_outcome": u["outcome"], "direction": u.get("direction"),
           "category": i["category"], "label_budget": lab["budget"], "label_at_N": lab["at_N"],
           "label_retry_cause": lab["retry_cause"], "label_kernel_heartbeat_retry": lab["kernel_heartbeat_retry"],
           "certificate": PV.certificate(u) if u["outcome"] != "BATCH-FAILED" else u["detail"][:200],
           "obligations": u.get("obligations", {}), "normalized": u.get("normalized"),
           "truth": tv["truth"], "route": tv["route"] or "none", "budget": tv["budget"], "truth_at_N": tv.get("at_N"),
           "truth_obligations": tv.get("obligations", {}), "decided_by": tv.get("decided_by"),
           "retry_cause": tv["retry_cause"], "kernel_heartbeat_retry": tv["kernel_heartbeat_retry"],
           "routes_stated": {"prove": [y["route"] for y in (R["norm"] or R["raw"])["prove"]],
                             "refute": [y["route"] for y in (R["norm"] or R["raw"])["refute"]]},
           "label_implied_truth": i["label_implied"]["truth"], "label_implied_grade": i["label_implied"]["grade"],
           "label_implied_basis": i["label_implied"]["basis"],
           "plantable": i["plantable"], "reason": i["reason"], "harness_error": i["harness_error"],
           "token_diff": PV.token_diff(b["statement"], p.planted),
           "amendment1": {"fin1_structure_differs": _fin1(u),
                          "n1_failed_base_passed": _n1_cert(u) is False and bn1 is True,
                          "plant_n1_certificate": _n1_cert(u), "base_n1_certificate": bn1}}
    pc = PV.python_check({"arm": atom, "planted": p.planted})
    row["python_check"] = pc
    if u.get("detail"):
        row["detail"] = u["detail"][:300]
    return row


def strata(atom: str, cat: str, truth: str) -> list[str]:
    out = []
    if atom in CONFIRMATORY and cat in ("certified-MISMATCH", "certified-FALSE"):
        out.append("S3")
    if atom in S2_ATOMS and cat == "certified-MISMATCH" and truth in ("TRUE", "UNKNOWN-exhausted"):
        out.append("S2")
        if truth == "TRUE":
            out.append("S1")
    return sorted(out)


def plant_row(book: Book, atom: str, x: dict, n: int) -> dict:
    r = site_row(book, atom, x, 0)
    keep = ("atom", "round", "cluster", "base", "unit", "spec_file", "claims", "verdict", "site_id", "rule_arm",
            "plant4_slot", "original_term", "planted_term_plant4", "planted", "statement_sha256", "truth_key", "slot",
            "planted_term", "slot_text", "site_error", "label", "direction", "category", "label_budget", "label_at_N",
            "label_retry_cause", "label_kernel_heartbeat_retry", "truth", "route", "budget", "truth_at_N",
            "retry_cause", "kernel_heartbeat_retry", "label_implied_truth", "label_implied_grade", "python_check",
            "amendment1", "reason")
    out = {"id": f"{PREFIX[atom]}{n:02d}", "order": n, **{k: r[k] for k in keep if k in r}}
    out["original"] = book.by[x["base"]]["statement"]
    out["strata"] = strata(atom, r["category"], r["truth"])
    out["stratum"] = ("S2" if "S2" in out["strata"] else "S3" if "S3" in out["strata"] else "anchor (outside the pool)")
    return out


TRUTH_COLS = ("plant", "atom", "rule_arm", "cluster", "base", "truth", "route", "budget", "label_implied_truth",
              "label_implied_grade", "statement_sha256")


def truth_table(res: dict) -> dict:
    pid = {(p["atom"], p["base"], p["site_id"]): p["id"] for p in res["plants"]}
    rows = []
    for r in res["reached"]:
        row = {**r, "plant": pid.get((r["atom"], r["base"], r["site_id"]), "")}
        rows.append(row)
    return {"scope": "TRUE / FALSE: plants whose truth Lean established (direct Lean routes, probe/v4/truth.py), within "
                     "the budget given per row. Every site the draw reached, in draw order per atom; `plant` is its "
                     "plant id if drawn, empty if passed over (`reason`). The columns of probe/v4/truth.json come "
                     "first in each row's meaning: " + ", ".join(TRUTH_COLS) + "; the rest are this draw's.",
            "budgets": [N, N2], "rows": rows,
            "not_reached": res["not_reached"],
            "not_reached_scope": "PREREG Amendment 2: every site of a base after its closing site (the first site whose "
                                 f"label call ended BatchFailed at the wall-clock guard at {N2:,}); reason '{CLOSED}'; "
                                 "not plantable, no label or truth"}


def plants_doc(res: dict) -> dict:
    return {"what": "seeded-referee plant list (PREREG.md section 8), written by draw/draw.py; slot / planted_term / "
                    "slot_text by probe/key.py `site` (section 11)", "seed": SEED_P, "plants": res["plants"]}


# ---------------------------------------------------------------- DRAW.md

def esc(s) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


TRUTHS = ("TRUE", "FALSE", "UNKNOWN-timeout", "UNKNOWN-exhausted", "HARNESS_ERROR")


def coverage_check(book: Book, res: dict) -> tuple[str, dict]:
    cov = {}
    for ln in COVERAGE.read_text().splitlines():
        if ln.strip() and not ln.startswith("#"):
            c, why = ln.split(" | ")[:2]
            cov[c] = why
    with_plant = {a: {p["cluster"] for p in res["plants"] if p["atom"] == a} for a in ATOMS}
    any_conf = set().union(*(with_plant[a] for a in CONFIRMATORY))
    base_cl = sorted({b["cluster"] for b in book.bs}, key=lambda c: int(c[2:]))
    no_site = [c for c in base_cl if c not in any_conf]
    L = ["# seeded-referee draw: the coverage record against the draw (PREREG.md section 8)", "",
         "Written by `draw.py`; do not edit. `bases/relabel-a1/coverage.txt` (the coverage record, committed with the "
         "relabel; not edited here) lists every draw cluster with no plantable base for a reason known before the draw. "
         "'no site in stratum' (a cluster whose eligible bases have no site in the chosen stratum) is decided by the "
         "draw: below, each draw cluster with a usable base but no plant of any confirmatory atom.", "",
         f"- Clusters in the coverage record: {len(cov)}.",
         f"- Draw clusters with a usable (plantable-for-labels) base: {len(base_cl)}; with a plant of a confirmatory "
         f"atom: {len(any_conf)}.",
         f"- 'no site in stratum' (usable base, no confirmatory plant): {len(no_site)}"
         + (": " + ", ".join(no_site) if no_site else "") + ".",
         f"- Of these, listed in the coverage record: {sum(c in cov for c in no_site)}; NOT listed: "
         f"{sum(c not in cov for c in no_site)}"
         + (" (" + ", ".join(c for c in no_site if c not in cov) + "; the record's own header says such clusters are "
            "decided at the draw, so they are reported here, and the committed record is not edited)" if
            [c for c in no_site if c not in cov] else "") + ".",
         f"- Clusters the record lists that have a plant: {sum(c in cov for c in any_conf)}"
         + (" (" + ", ".join(sorted(c for c in any_conf if c in cov)) + ")" if any(c in cov for c in any_conf) else "")
         + ".", "", "Per atom, draw clusters with an eligible site but no plant (every site passed over):", ""]
    for a in ATOMS:
        el = {b["cluster"] for b in book.bs if b["base"] in book.cand[a]}
        miss = sorted(el - with_plant[a], key=lambda c: int(c[2:]))
        L.append(f"- {a}: {len(el)} clusters with a site, {len(with_plant[a])} with a plant; none drawn in "
                 + (", ".join(miss) if miss else "-"))
    L.append("")
    return "\n".join(L), {"no_site": no_site, "not_listed": [c for c in no_site if c not in cov]}


def render(book: Book, res: dict, meta_runs: dict) -> str:
    plants, reached = res["plants"], res["reached"]
    he = [r for r in reached if r["harness_error"]]
    L = ["# Seeded-referee draw (PREREG.md section 8, Amendment 1's bases, Amendment 2's closing rule)", "",
         "Written by `draw.py` (same directory) from the Lean records in `lean/`; do not edit. `uv run python "
         f"{SR_REL}/draw/draw.py --check` reproduces this file, `plants.json`, `truth.json`, `coverage-check.md`, "
         "`order.txt` and `SHA256SUMS` byte for byte from them, with no Lean.", "",
         f"- Bases: the {len(book.bs)} usable texts of `bases/relabel-a1/labels.json` (sha256 `{LABELS_SHA}`), in "
         f"{len({b['cluster'] for b in book.bs})} draw clusters and {len({b['spec_file'] for b in book.bs})} spec files.",
         f"- Rules: `probe/v4/plant4.py` (final rules, from scratch), `probe/plant.py`, `probe/key.py`, pinned by RULES_SHA "
         f"`{RULES_SHA}` (checked before the run). Order: SEED_P = `{SEED_P}`, the hash keys in `draw.py`'s docstring "
         "(site id byte form chosen there before any Lean outcome); the full candidate order is `order.txt`.",
         f"- Lean: every reached site alone in its own batch; labels by `harness/equiv.run` at {N:,} heartbeats, "
         f"UNDECIDED / BATCH-FAILED repeated at {N2:,}; truth by `probe/v4/truth.py` at {N:,}, UNKNOWN-timeout repeated "
         f"at {N2:,}. Harness tree {meta_runs['harness_trees']}; {meta_runs['lean_versions']}; "
         f"clean-tree line(s): {meta_runs['clean']}; local changes under physverify/ lean/ harness/ at each run start: "
         f"{meta_runs['local']}. Lean calls: " + ", ".join(f"{k} {v}" for k, v in meta_runs["calls"].items())
         + f"; work-branch HEADs recorded as data in `lean/*.json` ({meta_runs['heads']} distinct; the merge rebases "
         "them, so this page does not print them).",
         f"- HARNESS_ERROR (section 15, counted over the plants and bases of the study from the relabel's 0, Amendment "
         f"1): bases 0, reached sites {len(he)}, so {len(he)} in total"
         + (" -- MORE THAN 2: the stop rule fired." if len(he) > 2 else "."),
         f"- Truth contradictions (direct Lean vs label-implied): {sum(r['harness_error'] != [] and any('contradiction' in w for w in r['harness_error']) for r in reached)}.",
         f"- Amendment 2 (closing rule): {sum(len(res['atoms'][a]['closed']) for a in ATOMS)} closed base(s), "
         f"{len(res['not_reached'])} site(s) not reached (`{CLOSED}`); {len(res['after_closing'])} Lean record(s) made "
         "for sites after a closing site stay in the records and are listed in section 7. Load control: "
         "`a2-control/CONTROL.md` (not a draw record).",
         f"- Machine and load: one VM with {MACHINE_CPUS} CPUs, Lean calls at `--jobs` "
         + ", ".join(str(j) for j in sorted({r['run']['jobs'] for k in KINDS for r in book.recs[k].values()}))
         + " (each record's run meta); no system load was recorded during the draw's runs.",
         f"- Records set aside: {len(set_aside())} Lean environment failures recorded as results, in "
         "`lean/set-aside/` (section 9); not read by the draw.",
         "", "## 1. Per atom", "",
         "m_a: draw clusters with an eligible site (`census/BASES-a1.md`); c_a: plantable sites at most 2 per base "
         "(= plants drawn; q_a = c_a). Reached: sites labelled and truth-probed. Strata among the drawn plants: S1 TRUE, "
         "S2 TRUE or UNKNOWN-exhausted (O, C, D), S3 every target of a confirmatory atom. Q-a is the anchor (section 5), "
         "drawn by the same procedure with plantable = a target (this draw's reading: the PREREG names no Q-a test; "
         "section 4 makes only targets targets).", "",
         "| atom | m_a | open | bases with a site | candidate sites | c_a | reached | drawn | passed over | S1 | S2 | S3 | "
         "spec files with a plant | draw clusters with a plant |", "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"
         "---:|---:|---:|"]
    for a in ATOMS:
        A = res["atoms"][a]
        ps = [p for p in plants if p["atom"] == a]
        rs = [r for r in reached if r["atom"] == a]
        L.append(f"| {a} | {book.m[a]} | {'yes' if book.m[a] >= GATE else 'no'} | {A['bases']} | {A['sites']} | {A['c']} "
                 f"| {len(rs)} | {len(ps)} | {len(rs) - len(ps)} | {sum('S1' in p['strata'] for p in ps)} | "
                 f"{sum('S2' in p['strata'] for p in ps)} | {sum('S3' in p['strata'] for p in ps)} | "
                 f"{len({p['spec_file'] for p in ps})} | {len({p['cluster'] for p in ps})} |")
    L += ["", f"Closed bases (Amendment 2; candidate sites above include the sites not reached):", "",
          "| atom | closed bases | clusters | units | sites not reached |", "|---|---:|---|---|---:|"]
    for a in ATOMS:
        cb = res["atoms"][a]["closed"]
        L.append(f"| {a} | {len(cb)} | {', '.join(sorted({v['cluster'] for v in cb.values()})) or '-'} | "
                 f"{'; '.join(sorted({esc(v['unit']) for v in cb.values()})) or '-'} | "
                 f"{sum(v['not_reached'] for v in cb.values())} |")
    s2 = [p for p in plants if "S2" in p["strata"]]
    L += ["", f"S2 (the confirmatory stratum) under K2: n = {len(s2)} plants (O {sum(p['atom'] == 'O' for p in s2)}, "
          f"C {sum(p['atom'] == 'C' for p in s2)}, D {sum(p['atom'] == 'D' for p in s2)}), over "
          f"{len({p['spec_file'] for p in s2})} spec files (effective n) and {len({p['cluster'] for p in s2})} draw "
          f"clusters; S1 (TRUE) {sum('S1' in p['strata'] for p in s2)} of them. The supply check is `SUPPLY.md`.", "",
          "Section 8 steps 2-4 (computed as written): open atoms " + ", ".join(res["alloc"]["open"]) + "; shortfall S = "
          f"{res['alloc']['S']}; draw per atom " + ", ".join(f"{a} {v}" for a, v in res["alloc"]["draw"].items())
          + f"; unplaced {res['alloc']['unplaced']}. Steps 3 and 4 moved no plant (asserted).", "",
          "Truth of the reached sites (direct Lean; UNKNOWN split):", "",
          "| atom | reached | " + " | ".join(TRUTHS) + " | of which no route | reached at 8M (label / truth) |",
          "|---|---:|" + "---:|" * len(TRUTHS) + "---:|---:|"]
    for a in ATOMS:
        rs = [r for r in reached if r["atom"] == a]
        L.append(f"| {a} | {len(rs)} | " + " | ".join(str(sum(r["truth"] == t for r in rs)) for t in TRUTHS)
                 + f" | {sum(r['route'] == 'no route stated' for r in rs)} | "
                 f"{sum(r['label_budget'] == N2 for r in rs)} / {sum(r['budget'] == N2 for r in rs)} |")
    L += ["", "Truth of the drawn plants:", "", "| atom | drawn | " + " | ".join(TRUTHS) + " |",
          "|---|---:|" + "---:|" * len(TRUTHS)]
    for a in ATOMS:
        ps = [p for p in plants if p["atom"] == a]
        L.append(f"| {a} | {len(ps)} | " + " | ".join(str(sum(p["truth"] == t for p in ps)) for t in TRUTHS) + " |")
    reasons = sorted({r["reason"] for r in reached if not r["plantable"]})
    L += ["", "Passed over, by reason (reached, not drawn: not plantable, or a plantable site past the base's second):",
          "", "| atom | " + " | ".join(esc(x) for x in reasons) + " | plantable, past K2 |",
          "|---|" + "---:|" * (len(reasons) + 1)]
    drawn_ids = {(p["atom"], p["base"], p["site_id"]) for p in plants}
    for a in ATOMS:
        rs = [r for r in reached if r["atom"] == a]
        L.append(f"| {a} | " + " | ".join(str(sum(r["reason"] == x and not r["plantable"] for r in rs)) for x in reasons)
                 + f" | {sum(r['plantable'] and (a, r['base'], r['site_id']) not in drawn_ids for r in rs)} |")
    L += ["", "Label categories of the reached sites:", "",
          "| atom | " + " | ".join(PV.CATS) + " |", "|---|" + "---:|" * len(PV.CATS)]
    for a in ATOMS:
        rs = [r for r in reached if r["atom"] == a]
        L.append(f"| {a} | " + " | ".join(str(sum(r["category"] == c for r in rs)) for c in PV.CATS) + " |")
    L += ["", "## 2. Amendment 1's reporting commitment (separate sub-rows; counts even when zero)", "",
          "(i) STRUCTURE_DIFFERS whose reason is a `Fin 1` bound-variable-type mismatch; (ii) N1 certificate failed on "
          "the plant while the base's N1 certificate passed (the base's record in `bases/relabel-a1/lean/<run>/equiv.json`). "
          "Over every reached (labelled) site, and among the drawn plants.", "",
          "| atom | (i) reached | (i) drawn | (ii) reached | (ii) drawn | plant N1 rewrite not certified (any base) |",
          "|---|---:|---:|---:|---:|---:|"]
    for a in ATOMS:
        rs = [r for r in reached if r["atom"] == a]
        ps = [p for p in plants if p["atom"] == a]
        L.append(f"| {a} | {sum(r['amendment1']['fin1_structure_differs'] for r in rs)} | "
                 f"{sum(p['amendment1']['fin1_structure_differs'] for p in ps)} | "
                 f"{sum(r['amendment1']['n1_failed_base_passed'] for r in rs)} | "
                 f"{sum(p['amendment1']['n1_failed_base_passed'] for p in ps)} | "
                 f"{sum(r['amendment1']['plant_n1_certificate'] is False for r in rs)} |")
    L += ["", "## 3. HARNESS_ERROR", ""]
    L += [f"- {r['atom']} {r['base']} ({r['cluster']}) `{esc(r['site_id'][:80])}`: {'; '.join(r['harness_error'])}; "
          f"obligations {json.dumps(r['obligations'], ensure_ascii=False, sort_keys=True)}" for r in he] or ["- none."]
    L += ["", "## 4. Spec files and draw clusters with a plant", ""]
    for a in ATOMS:
        ps = [p for p in plants if p["atom"] == a]
        L.append(f"- {a}: clusters " + (", ".join(sorted({p['cluster'] for p in ps}, key=lambda c: int(c[2:]))) or "-")
                 + "; spec files " + (", ".join(sorted({p['spec_file'] for p in ps})) or "-"))
    L += ["", "## 5. The plants", "",
          "`label (budget)`, `truth (budget, route)`, label-implied truth (grade), stratum. Slot / planted term by "
          "`probe/key.py` (section 11); the full rows are in `plants.json`.", "",
          "| id | round | cluster | base | rule | key slot | planted term | label (budget) | truth (budget, route) | "
          "label-implied | stratum |", "|---|---:|---|---|---|---|---|---|---|---|---|"]
    for p in plants:
        L.append(f"| {p['id']} | {p['round']} | {p['cluster']} | {p['base']} | {p['rule_arm']} | "
                 f"{p.get('slot', 'SiteError')} | `{esc(p.get('planted_term', p.get('site_error', ''))[:40])}` | "
                 f"{p['label']}{' ' + p['direction'] if p.get('direction') else ''} ({p['label_budget'] // 10**6}M) | "
                 f"{p['truth']} ({p['budget'] // 10**6}M, {esc(p['route'])[:50]}) | {p['label_implied_truth']} "
                 f"({p['label_implied_grade']}) | {p['stratum']} |")
    L += ["", "## 6. Every reached site, in draw order", "",
          "| atom | # | round | cluster | base | rule | site | label (budget) | truth (budget) | plantable / reason |",
          "|---|---:|---:|---|---|---|---|---|---|---|"]
    for r in reached:
        L.append(f"| {r['atom']} | {r['reach']} | {r['round']} | {r['cluster']} | {r['base']} | {r['rule_arm']} | "
                 f"`{esc(r['original_term'][:24])}` -> `{esc(r['planted_term_plant4'][:24])}` | {r['label']}"
                 f"{' ' + r['direction'] if r.get('direction') else ''} ({r['label_budget'] // 10**6}M) | "
                 f"{r['truth']} ({r['budget'] // 10**6}M) | {'drawn' if (r['atom'], r['base'], r['site_id']) in drawn_ids else 'passed over'}: {esc(r['reason'])} |")
    if res["unreached_lean"]:
        L += ["", f"Lean records of sites the draw did not reach: {len(res['unreached_lean'])} (listed, not used): "
              + ", ".join(res["unreached_lean"])]
    L += ["", "## 7. Amendment 2: closed bases, sites not reached, records after a closing site", "",
          f"A base is closed at the first site of its walk whose label call ended BatchFailed at leanrun's wall-clock "
          f"guard at {N2:,} heartbeats; that site is listed as usual (section 6), every later site of the base is "
          f"`{CLOSED}` (in `truth.json`, `not_reached`).", "",
          "| atom | base | cluster | unit | closing site / sites | closing entry key | sites not reached |",
          "|---|---|---|---|---:|---|---:|"]
    for a in ATOMS:
        for b, v in res["atoms"][a]["closed"].items():
            L.append(f"| {a} | {b} | {v['cluster']} | {esc(v['unit'])} | {v['closing_site']} / {v['sites']} | "
                     f"{v['closing_key']} | {v['not_reached']} |")
    L += ["", f"Lean records made for sites after a closing site ({len(res['after_closing'])}; kept, not used):", "",
          "| kind | entry key | atom | base | site | closing site | seconds | outcome |",
          "|---|---|---|---|---:|---:|---:|---|"]
    L += [f"| {x['kind']} | {x['key']} | {x['atom']} | {x['base']} | {x['site']} | {x['closing_site']} | "
          f"{x['seconds']} | {esc(x['outcome'])} |" for x in res["after_closing"]] or ["| - | | | | | | | |"]
    L += ["", "## 8. Run meta of the records", "", "| field | value | records |", "|---|---|---:|"]
    rs = [r for k in KINDS for r in book.recs[k].values()]
    for field, label in (("harness_tree", "harness tree"), ("lean_version", "`lean --version`"),
                         ("lean_toolchain", "lean-toolchain"),
                         ("local_changes", "local changes under physverify/ lean/ harness/ at the run start"),
                         ("clean_tree", "clean-tree line"), ("jobs", "--jobs")):
        cnt: dict = {}
        for r in rs:
            cnt[str(r["run"][field])] = cnt.get(str(r["run"][field]), 0) + 1
        for v, n in sorted(cnt.items()):
            L.append(f"| {label} | {esc(md_lean(v) if field == 'lean_version' else v)} | {n} |")
    heads: dict = {}
    for r in rs:
        heads[r["run"]["head"]] = heads.get(r["run"]["head"], 0) + 1
    L.append(f"| work-branch HEAD | {len(heads)} distinct (recorded as data in `lean/*.json`; the merge rebases them, "
             f"so this page does not print them) | {' / '.join(str(n) for n in sorted(heads.values(), reverse=True))} |")
    sa = set_aside()
    L += ["", "## 9. Records set aside", "",
          f"{len(sa)} records that a run wrote when Lean did not start (Lean environment failures recorded as results, "
          "not outcomes of Lean on the plant), moved out of the run cache before the run resumed and kept in "
          "`lean/set-aside/<kind>/`. The draw does not read them. Last column: whether `lean/<kind>.json` holds a "
          "record of the same call made later.", "",
          "| kind | entry key | start | seconds | batch failure | same call in the draw's records |",
          "|---|---|---|---:|---|---|"]
    L += [f"| {k} | {r['key']} | {r['run']['start']} | {r['run']['seconds']} | "
          f"{esc((r['out'].get('batch_failed') or 'none')[:90])} | "
          f"{'yes (' + book.recs[k][r['key']]['run']['start'] + ')' if r['key'] in book.recs[k] else 'no'} |"
          for k, r in sa]
    L.append("")
    return "\n".join(L)


def set_aside() -> list[tuple[str, dict]]:
    return [(f.parent.name, json.loads(f.read_text())) for f in sorted(SET_ASIDE.glob("*/*.json"))]


def md_lean(v: str) -> str:
    """`lean --version` as DRAW.md prints it. Its "commit <hex>" is the Lean toolchain's own build, and the history
    test reads "commit <hex>" in a .md as one of our commits, so the page says "toolchain build" (the records keep
    the line as Lean printed it)."""
    return v.replace(", commit ", ", toolchain build ")


def runs_summary(recs: dict) -> dict:
    rs = [r for kind in KINDS for r in recs[kind].values()]
    return {"harness_trees": ", ".join(sorted({r["run"]["harness_tree"] for r in rs})) or "-",
            "lean_versions": "; ".join(sorted({md_lean(r["run"]["lean_version"]) for r in rs})) or "-",
            "clean": "; ".join(sorted({r["run"]["clean_tree"] for r in rs})) or "-",
            "local": ", ".join(str(x) for x in sorted({r["run"]["local_changes"] for r in rs})) or "-",
            "calls": {k: len(recs[k]) for k in KINDS}, "heads": len({r["run"]["head"] for r in rs})}


def outputs(recs: dict, book: Book | None = None) -> dict[Path, str]:
    book = book or Book(recs)
    res = assemble(book)
    cov_md, _ = coverage_check(book, res)
    out = {OUT["order"]: render_order(book.ordr, book.bs), OUT["plants"]: dump(plants_doc(res)),
           OUT["truth"]: dump(truth_table(res)), OUT["report"]: render(book, res, runs_summary(recs)),
           OUT["coverage"]: cov_md}
    lean_files = sorted(LEAN / f"{k}.json" for k in KINDS)
    files = sorted([OUT["plants"], OUT["truth"], OUT["report"], OUT["coverage"], OUT["order"],
                    HERE / "draw.py"] + lean_files + sorted(SET_ASIDE.glob("*/*.json")))
    lines = []
    for f in files:
        b = out[f].encode() if f in out else f.read_bytes()
        lines.append(f"{hashlib.sha256(b).hexdigest()}  {f.relative_to(HERE)}")
    out[SUMS] = "\n".join(lines) + "\n"
    return out


def order_only() -> str:
    bs = bases()
    return render_order(order(bs, candidates(bs)), bs)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dry-run", action="store_true")
    g.add_argument("--order", action="store_true")
    g.add_argument("--run", action="store_true")
    g.add_argument("--assemble", action="store_true")
    g.add_argument("--check", action="store_true")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--hold", default="", help="comma-separated base ids whose Lean calls --run does not start")
    a = ap.parse_args(argv)
    if a.dry_run:
        sys.stdout.write(order_only())
        return 0
    if a.order:
        OUT["order"].write_text(order_only())
        print(f"wrote {OUT['order'].relative_to(ROOT)} sha256 {sha_file(OUT['order'])}")
        return 0
    if a.run:
        return run(a.jobs, tuple(x.strip() for x in a.hold.split(",") if x.strip()))
    if a.assemble:
        recs = load_cache()
        files = consolidate(recs)
        for p, s in files.items():
            p.write_text(s)
        book = Book(load_records())
        left = book.missing()
        print(f"Lean calls still needed: {len(left)}", flush=True)
        if left:
            print("\n".join(f"  {m[0]} {m[1]} ({m[2]} {m[3]})" for m in left))
            return 1
        for p, s in outputs(book.recs, book).items():
            p.write_text(s)
        print("wrote lean/*.json, " + ", ".join(p.name for p in OUT.values()) + ", SHA256SUMS")
        return 0
    want = {OUT["order"]: order_only()}
    if all((LEAN / f"{k}.json").is_file() for k in KINDS):
        want = outputs(load_records())
    bad = [p.relative_to(HERE).as_posix() for p, s in want.items() if not p.is_file() or p.read_text() != s]
    print("ok" if not bad else "differs: " + ", ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
