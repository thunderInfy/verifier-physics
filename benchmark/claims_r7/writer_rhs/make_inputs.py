"""Round 7 no-injectable-RHS writer sessions (PREREG_R7.md item 2(a)): the input folder of each method, and the
record of what each session gets (inputs.json).

    uv run python benchmark/claims_r7/writer_rhs/make_inputs.py record --clones /tmp/harvest/clones
        writes benchmark/claims_r7/writer_rhs/inputs.json (committed)
    uv run python benchmark/claims_r7/writer_rhs/make_inputs.py build --clones /tmp/harvest/clones --out DIR
        writes DIR/<method>/ for every method and refuses unless every file's sha256 equals inputs.json

One folder per method; both sessions of a method get the same folder (`--file DIR/<method>`). It holds:
  METHOD.txt          the claims' function string, exactly, no newline added
  repo/<path>         the source subtree of the repository at its record commit, rule S of
                      benchmark/adapters_r5/make_adapter_inputs.py (the same files the round 5 adapter writers got;
                      the tree sha256 must equal benchmark/stepmap/population_archives.json)
  OUTPUT_SCHEMA.json  benchmark/claims_r7/writer_rhs/OUTPUT_SCHEMA.json, unchanged
  MANIFEST.json       path, sha256 and size of every file above; not listed in itself
No claim id, key, earlier resolution, diagnosis or docs text goes into a folder. The methods and their claims come
from rhs_r7.candidates (REACH_BASELINE.json), not from a hand list.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
R7 = HERE.parent
ROOT = R7.parents[1]
INPUTS = HERE / "inputs.json"
SCHEMA_FILE = HERE / "OUTPUT_SCHEMA.json"
BRIEF = HERE / "BRIEF.md"
SCHEMA = "claims_r7/writer_rhs inputs v1"
OUTPUT_NAME = "rhs_r7.json"
SESSIONS = ("a", "b")

sys.path.insert(0, str(R7))
import rhs_r7  # noqa: E402


def _mai():
    name = "make_adapter_inputs_for_r7_rhs"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, ROOT / "benchmark/adapters_r5/make_adapter_inputs.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def payload(repo: str, method: str, src: dict) -> dict:
    """{folder path: bytes} of one method's folder, without MANIFEST.json."""
    out = {"METHOD.txt": method.encode("utf-8"), "OUTPUT_SCHEMA.json": SCHEMA_FILE.read_bytes()}
    for p, b in src.items():
        out["repo/" + p] = b
    return dict(sorted(out.items(), key=lambda kv: kv[0].encode("utf-8", "surrogateescape")))


def manifest(repo, commit, tree, files: dict) -> bytes:
    man = {"repo": repo, "record_commit": commit, "tree_sha256": tree,
           "files": [{"path": p, "sha256": sha(b), "bytes": len(b)} for p, b in files.items()]}
    return (json.dumps(man, indent=1, sort_keys=True, ensure_ascii=False) + "\n").encode()


def read_sources(clones: str, repo: str):
    m = _mai()
    arch = m.archives()[repo]
    h, src, _stats = m.read_subtree(os.path.join(clones, m.repo_dir(repo)), arch["commit"])
    if h != arch["tree_sha256"]:
        raise SystemExit(f"{repo}: tree sha256 {h} != population_archives.json {arch['tree_sha256']}: refused")
    return arch["commit"], h, src


def round5_sources(repo: str, function: str) -> dict | None:
    """{repo path: sha256} of the src/ files the round 5 adapter writer of (repo, function) got, from its committed
    clean-room manifest (benchmark/adapters_r5/adapters/<key>/adapter_r5.json.clean.json); None if there is none."""
    base = ROOT / "benchmark/adapters_r5/adapters"
    prefix = repo.replace("/", "__") + "__" + function + "__"
    for d in sorted(base.iterdir()):
        cj = d / "adapter_r5.json.clean.json"
        if d.name.startswith(prefix) and cj.is_file():
            files = json.loads(cj.read_text())["files"]
            out = {}
            for f in files:
                rel = f["path"].split("/", 3)[3]          # /work/<key>/<rel>
                if rel.startswith("src/"):
                    out[rel[len("src/"):]] = f["sha256"]
            return out
    return None


def record(clones: str) -> dict:
    groups = rhs_r7.candidates()
    methods = {}
    for (repo, function), claims in sorted(groups.items()):
        commit, tree, src = read_sources(clones, repo)
        files = payload(repo, function, src)
        files["MANIFEST.json"] = manifest(repo, commit, tree, files)
        r5 = round5_sources(repo, function)
        methods[function] = {
            "repo": repo, "record_commit": commit, "tree_sha256": tree, "claims": claims,
            "sessions": [f"{function}/{s}" for s in SESSIONS],
            "folder": function,
            "files": [{"path": p, "sha256": sha(b), "bytes": len(b)} for p, b in files.items()],
            "repo_paths": sorted(src),
            "same_source_as_round5_writer": (r5 == {p: sha(b) for p, b in src.items()}) if r5 is not None else None,
        }
    return {"schema": SCHEMA,
            "what": "per method: the folder each of its two clean-room sessions gets as --file (paths inside the "
                    "folder, sha256, bytes), the repository paths a call path may name, and the claims the decision "
                    "applies to (the claims are not in the folder)",
            "brief": {"path": "benchmark/claims_r7/writer_rhs/BRIEF.md", "sha256": sha(BRIEF.read_bytes())},
            "output_schema": {"path": "benchmark/claims_r7/writer_rhs/OUTPUT_SCHEMA.json",
                              "sha256": sha(SCHEMA_FILE.read_bytes())},
            "output_name": OUTPUT_NAME,
            "save_as": "benchmark/claims_r7/writer_rhs/out/<method>/<session>/" + OUTPUT_NAME,
            "methods": methods}


def dumps(doc) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def build(clones: str, out: str, rec: dict | None = None, read=None) -> None:
    """Write OUT/<method>/ for every method of inputs.json (rec), all or nothing.

    Every folder is built and checked against inputs.json inside one temporary directory under OUT; only when all
    are written are they renamed into place. Any failure (a refused check, a source read error) removes the temporary
    directory and any folder already renamed by this call, so a rerun starts from the same OUT. A target that exists
    and is not empty is refused before anything is written. read: read_sources (the tests pass a stand-in)."""
    rec = rec if rec is not None else json.loads(INPUTS.read_text())
    read = read or read_sources
    outp = Path(out)
    for method in rec["methods"]:
        d = outp / method
        if d.exists() and (not d.is_dir() or any(d.iterdir())):
            raise SystemExit(f"{d} exists and is not empty")
    outp.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=".make_inputs.", dir=outp))
    placed = []
    try:
        for method, m in rec["methods"].items():
            commit, tree, src = read(clones, m["repo"])
            files = payload(m["repo"], method, src)
            files["MANIFEST.json"] = manifest(m["repo"], commit, tree, files)
            got = [{"path": p, "sha256": sha(b), "bytes": len(b)} for p, b in files.items()]
            if got != m["files"]:
                raise SystemExit(f"{method}: the folder differs from inputs.json: refused")
            for p, b in files.items():
                q = tmp / method / p
                q.parent.mkdir(parents=True, exist_ok=True)
                q.write_bytes(b)
                os.chmod(q, 0o644)
        for method in rec["methods"]:
            d = outp / method
            if d.exists():
                d.rmdir()                      # empty (checked above)
            os.rename(tmp / method, d)
            placed.append(d)
    except BaseException:
        for d in placed:
            shutil.rmtree(d, ignore_errors=True)
        raise
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def known_paths(method: str, rec: dict | None = None) -> list[str]:
    rec = rec or json.loads(INPUTS.read_text())
    return rec["methods"][method]["repo_paths"]


def spawn_lines(rec: dict, inputs_dir: str = "/tmp/r7_rhs_inputs") -> list[str]:
    out = []
    for method in sorted(rec["methods"]):
        for s in SESSIONS:
            out.append(f"office spawn --clean --title 'R7 rhs {method} session {s}' "
                       f"--task-file benchmark/claims_r7/writer_rhs/BRIEF.md --file {inputs_dir}/{method} "
                       f"--output {OUTPUT_NAME} --save-as benchmark/claims_r7/writer_rhs/out/{method}/{s}/{OUTPUT_NAME}")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record")
    r.add_argument("--clones", required=True)
    b = sub.add_parser("build")
    b.add_argument("--clones", required=True)
    b.add_argument("--out", required=True)
    sub.add_parser("spawn-script")
    a = ap.parse_args(argv)
    if a.cmd == "record":
        INPUTS.write_text(dumps(record(a.clones)))
    elif a.cmd == "build":
        build(a.clones, a.out)
    else:
        print("\n".join(spawn_lines(json.loads(INPUTS.read_text()))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
