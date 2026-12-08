"""Round 6: compare the rebuilt probe environment /tmp/w0708 (rebuild_env_r6.sh) with the committed round 3 lockfiles
and write benchmark/claims_r6/ENV_REBUILD_R6.{json,md}.

  uv run python benchmark/claims_r6/env_rebuild_r6.py [--gate RUN/gate_r6.json]

Julia projects (h3/jl/<repo>/Manifest.toml) against benchmark/stepmap/out/harvest_env/logs/<repo>.Manifest.toml:
the header (julia_version, manifest_format, project_hash) and, per package name, every field (uuid, version,
git-tree-sha1, path, deps, ...). Python environments (`uv pip freeze`) against <repo>.freeze.txt; venv-py (no
committed freeze) against env.sh's PY_PACKAGES plus the pyGIMLi freeze, the set rebuild_env_r6.sh installs. The real
directory behind the /tmp/w0708 symlink is reported only as 'outside /tmp' plus its sha256 (the path is not written).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LOCK = os.path.join(ROOT, "benchmark", "stepmap", "out", "harvest_env", "logs")
R2_OUT = os.path.join(ROOT, "benchmark", "artifact_harvest", "exec_r2", "out")
ENV_SH = os.path.join(ROOT, "benchmark", "artifact_harvest", "exec_r2", "scripts", "env.sh")
W = "/tmp/w0708"
H3 = f"{W}/h3"
GATE_FILES = ("gate_r6.json", "gate_score.json", "py_pygimli.jsonl", "py_moose.jsonl", "py_fixtures.jsonl",
              "jl_fixtures.jsonl", "jl_mutants.jsonl")
HISTORY = (
    "First build (2026-12-08 ~15:55 UTC): venv-py was created with install.sh's own interpreter request "
    "(`uv venv --python 3.12`), which today picks uv's managed CPython 3.12.15. The lockfile comparison did not "
    "check interpreters then, and found 4 of 4 identical; the 13.5 gate (195 / 0) and the round 6 probe "
    "(run_r6/) ran on that build.",
    "The full test suite afterwards ran tests/test_exec_r2_manifest.py's adapter reruns, which skip when /tmp/w0708 "
    "is absent: 2 failures, only in the 'python' field (3.12.15 against the committed 3.12.3 of "
    "benchmark/artifact_harvest/exec_r2/out/*.json). On 2026-12-04 the same request had given the system CPython "
    "3.12.3. So the first build's venv-py differed from round 2's in the interpreter patch version.",
    "venv-py was rebuilt on the system CPython 3.12.3 (rebuild_env_r6.sh now names it), the comparison now checks "
    "interpreters (venv-py against exec_r2/out, the h3 venvs against their round 3 install logs), and the gate was "
    "run again in a fresh scratch RUN: 195 / 0, and its pyGIMLi traces and gate score are byte-identical to the "
    "first run's (sha256 below). The probe was NOT rerun. jl_mutants.jsonl differs only in each record's 'file' "
    "field, which names the RUN directory (/tmp/r6_run_r5claims against the scratch RUN); every other field of "
    "all 60 records is equal.",
    "What venv-py touches: harvest.VPY is read only by the gate step py_pygimli.jsonl (harvest.gate). The probe of "
    "the 10 READY keys (all CliMA/ClimaTimeSteppers.jl) runs Julia with the h3 project; no probe record read "
    "venv-py. The h3 Python venvs were on 3.12.15 in round 3 and are now.",
)
OUT_JSON = os.path.join(HERE, "ENV_REBUILD_R6.json")
OUT_MD = os.path.join(HERE, "ENV_REBUILD_R6.md")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def manifest_diff(old_path, new_path):
    """[(what, old, new)] between two Julia Manifest.toml files."""
    a, b = tomllib.load(open(old_path, "rb")), tomllib.load(open(new_path, "rb"))
    diffs = []
    for k in ("julia_version", "manifest_format", "project_hash"):
        if a.get(k) != b.get(k):
            diffs.append((k, a.get(k), b.get(k)))
    da, db = a.get("deps", {}), b.get("deps", {})
    for name in sorted(set(da) | set(db)):
        ea, eb = da.get(name), db.get(name)
        if ea is None or eb is None:
            diffs.append((name, ea and [e.get("version") for e in ea], eb and [e.get("version") for e in eb]))
            continue
        ea = sorted(ea, key=lambda e: e["uuid"])
        eb = sorted(eb, key=lambda e: e["uuid"])
        if ea != eb:
            for x, y in zip(ea, eb):
                for f in sorted(set(x) | set(y)):
                    if x.get(f) != y.get(f):
                        diffs.append((f"{name}.{f}", x.get(f), y.get(f)))
            if len(ea) != len(eb):
                diffs.append((f"{name} (entries)", len(ea), len(eb)))
    return diffs, len(da)


def parse_freeze(text):
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "==" in line:
            k, v = line.split("==", 1)
        else:
            k, v = line, None
        out[k.strip().lower().replace("_", "-")] = v.strip() if v else line
    return out


def freeze_of(py):
    r = subprocess.run(["uv", "pip", "freeze", "--python", py], capture_output=True, text=True, check=True)
    return r.stdout


def freeze_diff(old, new):
    return [(k, old.get(k), new.get(k)) for k in sorted(set(old) | set(new)) if old.get(k) != new.get(k)]


def env_sh_value(name):
    r = subprocess.run(["bash", "-c", f"source {shlex.quote(ENV_SH)} >/dev/null 2>&1; printf %s \"${name}\""],
                       capture_output=True, text=True, check=True)
    return r.stdout


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()


def build(gates=None):
    real = os.path.realpath(W)
    doc = {"what": "round 6 rebuild of the probe environment /tmp/w0708 (benchmark/claims_r6/rebuild_env_r6.sh) "
                   "compared with the committed round 3 lockfiles",
           "location": {"symlink": W, "is_symlink": os.path.islink(W), "real_outside_tmp": not real.startswith("/tmp/"),
                        "real_path_sha256": hashlib.sha256(real.encode()).hexdigest(),
                        "note": "the real path is outside /tmp and outside every worktree; it is not written here"},
           "julia": {}, "python": {}, "environments": [], "gate": None}
    jl = f"{W}/julia/bin/julia"
    doc["julia"] = {"binary": jl, "version": run([jl, "--version"]), "bin_julia_sha256": sha256(jl),
                    "tarball_sha256": sha256(f"{W}/dl/julia.tar.gz"),
                    "tarball_sha256_pinned": env_sh_value("JULIA_SHA256")}
    doc["julia"]["tarball_ok"] = doc["julia"]["tarball_sha256"] == doc["julia"]["tarball_sha256_pinned"]
    pys = {"venv-py": f"{W}/venv-py/bin/python"}
    for d in sorted(os.listdir(f"{H3}/py")) if os.path.isdir(f"{H3}/py") else []:
        if os.path.isdir(f"{H3}/py/{d}"):
            pys[f"h3/py/{d}"] = f"{H3}/py/{d}/bin/python"
    for k, p in pys.items():
        doc["python"][k] = {"version": run([p, "-c", "import sys; print(sys.version.split()[0])"]),
                            "base_executable_sha256": sha256(os.path.realpath(p))}
    # Julia projects
    for d in sorted(os.listdir(f"{H3}/jl")) if os.path.isdir(f"{H3}/jl") else []:
        new = f"{H3}/jl/{d}/Manifest.toml"
        if not os.path.isdir(f"{H3}/jl/{d}") or not os.path.exists(new):
            continue
        diffs, n = manifest_diff(os.path.join(LOCK, f"{d}.Manifest.toml"), new)
        doc["environments"].append({"env": f"h3/jl/{d}", "kind": "julia", "lockfile":
                                    f"benchmark/stepmap/out/harvest_env/logs/{d}.Manifest.toml",
                                    "packages": n, "identical": not diffs,
                                    "differences": [{"what": w, "old": o, "new": x} for w, o, x in diffs],
                                    "done_marker": os.path.exists(f"{H3}/done.{d}"),
                                    "failed_marker": os.path.exists(f"{H3}/failed.{d}")})
    # Python environments
    for k, p in pys.items():
        new = parse_freeze(freeze_of(p))
        if k == "venv-py":
            old = parse_freeze(open(os.path.join(LOCK, "gimli-org__pyGIMLi.freeze.txt")).read())
            old.update(parse_freeze("\n".join(env_sh_value("PY_PACKAGES").split())))
            lock = ("no committed freeze: env.sh PY_PACKAGES + benchmark/stepmap/out/harvest_env/logs/"
                    "gimli-org__pyGIMLi.freeze.txt")
            marker = os.path.exists(f"{W}/done.venv")
            failed = False
        else:
            d = k.split("/", 2)[2]
            old = parse_freeze(open(os.path.join(LOCK, f"{d}.freeze.txt")).read())
            lock = f"benchmark/stepmap/out/harvest_env/logs/{d}.freeze.txt"
            marker, failed = os.path.exists(f"{H3}/done.{d}"), os.path.exists(f"{H3}/failed.{d}")
        diffs = freeze_diff(old, new)
        # the interpreter: venv-py's round 2 version is recorded in the committed adapter outputs; the h3 venvs'
        # in their round 3 install logs ("Using Python X environment at")
        got = doc["python"][k]["version"]
        if k == "venv-py":
            want = {json.load(open(os.path.join(R2_OUT, f))).get("python") for f in sorted(os.listdir(R2_OUT))}
            want.discard(None)
        else:
            want = set(re.findall(r"Using Python (\S+) environment at", open(os.path.join(LOCK, f"{d}.log")).read()))
        if want != {got}:
            diffs.append(("(interpreter)", ", ".join(sorted(want)) or None, got))
        doc["environments"].append({"env": k, "kind": "python", "lockfile": lock, "packages": len(new),
                                    "identical": not diffs,
                                    "differences": [{"what": w, "old": o, "new": x} for w, o, x in diffs],
                                    "done_marker": marker, "failed_marker": failed})
    doc["all_identical"] = all(e["identical"] for e in doc["environments"]) and doc["julia"]["tarball_ok"]
    doc["gates"] = []
    for spec in gates or []:
        label, path = spec.split("=", 1)
        g = json.load(open(path))
        rec = {"label": label, **{k: g.get(k) for k in ("at", "ok", "items", "verdict_changes", "differences",
                                                         "run_r6_py_sha256")}}
        run_dir = os.path.dirname(os.path.abspath(path))
        rec["sha256"] = {n: sha256(os.path.join(run_dir, n)) for n in GATE_FILES
                         if os.path.exists(os.path.join(run_dir, n))}
        doc["gates"].append(rec)
    doc["history"] = HISTORY
    return doc


def markdown(doc):
    L = ["# Round 6: probe environment rebuild (ENV_REBUILD_R6)", "",
         "Written by `benchmark/claims_r6/env_rebuild_r6.py` after `benchmark/claims_r6/rebuild_env_r6.sh` "
         "(committed lockfiles only: Julia `Pkg.instantiate` of the committed Manifest.toml, Python "
         "`uv pip install --no-deps -r` of the committed freeze).", "",
         "## Location", "",
         f"- `/tmp/w0708` is a symlink: {doc['location']['is_symlink']}; its target is outside /tmp: "
         f"{doc['location']['real_outside_tmp']} (a persistent directory outside every worktree; the path is not "
         f"written here, sha256 of the path string `{doc['location']['real_path_sha256']}`).", "",
         "## Binaries", "",
         f"- Julia: `{doc['julia']['version']}`, `bin/julia` sha256 `{doc['julia']['bin_julia_sha256']}`; tarball "
         f"sha256 `{doc['julia']['tarball_sha256']}` (pinned in env.sh: equal = {doc['julia']['tarball_ok']}).", ""]
    for k, v in doc["python"].items():
        L.append(f"- Python of `{k}`: {v['version']} (base executable sha256 `{v['base_executable_sha256']}`)")
    L += ["", "## Environments", "", "| environment | lockfile | packages | result |", "|---|---|---|---|"]
    for e in doc["environments"]:
        L.append(f"| {e['env']} | {e['lockfile']} | {e['packages']} | "
                 f"{'identical' if e['identical'] else 'DIFFERS (' + str(len(e['differences'])) + ')'} |")
    for e in doc["environments"]:
        if e["differences"]:
            L += ["", f"### {e['env']}: differences", "", "| what | old | new |", "|---|---|---|"]
            L += [f"| {d['what']} | {d['old']} | {d['new']} |" for d in e["differences"]]
    L += ["", f"All identical: **{doc['all_identical']}**", "", "## What the comparison shows, and scope", "",
          "- Julia: the committed Manifest.toml was copied in, so equality of the file after `Pkg.instantiate` "
          "mainly shows that Pkg did not rewrite it. The substance is that instantiate succeeded (Pkg downloads each "
          "package by its git-tree-sha1 and checks the tree hash) and that the project hash of the rebuilt "
          "Project.toml equals the lockfile's project_hash (checked by rebuild_env_r6.sh after instantiate).",
          "- Python: `uv pip freeze` of the rebuilt venv against the committed freeze (a real comparison; installs "
          "were `--no-deps`, then `uv pip check`). venv-py has no committed freeze (install.sh's venv step "
          "pins only the top level); it is compared with env.sh's pins plus the round 3 pyGIMLi freeze, which is "
          "what we installed. Its round 4 versions of the transitive packages are therefore not proven, only the "
          "top-level pins; the 13.5 gate below exercises it (pyGIMLi traces).",
          "- Rebuilt: Julia (install.sh `julia`), the round 2 sources (install.sh `src`), venv-py, and of the round 3 "
          "h3 installs the ones round 6 reads: CliMA/ClimaTimeSteppers.jl (the only repository with READY entries "
          "in MANIFEST_R6_RUN.json), plus pyGIMLi and moose. Not rebuilt: the other h3 repositories (no READY "
          "entry, so neither the run nor its environment check reads them) and install.sh's env-rt/env-cts/env-xcal "
          "(round 2 projects, read by neither the gate nor the probe, and with no committed lockfile).",
          "", "## 13.5 gate (`run_r6.py gate`)", ""]
    for g in doc["gates"]:
        L.append(f"- {g['label']}: ok {g['ok']}, items {g['items']}, verdict changes {g['verdict_changes']}, "
                 f"differences {g['differences']} (at {g['at']}; run_r6.py sha256 `{g['run_r6_py_sha256']}`)")
        L += [f"  - `{n}` sha256 `{h}`" for n, h in g["sha256"].items()]
    if not doc["gates"]:
        L.append("- not run")
    L += ["", "## History of this rebuild (interpreter of venv-py)", ""] + [f"- {h}" for h in doc["history"]]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--gate", action="append", metavar="LABEL=RUN/gate_r6.json")
    a = ap.parse_args(argv)
    doc = build(a.gate)
    with open(OUT_JSON, "w") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
        fh.write("\n")
    with open(OUT_MD, "w") as fh:
        fh.write(markdown(doc))
    print(markdown(doc))
    return 0 if doc["all_identical"] else 1


if __name__ == "__main__":
    sys.exit(main())
