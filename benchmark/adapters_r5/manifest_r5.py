"""Round 5 adapter manifest (benchmark/ARTIFACT_PREREG.md s15, 15.B3 FREEZE and the CLARIFICATION's ADAPTER
BLINDNESS sequence): unpack the clean-room outputs, collect adapters, resolution records and smoke logs into one
manifest, and check it before the first probe.

    uv run python benchmark/adapters_r5/manifest_r5.py unpack --output adapter_r5.json --inputs INPUT_DIR \
        --to benchmark/adapters_r5/adapters/<key>/attempt<k>
    uv run python benchmark/adapters_r5/manifest_r5.py key --repo owner/name --function 'API name'
    uv run python benchmark/adapters_r5/manifest_r5.py collect [--root R] [--out M]
    uv run python benchmark/adapters_r5/manifest_r5.py check [--root R] [--manifest M] [--freeze COMMIT]

LAYOUT. benchmark/adapters_r5/adapters/<key>/attempt1/ and, after a failed smoke check only, attempt2/ (the
rewrite). An attempt holds attempt.json (repository, record commit, function string, inputs MANIFEST sha256,
rewrite flag, sha256 of the clean-room output), resolution.json, the adapter file when there is one (adapter.py or
adapter.jl, byte-identical to the source in the clean-room output) and smoke.json (smoke.py's log) once the smoke
check has run. <key> = <owner>__<name>__<slug of the function>__<first 10 hex of sha256(function)>.

STATUS of an entry (from its attempts, in order; no other outcome):
  NOT REACHED (resolution)     the last attempt's resolution is NOT REACHED (sub_code 'resolution')
  NOT REACHED (excluded_dir)   the same, and the function string's name matches only population candidates inside
                               directories the subtree excludes (EXCLUDED_CANDIDATES.json; sub_code
                               'excluded_dir: <dir>'); counted apart from resolution failures (s15 ADAPTER RULES)
  NO ADAPTER: compiled         the resolution cites a compiled-language file (OUT OF DOMAIN 'compiled', 15.A5)
  UNKNOWN (adapter): no fixed-dt entry
  PENDING SMOKE                an adapter without a smoke log (check refuses)
  PENDING REWRITE              attempt1's smoke check failed and there is no attempt2 (check refuses)
  READY                        the smoke check of the last attempt passed: this adapter is the one frozen
  UNKNOWN (adapter)            attempt2's smoke check failed too (the CLARIFICATION: a second failure)
  NOT RUN (environment)        smoke.py could not run it (environment not OK); no rewrite. # S15-OPEN
An entry resolved with a '"what": "default method/order"' choice (CONTRACT.md) has default_config true: the stage B
verdict labels it DEFAULT-CONFIG (s15 ADAPTER RULES; benchmark/claims_r5/verdict_r5.py). The manifest also carries,
per repository, the population candidates inside excluded directories (SUBTREE_SIZES.json) for the report.
A second attempt is allowed only after a failed first smoke check, must be a rewrite (its inputs had TRACEBACK.txt)
and there is never a third.

CHECK refuses (exit 1, every reason listed) if: the manifest differs from a fresh collect; any PENDING entry; any
adapter file's sha256 differs from the one its smoke log names; any smoke log, adapter, resolution or attempt file
is uncommitted or modified in the working tree; any of them was last changed by a commit that is not an ancestor of
the freeze commit (git order); a smoke log was last changed in the freeze commit itself (the smoke result must be
committed BEFORE the freeze; # S15-OPEN: 'before' read as a strictly earlier commit); or the manifest at the
freeze commit differs from the one checked. The freeze commit is --freeze, else the last commit that changed the
manifest file.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ADAPTERS_REL = "benchmark/adapters_r5/adapters"
MANIFEST_REL = "benchmark/adapters_r5/manifest_r5.json"
SCHEMA = "adapters_r5/manifest v1"
ATTEMPT_SCHEMA = "adapters_r5/attempt v1"
TOOLING = ("benchmark/adapters_r5/make_adapter_inputs.py", "benchmark/adapters_r5/pack_output.py",
           "benchmark/adapters_r5/CONTRACT.md", "benchmark/adapters_r5/templates/adapter_template.py",
           "benchmark/adapters_r5/templates/adapter_template.jl", "benchmark/adapters_r5/ADAPTER_WRITER_BRIEF.md",
           "benchmark/adapters_r5/REWRITE_BRIEF.md", "benchmark/adapters_r5/smoke.py",
           "benchmark/adapters_r5/smoke_run.py", "benchmark/adapters_r5/smoke_run.jl",
           "benchmark/adapters_r5/manifest_r5.py", "benchmark/adapters_r5/EXCLUDED_CANDIDATES.json",
           "benchmark/adapters_r5/SUBTREE_SIZES.json", "benchmark/stepmap/sb.sh")

NOT_REACHED = "NOT REACHED (resolution)"
NOT_REACHED_EXCLUDED = "NOT REACHED (excluded_dir)"
EXCLUDED_JSON = HERE / "EXCLUDED_CANDIDATES.json"
SUBTREE_SIZES_JSON = HERE / "SUBTREE_SIZES.json"
COMPILED = "NO ADAPTER: compiled"
NO_FIXED_DT = "UNKNOWN (adapter): no fixed-dt entry"
PENDING_SMOKE = "PENDING SMOKE"
PENDING_REWRITE = "PENDING REWRITE"
READY = "READY"
UNKNOWN_ADAPTER = "UNKNOWN (adapter)"
NOT_RUN = "NOT RUN (environment)"
PENDING = (PENDING_SMOKE, PENDING_REWRITE)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


PACK = _load("pack_output_for_manifest_r5", HERE / "pack_output.py")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256(path) -> str:
    return sha256_bytes(Path(path).read_bytes())


def key_of(repo: str, function: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "-", function).strip("-")[:40] or "x"
    return f"{repo.replace('/', '__')}__{slug}__{sha256_bytes(function.encode('utf-8'))[:10]}"


def _dump(obj) -> str:
    return json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


# ---------------------------------------------------------------- unpack

def unpack(output: Path, inputs: Path, to: Path) -> dict:
    """Write one attempt folder from a clean-room output and its input folder. Refuses a changed input folder, an
    output that names other inputs, a record pack_output.py would refuse, or an existing attempt folder."""
    mk = _load("make_adapter_inputs_for_manifest_r5", HERE / "make_adapter_inputs.py")
    bad = mk.check_folder(inputs)
    if bad:
        raise SystemExit(f"the input folder differs from its MANIFEST: {bad}")
    man_b = (inputs / "MANIFEST.json").read_bytes()
    man = json.loads(man_b)
    doc = json.loads(output.read_text(encoding="utf-8"))
    if doc.get("schema") != PACK.OUT_SCHEMA or doc.get("inputs_manifest_sha256") != sha256_bytes(man_b):
        raise SystemExit("the output is not a pack_output.py output of these inputs")
    function = (inputs / "FUNCTION.txt").read_text(encoding="utf-8")
    ad = doc["adapter"]
    probs = PACK.problems(doc["resolution"], function, str(inputs / "src"), None if ad is None else ad["source"])
    if probs:
        raise SystemExit(f"the resolution record breaks CONTRACT.md: {probs}")
    if ad is not None and (ad["file"] != doc["resolution"]["adapter_file"] or
                           sha256_bytes(ad["source"].encode("utf-8")) != ad["sha256"]):
        raise SystemExit("the adapter in the output does not match its own record")
    k = re.fullmatch(r"attempt([12])", to.name)
    if not k:
        raise SystemExit("--to must end in attempt1 or attempt2")
    if to.exists():
        raise SystemExit(f"{to} exists")
    rewrite = (inputs / "TRACEBACK.txt").exists()
    if (k.group(1) == "2") != rewrite:
        raise SystemExit("attempt2 is exactly the rewrite (inputs with TRACEBACK.txt); attempt1 never is")
    to.mkdir(parents=True)
    att = {"schema": ATTEMPT_SCHEMA, "repo": man["repo"], "record_commit": man["record_commit"],
           "tree_sha256": man["tree_sha256"], "function": function, "inputs_manifest_sha256": sha256_bytes(man_b),
           "output_sha256": sha256(output), "rewrite": rewrite}
    (to / "attempt.json").write_text(_dump(att), encoding="utf-8")
    (to / "resolution.json").write_text(_dump(doc["resolution"]), encoding="utf-8")
    if ad is not None:
        (to / ad["file"]).write_bytes(ad["source"].encode("utf-8"))
    return att


# ---------------------------------------------------------------- collect

def _rel(root: Path, p: Path) -> str:
    return p.relative_to(root).as_posix()


def _attempt(root: Path, d: Path) -> dict:
    att = json.loads((d / "attempt.json").read_text(encoding="utf-8"))
    res = json.loads((d / "resolution.json").read_text(encoding="utf-8"))
    a = {"dir": _rel(root, d), "attempt": _rel(root, d / "attempt.json"), "attempt_sha256": sha256(d / "attempt.json"),
         "resolution": _rel(root, d / "resolution.json"), "resolution_sha256": sha256(d / "resolution.json"),
         "rewrite": att["rewrite"], "status": res["status"], "adapter": None, "adapter_sha256": None,
         "smoke": None, "smoke_sha256": None, "smoke_status": None, "smoke_adapter_sha256": None, "_att": att,
         "_res": res}
    if res.get("adapter_file"):
        p = d / res["adapter_file"]
        a["adapter"] = _rel(root, p)
        a["adapter_sha256"] = sha256(p) if p.exists() else None
    if (d / "smoke.json").exists():
        s = json.loads((d / "smoke.json").read_text())
        a.update({"smoke": _rel(root, d / "smoke.json"), "smoke_sha256": sha256(d / "smoke.json"),
                  "smoke_status": s["result"]["status"], "smoke_adapter_sha256": s.get("adapter_sha256")})
    return a


def entry_status(atts: list[dict]) -> tuple[str, int | None, list[str]]:
    """-> (status, index of the attempt it rests on, problems)."""
    probs = []
    if not atts or atts[0]["dir"].split("/")[-1] != "attempt1":
        return PENDING_SMOKE, None, ["no attempt1"]
    if len(atts) > 2:
        probs.append("more than two attempts")
    for i, a in enumerate(atts):
        if a["rewrite"] != (i == 1):
            probs.append(f"{a['dir']}: rewrite flag wrong for attempt{i + 1}")
    if atts[0]["_att"]["function"] != atts[-1]["_att"]["function"] or \
            atts[0]["_att"]["repo"] != atts[-1]["_att"]["repo"]:
        probs.append("attempts differ in repository or function string")
    for i, a in enumerate(atts):
        res = a["_res"]
        last = i == len(atts) - 1
        if res["status"] == "NOT REACHED":
            if not last:
                probs.append(f"{a['dir']}: a NOT REACHED attempt is final; no rewrite after it")
            return NOT_REACHED, i, probs
        if res["adapter_file"] is None:
            if not last:
                probs.append(f"{a['dir']}: an attempt without an adapter is final; no rewrite after it")
            return (COMPILED if res["no_adapter_reason"] == "compiled" else NO_FIXED_DT), i, probs
        if a["smoke_status"] is None:
            if not last:
                probs.append(f"{a['dir']}: a rewrite exists but this attempt has no smoke log")
            return PENDING_SMOKE, i, probs
        if a["smoke_status"] == "pass":
            if not last:
                probs.append(f"{a['dir']}: passed its smoke check but a rewrite exists")
            return READY, i, probs
        if a["smoke_status"] == "not run":
            if not last:
                probs.append(f"{a['dir']}: not run (environment) but a rewrite exists")
            return NOT_RUN, i, probs
        # fail
        if i == 1:
            return UNKNOWN_ADAPTER, i, probs
        if last:
            return PENDING_REWRITE, i, probs
    return PENDING_SMOKE, None, probs + ["unreachable"]


def function_name(function: str) -> str | None:
    """The name a function string calls: the last component of its leading dotted name, before any '(' or space
    ('Pkg.Mod.f!(x; order=3)' -> 'f!', 'solve(prob, M())' -> 'solve'). S15-OPEN: this one name is what is matched
    against population candidates for EXCLUDED DIRECTORY."""
    m = re.match(r"\s*([A-Za-z_][A-Za-z0-9_!]*(?:\.[A-Za-z_][A-Za-z0-9_!]*)*)", function or "")
    return m.group(1).split(".")[-1] if m else None


def load_excluded(path: Path = EXCLUDED_JSON) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))["repositories"] if path.exists() else {}


def excluded_dir_code(repo: str, function: str, excluded: dict) -> str | None:
    """s15 ADAPTER RULES, EXCLUDED DIRECTORY: 'excluded_dir: <dir>' when the function string's name matches a dotted
    component of an in-scope population candidate inside an excluded directory and of no candidate the subtree keeps
    (the step map lives ONLY in an excluded directory); several directories are joined with ', '. None otherwise."""
    r = excluded.get(repo)
    name = function_name(function)
    if not r or not name or name in r["kept_names"]:
        return None
    dirs = sorted({c["dir"] for c in r["outside_candidates"] if name in c["qualname"].split(".")})
    return f"excluded_dir: {', '.join(dirs)}" if dirs else None


def excluded_counts(path: Path = SUBTREE_SIZES_JSON) -> dict:
    """Per repository: population candidates inside excluded directories / in-scope candidates (SUBTREE_SIZES.json,
    the counts the ADAPTER RULES line quotes); for report_r5."""
    doc = json.loads(path.read_text(encoding="utf-8"))
    return {repo: {"outside": r["candidates"]["outside"], "in_scope": r["candidates"]["in_scope"]}
            for repo, r in sorted(doc["repositories"].items())}


def collect(root: Path = ROOT, excluded: dict | None = None) -> dict:
    """excluded: EXCLUDED_CANDIDATES.json's repositories (default: the committed file beside this script)."""
    excluded = load_excluded() if excluded is None else excluded
    base = root / ADAPTERS_REL
    entries = {}
    for kd in sorted(p for p in base.iterdir() if p.is_dir()) if base.exists() else []:
        atts = [_attempt(root, d) for d in sorted(kd.iterdir()) if d.is_dir() and d.name.startswith("attempt")]
        status, idx, probs = entry_status(atts)
        att0 = atts[0]["_att"] if atts else {}
        e = {"key": kd.name, "repo": att0.get("repo"), "record_commit": att0.get("record_commit"),
             "function": att0.get("function"), "status": status, "problems": probs,
             "attempts": [{k: v for k, v in a.items() if not k.startswith("_")} for a in atts]}
        if status == NOT_REACHED:
            code = excluded_dir_code(e["repo"], e["function"], excluded)
            e["sub_code"] = code or "resolution"
            if code:
                e["status"] = NOT_REACHED_EXCLUDED
        if idx is not None:
            a = atts[idx]
            res = a["_res"]
            dflt = [c for c in res["choices"] if c.get("what") == PACK.DEFAULT_CONFIG_WHAT]
            e.update({"final_attempt": idx + 1, "language": res["language"], "step_site": res["step_site"],
                      "call_path": res["call_path"], "contract": res["contract"], "choices": res["choices"],
                      "default_config": bool(dflt) and res["status"] == "RESOLVED",
                      "adapter": a["adapter"] if status == READY else None,
                      "adapter_sha256": a["adapter_sha256"] if status == READY else None,
                      "language_label": "language from resolution, not docs"})
        if atts and kd.name != key_of(e["repo"], e["function"]):
            probs.append("folder name is not key_of(repo, function)")
        entries[kd.name] = e
    counts: dict[str, int] = {}
    for e in entries.values():
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    return {"schema": SCHEMA, "what": "round 5 adapters: every (repository, function string) with its attempts, "
                                      "resolution, adapter and smoke log (benchmark/adapters_r5/manifest_r5.py)",
            "tooling_sha256": {p: sha256(root / p) for p in TOOLING if (root / p).exists()},
            "counts": dict(sorted(counts.items())), "entries": entries,
            "excluded_dir_candidates": excluded_counts()}


def write_manifest(root: Path = ROOT, out: Path | None = None) -> dict:
    doc = collect(root)
    (out or root / MANIFEST_REL).write_text(_dump(doc), encoding="utf-8")
    return doc


# ---------------------------------------------------------------- check

def _git(root: Path, *args, check=True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=check)


def last_commit(root: Path, rel: str) -> str | None:
    out = _git(root, "log", "-1", "--format=%H", "--", rel).stdout.strip()
    return out or None


def is_ancestor(root: Path, a: str, b: str) -> bool:
    return _git(root, "merge-base", "--is-ancestor", a, b, check=False).returncode == 0


def check(root: Path = ROOT, manifest_rel: str = MANIFEST_REL, freeze: str | None = None) -> list[str]:
    """Every reason to refuse the freeze (empty list = the manifest may be used for the first probe)."""
    bad = []
    mpath = root / manifest_rel
    if not mpath.exists():
        return [f"no manifest at {manifest_rel}"]
    man_text = mpath.read_text(encoding="utf-8")
    man = json.loads(man_text)
    fresh = collect(root)
    if fresh != man:
        bad.append("the manifest differs from a fresh collect (an adapter, record or smoke log changed, or one was "
                   "added or removed)")
    freeze = freeze or last_commit(root, manifest_rel)
    if freeze is None:
        bad.append("the manifest is not committed: no freeze commit")
    else:
        freeze = _git(root, "rev-parse", freeze).stdout.strip()
        at = _git(root, "show", f"{freeze}:{manifest_rel}", check=False)
        if at.returncode != 0 or at.stdout != man_text:
            bad.append(f"the manifest at the freeze commit {freeze[:12]} differs from the one checked")
    dirty = _git(root, "status", "--porcelain", "--", ADAPTERS_REL, manifest_rel).stdout.strip()
    if dirty:
        bad.append(f"uncommitted changes: {dirty.splitlines()}")
    for key, e in man["entries"].items():
        if e["status"] in PENDING:
            bad.append(f"{key}: {e['status']}")
        for p in e.get("problems", []):
            bad.append(f"{key}: {p}")
        for a in e["attempts"]:
            files = [a["attempt"], a["resolution"]] + [x for x in (a["adapter"], a["smoke"]) if x]
            if a["adapter"]:
                cur = sha256(root / a["adapter"]) if (root / a["adapter"]).exists() else None
                if a["smoke"] and a["smoke_adapter_sha256"] != cur:
                    bad.append(f"{key}: {a['adapter']} sha256 {str(cur)[:12]} differs from the one its smoke log "
                               f"names ({str(a['smoke_adapter_sha256'])[:12]})")
            if freeze is None:
                continue
            for rel in files:
                c = last_commit(root, rel)
                if c is None:
                    bad.append(f"{key}: {rel} is not committed")
                elif not is_ancestor(root, c, freeze):
                    bad.append(f"{key}: {rel} was last changed in {c[:12]}, later than the freeze commit "
                               f"{freeze[:12]} (git order)")
                elif rel == a["smoke"] and c == freeze:
                    bad.append(f"{key}: {rel} is committed in the freeze commit itself; the smoke result must be "
                               f"committed before the freeze")
    return bad


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("unpack")
    u.add_argument("--output", required=True)
    u.add_argument("--inputs", required=True)
    u.add_argument("--to", required=True)
    k = sub.add_parser("key")
    k.add_argument("--repo", required=True)
    k.add_argument("--function", required=True)
    c = sub.add_parser("collect")
    c.add_argument("--root", default=str(ROOT))
    c.add_argument("--out")
    ch = sub.add_parser("check")
    ch.add_argument("--root", default=str(ROOT))
    ch.add_argument("--manifest", default=MANIFEST_REL)
    ch.add_argument("--freeze")
    a = ap.parse_args(argv)
    if a.cmd == "unpack":
        att = unpack(Path(a.output), Path(a.inputs), Path(a.to))
        print(json.dumps({k: att[k] for k in ("repo", "function", "rewrite")}))
    elif a.cmd == "key":
        print(key_of(a.repo, a.function))
    elif a.cmd == "collect":
        doc = write_manifest(Path(a.root), Path(a.out) if a.out else None)
        print(json.dumps(doc["counts"]))
    elif a.cmd == "check":
        bad = check(Path(a.root), a.manifest, a.freeze)
        print(json.dumps({"ok": not bad, "refused": bad}, indent=1))
        return 1 if bad else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
