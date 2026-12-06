"""Harvest step H0 of round 1 (benchmark/ARTIFACT_PREREG.md, sections 1.2 and 1.4): the hit regions of the frozen
grep rule in every repository of source_list.json, at its pinned commit_sha. Coordinates and counts only.

    uv run python benchmark/artifact_harvest/harvest_regions.py            # writes hits.json, stages bundles

What it does, per repository of source_list.json (pools in file order, repositories in pool order):

- fetches exactly its commit_sha (git init; git fetch --depth 1 --no-tags origin <sha>; checkout; no submodules) into
  /tmp/harvest/clones/<owner>__<name>, OUTSIDE this repository, and checks HEAD == commit_sha. A clone already at
  that SHA is reused (resumable). A failed fetch is recorded with its error; no other commit is substituted.
- applies benchmark/artifact_harvest/grep_rule.json as written (its patterns are read from the JSON, not re-typed):
  the files are the entries of `git ls-tree -r` at the commit (= git ls-files at that commit; submodule entries are
  not followed) whose path ends in a listed extension (case-insensitive). A symlink entry has no content of its own
  and is listed as skipped (as excluded_by_v2.py does); a blob larger than 2000000 bytes is skipped; text is decoded
  as UTF-8, else Latin-1 (Latin-1 decodes every byte string, so the "not decodable" branch cannot fire, but it is
  kept as written). File bytes are read from the git object store (`git cat-file`), so they are the committed bytes
  with no checkout filter or line-ending conversion. A line is the text between "\\n" characters with one final "\\r"
  removed; a final empty piece after a trailing "\\n" is not a line. Lines are numbered from 1.
- per line, re.search of each type's pattern with re.IGNORECASE; a line may hit several types.
- per file and type, hit lines at most 30 apart are merged; a region is first hit - 30 .. last hit + 30, clipped to
  1 .. number of lines. Two regions of one file and type can overlap (their hit lines are more than 30 apart but less
  than 61): the rule says so, and its passover reason "duplicate" exists for that case. They are kept as written.

Writes benchmark/artifact_harvest/hits.json (no source text: paths, line numbers, counts) and stages, NOT committed:

- /tmp/harvest/bundles/<owner>__<name>/: a copy of every file with at least one T region at its repository-relative
  path, plus regions.json (that repository's T regions, the T pattern and the passover reasons);
- /tmp/harvest/bundles_LS/<owner>__<name>/: the same for the L and S regions.

The run prints wall time, disk used under /tmp/harvest and the summaries; hits.json holds no timestamp, so a rerun on
the same clones writes the same bytes. Standard library + git CLI.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SOURCES = HERE / "source_list.json"
RULE = HERE / "grep_rule.json"
DOC = ROOT / "benchmark" / "ARTIFACT_PREREG.md"
OUT = HERE / "hits.json"
SCRATCH = Path("/tmp/harvest")
ENV = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_LFS_SKIP_SMUDGE": "1"}
GIT_C = ["-c", "core.hooksPath=/dev/null", "-c", "core.autocrlf=false", "-c", "submodule.recurse=false",
         "-c", "protocol.file.allow=never"]
TYPES = ("T", "L", "S")
GAP = 30          # grep_rule.json "regions.rule": no more than 30 lines apart; 30 lines on each side
MAX_BYTES = 2_000_000

PIN_ROW = re.compile(r"^\| `([^`]+)` \| `([0-9a-f]{64})` \|$")
PIN_LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) PIN `([^`]+)` sha256 `([0-9a-f]{64})`: \S")


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def pinned_sha(rel: str, doc: Path = DOC) -> str:
    """The latest pin of `rel`: the section 9 table, then the PIN lines of section 12 on, then those of the later
    entries in benchmark/prereg/ (benchmark/prereg/index.py gives every dated entry in order)."""
    text = doc.read_text()
    head = "## 12. Dated lines\n"
    i = text.index(head) + len(head)
    body, dated = text[:i], text[i:]
    s9 = body[body.index("\n## 9. "):body.index("\n## 10. ")]
    pin = {m[1]: m[2] for m in map(PIN_ROW.match, s9.splitlines()) if m}
    spec = importlib.util.spec_from_file_location("prereg_index", ROOT / "benchmark" / "prereg" / "index.py")
    index = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(index)
    for line in index.lines(legacy_text=dated):
        if (m := PIN_LINE.match(line)):
            pin[m[2]] = m[3]
    return pin[rel]


def git(repo: Path, *args: str, inp: bytes | None = None, timeout: int = 3600) -> bytes:
    return subprocess.run(["git", "-C", str(repo), *GIT_C, *args], check=True, capture_output=True, env=ENV,
                          input=inp, timeout=timeout).stdout


def slug(full_name: str) -> str:
    return full_name.replace("/", "__")


def ensure_clone(full_name: str, sha: str, clones: Path) -> Path:
    d = clones / slug(full_name)
    if (d / ".git").is_dir():
        try:
            if git(d, "rev-parse", "HEAD").decode().strip() == sha:
                return d
        except subprocess.CalledProcessError:
            pass
        shutil.rmtree(d)
    d.mkdir(parents=True, exist_ok=True)
    git(d, "init", "-q")
    git(d, "remote", "add", "origin", f"https://github.com/{full_name}.git")
    git(d, "fetch", "-q", "--depth", "1", "--no-tags", "--no-recurse-submodules", "origin", sha)
    git(d, "checkout", "-q", "--detach", sha)
    head = git(d, "rev-parse", "HEAD").decode().strip()
    if head != sha:
        raise RuntimeError(f"HEAD {head} != commit_sha {sha}")
    return d


def split_lines(text: str) -> list[str]:
    parts = text.split("\n")
    if parts and parts[-1] == "":
        parts.pop()
    return [p[:-1] if p.endswith("\r") else p for p in parts]


def merge(hits: list[int], n_lines: int, gap: int = GAP) -> list[tuple[int, int, list[int]]]:
    """Hit lines (1-based, increasing) -> regions (start, end, hits of the region)."""
    groups: list[list[int]] = []
    for h in hits:
        if groups and h - groups[-1][-1] <= gap:
            groups[-1].append(h)
        else:
            groups.append([h])
    return [(max(1, g[0] - gap), min(n_lines, g[-1] + gap), g) for g in groups]


def cat_blobs(repo: Path, objs: list[str]) -> dict[str, bytes]:
    if not objs:
        return {}
    out = git(repo, "cat-file", "--batch", inp=("\n".join(objs) + "\n").encode())
    res, i = {}, 0
    for obj in objs:
        nl = out.index(b"\n", i)
        name, kind, size = out[i:nl].decode().split()
        assert name == obj and kind == "blob", (name, kind)
        size = int(size)
        res[obj] = out[nl + 1:nl + 1 + size]
        i = nl + 1 + size + 1
    return res


def grep_repo(repo: Path, sha: str, rule: dict) -> tuple[dict, dict[str, bytes]]:
    exts = tuple(e.lower() for e in rule["files"]["extensions_case_insensitive"])
    pats = {t: re.compile(rule["match"]["patterns"][t], re.IGNORECASE) for t in TYPES}
    listing = git(repo, "ls-tree", "-r", "-z", "--full-tree", sha).split(b"\0")
    cand, skipped = [], []
    for ent in listing:
        if not ent:
            continue
        meta, path = ent.split(b"\t", 1)
        mode, kind, obj = meta.decode().split()
        path = path.decode("utf-8", "surrogateescape")
        if kind != "blob" or not path.lower().endswith(exts):
            continue                       # kind "commit" = a submodule entry, not followed
        if mode == "120000":
            skipped.append({"path": path, "reason": "symlink"})
            continue
        cand.append((path, obj))
    sizes = {}
    if cand:
        chk = git(repo, "cat-file", "--batch-check", inp=("\n".join(o for _, o in cand) + "\n").encode())
        for line in chk.decode().splitlines():
            o, _, s = line.split()
            sizes[o] = int(s)
    small = []
    for path, obj in cand:
        if sizes[obj] > MAX_BYTES:
            skipped.append({"path": path, "reason": f"larger than {MAX_BYTES} bytes ({sizes[obj]})"})
        else:
            small.append((path, obj))
    searched = 0
    regions = {t: [] for t in TYPES}
    hit_lines = {t: 0 for t in TYPES}
    n_lines_of: dict[str, int] = {}
    keep: dict[str, bytes] = {}
    small.sort()
    blobs: dict[str, bytes] = {}
    for k, (path, obj) in enumerate(small):
        if k % 1000 == 0:                  # read blobs in chunks to bound memory
            blobs = cat_blobs(repo, sorted({o for _, o in small[k:k + 1000]}))
        raw = blobs[obj]
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            try:
                text = raw.decode("latin-1")
            except UnicodeDecodeError:     # pragma: no cover (latin-1 decodes every byte string)
                skipped.append({"path": path, "reason": "not decodable as UTF-8 or Latin-1"})
                continue
        searched += 1
        lines = split_lines(text)
        for t, pat in pats.items():
            hits = [i + 1 for i, ln in enumerate(lines) if pat.search(ln)]
            if not hits:
                continue
            hit_lines[t] += len(hits)
            n_lines_of[path] = len(lines)
            keep[path] = raw
            for s, e, g in merge(hits, len(lines)):
                regions[t].append({"path": path, "start_line": s, "end_line": e, "hit_line_count": len(g),
                                   "hit_lines": g})
    skipped.sort(key=lambda x: x["path"])
    n_listed = len(cand) + sum(s["reason"] == "symlink" for s in skipped)   # every file of a listed extension
    rec = {"files_listed": n_listed, "files_searched": searched, "files_skipped": skipped,
           "file_lines": dict(sorted(n_lines_of.items())),
           "types": {t: {"hit_lines": hit_lines[t], "n_regions": len(regions[t]),
                         "files": len({r["path"] for r in regions[t]}), "regions": regions[t]} for t in TYPES}}
    return rec, keep


def stage(bundle_root: Path, full_name: str, sha: str, rec: dict, keep: dict[str, bytes], types: tuple[str, ...],
          rule: dict) -> None:
    d = bundle_root / slug(full_name)
    if d.exists():
        shutil.rmtree(d)
    regs = {t: rec["types"][t]["regions"] for t in types}
    paths = sorted({r["path"] for t in types for r in regs[t]})
    if not paths:
        return
    for p in paths:
        dst = d / "files" / p
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(keep[p])
    meta = {"full_name": full_name, "commit_sha": sha, "files_dir": "files",
            "patterns": {t: rule["match"]["patterns"][t] for t in types},
            "region_rule": rule["regions"]["rule"], "unit_of_collection": rule["regions"]["unit_of_collection"],
            "passover_reasons": rule["passover_reasons"], "not_in": rule["not_in"],
            "regions": {t: [{k: r[k] for k in ("path", "start_line", "end_line", "hit_line_count")}
                            for r in regs[t]] for t in types}}
    (d / "regions.json").write_text(json.dumps(meta, indent=2) + "\n")


def totals(repos: list[dict]) -> dict:
    out = {}
    for pool in [*dict.fromkeys(r["pool"] for r in repos), "all"]:
        rs = [r for r in repos if r["status"] == "ok" and (pool == "all" or r["pool"] == pool)]
        out[pool] = {t: {"repos_with_region": sum(1 for r in rs if r["types"][t]["n_regions"]),
                         "regions": sum(r["types"][t]["n_regions"] for r in rs),
                         "hit_lines": sum(r["types"][t]["hit_lines"] for r in rs),
                         "files": sum(r["types"][t]["files"] for r in rs)} for t in TYPES}
    return out


def t_cost(repos: list[dict]) -> dict:
    lens, union = [], 0
    for r in repos:
        if r["status"] != "ok":
            continue
        regs = r["types"]["T"]["regions"]
        lens += [x["end_line"] - x["start_line"] + 1 for x in regs]
        by_file: dict[str, set[int]] = {}
        for x in regs:
            by_file.setdefault(x["path"], set()).update(range(x["start_line"], x["end_line"] + 1))
        union += sum(len(v) for v in by_file.values())
    return {"T_regions": len(lens), "T_region_lines_sum": sum(lens), "T_region_lines_union": union,
            "T_region_length_median": statistics.median(lens) if lens else 0,
            "T_region_length_max": max(lens, default=0), "T_region_length_min": min(lens, default=0)}


def dump(out: dict) -> str:
    """JSON with indent 1, except that each region and each skipped file is written on one line."""
    flat: list[str] = []

    def mark(x):
        flat.append(json.dumps(x, separators=(", ", ": ")))
        return f"@@FLAT{len(flat) - 1}@@"

    o = json.loads(json.dumps(out))
    for r in o["repos"]:
        if r["status"] == "ok":
            r["files_skipped"] = [mark(s) for s in r["files_skipped"]]
            for t in TYPES:
                r["types"][t]["regions"] = [mark(x) for x in r["types"][t]["regions"]]
    text = json.dumps(o, indent=1)
    return re.sub(r'"@@FLAT(\d+)@@"', lambda m: flat[int(m[1])], text) + "\n"


def du(p: Path) -> str:
    return subprocess.run(["du", "-sh", str(p)], capture_output=True, text=True).stdout.split("\t")[0]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--scratch", type=Path, default=SCRATCH)
    a = ap.parse_args(argv)
    got, pin = sha256(RULE), pinned_sha("benchmark/artifact_harvest/grep_rule.json")
    assert got == pin, f"grep_rule.json sha256 {got} != its pin {pin} (ARTIFACT_PREREG.md section 9)"
    scratch = a.scratch.resolve()
    assert ROOT.resolve() not in scratch.parents and scratch != ROOT.resolve(), "scratch must be outside the repo"
    rule = json.loads(RULE.read_text())
    src = json.loads(SOURCES.read_text())
    t0 = time.time()
    repos = []
    for pool in src["pools"]:
        for r in pool["repos"]:
            name, sha = r["full_name"], r["commit_sha"]
            print(f"[{pool['pool']}] {name} @ {sha[:12]} ...", flush=True)
            base = {"full_name": name, "pool": pool["pool"], "commit_sha": sha}
            try:
                clone = ensure_clone(name, sha, scratch / "clones")
            except Exception as e:  # noqa: BLE001 (recorded, run continues)
                err = e.stderr.decode(errors="replace").strip() if isinstance(e, subprocess.CalledProcessError) \
                    else str(e)
                print(f"  FAILED: {err}", flush=True)
                repos.append({**base, "status": "failed", "error": err})
                continue
            rec, keep = grep_repo(clone, sha, rule)
            repos.append({**base, "status": "ok", **rec})
            stage(scratch / "bundles", name, sha, rec, keep, ("T",), rule)
            stage(scratch / "bundles_LS", name, sha, rec, keep, ("L", "S"), rule)
            print("  " + ", ".join(f"{t}: {rec['types'][t]['n_regions']} regions / {rec['types'][t]['hit_lines']}"
                                   f" hit lines" for t in TYPES) + f"; searched {rec['files_searched']}, "
                  f"skipped {len(rec['files_skipped'])}", flush=True)
    out = {
        "what": "hit regions of the round 1 grep rule (grep_rule.json) in each repository of source_list.json at its "
                "commit_sha (benchmark/ARTIFACT_PREREG.md, sections 1.2 and 1.4). Coordinates and counts only: no "
                "source text. Lines are 1-based and inclusive; a region is (path, start_line, end_line, "
                "hit_line_count), with its hit lines. Regions of one file and type may overlap, as the rule allows.",
        "script": "benchmark/artifact_harvest/harvest_regions.py",
        "grep_rule_sha256": got,
        "source_list_sha256": sha256(SOURCES),
        "totals": totals(repos),
        "T_cost": t_cost(repos),
        "failures": [{"full_name": r["full_name"], "error": r["error"]} for r in repos if r["status"] != "ok"],
        "repos": repos,
    }
    a.out.write_text(dump(out))
    wall = time.time() - t0
    print(f"\nwrote {a.out}")
    print(f"wall time {wall:.0f} s; disk under {scratch}: {du(scratch)} (clones {du(scratch / 'clones')}, "
          f"bundles {du(scratch / 'bundles')}, bundles_LS {du(scratch / 'bundles_LS')})")
    print("\ntotals (repos with >= 1 region / regions / hit lines / files):")
    for pool, d in out["totals"].items():
        print(f"  {pool:14s} " + "  ".join(f"{t}: {v['repos_with_region']}/{v['regions']}/{v['hit_lines']}/"
                                            f"{v['files']}" for t, v in d.items()))
    print("\nper repository (T / L / S regions):")
    for r in repos:
        if r["status"] == "ok":
            print(f"  {r['pool']:14s} {r['full_name']:60s} " + " / ".join(str(r['types'][t]['n_regions'])
                                                                          for t in TYPES))
        else:
            print(f"  {r['pool']:14s} {r['full_name']:60s} FAILED")
    print("\ntop 10 by T regions:")
    ok = sorted((r for r in repos if r["status"] == "ok"), key=lambda r: (-r["types"]["T"]["n_regions"],
                                                                          r["full_name"]))
    for r in ok[:10]:
        print(f"  {r['types']['T']['n_regions']:5d}  {r['full_name']}")
    print(f"\nT cost: {out['T_cost']}")
    print(f"failures: {out['failures']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
