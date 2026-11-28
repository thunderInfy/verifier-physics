"""Usage:
    uv run python benchmark/outside_v3/run_v3.py --all            # freeze check, both pins (NEW twice), render
    uv run python benchmark/outside_v3/run_v3.py --checker-root R --out FILE [--a2]   # one pin (subprocess)
    uv run python benchmark/outside_v3/run_v3.py --render         # V3_RESULTS.md from the verdict files

Phase B of the v3 outside benchmark: scores reader A1's blind readings (readings.json) of the 69 held-out items
with the checker at two pins, NEW (9dcb0f4) and OLD (52bcced, the freeze), each from a throwaway `git worktree`
outside the repository, against the frozen expected values (row P), under the preregistered narrowing polarity
rule (rule 5). It measures A1/A2 agreement on the 12-item subset and runs A2's readings at NEW as a
reading-sensitivity number.

Each pin runs in its own subprocess (`--checker-root`): `python -S` (no site processing, so the venv's editable
`.pth` for this tree is never read) with PYTHONPATH = <checker root>:<venv site-packages> and nothing else from the
environment but PYTHONHASHSEED=0. The subprocess asserts that `physverify.__file__` (and the narrowing module it
uses) lies under the checker root and records both in its verdict file. The parent (orchestration, scoring,
rendering) never imports physverify.

Verdict files have v2's shape (benchmark/outside_v2/verdicts_*.json): one entry per (spec, override, params) group
with its Python verdicts and the pin's measured Lean status (Lean is not run: the pin's `measure_lean.Replay`
answers the checker's Lean calls from the pin's measured store); one row per reading with its instance verdict
(`verdict`, as v2) and, new in v3, its sentence verdict under rule 5 (`sentence_verdict`, computed by the pin's own
physverify/schemes/narrowing.py). Scores are computed from the verdict files at render time; V3_RESULTS.md is the
rendering (a test checks it). Scorer code, not trusted code; physverify/, lean/, the readings and the specs are
never edited here."""

from __future__ import annotations

import copy
import importlib.util
import json
import os
import random
import re
import signal
import subprocess
import sys
import sysconfig
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent
ROOT = BENCH.parent
SPECS = HERE / "specs"
V3 = "benchmark/outside_v3"

OLD = "52bcced6a365513c09d54a26b0115498319bfac6"
NEW = "9dcb0f480d762497f697f9164177e133443803dc"
FROZEN = OLD                                     # items.jsonl was frozen at 52bcced, which is also the OLD pin
RULE_COMMIT = "4056527"                          # the narrowing polarity rule, an ancestor of the freeze
READINGS_COMMITS = {"readings.json": "2fd0e96796370e47cc6e2036cd2c02ea6aec2cf9",
                    "readings_a2.json": "8eeef01de59b67598c91ad0dc173472838051098"}
TRANSLATION_SUBJECT = "Bench v3 B: spec translation"
STORES = {"OLD": "papers/scheme-claims/lean_measured_f09a5cb.json",
          "NEW": "papers/scheme-claims/lean_measured_dcb4d09.json"}
SCRATCH = {"OLD": Path("/tmp/w0146-pin-old"), "NEW": Path("/tmp/w0146-pin-new")}
VERDICT_FILES = ("verdicts_new.json", "verdicts_old.json", "verdicts_new_rerun.json")
# rule 3c: the per-spec checker timeout is the v2 run's value. run_v2.py set none (no timeout), so none here, the
# same at both pins; the mechanism is kept, and a timeout would be UNKNOWN with reason TIMEOUT, counted apart
TIMEOUT: int | None = None
# rule 3d: the checker's sampling paths seed their own generators (random.Random(<constant>) in schemes/checks.py,
# limiters.py, systems.py and reconstruction.py); the scorer also fixes the global generator and the hash seed
SEED = {"PYTHONHASHSEED": "0", "random.seed": 0,
        "checker": "internal fixed seeds (random.Random(<constant>) in the scheme and reconstruction layers)"}
FIELDS = ("alone", "with_hypotheses")
REASONS = ("family_unspecified", "not-checkable", "illegible", "scheme-class", "multi-d", "system", "reconstruction",
           "time-stepping", "variable-coefficients", "not-expressible", "claim-kind-missing")
VERIFIED, REFUTED, REFUTED_EMPIRICALLY, INCONSISTENT = "VERIFIED", "REFUTED", "REFUTED_EMPIRICALLY", "INCONSISTENT"
UNKNOWN = "UNKNOWN"
DECIDED = (VERIFIED, REFUTED, REFUTED_EMPIRICALLY)
SPEC_ERROR, NOT_STATABLE, UNFORMALIZED, TIMEOUT_REASON = "SPEC_ERROR", "NOT_STATABLE", "UNFORMALIZED", "TIMEOUT"
YEE, OC = "yee_1989_tvd_tm", "osher_chakravarthy_1983_entropy"

# A1's null specs map to the file the scorer wrote verbatim from A1's draft (TRANSLATION.md, T1)
NULL_SPECS = {"shu_am257_notes:02": f"{V3}/specs/three-point-monotone-flux-class.json",
              "shu_am257_notes:09": f"{V3}/specs/three-point-monotone-flux-class.json"}

# Rule 5: is a reading's narrowed parameter the one the item's quantifier_kind describes (its `quantified_over`)?
# (id, param as the reader wrote it) -> (the quantified_over entry it falls under, or None, and one line why). None
# means not recorded: its quantifier is taken as unknown and the sentence verdict is UNKNOWN. Judged by the scorer
# after the translation commit, from items.jsonl's quantified_over and the readings' `narrowing`, before any run.
PARAM_MATCH = {
    ("shu_am257_notes:02", "stencil (p, q) of the monotone scheme"):
        ("monotone scheme", "the stencil is a parameter of the monotone scheme; three-point schemes are a subclass "
         "of the schemes the sentence quantifies over"),
    ("shu_am257_notes:09", "increment coefficients C, D"):
        ("scheme in incremental form", "the coefficients C, D are what define a scheme in incremental form"),
    ("shu_am257_notes:04", "scheme"):
        ("monotone scheme", "the scheme is the quantified monotone scheme"),
    ("shu_am257_notes:04", "flux f"):
        (None, "quantified_over lists only 'monotone scheme'; the PDE's flux is a separate parameter, not recorded "
         "by the collector"),
}

# every WRONG of the first run, classed after it: (id, field) -> (class, one-line justification)
WRONG_CLASS: dict = {}
# syntax-only repairs of a SPEC_ERROR spec (a key-name typo): (spec, diff)
SYNTAX_FIXES: list = []
# checker bugs found while scoring; each would get a labelled re-score section, the headline stays the first run
CHECKER_BUGS: list = []


def git(*args: str, cwd: Path = ROOT) -> bytes:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True).stdout


def full(rev: str) -> str:
    return git("rev-parse", rev).decode().strip()


# ---------------------------------------------------------------- freeze (rules 1, 3b)

def translation_commit() -> str:
    return git("log", "-1", "--format=%H", "--fixed-strings", f"--grep={TRANSLATION_SUBJECT}", "HEAD").decode().strip()


def frozen_errors(at: str = "HEAD", worktree: bool = True) -> list[str]:
    """items.jsonl is its blob at the freeze; each readings file is byte-identical to its readings commit, the last
    commit touching it; specs/ and SENSITIVITY.json equal the translation commit; the translation commit is a
    descendant of the rule commit, which is an ancestor of the freeze."""
    errs = []
    if git("show", f"{FROZEN}:{V3}/items.jsonl") != git("show", f"{at}:{V3}/items.jsonl"):
        errs.append(f"items.jsonl at {at} differs from its blob at {FROZEN[:7]}")
    if worktree and git("show", f"{FROZEN}:{V3}/items.jsonl") != (HERE / "items.jsonl").read_bytes():
        errs.append(f"items.jsonl on disk differs from its blob at {FROZEN[:7]}")
    for name, commit in READINGS_COMMITS.items():
        path = f"{V3}/{name}"
        if git("show", f"{commit}:{path}") != git("show", f"{at}:{path}"):
            errs.append(f"{name} at {at} is not byte-identical to its readings commit {commit[:7]}")
        if worktree and git("show", f"{commit}:{path}") != (HERE / name).read_bytes():
            errs.append(f"{name} on disk is not byte-identical to its readings commit {commit[:7]}")
        if git("log", "-1", "--format=%H", at, "--", path).decode().strip() != full(commit):
            errs.append(f"{name}: the last commit touching it is not {commit[:7]}")
    tc = translation_commit()
    if not tc:
        errs.append("no spec translation commit")
    else:
        for p in (f"{V3}/specs/", f"{V3}/SENSITIVITY.json"):
            if git("diff", "--name-only", tc, at, "--", p).strip() or (
                    worktree and git("diff", "--name-only", tc, "--", p).strip()):
                errs.append(f"{p} differs from the translation commit {tc[:7]}")
    try:
        git("merge-base", "--is-ancestor", RULE_COMMIT, FROZEN)
    except subprocess.CalledProcessError:
        errs.append(f"the rule commit {RULE_COMMIT} is not an ancestor of the freeze {FROZEN[:7]}")
    return errs


# ---------------------------------------------------------------- readings (no physverify)

def fields_of(x) -> list[str]:
    f = x["fields"] if "fields" in x else x["field"]
    return list(FIELDS) if f == "both" else [f] if isinstance(f, str) else list(f)


def formal(r: dict) -> list[dict]:
    return [c for c in r["formalization"] if "unformalized" not in c]


def load(name: str) -> dict:
    return json.loads((HERE / name).read_text())


def items() -> dict:
    return {json.loads(l)["id"]: json.loads(l) for l in (HERE / "items.jsonl").read_text().splitlines()}


def subset() -> list[str]:
    return (HERE / "subset_a2.txt").read_text().split()


def sensitivity() -> list[dict]:
    return load("SENSITIVITY.json")["rows"]


def spec_path(c: dict, item_id: str) -> str:
    """The spec of a component, relative to the repository root: A1 writes paths relative to benchmark/ (or null:
    then NULL_SPECS), A2 relative to the root."""
    if c.get("spec") is None:
        return NULL_SPECS[item_id]
    return c["spec"] if c["spec"].startswith("benchmark/") else f"benchmark/{c['spec']}"


def key(c: dict, item_id: str) -> str:
    return json.dumps([spec_path(c, item_id), c.get("override", {}), c.get("params", {})], sort_keys=True)


def validate(data: dict, its: dict, sub: list[str] | None = None) -> list[str]:
    errs = []
    ids = [e["id"] for e in data["items"]]
    if ids != (sub if sub is not None else list(its)):
        errs.append("readings must list every item once, in order")
    for e in data["items"]:
        stated, unf = set(), Counter()
        for r in e["readings"]:
            stated.update(fields_of(r))
            if not isinstance(r.get("states_sentence"), bool):
                errs.append(f"{e['id']}: a reading without states_sentence")
            for c in formal(r):
                if not (ROOT / spec_path(c, e["id"])).is_file():
                    errs.append(f"{e['id']}: no spec {spec_path(c, e['id'])}")
        for u in e["unformalized"]:
            unf.update(fields_of(u))
            if not u["reasons"] or any(x not in REASONS for x in u["reasons"]):
                errs.append(f"{e['id']}: reasons must come from the taxonomy")
        if stated & set(unf) or stated | set(unf) != set(FIELDS) or max(unf.values(), default=1) > 1:
            errs.append(f"{e['id']}: each field needs readings or one unformalized entry, not both")
    return errs


def deep_merge(base, override):
    """override into base, recursively for dicts; any other value (lists included) replaces."""
    if isinstance(base, dict) and isinstance(override, dict):
        out = copy.deepcopy(base)
        for k, v in override.items():
            out[k] = deep_merge(base[k], v) if k in base else copy.deepcopy(v)
        return out
    return copy.deepcopy(override)


# ---------------------------------------------------------------- rule 5 (the narrowing polarity rule)

def rule5_narrowed(reading: dict, item_id: str, quantifier_kind: str) -> list[dict]:
    """The `narrowed` list rule 5 hands to narrowing.py: each narrowed parameter gets the item's quantifier_kind
    (the collector's field) when it is the parameter quantifier_kind describes (PARAM_MATCH), else no quantifier
    (not recorded). The reader's own quantifier is kept alongside, for the record."""
    out = []
    for p in reading.get("narrowed") or []:
        match, _ = PARAM_MATCH[item_id, p["param"]]
        q = quantifier_kind if match is not None and quantifier_kind in ("universal", "existential") else None
        out.append({"param": p["param"], "quantifier": q, "reader_quantifier": p.get("quantifier"),
                    "quantified_over": match})
    return out


def rule5(reading: dict, item_id: str, quantifier_kind: str, verdict: str, narrowing) -> str:
    """The sentence verdict of a reading under rule 5, through the pin's narrowing module: states_sentence true
    passes the verdict through; false maps it by the quantifier (universal NECESSARY, existential SUFFICIENT,
    mixed or not recorded UNKNOWN)."""
    if reading["states_sentence"]:
        return verdict
    rd = {**reading, "narrowed": rule5_narrowed(reading, item_id, quantifier_kind),
          "narrowing": reading.get("narrowing") or "(narrowed, no text)"}
    return narrowing.for_reading(rd, verdict)


# ---------------------------------------------------------------- one pin (the subprocess)

class _Timeout(Exception):
    pass


def _with_timeout(fn):
    if TIMEOUT is None:
        return fn()

    def boom(*_):
        raise _Timeout

    old = signal.signal(signal.SIGALRM, boom)
    signal.alarm(TIMEOUT)
    try:
        return fn()
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)


def pin_run(checker_root: Path, out: Path, with_a2: bool) -> dict:
    """Runs inside the isolated subprocess: imports the pin's physverify, checks where it came from, runs every
    group of A1 (and A2) and writes the verdict file."""
    random.seed(SEED["random.seed"])
    import physverify
    mod = Path(physverify.__file__).resolve()
    root = checker_root.resolve()
    assert root in mod.parents, f"physverify imported from {mod}, not under --checker-root {root}"
    from physverify import reconstruction, schemes
    from physverify.schemes import bench, claims as C, lean_cert, narrowing
    nmod = Path(narrowing.__file__).resolve()
    assert root in nmod.parents, f"narrowing imported from {nmod}, not under {root}"
    head = git("rev-parse", "HEAD", cwd=root).decode().strip()
    label = {OLD: "OLD", NEW: "NEW"}.get(head)
    assert label, f"--checker-root {root} is at {head}, neither pin"
    assert not git("status", "--porcelain", "--untracked-files=no", cwd=root).strip(), f"{root} has local changes"
    ms = importlib.util.spec_from_file_location("measure_lean_pin", root / "papers/scheme-claims/measure_lean.py")
    ML = importlib.util.module_from_spec(ms)
    ms.loader.exec_module(ML)
    store = json.loads((root / STORES[label]).read_text())
    negate = {C.VERIFIED: C.REFUTED, C.REFUTED: C.VERIFIED, C.REFUTED_EMPIRICALLY: C.NOT_REFUTED,
              C.NOT_REFUTED: C.UNKNOWN}
    stripped = {json.loads(l)["id"]: json.loads(l) for l in (HERE / "stripped.jsonl").read_text().splitlines()}

    def lean_status(v: dict, checks: dict, used: list) -> tuple[str, str]:
        """As v2: kernel-checked if the replayed run gives the verdict a Lean label; otherwise from the theorems of
        its deciding checks (named s0_<check>_<k> by lean_cert), matched by the sha of their text in the store."""
        if v["guarantee"].startswith("proven (Lean"):
            return "kernel-checked", v["guarantee"]
        msgs, shas = [], []
        for d in v.get("decided_by", []):
            m = checks.get(d, {}).get("lean")
            if m:
                msgs.append(f"{d}: {m}")
            shas += [h for n, h in used if n.startswith(f"s0_{d}_")]
        det = "; ".join(msgs) or "no Lean statement for the deciding checks"
        if not shas:
            return "Python-only", det
        if any(h not in store["theorems"] for h in shas):
            return "not measured", det
        if all(store["theorems"][h]["status"] == "accepted" for h in shas):
            return "Python-only (its checks' theorems accepted, the verdict's label needs more)", det
        return "measured, not accepted", det

    def run_group(c: dict, item_id: str, names: list[str]) -> dict:
        path = spec_path(c, item_id)
        unknown = [n for n in names if n not in C.CLAIMS and n not in reconstruction.CLAIMS]
        res = {n: {"verdict": NOT_STATABLE, "guarantee": "", "detail": f"claim kind {n} does not exist at this pin",
                   "lean": "n/a", "lean_detail": ""} for n in unknown}
        names = [n for n in names if n not in unknown]
        if not names:
            return res

        def go():
            merged = deep_merge(json.loads((ROOT / path).read_text()), c.get("override", {}))
            spec = bench._spec(ROOT, path, {t: merged[t] for t in c.get("override", {})}, names)
            report = schemes.check(copy.deepcopy(spec))
            py = copy.deepcopy(report)
            with ML.Replay(store) as rp:
                lean_cert.certify([(spec, report)])
            return py, report, list(rp.used)

        try:
            py, report, used = _with_timeout(go)
            checks = {r["check"]: r for r in report["checks"]}
            for v, vl in zip(py["claims"], report["claims"]):
                st, det = lean_status(vl, checks, used)
                res[v["claim"]] = {"verdict": v["verdict"], "guarantee": v.get("guarantee", ""),
                                   "detail": v.get("detail", ""), "lean": st, "lean_detail": det,
                                   "lean_guarantee": vl.get("guarantee", "")}
        except _Timeout:
            for n in names:
                res[n] = {"verdict": UNKNOWN, "reason": TIMEOUT_REASON, "guarantee": "",
                          "detail": f"no verdict within {TIMEOUT} s", "lean": "n/a", "lean_detail": ""}
        except Exception as ex:  # noqa: BLE001: the spec, not the scorer, is at fault; recorded, not repaired
            for n in names:
                res[n] = {"verdict": SPEC_ERROR, "guarantee": "", "detail": f"{type(ex).__name__}: {ex}",
                          "lean": "n/a", "lean_detail": ""}
        return res

    def run_readings(data: dict) -> dict:
        groups: dict = {}
        for e in data["items"]:
            for r in e["readings"]:
                for c in formal(r):
                    groups.setdefault(key(c, e["id"]), (c, e["id"], []))[2].append(c["claim"])
        V = {k: run_group(c, i, list(dict.fromkeys(ns))) for k, (c, i, ns) in groups.items()}
        rows = []
        for e in data["items"]:
            qk = stripped[e["id"]]["quantifier_kind"]
            for idx, r in enumerate(e["readings"]):
                comps = []
                for c in r["formalization"]:
                    if "unformalized" in c:
                        comps.append({"named": UNFORMALIZED, "reading": UNFORMALIZED})
                        continue
                    g = V[key(c, e["id"])][c["claim"]]
                    v = g["verdict"]
                    if v in (SPEC_ERROR, NOT_STATABLE):
                        comps.append({"key": key(c, e["id"]), "claim": c["claim"], "named": v, "reading": v})
                        continue
                    t = bench.through(c.get("relation", "same"), v)
                    comps.append({"key": key(c, e["id"]), "claim": c["claim"], "named": v,
                                  "reading": negate.get(t, t) if c.get("negated") else t,
                                  **({"reason": g["reason"]} if "reason" in g else {})})
                reads = [x["reading"] for x in comps]
                verdict = (SPEC_ERROR if SPEC_ERROR in reads else NOT_STATABLE if NOT_STATABLE in reads
                           else bench.conjunction(reads))
                rows.append({"id": e["id"], "index": idx, "fields": fields_of(r), "verdict": verdict,
                             "states_sentence": r["states_sentence"], "quantifier_kind": qk,
                             "rule5_narrowed": [] if r["states_sentence"] else rule5_narrowed(r, e["id"], qk),
                             "sentence_verdict": rule5(r, e["id"], qk, verdict, narrowing),
                             "timeout": any(x.get("reason") == TIMEOUT_REASON for x in comps),
                             "components": comps})
        return {"groups": V, "readings": rows}

    out_d = {"about": "Checker output for the v3 readings at one pin (run_v3.py --checker-root); scores are computed "
                      "from this file by run_v3.py --render.",
             "pin": label, "checker_commit": head, "checker_root_head": head, "checker_root": str(root),
             "physverify_file": str(mod), "narrowing_file": str(nmod),
             "lean_store": STORES[label], "readings_commits": READINGS_COMMITS,
             "translation_commit": translation_commit(), "timeout": TIMEOUT, "seed": SEED,
             "a1": run_readings(load("readings.json"))}
    if with_a2:
        out_d["a2"] = run_readings(load("readings_a2.json"))
        out_d["override_demo"] = override_demo(run_group)
    out.write_text(json.dumps(out_d, indent=1, ensure_ascii=False) + "\n")
    return out_d


# A2's two overrides of the dev upwind spec, deep-merged (the other claims are kept), and, as in v2, an override
# that changes a check (von_neumann_cfl [0, 2]: the merged spec is refuted, the base verified)
OVERRIDE_DEMO = {"spec": "benchmark/outside/specs/upwind-advection.json",
                 "override": {"claims": {"von_neumann_cfl": ["0", "2"]}}, "claim": "von_neumann_stable_under_cfl"}


def override_demo(run_group) -> dict:
    base = {k: v for k, v in OVERRIDE_DEMO.items() if k != "override"}
    b = json.loads((ROOT / OVERRIDE_DEMO["spec"]).read_text())
    a2 = [c for e in load("readings_a2.json")["items"] for r in e["readings"] for c in formal(r)]
    return {"component": OVERRIDE_DEMO,
            "merged_claims": deep_merge(b, OVERRIDE_DEMO["override"])["claims"], "base_claims": b["claims"],
            "merged": run_group(OVERRIDE_DEMO, "", [OVERRIDE_DEMO["claim"]])[OVERRIDE_DEMO["claim"]]["verdict"],
            "base": run_group(base, "", [base["claim"]])[base["claim"]]["verdict"],
            "a2_merged_claims": [{"claim": c["claim"], "override": c["override"],
                                  "merged_claims": deep_merge(json.loads((ROOT / c["spec"]).read_text()),
                                                              c["override"])["claims"]} for c in a2]}


# ---------------------------------------------------------------- orchestration (parent; no physverify import)

def clean_env(checker_root: Path) -> dict:
    site = sysconfig.get_paths()["purelib"]
    return {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": os.environ.get("HOME", "/tmp"),
            "PYTHONPATH": f"{checker_root}{os.pathsep}{site}", "PYTHONNOUSERSITE": "1", "LC_ALL": "C.UTF-8",
            "PYTHONHASHSEED": SEED["PYTHONHASHSEED"], "PYTHONDONTWRITEBYTECODE": "1"}


def run_pin(checker_root: Path, out: Path, with_a2: bool) -> dict:
    cmd = [sys.executable, "-S", str(Path(__file__).resolve()), "--checker-root", str(checker_root), "--out", str(out)]
    subprocess.run(cmd + (["--a2"] if with_a2 else []), env=clean_env(checker_root), cwd="/tmp", check=True)
    v = json.loads(out.read_text())
    assert Path(checker_root).resolve() in Path(v["physverify_file"]).parents, v["physverify_file"]
    return v


def run_all() -> None:
    errs = frozen_errors()
    if errs:
        raise SystemExit("freeze broken:\n" + "\n".join(errs))
    its = items()
    errs = validate(load("readings.json"), its) + validate(load("readings_a2.json"), its, subset())
    if errs:
        raise SystemExit("\n".join(errs))
    for p in SCRATCH.values():
        if p.exists():
            raise SystemExit(f"{p} exists; remove it first")
    try:
        for pin in ("NEW", "OLD"):
            git("worktree", "add", "--detach", str(SCRATCH[pin]), {"NEW": NEW, "OLD": OLD}[pin])
        run_pin(SCRATCH["NEW"], HERE / "verdicts_new.json", True)
        run_pin(SCRATCH["OLD"], HERE / "verdicts_old.json", False)
        run_pin(SCRATCH["NEW"], HERE / "verdicts_new_rerun.json", True)       # rule 3d: NEW twice
    finally:
        for p in SCRATCH.values():
            if p.exists():
                git("worktree", "remove", "--force", str(p))
    if (HERE / "verdicts_new.json").read_bytes() != (HERE / "verdicts_new_rerun.json").read_bytes():
        raise SystemExit("NEW's two runs differ")
    (HERE / "V3_RESULTS.md").write_text(render())


def main(argv: list[str]) -> int:
    if "--checker-root" in argv:
        pin_run(Path(argv[argv.index("--checker-root") + 1]), Path(argv[argv.index("--out") + 1]), "--a2" in argv)
        return 0
    if "--all" in argv:
        run_all()
    elif "--render" in argv:
        (HERE / "V3_RESULTS.md").write_text(render())
    else:
        print(__doc__)
    return 0


# ---------------------------------------------------------------- expected values (rule 6) and sensitivity rows

def errata_rows() -> int:
    return sum(1 for line in (HERE / "ERRATA.md").read_text().splitlines() if line.startswith("| `"))


def expected_P(its: dict) -> dict:
    return {i: {f: it[f"expected_{f}"] for f in FIELDS} for i, it in its.items()}


def reread(exp: dict, rule: dict) -> tuple[dict, list[tuple[str, str]]]:
    """A `reread` sensitivity rule applied to expected values: (the new values, the (id, field) pairs it hit)."""
    out, hit = copy.deepcopy(exp), []
    for i in exp:
        if i.startswith(rule["prefix"]):
            for f in FIELDS:
                if exp[i][f] == rule["from"]:
                    out[i][f] = rule["to"]
                    hit.append((i, f))
    return out, hit


def set_aside(rows: list[dict], rule: dict) -> list[dict]:
    return [r for r in rows if not r["id"].startswith(rule["prefix"])]


def only(rows: list[dict], rule: dict) -> list[dict]:
    return [r for r in rows if r["id"].startswith(rule["prefix"])]


# ---------------------------------------------------------------- scoring (from the verdict files)

def score(expected: str, verdict: str) -> str:
    if verdict == INCONSISTENT:
        return "BUG"
    if verdict in (SPEC_ERROR, NOT_STATABLE):
        return verdict
    if expected == "UNSURE":
        return "UNSCORED"
    if verdict not in DECIDED:
        return "GAP"
    return "MATCH" if (verdict == VERIFIED) == (expected == "TRUE") else "WRONG"


ORDER = ("BUG", "WRONG", "MATCH", SPEC_ERROR, NOT_STATABLE)


def field_score(scores: list[str]) -> str:
    for s in ORDER:
        if s in scores:
            return s
    return scores[0]


def evaluate(data: dict, run: dict, its: dict, exp: dict, narrowing_rule: bool = True,
             narrowed: dict | None = None) -> list[dict]:
    """v2's interface. With narrowing_rule (rule 5, the preregistered v3 scoring) a reading's verdict is the
    sentence verdict the pin's narrowing module gave it (stored in the verdict file); without it, the instance
    verdict (the secondary, pre-rule row). `narrowed` is unused (v3 has no post-hoc annotation)."""
    assert narrowed is None
    by: dict = {}
    for r in run["readings"]:
        v = r["sentence_verdict"] if narrowing_rule else r["verdict"]
        by.setdefault(r["id"], []).append({**r, "instance_verdict": r["verdict"], "verdict": v})
    rows = []
    for e in data["items"]:
        reads = by.get(e["id"], [])
        sc = {}
        for f in FIELDS:
            mine = [score(exp[e["id"]][f], r["verdict"]) for r in reads if f in r["fields"]]
            sc[f] = field_score(mine) if mine else ("UNSCORED" if exp[e["id"]][f] == "UNSURE" else "GAP")
        rows.append({"id": e["id"], "source": its[e["id"]]["source_id"], "property": its[e["id"]]["property"],
                     "expected": exp[e["id"]], "score": sc,
                     "stated": any(r["verdict"] != NOT_STATABLE for r in reads),
                     "stated_fields": {f: any(f in r["fields"] and r["verdict"] != NOT_STATABLE for r in reads)
                                       for f in FIELDS},
                     "timeout_fields": {f: any(f in r["fields"] and r["timeout"] for r in reads) for f in FIELDS},
                     "narrowed": all(not x["states_sentence"] for x in e["readings"]) if e["readings"] else False,
                     "readings": reads})
    return rows


def tally(rows: list[dict], row: str = "P") -> dict:
    reads = [a for r in rows for a in r["readings"]]
    sc = {f: Counter(r["score"][f] for r in rows) for f in FIELDS}
    wrong = [(r["id"], f) for r in rows for f in FIELDS if r["score"][f] in ("WRONG", "BUG")]
    cls = Counter(WRONG_CLASS.get((i, f), ("unclassed",))[0] for i, f in wrong)
    return {
        "items": len(rows),
        "stated": sum(r["stated"] for r in rows),
        "stated_by_field": {f: sum(r["stated_fields"][f] for r in rows) for f in FIELDS},
        "readings": len(reads),
        "decided_readings": sum(a["verdict"] in DECIDED for a in reads),
        "decided_fields": sum(sc[f]["MATCH"] + sc[f]["WRONG"] for f in FIELDS),
        "match": sum(sc[f]["MATCH"] for f in FIELDS),
        "match_narrowed": sum(1 for r in rows for f in FIELDS if r["score"][f] == "MATCH" and r["narrowed"]),
        "wrong": len(wrong),
        "wrong_checker": cls["checker"],
        "wrong_reading": cls["reading"],
        "wrong_unclassed": cls["unclassed"],
        "spec_error": sum(sc[f][SPEC_ERROR] for f in FIELDS),
        "not_statable": sum(sc[f][NOT_STATABLE] for f in FIELDS),
        "timeout": sum(r["timeout_fields"][f] for r in rows for f in FIELDS),
        "gap": sum(sc[f]["GAP"] for f in FIELDS),
        "unscored": sum(sc[f]["UNSCORED"] for f in FIELDS),
    }


def verdict_files() -> dict:
    return {"NEW": json.loads((HERE / "verdicts_new.json").read_text()),
            "OLD": json.loads((HERE / "verdicts_old.json").read_text())}


def compute() -> dict:
    its, a1, a2 = items(), load("readings.json"), load("readings_a2.json")
    V = verdict_files()
    P = expected_P(its)
    sens = {s["name"]: s for s in sensitivity()}
    NT, nt_hit = reread(P, sens["nontrivial"])
    out = {"pins": {p: {k: v[k] for k in ("pin", "checker_commit", "checker_root", "physverify_file",
                                          "narrowing_file", "lean_store", "translation_commit", "timeout", "seed")}
                    for p, v in V.items()},
           "rerun_identical": (HERE / "verdicts_new.json").read_bytes() == (HERE / "verdicts_new_rerun.json").read_bytes(),
           "errata_rows": errata_rows(), "rows": {}, "t": {}}
    for p, v in V.items():
        rows = evaluate(a1, v["a1"], its, P)
        inst = evaluate(a1, v["a1"], its, P, narrowing_rule=False)
        ntr = evaluate(a1, v["a1"], its, NT)
        out["rows"][p] = rows
        out["rows"][f"{p}/instance"] = inst
        out["t"][p] = {"all": tally(rows), "without_yee": tally(set_aside(rows, sens["yee_apart"])),
                       "yee_only": tally(only(rows, sens["yee_apart"])),
                       "without_oc": tally(set_aside(rows, sens["without_oc"])),
                       "nontrivial": tally(ntr), "instance": tally(inst),
                       # rendering only, added after scoring: the instance-level row without the O-C items
                       "instance_without_oc": tally(set_aside(inst, sens["without_oc"]))}
    rows = out["rows"]["NEW"]
    out["sensitivity_hits"] = {
        "nontrivial": {"items": len({i for i, _ in nt_hit}), "fields": len(nt_hit),
                       "ids": sorted({i for i, _ in nt_hit}), "team_count": sens["nontrivial"]["team_count"]},
        "yee_apart": {"items": len(only(rows, sens["yee_apart"])), "team_count": sens["yee_apart"]["team_count"]},
        "without_oc": {"items": len(only(rows, sens["without_oc"])), "team_count": sens["without_oc"]["team_count"]}}
    out["by_property"] = [{"property": k, **tally([r for r in rows if r["property"] == k])}
                          for k in sorted({r["property"] for r in rows})]
    out["by_source"] = [{"source": s, **tally([r for r in rows if r["source"] == s])}
                        for s in dict.fromkeys(r["source"] for r in rows)]
    out["pin_diff"] = pin_diff(V["OLD"]["a1"], V["NEW"]["a1"])
    out["lean"] = lean_table(V)
    out["agreement"] = agreement(a1, a2, its)
    a2rows = [r for r in evaluate(a2, V["NEW"]["a2"], its, P) if r["readings"]]
    a2inst = {r["id"]: r for r in evaluate(a2, V["NEW"]["a2"], its, P, narrowing_rule=False)}
    by1 = {r["id"]: r for r in rows}
    out["a2_sensitivity"] = [{"id": r["id"], "field": f,
                              "A2_instance": [a["instance_verdict"] for a in r["readings"] if f in a["fields"]][0],
                              "A2_verdict": [a["verdict"] for a in r["readings"] if f in a["fields"]][0],
                              "A2_score": r["score"][f], "A2_instance_score": a2inst[r["id"]]["score"][f],
                              "A1_score": by1[r["id"]]["score"][f]}
                             for r in a2rows for f in FIELDS if any(f in a["fields"] for a in r["readings"])]
    out["a2_rule5"] = [a for r in a2rows for a in r["readings"]]
    out["override_demo"] = V["NEW"]["override_demo"]
    per = Counter(it["source_id"] for it in its.values())
    out["stats"] = {"capped": ", ".join(f"`{s}` ({k})" for s, k in per.items() if k == 15) or "none",
                    "per_source": dict(per)}
    return out


# what changed in the checker between the pins (git log 52bcced..9dcb0f4 -- physverify/ lean/ and the measured-run
# script), and what each can move: a difference between the pins is attributed to the entry whose kinds it touches
RANGE = [("c12bcf1", "Harten class kinds: harten_class.py, claim kinds tvd_monotone_class and tvd_limiter_class "
          "(claims.py, claimkinds.py, schemes/__init__.py), lean/PhysVerify/Harten.lean; linear.py: wording of the "
          "lax_richtmyer_scope claim text only", {"tvd_monotone_class", "tvd_limiter_class"}),
         ("34517f7", "claimkinds.py: a registry parameter name of tvd_limiter_class; the measured Lean run at "
          "dcb4d09 (the NEW store)", {"tvd_limiter_class"}),
         ("a457c7a", "Lean planner: tactic chains (lean_planner.py), superbee TVD haves (lean/PhysVerify/SSP.lean); "
          "Lean statements and proofs only, no Python verdict", set()),
         ("fee9d14", "tools/orbit.py exact pre-filter (the orbit tool, outside the scheme layer)", set()),
         ("88ef47c", "measure_lean.py: stores tied to the code by key trees (store selection only)", set())]


def pin_diff(old: dict, new: dict) -> dict:
    diffs = []
    for k in sorted(set(old["groups"]) | set(new["groups"])):
        for n in sorted(set(old["groups"].get(k, {})) | set(new["groups"].get(k, {}))):
            o, w = old["groups"].get(k, {}).get(n, {}), new["groups"].get(k, {}).get(n, {})
            for what in ("verdict", "lean"):
                if o.get(what) != w.get(what):
                    cause = [c for c, _, ks in RANGE if n in ks] or (
                        ["34517f7 (the measured store)"] if what == "lean" else ["unattributed"])
                    why = ("the kind does not exist at OLD (not statable at this pin: expected)"
                           if o.get("verdict") == NOT_STATABLE else "")
                    diffs.append({"group": Path(json.loads(k)[0]).name, "claim": n, "what": what, "OLD": o.get(what),
                                  "NEW": w.get(what), "cause": ", ".join(cause), "why": why})
    rd = [{"id": a["id"], "index": a["index"], "OLD": a["verdict"], "NEW": b["verdict"],
           "OLD_sentence": a["sentence_verdict"], "NEW_sentence": b["sentence_verdict"],
           "claims": sorted({c["claim"] for c in b["components"] if "claim" in c})}
          for a, b in zip(old["readings"], new["readings"], strict=True)
          if (a["verdict"], a["sentence_verdict"]) != (b["verdict"], b["sentence_verdict"])]
    for r in rd:
        r["cause"] = ", ".join(c for c, _, ks in RANGE if ks & set(r["claims"])) or "unattributed"
    return {"components": diffs, "readings": rd,
            "groups": len(new["groups"]), "verdicts": sum(len(g) for g in new["groups"].values())}


def lean_table(V: dict) -> list[dict]:
    out = []
    for k, g in V["NEW"]["a1"]["groups"].items():
        for n, x in g.items():
            o = V["OLD"]["a1"]["groups"].get(k, {}).get(n, {})
            out.append({"spec": Path(json.loads(k)[0]).name, "claim": n, "verdict": x["verdict"],
                        "guarantee": x["guarantee"], "OLD_verdict": o.get("verdict"),
                        "NEW": x["lean"], "OLD": o.get("lean"), "detail": x["lean_detail"]})
    return out


# ---------------------------------------------------------------- agreement (rule 8), as v2 measures it

def primary(reasons: list[str]) -> str:
    return min(reasons, key=REASONS.index)


def unformalized_primary(e: dict) -> dict:
    return {f: primary(u["reasons"]) for u in e["unformalized"] for f in fields_of(u)}


def kinds(r: dict) -> list:
    return sorted([c["claim"], c.get("relation", "same"), bool(c.get("negated")),
                   (c.get("params") or {}).get("form"), (c.get("params") or {}).get("regime"),
                   (c.get("params") or {}).get("n_cp")] for c in formal(r))


def params_of(r: dict, item_id: str) -> list:
    return sorted([c["claim"], spec_path(c, item_id), json.dumps(c.get("override", {}), sort_keys=True),
                   json.dumps(c.get("params") or {}, sort_keys=True), bool(c.get("negated"))] for c in formal(r))


def policy_ambiguity(e1: dict, e2: dict, f: str, p1: dict, p2: dict) -> bool:
    """A disagreement the reading-policy ambiguity explains: one reader left the field unformalized as a class
    theorem (primary reason scheme-class) and the other narrowed it to an instance (every reading on the field has
    states_sentence false)."""
    for pa, eb in ((p1, e2), (p2, e1)):
        rb = [r for r in eb["readings"] if f in fields_of(r)]
        if pa.get(f) == "scheme-class" and rb and all(not r["states_sentence"] for r in rb):
            return True
    return False


def agreement(a1: dict, a2: dict, its: dict) -> dict:
    by1 = {e["id"]: e for e in a1["items"]}
    sub = subset()
    assert [e["id"] for e in a2["items"]] == sub
    rows, same_items, same_fields, both_unf, same_reason, both_form = [], 0, 0, 0, 0, []
    for e2 in a2["items"]:
        e1 = by1[e2["id"]]
        same_items += bool(e1["readings"]) == bool(e2["readings"])
        p1, p2 = unformalized_primary(e1), unformalized_primary(e2)
        for f in FIELDS:
            same_fields += (f in p1) == (f in p2)
            if f in p1 and f in p2:
                both_unf += 1
                same_reason += p1[f] == p2[f]
                if p1[f] != p2[f]:
                    rows.append({"id": e2["id"], "field": f, "A1": p1[f], "A2": p2[f], "policy": False})
            if f not in p1 and f not in p2:
                r1 = [r for r in e1["readings"] if f in fields_of(r)]
                r2 = [r for r in e2["readings"] if f in fields_of(r)]
                k_same = [kinds(r) for r in r1] == [kinds(r) for r in r2]
                p_same = [params_of(r, e2["id"]) for r in r1] == [params_of(r, e2["id"]) for r in r2]
                ss_same = [r["states_sentence"] for r in r1] == [r["states_sentence"] for r in r2]
                both_form.append({"id": e2["id"], "field": f, "same_kinds_quantifiers": k_same,
                                  "same_parameters": k_same and p_same, "same_states_sentence": ss_same})
            if (f in p1) != (f in p2):
                rows.append({"id": e2["id"], "field": f, "A1": p1.get(f, "formalized"), "A2": p2.get(f, "formalized"),
                             "policy": policy_ambiguity(e1, e2, f, p1, p2)})
    ss = [(r["states_sentence"], e["id"]) for e in a2["items"] for r in e["readings"]]
    return {"items": len(sub), "same_statable_items": same_items, "fields": 2 * len(sub),
            "same_statable_fields": same_fields, "both_unformalized_fields": both_unf,
            "same_primary_reason": same_reason, "both_formalized_fields": len(both_form),
            "same_kinds_quantifiers": sum(x["same_kinds_quantifiers"] for x in both_form),
            "same_parameters": sum(x["same_parameters"] for x in both_form),
            "same_states_sentence": sum(x["same_states_sentence"] for x in both_form),
            "a2_readings_states_sentence": ss,
            "both_formalized": both_form, "disagreements": rows,
            "policy_disagreements": sum(r["policy"] for r in rows)}


# ---------------------------------------------------------------- rendering

CONFOUNDS = [
    "The class kinds (`tvd_monotone_class`, `tvd_limiter_class`, c12bcf1) were built after the v3 freeze (52bcced) "
    "by people who knew a freeze existed; they saw no v3 content (V3_PIN.md, 'The Harten class work'). Both of A1's "
    "formal readings use `tvd_monotone_class`, so every NEW reading that is not NOT_STATABLE rests on a kind built "
    "after the freeze.",
    "The readers reused dev specs written with access to the checker: A2's one reading uses the dev spec "
    "`benchmark/outside/specs/upwind-advection.json` with two overrides; A1's class draft follows the form of "
    "`benchmark/classes/monotone-flux-class.json`.",
    "The scorer translated the drafts (TRANSLATION.md). The one draft is copied verbatim; the scorer was blind to "
    "verdicts and to items.jsonl during translation, but not a blind reader, and its brief named the expected-value "
    "facts of V3_PIN.md (the 5 AM257 FALSE values on one counterexample, no ids; the 10 Yee items UNSURE).",
    "The rule-5 judgment whether a narrowed parameter is the one quantifier_kind describes (PARAM_MATCH in "
    "run_v3.py, one line each) was made by the scorer after the translation commit, with items.jsonl open, before "
    "any checker run.",
    "The collector's 15-item cap truncated sources with exactly 15 items: {capped}.",
    "Blindness slips (V3_PIN.md and the team's notes): A2's grep for 'family_unspecified|states_sentence' "
    "(outside_v3 excluded) printed matching lines of benchmark/outside/DEV_RESULTS.md, outside_v2/V2_RESULTS.md "
    "and two v1 readings files (not about v3); A2 also opened outside_v2/run_v2.py source (REASONS, fields_of, "
    "validate; not run); A1 grepped dev_readings.json for field names; a `pgrep -af pytest` printed other "
    "sessions' command lines, including the A2 brief (not A2's readings); the A0 setup job printed the head of one "
    "item and SOURCES.md (it wrote no readings); a w0109 log showed the freeze commit message and file names.",
    "`osher_chakravarthy_1983_entropy` was cited from memory before the freeze (claim C18, GAPS.md) and never "
    "read; the row without its 13 items is next to the headline.",
    "v3's FALSE side is effectively one counterexample (the exact shift at CFL 1 behind the 5 AM257 FALSE values), "
    "so no FALSE count is a headline.",
]


# written after the first run; nothing here changes a score
POSTHOC = [
    "Written after the first run, from its verdicts; nothing here changes a score or a rule.",
    "",
    "- Under rule 5, a reading with states_sentence false over a universal quantifier gives at most NOT_REFUTED "
    "(GAP), so on v3 a sentence can be decided only by a reading that states it whole, or by an instance that is "
    "REFUTED. Both of A1's readings are narrowed and universal, so the headline's 0 decided fields follow from the "
    "readings' labels, not from the checker: its one named verdict (tvd_monotone_class on A1's class) is VERIFIED.",
    "- `shu_am257_notes:02`'s instance verdict is UNKNOWN only because A1 put parts 1-3 (unformalized) in the same "
    "reading as part 4; its formal component is VERIFIED. A reading per part would give part 4 the same instance "
    "verdict as `:09`, and still NOT_REFUTED at sentence level.",
    "- The 'flux f' parameter of A2's `shu_am257_notes:04` reading is not in the item's quantified_over, so rule 5 "
    "gives UNKNOWN for it. Had it been taken as universal, the sentence verdict would come from an instance verdict "
    "of NOT_REFUTED, which does not decide either. A collector field naming every quantified parameter would remove "
    "this judgment.",
    "- The class kinds decide TVD only. Most AM257 sentences A1 left unformalized are class theorems about order "
    "bounds, entropy inequalities or monotonicity preservation, which no kind states (the coverage per property "
    "tag above).",
]


def _table(head: list[str], rows: list[list]) -> list[str]:
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + \
           ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]


HEAD = ["row", "pin", "set", "scoring", "expected", "items", "stated", "alone", "with hyp.", "decided readings",
        "decided fields", "MATCH", "WRONG", "WRONG checker", "WRONG reading", "SPEC_ERROR", "NOT_STATABLE",
        "TIMEOUT", "GAP", "UNSCORED"]


# One row added after scoring (rendering only: computed from the same verdict files, which a test pins by their
# git blob ids; no checker run, no score of another row changes).
ADDED_ROW = f"instance level (pre-rule, secondary), without {OC} [row added after scoring; same verdict files]"


def _line(name: str, pin: str, s: str, scoring: str, exp: str, x: dict) -> list:
    return [name, pin, s, scoring, exp, x["items"], f"{x['stated']}/{x['items']}", x["stated_by_field"]["alone"],
            x["stated_by_field"]["with_hypotheses"], x["decided_readings"], x["decided_fields"], x["match"],
            x["wrong"], x["wrong_checker"], x["wrong_reading"], x["spec_error"], x["not_statable"], x["timeout"],
            x["gap"], x["unscored"]]


def result_rows(v: dict) -> list[list]:
    """The rows of rule 7, in its order (the blog post's results box uses this order)."""
    t = v["t"]
    out = []
    for pin, name in (("NEW", "HEADLINE"), ("OLD", "OLD pin")):
        out += [_line(name, pin, "all 69", "rule 5", "P", t[pin]["all"]),
                _line(name, pin, f"without {YEE}", "rule 5", "P", t[pin]["without_yee"]),
                _line(name, pin, f"without {OC}", "rule 5", "P", t[pin]["without_oc"])]
    for pin in ("NEW", "OLD"):
        out += [_line("sensitivity: nontrivial", pin, "all 69", "rule 5", "P, AM257 FALSE -> TRUE", t[pin]["nontrivial"]),
                _line("sensitivity: Yee apart", pin, f"without {YEE}", "rule 5", "P", t[pin]["without_yee"]),
                _line("sensitivity: Yee apart", pin, f"{YEE} only", "rule 5", "P", t[pin]["yee_only"]),
                _line("sensitivity: without O-C", pin, f"without {OC}", "rule 5", "P", t[pin]["without_oc"])]
    for pin in ("NEW", "OLD"):
        out.append(_line("instance level (pre-rule, secondary)", pin, "all 69", "instance", "P", t[pin]["instance"]))
    for pin in ("NEW", "OLD"):
        out.append(_line(ADDED_ROW, pin, f"without {OC}", "instance", "P", t[pin]["instance_without_oc"]))
    return out


def _phrase(x: dict) -> str:
    return (f"coverage {x['stated']}/{x['items']}; decided (sentence level) {x['decided_fields']} fields; "
            f"MATCH {x['match']}; WRONG {x['wrong']} ({x['wrong_checker']} checker, {x['wrong_reading']} reading)")


def render(v: dict | None = None) -> str:
    """V3_RESULTS.md from verdicts_new.json and verdicts_old.json (through compute()): every number below is read
    from them, from items.jsonl, the readings files, SENSITIVITY.json and ERRATA.md."""
    v = v or compute()
    t, pins = v["t"], v["pins"]
    n, o = t["NEW"], t["OLD"]
    L = ["# Outside benchmark v3: results (phase B)", "",
         "Generated by `run_v3.py --all` (or `--render`) from `verdicts_new.json` and `verdicts_old.json`; do not edit "
         "by hand (`tests/test_outside_v3_scores.py` checks that this file is their rendering). Only reader A1's "
         "readings count for the headline. Scores per item and expected field: MATCH is VERIFIED on TRUE or REFUTED "
         "on FALSE, WRONG a decided verdict against TRUE/FALSE, GAP no decided verdict (or no reading) on TRUE/FALSE, "
         "UNSCORED an UNSURE expectation, SPEC_ERROR a spec the checker could not run, NOT_STATABLE a claim kind that "
         "does not exist at the pin, TIMEOUT (counted apart, also inside GAP/UNSCORED) a check past the timeout.", "",
         "Scoring is rule 5 (the narrowing polarity rule, 4056527, an ancestor of the freeze): a verdict decides the "
         "sentence only if the reading states the sentence (states_sentence true) and is VERIFIED or REFUTED, or if "
         "it is narrowed and the quantifier allows it (universal: an instance REFUTED refutes, an instance VERIFIED "
         "gives NOT_REFUTED, scored GAP; existential: an instance VERIFIED verifies, REFUTED gives UNKNOWN; mixed or "
         "not recorded: UNKNOWN), through the pin's own physverify/schemes/narrowing.py.", "",
         "## Headline", "",
         f"**At NEW (`{NEW[:7]}`), all {n['all']['items']} items, rule 5, row P: {_phrase(n['all'])}.** "
         f"Without the {v['sensitivity_hits']['yee_apart']['items']} `{YEE}` items (all UNSURE): "
         f"{_phrase(n['without_yee'])}.", "",
         f"**Without the {v['sensitivity_hits']['without_oc']['items']} `{OC}` items (cited from memory before the "
         f"freeze, never read): {_phrase(n['without_oc'])}.**", "",
         f"At OLD (`{OLD[:7]}`), all {o['all']['items']} items, rule 5, row P: {_phrase(o['all'])}.", "",
         "Coverage (stated/N) does not depend on the expected values; they only move MATCH, WRONG, GAP and UNSCORED. "
         "Fields count twice per item (alone, with hypotheses), so MATCH + WRONG + SPEC_ERROR + NOT_STATABLE + GAP + "
         f"UNSCORED = 2 x items. ERRATA.md has {v['errata_rows']} entries, so there is no (E) row: every row uses the "
         "frozen expected values (P) of items.jsonl, except the 'nontrivial' sensitivity row.", "",
         "## Rows (rule 7, in this order)", ""]
    L += _table(HEAD, result_rows(v))
    h = v["sensitivity_hits"]
    L += ["", "Sensitivity rows are labelled: they were fixed before scoring (SENSITIVITY.json, in the translation "
          "commit), after the freeze. Hits of each rule (the team's count in brackets): "
          f"'nontrivial' {h['nontrivial']['items']} items, {h['nontrivial']['fields']} fields "
          f"({h['nontrivial']['team_count']} items; ids {', '.join(f'`{i}`' for i in h['nontrivial']['ids'])}); "
          f"'Yee apart' {h['yee_apart']['items']} ({h['yee_apart']['team_count']}); "
          f"'without O-C' {h['without_oc']['items']} ({h['without_oc']['team_count']}).", "",
          "The instance-level row scores each reading's verdict on its own instance, before rule 5 (as v2's frozen "
          "scoring did): it is a secondary row, not a score of the sentences.", "",
          f"Row added after scoring; same verdict files: the instance-level row without the `{OC}` items (the last "
          "two rows of the table) was not in the first rendering. It is computed from verdicts_new.json and "
          "verdicts_old.json as they were first written (a test asserts their git blob ids); no checker ran for it.",
          "",
          "### WRONG, each classed", ""]
    wr = [(r["id"], f) for r in v["rows"]["NEW"] for f in FIELDS if r["score"][f] in ("WRONG", "BUG")]
    for i, f in wr:
        cl = WRONG_CLASS.get((i, f), ("unclassed", ""))
        L.append(f"- `{i}` {f}: **{cl[0]}**. {cl[1]}.")
    wr_any = sorted({(r["id"], f) for k, rows in v["rows"].items() for r in rows for f in FIELDS
                     if r["score"][f] in ("WRONG", "BUG")})
    L += ["None at NEW under rule 5." if not wr else "",
          f"WRONG fields in any pin, scoring or row of this file: {len(wr_any)}"
          + (" (" + ", ".join(f"`{i}` {f}" for i, f in wr_any) + ")." if wr_any else "."), "",
          "### Stated readings (NEW, row P)", ""]
    inst = {r["id"]: r for r in v["rows"]["NEW/instance"]}
    L += _table(["id", "expected (alone / hyp.)", "quantifier_kind", "states_sentence", "components (named verdicts)",
                 "instance verdict", "rule-5 quantifiers used", "sentence verdict", "score (alone / hyp.)",
                 "instance score (alone / hyp.)"],
                [[f"`{r['id']}`", f"{r['expected']['alone']} / {r['expected']['with_hypotheses']}",
                  a["quantifier_kind"], a["states_sentence"], ", ".join(f"{x.get('claim', '-')}: {x['named']}"
                                                                         for x in a["components"]),
                  a["instance_verdict"], "; ".join(f"{q['param']}: {q['quantifier']}" for q in a["rule5_narrowed"]),
                  a["verdict"], f"{r['score']['alone']} / {r['score']['with_hypotheses']}",
                  f"{inst[r['id']]['score']['alone']} / {inst[r['id']]['score']['with_hypotheses']}"]
                 for r in v["rows"]["NEW"] for a in r["readings"]])
    L += ["", "Rule-5 parameter judgments (is the narrowed parameter the one quantifier_kind describes; "
          "`PARAM_MATCH` in run_v3.py, fixed before the first run):", ""]
    L += [f"- `{i}`, '{p}': {'matches ' + repr(m) if m else 'not that parameter: not recorded (UNKNOWN)'}; {why}."
          for (i, p), (m, why) in PARAM_MATCH.items()]
    L += ["", "### Coverage per property tag (NEW, rule 5, row P)", ""]
    L += _table(["property", "items", "stated", "decided fields", "MATCH", "WRONG", "SPEC_ERROR", "NOT_STATABLE", "GAP",
                 "UNSCORED"],
                [[x["property"], x["items"], x["stated"], x["decided_fields"], x["match"], x["wrong"], x["spec_error"],
                  x["not_statable"], x["gap"], x["unscored"]] for x in v["by_property"]])
    L += ["", "### Coverage per source (NEW, rule 5, row P)", ""]
    L += _table(["source", "items", "stated", "decided fields", "MATCH", "WRONG", "GAP", "UNSCORED"],
                [[f"`{x['source']}`", x["items"], x["stated"], x["decided_fields"], x["match"], x["wrong"], x["gap"],
                  x["unscored"]] for x in v["by_source"]])
    # pins
    pd = v["pin_diff"]
    L += ["", "## Two pins", ""]
    L += _table(["pin", "checker commit", "checker root", "physverify imported from", "narrowing module", "Lean store",
                 "timeout", "seed"],
                [[p, f"`{x['checker_commit'][:7]}`", f"`{x['checker_root']}`", f"`{x['physverify_file']}`",
                  f"`{x['narrowing_file']}`", f"`{x['lean_store']}`", x["timeout"], json.dumps(x["seed"])]
                 for p, x in pins.items()])
    L += ["", "Both pins ran from throwaway `git worktree add --detach` checkouts outside the repository "
          "(`/tmp/w0146-pin-new` at 9dcb0f4, `/tmp/w0146-pin-old` at 52bcced), removed afterwards; never from the "
          "working tree. Each in its own subprocess: `python -S` (the venv's editable `.pth` for this tree is not "
          "read), PYTHONPATH = <checker root>:<venv site-packages>, a clean environment. Each subprocess asserted "
          "that `physverify.__file__` and the narrowing module lie under its root and that the root's HEAD is its "
          "pin with no local changes; a test asserts the two paths differ. narrowing.py exists at both pins, so each "
          "pin's rule-5 verdicts come from its own module.", "",
          f"Timeout per spec: {pins['NEW']['timeout']} at both pins (v2's run_v2.py set none). TIMEOUT fields: "
          f"{n['all']['timeout']} at NEW, {o['all']['timeout']} at OLD. Determinism: NEW was run twice; the two "
          f"verdict files are byte-identical: {'yes' if v['rerun_identical'] else 'NO'} "
          "(`verdicts_new.json`, `verdicts_new_rerun.json`).", "",
          f"Per-verdict differences between OLD and NEW, over {pd['verdicts']} named verdicts in {pd['groups']} groups "
          f"of A1's readings: {len(pd['components'])} component differences and {len(pd['readings'])} reading "
          "differences.", ""]
    if pd["components"]:
        L += _table(["group", "claim", "what", "OLD", "NEW", "cause", "note"],
                    [[f"`{x['group']}`", x["claim"], x["what"], x["OLD"], x["NEW"], x["cause"], x["why"]]
                     for x in pd["components"]])
    if pd["readings"]:
        L += ["", "Per reading:", ""]
        L += _table(["id", "reading", "OLD instance", "NEW instance", "OLD sentence (rule 5)", "NEW sentence (rule 5)",
                     "claim kinds", "cause"],
                    [[f"`{x['id']}`", x["index"], x["OLD"], x["NEW"], x["OLD_sentence"], x["NEW_sentence"],
                      ", ".join(x["claims"]), x["cause"]] for x in pd["readings"]])
    L += ["", "The checker changes in 52bcced..9dcb0f4 (`git log -- physverify/ lean/ "
          "papers/scheme-claims/measure_lean.py`), and what each could move:", ""]
    L += [f"- `{cm}`: {what}; claim kinds affected: {', '.join(sorted(k)) or 'none'}" for cm, what, k in RANGE]
    L += ["", "### Lean status (Lean not run)", "",
          "For each of A1's verdicts, the pin's measured status where the theorem text the checker writes matches one "
          "in that pin's store (OLD: `lean_measured_f09a5cb.json`, NEW: `lean_measured_dcb4d09.json`, each read from "
          "its pin's tree). The checker's Lean calls were answered from the store by the pin's own "
          "`measure_lean.Replay`; no Lean process ran. 'not measured': the checker states a theorem whose text no "
          "measured run has. 'Python-only': the deciding checks state no Lean theorem, or the verdict's label needs "
          "more than its checks' theorems.", ""]
    L += _table(["spec", "claim", "verdict (NEW)", "guarantee (NEW)", "Lean at NEW", "verdict (OLD)", "Lean at OLD",
                 "detail (NEW)"],
                [[f"`{x['spec']}`", x["claim"], x["verdict"], x["guarantee"][:120], x["NEW"], x["OLD_verdict"],
                  x["OLD"], x["detail"][:160]] for x in v["lean"]])
    kc = sum(x["NEW"] == "kernel-checked" for x in v["lean"])
    L += ["", f"Kernel-checked verdicts at NEW: {kc} of {len(v['lean'])}; the others are exact-Python only "
          "(Fraction arithmetic), with the Lean status above.", ""]
    # agreement
    a = v["agreement"]
    L += ["## Reader agreement (A1 vs A2, the 12-item subset)", "",
          f"- (i) same statable / not decision: {a['same_statable_items']}/{a['items']} items, "
          f"{a['same_statable_fields']}/{a['fields']} fields.",
          f"- (ii) fields both left unformalized: {a['both_unformalized_fields']}; same primary reason code: "
          f"{a['same_primary_reason']}/{a['both_unformalized_fields']}.",
          f"- (iii) fields both formalized: {a['both_formalized_fields']}; same claim kinds and quantifiers: "
          f"{a['same_kinds_quantifiers']}/{a['both_formalized_fields']}; then same verdict-relevant parameters: "
          f"{a['same_parameters']}/{a['both_formalized_fields']}; same states_sentence: "
          f"{a['same_states_sentence']}/{a['both_formalized_fields']}.",
          "- states_sentence of A2's readings: " + (", ".join(f"`{i}` {s}" for s, i in a["a2_readings_states_sentence"])
                                                    or "none") + ".", "",
          f"Disagreements ({a['policy_disagreements']} of {len(a['disagreements'])} explained by the reading-policy "
          "ambiguity A2 flagged: one reader left a class theorem unformalized as scheme-class, the other narrowed it "
          "to an instance; the team did not resolve it before scoring, and the readings stand as written):", ""]
    L += _table(["id", "field", "A1", "A2", "policy ambiguity"],
                [[f"`{d['id']}`", d["field"], d["A1"], d["A2"], "yes" if d["policy"] else "no"]
                 for d in a["disagreements"]])
    L += ["", "### Reading sensitivity (NEW checker on A2's readings, rule 5, row P; not part of the headline)", ""]
    s2 = v["a2_sensitivity"]
    L += _table(["id", "field", "A2 instance verdict", "A2 sentence verdict", "A2 score", "A2 instance score",
                 "A1 score"],
                [[f"`{s['id']}`", s["field"], s["A2_instance"], s["A2_verdict"], s["A2_score"], s["A2_instance_score"],
                  s["A1_score"]] for s in s2])
    L += ["", f"A2's readings score as A1's on {sum(s['A2_score'] == s['A1_score'] for s in s2)}/{len(s2)} of the "
          f"fields A2 stated. A2 MATCH: {sum(s['A2_score'] == 'MATCH' for s in s2)}; A1 MATCH on the same fields: "
          f"{sum(s['A1_score'] == 'MATCH' for s in s2)}.", ""]
    for r in v["a2_rule5"]:
        L.append(f"A2 `{r['id']}`: quantifier_kind {r['quantifier_kind']}; rule-5 quantifiers used: "
                 + "; ".join(f"{q['param']}: {q['quantifier']} (reader: {q['reader_quantifier']})"
                             for q in r["rule5_narrowed"]) + f"; instance {r['instance_verdict']}, sentence "
                 f"{r['verdict']}.")
    L += [""]
    # confounds
    L += ["## Confounds and limitations", ""]
    L += [f"{i}. {x.format(**v['stats'])}" for i, x in enumerate(CONFOUNDS, 1)]
    od = v["override_demo"]
    L += ["", "## Overrides", "",
          "Overrides are deep-merged into the base spec (scorer code; no spec repairs). A2's overrides on the dev "
          "upwind spec keep the other claims: "
          + "; ".join(f"`{json.dumps(x['override'])}` for {x['claim']} gives claims `{json.dumps(x['merged_claims'])}`"
                      for x in od["a2_merged_claims"]) + ". "
          f"The v2 demonstration override `{json.dumps(od['component']['override'])}` gives "
          f"von_neumann_stable_under_cfl {od['merged']} merged and {od['base']} on the base spec (a test asserts both).",
          "", "## SPEC_ERROR and syntax fixes", "",
          f"SPEC_ERROR fields (NEW, rule 5, P, all): {n['all']['spec_error']}. Syntax-only fixes: "
          + ("none." if not SYNTAX_FIXES else ""), ""]
    for s, diff in SYNTAX_FIXES:
        L += [f"- `{s}`:", "```diff", diff, "```"]
    L += ["## Checker bugs and re-score", ""]
    if not CHECKER_BUGS:
        L += ["No checker bug was found while scoring, so there is no re-score section, and the headline is the first "
              "run.", ""]
    L += ["## Post-hoc (not part of any result above)", ""] + POSTHOC + ["", "## Freeze", "",
          "Asserted by `frozen_errors()` before anything ran, and on the record by `tests/test_outside_v3_scores.py`: "
          f"items.jsonl equals its blob at `{FROZEN[:7]}`; readings.json and readings_a2.json equal their readings "
          f"commits (`{READINGS_COMMITS['readings.json'][:7]}`, `{READINGS_COMMITS['readings_a2.json'][:7]}`, each "
          "the last commit touching its file) byte for byte; specs/ and SENSITIVITY.json equal the translation commit "
          f"(`{pins['NEW']['translation_commit'][:7]}`), which precedes the first commit with a verdicts file; the "
          f"rule commit `{RULE_COMMIT}` is an ancestor of the freeze."]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
