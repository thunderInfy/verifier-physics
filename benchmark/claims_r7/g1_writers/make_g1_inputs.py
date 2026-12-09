"""Round 7, G1 (PREREG_R7.md, entry "Round 7, G1", item 7): the input folders of the two adapter-writer sessions for
trixi-framework/Trixi.jl #0 and #1, the record of what each gets (inputs.json), and the spawn script.

    uv run python benchmark/claims_r7/g1_writers/make_g1_inputs.py record --clones CLONES
        writes benchmark/claims_r7/g1_writers/inputs.json (committed)
    uv run python benchmark/claims_r7/g1_writers/make_g1_inputs.py build --clones CLONES [--out /tmp/r7_g1_inputs]
        builds every folder in a temporary directory next to OUT, checks each file's sha256 against inputs.json and
        the blindness markers, then renames it to OUT (atomic; refuses an existing OUT)
    ... record|build --from-built OLD [--out NEW]
        the same, with src/ and the docs file taken from OLD (an earlier `build` output) instead of a clone: refused
        unless they are byte for byte the files inputs.json records (from_built). OUT must differ from OLD.
    uv run python benchmark/claims_r7/g1_writers/make_g1_inputs.py spawn-script
        writes benchmark/claims_r7/g1_writers/spawn_g1_writers.sh

CLONES holds a git clone of trixi-framework/Trixi.jl named trixi-framework__Trixi.jl (bare is fine) that has the
record commit of benchmark/stepmap/population_archives.json.

Writer count: one fresh writer session per key, then the round 6 smoke, with the one-rewrite rule. Source:
PREREG_R6_SAMPLE.md, 2026-12-08 probe-ran entry, item 4 ("gets a fresh round 6 writer session under CONTRACT_R6.md,
with the one-rewrite rule"), as built in benchmark/adapters_r6 (README "Writer groups", spawn_writers_r6.sh: one line
per key); DIAG_RESOLUTION_R7.md G1, "Cost": "two writer sessions, two smokes".

One folder per key, named as the round 6 key folder (MANIFEST_R6_RUN.json). It holds exactly what a round 6 writer
got for a key (benchmark/adapters_r6/queue_r6.py write_inputs: src/, the round 6 template(s), CONTRACT.md,
pack_output.py, FUNCTION.txt, SCHEME.txt, MANIFEST.json), with these changes:
  CONTRACT.md                    benchmark/claims_r7/CONTRACT_G1_R7.md (the round 6 contract plus the member channel
                                 section) instead of CONTRACT_R6.md
  adapter_template.jl            g1_writers/templates/adapter_template.jl: the round 6 template plus one comment block
                                 ("Member channel": bind the member to `const MEMBER = ...`)
  MEMBER.txt                     only the "docs lines:" and "constructor call:" lines of the key's
                                 g1_member/claim_<n>/MEMBER.txt, verbatim (no hashes, no values, no claim id, no
                                 reproduction lines, no environment)
  docs/src/time_integration.md   the docs file at the record commit (sha256 checked against MEMBER.txt)
Nothing from SPIKE_G1_R7.md, PREREG_R7.md or any REPORT_* goes in; every staged file is scanned for the markers of
`forbidden_markers` (expected outcomes and the member hashes and bit patterns) and the build refuses on a hit.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shlex
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
R7 = HERE.parent
ROOT = R7.parents[1]
A5 = ROOT / "benchmark/adapters_r5"
A6 = ROOT / "benchmark/adapters_r6"
CONTRACT = R7 / "CONTRACT_G1_R7.md"
BRIEF = HERE / "ADAPTER_WRITER_BRIEF_G1_R7.md"
# the round 6 Julia template plus one comment block, "Member channel" (CONTRACT_G1_R7.md: `const MEMBER = ...`)
TEMPLATE_JL = HERE / "templates" / "adapter_template.jl"
INPUTS = HERE / "inputs.json"
SPAWN = HERE / "spawn_g1_writers.sh"
MANIFEST_R6_RUN = ROOT / "benchmark/claims_r6/MANIFEST_R6_RUN.json"
MEMBER_DIR = R7 / "g1_member"
REPO = "trixi-framework/Trixi.jl"
CLAIMS = ("0", "1")
DOCS_REL = "docs/src/time_integration.md"
MEMBER_KEEP = ("docs lines:", "constructor call:")
NULL_SCHEME = "null"
SCHEMA = "claims_r7/g1 inputs v1"
RECORD_SCHEMA = "claims_r7/g1 inputs record v1"
OUTPUT = "adapter_r6.json"          # the round 6 brief's output name (step 5), unchanged
DEFAULT_OUT = Path("/tmp/r7_g1_inputs")
SAVE_BASE = "benchmark/claims_r7/g1_writers/out"
# Strings that state or encode an expected outcome. Checked in every staged file (plus the member sha256s and every
# coefficient bit pattern / long decimal read from the two MEMBER.txt files, see forbidden_markers).
OUTCOME_MARKERS = ("2^-55", "2^-56", "2^-59", "COMPUTED-WITHIN-BOUND", "COMPUTED-TRANSCRIBED", "VERIFIED",
                   "order 2 exact", "order 3 only", "within bound", "BLAS = 1", "BLAS = 2", "SPIKE_G1",
                   "member mismatch", "coefficients sha256")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def mk():
    """make_adapter_inputs.py as its own module instance with the round 6 templates and the G1 contract (the round 5
    and round 6 instances are not touched)."""
    MK = _load("make_adapter_inputs_for_r7_g1", A5 / "make_adapter_inputs.py")
    MK.TEMPLATES = {"python": A6 / "templates/adapter_template.py", "julia": TEMPLATE_JL}
    MK.CONTRACT_MD = CONTRACT
    MK.SCHEMA = SCHEMA
    return MK


def keys() -> list[dict]:
    """The two keys, from MANIFEST_R6_RUN.json (the round 6 key whose claims are exactly [Trixi.jl#n])."""
    run = json.loads(MANIFEST_R6_RUN.read_text())
    entries = run.get("entries", run)
    out = []
    for n in CLAIMS:
        claim = f"{REPO}#{n}"
        hits = [(k, e) for k, e in entries.items() if isinstance(e, dict) and e.get("claims") == [claim]]
        if len(hits) != 1:
            raise SystemExit(f"{claim}: {len(hits)} round 6 keys, expected 1")
        folder, e = hits[0]
        repo, function, scheme = e["r6_key"].split("|")
        if repo != REPO:
            raise SystemExit(f"{claim}: key repo {repo}")
        out.append({"claim": claim, "folder": folder, "repo": repo, "function": function,
                    "scheme": None if scheme == NULL_SCHEME else scheme,
                    "member_txt": f"benchmark/claims_r7/g1_member/claim_{n}/MEMBER.txt"})
    return out


def member_field(text: str, name: str) -> str:
    for ln in text.splitlines():
        if ln.startswith(name + ":"):
            return ln[len(name) + 1:].strip()
    raise SystemExit(f"MEMBER.txt has no '{name}:' line")


def member_extract(text: str) -> bytes:
    """The staged MEMBER.txt: the 'docs lines:' and 'constructor call:' lines, verbatim, in file order."""
    lines = [ln for ln in text.splitlines() if ln.startswith(MEMBER_KEEP)]
    if [ln.split(":", 1)[0] + ":" for ln in lines] != list(MEMBER_KEEP):
        raise SystemExit(f"MEMBER.txt: expected one each of {MEMBER_KEEP}, got {lines}")
    return ("\n".join(lines) + "\n").encode("utf-8")


def forbidden_markers() -> list[str]:
    """OUTCOME_MARKERS, plus from both MEMBER.txt files: the member sha256, every coefficient bit pattern (0x...) and
    every coefficient decimal with 10 or more significant digits (short ones such as 0.5 occur in any source)."""
    out = list(OUTCOME_MARKERS)
    for n in CLAIMS:
        text = (MEMBER_DIR / f"claim_{n}" / "MEMBER.txt").read_text()
        out.append(member_field(text, "coefficients sha256"))
        for m in re.finditer(r"^  \S+ (0x[0-9a-f]{16}) (\S+)$", text, re.M):
            out.append(m.group(1))
            digits = re.sub(r"[^0-9]", "", m.group(2).split("e")[0]).lstrip("0")
            if len(digits) >= 10:
                out.append(m.group(2))
    return sorted(set(out))


def blindness_hits(files: dict, markers: list[str] | None = None) -> list[tuple[str, str]]:
    markers = forbidden_markers() if markers is None else markers
    hits = []
    for p, b in files.items():
        t = b.decode("utf-8", "surrogateescape")
        hits += [(p, m) for m in markers if m in t]
    return hits


def docs_at_commit(clones: str, commit: str) -> bytes:
    import subprocess
    git = os.path.join(clones, REPO.replace("/", "__"))
    return subprocess.run(["git", "-C", git, "show", f"{commit}:{DOCS_REL}"], capture_output=True, check=True).stdout


def from_built(built: Path, k: dict, arch: dict) -> tuple[str, dict, bytes]:
    """src/ and the docs file of a key from an earlier build of this script (a folder of `build`), for a machine with
    no clone. Refused unless that folder's MANIFEST.json names the record commit and tree sha256 of
    population_archives.json, and its src/ files and docs file are exactly the ones inputs.json records for the key
    (same paths, same sha256): the earlier build read them from a clone (read_subtree, tree sha256 checked), and
    these bytes are those. -> (tree sha256, {path under src/: bytes}, docs bytes)."""
    d = Path(built) / k["folder"]
    man = json.loads((d / "MANIFEST.json").read_text())
    if (man.get("record_commit"), man.get("tree_sha256")) != (arch["commit"], arch["tree_sha256"]):
        raise SystemExit(f"{d}: MANIFEST.json commit/tree differ from population_archives.json: refused")
    rec = next((r for r in json.loads(INPUTS.read_text())["keys"] if r["folder"] == k["folder"]), None)
    if rec is None:
        raise SystemExit(f"{k['folder']}: not in inputs.json: refused")
    want = {f["path"]: f["sha256"] for f in rec["files"] if f["path"].startswith("src/") or f["path"] == DOCS_REL}
    got = {p: b for p, b in folder_files(d).items() if p.startswith("src/") or p == DOCS_REL}
    if {p: sha(b) for p, b in got.items()} != want:
        raise SystemExit(f"{d}: src/ or {DOCS_REL} differ from inputs.json: refused")
    return arch["tree_sha256"], {p[len("src/"):]: b for p, b in got.items() if p.startswith("src/")}, got[DOCS_REL]


def write_key(out: Path, k: dict, clones: str | None, src_cache: dict, built: Path | None = None,
              traceback: str | None = None) -> dict:
    """One folder, written as queue_r6.write_inputs writes a round 6 folder, plus MEMBER.txt and the docs file; the
    MANIFEST.json is rewritten last with them listed. Sources: the clone (clones), or an earlier build (built,
    `from_built`). traceback: a rewrite folder (TRACEBACK.txt added, as round 6's rewrite folders)."""
    MK = mk()
    arch = MK.archives()[k["repo"]]
    if built is not None:
        h, files, docs = from_built(built, k, arch)
    else:
        if k["repo"] not in src_cache:
            h, files, _ = MK.read_subtree(os.path.join(clones, MK.repo_dir(k["repo"])), arch["commit"])
            if h != arch["tree_sha256"]:
                raise SystemExit(f"{k['repo']}: tree sha256 {h} != population_archives.json: refused")
            src_cache[k["repo"]] = (h, files)
        h, files = src_cache[k["repo"]]
        docs = docs_at_commit(clones, arch["commit"])
    member_text = (ROOT / k["member_txt"]).read_text()
    want_docs = re.search(r"sha256 ([0-9a-f]{64})", member_field(member_text, "docs file")).group(1)
    if sha(docs) != want_docs:
        raise SystemExit(f"{DOCS_REL} at {arch['commit']}: sha256 {sha(docs)} != MEMBER.txt {want_docs}")
    rec_commit = member_field(member_text, "record commit (Trixi.jl, population_archives.json)")
    if rec_commit != arch["commit"]:
        raise SystemExit(f"MEMBER.txt record commit {rec_commit} != population_archives.json {arch['commit']}")
    man = MK.write_folder(out, k["repo"], arch["commit"], h, files, k["function"], MK.template_languages(files),
                          traceback=traceback)
    extra = {"SCHEME.txt": (NULL_SCHEME if k["scheme"] is None else k["scheme"]).encode("utf-8"),
             "MEMBER.txt": member_extract(member_text), DOCS_REL: docs}
    for rel, data in extra.items():
        MK._write(out / rel, data)
    man["files"] = sorted(man["files"] + [{"path": p, "sha256": sha(b), "bytes": len(b)} for p, b in extra.items()],
                          key=lambda f: f["path"].encode("utf-8"))
    man["scheme_null"] = k["scheme"] is None
    man["member_channel"] = True
    MK._write(out / "MANIFEST.json", (json.dumps(man, indent=1, sort_keys=True, ensure_ascii=False) + "\n").encode())
    return man


def folder_files(d: Path) -> dict:
    out = {}
    for root, _dirs, names in os.walk(d):
        for n in names:
            p = Path(root) / n
            out[p.relative_to(d).as_posix()] = p.read_bytes()
    return dict(sorted(out.items(), key=lambda kv: kv[0].encode("utf-8", "surrogateescape")))


def build_tree(clones: str | None, root: Path, built: Path | None = None) -> dict:
    """Every key's folder under root (root must not exist). -> {folder: {path: bytes}}; refuses on a blindness hit."""
    cache: dict = {}
    out = {}
    for k in keys():
        write_key(root / k["folder"], k, clones, cache, built)
        files = folder_files(root / k["folder"])
        hits = blindness_hits(files)
        if hits:
            raise SystemExit(f"{k['folder']}: forbidden markers in staged files: {hits[:10]}: refused")
        out[k["folder"]] = files
    return out


def record_of(tree: dict) -> dict:
    ks = {k["folder"]: k for k in keys()}
    rows = []
    for folder, files in tree.items():
        k = ks[folder]
        rows.append({"claim": k["claim"], "folder": folder, "repo": k["repo"], "function": k["function"],
                     "scheme": k["scheme"], "member_txt": k["member_txt"],
                     "member_txt_sha256": sha((ROOT / k["member_txt"]).read_bytes()),
                     "files": [{"path": p, "sha256": sha(b), "bytes": len(b)} for p, b in files.items()],
                     "inputs_manifest_sha256": sha(files["MANIFEST.json"]),
                     "save_as": f"{SAVE_BASE}/{folder}/{OUTPUT}"})
    return {"schema": RECORD_SCHEMA,
            "what": "the input folder each of the two G1 adapter-writer sessions gets as --file (paths inside the "
                    "folder, sha256, bytes); the claim and MEMBER.txt path are not in the folder",
            "writer_rule": "one fresh writer session per key, then the round 6 smoke, one-rewrite rule "
                           "(PREREG_R6_SAMPLE.md, 2026-12-08 probe-ran entry, item 4; DIAG_RESOLUTION_R7.md G1, Cost)",
            "contract": {"path": "benchmark/claims_r7/CONTRACT_G1_R7.md", "sha256": sha(CONTRACT.read_bytes())},
            "brief": {"path": "benchmark/claims_r7/g1_writers/ADAPTER_WRITER_BRIEF_G1_R7.md",
                      "sha256": sha(BRIEF.read_bytes())},
            "forbidden_markers": len(forbidden_markers()),
            "output_name": OUTPUT, "keys": sorted(rows, key=lambda r: r["claim"])}


def dumps(doc) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def record(clones: str | None, built: Path | None = None) -> dict:
    with tempfile.TemporaryDirectory(prefix="r7_g1_record_") as t:
        doc = record_of(build_tree(clones, Path(t) / "inputs", built))
    INPUTS.write_text(dumps(doc))
    return doc


def build(clones: str | None, out: Path = DEFAULT_OUT, built: Path | None = None) -> Path:
    """Atomic: build in a temporary directory beside out, check against inputs.json, then rename to out."""
    out = Path(out).absolute()
    if out.exists():
        raise SystemExit(f"{out} exists; remove it by hand to rebuild (the folders are regenerable)")
    rec = json.loads(INPUTS.read_text())
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=f".{out.name}.tmp-", dir=out.parent))
    try:
        tree = build_tree(clones, tmp / "inputs", built)
        got = record_of(tree)
        if got["keys"] != rec["keys"] or got["contract"] != rec["contract"] or got["brief"] != rec["brief"]:
            raise SystemExit("the built folders differ from inputs.json: refused (run `record` if a change is meant)")
        (tmp / "inputs" / "inputs.json").write_text(dumps(rec))
        os.rename(tmp / "inputs", out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


def spawn_line(k: dict, root: Path = DEFAULT_OUT) -> str:
    return " ".join(["office", "spawn", "--clean", "--title", shlex.quote(f"R7 G1 adapter {k['folder']}"),
                     "--task-file", "benchmark/claims_r7/g1_writers/ADAPTER_WRITER_BRIEF_G1_R7.md",
                     "--file", shlex.quote(str(root / k["folder"])), "--output", OUTPUT,
                     "--save-as", shlex.quote(k["save_as"])])


def spawn_script(rec: dict | None = None, root: Path = DEFAULT_OUT) -> str:
    rec = rec or json.loads(INPUTS.read_text())
    lines = ["#!/bin/sh",
             "# Round 7, G1: one clean-room adapter writer per key, Trixi.jl #0 and #1 (PREREG_R7.md, entry \"Round 7,",
             "# G1\", item 7). Rule: one fresh writer per key, then the round 6 smoke, one-rewrite rule",
             "# (PREREG_R6_SAMPLE.md, 2026-12-08 probe-ran entry, item 4; DIAG_RESOLUTION_R7.md G1, Cost).",
             "# Generated by `make_g1_inputs.py spawn-script` (tests/test_g1_writers_r7.py checks it is current).",
             "# Before: uv run python benchmark/claims_r7/g1_writers/make_g1_inputs.py build --clones CLONES",
             "# Run from the physics repository checkout; --task-file is read from there, --file from disk.",
             "set -e",
             f"for d in {' '.join(shlex.quote(str(root / k['folder'])) for k in rec['keys'])}; do",
             "  [ -f \"$d/MANIFEST.json\" ] || { echo \"$d: inputs not built\"; exit 1; }",
             "done"]
    lines += [spawn_line(k, root) for k in rec["keys"]]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("record", "build"):
        x = sub.add_parser(name)
        src = x.add_mutually_exclusive_group(required=True)
        src.add_argument("--clones")
        src.add_argument("--from-built", help="an earlier build's folder root (see from_built)")
        if name == "build":
            x.add_argument("--out", default=str(DEFAULT_OUT))
    sub.add_parser("spawn-script")
    a = ap.parse_args(argv)
    built = Path(a.from_built) if getattr(a, "from_built", None) else None
    if a.cmd == "record":
        record(a.clones, built)
    elif a.cmd == "build":
        print(build(a.clones, Path(a.out), built))
    else:
        SPAWN.write_text(spawn_script())
        os.chmod(SPAWN, 0o755)
    return 0


if __name__ == "__main__":
    sys.exit(main())
