"""EC s4 held-out key set, rule H2: list the keys of the registry dependents of Trixi.jl. Listing only.

A thin driver over benchmark/ec_s4/keys/list_keys.py: it imports that module and calls its `scan_repo` on
each package of REGISTRY.json (rule H1), cloned at the registered tree (CLONES.json, made by clone_heldout.py).
What a key is, the phrases, the system mapping, the in/out reasons and the no-bodies rule are list_keys.py's
M1-M3, unchanged (list_keys.py is not edited). Nothing is run from the clones; no flux body is read or printed
beyond list_keys.py's signatures and docstrings. The Trixi.jl clones (rule H5) are NOT scanned here.

Each key gets, in addition to list_keys.py's fields: `package`, `version`, `commit` (of the package clone) and
`trixi_resolved` (the Trixi version the package's [compat] resolves to, REGISTRY.json). The key_id is
`<package repo owner/name>:<path>:<line>`, as in KEYS.json.

A package whose clone HEAD is not the recorded commit (or whose registry `subdir` is set) is handled as follows:
HEAD mismatch -> SKIPPED and listed. Subdir -> only files under that subdirectory are scanned (paths are still
repository-relative), since the registered package is that subtree.

Usage: uv run python benchmark/ec_s4/heldout/list_heldout.py [--clones DIR]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "keys"))
import list_keys as lk  # noqa: E402

sys.path.pop(0)

REGISTRY_JSON = HERE / "REGISTRY.json"
CLONES_JSON = HERE / "CLONES.json"
OUT_JSON = HERE / "HELDOUT_KEYS.json"
OUT_MD = HERE / "HELDOUT_KEYS.md"
DEFAULT_CLONES = Path("/home/quetictech/office-persist/heldout_clones")


def repo_slug(url: str) -> str:
    m = re.search(r"github\.com[/:]([^/]+)/([^/]+?)(?:\.git)?/?$", url)
    return f"{m.group(1)}/{m.group(2)}" if m else url


class _SubdirGit:
    """Stands in for list_keys's `subprocess` module so that its `git ls-files` lists only `subdir`
    (list_keys.py itself is not edited; every other call passes through)."""

    def __init__(self, clone: Path, subdir: str):
        self.clone, self.prefix = clone, subdir.rstrip("/") + "/"

    def __getattr__(self, name):
        return getattr(subprocess, name)

    def run(self, cmd, *a, **kw):
        r = subprocess.run(cmd, *a, **kw)
        if list(cmd[:4]) == ["git", "-C", str(self.clone), "ls-files"]:
            keep = [f for f in r.stdout.split("\0") if f.startswith(self.prefix)]
            r = subprocess.CompletedProcess(r.args, r.returncode, "\0".join(keep), r.stderr)
        return r


def scan_package(slug: str, clone: Path, subdir: str | None):
    if not subdir:
        return lk.scan_repo(slug, clone)
    lk.subprocess = _SubdirGit(clone, subdir)
    try:
        return lk.scan_repo(slug, clone)
    finally:
        lk.subprocess = subprocess


def build(clones: Path) -> dict:
    reg = json.loads(REGISTRY_JSON.read_text())
    cl = json.loads(CLONES_JSON.read_text())
    repos_out, keys, nonkeys = {}, [], []
    prose_tab, nonkey_tab, cite_tab = {}, {}, {}
    for p in reg["packages"]:
        slug = repo_slug(p["repo"])
        rec = cl["packages"][p["name"]]
        clone = clones / p["name"]
        head = lk.head_of(clone)
        entry = {"package": p["name"], "version": p["latest_version"], "git_tree_sha1": p["git_tree_sha1"],
                 "subdir": p["subdir"], "record_commit": rec["commit"], "clone_head": head,
                 "trixi_resolved": p["trixi_resolved"]}
        if head is None or head != rec["commit"]:
            entry["status"] = "SKIPPED"
            entry["skip_reason"] = "no clone" if head is None else "clone HEAD is not the recorded commit"
            repos_out[slug] = entry
            continue
        stats, rk, rn, prose, ank, cit = scan_package(slug, clone, p["subdir"])
        for k in rk:
            k.update(package=p["name"], version=p["latest_version"], commit=rec["commit"],
                     trixi_resolved=p["trixi_resolved"])
        entry.update(status="SCANNED", keys=len(rk), **stats)
        repos_out[slug] = entry
        keys += rk
        nonkeys += rn
        prose_tab[slug] = {c: prose.get(c, 0) for c in lk.COUNT_CLASSES}
        nonkey_tab[slug] = {c: ank.get(c, 0) for c in lk.COUNT_CLASSES}
        cite_tab[slug] = {c: cit.get(c, 0) for c in lk.COUNT_CLASSES}
    keys.sort(key=lambda k: (k["repo"].lower(), k["path"], k["line"]))
    out_by_reason = Counter(k["out_reason"] for k in keys if k["status"] == "out")
    in_by_system = Counter(k["system"] for k in keys if k["status"] == "in")
    n_in = sum(1 for k in keys if k["status"] == "in")
    return {
        "what": ("EC s4 held-out key set (rule H2): list_keys.py's M1-M3, unchanged, on the registry dependents "
                 "of Trixi.jl (REGISTRY.json, rule H1). Listing only; no body read; no verdict; no prediction. "
                 "Rules: module docstrings of benchmark/ec_s4/keys/list_keys.py and "
                 "benchmark/ec_s4/heldout/list_heldout.py; prereg " + lk.PREREG + " section M."),
        "prereg": lk.PREREG,
        "registry_commit": reg["registry_commit"],
        "h3_fewer_than_5_in": n_in < 5,
        "counts": {
            "keys": len(keys),
            "in": n_in,
            "out": sum(1 for k in keys if k["status"] == "out"),
            "out_by_reason": {r: out_by_reason.get(r, 0) for r in lk.OUT_ORDER},
            "in_by_system": {s: in_by_system.get(s, 0) for s in lk.IN_SYSTEMS},
            "swe_removed_bathymetry_or_nonconservative_pair": sum(
                1 for k in keys if k["system"].startswith("swe")
                and "nonconservative pair or bathymetry" in k["out_reasons"]),
            "attached_non_key_definitions": len(nonkeys),
        },
        "repos": repos_out,
        "repos_skipped": sorted(r for r, e in repos_out.items() if e["status"] != "SCANNED"),
        "prose_hits": prose_tab,
        "attached_non_key_hits": nonkey_tab,
        "citation_hits": cite_tab,
        "count_classes": lk.COUNT_CLASSES,
        "keys": keys,
        "attached_non_key_definitions": nonkeys,
    }


def render_md(d: dict) -> str:
    base = lk.render_md(d)
    # list_keys.render_md's text, with this listing's title/provenance and the package columns
    head, rest = base.split("\n## Counts\n", 1)
    c = d["counts"]
    intro = ["# EC s4 HELD-OUT keys (registry dependents of Trixi.jl): listing only; no body read; no verdict", "",
             "Generated by `benchmark/ec_s4/heldout/list_heldout.py` (do not edit by hand), which runs "
             "`benchmark/ec_s4/keys/list_keys.py`'s rules M1-M3 unchanged (rule H2) on the packages of "
             "`REGISTRY.json` (rule H1: every package in JuliaRegistries/General at upstream id `"
             + d["registry_commit"] + "` whose latest version lists Trixi.jl in Deps.toml). Full records, with "
             "each docstring verbatim, in `HELDOUT_KEYS.json`. Only signatures and docstrings / header comments "
             "were read; no flux body was opened or printed, nothing was run, no key is graded or predicted here. "
             "The Trixi.jl versions in the table below were cloned (rule H5) but not scanned.", "",
             f"Keys: **{c['keys']}** ({c['in']} in stage 4, {c['out']} out).", ""]
    if d["h3_fewer_than_5_in"]:
        intro += [f"**H3: fewer than 5 keys are in stage 4 ({c['in']}).** No rule was relaxed.", ""]
    rest = rest.split("\n## Repositories\n", 1)[0]
    pk = ["", "## Packages", "",
          "| repository | package | version | commit | resolved Trixi | status | keys |",
          "|---|---|---|---|---|---|---:|"]
    for r, e in d["repos"].items():
        st = e["status"] if e["status"] == "SCANNED" else f"SKIPPED ({e['skip_reason']})"
        sub = f" (subdir `{e['subdir']}`)" if e["subdir"] else ""
        pk.append(f"| {r}{sub} | {e['package']} | {e['version']} | `{e['record_commit']}` | {e['trixi_resolved']} "
                  f"| {st} | {e.get('keys', 0)} |")
    if d["repos_skipped"]:
        pk += ["", "Skipped: " + ", ".join(d["repos_skipped"]) + "."]
    ink = [k for k in d["keys"] if k["status"] == "in"]
    il = ["", "## In-stage keys with package provenance", "",
          "| key_id | package | version | resolved Trixi | name | system | direction |", "|---|---|---|---|---|---|---|"]
    for k in ink:
        il.append(f"| `{k['key_id']}` | {k['package']} | {k['version']} | {k['trixi_resolved']} | `{k['name']}` | "
                  f"{k['system']} | {k['direction']} |")
    if not ink:
        il.append("| (none) | | | | | | |")
    return "\n".join(intro) + "\n## Counts\n" + rest.rstrip("\n") + "\n" + "\n".join(il + pk) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--clones", type=Path, default=DEFAULT_CLONES)
    a = ap.parse_args(argv)
    d = build(a.clones)
    OUT_JSON.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    OUT_MD.write_text(render_md(d))
    c = d["counts"]
    print(f"{c['keys']} keys ({c['in']} in, {c['out']} out); skipped {d['repos_skipped']}; "
          f"H3 applies: {d['h3_fewer_than_5_in']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
