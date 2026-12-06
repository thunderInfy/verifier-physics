"""Round 5 stage B (benchmark/ARTIFACT_PREREG.md s15, 15.B3 ADAPTER and the 2026-12-06 s15 CLARIFICATION, ADAPTER
BLINDNESS): build the input folder of one clean-room adapter-writer session.

    uv run python benchmark/adapters_r5/make_adapter_inputs.py build --clones /tmp/harvest/clones \
        --repo owner/name --function 'API name' --out DIR [--traceback SMOKE_JSON]
    uv run python benchmark/adapters_r5/make_adapter_inputs.py measure --clones /tmp/harvest/clones \
        [--json OUT.json] [--md OUT.md]
    uv run python benchmark/adapters_r5/make_adapter_inputs.py dev --repo-dir GIT_DIR --commit C \
        --function 'API name' --out DIR

What the folder holds (and nothing else):
  src/...                the repository's source subtree at its record commit (rule S below)
  adapter_template.py    or adapter_template.jl: the template for the repository's language (rule L)
  CONTRACT.md            the contract note (benchmark/adapters_r5/CONTRACT.md, copied unchanged)
  pack_output.py         the packer the session runs last (benchmark/adapters_r5/pack_output.py, copied unchanged)
  FUNCTION.txt           the claim's function string, exactly, no newline added
  TRACEBACK.txt          only for a rewrite (--traceback): the failed smoke check's traceback, nothing else
  MANIFEST.json          sha256 and size of every file above, the rule parameters, the repository, record commit and
                         tree sha256; written last; it is not listed in itself

S SOURCE SUBTREE. Every tracked blob at the record commit (git ls-tree + git cat-file, the reader of
  benchmark/stepmap/population.py, rule R1) whose
  (a) extension (lower-cased) is in SOURCE_EXTS: Python, Cython, Julia and the compiled languages of the population
      (C, C++, Fortran, CUDA). Compiled sources are kept because the CLARIFICATION's LANGUAGE clause takes a claim's
      language from the file the resolution cites, and a compiled file gives OUT OF DOMAIN 'compiled': the writer
      must be able to cite one;  # S15-OPEN: compiled sources in the subtree
  (b) directory components (not the file name) are none of EXCLUDED_DIRS (case-insensitive) and do not start with
      '.';  # S15-OPEN: which directory names are excluded (singular and plural forms; hidden directories)
  (c) is not a symbolic link (mode 120000) and not a submodule (submodules have no blob at the commit).
  No size rule is applied (the team decides one before freeze; `measure` reports the effect of candidate rules).
  The tree sha256 of the commit is computed over EVERY tracked file (R1) and must equal population_archives.json
  before anything is written; a mismatch refuses the build.
L LANGUAGE OF THE TEMPLATE. One template per probe language (Python .py, Julia .jl) with at least one file in the
  subtree; both templates if the subtree has neither (e.g. a compiled-only repository). Not the language of the
  population's candidates: Kinetic.jl's in-scope candidates are Python files under example/, which rule S cuts,
  and its subtree is Julia.  # S15-OPEN: template language from the subtree, both when mixed or none
D DETERMINISM. Files are written in sorted path order with mode 0644; no time stamps, absolute paths or environment
  values in any file; the same inputs give byte-identical folders (tested).
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVES = ROOT / "benchmark/stepmap/population_archives.json"
POPULATION_JSON = ROOT / "benchmark/stepmap/population.json"
POPULATION_PY = ROOT / "benchmark/stepmap/population.py"
REPOS_MD = ROOT / "benchmark/claims_r5/REPOS.md"
TEMPLATES = {"python": HERE / "templates/adapter_template.py", "julia": HERE / "templates/adapter_template.jl"}
CONTRACT_MD = HERE / "CONTRACT.md"
PACKER = HERE / "pack_output.py"

SOURCE_EXTS = (".py", ".pyx", ".pxd", ".pxi", ".jl",
               ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh", ".hxx", ".inl", ".tpp",
               ".f", ".for", ".f77", ".f90", ".f95", ".f03", ".f08", ".fpp",
               ".cu", ".cuh")
EXCLUDED_DIRS = ("test", "tests", "example", "examples", "doc", "docs", "benchmark", "benchmarks")
RULE = {"source_exts": list(SOURCE_EXTS), "excluded_dirs": list(EXCLUDED_DIRS), "hidden_dirs_excluded": True,
        "symlinks_excluded": True, "size_rule": None}
SCHEMA = "adapters_r5/inputs v1"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def repo_dir(repo: str) -> str:
    return repo.replace("/", "__")


def _population_mod():
    spec = importlib.util.spec_from_file_location("population_r1_for_adapters_r5", POPULATION_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def excluded_reason(path: str, mode: str = "100644") -> str | None:
    """Rule S: why a tracked path is not in the subtree, or None if it is kept."""
    parts = path.split("/")
    for d in parts[:-1]:
        if d.startswith("."):
            return "hidden directory"
        if d.lower() in EXCLUDED_DIRS:
            return f"directory {d.lower()}/"
    if os.path.splitext(parts[-1])[1].lower() not in SOURCE_EXTS:
        return "not a source extension"
    if mode == "120000":
        return "symbolic link"
    return None


def ls_tree(git_dir: str, commit: str):
    """[(path, mode, type, size)] of every entry at the commit (size None for submodules)."""
    out = subprocess.run(["git", "-C", git_dir, "ls-tree", "-r", "-l", "-z", "--full-tree", commit],
                         capture_output=True, check=True).stdout
    rows = []
    for rec in out.split(b"\0"):
        if not rec:
            continue
        meta, path = rec.split(b"\t", 1)
        mode, typ, _oid, size = meta.split()
        rows.append((path.decode("utf-8", "surrogateescape"), mode.decode(), typ.decode(),
                     int(size) if size != b"-" else None))
    rows.sort(key=lambda r: r[0].encode("utf-8", "surrogateescape"))
    return rows


def read_subtree(git_dir: str, commit: str):
    """-> (tree sha256 (R1, over every tracked file), {path: bytes} of the kept files, stats).
    The archive reader is population.py's read_archive, which hashes every blob; we pass a size limit no file
    reaches so that no source file is skipped for size."""
    pop = _population_mod()
    clones, name = os.path.split(os.path.abspath(git_dir))
    h, files, skipped, n = pop.read_archive(clones, name.replace("__", "/", 1), commit, set(SOURCE_EXTS), 1 << 62)
    kept = {p: b for p, b in files.items() if excluded_reason(p) is None}
    entries = ls_tree(git_dir, commit)
    reasons: dict[str, dict] = {}
    for path, mode, typ, size in entries:
        if typ != "blob":
            r = "submodule"
        elif path in kept:
            continue
        else:
            r = excluded_reason(path, mode) or "symbolic link"
        e = reasons.setdefault(r, {"files": 0, "bytes": 0})
        e["files"] += 1
        e["bytes"] += size or 0
    stats = {"tracked_blobs": n, "tracked_bytes": sum(s or 0 for _, _, t, s in entries if t == "blob"),
             "kept_files": len(kept), "kept_bytes": sum(len(b) for b in kept.values()),
             "excluded": dict(sorted(reasons.items())), "symlinks_skipped": len(skipped)}
    return h, kept, stats


def archives():
    return json.loads(ARCHIVES.read_text())["archives"]


def repo_languages() -> dict[str, list[str]]:
    pop = json.loads(POPULATION_JSON.read_text())
    out: dict[str, set] = {}
    for c in pop["candidates"]:
        if c["in_scope"]:
            out.setdefault(c["repo"], set()).add(c["language"])
    return {k: sorted(v) for k, v in out.items()}


PROBE_EXTS = {"python": (".py",), "julia": (".jl",)}


def template_languages(files: dict[str, bytes]) -> list[str]:
    """Rule L: one template per probe language with at least one file in the subtree; both if neither has one."""
    langs = sorted(lang for lang, exts in PROBE_EXTS.items()
                   if any(os.path.splitext(p)[1].lower() in exts for p in files))
    return langs or sorted(PROBE_EXTS)


def candidates_outside(repo: str) -> dict:
    """In-scope candidates of population.json whose path rule S cuts (reported by `measure`)."""
    pop = json.loads(POPULATION_JSON.read_text())
    c = [x for x in pop["candidates"] if x["repo"] == repo and x["in_scope"]]
    out = sorted({x["path"] for x in c if excluded_reason(x["path"]) is not None})
    return {"in_scope": len(c), "outside": sum(excluded_reason(x["path"]) is not None for x in c),
            "outside_paths": out}


EXCLUDED_JSON = HERE / "EXCLUDED_CANDIDATES.json"
EXCLUDED_SCHEMA = "adapters_r5/excluded candidates v1"


def excluded_dir_of(path: str) -> str | None:
    """The directory prefix of a path up to and including the first directory rule S excludes (an EXCLUDED_DIRS name
    or a hidden directory), e.g. 'pkg/tests'; None if no directory component is excluded."""
    parts = path.split("/")[:-1]
    for i, d in enumerate(parts):
        if d.startswith(".") or d.lower() in EXCLUDED_DIRS:
            return "/".join(parts[: i + 1])
    return None


def name_parts(qualname: str) -> list[str]:
    """The dotted components of a candidate's qualname (the names a function string can match)."""
    return [p for p in qualname.split(".") if p]


def excluded_candidates(population: dict | None = None) -> dict:
    """s15 ADAPTER RULES, EXCLUDED DIRECTORY: per repository, the in-scope population candidates whose file rule S
    cuts (with the excluded directory) and the names of the in-scope candidates the subtree keeps. Read from
    population.json only: no clone, no repository code. Kept out of the writer's input folder (the writer sees only
    the subtree); manifest_r5.py collect reads it to give a NOT REACHED resolution its sub-code."""
    pop = population if population is not None else json.loads(POPULATION_JSON.read_text())
    rows: dict[str, dict] = {}
    for c in pop["candidates"]:
        if not c["in_scope"]:
            continue
        r = rows.setdefault(c["repo"], {"in_scope": 0, "outside": 0, "outside_candidates": [], "kept_names": set()})
        r["in_scope"] += 1
        d = excluded_dir_of(c["path"])
        if d is None:
            r["kept_names"].update(name_parts(c["qualname"]))
        else:
            r["outside"] += 1
            r["outside_candidates"].append({"qualname": c["qualname"], "path": c["path"], "line": c["line"], "dir": d})
    for r in rows.values():
        r["outside_candidates"].sort(key=lambda x: (x["path"], x["line"], x["qualname"]))
        r["kept_names"] = sorted(r["kept_names"])
    return {"schema": EXCLUDED_SCHEMA,
            "what": "in-scope population candidates (benchmark/stepmap/population.json) inside directories rule S of "
                    "make_adapter_inputs.py excludes, per repository; kept_names = dotted-name components of the "
                    "in-scope candidates the subtree keeps (s15 ADAPTER RULES, EXCLUDED DIRECTORY)",
            "excluded_dirs": list(EXCLUDED_DIRS), "hidden_dirs_excluded": True,
            "repositories": dict(sorted(rows.items(), key=lambda kv: kv[0].lower()))}


def render_excluded(doc: dict) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def _write(path: Path, data: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    os.chmod(path, 0o644)


def write_folder(out: Path, repo: str, commit: str, tree_sha256: str, files: dict[str, bytes], function: str,
                 languages: list[str], traceback: str | None = None, extra: dict | None = None) -> dict:
    """Write the input folder (refuses a non-empty out dir) and return the manifest."""
    if not isinstance(function, str) or not function.strip():
        raise SystemExit("the function string is empty")
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} exists and is not empty")
    out.mkdir(parents=True, exist_ok=True)
    payload: dict[str, bytes] = {}
    for p in sorted(files, key=lambda s: s.encode("utf-8", "surrogateescape")):
        payload["src/" + p] = files[p]
    for lang in languages:
        t = TEMPLATES[lang]
        payload[t.name] = t.read_bytes()
    payload["CONTRACT.md"] = CONTRACT_MD.read_bytes()
    payload["pack_output.py"] = PACKER.read_bytes()
    payload["FUNCTION.txt"] = function.encode("utf-8")
    if traceback is not None:
        payload["TRACEBACK.txt"] = traceback.encode("utf-8")
    for rel in sorted(payload, key=lambda s: s.encode("utf-8", "surrogateescape")):
        _write(out / rel, payload[rel])
    src_bytes = sum(len(b) for p, b in payload.items() if p.startswith("src/"))
    man = {"schema": SCHEMA, "repo": repo, "record_commit": commit, "tree_sha256": tree_sha256,
           "template_languages": languages, "rule": RULE, "rewrite": traceback is not None,
           "src_files": len(files), "src_bytes": src_bytes,
           "files": [{"path": p, "sha256": sha256_bytes(b), "bytes": len(b)}
                     for p, b in sorted(payload.items(), key=lambda kv: kv[0].encode("utf-8", "surrogateescape"))]}
    if extra:
        man.update(extra)
    _write(out / "MANIFEST.json", (json.dumps(man, indent=1, sort_keys=True, ensure_ascii=False) + "\n").encode())
    return man


def check_folder(out: Path) -> list[str]:
    """Files whose sha256 differs from MANIFEST.json, files missing, and files not listed (empty list = intact)."""
    man = json.loads((out / "MANIFEST.json").read_text())
    want = {f["path"]: f["sha256"] for f in man["files"]}
    got = {}
    for root, _dirs, names in os.walk(out):
        for n in names:
            p = Path(root) / n
            rel = p.relative_to(out).as_posix()
            if rel != "MANIFEST.json":
                got[rel] = sha256_bytes(p.read_bytes())
    return sorted(p for p in set(want) | set(got) if want.get(p) != got.get(p))


def traceback_of(smoke_json: str) -> str:
    """The traceback of a failed smoke log, and nothing else from it (ADAPTER BLINDNESS: the rewrite sees only the
    traceback). Refuses a passing log."""
    log = json.loads(Path(smoke_json).read_text())
    if log["result"]["status"] != "fail":
        raise SystemExit("the smoke log is not a failure: no rewrite")
    tb = log["result"].get("traceback")
    if not tb:
        raise SystemExit("the failed smoke log has no traceback")
    return tb


def build(clones: str, repo: str, function: str, out: Path, traceback: str | None = None) -> dict:
    arch = archives().get(repo)
    if arch is None:
        raise SystemExit(f"{repo} is not in population_archives.json")
    h, files, _stats = read_subtree(os.path.join(clones, repo_dir(repo)), arch["commit"])
    if h != arch["tree_sha256"]:
        raise SystemExit(f"tree sha256 {h} != population_archives.json {arch['tree_sha256']}: refused")
    return write_folder(out, repo, arch["commit"], h, files, function, template_languages(files), traceback)


def build_dev(git_dir: str, commit: str, function: str, out: Path) -> dict:
    """A DEV ONLY folder for a repository that is not one of the population (the dry run); refuses a population
    repository's clone (by its record commit)."""
    commits = {a["commit"] for a in archives().values()}
    full = subprocess.run(["git", "-C", git_dir, "rev-parse", commit], capture_output=True, text=True,
                          check=True).stdout.strip()
    if full in commits:
        raise SystemExit("that commit is a population repository's record commit; dev folders are for other repos")
    h, files, _stats = read_subtree(git_dir, full)
    return write_folder(out, "DEV ONLY (not a population repository)", full, h, files, function,
                        template_languages(files),
                        extra={"dev": "DEV ONLY: dry run of the clean-room adapter writer on a fake repository"})


# ------------------------------------------------------------------------------------------------ measure

DETAIL_BYTES = 40_000_000


def _top_dirs(files: dict[str, bytes], depth: int, k: int = 8):
    agg: dict[str, list] = {}
    for p, b in files.items():
        parts = p.split("/")
        key = "/".join(parts[:depth]) + "/" if len(parts) > depth else "(files at depth < %d)" % (depth + 1)
        e = agg.setdefault(key, [0, 0])
        e[0] += 1
        e[1] += len(b)
    rows = sorted(agg.items(), key=lambda kv: (-kv[1][1], kv[0]))[:k]
    return [{"dir": d, "files": n, "bytes": s} for d, (n, s) in rows]


def _ext_split(files: dict[str, bytes]):
    agg: dict[str, list] = {}
    for p, b in files.items():
        ext = os.path.splitext(p)[1].lower()
        e = agg.setdefault(ext, [0, 0])
        e[0] += 1
        e[1] += len(b)
    return [{"ext": x, "files": n, "bytes": s} for x, (n, s) in sorted(agg.items(), key=lambda kv: -kv[1][1])]


def candidate_rules(files: dict[str, bytes], languages: list[str]):
    """Effects of the two candidate size rules (reported, never applied).
    A: only files of the probe language (.py or .jl) are handed over; every other source file is dropped.
    B: as A, plus one listing file naming every other source file of the subtree as 'path<TAB>bytes<TAB>lines'
       (no content), so a resolution can still cite a compiled file and its language (CLARIFICATION, LANGUAGE)."""
    pe = tuple(x for lang in languages for x in PROBE_EXTS[lang])
    a = {p: b for p, b in files.items() if os.path.splitext(p)[1].lower() in pe}
    rest = sorted(p for p in files if p not in a)
    nl = b"\n"
    listing = "".join("%s\t%d\t%d\n" % (p, len(files[p]), files[p].count(nl) + 1) for p in rest).encode()
    a_bytes = sum(len(x) for x in a.values())
    return {"A_probe_language_only": {"files": len(a), "bytes": a_bytes},
            "B_probe_language_plus_listing": {"files": len(a) + (1 if rest else 0), "listed": len(rest),
                                              "bytes": a_bytes + len(listing)}}


def measure(clones: str) -> dict:
    langs = repo_languages()
    arch = archives()
    rows = {}
    for repo in sorted(langs, key=str.lower):
        a = arch[repo]
        h, files, stats = read_subtree(os.path.join(clones, repo_dir(repo)), a["commit"])
        tl = template_languages(files)
        row = {"population_language": langs[repo][0], "template_languages": tl, "record_commit": a["commit"],
               "tree_ok": h == a["tree_sha256"], **stats, "by_ext": _ext_split(files),
               "top_dirs": _top_dirs(files, 1), "candidate_rules": candidate_rules(files, tl),
               "candidates": candidates_outside(repo)}
        if stats["kept_bytes"] > DETAIL_BYTES:
            row["top_dirs_depth2"] = _top_dirs(files, 2, 12)
        rows[repo] = row
        print(f"{repo}: tree {'ok' if row['tree_ok'] else 'MISMATCH'}, {stats['kept_files']} files, "
              f"{stats['kept_bytes']} bytes", file=sys.stderr)
    return {"what": "round 5 adapter inputs: the source subtree (rule S of make_adapter_inputs.py) of each of the 19 "
                    "in-scope repositories at its record commit, and the effect of two candidate size rules "
                    "(not applied)", "rule": RULE, "repositories": rows}


def _mb(n):
    return f"{n / 1e6:.1f}"


def render_md(doc: dict) -> str:
    L = ["# Round 5 adapter inputs: source-subtree sizes", "",
         "Generated by `benchmark/adapters_r5/make_adapter_inputs.py measure` (rule S of that file; no size rule "
         "applied). MB = 10^6 bytes. 'tracked' is every tracked blob at the record commit; 'subtree' is what the "
         "input builder would hand an adapter writer under `src/`. Candidate rule A keeps only the probe language's "
         "files (.py or .jl); candidate rule B is A plus one listing file naming every other source file (path, "
         "bytes, lines; no content). Neither is applied: the team decides before freeze. 'templates' is rule L "
         "(py, jl or both). 'cands cut' = in-scope candidates of population.json whose file rule S excludes / all "
         "in-scope candidates of the repository.", "",
         "| repository | templates | tree | tracked files | tracked MB | subtree files | subtree MB | cands cut | "
         "rule A files | rule A MB | rule B listed | rule B MB |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for repo, r in doc["repositories"].items():
        a, b = r["candidate_rules"]["A_probe_language_only"], r["candidate_rules"]["B_probe_language_plus_listing"]
        tl = "+".join({"python": "py", "julia": "jl"}[x] for x in r["template_languages"])
        c = r["candidates"]
        L.append(f"| {repo} | {tl} | {'ok' if r['tree_ok'] else 'MISMATCH'} | {r['tracked_blobs']} | "
                 f"{_mb(r['tracked_bytes'])} | {r['kept_files']} | {_mb(r['kept_bytes'])} | "
                 f"{c['outside']}/{c['in_scope']} | {a['files']} | "
                 f"{_mb(a['bytes'])} | {b['listed']} | {_mb(b['bytes'])} |")
    L += ["", "In-scope candidate files cut by rule S:", ""]
    for repo, r in doc["repositories"].items():
        if r["candidates"]["outside"]:
            L.append(f"- {repo}: " + ", ".join(f"`{p}`" for p in r["candidates"]["outside_paths"]))
    L += ["", "## Repositories whose subtree exceeds 40 MB (the brief asks for ~50 MB), and moose", ""]
    for repo, r in doc["repositories"].items():
        if r["kept_bytes"] <= DETAIL_BYTES and repo != "idaholab/moose":
            continue
        L += [f"### {repo}", "",
              f"Subtree: {r['kept_files']} files, {r['kept_bytes']} bytes ({_mb(r['kept_bytes'])} MB) of "
              f"{r['tracked_blobs']} tracked files, {_mb(r['tracked_bytes'])} MB.", "",
              "Excluded: " + "; ".join(f"{k} {v['files']} files {_mb(v['bytes'])} MB"
                                       for k, v in r["excluded"].items()) + ".", "",
              "By extension: " + "; ".join(f"{e['ext'] or '(none)'} {e['files']} files {_mb(e['bytes'])} MB"
                                           for e in r["by_ext"]) + ".", "",
              "| top directory | files | MB |", "|---|---|---|"]
        for d in r.get("top_dirs_depth2") or r["top_dirs"]:
            L.append(f"| {d['dir']} | {d['files']} | {_mb(d['bytes'])} |")
        a, b = r["candidate_rules"]["A_probe_language_only"], r["candidate_rules"]["B_probe_language_plus_listing"]
        L += ["", f"Rule A (probe language only): {a['files']} files, {_mb(a['bytes'])} MB. "
                  f"Rule B (A plus a listing of the other {b['listed']} source files): {_mb(b['bytes'])} MB.", ""]
    return "\n".join(L).rstrip("\n") + "\n"


def _no_network(*a, **k):
    raise RuntimeError("make_adapter_inputs.py: network access refused")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--clones", required=True)
    b.add_argument("--repo", required=True)
    b.add_argument("--function", required=True)
    b.add_argument("--out", required=True)
    b.add_argument("--traceback", help="a failed smoke log (smoke.py): build a rewrite folder with its traceback")
    m = sub.add_parser("measure")
    m.add_argument("--clones", required=True)
    m.add_argument("--json")
    m.add_argument("--md")
    d = sub.add_parser("dev")
    d.add_argument("--repo-dir", required=True)
    d.add_argument("--commit", required=True)
    d.add_argument("--function", required=True)
    d.add_argument("--out", required=True)
    c = sub.add_parser("check")
    c.add_argument("folder")
    x = sub.add_parser("excluded", help="write EXCLUDED_CANDIDATES.json from population.json (no clones needed)")
    x.add_argument("--json", default=str(EXCLUDED_JSON))
    a = ap.parse_args(argv)
    socket.socket = _no_network
    socket.create_connection = _no_network
    if a.cmd == "build":
        tb = traceback_of(a.traceback) if a.traceback else None
        man = build(a.clones, a.repo, a.function, Path(a.out), tb)
        print(f"{a.repo}: {man['src_files']} source files, {man['src_bytes']} bytes -> {a.out}")
    elif a.cmd == "measure":
        doc = measure(a.clones)
        if a.json:
            Path(a.json).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
        if a.md:
            Path(a.md).write_text(render_md(doc))
    elif a.cmd == "dev":
        man = build_dev(a.repo_dir, a.commit, a.function, Path(a.out))
        print(f"DEV: {man['src_files']} source files, {man['src_bytes']} bytes -> {a.out}")
    elif a.cmd == "check":
        bad = check_folder(Path(a.folder))
        print(json.dumps({"ok": not bad, "differ": bad}))
        return 1 if bad else 0
    elif a.cmd == "excluded":
        Path(a.json).write_text(render_excluded(excluded_candidates()), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
