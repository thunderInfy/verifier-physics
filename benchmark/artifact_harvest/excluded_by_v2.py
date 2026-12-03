"""What the change of population query (v1 -> v2) left out: for every repository in source_list_v1.json and not in
source_list.json (v2), the committed grep rule (grep_rule.json, version 1, unchanged) is run at the repository's
recorded v1 commit, and ONLY counts and matched file paths are recorded (benchmark/ARTIFACT_PREREG.md, section 1.1).
No file content, no matched line, no extraction is written or printed.

    uv run python benchmark/artifact_harvest/excluded_by_v2.py      # writes excluded_by_v2.json (refuses to overwrite)

How: each repository is fetched at its recorded commit (git fetch --depth 1 of that SHA into a fresh bare repository
in a scratch directory under the system temp dir, outside this repository); nothing is checked out and nothing of it
is executed (a bare repository with no hooks; files are read with git cat-file). The scratch directory is deleted
afterwards, also on failure.

The grep rule as written in grep_rule.json: the files are the blobs of `git ls-tree -r` at the commit (= git ls-files
at that commit; submodule entries are not followed; a symlink entry is not a file with content and is counted under
files_skipped), whose name ends in one of the listed extensions (case-insensitive); a blob larger than 2000000 bytes
is skipped and counted; text is decoded as UTF-8, else Latin-1; a line is the text between newlines with a final
carriage return removed; each type's pattern is applied with re.search and re.IGNORECASE; per file and type, hit lines
at most 30 lines apart form one region.

Standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
V1 = HERE / "source_list_v1.json"
V2 = HERE / "source_list.json"
RULE = HERE / "grep_rule.json"
OUT = HERE / "excluded_by_v2.json"
ENV = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1"}


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _git(repo: Path, *args: str) -> bytes:
    return subprocess.run(["git", "-C", str(repo), "-c", "core.hooksPath=/dev/null", *args], check=True,
                          capture_output=True, env=ENV, timeout=1800).stdout


def diff_pools(v1: dict, v2: dict) -> list[dict]:
    out = []
    for a, b in zip(v1["pools"], v2["pools"], strict=True):
        assert a["pool"] == b["pool"]
        n1 = [r["full_name"] for r in a["repos"]]
        n2 = [r["full_name"] for r in b["repos"]]
        dropped = [x for x in n1 if x not in n2]
        added = [x for x in n2 if x not in n1]
        out.append({"pool": a["pool"], "dropped_by_v2": dropped, "added_by_v2": added,
                    "n_dropped": len(dropped), "n_added": len(added)})
    return out


def regions(lines: list[int], gap: int) -> int:
    n, last = 0, None
    for i in lines:
        if last is None or i - last > gap:
            n += 1
        last = i
    return n


def grep_repo(full_name: str, sha: str, rule: dict) -> dict:
    exts = tuple(e.lower() for e in rule["files"]["extensions_case_insensitive"])
    pats = {t: re.compile(p, re.IGNORECASE) for t, p in rule["match"]["patterns"].items()}
    scratch = Path(tempfile.mkdtemp(prefix="excluded_by_v2_"))
    try:
        repo = scratch / "repo.git"
        subprocess.run(["git", "init", "-q", "--bare", str(repo)], check=True, env=ENV, capture_output=True)
        _git(repo, "fetch", "-q", "--depth", "1", "--no-tags", f"https://github.com/{full_name}.git", sha)
        listing = _git(repo, "ls-tree", "-r", "-z", "--full-tree", sha).split(b"\0")
        skipped = {"symlink": 0, "larger than 2000000 bytes": 0}
        searched = 0
        hit_lines = {t: 0 for t in pats}
        hit_regions = {t: 0 for t in pats}
        files = {t: [] for t in pats}
        for ent in listing:
            if not ent:
                continue
            meta, path = ent.split(b"\t", 1)
            mode, kind, obj = meta.decode().split()
            path = path.decode("utf-8", "surrogateescape")
            if kind != "blob" or not path.lower().endswith(exts):
                continue
            if mode == "120000":
                skipped["symlink"] += 1
                continue
            if int(_git(repo, "cat-file", "-s", obj)) > 2_000_000:
                skipped["larger than 2000000 bytes"] += 1
                continue
            raw = _git(repo, "cat-file", "blob", obj)
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                text = raw.decode("latin-1")
            searched += 1
            lines = [ln[:-1] if ln.endswith("\r") else ln for ln in text.split("\n")]
            for t, pat in pats.items():
                hits = [i for i, ln in enumerate(lines) if pat.search(ln)]
                if hits:
                    hit_lines[t] += len(hits)
                    hit_regions[t] += regions(hits, 30)
                    files[t].append(path)
        return {"files_searched": searched, "files_skipped": skipped, "hit_lines": hit_lines,
                "hit_regions": hit_regions, "files_with_hits": {t: sorted(v) for t, v in files.items()}}
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    if a.out.exists():
        print(f"{a.out} exists; not overwritten", file=sys.stderr)
        return 2
    v1, v2 = json.loads(V1.read_text()), json.loads(V2.read_text())
    rule = json.loads(RULE.read_text())
    started = _now()
    pools = diff_pools(v1, v2)
    by_name = {r["full_name"]: (p["pool"], r) for p in v1["pools"] for r in p["repos"]}
    excluded = []
    for p in pools:
        for name in p["dropped_by_v2"]:
            pool, r = by_name[name]
            print(f"{name} @ {r['commit_sha'][:12]} ...", flush=True)
            rec = grep_repo(name, r["commit_sha"], rule)
            excluded.append({"full_name": name, "pool": pool, "commit_sha": r["commit_sha"], **rec})
            print(f"  hit lines {rec['hit_lines']}, regions {rec['hit_regions']}", flush=True)
    total = {t: sum(e["hit_lines"][t] for e in excluded) for t in rule["match"]["patterns"]}
    total_regions = {t: sum(e["hit_regions"][t] for e in excluded) for t in rule["match"]["patterns"]}
    out = {
        "what": "repositories in the v1 population and not in v2, with the grep rule's hit counts and matched file "
                "paths at their v1 commit (benchmark/ARTIFACT_PREREG.md, section 1.1); no content was read or kept",
        "script": "benchmark/artifact_harvest/excluded_by_v2.py",
        "script_sha256": _sha(Path(__file__)),
        "grep_rule_sha256": _sha(RULE),
        "source_list_v1_sha256": _sha(V1),
        "source_list_v2_sha256": _sha(V2),
        "started_at": started,
        "finished_at": _now(),
        "pools": pools,
        "excluded": excluded,
        "total_hit_lines": total,
        "total_hit_regions": total_regions,
    }
    a.out.write_text(json.dumps(out, indent=2) + "\n")
    print(f"wrote {a.out}: total hit lines {total}, regions {total_regions}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
