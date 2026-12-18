"""Usage: uv run python papers/scheme-claims/measure_lean.py collect | ingest RESULTS | registry |
       ingest-registry RESULTS | carry --from OLD_STORE [--accept-verdict-changes] | summary   [--store FILE]

A measured Lean run, stored in lean_measured_<commit>.json, one file per measured commit (the commit in
the name and the store's `commit` field; FILE defaults to the one for HEAD). The paper's Lean-label numbers
come from lean_measured_b2cafbe.json (PAPER_STORE), the run at the heldout pin; collected at 1d73a80, whose
Lean key is the same.

Every spec the paper's numbers draw on is run through the checker's own Lean path: `lean_cert.certify`
for the scheme specs (schemes/, our claims benchmark, the dev readings of the outside benchmark),
`variational.judge_file` for the update-map, variational and kernel files, and `reconstruction_lean.certify` for
the order specs of benchmark/reconstruction/ (kind "reconstruction": coefficient identities, whose label is not
"proven (Lean)"; the outside benchmark's reconstruction readings are not replayed). Nothing here states a theorem
or decides a label: inside `Replay`, `lean_backend.check_batch` is split into one file per theorem
(the real `check_batch` on a one-item list, so each theorem is attributed exactly as in a batch), and
`lean_backend._run`, the one place Lean is called, answers from the store. A theorem not in the store
is written to lean/build_certs/measure/jobs/<sha>.lean, the exact file the checker would compile.

    collect   run every spec; write the theorems not measured yet as jobs, and record the specs whose
              theorems are all measured (with their claims' labels). A spec already recorded with the
              same Lean key is skipped, so a crash only costs a restart.
    ingest    read a results directory of lean_run_jobs.sh (run on the Lean machine) into the store; the
              host is read from RESULTS/host.json (written on the Lean machine) when it is there
    registry  write lean/build_certs/measure/registry.lean: `#print axioms` of the Lean meaning theorem
              of every claim kind that has one (physverify/claimkinds.py), then of every theorem a check row
              cites (citation_theorems: the CITED names of physverify/schemes/lean_cite.CITING that lean/ declares)
    ingest-registry  read RESULTS/registry.{log,exit,time} of that file into the store: registry.theorems by claim
              kind, registry.citations by cited name ({theorem, axioms, status}); a cited row is VERIFIED only
              when its names are accepted there (physverify/schemes/lean_cite.py)
    carry --from OLD   write the store for HEAD from OLD without running Lean, when Lean would be given the very
              same files: see "Carrying a store forward" below
    summary   print the counts

Loop collect -> run the jobs on the Lean machine -> ingest until collect reports no pending theorem.
The status of a theorem: accepted (no error in it, `#print axioms` within propext, Classical.choice,
Quot.sound), rejected (an error inside the declaration, or any other axiom, e.g. sorryAx or
Lean.ofReduceBool), error (Lean failed outside the declaration: import, crash, out of memory) or
timeout (the per-theorem wall-clock limit; host-dependent).

Carrying a store forward. A store is tied to the code by its key (git tree ids of KEY_PATHS), so any edit under
those paths, a docstring included, leaves HEAD without a store. What Lean's answer depends on is narrower: the text
of each theorem file (imports, preamble, statement and proof, identified by its sha), the lean/ tree those files
import, the toolchain and the Mathlib rev. `carry --from OLD` runs the enumeration of `collect` at HEAD with Lean
answered from OLD, and
  - refuses, writing nothing and naming what differs, if a theorem file HEAD writes is not in OLD (a changed
    statement or proof, or a new theorem), if a theorem HEAD needs has no consistent measurement record in OLD (a
    status other than that of its last recorded attempt, or "accepted" beside a non-zero exit or a non-standard
    axiom), or if the lean/ tree, the toolchain, the Mathlib rev, the registry's `#print axioms` file or its list
    of cited theorems differ (a newly cited name is never carried).
    That case needs a real run (collect, the Lean machine, ingest);
  - refuses too, writing nothing, exit 1, when the theorem files agree but a claim's verdict (a check row's status)
    at HEAD differs from OLD's, or a spec's list of claims does (`verdict_changes`): each is listed. No Lean run is
    needed then, but a moved verdict is to be looked at; `--accept-verdict-changes` carries all the same and the
    differences stay recorded in the block. A difference of the guarantee alone (a reworded label) is no refusal;
  - otherwise writes lean_measured_key_<digest of HEAD's Lean key>.json (see "The name of a carried store"
    below): every theorem HEAD states with its ORIGINAL record (host, seconds,
    exit, axioms, attempts), the registry block, host, limits, runs and the `measured` date as they were, and a
    top-level `carried` block: the store it came from and that store's key, the commit of the run that measured the
    theorems (`measured_commit`), `theorems_rerun: 0`, and the chain of earlier carries if OLD was itself carried.
    Theorems of OLD that HEAD no longer states are dropped and counted. The claims' verdicts and labels per spec
    (and the check rows with a Lean note) are recomputed at HEAD (they are Python's); the differences from OLD
    are printed, per (verdict, guarantee) before -> after, and counted in the block.
What a carried store shows: at HEAD the checker hands Lean, for every spec counted, exactly the files that the
measured run compiled against the same lean/ tree, toolchain and Mathlib, and that run's recorded answers. What it
does not show: that Lean was run at HEAD (it was not; nothing was re-run, and the times, host and date are those of
the original run), or anything about a theorem whose text changed (then it refuses). `collect` and `ingest`
refuse to write into a carried store.

The name of a carried store. A store is carried on the branch that changes the code, and the merge gate rebases
that branch onto main before it is merged: the ids of its commits do not exist afterwards, so a file named after
one of them (and every number and test that repeats the name) points at nothing. What a rebase keeps is content,
and the store's key is content: the git tree ids of KEY_PATHS, the toolchain and the Mathlib rev. So `carry` names
its file after the key, lean_measured_key_<first 12 hex digits of the sha256 of the key>.json (`key_digest`,
`carried_path`), and the name is right at every commit whose key paths have those trees, before and after a
rebase. The `commit` and `file_commit` a carried store records are the HEAD it was carried at, informational and
possibly unreachable later, like the `commit` of a store collected on a branch; nothing may read them as a
commit of the history. The run that MEASURED the theorems is named as before (`measured_commit`,
`measured_store`): that commit and its store do not move. A store that `collect` writes keeps the name
lean_measured_<commit>.json, as do the carried stores already on main.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAPER_STORE = HERE / "lean_measured_b2cafbe.json"
WORK = ROOT / "lean" / "build_certs" / "measure"
# what a theorem's text and its fate depend on: the Lean project (toolchain and Mathlib rev included), the
# judges and planners that write the statements and proofs, and the checks whose witnesses the planners use
KEY_PATHS = ("lean", "physverify/lean_backend.py", "physverify/schemes", "physverify/tools", "physverify/variational.py",
             "physverify/kernel.py", "physverify/expr.py", "physverify/derivation.py", "physverify/reconstruction.py",
             "physverify/reconstruction_lean.py", "physverify/reconstruction_planner.py")
HOST = {"name": "lean-build", "machine": "GCP e2-standard-8", "cpus": 8, "ram_gb": 32}   # unless host.json says
LIMIT_S = 1200          # per theorem; the README's warm full pass is about 1 s per theorem
RETRY_S = 3600          # one retry, for the superbee TVD theorem only
STATUSES = ("accepted", "rejected", "error", "timeout")


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def lean_key(rev: str = "HEAD", paths: tuple = KEY_PATHS) -> dict:
    """Git object ids of `paths` (KEY_PATHS) at `rev`, with the Lean toolchain and the Mathlib rev spelled out."""
    manifest = json.loads(_git("show", f"{rev}:lean/lake-manifest.json"))
    mathlib = next(p["rev"] for p in manifest["packages"] if p["name"] == "mathlib")
    return {"lean_toolchain": _git("show", f"{rev}:lean/lean-toolchain"), "mathlib_rev": mathlib,
            "trees": {p: _git("rev-parse", f"{rev}:{p}") for p in paths}}


def commit_with_key(key: dict, rev: str = "HEAD", cap: int = 300) -> str | None:
    """The commit on `rev`'s first-parent history where the code a store measured (its key's trees) begins:
    the oldest commit of the run of commits whose key paths have exactly key["trees"], or None. The paths are
    the store's own (KEY_PATHS when it was collected; reconstruction's files joined later). A rebase keeps the
    trees of unchanged code, so a store collected on a branch is found again on main after the merge (its
    `commit` may then be unreachable; `file_commit` only names the file). Cheap: only the commits that touch
    those paths (at most `cap`) are compared, each with one rev-parse."""
    paths = tuple(key["trees"])
    for c in _git("log", "--first-parent", f"-n{cap}", "--format=%H", rev, "--", *paths).split():
        try:
            trees = dict(zip(paths, _git("rev-parse", *(f"{c}:{p}" for p in paths)).split()))
        except subprocess.CalledProcessError:       # a path not there yet: older than the store's code
            continue
        if trees == key["trees"]:
            return c if lean_key(c, paths) == key else None
    return None


def store_path(rev: str = "HEAD") -> Path:
    return HERE / f"lean_measured_{_git('rev-parse', '--short=7', rev)}.json"


def key_digest(key: dict) -> str:
    """12 hex digits that identify a Lean key (the sha256 of its canonical JSON): the same at every commit whose
    key paths, toolchain and Mathlib rev are the key's, whatever the commit ids are."""
    return hashlib.sha256(json.dumps(key, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:12]


def carried_path(key: dict) -> Path:
    """Where `carry` writes the store for a key: named after the key, not after a commit (module docstring, "The
    name of a carried store")."""
    return HERE / f"lean_measured_key_{key_digest(key)}.json"


def store_paths() -> list[Path]:
    return sorted(HERE.glob("lean_measured_*.json"))


def load_store(path: Path = PAPER_STORE) -> dict:
    return json.loads(path.read_text()) if path.is_file() else {"theorems": {}, "specs": {}}


def sha(src: str) -> str:
    return hashlib.sha256(src.encode()).hexdigest()[:20]


# ---------------------------------------------------------------- answering Lean from the store

class Replay:
    """`with Replay(store) as rp:` the checker's Lean calls are answered from store["theorems"]: one file
    per theorem, keyed by the sha of its text. rp.pending collects the files not measured yet (answered as
    failed, so nothing is upgraded on them); rp.used lists (theorem name, sha) in call order."""

    def __init__(self, store: dict):
        self.theorems, self.pending, self.used, self.call = store["theorems"], {}, [], None

    def __enter__(self):
        from physverify import lean_backend as lb
        self.lb, self.saved = lb, (lb.check_batch, lb.check, lb._run)
        batch, check = lb.check_batch, lb.check

        def split(items, **kw):
            out = {}
            for it in items:
                self.call = {"via": "check_batch", "item": list(it), "kw": {k: v for k, v in kw.items() if k != "timeout"}}
                out.update(batch([it], **kw))
            return out

        def single(statement, proof, **kw):
            self.call = {"via": "check", "item": [statement, proof], "kw": {k: v for k, v in kw.items() if k != "timeout"}}
            return check(statement, proof, **kw)

        def run(src, timeout):
            h = sha(src)
            self.used.append((re.search(r"^theorem (\w+) :", src, re.M)[1], h))
            t = self.theorems.get(h)
            if t is None:
                self.pending[h] = (src, self.call)
                return False, "not measured"
            return (False, "timeout") if t["status"] == "timeout" else (t["exit"] == 0, t["log"])

        lb.check_batch, lb.check, lb._run = split, single, run
        return self

    def __exit__(self, *exc):
        self.lb.check_batch, self.lb.check, self.lb._run = self.saved


# ---------------------------------------------------------------- the specs the paper counts

def _scheme_claims(pairs) -> list:
    return [{"claim": v["claim"], "verdict": v["verdict"], "guarantee": v["guarantee"],
             **({"lean_check": v["lean_check"]} if "lean_check" in v else {})} for _, rep in pairs for v in rep["claims"]]


def _scheme_checks(pairs) -> list:
    return [{"check": r["check"], "status": r["status"], "guarantee": r.get("guarantee", ""),
             **({"lean": r["lean"]} if "lean" in r else {})} for _, rep in pairs for r in rep["checks"] if "lean" in r]


# The hand-written scheme rows that rows generated from specs/burgers.json replaced (deleted 2026-12-17; the same
# bytes). Measured stores and records name these units by the old path, so the old path stays the unit's id and the
# spec is read from the generated file. The one map, with the hand files' sha256, is physverify/spec/replaced.py.
from physverify.spec.replaced import REPLACED  # noqa: E402


def old_name(text: str) -> str:
    """`text` with each generated path of REPLACED written as the path it replaced (the unit ids)."""
    for old, new in REPLACED.items():
        text = text.replace(new, old)
    return text


def scheme_units() -> list[tuple[str, Path]]:
    """(id, file) of the example scheme rows: schemes/*.json, then schemes/*/*.json, the REPLACED rows under their
    old ids, in the order of the ids."""
    S = ROOT / "schemes"
    ids = [str(p.relative_to(ROOT)) for p in S.glob("*.json")] + [str(p.relative_to(ROOT)) for p in S.glob("*/*.json")]
    ids = sorted(ids + list(REPLACED), key=lambda u: (u.count("/"), Path(u).parts))
    return [(u, ROOT / REPLACED.get(u, u)) for u in ids]


def class_paths() -> list[Path]:
    """The class specs: benchmark/classes, and the one class spec each outside benchmark reads its 'monotone
    flux => TVD' sentences with (post hoc in v1 and v2; the v3 spec is the one behind its instance-level match)."""
    B = ROOT / "benchmark"
    return sorted((B / "classes").glob("*.json")) + [B / "outside" / "posthoc_tvd" / "monotone-flux-class.json",
                                                    B / "outside_v2" / "posthoc_tvd" / "monotone-flux-class.json",
                                                    B / "outside_v3" / "specs" / "three-point-monotone-flux-class.json"]


def _groups(data: dict, components) -> dict:
    groups: dict = {}
    for c in components(data):
        if "unformalized" not in c:
            key = old_name(json.dumps([c["spec"], c.get("override", {})], sort_keys=True))
            groups.setdefault(key, (c, []))[1].append(c["claim"])
    return groups


def bench_specs(base: Path, data: dict, components) -> list[tuple[str, dict]]:
    """(id, spec) per (spec, override) group of a benchmark's readings, as bench.run checks them."""
    from physverify import reconstruction
    from physverify.schemes import bench
    out = []
    for key, (c, names) in _groups(data, components).items():
        if c["claim"] in reconstruction.CLAIMS:
            continue                       # checked in Python only: no Lean statement
        out.append((key, bench._spec(base, c["spec"], c.get("override", {}), list(dict.fromkeys(names)))))
    return out


def run_dev():
    import importlib.util
    spec = importlib.util.spec_from_file_location("run_dev", ROOT / "benchmark" / "outside" / "run_dev.py")
    rd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rd)
    return rd


def units() -> list[tuple[str, str, object]]:
    """(id, kind, thunk) for every spec the paper counts; thunk() runs the checker's Lean path and returns
    what it decided (claims with their guarantees)."""
    from physverify import schemes
    from physverify.schemes import bench, lean_cert
    out = []

    def scheme(spec):
        def go():
            pairs = [(spec, schemes.check(spec))]
            lean_cert.certify(pairs)
            return {"claims": _scheme_claims(pairs), "checks": _scheme_checks(pairs)}
        return go

    for uid, p in scheme_units():
        out.append((uid, "schemes", scheme(schemes.load(p))))
    B = ROOT / "benchmark" / "scheme-claims"
    for key, spec in bench_specs(B, json.loads((B / "claims.json").read_text()), bench.components):
        out.append((f"benchmark/scheme-claims {key}", "bench", scheme(spec)))
    rd = run_dev()
    for key, spec in bench_specs(rd.SPECS, rd.load(), rd.components):
        out.append((f"benchmark/outside {key}", "outside", scheme(spec)))

    # the class specs (no scheme: the flux or the limiter is a variable). tvd_monotone_class VERIFIED is replayed
    # (lean_cert.class_obligations); the limiter class and the refuted specs state no theorem
    for p in class_paths():
        out.append((str(p.relative_to(ROOT)), "classes", scheme(schemes.load(p))))

    def judged(path):
        def go():
            from physverify.variational import guarantee, judge_file, load
            I = load(path)
            return {"claims": [{"claim": r.claim, "kind": c.kind, "verdict": r.verdict, "guarantee": guarantee(c, r),
                                "attempts": r.attempts} for c, r in zip(I.claims, judge_file(I))]}
        return go

    for d in ("variational", "kernels"):
        for p in sorted((ROOT / "benchmark" / d).glob("*.json")):
            out.append((str(p.relative_to(ROOT)), d, judged(p)))

    def recon(path):
        def go():
            from physverify import reconstruction, reconstruction_lean
            spec = json.loads(path.read_text())
            results = reconstruction.check(spec)["claims"]
            reconstruction_lean.certify([(spec, results)])
            return {"claims": [{k: r[k] for k in ("claim", "verdict", "guarantee", "lean") if k in r} for r in results]}
        return go

    # the order claims (reconstruction_order_p): coefficient identities, physverify/reconstruction_lean.py
    for p in sorted((ROOT / "benchmark" / "reconstruction").glob("*.json")):
        out.append((str(p.relative_to(ROOT)), "reconstruction", recon(p)))
    return out


# ---------------------------------------------------------------- collect / ingest

def collect(path: Path, only: str | None = None) -> int:
    store, key, commit = load_store(path), lean_key(), _git("rev-parse", "HEAD")
    jobs = WORK / "jobs"
    jobs.mkdir(parents=True, exist_ok=True)
    pending, done, skipped = {}, 0, 0
    for uid, kind, go in units():
        if only and only not in uid:
            continue
        rec = store["specs"].get(uid)
        if rec and rec["key"] == key and all(h in store["theorems"] for _, h in rec["theorems"]):
            skipped += 1
            continue
        t = time.time()
        with Replay(store) as rp:
            decided = go()
        print(f"{uid}: {len(rp.used)} theorems, {len(rp.pending)} pending ({time.time() - t:.0f} s)", flush=True)
        if rp.pending:
            pending.update(rp.pending)
            continue
        th = [store["theorems"][h] for _, h in rp.used]
        store["specs"][uid] = {"kind": kind, "commit": commit, "key": key, "theorems": rp.used,
                               "lean_wall_s": round(sum(x["seconds"] for x in th), 1),
                               "statuses": {s: sum(x["status"] == s for x in th) for s in STATUSES if any(x["status"] == s for x in th)},
                               **decided}
        done += 1
    for h, (src, call) in pending.items():
        (jobs / f"{h}.lean").write_text(src)
        (jobs / f"{h}.json").write_text(json.dumps(call, ensure_ascii=False))
    _write(store, path, collected=True)
    print(f"recorded {done}, skipped {skipped} (already recorded with this key); {len(pending)} theorems pending "
          f"in {jobs}" if pending else f"recorded {done}, skipped {skipped}; nothing pending")
    return len(pending)


def classify(src: str, call: dict, exit_code: int, log: str) -> dict:
    """Status of one theorem file from Lean's exit code and output. Acceptance is decided by the checker's
    own function (`check_batch` or `check`, whichever wrote the file), fed this output; the rest only
    tells a rejection (an error inside the declaration, or an axiom beyond the standard three) from an
    error outside it."""
    from physverify import lean_backend as lb
    if exit_code in (124, 137):
        return {"status": "timeout", "axioms": []}
    seen, saved = [], lb._run
    lb._run = lambda s, t: seen.append(s) or (exit_code == 0, log)
    try:
        if call["via"] == "check_batch":
            r = lb.check_batch([tuple(call["item"])], **call["kw"])[call["item"][0]]
        else:
            r = lb.check(*call["item"], **call["kw"])
    finally:
        lb._run = saved
    if seen != [src]:
        raise ValueError("the checker would not write this file from the recorded call")
    name = re.search(r"^theorem (\w+) :", src, re.M)[1]
    start = src[:src.index(f"theorem {name} :")].count("\n") + 1
    errors = [int(x[1]) for x in re.finditer(r":(\d+):\d+: error", log)]
    axioms = lb._axioms(name, log)
    if r.ok:
        status = "accepted"
    elif any(x >= start for x in errors) or (not errors and axioms is not None and not axioms <= lb.STD_AXIOMS):
        status = "rejected"
    else:
        status = "error"
    return {"status": status, "axioms": sorted(axioms or [])}


def _kept(log: str) -> str:
    """The lines of Lean's output that decide a theorem's fate (error positions and the axiom report)."""
    return "\n".join(x for x in log.splitlines() if re.search(r":\d+:\d+: error|depends on axioms|does not depend on any axioms", x))


def _host(results: Path, store: dict) -> dict:
    """The Lean machine as RESULTS/host.json records it (written there by the run), else the store's or HOST."""
    f = results / "host.json"
    return json.loads(f.read_text()) if f.is_file() else store.get("host", HOST)


def ingest(results: Path, path: Path, retry: bool = False, parallel: int = 6) -> None:
    store = load_store(path)
    host = store["host"] = _host(results, store)
    jobs, n = WORK / "jobs", 0
    for ex in sorted(results.glob("*.exit")):
        h = ex.stem
        if h == "registry":            # registry.lean's run, read by ingest-registry
            continue
        old = store["theorems"].get(h)
        if old and not retry:
            continue
        src = (jobs / f"{h}.lean").read_text()
        call = json.loads((jobs / f"{h}.json").read_text())
        code = int(ex.read_text().strip())
        log = (results / f"{h}.log").read_text(errors="replace")
        wall, rss = (results / f"{h}.time").read_text().split()[-2:]
        limit = int((results / "limit").read_text()) if (results / "limit").is_file() else LIMIT_S
        c = classify(src, call, code, log)
        att = {"status": c["status"], "seconds": float(wall), "limit_s": limit}
        rec = {"name": re.search(r"^theorem (\w+) :", src, re.M)[1], **c, "exit": code, "seconds": float(wall),
               "peak_rss_mb": round(int(rss) / 1024), "limit_s": limit, "host": host["name"], "log": _kept(log),
               "attempts": (old or {}).get("attempts", []) + [att]}
        if c["status"] != "accepted":
            first = re.search(r"^.*:\d+:\d+: error.*$", log, re.M)
            rec["message"] = (log[first.start():] if first else log)[:6000]
        store["theorems"][h] = rec
        n += 1
    # the wall-clock of the run (several starts if it was resumed), as lean_run_jobs.sh stamps it
    stamps = lambda kind: sorted(int(p.read_text()) for p in results.glob(f"run.{kind}.*"))
    store.setdefault("runs", {})[results.name] = {
        "host": host["name"], "parallel": parallel, "starts": stamps("start"), "ends": stamps("end"),
        "theorems": len([p for p in results.glob("*.exit") if p.stem != "registry"])}
    _write(store, path)
    print(f"ingested {n} theorems from {results}")


# ---------------------------------------------------------------- the registry's meaning theorems

def _full_names(text: str) -> dict[str, str]:
    """name as written after `theorem` -> its full name, from the file's namespace/section/end nesting."""
    frames, out = [], {}
    for line in text.splitlines():
        if m := re.match(r"(?:noncomputable )?(namespace|section)\b ?(\S*)", line):
            frames.append((m[1], m[2]))
        elif m := re.match(r"end\b ?(\S*)", line):
            if frames and frames[-1][1] == m[1]:
                frames.pop()
        elif m := re.match(r"theorem (\S+)\s", line):
            out[m[1]] = ".".join([n for k, n in frames if k == "namespace"] + [m[1]])
    return out


def meaning_theorems() -> dict[str, str]:
    """Claim kind -> the full Lean name of its meaning theorem (physverify/claimkinds.py, `meaning`)."""
    from physverify.claimkinds import KINDS
    names: dict = {}
    for p in sorted((ROOT / "lean" / "PhysVerify").rglob("*.lean")):
        for short, full in _full_names(p.read_text()).items():
            names.setdefault(short, []).append(full)
    out = {}
    for kind, k in KINDS.items():
        if k["meaning"]:
            (full,) = names[k["meaning"]]     # one theorem by that name, as test_claimkinds asserts it exists
            out[kind] = full
    return out


def citation_theorems() -> dict[str, str]:
    """Cited name -> its full Lean name, for every name a check row may cite (lean_cite.cited_names(), the CITED
    tuples of the citing modules) that lean/PhysVerify declares; a name no file declares yet is left out (its row
    stays UNKNOWN). Read with lean_cite.declarations, which, unlike _full_names, also reads `lemma` and indented or
    prefixed declarations. A name declared under more than one full name is an error, never a pick."""
    from physverify.schemes import lean_cite
    names: dict = {}
    for p in sorted((ROOT / "lean" / "PhysVerify").rglob("*.lean")):
        for short, fulls in lean_cite.declarations(p.read_text()).items():
            names.setdefault(short, []).extend(fulls)
    out = {}
    for short in lean_cite.cited_names():
        fulls = sorted(set(names.get(short, [])))
        if len(fulls) > 1:
            raise ValueError(f"cited Lean name {short} is declared as {', '.join(fulls)}: cite one full name")
        if fulls:
            out[short] = fulls[0]
    return out


def _registry_text(names) -> str:
    return "import PhysVerify\n" + "".join(f"#print axioms {n}\n" for n in names)


def registry_source() -> str:
    """registry.lean: the meaning theorems (in claim-kind order), then the cited theorems not already among them."""
    meaning = list(meaning_theorems().values())
    return _registry_text(meaning + [n for n in citation_theorems().values() if n not in meaning])


def _axiom_status(name: str, log: str) -> dict:
    from physverify import lean_backend as lb
    ax = lb._axioms(name, log)
    return {"theorem": name, "axioms": sorted(ax or []),
            "status": "error" if ax is None else "accepted" if ax <= lb.STD_AXIOMS else "rejected"}


def ingest_registry(results: Path, path: Path) -> None:
    """The axioms of each meaning theorem and each cited theorem, from Lean's output on registry.lean: accepted if
    only the standard three, rejected if any other (sorryAx included), error if Lean printed nothing for it.
    Meaning theorems go to registry.theorems (by claim kind), cited ones to registry.citations (by the short name
    the hooks cite, physverify/schemes/lean_cite.py)."""
    store, log = load_store(path), (results / "registry.log").read_text(errors="replace")
    if (results / "registry.lean").read_text() != registry_source():
        raise ValueError("registry.lean on the Lean machine is not what `registry` writes now")
    reg = {kind: _axiom_status(name, log) for kind, name in meaning_theorems().items()}
    cit = {short: _axiom_status(name, log) for short, name in citation_theorems().items()}
    wall, rss = (results / "registry.time").read_text().split()[-2:]
    store["registry"] = {"exit": int((results / "registry.exit").read_text().strip()), "seconds": float(wall),
                         "peak_rss_mb": round(int(rss) / 1024), "host": _host(results, store)["name"],
                         "theorems": reg, "citations": cit}
    _write(store, path)
    print(json.dumps({k: v["status"] for k, v in {**reg, **cit}.items()}, indent=1))


def structure_problems(store: dict, name: str) -> list[str]:
    """What is wrong with a store as a record, measured or carried (no git, no Lean): it is named after its
    `file_commit`, or, a carried store only, after its key (`carried_path`); every spec has the store's key, it
    names its host, every theorem a spec uses is there with a
    status measured on that host, an accepted one with exit 0 and the standard axioms only. A carried store also
    says so consistently: no theorem re-run, the last link of its chain is the store it came from, and the chain
    starts at the store that was measured."""
    from physverify.lean_backend import STD_AXIOMS
    out = []
    names = [f"lean_measured_{store['file_commit'][:7]}.json"] + (
        [carried_path(store["key"]).name] if "carried" in store else [])
    if name not in names:
        out.append(f"named {name}, file_commit {store['file_commit'][:7]}"
                   + (f", key {key_digest(store['key'])}" if "carried" in store else ""))
    if not all(s["key"] == store["key"] for s in store["specs"].values()):
        out.append("a spec has another key than the store")
    if not {"name", "machine", "cpus", "ram_gb"} <= set(store["host"]):
        out.append("host fields missing")
    used = {h for s in store["specs"].values() for _, h in s["theorems"]}
    out += [f"theorem {h} is used by a spec and not in the store" for h in sorted(used - set(store["theorems"]))]
    for h in sorted(used & set(store["theorems"])):
        t = store["theorems"][h]
        if t["status"] not in STATUSES or t["host"] != store["host"]["name"]:
            out.append(f"{t['name']} ({h}): status {t['status']!r} on host {t['host']!r}")
        elif t["status"] == "accepted" and (t["exit"] != 0 or not set(t["axioms"]) <= STD_AXIOMS):
            out.append(f"{t['name']} ({h}): accepted beside a non-zero exit or a non-standard axiom")
    for short, t in store.get("registry", {}).get("citations", {}).items():
        if t.get("status") not in ("accepted", "rejected", "error") or not isinstance(t.get("axioms"), list):
            out.append(f"registry citation {short}: status {t.get('status')!r}, axioms {t.get('axioms')!r}")
        elif t["status"] == "accepted" and not set(t["axioms"]) <= STD_AXIOMS:
            out.append(f"registry citation {short}: accepted beside a non-standard axiom")
    if "carried" in store:
        c = store["carried"]
        if c["theorems_rerun"] != 0 or not c["chain"] or c["chain"][-1]["from"] != c["from"] \
                or c["chain"][0]["from"] != c["measured_store"] or c["to_commit"] != store["commit"] \
                or c["measured_store"] != f"lean_measured_{c['measured_commit'][:7]}.json":
            out.append("the carried block is not what carry writes")
        if set(store["theorems"]) != used:
            out.append("a carried store holds a theorem no spec uses")
    return out


# ---------------------------------------------------------------- carrying a store forward (no Lean run)

def record_problem(t: dict) -> str | None:
    """Why a theorem's record is not a consistent measurement (None if it is): `ingest` writes the status of the
    last attempt, and "accepted" only for exit 0 with the standard axioms."""
    from physverify.lean_backend import STD_AXIOMS
    missing = [k for k in ("name", "status", "axioms", "exit", "seconds", "host", "attempts") if k not in t]
    if missing:
        return f"no {', '.join(missing)} in its record"
    if t["status"] not in STATUSES:
        return f"status {t['status']!r}"
    if not t["attempts"] or t["attempts"][-1]["status"] != t["status"]:
        return f"status {t['status']!r} is not that of its last measured attempt"
    if t["status"] == "accepted" and (t["exit"] != 0 or not set(t["axioms"]) <= STD_AXIOMS):
        return "accepted beside a non-zero exit or a non-standard axiom"
    return None


def claims_diff(old: dict, new: dict, rows: str = "claims") -> list[tuple]:
    """(spec, claim, (verdict, guarantee) in old or None, the same in new or None) wherever the two stores'
    specs record a different verdict or guarantee for a claim (matched by position within the spec). With
    rows="checks": the same for the check rows a spec records (those with a Lean note), (status, guarantee)."""
    name, verdict = ("claim", "verdict") if rows == "claims" else ("check", "status")
    pair = lambda c: c and (c[verdict], c["guarantee"])
    out = []
    for uid in dict.fromkeys([*old["specs"], *new["specs"]]):
        a, b = (s["specs"].get(uid, {}).get(rows, []) for s in (old, new))
        for i in range(max(len(a), len(b))):
            x, y = (c[i] if i < len(c) else None for c in (a, b))
            if x is None or y is None or x[name] != y[name] or pair(x) != pair(y):
                out.append((uid, (x or y)[name], pair(x), pair(y)))
    return out


def verdict_changes(old: dict, new: dict) -> list[tuple]:
    """(rows, spec, claim, old (verdict, guarantee) or None, new or None) wherever a claim's verdict (a check row's
    status) differs between the two stores or the list of claims (check rows) of a spec does: a row on one side
    only, another claim at the same position, a spec with rows that the other store does not have. A difference
    of the guarantee alone (a reworded label) is not one. `carry` refuses on these unless told to accept them:
    carrying is for the same answers under another commit id, and a moved verdict is a change to look at."""
    out = []
    for rows, name, verdict in (("claims", "claim", "verdict"), ("checks", "check", "status")):
        for uid in dict.fromkeys([*old["specs"], *new["specs"]]):
            a, b = (s["specs"].get(uid, {}).get(rows, []) for s in (old, new))
            for i in range(max(len(a), len(b))):
                x, y = (c[i] if i < len(c) else None for c in (a, b))
                if x is None or y is None or x[name] != y[name] or x[verdict] != y[verdict]:
                    said = (x or y)[name] if not (x and y) or x[name] == y[name] else f"{x[name]} -> {y[name]}"
                    out.append((rows, uid, said, x and (x[verdict], x["guarantee"]), y and (y[verdict], y["guarantee"])))
    return out


def only_exact_label_reworded(a, b) -> bool:
    """Is (verdict, guarantee) a -> b the same verdict with the exact-Python label under its earlier and its
    current wording (checks.is_exact_label) and the same caveats?"""
    from physverify.schemes import checks, claims
    return bool(a and b and a[0] == b[0] and checks.is_exact_label(a[1]) and checks.is_exact_label(b[1])
                and claims.caveats(a[1]) == claims.caveats(b[1]))


def carry_store(old: dict, old_name: str, key: dict, commit: str, unit_list: list, registry_now: dict,
                today: str, citations_now: dict) -> tuple[dict | None, list[str]]:
    """(the store for `commit` carried from `old`, []) or (None, what differs). `unit_list` is `units()` at
    that commit, `key` its Lean key, `registry_now` its `meaning_theorems()`, `citations_now` its
    `citation_theorems()`: a cited name the old registry did not print (or prints under another full name) needs
    a real run, never a carry. Nothing is written here."""
    problems = []
    for what, a, b in (("Lean toolchain", old["key"]["lean_toolchain"], key["lean_toolchain"]),
                       ("Mathlib rev", old["key"]["mathlib_rev"], key["mathlib_rev"]),
                       ("lean/ tree", old["key"]["trees"].get("lean"), key["trees"].get("lean"))):
        if a != b:
            problems.append(f"{what}: {a} in {old_name}, {b} now")
    reg_old = {k: t["theorem"] for k, t in old.get("registry", {}).get("theorems", {}).items()}
    if reg_old != dict(registry_now) or _registry_text(reg_old.values()) != _registry_text(registry_now.values()):
        names = ", ".join(f"{k}: {reg_old.get(k, 'absent')} in {old_name}, {registry_now.get(k, 'absent')} now"
                          for k in sorted(set(reg_old) | set(registry_now)) if reg_old.get(k) != registry_now.get(k))
        problems.append("registry (#print axioms of the meaning theorems): " + (names or "the order of the kinds differs"))
    cit_old = {k: t["theorem"] for k, t in old.get("registry", {}).get("citations", {}).items()}
    if cit_old != dict(citations_now):
        names = ", ".join(f"{k}: {cit_old.get(k, 'absent')} in {old_name}, {citations_now.get(k, 'absent')} now"
                          for k in sorted(set(cit_old) | set(citations_now)) if cit_old.get(k) != citations_now.get(k))
        problems.append("registry citations (#print axioms of the cited theorems): " + names)
    specs, used = {}, {}
    for uid, kind, go in unit_list:
        with Replay(old) as rp:
            decided = go()
        was = dict(old["specs"].get(uid, {}).get("theorems", []))
        for name, h in rp.used:
            if h in rp.pending:
                problems.append(f"{uid}: theorem {name} ({h}) is not in {old_name}"
                                + (f" (there {name} is {was[name]}: the text changed)" if name in was else
                                   " (no theorem of that name for this spec there)"))
            elif why := record_problem(old["theorems"][h]):
                problems.append(f"{uid}: theorem {name} ({h}): {why}")
            else:
                used[h] = old["theorems"][h]
        th = [old["theorems"][h] for _, h in rp.used if h in old["theorems"]]
        specs[uid] = {"kind": kind, "commit": commit, "key": key, "theorems": [list(x) for x in rp.used],
                      "lean_wall_s": round(sum(x.get("seconds", 0) for x in th), 1),
                      "statuses": {s: sum(x.get("status") == s for x in th) for s in STATUSES
                                   if any(x.get("status") == s for x in th)},
                      **decided}
    if problems:
        return None, problems
    was_used = {h for s in old["specs"].values() for _, h in s["theorems"]}
    before = old.get("carried", {})
    link = {"from": old_name, "from_commit": old["commit"], "from_key": old["key"], "to_commit": commit,
            "date": today, "theorems_carried": len(used), "theorems_dropped": len(was_used - set(used)),
            "specs_dropped": sorted(set(old["specs"]) - set(specs)), "specs_new": sorted(set(specs) - set(old["specs"]))}
    new = {k: old[k] for k in ("measured", "host", "limits", "runs", "registry") if k in old}
    new.update(commit=commit, file_commit=commit, key=key, specs=specs, theorems=used)
    def counted(rows: str) -> list:
        changed: dict = {}
        for _, _, a, b in claims_diff(old, new, rows):
            k = json.dumps([a, b], ensure_ascii=False)
            changed[k] = changed.get(k, 0) + 1
        return [{"from": json.loads(k)[0], "to": json.loads(k)[1], "count": n,
                 "only_exact_label_reworded": only_exact_label_reworded(*json.loads(k))} for k, n in changed.items()]
    dropped = link["theorems_dropped"]
    new["carried"] = {
        **link, "measured_commit": before.get("measured_commit", old["file_commit"]),
        "measured_store": before.get("measured_store", old_name), "theorems_rerun": 0,
        "note": "theorem texts identical; not re-run" + (f"; {dropped} theorems of {old_name} no longer stated, dropped"
                                                          if dropped else ""),
        "claims_changed": counted("claims"), "checks_changed": counted("checks"),
        "chain": before.get("chain", []) + [link]}
    new["summary"] = summary(new)
    return new, []


def carry(old_path: Path, path: Path, accept_verdict_changes: bool = False) -> bool:
    """`carry --from OLD`: write the store for HEAD at `path` (the command line gives `carried_path` of HEAD's
    key unless --store names a file), or print what differs and write nothing. A verdict (or a list of claims)
    that differs from OLD is a refusal too, unless `accept_verdict_changes`."""
    old = load_store(old_path)
    if "key" not in old:
        raise SystemExit(f"{old_path}: not a measured store")
    new, problems = carry_store(old, old_path.name, lean_key(), _git("rev-parse", "HEAD"), units(),
                                meaning_theorems(), datetime.date.today().isoformat(), citation_theorems())
    if new is None:
        print(f"NOT carried: {len(problems)} differences from {old_path.name}; nothing written. These need a real "
              "run (collect, the Lean machine, ingest):")
        print("\n".join("  " + x for x in problems))
        return False
    moved = verdict_changes(old, new)
    for rows, what in (("claims", "verdict"), ("checks", "status")):
        diff = claims_diff(old, new, rows)
        print(f"{rows} whose {what} or guarantee differs from {old_path.name}: {len(diff)}")
        for c in new["carried"][f"{rows}_changed"]:
            print(f"  {c['count']:4d} x  {c['from']} -> {c['to']}"
                  + ("   (the exact label reworded, nothing else)" if c["only_exact_label_reworded"] else ""))
        for r, uid, claim, a, b in moved:
            if r == rows:
                print(f"  {what.upper()} OR LIST OF {rows.upper()} DIFFERS  {uid}  {claim}: {a} -> {b}")
    if moved and not accept_verdict_changes:
        print(f"NOT carried: {len(moved)} verdicts or lists of claims differ from {old_path.name} (listed above); "
              "nothing written. The theorem files are the same, so this needs no Lean run, but a verdict that moved "
              "is to be looked at first. To carry all the same: --accept-verdict-changes (the differences are then "
              "recorded in the store's `carried` block).")
        return False
    _dump(new, path)
    c = new["carried"]
    print(f"carried {c['theorems_carried']} theorems ({c['theorems_dropped']} dropped, 0 re-run) for {len(new['specs'])} "
          f"specs from {old_path.name} to {path.name}; measured at {c['measured_commit'][:7]} on {new['measured']}"
          + (f"; {len(moved)} verdict differences accepted (--accept-verdict-changes)" if moved else ""))
    return True


def summary(store: dict) -> dict:
    used = {h for s in store["specs"].values() for _, h in s["theorems"]}
    th = {h: store["theorems"][h] for h in used}
    out = {"specs": len(store["specs"]), "theorems": len(th),
           **{s: sum(t["status"] == s for t in th.values()) for s in STATUSES},
           "lean seconds (sum over theorems)": round(sum(t["seconds"] for t in th.values())),
           "by kind": {k: sum(s["kind"] == k for s in store["specs"].values())
                       for k in dict.fromkeys(s["kind"] for s in store["specs"].values())}}
    out["not accepted"] = {t["name"]: t["status"] for t in th.values() if t["status"] != "accepted"}
    if "carried" in store:        # no Lean run of its own: say whose records these are
        c = store["carried"]
        out["carried, not re-run"] = {"from": c["from"], "measured at commit": c["measured_commit"][:7],
                                      "theorems re-run": c["theorems_rerun"]}
    return out


def _write(store: dict, path: Path, collected: bool = False) -> None:
    """Save the store; `collected`: the commit and Lean key are those of this collect run. `file_commit` is
    the commit the file is named after, informational: `commit` unless set by hand (b2cafbe, fee9d14: see
    file_commit_note there). What ties a store to the code is its key's trees (`commit_with_key`)."""
    if "carried" in store:
        raise SystemExit(f"{path.name} is a carried store (from {store['carried']['from']}): it records no run of its "
                         "own and is not measured into; collect into a new store")
    if collected or "commit" not in store:
        store["commit"], store["key"] = _git("rev-parse", "HEAD"), lean_key()
    store.setdefault("file_commit", store["commit"])
    store.setdefault("host", HOST)
    store["measured"] = datetime.date.today().isoformat()
    store["limits"] = {"per_theorem_s": LIMIT_S, "retry_s": RETRY_S}
    store["summary"] = summary(store)
    store.setdefault("runs", {})
    _dump(store, path)


def _dump(store: dict, path: Path) -> None:
    order = ["commit", "file_commit", "file_commit_note", "carried", "measured", "key", "host", "limits", "summary",
             "runs", "registry", "specs", "theorems"]
    path.write_text(json.dumps({k: store[k] for k in order if k in store}, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    args = sys.argv[1:]
    path = carried_path(lean_key()) if args[:1] == ["carry"] else store_path()
    if "--store" in args:
        i = args.index("--store")
        path, args = Path(args[i + 1]), args[:i] + args[i + 2:]
    cmd = args[0] if args else "summary"
    if cmd == "collect":
        collect(path, args[1] if len(args) > 1 else None)
    elif cmd == "ingest":
        par = args[args.index("--parallel") + 1] if "--parallel" in args else 6
        ingest(Path(args[1]), path, retry="--retry" in args, parallel=int(par))
    elif cmd == "registry":
        WORK.mkdir(parents=True, exist_ok=True)
        (WORK / "registry.lean").write_text(registry_source())
        print(f"wrote {WORK / 'registry.lean'}: {len(meaning_theorems())} meaning theorems, "
              f"{len(citation_theorems())} cited theorems")
    elif cmd == "ingest-registry":
        ingest_registry(Path(args[1]), path)
    elif cmd == "carry":
        accept = "--accept-verdict-changes" in args
        args = [a for a in args if a != "--accept-verdict-changes"]
        if len(args) != 3 or args[1] != "--from":
            raise SystemExit("usage: measure_lean.py carry --from lean_measured_<old>.json [--accept-verdict-changes]")
        old = Path(args[2])
        sys.exit(0 if carry(old if old.is_file() else HERE / old.name, path, accept) else 1)
    else:
        print(json.dumps(summary(load_store(path)), indent=1))
