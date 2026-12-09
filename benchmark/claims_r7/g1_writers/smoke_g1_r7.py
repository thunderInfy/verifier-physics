"""Round 7, G1: after the two writer sessions (spawn_g1_writers.sh) for Trixi.jl #0 and #1: unpack, the round 6 smoke
under the G1 launch, rewrite folders and script, freeze (PREREG_R7.md, 2026-12-09 entry "Round 7, G1: adapter writers
...", item 1).

    uv run python benchmark/claims_r7/g1_writers/smoke_g1_r7.py unpack
        verify each writer's out/<folder>/adapter_r6.json (schema, inputs MANIFEST sha256 = inputs.json's, adapter
        sha256) and unpack adapter.jl + resolution.json beside it (queue_r6.verify_record / unpack_record)
    uv run python benchmark/claims_r7/g1_writers/smoke_g1_r7.py smoke [--from-built /tmp/r7_g1_inputs | --clones C]
        the round 6 smoke of every key (queue_r6.smoke_key: Float64 call + probe-typed call, 1200 s per call) under
        the G1 launch, then of a rewrite where one exists; writes SMOKE_G1_R7.json / .md; a first attempt that FAILs
        gets its rewrite folder under /tmp/r7_g1_rewrite_inputs (the G1 input folder plus TRACEBACK.txt)
    uv run python benchmark/claims_r7/g1_writers/smoke_g1_r7.py rewrite-script
        spawn_g1_rewrites.sh: one clean-room rewrite per FAIL key (REWRITE_BRIEF_G1_R7.md), only if a key failed
    uv run python benchmark/claims_r7/g1_writers/smoke_g1_r7.py freeze [--check]
        FREEZE_G1_R7.json: per key the adapter the probe gets (or UNKNOWN (adapter) after a failed rewrite), its
        sha256, and the sha256 of the probe code; commit it before any probe

THE SMOKE OVERRIDE (w0956's doubt 3). Round 6's smoke runs a Julia adapter under benchmark/stepmap/sb.sh with the
round 3 project of the repository. These two keys are probed under sb_g1.sh with the round 7 project and depot
(probe_g1_r7.py), so their smoke must run there too, or a load/step failure would be judged in another environment.
`g1_smoke()` is a wrapper, nothing pinned is edited: for its duration the smoke's own harvest module instance
(smoke_r6 loads one) runs every sandboxed call under sb_g1.sh with --project=<r7>/jl (probe_g1_r7.g1_launch, without
the runner swap: the smoke runners are round 6's, unchanged), and the smoke's environment check reads the round 7 tree
(g1_env_check) instead of the round 3 one. Every other key's smoke launch is unchanged (smoke_fn_for returns round 6's
own call; tests/test_smoke_g1_r7.py compares the launch of every round 6 key).

The smoke does not compute or compare the member hash: it loads the adapter and steps it (round 6's runners), and the
one-rewrite rule applies only to its load/step failures. Member mismatch, member not exposed and member not used are
probe outcomes (probe_g1_r7.py), never a rewrite.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
import shlex
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R7 = HERE.parent
ROOT = R7.parents[1]
G1M = R7 / "g1_member"
A6 = ROOT / "benchmark/adapters_r6"


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


P = _load("probe_g1_r7_for_smoke", G1M / "probe_g1_r7.py")
MI = _load("make_g1_inputs_for_smoke", HERE / "make_g1_inputs.py")
QR6 = _load("queue_r6_for_g1_smoke", A6 / "queue_r6.py")
S6 = QR6.smoke_mod()
S5 = S6.S5

OUT = HERE / "out"                                   # the writers' --save-as folders (make_g1_inputs.SAVE_BASE)
REWRITE_ROOT = Path("/tmp/r7_g1_rewrite_inputs")
REWRITE_DIR = "rewrite"                              # out/<folder>/rewrite/adapter_r6.json: the rewrite's output
REWRITE_BRIEF = "benchmark/claims_r7/g1_writers/REWRITE_BRIEF_G1_R7.md"
REWRITE_SCRIPT = HERE / "spawn_g1_rewrites.sh"
SMOKE_JSON, SMOKE_MD = HERE / "SMOKE_G1_R7.json", HERE / "SMOKE_G1_R7.md"
FREEZE = HERE / "FREEZE_G1_R7.json"
SCHEMA = "claims_r7/g1 smoke v1"
FREEZE_SCHEMA = "claims_r7/g1 freeze v1"
UNKNOWN_ADAPTER = "UNKNOWN (adapter)"
R7_MARKERS = ("done.src", "done.instantiate", "done.precompile", "done.using")
PROBE_CODE = [G1M / n for n in ("probe_g1_r7.py", "member_r7.py", "member.jl", "member_hash.jl", "member_hook.jl",
                                "probe_g1_main.jl", "run_probe_g1.jl", "sb_g1.sh")] + [
    G1M / "claim_0" / "MEMBER.txt", G1M / "claim_1" / "MEMBER.txt"]


def _sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _rel(p) -> str:
    return Path(p).resolve().relative_to(ROOT).as_posix()


def _dump(doc) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


# ---------------------------------------------------------------- the launch override

def g1_env_check(repo, H=None):
    """round 6 smoke's env_check for the G1 environment: the round 7 tree of the probe (probe_g1_r7.R7_ROOT) has its
    install markers and its checkout is the record commit of population_archives.json. -> (ok, reason)."""
    if repo != P.REPO:
        return False, f"{repo} is not a G1 repository"
    arch = MI.mk().archives().get(repo)
    missing = [m for m in R7_MARKERS if not os.path.exists(os.path.join(P.R7_ROOT, m))]
    if missing:
        return False, f"round 7 environment markers missing: {missing}"
    co = os.path.join(P.R7_SRC, ".h3_commit")
    got = open(co).read().strip() if os.path.exists(co) else None
    if arch is None or got != arch["commit"]:
        return False, f"round 7 checkout {got} is not the record commit {arch and arch['commit']}"
    return True, None


@contextlib.contextmanager
def g1_smoke():
    """For the duration: the round 6 smoke runs under sb_g1.sh with the round 7 project (its harvest instance patched
    by probe_g1_r7.g1_launch, no runner swap) and checks the round 7 environment. Restored on exit."""
    env = S5.env_check
    S5.env_check = g1_env_check
    try:
        with P.g1_launch(runner=False, HM=S5._harvest()):
            yield
    finally:
        S5.env_check = env


def round6_smoke(adapter, out, repo, work):
    """queue_r6.smoke_key's own default call, unchanged."""
    return S6.smoke(adapter, out, repo=repo, work=work, timeout=QR6.SMOKE_TIMEOUT)


def g1_smoke_call(adapter, out, repo, work):
    with g1_smoke():
        return round6_smoke(adapter, out, repo, work)


def smoke_fn_for(folder: str):
    """The smoke call of a key folder: the G1 override for the two G1 keys, round 6's own call for every other."""
    return g1_smoke_call if P.is_g1(folder.split("/")[0]) else round6_smoke


# ---------------------------------------------------------------- keys, unpack, smoke

def record() -> dict:
    return json.loads(MI.INPUTS.read_text())


def k6(k: dict, folder: str | None = None, manifest_sha: str | None = None) -> dict:
    """A G1 inputs.json key in the form queue_r6.smoke_key reads."""
    return {"folder": folder or k["folder"], "repo": k["repo"], "function": k["function"], "scheme": k["scheme"],
            "r6_key": f"{k['repo']}|{k['function']}|{k['scheme'] if k['scheme'] is not None else MI.NULL_SCHEME}",
            "claims": [k["claim"]], "inputs_manifest_sha256": manifest_sha or k["inputs_manifest_sha256"]}


@contextlib.contextmanager
def g1_paths():
    """queue_r6's record paths (labels in the rows) name this folder's out/ instead of adapters_r6/adapters/."""
    rel = QR6.adapters_rel
    QR6.adapters_rel = lambda folder, name: f"{MI.SAVE_BASE}/{folder}/{name}"
    try:
        yield
    finally:
        QR6.adapters_rel = rel


def unpack(rec: dict | None = None, out: Path = OUT) -> dict:
    res = {}
    for k in (rec or record())["keys"]:
        kd = out / k["folder"]
        doc = json.loads((kd / MI.OUTPUT).read_text(encoding="utf-8"))
        bad = QR6.verify_record(doc, k["inputs_manifest_sha256"])
        if bad:
            raise SystemExit(f"{kd / MI.OUTPUT}: refused: {bad}")
        res[k["folder"]] = QR6.unpack_record(doc, kd)
    return res


def rewrite_folder(k: dict, traceback: str, root: Path = REWRITE_ROOT, clones=None, built=None) -> dict:
    """root/<folder>: the key's G1 input folder plus TRACEBACK.txt (make_g1_inputs.write_key). Kept if intact with
    this traceback; refused if it differs."""
    out = root / k["folder"]
    MK = MI.mk()
    if (out / "MANIFEST.json").exists():
        tb = out / "TRACEBACK.txt"
        if MK.check_folder(out) or not tb.exists() or tb.read_bytes() != traceback.encode("utf-8"):
            raise SystemExit(f"{out}: exists and is not this key's rewrite folder; remove it by hand to rebuild")
    else:
        if clones is None and built is None:
            raise SystemExit("a rewrite folder needs --clones or --from-built")
        MI.write_key(out, k, clones, {}, built, traceback=traceback)
        hits = MI.blindness_hits(MI.folder_files(out))
        if hits:
            raise SystemExit(f"{out}: forbidden markers in staged files: {hits[:10]}: refused")
    return {"inputs": str(out), "inputs_manifest_sha256": _sha(out / "MANIFEST.json"),
            "traceback_sha256": hashlib.sha256(traceback.encode("utf-8")).hexdigest(),
            "spawn": spawn_rewrite_line(k, root)}


def spawn_rewrite_line(k: dict, root: Path = REWRITE_ROOT) -> str:
    return " ".join(["office", "spawn", "--clean", "--title", shlex.quote(f"R7 G1 adapter {k['folder']} (rewrite)"),
                     "--task-file", REWRITE_BRIEF, "--file", shlex.quote(str(root / k["folder"])),
                     "--output", MI.OUTPUT,
                     "--save-as", shlex.quote(f"{MI.SAVE_BASE}/{k['folder']}/{REWRITE_DIR}/{MI.OUTPUT}")])


def smoke(rec: dict | None = None, out: Path = OUT, root: Path = REWRITE_ROOT, clones=None, built=None,
          smoke_fn=None, log=print) -> dict:
    """SMOKE_G1_R7.json's document. Per key: the first attempt's row (queue_r6.smoke_key under the G1 override); a
    FAIL gets its rewrite folder; when the rewrite's output exists, its row too. final: PASS (the adapter the probe
    gets), UNKNOWN (adapter) after a failed rewrite, or WAITING (a FAIL whose rewrite has not run)."""
    rec = rec or record()
    rows = []
    with g1_paths():
        for k in rec["keys"]:
            fn = smoke_fn or smoke_fn_for(k["folder"])
            row = QR6.smoke_key(k6(k), out, smoke=fn, log=log)
            row["claim"] = k["claim"]
            final, adapter = (row["overall"], row.get("adapter"))
            if row["overall"] == "FAIL":
                row["rewrite"] = rewrite_folder(k, row["traceback"], root, clones, built)
                rd = f"{k['folder']}/{REWRITE_DIR}"
                if (out / rd / MI.OUTPUT).exists():
                    rw = QR6.smoke_key(k6(k, rd, row["rewrite"]["inputs_manifest_sha256"]), out, smoke=fn, log=log)
                    row["rewrite_row"] = rw
                    final, adapter = ("PASS", rw.get("adapter")) if rw["overall"] == "PASS" else (UNKNOWN_ADAPTER, None)
                else:
                    final, adapter = "WAITING", None
            row["final"], row["final_adapter"] = final, adapter if final == "PASS" else None
            rows.append(row)
    return {"schema": SCHEMA,
            "what": "round 6 smoke (queue_r6.smoke_key) of the G1 writers' adapters under sb_g1.sh with the round 7 "
                    "project and depot (smoke_g1_r7.g1_smoke); no member hash is computed or compared",
            "inputs": {_rel(p): _sha(p) for p in (MI.INPUTS, Path(__file__), G1M / "sb_g1.sh", A6 / "queue_r6.py",
                                                 A6 / "smoke_r6.py")},
            "rows": rows}


def render_md(doc: dict, json_sha: str) -> str:
    L = ["# Round 7, G1: round 6 smoke of the two writers' adapters", "",
         "Generated by `benchmark/claims_r7/g1_writers/smoke_g1_r7.py smoke`; do not edit by hand.",
         f"PIN: sha256 of `SMOKE_G1_R7.json` = `{json_sha}`.", "",
         "Under sb_g1.sh with the round 7 project and depot; Float64 call and probe-typed call (round 6's runners); "
         "no member hash computed or compared.", "",
         "| claim | key | Float64 call | typed call | first attempt | rewrite | final | first error |",
         "|---|---|---|---|---|---|---|---|"]
    for r in doc["rows"]:
        rw = r.get("rewrite_row")
        L.append("| " + " | ".join(str(x).replace("|", "\\|") for x in (
            r["claim"], r["key"], r.get("float"), r.get("typed"), r["overall"],
            (rw["overall"] if rw else ("folder built" if r.get("rewrite") else "")), r["final"],
            r.get("first_error") or "")) + " |")
    L += ["", "## Inputs (sha256)", ""] + [f"- `{p}` `{s}`" for p, s in sorted(doc["inputs"].items())]
    return "\n".join(L) + "\n"


def write_smoke(doc: dict, out_dir: Path = HERE):
    jp = Path(out_dir) / SMOKE_JSON.name
    jp.write_text(_dump(doc), encoding="utf-8")
    (Path(out_dir) / SMOKE_MD.name).write_text(render_md(doc, _sha(jp)), encoding="utf-8")


def rewrite_script(doc: dict, root: Path = REWRITE_ROOT) -> str | None:
    fails = [r for r in doc["rows"] if r["overall"] == "FAIL"]
    if not fails:
        return None
    lines = ["#!/bin/sh",
             "# Round 7, G1: one clean-room rewrite per key whose writer's adapter failed the smoke (smoke_g1_r7.py",
             "# rewrite-script, from SMOKE_G1_R7.json); one rewrite per key, the session sees TRACEBACK.txt, never the",
             "# failed adapter (PREREG_R7.md, 2026-12-09 G1 writers entry, item 1). Run from the physics checkout.",
             "set -e"]
    for r in fails:
        folder = root / r["key"]
        if not (folder / "MANIFEST.json").exists() or _sha(folder / "MANIFEST.json") != \
                r["rewrite"]["inputs_manifest_sha256"]:
            raise SystemExit(f"{folder}: rewrite inputs not built or not the recorded ones; run `smoke` first")
        lines.append(r["rewrite"]["spawn"])
    return "\n".join(lines) + "\n"


def freeze_doc(smoke_doc: dict) -> dict:
    keys = []
    for r in smoke_doc["rows"]:
        e = {"claim": r["claim"], "key": r["key"], "final": r["final"], "adapter": r["final_adapter"]}
        if r["final"] == "PASS":
            e["adapter_sha256"] = _sha(ROOT / r["final_adapter"])
        keys.append(e)
    return {"schema": FREEZE_SCHEMA,
            "what": "the adapters the G1 probe gets (PREREG_R7.md, 2026-12-09 G1 writers entry); committed before any "
                    "probe of Trixi.jl #0 / #1",
            "smoke": {"path": _rel(SMOKE_JSON), "sha256": _sha(SMOKE_JSON)},
            "probe_code": {_rel(p): _sha(p) for p in PROBE_CODE},
            "keys": keys}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("unpack")
    s = sub.add_parser("smoke")
    s.add_argument("--root", default=str(REWRITE_ROOT))
    src = s.add_mutually_exclusive_group()
    src.add_argument("--clones")
    src.add_argument("--from-built")
    sub.add_parser("rewrite-script")
    f = sub.add_parser("freeze")
    f.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "unpack":
        print(json.dumps(unpack(), indent=1))
    elif a.cmd == "smoke":
        doc = smoke(root=Path(a.root), clones=a.clones, built=Path(a.from_built) if a.from_built else None,
                    log=lambda m: print(m, file=sys.stderr))
        write_smoke(doc)
        print(json.dumps({r["key"]: r["final"] for r in doc["rows"]}, indent=1))
    elif a.cmd == "rewrite-script":
        text = rewrite_script(json.loads(SMOKE_JSON.read_text()))
        if text is None:
            print("no key failed the smoke: no rewrite script written")
        else:
            REWRITE_SCRIPT.write_text(text)
            os.chmod(REWRITE_SCRIPT, 0o755)
            print(text, end="")
    else:
        doc = freeze_doc(json.loads(SMOKE_JSON.read_text()))
        if a.check:
            same = FREEZE.exists() and FREEZE.read_text() == _dump(doc)
            print("FREEZE_G1_R7.json is current" if same else "FREEZE_G1_R7.json differs from a fresh build")
            return 0 if same else 1
        if any(k["final"] == "WAITING" for k in doc["keys"]):
            raise SystemExit("a rewrite has not run yet: no freeze")
        FREEZE.write_text(_dump(doc))
        print(_dump(doc), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
