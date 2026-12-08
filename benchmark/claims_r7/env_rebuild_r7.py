"""Round 7, G1: the Trixi.jl PERK member channel environment (PREREG_R7.md, entry "Round 7, G1", item 6).

  uv run python benchmark/claims_r7/env_rebuild_r7.py merge PROJECT_DIR TRIXI_SRC
      Write PROJECT_DIR/Project.toml and PROJECT_DIR/Manifest.toml: the committed round 3 Trixi lockfile plus the
      entries of benchmark/claims_r7/spike_g1/perk_env.Manifest.toml that round 3 does not have (Convex, ECOS,
      NLsolve and what they need). No resolve: the two committed manifests are only compared and combined. Any
      shared package on which they disagree (uuid, version, git-tree-sha1, or the content of deps / weakdeps /
      extensions) STOPS (exit 2) and nothing is written. Trixi's `path` is set to TRIXI_SRC; project_hash is left
      to install_r7.jl, which recomputes it for the new Project.toml.
  uv run python benchmark/claims_r7/env_rebuild_r7.py report [--gate LABEL=RUN/gate_r6.json ...]
      Compare the rebuilt project (/tmp/w0708/h3/r7/trixi-framework__Trixi.jl/jl/Manifest.toml) with the committed
      round 7 lockfile entry by entry and write benchmark/claims_r7/ENV_REBUILD_R7.{json,md}, with the Julia and
      OpenBLAS_jll versions install_r7.jl recorded, and the 13.5 gate records.

Why the merged text is perk_env's text: we have no TOML writer that reproduces Pkg's layout, and Pkg would rewrite
any other layout. perk_env.Manifest.toml is what Pkg wrote for exactly this union (round 3 locked, then the additions
under PRESERVE_ALL; SPIKE_G1_R7.md part 1). `merge` builds the union from the two parsed files, then checks that the
text it writes parses to that union entry for entry (with only Trixi's path changed), so the text is a rendering
of the merge, not a substitute for it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LOCK_DIR = os.path.join(ROOT, "benchmark", "stepmap", "out", "harvest_env", "logs")
LOCK3 = os.path.join(LOCK_DIR, "trixi-framework__Trixi.jl.Manifest.toml")
LOCK7 = os.path.join(LOCK_DIR, "trixi-framework__Trixi.jl.r7.Manifest.toml")
PERK = os.path.join(HERE, "spike_g1", "perk_env.Manifest.toml")
R7 = "/tmp/w0708/h3/r7/trixi-framework__Trixi.jl"
DIRECT = ("Convex", "ECOS", "NLsolve", "SHA", "Trixi")
GATE_FILES = ("gate_r6.json", "gate_score.json", "py_pygimli.jsonl", "py_moose.jsonl", "py_fixtures.jsonl",
              "jl_fixtures.jsonl", "jl_mutants.jsonl")
R6_RECORD = os.path.join(ROOT, "benchmark", "claims_r6", "ENV_REBUILD_R6.json")
OUT_JSON = os.path.join(HERE, "ENV_REBUILD_R7.json")
OUT_MD = os.path.join(HERE, "ENV_REBUILD_R7.md")
REL = lambda p: os.path.relpath(p, ROOT)  # noqa: E731


def sha256(p):
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def _names(v):
    """deps / weakdeps in either Manifest form ([names] or {name = uuid}) -> sorted names."""
    return sorted(v) if isinstance(v, (list, dict)) else v


def norm(entry, drop_path=False):
    """A manifest entry with deps / weakdeps reduced to their names (the two TOML forms Pkg writes carry the same
    content). drop_path: leave out `path` (Trixi's develop path differs by design)."""
    e = {k: (_names(v) if k in ("deps", "weakdeps") else v) for k, v in entry.items()}
    if drop_path:
        e.pop("path", None)
    return e


def entries(manifest):
    """{name: normalised entry} of a parsed manifest; a name with more than one entry is refused (none here)."""
    out = {}
    for name, es in manifest.get("deps", {}).items():
        if len(es) != 1:
            raise SystemExit(f"STOP: {name} has {len(es)} manifest entries")
        out[name] = es[0]
    return out


def compare_shared(a, b, path_free=("Trixi",)):
    """Shared names of two {name: entry} maps -> (conflicts, form_only). A conflict is any field whose content
    differs (uuid, version, git-tree-sha1, deps / weakdeps names, extensions, ...); `path` is ignored for the names in
    path_free. form_only: entries whose raw TOML values differ but whose normalised content is equal."""
    conflicts, form_only = [], []
    for n in sorted(set(a) & set(b)):
        x, y = norm(a[n], n in path_free), norm(b[n], n in path_free)
        if x != y:
            for f in sorted(set(x) | set(y)):
                if x.get(f) != y.get(f):
                    conflicts.append({"name": n, "field": f, "round3": x.get(f), "perk_env": y.get(f)})
        else:
            ra = {k: v for k, v in a[n].items() if not (k == "path" and n in path_free)}
            rb = {k: v for k, v in b[n].items() if not (k == "path" and n in path_free)}
            if ra != rb:
                form_only.append({"name": n, "fields": sorted(f for f in set(ra) | set(rb) if ra.get(f) != rb.get(f))})
    return conflicts, form_only


def plan_merge(lock3_doc, perk_doc):
    """The merge, on parsed manifests -> dict with the union and what came from where. Raises nothing; the caller
    stops on conflicts or header differences."""
    a, b = entries(lock3_doc), entries(perk_doc)
    conflicts, form_only = compare_shared(a, b)
    header = [{"field": k, "round3": lock3_doc.get(k), "perk_env": perk_doc.get(k)}
              for k in ("julia_version", "manifest_format") if lock3_doc.get(k) != perk_doc.get(k)]
    union = dict(a)
    added = sorted(set(b) - set(a))
    for n in added:
        union[n] = b[n]
    return {"round3_entries": len(a), "perk_env_entries": len(b), "shared": len(set(a) & set(b)),
            "added": added, "round3_only": sorted(set(a) - set(b)), "conflicts": conflicts,
            "header_differences": header, "form_only": form_only, "union": union}


def render(perk_text, perk_doc, trixi_path):
    """perk_env's text with Trixi's path line replaced by trixi_path (exactly one line)."""
    old = entries(perk_doc)["Trixi"]["path"]
    line = f'path = "{old}"'
    if perk_text.count(line) != 1:
        raise SystemExit(f"STOP: Trixi's path line occurs {perk_text.count(line)} times in perk_env")
    return perk_text.replace(line, f'path = "{trixi_path}"')


def check_render(text, plan, trixi_path):
    """The rendered text must parse to the planned union (normalised), with Trixi's path = trixi_path."""
    got = entries(tomllib.loads(text))
    want = plan["union"]
    bad = sorted(n for n in set(got) | set(want)
                 if n not in got or n not in want or norm(got[n], n == "Trixi") != norm(want[n], n == "Trixi"))
    if got.get("Trixi", {}).get("path") != trixi_path:
        bad.append("Trixi.path")
    return bad


def project_toml(perk_doc, trixi_path):
    e = entries(perk_doc)
    lines = ["[deps]"] + [f'{n} = "{e[n]["uuid"]}"' for n in DIRECT]
    lines += ["", "[sources]", f'Trixi = {{path = "{trixi_path}"}}']
    return "\n".join(lines) + "\n"


def cmd_merge(proj, trixi_path, lock3=LOCK3, perk=PERK):
    lock3_doc = tomllib.load(open(lock3, "rb"))
    perk_text = open(perk).read()
    perk_doc = tomllib.loads(perk_text)
    plan = plan_merge(lock3_doc, perk_doc)
    summary = {k: v for k, v in plan.items() if k != "union"}
    print(json.dumps(summary, indent=1, sort_keys=True))
    if plan["conflicts"] or plan["header_differences"]:
        print("STOP: the round 3 lockfile and perk_env disagree on a shared package (listed above); not resolved")
        return 2
    if plan["round3_only"]:
        print("STOP: round 3 entries missing from perk_env; the text rendering cannot carry them")
        return 2
    text = render(perk_text, perk_doc, trixi_path)
    bad = check_render(text, plan, trixi_path)
    if bad:
        print("STOP: rendered manifest differs from the planned union at", bad)
        return 2
    os.makedirs(proj, exist_ok=True)
    with open(os.path.join(proj, "Manifest.toml"), "w") as fh:
        fh.write(text)
    with open(os.path.join(proj, "Project.toml"), "w") as fh:
        fh.write(project_toml(perk_doc, trixi_path))
    with open(os.path.join(proj, "merge.json"), "w") as fh:
        json.dump(summary, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print(f"merge ok: {plan['round3_entries']} round 3 + {len(plan['added'])} added = {len(plan['union'])} entries")
    return 0


# ---------------------------------------------------------------- report

def entry_compare(committed_doc, rebuilt_doc):
    """Entry by entry: -> {"entries", "same", "missing" (committed, not rebuilt), "extra" (rebuilt, not committed),
    "version_differs", "tree_differs", "other_differs", "header"} (lists of names / fields)."""
    a, b = entries(committed_doc), entries(rebuilt_doc)
    out = {"entries": len(a), "rebuilt_entries": len(b), "missing": sorted(set(a) - set(b)),
           "extra": sorted(set(b) - set(a)), "version_differs": [], "tree_differs": [], "other_differs": [],
           "header": [k for k in ("julia_version", "manifest_format", "project_hash")
                      if committed_doc.get(k) != rebuilt_doc.get(k)]}
    same = 0
    for n in sorted(set(a) & set(b)):
        x, y = a[n], b[n]
        if x.get("version") != y.get("version"):
            out["version_differs"].append(n)
        if x.get("git-tree-sha1") != y.get("git-tree-sha1"):
            out["tree_differs"].append(n)
        rest = [f for f in sorted(set(x) | set(y)) if f not in ("version", "git-tree-sha1") and x.get(f) != y.get(f)]
        if rest:
            out["other_differs"].append({"name": n, "fields": rest})
        if x == y:
            same += 1
    out["same"] = same
    out["identical"] = (same == len(a) == len(b)) and not out["header"]
    return out


def gate_record(label, path):
    g = json.load(open(path))
    rec = {"label": label, **{k: g.get(k) for k in ("at", "ok", "items", "verdict_changes", "differences",
                                                     "run_r6_py_sha256")}}
    d = os.path.dirname(os.path.abspath(path))
    rec["sha256"] = {n: sha256(os.path.join(d, n)) for n in GATE_FILES if os.path.exists(os.path.join(d, n))}
    return rec


def gate_compare(new, last):
    """Against the last ENV_REBUILD_R6 gate record: the outcome fields and the gate_score.json sha256 must be equal
    (gate_r6.json carries a timestamp and the RUN path, so its sha256 is recorded, not compared)."""
    diffs = [k for k in ("ok", "items", "verdict_changes", "differences") if new.get(k) != last.get(k)]
    if new["sha256"].get("gate_score.json") != last["sha256"].get("gate_score.json"):
        diffs.append("gate_score.json sha256")
    return {"against": last["label"], "differences": diffs, "score_unchanged": not diffs}


def parse_snapshot(text):
    """`find /tmp/w0708/ -printf '%T@ %y %p\\n'` output -> {path: (mtime string, type)}."""
    out = {}
    for line in text.splitlines():
        t, y, p = line.split(" ", 2)
        out[p.rstrip("/") or "/"] = (t, y)
    return out


def mtime_check(before, after, r7=R7):
    """Pre-existing paths (in the snapshot taken before we started) against now. -> {"pre_existing", "missing",
    "modified": [paths whose mtime moved], "modified_dirs_same_listing": [the modified directories whose list of
    entries is unchanged], "new_outside_r7": [new paths not under r7 (r7's own parents excluded)]}."""
    def children(snap, d):
        return sorted(p for p in snap if os.path.dirname(p) == d)
    pre = {p: v for p, v in before.items() if not (p == r7 or p.startswith(r7 + "/"))}
    missing = sorted(p for p in pre if p not in after)
    modified = sorted(p for p in pre if p in after and after[p][0] != pre[p][0])
    parents = set()
    p = r7
    while p not in ("/", ""):
        parents.add(p)
        p = os.path.dirname(p)
    new = sorted(p for p in after if p not in before and p not in parents and not p.startswith(r7 + "/"))
    same_listing = [d for d in modified if after[d][1] == "d" and children(before, d) == children(after, d)]
    return {"pre_existing": len(pre), "missing": missing, "modified": modified,
            "modified_dirs_same_listing": same_listing, "new_outside_r7": new}


# Facts checked by hand for this record (labelled; the generator does not recompute them).
NOTES = (
    "Gate traces against run_r6/ (ENV_REBUILD_R6's last record) [checked by hand, 2026-12-08]: py_pygimli.jsonl, "
    "py_moose.jsonl and gate_score.json are byte-identical. jl_mutants.jsonl differs only in each record's 'file' "
    "field, the RUN directory: with that prefix replaced, both files hash to the same sha256. py_fixtures.jsonl and "
    "jl_fixtures.jsonl differ only in path strings (the RUN directory and the worktree the gate ran from); every "
    "record is equal after normalising those paths. gate_r6.json carries the time and the RUN path.",
)


def build(gates=(), r7=R7, snapshot=None):
    rebuilt = os.path.join(r7, "jl", "Manifest.toml")
    lock7 = tomllib.load(open(LOCK7, "rb"))
    doc = {"what": "round 7 G1: the Trixi.jl h3 project rebuilt from the committed round 3 lockfile plus the "
                   "spike_g1/perk_env.Manifest.toml entries of Convex, ECOS, NLsolve and their dependencies "
                   "(benchmark/claims_r7/rebuild_env_r7.sh), compared with the committed round 7 lockfile",
           "project": f"{r7}/jl", "lockfile": REL(LOCK7), "lockfile_sha256": sha256(LOCK7),
           "round3_lockfile": REL(LOCK3), "round3_lockfile_sha256": sha256(LOCK3),
           "perk_env": REL(PERK), "perk_env_sha256": sha256(PERK)}
    plan = plan_merge(tomllib.load(open(LOCK3, "rb")), tomllib.load(open(PERK, "rb")))
    doc["merge"] = {k: v for k, v in plan.items() if k != "union"}
    doc["lockfile_vs_inputs"] = {"round3_entries_kept_equal": sum(
        1 for n, e in entries(tomllib.load(open(LOCK3, "rb"))).items()
        if n in entries(lock7) and norm(entries(lock7)[n], n == "Trixi") == norm(e, n == "Trixi")),
        "entries": len(entries(lock7))}
    doc["comparison"] = entry_compare(lock7, tomllib.load(open(rebuilt, "rb")))
    vpath = os.path.join(r7, "versions.json")
    doc["versions"] = json.load(open(vpath)) if os.path.exists(vpath) else None
    doc["gates"] = [gate_record(*g.split("=", 1)) for g in gates]
    r6 = json.load(open(R6_RECORD))
    last = r6["gates"][-1]
    doc["r6_last_gate"] = {"label": last["label"], "at": last["at"], "sha256": last["sha256"]}
    doc["gate_comparison"] = [gate_compare(g, last) for g in doc["gates"]]
    doc["notes"] = NOTES
    doc["mtimes"] = None
    if snapshot:
        before = parse_snapshot(open(snapshot).read())
        import subprocess
        now = subprocess.run(["find", "/tmp/w0708/", "-printf", "%T@ %y %p\\n"], capture_output=True, text=True,
                             check=True).stdout
        doc["mtimes"] = mtime_check(before, parse_snapshot(now), r7)
    doc["all_identical"] = doc["comparison"]["identical"]
    return doc


def markdown(doc):
    c, m, v = doc["comparison"], doc["merge"], doc["versions"] or {}
    L = ["# Round 7, G1: Trixi.jl PERK member channel environment (ENV_REBUILD_R7)", "",
         "Written by `benchmark/claims_r7/env_rebuild_r7.py report` after `benchmark/claims_r7/rebuild_env_r7.sh` "
         "(PREREG_R7.md, entry \"Round 7, G1\", item 6). No resolve anywhere: the manifest is the union of two "
         "committed manifests, then `Pkg.instantiate`.", "",
         "## Lockfiles", "",
         f"- round 3 (kept unchanged, round 3's record): `{doc['round3_lockfile']}` sha256 "
         f"`{doc['round3_lockfile_sha256']}`",
         f"- spike manifest (source of the added entries): `{doc['perk_env']}` sha256 `{doc['perk_env_sha256']}`",
         f"- round 7 (new): `{doc['lockfile']}` sha256 `{doc['lockfile_sha256']}`", "",
         "## Merge (round 3 lockfile + perk_env entries)", "",
         f"- round 3 entries {m['round3_entries']}, perk_env entries {m['perk_env_entries']}, shared "
         f"{m['shared']}, added from perk_env {len(m['added'])}, round 3 entries absent from perk_env "
         f"{len(m['round3_only'])}",
         f"- version / tree / uuid / deps conflicts on shared packages: {len(m['conflicts'])}; header differences: "
         f"{len(m['header_differences'])}",
         "- same content, different TOML form: "
         + (", ".join(f"{x['name']} ({', '.join(x['fields'])})" for x in m["form_only"]) or "none"),
         f"- added: {', '.join(m['added'])}",
         f"- round 7 lockfile: {doc['lockfile_vs_inputs']['entries']} entries; round 3 entries carried with equal "
         f"content: {doc['lockfile_vs_inputs']['round3_entries_kept_equal']} of {m['round3_entries']} "
         "(Trixi compared without its path)", "",
         "## Rebuilt project against the committed round 7 lockfile", "",
         "| entries (committed) | entries (rebuilt) | equal | missing | extra | version differs | tree hash differs "
         "| other field differs | header differs | result |",
         "|---|---|---|---|---|---|---|---|---|---|",
         f"| {c['entries']} | {c['rebuilt_entries']} | {c['same']} | {len(c['missing'])} | {len(c['extra'])} | "
         f"{len(c['version_differs'])} | {len(c['tree_differs'])} | {len(c['other_differs'])} | "
         f"{', '.join(c['header']) or 'none'} | {'identical' if c['identical'] else 'DIFFERS'} |", ""]
    for k in ("missing", "extra", "version_differs", "tree_differs", "other_differs"):
        if c[k]:
            L.append(f"- {k}: {c[k]}")
    L += ["## Versions (recorded by install_r7.jl in the rebuilt project)", ""]
    if v:
        L += [f"- Julia {v.get('julia')}; OpenBLAS_jll {v.get('OpenBLAS_jll')}; libblastrampoline_jll "
              f"{v.get('libblastrampoline_jll')}; BLAS config `{v.get('blas_config')}`",
              f"- Trixi {v.get('Trixi')}, Convex {v.get('Convex')}, ECOS {v.get('ECOS')}, NLsolve {v.get('NLsolve')}",
              f"- project hash recomputed for the new Project.toml: `{v.get('project_hash')}` (equals the lockfile's: "
              f"{v.get('project_hash_ok')}); `using Trixi, Convex, ECOS, NLsolve`: {v.get('using_ok')}; "
              f"extensions loaded: {', '.join(v.get('extensions_loaded', []))}",
              f"- CPU: {v.get('cpu')} ({v.get('cpu_threads')} threads)"]
    else:
        L.append("- not recorded")
    L += ["", "## What the comparison shows, and scope", "",
          "- As in ENV_REBUILD_R6: the merged Manifest.toml was written before `Pkg.instantiate`, so equality after "
          "it mainly shows that Pkg did not rewrite it. The substance is that instantiate succeeded (Pkg fetches each "
          "package by its git-tree-sha1 and checks the tree hash), that the recomputed project hash equals the one "
          "in the manifest, and that precompile and `using` succeeded.",
          "- Location: one new directory, `/tmp/w0708/h3/r7/trixi-framework__Trixi.jl` (Trixi source `src/` "
          "exported with `git archive` at the record commit of population_archives.json; project `jl/`; its own "
          "depot `depot/`). Julia ran with `JULIA_DEPOT_PATH=<r7>/depot:/tmp/w0708/depot`: packages and caches "
          "already in the probe depot are read from it, and everything new (packages, artifacts, compile caches, "
          "Pkg logs) is written to the r7 depot. One side effect we did not foresee: `Pkg.instantiate` takes a "
          "pidlock next to every package it finds already installed in a writable depot, also the second one "
          "(Pkg Operations.jl:1622-1634: it creates and removes `packages/<Name>/<slug>.pid`), so the directory "
          "mtime of each such `packages/<Name>` in the probe depot moved; their entries and every file are "
          "unchanged (see the mtime check below). Running Pkg with the probe depot read-only would avoid it. "
          "A later probe of #0 / #1 has to put the r7 depot on its depot path.",
          "- The stdlib compile caches already in the probe depot were not reused: the first Pkg call compiled them "
          "again into the r7 depot (about 3 min, the `hash` step). We did not find out why.",
          "- Trixi's `path` is the r7 source directory, not round 3's `/tmp/w0708/h3/src/trixi-framework__Trixi.jl` "
          "(that directory does not exist since the /tmp sweep, and this task may add only one directory).",
          "", "## 13.5 gate (`run_r6.py gate`), after the change", ""]
    for g, cmp in zip(doc["gates"], doc["gate_comparison"]):
        L.append(f"- {g['label']}: ok {g['ok']}, items {g['items']}, verdict changes {g['verdict_changes']}, "
                 f"differences {g['differences']} (at {g['at']}; run_r6.py sha256 `{g['run_r6_py_sha256']}`)")
        L += [f"  - `{n}` sha256 `{h}`" for n, h in g["sha256"].items()]
        L.append(f"  - against ENV_REBUILD_R6's last record ({cmp['against']}): "
                 + ("gate score unchanged (ok / items / verdict changes / differences equal, gate_score.json "
                    "byte-identical)" if cmp["score_unchanged"] else f"CHANGED: {cmp['differences']}"))
    if not doc["gates"]:
        L.append("- not run")
    lg = doc["r6_last_gate"]
    L += [f"- ENV_REBUILD_R6's last record ({lg['label']}, at {lg['at']}): `gate_score.json` sha256 "
          f"`{lg['sha256'].get('gate_score.json')}`, `gate_r6.json` sha256 `{lg['sha256'].get('gate_r6.json')}`"]
    L += [f"- {n}" for n in doc["notes"]]
    L += ["", "## /tmp/w0708 mtime check (snapshot taken before our first step, compared at report time)", ""]
    mt = doc.get("mtimes")
    if mt:
        L += [f"- pre-existing paths: {mt['pre_existing']}; missing now: {len(mt['missing'])}; mtime moved: "
              f"{len(mt['modified'])}, of which directories with an unchanged list of entries: "
              f"{len(mt['modified_dirs_same_listing'])}; new paths outside the r7 directory (and its parents): "
              f"{len(mt['new_outside_r7'])}"]
        other = [p for p in mt["modified"] if p not in mt["modified_dirs_same_listing"]]
        if mt["modified"]:
            L.append("- mtime moved (directory, same entries): "
                     + ", ".join(f"`{p}`" for p in mt["modified_dirs_same_listing"]))
        r7_parent = [p for p in other if (doc["project"].rsplit("/jl", 1)[0]).startswith(p + "/")]
        if r7_parent:
            L.append("- mtime moved because the new r7 directory was created in it (allowed): "
                     + ", ".join(f"`{p}`" for p in r7_parent))
        other = [p for p in other if p not in r7_parent]
        if other:
            L.append("- mtime moved, contents or listing changed: " + ", ".join(f"`{p}`" for p in other))
        for k in ("missing", "new_outside_r7"):
            if mt[k]:
                L.append(f"- {k}: " + ", ".join(f"`{p}`" for p in mt[k]))
    else:
        L.append("- not run")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("merge")
    m.add_argument("proj")
    m.add_argument("trixi_src")
    r = sub.add_parser("report")
    r.add_argument("--gate", action="append", default=[], metavar="LABEL=RUN/gate_r6.json")
    r.add_argument("--mtimes", metavar="SNAPSHOT", help="`find /tmp/w0708/ -printf '%%T@ %%y %%p\\n'` taken before")
    a = ap.parse_args(argv)
    if a.cmd == "merge":
        return cmd_merge(a.proj, a.trixi_src)
    doc = build(a.gate, snapshot=a.mtimes)
    with open(OUT_JSON, "w") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
        fh.write("\n")
    with open(OUT_MD, "w") as fh:
        fh.write(markdown(doc))
    print(markdown(doc))
    return 0 if doc["all_identical"] else 1


if __name__ == "__main__":
    sys.exit(main())
