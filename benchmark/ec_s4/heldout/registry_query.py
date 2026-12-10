"""EC s4 held-out key set, rule H1 + H5: which registered packages depend directly on Trixi.jl. Listing only.

Reads a local clone of the Julia General registry (JuliaRegistries/General) and nothing else: no network, no
package code. For the registry commit it records:

H1. Every package whose Deps.toml lists Trixi.jl's UUID (taken from Registry.toml) in a section whose version
    range contains the package's LATEST registered version. Trixi.jl itself is excluded. WeakDeps.toml (package
    extensions) is not Deps.toml and is not read for H1; the count of WeakDeps hits is recorded for information.
    For each hit: the latest version, its git-tree-sha1 (Versions.toml), the repo URL (and subdir, if any)
    from Package.toml.
H5. The package's Compat.toml entry for Trixi in the sections whose range contains that latest version, resolved
    to the highest registered Trixi version satisfying it, with that Trixi version's git-tree-sha1.

"Latest registered version" = the highest version in Versions.toml that is not marked `yanked = true`
(Pkg never resolves to a yanked version). A yanked version above it is recorded in `yanked_above_latest`.

Version ranges are the registry's compressed form (Pkg's VersionRange): "a" or "a-b" (spaces around the hyphen
allowed, "*" = unbounded); a lower bound pads missing components with 0, an upper bound "0.7" admits every
0.7.x and "1" every 1.x.y. A Compat value may be a string or an array of such ranges (their union). Versions
compare on (major, minor, patch); a pre-release / build suffix is kept in the text but ranks below the release.

Output: REGISTRY.json and REGISTRY.md next to this script. Deterministic for a given registry commit, apart from
the query date, which is written only when --date is given (the committed files record the date we ran it).

Usage: uv run python benchmark/ec_s4/heldout/registry_query.py --registry DIR --date YYYY-MM-DD
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_JSON = HERE / "REGISTRY.json"
OUT_MD = HERE / "REGISTRY.md"
DEFAULT_REGISTRY = Path("/home/quetictech/office-persist/heldout_clones/General")
TARGET = "Trixi"


# --------------------------------------------------------------------------- versions and ranges

def parse_version(s: str) -> tuple[tuple[int, int, int], bool]:
    """((major, minor, patch), is_release). '1.2.3-DEV' -> ((1, 2, 3), False)."""
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)([-+].*)?", s.strip())
    if not m:
        raise ValueError(f"not a version: {s!r}")
    return (int(m.group(1)), int(m.group(2)), int(m.group(3))), m.group(4) is None or m.group(4).startswith("+")


def version_key(s: str) -> tuple:
    t, rel = parse_version(s)
    return t + (1 if rel else 0, s)


def parse_bound(s: str) -> tuple[int, ...] | None:
    s = s.strip()
    if s == "*":
        return None
    if not re.fullmatch(r"\d+(?:\.\d+){0,2}", s):
        raise ValueError(f"not a version bound: {s!r}")
    return tuple(int(x) for x in s.split("."))


def parse_range(s: str) -> tuple[tuple[int, ...] | None, tuple[int, ...] | None]:
    """'0.5', '0.5-0.7', '0.2.1 - 0', '1.2-*', '*' -> (lower, upper) bounds (None = unbounded)."""
    s = s.strip()
    if s == "*":
        return None, None
    m = re.fullmatch(r"([\d.]+|\*)\s*-\s*([\d.]+|\*)", s)
    if m:
        return parse_bound(m.group(1)), parse_bound(m.group(2))
    b = parse_bound(s)
    return b, b


def in_range(v: str, rng: str) -> bool:
    t, _ = parse_version(v)
    lo, hi = parse_range(rng)
    if lo is not None and t < lo + (0,) * (3 - len(lo)):
        return False
    if hi is not None and t[:len(hi)] > hi:
        return False
    return True


def in_spec(v: str, spec) -> bool:
    """spec: a range string, or a list of them (union)."""
    if isinstance(spec, list):
        return any(in_range(v, s) for s in spec)
    return in_range(v, spec)


# --------------------------------------------------------------------------- registry

def load(p: Path) -> dict:
    return tomllib.loads(p.read_text()) if p.is_file() else {}


def latest_version(versions: dict) -> tuple[str | None, list[str]]:
    """(highest non-yanked version, yanked versions above it)."""
    vs = sorted(versions, key=version_key)
    ok = [v for v in vs if not versions[v].get("yanked", False)]
    latest = ok[-1] if ok else None
    above = [v for v in vs if latest is None or version_key(v) > version_key(latest)]
    return latest, above


def sections_for(table: dict, version: str) -> list[str]:
    """Range keys of a Deps/Compat table whose range contains version, in file order."""
    return [k for k in table if in_spec(version, k)]


def resolve(target_versions: dict, spec) -> str | None:
    """Highest non-yanked target version satisfying spec (None spec = no compat bound)."""
    cands = [v for v, e in target_versions.items() if not e.get("yanked", False)
             and (spec is None or all(in_spec(v, s) for s in spec))]
    return max(cands, key=version_key) if cands else None


def registry_commit(registry: Path) -> str | None:
    r = subprocess.run(["git", "-C", str(registry), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def query(registry: Path, target: str = TARGET) -> dict:
    reg = load(registry / "Registry.toml")
    pkgs = reg["packages"]
    tuuid = [u for u, e in pkgs.items() if e["name"] == target]
    if len(tuuid) != 1:
        raise SystemExit(f"{target}: {len(tuuid)} entries in Registry.toml")
    tuuid = tuuid[0]
    tpath = registry / pkgs[tuuid]["path"]
    tversions = load(tpath / "Versions.toml")
    t_latest, _ = latest_version(tversions)

    hits, weak, not_latest = [], [], []
    for uuid, e in sorted(pkgs.items(), key=lambda kv: (kv[1]["name"], kv[0])):
        if uuid == tuuid:
            continue
        pdir = registry / e["path"]
        deps = load(pdir / "Deps.toml")
        dep_sections = [k for k, d in deps.items() if tuuid in d.values()]
        wdeps = load(pdir / "WeakDeps.toml")
        if any(tuuid in d.values() for d in wdeps.values()):
            weak.append(e["name"])
        if not dep_sections:
            continue
        versions = load(pdir / "Versions.toml")
        latest, yanked_above = latest_version(versions)
        direct = latest is not None and any(in_spec(latest, k) for k in dep_sections)
        if not direct:
            not_latest.append({"name": e["name"], "uuid": uuid, "latest_version": latest,
                               "deps_sections_with_trixi": dep_sections})
            continue
        pkg = load(pdir / "Package.toml")
        compat = load(pdir / "Compat.toml")
        csecs = [k for k in sections_for(compat, latest) if target in compat[k]]
        specs = [compat[k][target] for k in csecs]
        resolved = resolve(tversions, specs or None)
        hits.append({
            "name": e["name"], "uuid": uuid, "registry_path": e["path"],
            "repo": pkg["repo"], "subdir": pkg.get("subdir"),
            "latest_version": latest, "git_tree_sha1": versions[latest]["git-tree-sha1"],
            "yanked_above_latest": yanked_above,
            "deps_sections_with_trixi": dep_sections,
            "trixi_compat_sections": csecs, "trixi_compat": specs,
            "trixi_resolved": resolved,
            "trixi_resolved_git_tree_sha1": tversions[resolved]["git-tree-sha1"] if resolved else None,
        })
    return {
        "what": ("EC s4 held-out key set, rules H1 and H5: registered packages whose latest version lists "
                 f"{target}.jl as a direct dependency (Deps.toml), with the {target} version their [compat] "
                 "resolves to. Generated by benchmark/ec_s4/heldout/registry_query.py; rules in its docstring."),
        "registry": "JuliaRegistries/General",
        "registry_commit": registry_commit(registry),
        "target": {"name": target, "uuid": tuuid, "repo": load(tpath / "Package.toml")["repo"],
                   "latest_version": t_latest},
        "packages": hits,
        "deps_toml_hits_not_in_latest_version": not_latest,
        "weakdeps_toml_hits": weak,
    }


# --------------------------------------------------------------------------- output

def render_md(d: dict) -> str:
    t = d["target"]
    L = ["# EC s4 held-out set: registry dependents of Trixi.jl (rules H1, H5)", "",
         "Generated by `benchmark/ec_s4/heldout/registry_query.py` (do not edit by hand); full records in "
         "`REGISTRY.json`. Read from the registry's TOML files only; no package code was read or run.", "",
         f"- Registry: {d['registry']} at upstream id `{d['registry_commit']}`",
         f"- Query date: {d.get('query_date', '-')}",
         f"- Target: {t['name']}.jl, UUID `{t['uuid']}`, latest registered {t['latest_version']}",
         f"- Packages whose latest version depends directly on {t['name']}.jl: **{len(d['packages'])}**", "",
         "| package | latest version | git-tree-sha1 | repo | Trixi compat | resolved Trixi | Trixi git-tree-sha1 |",
         "|---|---|---|---|---|---|---|"]
    for p in d["packages"]:
        compat = "; ".join(json.dumps(s) if isinstance(s, list) else s for s in p["trixi_compat"]) or "(none)"
        repo = p["repo"] + (f" (subdir `{p['subdir']}`)" if p["subdir"] else "")
        L.append(f"| {p['name']} | {p['latest_version']} | `{p['git_tree_sha1']}` | {repo} | {compat} | "
                 f"{p['trixi_resolved']} | `{p['trixi_resolved_git_tree_sha1']}` |")
    ex = d["deps_toml_hits_not_in_latest_version"]
    L += ["", f"Packages with {t['name']} in Deps.toml only for versions older than their latest (excluded by H1): "
          + (", ".join(f"{x['name']} (latest {x['latest_version']})" for x in ex) if ex else "none") + ".",
          f"Packages with {t['name']} only in WeakDeps.toml (not read for H1): "
          + (", ".join(d["weakdeps_toml_hits"]) if d["weakdeps_toml_hits"] else "none") + "."]
    yk = [p for p in d["packages"] if p["yanked_above_latest"]]
    if yk:
        L.append("Yanked versions above the latest used: " + ", ".join(
            f"{p['name']} {', '.join(p['yanked_above_latest'])}" for p in yk) + ".")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    ap.add_argument("--date", help="query date to record (YYYY-MM-DD)")
    a = ap.parse_args(argv)
    d = query(a.registry)
    if a.date:
        d = {"query_date": a.date, **d}
    OUT_JSON.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    OUT_MD.write_text(render_md(d))
    print(f"registry {d['registry_commit']}: {len(d['packages'])} packages")
    for p in d["packages"]:
        print(f"  {p['name']} {p['latest_version']} -> Trixi {p['trixi_resolved']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
