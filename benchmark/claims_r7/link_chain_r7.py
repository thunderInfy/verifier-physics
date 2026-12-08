"""Round 7: the link-chain record of decision 7(i) and the UNDER-SPECIFIED rule of PREREG_R7.md item 1.

Two parts, kept apart on purpose:

BUILD (`build_record`, `build_all`, command `build`). For each claim it writes the link-chain record that decision
7(i) of benchmark/claims_r6/DESIGN_FAMILY_CLAIMS.md asks for ("the claim record stores that link chain"). Until now
that check existed only as prose (DESIGN_FAMILY_CLAIMS.md section 4.3, done by hand on 2026-12-08). The build reads
only:
  * the resolved claim (benchmark/claims_r7/fill_r7.resolve_repo_r7 on the round 5 primary writer files, the loader of
    run_r5.load_repos): its function string and its evidence items (file, lines, quote);
  * the committed docs bundle benchmark/claims_r5/docs/<repo>/ (the pages the evidence cites);
  * the repository at its record commit (benchmark/stepmap/population_archives.json), read with git (ls-tree, show)
    from a local clone, for the docstring files an @ref link on a cited line leads to and for the example files a
    link names. Nothing is built, run or fetched.
It records every step with path, line and sha256, and is written to LINK_CHAIN_R7.json (committed).

  The chain, mechanically:
  L0 CITED PAGES. Every bundle file an evidence item of the claim cites (whole page).
  L1 DOCSTRING FILES. Every `[`Name`](@ref)` link on a cited line of a cited page whose last dotted component equals
     the last dotted component of the claim's function string. Its target is every source file of the repository at
     the record commit (rule S of benchmark/adapters_r5/make_adapter_inputs.py: .jl/.py, no test/example/docs/hidden
     directories) holding a definition of that name (`struct`, `mutable struct`, `abstract type`, `function`, `def`,
     `class`, at the start of a line). The whole file is scanned.
  EXAMPLE LINKS. In every L0 page, every L1 file and the claim's own text (its evidence quotes), every occurrence of
     a path into an `examples/` directory (`examples/...`) or of an `elixir_*` file name is an example link. A link
     with a full path is looked up at the record commit; a bare `elixir_*` name is matched against the base names of
     the tracked files under any `examples/` directory. A directory link (no file) names no file.
  NAMES THE DATA. A linked example file names the data iff it is a tracked blob at the record commit and contains a
     call of the function (its last dotted component followed by `(`). Lines are recorded.
  DOCS-NAMED MEMBER (chain depth 0). A line of an L0 page with a call of the function whose first argument is a
     number literal (`Name(6, ...)`): the docs page itself names a member, as the tutorial lines of PERK2/PERK3 do.
     A signature written with a parameter name (`Name(num_stages, ...)`) is not a member.
  OPEN RANGE. An evidence quote, or the cited lines of a cited page, matching OPEN_RANGE ("at least five stages",
  "5 or more"). Recorded with file and line.

RULE (`under_specified`), reads ONE record and nothing else (entry item 1): the claim is UNDER-SPECIFIED iff
  (1) the record has at least one open-range line, AND
  (2) the record has no docs-named member (the docs give ONLY the open range), AND
  (3) no reachable example names the data.
Anything else is not UNDER-SPECIFIED. No key is listed by hand anywhere in this file.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
R5 = os.path.join(ROOT, "benchmark", "claims_r5")
RECORD = os.path.join(HERE, "LINK_CHAIN_R7.json")
BASELINE = os.path.join(ROOT, "benchmark", "claims_r6", "REACH_BASELINE.json")
SCHEMA = "claims_r7/link_chain v1"
UNDER_SPECIFIED = "UNDER-SPECIFIED"

_NUM_WORDS = "one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve"
OPEN_RANGE = re.compile(rf"\bat\s+least\s+(?:\d+|{_NUM_WORDS})\b|\b(?:\d+|{_NUM_WORDS})\s+or\s+more\b", re.I)
EXAMPLE_PATH = re.compile(r"(?<![\w-])examples/[\w./-]*")
ELIXIR_NAME = re.compile(r"(?<![\w/.-])elixir_[\w.-]+")
REF_LINK = re.compile(r"\[`?([\w.!]+)`?\]\(@ref\)")
DEF_KW = r"(?:mutable\s+struct|struct|abstract\s+type|function|def|class)"
SOURCE_EXTS = (".jl", ".py")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def last_name(function: str) -> str:
    """'Trixi.PairedExplicitRK4' -> 'PairedExplicitRK4'; an argument list is dropped."""
    return function.split("(")[0].strip().split(".")[-1]


# ---------------------------------------------------------------- repository access (git, read-only)

class GitTree:
    """The tracked files of a clone at one commit, read with `git ls-tree` / `git show` (no checkout, no network)."""

    def __init__(self, git_dir: str, commit: str):
        self.git_dir, self.commit = git_dir, commit
        out = subprocess.run(["git", "-C", git_dir, "ls-tree", "-r", "-z", "--full-tree", commit],
                             capture_output=True, check=True).stdout
        self.blobs = {}
        for rec in out.split(b"\0"):
            if rec:
                meta, path = rec.split(b"\t", 1)
                mode, typ, _oid = meta.split()
                if typ == b"blob" and mode != b"120000":
                    self.blobs[path.decode("utf-8", "surrogateescape")] = None

    def paths(self):
        return sorted(self.blobs)

    def read(self, path: str) -> bytes | None:
        if path not in self.blobs:
            return None
        if self.blobs[path] is None:
            self.blobs[path] = subprocess.run(["git", "-C", self.git_dir, "show", f"{self.commit}:{path}"],
                                              capture_output=True, check=True).stdout
        return self.blobs[path]


class DictTree:
    """The same interface over a {path: bytes} dict (tests)."""

    def __init__(self, files: dict):
        self.blobs = {p: (b.encode() if isinstance(b, str) else b) for p, b in files.items()}

    def paths(self):
        return sorted(self.blobs)

    def read(self, path):
        return self.blobs.get(path)


def _excluded(path: str) -> bool:
    """Rule S's directory rule (make_adapter_inputs.EXCLUDED_DIRS, hidden directories)."""
    excluded = ("test", "tests", "example", "examples", "doc", "docs", "benchmark", "benchmarks")
    return any(d.startswith(".") or d.lower() in excluded for d in path.split("/")[:-1])


def _lines(b: bytes) -> list[str]:
    return b.decode("utf-8", "replace").splitlines()


# ---------------------------------------------------------------- the build

def _example_links(text_lines, where: str):
    """[(where, line, target)] for every example link in the lines (1-based line numbers)."""
    out = []
    for i, line in enumerate(text_lines, 1):
        for m in EXAMPLE_PATH.finditer(line):
            out.append({"from": where, "line": i, "target": m.group(0).rstrip(".")})
        for m in ELIXIR_NAME.finditer(line):
            out.append({"from": where, "line": i, "target": m.group(0).rstrip(".")})
    return out


def _resolve_example(target: str, tree) -> list[str]:
    """Tracked files a link target names: the path itself, or for a bare elixir_* name, every tracked file under an
    examples/ directory with that base name. A directory or a missing path gives []."""
    if "/" in target:
        return [target] if tree.read(target) is not None else []
    return [p for p in tree.paths() if "examples/" in ("/" + p) and p.rsplit("/", 1)[-1] == target]


def _calls(text_lines, name: str):
    pat = re.compile(rf"(?<!\w){re.escape(name)}\s*\(")     # 'Name(' and 'Module.Name(', not 'OtherName('
    return [{"line": i, "text": t.strip()} for i, t in enumerate(text_lines, 1) if pat.search(t)]


def build_record(claim_id: str, function: str, evidence: list[dict], bundle_dir: str, tree, record_commit: str) -> dict:
    """The link-chain record of one claim (see the module docstring). `evidence` = [{file, lines: [a, b], quote}]."""
    name = last_name(function)
    member_call = re.compile(rf"(?<!\w){re.escape(name)}\s*\(\s*[0-9]")
    pages, open_range, members, links, docstrings = {}, [], [], [], []
    cited = {}
    for ev in evidence:
        cited.setdefault(ev["file"], set()).update(range(ev["lines"][0], ev["lines"][1] + 1))
        for m in OPEN_RANGE.finditer(ev.get("quote") or ""):
            open_range.append({"file": ev["file"], "line": ev["lines"][0], "where": "claim quote",
                               "match": m.group(0), "text": ev["quote"]})
    links += [dict(x, **{"from": "claim quote " + str(k)})
              for k, ev in enumerate(evidence) for x in _example_links([ev.get("quote") or ""], "")]
    ref_names = set()
    for rel in sorted(cited):
        p = os.path.realpath(os.path.join(bundle_dir, rel))
        if not p.startswith(os.path.realpath(bundle_dir) + os.sep) or not os.path.isfile(p):
            pages[rel] = {"sha256": None, "lines": sorted(cited[rel]), "note": "not in the bundle"}
            continue
        b = open(p, "rb").read()
        lines = _lines(b)
        pages[rel] = {"sha256": sha256_bytes(b), "lines": sorted(cited[rel]), "n_lines": len(lines)}
        for i in sorted(cited[rel]):
            if 1 <= i <= len(lines):
                for m in OPEN_RANGE.finditer(lines[i - 1]):
                    open_range.append({"file": rel, "line": i, "where": "cited line", "match": m.group(0),
                                       "text": lines[i - 1].strip()})
                for m in REF_LINK.finditer(lines[i - 1]):
                    if last_name(m.group(1)) == name:
                        ref_names.add(m.group(1))
        for i, t in enumerate(lines, 1):
            if member_call.search(t):
                members.append({"file": rel, "line": i, "text": t.strip()})
        links += _example_links(lines, rel)
    defn = re.compile(rf"^\s*{DEF_KW}\s+{re.escape(name)}\b")
    for ref in sorted(ref_names):
        files = []
        for path in tree.paths():
            if not path.endswith(SOURCE_EXTS) or _excluded(path):
                continue
            b = tree.read(path)
            lines = _lines(b)
            hits = [i for i, t in enumerate(lines, 1) if defn.search(t)]
            if hits:
                files.append({"path": path, "sha256": sha256_bytes(b), "definition_lines": hits})
                links += _example_links(lines, path)
        docstrings.append({"ref": ref, "files": files})
    examples = []
    for t in sorted({x["target"] for x in links}):
        for path in _resolve_example(t, tree) or [None]:
            if path is None:
                examples.append({"target": t, "path": None, "in_tree": False, "names_data": False, "calls": []})
                continue
            b = tree.read(path)
            calls = _calls(_lines(b), name)
            examples.append({"target": t, "path": path, "in_tree": True, "sha256": sha256_bytes(b),
                             "names_data": bool(calls), "calls": calls})
    seen, uniq = set(), []
    for o in open_range:                   # the same line is often cited by both writers
        k = (o["file"], o["line"], o["where"], o["match"])
        if k not in seen:
            seen.add(k)
            uniq.append(o)
    return {"claim": claim_id, "function": function, "name": name, "record_commit": record_commit,
            "pages": pages, "docstrings": docstrings, "open_range": uniq, "docs_named_members": members,
            "example_links": links, "reachable_examples": examples}


# ---------------------------------------------------------------- the rule (record only)

def under_specified(record: dict) -> dict:
    """PREREG_R7.md item 1, from the link-chain record alone. -> {'class': 'UNDER-SPECIFIED' | None, 'why': str}."""
    opened = record.get("open_range") or []
    members = record.get("docs_named_members") or []
    naming = [e for e in record.get("reachable_examples") or [] if e.get("names_data")]
    if not opened:
        why = "no open range in the docs the claim cites"
    elif members:
        why = "the docs name a member: " + "; ".join(f"{m['file']}:{m['line']}" for m in members)
    elif naming:
        why = "a reachable example names the data: " + "; ".join(
            f"{e['path']}:{e['calls'][0]['line']}" for e in naming)
    else:
        return {"class": UNDER_SPECIFIED,
                "why": "open range (" + "; ".join(f"{o['file']}:{o['line']} '{o['match']}'" for o in opened)
                       + "), no docs-named member, no reachable example names the data"}
    return {"class": None, "why": why}


def classify_all(doc: dict) -> dict:
    """{claim id: under_specified(record)} for every record of a LINK_CHAIN_R7.json document."""
    return {r["claim"]: under_specified(r) for r in doc["records"]}


def load(path: str = RECORD) -> dict:
    with open(path) as fh:
        return json.load(fh)


# ---------------------------------------------------------------- build over the 23 preregistered claims

def _load_mod(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def baseline_ids(path: str = BASELINE) -> list[str]:
    with open(path) as fh:
        return [c["claim"] for c in json.load(fh)["claims"]]


def build_all(clones: str) -> dict:
    """Records for the 23 in-domain claims of REACH_BASELINE.json, from the round 7 resolution."""
    for p in (R5, HERE):
        if p not in sys.path:
            sys.path.insert(0, p)
    run_r5 = _load_mod("run_r5", os.path.join(R5, "run_r5.py"))
    import fill_r7 as F
    import inputs_hash as IH
    with open(os.path.join(ROOT, "benchmark", "stepmap", "population_archives.json")) as fh:
        archives = json.load(fh)["archives"]
    ids = baseline_ids()
    want = {i.split("#")[0] for i in ids}
    records = []
    for r in run_r5.load_repos():
        if r["repo"] not in want:
            continue
        bdir = str(IH.bundle_dir(r["repo"]))
        res = F.resolve_repo_r7(r["repo"], r["writer_a"], r["writer_b"], bdir)
        commit = archives[r["repo"]]["commit"]
        tree = GitTree(os.path.join(clones, r["repo"].replace("/", "__")), commit)
        for i, rc in enumerate(res.claims):
            cid = f"{r['repo']}#{i}"
            if cid not in ids:
                continue
            ev = [{"file": e.file, "lines": list(e.lines), "quote": e.quote} for _w, e in rc.evidence]
            records.append(build_record(cid, rc.function, ev, bdir, tree, commit))
    records.sort(key=lambda x: ids.index(x["claim"]))
    if [x["claim"] for x in records] != ids:
        raise SystemExit("the build did not find every baseline claim")
    me = open(os.path.abspath(__file__), "rb").read()
    return {"schema": SCHEMA, "what": "link-chain records (DESIGN_FAMILY_CLAIMS.md decision 7(i)) of the 23 in-domain "
                                      "claims of REACH_BASELINE.json, built by link_chain_r7.py build",
            "builder_sha256": sha256_bytes(me), "records": records}


def dumps(doc: dict) -> str:
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="write LINK_CHAIN_R7.json from the bundle and the clones")
    b.add_argument("--clones", required=True)
    b.add_argument("--out", default=RECORD)
    sub.add_parser("classify", help="print the UNDER-SPECIFIED decision of every committed record")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        with open(a.out, "w") as fh:
            fh.write(dumps(build_all(a.clones)))
        return 0
    for cid, d in classify_all(load()).items():
        print(f"{cid}\t{d['class'] or '-'}\t{d['why']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
