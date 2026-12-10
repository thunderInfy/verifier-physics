"""EC s4 held-out set, step 2: clone every package of REGISTRY.json and each resolved Trixi.jl version, read-only.

For each clone, checks out (detached) the commit whose tree (or the tree of the package's registry `subdir`)
equals the registered git-tree-sha1: first the tag v<version>, else any commit reachable from any ref.
Records the commit in CLONES.json. Runs nothing from the clones; only `git clone` / `git fetch` of the
public repositories named in the registry.

Layout under --dest: <Package>/ for each package, Trixi.jl@<version>/ for each resolved Trixi version.
A clone already at the right commit is left alone (resumable). Files in the clones are made read-only.

Usage: uv run python benchmark/ec_s4/heldout/clone_heldout.py [--dest DIR]
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REGISTRY_JSON = HERE / "REGISTRY.json"
OUT = HERE / "CLONES.json"
DEFAULT_DEST = Path("/home/quetictech/office-persist/heldout_clones")


def git(*args, cwd: Path | None = None, check=True) -> str:
    r = subprocess.run(["git", *([] if cwd is None else ["-C", str(cwd)]), *args],
                       capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip() if r.returncode == 0 else ""


def tree_of(clone: Path, commit: str, subdir: str | None) -> str:
    return git("rev-parse", f"{commit}:{subdir}" if subdir else f"{commit}^{{tree}}", cwd=clone, check=False)


def find_commit(clone: Path, version: str, tree: str, subdir: str | None) -> tuple[str | None, str]:
    for tag in (f"v{version}", version, f"{Path(subdir).name}-v{version}" if subdir else None):
        if not tag:
            continue
        c = git("rev-parse", "--verify", "-q", f"refs/tags/{tag}^{{commit}}", cwd=clone, check=False)
        if c and tree_of(clone, c, subdir) == tree:
            return c, f"tag {tag}"
    for line in git("log", "--all", "--format=%H %T", cwd=clone).splitlines():
        c, t = line.split()
        if (tree_of(clone, c, subdir) if subdir else t) == tree:
            return c, "history search (no matching tag)"
    return None, "not found"


def ensure(dest: Path, name: str, repo: str, version: str, tree: str, subdir: str | None) -> dict:
    clone = dest / name
    if not (clone / ".git").exists():
        git("clone", "--no-checkout", repo, str(clone))
    else:
        git("fetch", "--tags", "origin", cwd=clone)
    commit, how = find_commit(clone, version, tree, subdir)
    entry = {"clone": str(clone), "repo": repo, "version": version, "git_tree_sha1": tree, "subdir": subdir,
             "commit": commit, "found_by": how}
    if commit:
        subprocess.run(["chmod", "-R", "u+w", str(clone)], check=False)
        git("-c", "advice.detachedHead=false", "checkout", "-q", "--detach", "--force", commit, cwd=clone)
        entry["tree_matches"] = tree_of(clone, "HEAD", subdir) == tree
        entry["clone_head"] = git("rev-parse", "HEAD", cwd=clone)
        # read-only working tree (the .git directory stays writable so the clone can be re-checked)
        for p in clone.iterdir():
            if p.name != ".git":
                subprocess.run(["chmod", "-R", "a-w", str(p)], check=False)
    return entry


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dest", type=Path, default=DEFAULT_DEST)
    a = ap.parse_args(argv)
    reg = json.loads(REGISTRY_JSON.read_text())
    trepo = reg["target"]["repo"]
    out = {"registry_commit": reg["registry_commit"], "packages": {}, "trixi": {}}
    trixi_needed = {}
    for p in reg["packages"]:
        e = ensure(a.dest, p["name"], p["repo"], p["latest_version"], p["git_tree_sha1"], p["subdir"])
        out["packages"][p["name"]] = e
        print(f"{p['name']} {p['latest_version']}: {e['commit']} ({e['found_by']})", flush=True)
        trixi_needed[p["trixi_resolved"]] = p["trixi_resolved_git_tree_sha1"]
    for v in sorted(trixi_needed, key=lambda s: tuple(int(x) for x in s.split("."))):
        e = ensure(a.dest, f"Trixi.jl@{v}", trepo, v, trixi_needed[v], None)
        out["trixi"][v] = e
        print(f"Trixi.jl {v}: {e['commit']} ({e['found_by']})", flush=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    bad = [n for n, e in {**out["packages"], **out["trixi"]}.items() if not e.get("tree_matches")]
    print("tree mismatch / not found:", bad or "none")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
