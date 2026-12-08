"""Round 6: a fresh repository sample, drawn by a fixed rule and sealed (only its sha256 is committed) before the
round 6 reach build exists. The rule and the consumption / stop rule are in benchmark/claims_r6/PREREG_R6_SAMPLE.md.

Usage (from the repository root, Python 3.12 as pinned by uv):
    uv run python benchmark/claims_r6/sample_r6.py --write-excluded          # writes EXCLUDED_PRIOR.json (in repo)
    uv run python benchmark/claims_r6/sample_r6.py --out /tmp/r6_sample/SAMPLE_R6.json [--clones /tmp/r6_clones]
                                                   [--julia /tmp/w0708/julia/bin/julia]
    uv run python benchmark/claims_r6/sample_r6.py --verify /tmp/r6_sample/SAMPLE_R6.json

The sample run prints only the sha256 of the output and counts; it never prints a repository name. --out must be
outside the git repository (the list is held outside the repository until the reach build has merged).

THE RULE (every step is code below; nothing is decided at run time)

S1 SOURCE. GitHub's repository search API, unauthenticated (no token is read or sent; git runs with credential
   helpers disabled and terminal prompts off). The query is benchmark/artifact_harvest/source_list.py's QUERY
   (version 2), imported, not copied, with its three pools: Python; Julia; C, C++ and Fortran pooled. sort=stars,
   order=desc, 100 per page, pages 1, 2, ... in turn, never past GitHub's 1000-result cap (page 10). The pages of a
   pool are fetched only as far as the pool needs. One search request at most every SEARCH_PAUSE seconds (the
   unauthenticated limit is 10 per minute). An HTTP error, a rate limit or an "incomplete_results" answer stops the
   run with nothing written (source_list.Stop).
S2 RANK ORDER inside a pool: stars descending, ties by full name (Python string order, as source_list.py). A
   repository is released for examination only when every result with at least its stars has been fetched (its
   stars are above the lowest stars of the last page fetched, or the query has no more results), so ties across a
   page boundary are ordered by name too. The C/C++/Fortran pool merges its three language streams in that order.
   A full name seen twice (pages shift while stars change) is examined once. Its rank in pool = its position in
   this order, counting every repository examined.
S3 EXCLUDED: every repository named in a committed file of an earlier round (EXCLUDED_PRIOR.json, built by
   build_excluded below from the tracked files under benchmark/, benchmark/claims_r6/ itself not read). Kinds:
   'json-field' (the value of a key full_name / repo / repository in a .json or .jsonl file, when it has the form
   owner/name), 'md-row' (a markdown table row '| <n> | owner/name |', as benchmark/claims_r5/REPOS.md),
   'github-url' (github.com/<owner>/<name> anywhere in a tracked file, any extension), 'dir-name' (a directory on a
   tracked path named <owner>__<name>[__...], the form the earlier rounds used for per-repository folders). Dict
   keys are not read (in the earlier files they are file paths, not repositories). Names are compared lower-cased,
   after removing a trailing
   '.git' and trailing dots. The run rebuilds the set from the working tree and stops if it differs from the
   committed EXCLUDED_PRIOR.json.
S4 FILTERS, in rank order, per repository, first failure decides:
   F1 not in EXCLUDED_PRIOR.json; not a fork (the search item's fork flag); not empty (git ls-remote returns a head
      for the default branch; that head is the recorded commit). Then the commit alone is fetched (git fetch
      --depth 1 of that SHA) into CLONES/<owner>__<name>. git ls-remote and git fetch are tried three times
      (10 s apart); a third failure stops the run with nothing written.
   F2 DOCS CLAIM: a prose documentation file at that commit has a match of DOC_ORDER_RE. Prose documentation file:
      a tracked file whose name starts with 'readme' (any case) at any depth, with no extension or one in
      PROSE_EXTS; or a tracked file with an extension in PROSE_EXTS that has a directory named doc, docs or
      documentation (any case) on its path at any depth. Files are read with population.read_archive (git ls-tree
      + git cat-file, every tracked file), so the size limit (grep_rule.json, 2,000,000 bytes) and the symbolic
      link skip are population.py's. Text is decoded with population.decode; the pattern runs over the whole file
      (so 'within 80 characters' spans line breaks). Every line at which a match starts is recorded as
      '<path>:<line>' (after a match the search restarts at the next line).
   F3 STEP MAP: benchmark/stepmap/population.py's rules R1, R3-R8 find at least one candidate (any language, in
      scope or excluded by rule). population.py is imported, never edited: its main() reads only the round 1
      repositories, so its per-repository steps (read_archive, PyFile + analyse_python_repo, compiled_defs,
      run_julia + analyse_julia_repo, with grep_rule.json's extensions, size limit and T pattern from load_pins)
      are called in the order main() calls them, in a child process with the network refused exactly as main()
      refuses it (R1), with Python 3.12 and the pinned Julia binary (julia version 1.13.4). The tree sha256 of rule
      R1 is recorded (there is no earlier pin to check it against).
S5 QUOTA: per pool, repositories are examined in rank order until QUOTA pass all filters (Python 14, Julia 14,
   C/C++/Fortran 12). If the pool's results end first, the pool is short and the output says so. Every examined
   repository is recorded: included, or rejected with its filter and reason. Language is recorded, never filtered.
S6 OUTPUT: one canonical JSON file (sorted keys, indent 1, ASCII, newline at end): the query time (UTC, the time
   of the first search request), the pins (this script's sha256, population.py, population_jl.jl, grep_rule.json,
   source_list.py, EXCLUDED_PRIOR.json), the included repositories per pool with their pins (full name, stars,
   language, pool, rank, default branch, commit, tree sha256, F2 matches, F3 counts), every rejected repository,
   the counts, and the consumption order (pools interleaved: Python 1, Julia 1, C/C++/Fortran 1, Python 2, ...; a
   pool that has run out is skipped). Clones of rejected repositories are deleted after they are recorded; the
   clones of included ones are kept under CLONES.

Standard library and git only (and population.py's own Julia helper for F3).
"""
from __future__ import annotations

import argparse
import hashlib
import heapq
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "artifact_harvest"))
sys.path.insert(0, os.path.join(ROOT, "benchmark", "stepmap"))
import source_list  # noqa: E402  (query v2 and the API client; imported, never edited)
import population  # noqa: E402  (13.2 step-map rules; imported, never edited)

EXCLUDED_PRIOR = os.path.join(HERE, "EXCLUDED_PRIOR.json")
SAMPLE_SHA = os.path.join(HERE, "SAMPLE_R6.sha256")
OWN_DIR = "benchmark/claims_r6/"
QUOTA = {"Python": 14, "Julia": 14, "C/C++/Fortran": 12}
PER_PAGE = 100
MAX_PAGE = 10            # GitHub search returns at most 1000 results
SEARCH_PAUSE = 7.0       # seconds between search requests (10 per minute unauthenticated)
DEFAULT_CLONES = "/tmp/r6_clones"
DEFAULT_JULIA = "/tmp/w0708/julia/bin/julia"
GIT_TIMEOUT = 3600

# ---- F2: the documentation claim pattern (fixed before the run) ----
PROSE_EXTS = (".md", ".rst", ".txt", ".tex")
DOC_DIRS = ("doc", "docs", "documentation")
ORDINAL = r"\b(?:first|second|third|fourth|fifth|\d+(?:st|nd|rd|th))[- ]order\b"
TIME_WORD = r"\b(?:time|temporal|runge|rk|integrat|step|explicit|implicit|imex|ssp)"
SCHEME_TOKEN = (r"\b(?:RK\d|SSPRK|Runge.Kutta|Heun|Adams.Bashforth|BDF\d?\b|Crank.Nicolson|leap.?frog|Verlet"
                r"|IMEX\b|ARK\d|Rosenbrock|low.storage)")
DOC_ORDER = (r"%s.{0,80}?%s|%s.{0,80}?%s|%s" % (ORDINAL, TIME_WORD, TIME_WORD, ORDINAL, SCHEME_TOKEN))
DOC_ORDER_RE = re.compile(DOC_ORDER, re.IGNORECASE | re.DOTALL)

# ---- S3: names of repositories ----
OWNER_NAME = r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}"
NAME_RE = re.compile(r"^%s$" % OWNER_NAME)
URL_RE = re.compile(r"github\.com/([A-Za-z0-9][A-Za-z0-9-]{0,38})/([A-Za-z0-9_.-]{1,100})")
MD_ROW_RE = re.compile(r"^\|\s*\d+\s*\|\s*(%s)\s*\|" % OWNER_NAME, re.MULTILINE)
DIR_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9-]{0,38})__([A-Za-z0-9][A-Za-z0-9_.-]*?)(?:__.*)?$")
JSON_FIELDS = ("full_name", "repo", "repository")


class Stop(RuntimeError):
    """The rule cannot be applied completely; nothing is written."""


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def file_sha(path: str) -> str:
    with open(path, "rb") as f:
        return sha256_bytes(f.read())


def canonical(doc) -> bytes:
    return (json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=True) + "\n").encode("ascii")


# ================================================================ S3 exclusion set

def norm_name(s: str):
    """owner/name lower-cased, '.git' and trailing dots removed; None if it is not of that form."""
    s = s.strip()
    if s.lower().endswith(".git"):
        s = s[:-4]
    s = s.rstrip(".")
    if not NAME_RE.match(s) or s.split("/")[1] in ("", ".", ".."):
        return None
    return s.lower()


def names_in_file(rel: str, data: bytes):
    """-> set of (name, kind, where) found in one tracked file (rel: its repository path). 'where' is the file, or
    for 'dir-name' the directory path."""
    found = set()
    text = data.decode("utf-8", "replace")
    for m in URL_RE.finditer(text):
        n = norm_name(m.group(1) + "/" + m.group(2))
        if n:
            found.add((n, "github-url", rel))
    if rel.endswith(".md"):
        for m in MD_ROW_RE.finditer(text):
            n = norm_name(m.group(1))
            if n:
                found.add((n, "md-row", rel))

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in JSON_FIELDS and isinstance(v, str) and norm_name(v):
                    found.add((norm_name(v), "json-field", rel))
                walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    if rel.endswith(".json"):
        try:
            walk(json.loads(text))
        except ValueError:
            pass
    elif rel.endswith(".jsonl"):
        for line in text.splitlines():
            try:
                walk(json.loads(line))
            except ValueError:
                pass
    comps = rel.split("/")
    for i, comp in enumerate(comps[:-1]):
        m = DIR_RE.match(comp)
        if m:
            n = norm_name(m.group(1) + "/" + m.group(2))
            if n:
                found.add((n, "dir-name", "/".join(comps[:i + 1])))
    return found


def tracked_benchmark_files(root: str):
    out = subprocess.run(["git", "-C", root, "ls-files", "-z", "--", "benchmark"], capture_output=True,
                         check=True).stdout
    return sorted(p.decode("utf-8", "surrogateescape") for p in out.split(b"\0")
                  if p and not p.decode("utf-8", "surrogateescape").startswith(OWN_DIR))


REQUIRED_SOURCES = ("benchmark/artifact_harvest/source_list.json", "benchmark/artifact_harvest/source_list_v1.json",
                    "benchmark/artifact_harvest/source_list_v2_unquoted.json", "benchmark/claims_r5/REPOS.md",
                    "benchmark/stepmap/population.json")


def build_excluded(root: str, files):
    """{name: sorted ['<kind> <path>', ...]} over the given tracked files (paths relative to root)."""
    names = {}
    for rel in files:
        p = os.path.join(root, rel)
        if not os.path.isfile(p) or os.path.islink(p):
            continue
        with open(p, "rb") as f:
            data = f.read()
        for n, kind, where in names_in_file(rel, data):
            names.setdefault(n, set()).add("%s %s" % (kind, where))
    return {n: sorted(s) for n, s in sorted(names.items())}


def excluded_doc(root: str = ROOT):
    files = tracked_benchmark_files(root)
    missing = [r for r in REQUIRED_SOURCES if r not in files]
    if missing:
        raise Stop("required source files not tracked: %r" % missing)
    names = build_excluded(root, files)
    return {
        "what": "Repositories of earlier rounds, excluded from the round 6 sample (rule S3 of "
                "benchmark/claims_r6/sample_r6.py). Names lower-cased; per name, the kind of mention and the file.",
        "files_scanned": len(files),
        "kinds": ["dir-name", "github-url", "json-field", "md-row"],
        "required_sources": list(REQUIRED_SOURCES),
        "names": names,
    }


# ================================================================ S1/S2 ranked search streams

def item_key(it):
    return (-it["stars"], it["full_name"])


def ranked_stream(fetch_page):
    """Yield search items in rank order (S2). fetch_page(page) -> list of items (dicts with full_name, stars, ...)
    in the API's order. Pages are fetched lazily; at most MAX_PAGE pages."""
    buf, page, done, seen = [], 0, False, set()
    while True:
        if not done:
            page += 1
            items = fetch_page(page)
            for it in items:
                if it["full_name"] not in seen:
                    seen.add(it["full_name"])
                    buf.append(it)
            if len(items) < PER_PAGE or page >= MAX_PAGE:
                done = True
            floor = min((it["stars"] for it in items), default=None)
        buf.sort(key=item_key)
        if done:
            for it in buf:
                yield it
            return
        ready = [it for it in buf if it["stars"] > floor]
        buf = [it for it in buf if it["stars"] <= floor]
        for it in ready:
            yield it


def pool_stream(fetchers):
    """Merge the ranked streams of a pool's languages (S2); a name seen twice is yielded once."""
    seen = set()
    for it in heapq.merge(*[ranked_stream(f) for f in fetchers], key=item_key):
        if it["full_name"] not in seen:
            seen.add(it["full_name"])
            yield it


def examine_pool(stream, quota, examine):
    """Take repositories in rank order until `quota` pass. examine(item, rank) -> (True, pins) or
    (False, (filter, reason, extra)). -> (included, rejected, short)."""
    included, rejected, rank = [], [], 0
    stream = iter(stream)
    while len(included) < quota:
        it = next(stream, None)
        if it is None:
            break
        rank += 1
        ok, res = examine(it, rank)
        if ok:
            included.append(res)
        else:
            flt, reason, extra = res
            row = {"full_name": it["full_name"], "stars": it["stars"], "language": it.get("language"),
                   "rank_in_pool": rank, "filter": flt, "reason": reason}
            row.update(extra)
            rejected.append(row)
    return included, rejected, len(included) < quota


def interleave(pools):
    """[(pool, [names in rank order])] -> consumption order Py1, Jl1, C1, Py2, ..."""
    out, i = [], 0
    while any(i < len(names) for _, names in pools):
        for p, names in pools:
            if i < len(names):
                out.append({"pool": p, "full_name": names[i], "position_in_pool": i + 1})
        i += 1
    for k, row in enumerate(out):
        row["order"] = k + 1
    return out


class Searcher:
    """GitHub search, unauthenticated, through source_list's client; one request per SEARCH_PAUSE seconds."""

    def __init__(self):
        self.last = None
        self.first_at = None
        self.log = []

    def fetcher(self, lang):
        q = source_list.QUERY.format(L=lang)

        def fetch(page):
            if self.last is not None:
                wait = SEARCH_PAUSE - (time.monotonic() - self.last)
                if wait > 0:
                    time.sleep(wait)
            at = source_list._now()
            self.first_at = self.first_at or at
            params = {"q": q, "sort": "stars", "order": "desc", "per_page": PER_PAGE, "page": page}
            url = "%s/search/repositories?%s" % (source_list.API, urllib.parse.urlencode(params))
            try:
                body, _ = source_list._get(url)
            finally:
                self.last = time.monotonic()
            data = json.loads(body)
            if data.get("incomplete_results"):
                raise Stop("incomplete_results (language %s, page %d)" % (lang, page))
            items = [{"full_name": it["full_name"], "stars": it["stargazers_count"], "language": it.get("language"),
                      "fork": bool(it.get("fork")), "archived": bool(it.get("archived")),
                      "default_branch": it["default_branch"], "size_kb": it.get("size"), "query_language": lang}
                     for it in data["items"]]
            self.log.append({"language": lang, "page": page, "queried_at": at, "total_count": data["total_count"],
                             "items": len(items)})
            return items
        return fetch


# ================================================================ git

def _git_env():
    env = dict(os.environ)
    for k in list(env):
        if k.startswith("GIT_") or k in ("GH_TOKEN", "GITHUB_TOKEN"):
            del env[k]
    env["GIT_TERMINAL_PROMPT"] = "0"
    env["GIT_ASKPASS"] = "/bin/false"
    env["SSH_ASKPASS"] = "/bin/false"
    return env


GIT_NOAUTH = ["git", "-c", "credential.helper=", "-c", "core.askPass=/bin/false"]


def remote_head(full_name, branch):
    url = "https://github.com/%s.git" % full_name
    for attempt in range(3):
        try:
            p = subprocess.run(GIT_NOAUTH + ["ls-remote", url, "refs/heads/" + branch], capture_output=True,
                               text=True, env=_git_env(), timeout=600)
            if p.returncode == 0:
                break
            last = p.returncode
        except subprocess.TimeoutExpired:
            last = "timeout"
        time.sleep(10)
    else:
        raise Stop("git ls-remote failed three times (%s)" % last)
    for line in p.stdout.splitlines():
        sha, ref = line.split("\t", 1)
        if ref == "refs/heads/" + branch:
            return sha
    return None


def fetch_commit(clones, full_name, sha):
    d = os.path.join(clones, population.repo_dir(full_name))
    if os.path.isdir(d):
        ok = subprocess.run(["git", "-C", d, "cat-file", "-e", sha + "^{commit}"], capture_output=True)
        if ok.returncode == 0:
            return d
        shutil.rmtree(d)
    url = "https://github.com/%s.git" % full_name
    last = None
    for _attempt in range(3):
        if os.path.isdir(d):
            shutil.rmtree(d)
        subprocess.run(["git", "init", "-q", d], check=True, capture_output=True, env=_git_env())
        try:
            p = subprocess.run(GIT_NOAUTH + ["-C", d, "fetch", "-q", "--depth", "1", "--no-tags", url, sha],
                               capture_output=True, text=True, env=_git_env(), timeout=GIT_TIMEOUT)
            last = p.returncode
            if p.returncode == 0:
                return d
        except subprocess.TimeoutExpired:
            last = "timeout"
        time.sleep(10)
    raise Stop("git fetch of a recorded commit failed three times (%s)" % last)


# ================================================================ F2

def is_doc_path(path: str) -> bool:
    parts = path.split("/")
    name = parts[-1]
    ext = os.path.splitext(name)[1].lower()
    if name.lower().startswith("readme") and (ext == "" or ext in PROSE_EXTS):
        return True
    return ext in PROSE_EXTS and any(p.lower() in DOC_DIRS for p in parts[:-1])


def doc_matches(text: str):
    """Line numbers (1-based) of every line at which a DOC_ORDER_RE match starts (after a match, the search
    restarts at the next line, so a match running over later lines does not hide a match starting on them)."""
    lines, pos = [], 0
    while True:
        m = DOC_ORDER_RE.search(text, pos)
        if m is None:
            return lines
        lines.append(text.count("\n", 0, m.start()) + 1)
        nl = text.find("\n", m.start())
        if nl < 0:
            return lines
        pos = nl + 1


def f2(clones, full_name, sha, max_bytes):
    exts = sorted(set(PROSE_EXTS) | {""})
    tree, files, skipped, ntracked = population.read_archive(clones, full_name, sha, exts, max_bytes)
    docs = sorted(p for p in files if is_doc_path(p))
    hits = []
    for p in docs:
        for ln in doc_matches(population.decode(files[p])):
            hits.append("%s:%d" % (p, ln))
    return tree, docs, hits, ntracked


# ================================================================ F3 (child process, network refused)

def f3_worker(clones, full_name, sha, julia):
    socket.socket = population._no_network
    socket.create_connection = population._no_network
    if sys.version_info[:2] != population.PYTHON_VERSION:
        raise SystemExit("population.py needs Python %d.%d" % population.PYTHON_VERSION)
    jv = subprocess.run([julia, "--version"], capture_output=True, text=True).stdout.strip()
    if jv != population.JULIA_VERSION:
        raise SystemExit("Julia is %r, pinned %r" % (jv, population.JULIA_VERSION))
    _sl, _gr, _repos, exts, max_bytes, tpat = population.load_pins()
    fn = full_name
    h, files, skipped, n = population.read_archive(clones, fn, sha, exts, max_bytes)
    paths = sorted(files)
    compiled_stems, nfiles, pyfiles, jl_frames, jl_files, cands, not_public, unparsed = set(), {}, [], [], {}, [], [], []
    for p in paths:
        ext = os.path.splitext(p)[1].lower()
        lang = population.LANG_BY_EXT[ext]
        nfiles[lang] = nfiles.get(lang, 0) + 1
        if ext in population.COMPILED_EXT_SUFFIXES:
            compiled_stems.add(os.path.splitext(p)[0])
    for p in paths:
        lang = population.LANG_BY_EXT[os.path.splitext(p)[1].lower()]
        if lang == "python":
            pyfiles.append(population.PyFile(fn, p, population.decode(files[p])))
        elif lang == "julia":
            jl_frames.append((population.repo_dir(fn), p, files[p]))
            jl_files[p] = files[p]
        else:
            cands.extend(population.compiled_defs(fn, p, population.decode(files[p]), lang, tpat))
    c, np_, unp = population.analyse_python_repo(fn, pyfiles, paths, compiled_stems, tpat)
    cands.extend(c)
    not_public.extend(np_)
    unparsed.extend(unp)
    if jl_frames:
        recs = population.run_julia(julia, jl_frames)
        c, np_, unp = population.analyse_julia_repo(fn, jl_files, recs, tpat)
        cands.extend(c)
        not_public.extend(np_)
        unparsed.extend(unp)
    by_lang, primary = {}, {}
    for e in cands:
        by_lang[e["language"]] = by_lang.get(e["language"], 0) + 1
        if e["primary_exclusion"]:
            primary[e["primary_exclusion"]] = primary.get(e["primary_exclusion"], 0) + 1
    in_scope = sum(1 for e in cands if e["in_scope"])
    out = {"tree_sha256": h, "tracked_files": n, "files_read_by_language": dict(sorted(nfiles.items())),
           "files_skipped": len(skipped), "candidates": len(cands), "in_scope": in_scope,
           "excluded_primary": dict(sorted(primary.items())), "by_language": dict(sorted(by_lang.items())),
           "not_public": len(not_public), "unparsed_files": len(unparsed),
           "class": "in-scope" if in_scope else ("compiled-only" if cands else "none")}
    sys.stdout.write(json.dumps(out, sort_keys=True) + "\n")


def f3(clones, full_name, sha, julia):
    p = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "--f3", clones, full_name, sha, julia],
                       capture_output=True, text=True)
    if p.returncode != 0:
        raise Stop("F3 child failed (exit %d): %s" % (p.returncode, p.stderr[-1500:]))
    return json.loads(p.stdout)


# ================================================================ the run

def inside_repo(path: str) -> bool:
    """True if path (resolved) is inside this git repository's work tree, its main checkout, or any git work
    tree at all."""
    rp = os.path.realpath(path)
    roots = {os.path.realpath(ROOT)}
    common = subprocess.run(["git", "-C", ROOT, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                            capture_output=True, text=True)
    if common.returncode == 0 and common.stdout.strip():
        roots.add(os.path.dirname(os.path.realpath(common.stdout.strip())))
    for r in roots:
        if rp == r or rp.startswith(r + os.sep):
            return True
    d = os.path.dirname(rp)
    while d and not os.path.isdir(d):
        d = os.path.dirname(d)
    t = subprocess.run(["git", "-C", d, "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True)
    return t.returncode == 0 and t.stdout.strip() == "true"


def progress(msg):
    sys.stderr.write("[%s] %s\n" % (source_list._now(), msg))
    sys.stderr.flush()


def run(out_path, clones, julia):
    if sys.version_info[:2] != population.PYTHON_VERSION:
        raise Stop("needs Python %d.%d" % population.PYTHON_VERSION)
    jv = subprocess.run([julia, "--version"], capture_output=True, text=True).stdout.strip()
    if jv != population.JULIA_VERSION:
        raise Stop("Julia is %r, pinned %r" % (jv, population.JULIA_VERSION))
    with open(EXCLUDED_PRIOR, "rb") as f:
        excl_b = f.read()
    committed = json.loads(excl_b)
    rebuilt = excluded_doc()
    if rebuilt["names"] != committed["names"]:
        raise Stop("EXCLUDED_PRIOR.json differs from the set rebuilt from benchmark/ (rerun --write-excluded)")
    excluded = set(committed["names"])
    _sl, _gr, _repos, _exts, max_bytes, _tpat = population.load_pins()
    os.makedirs(clones, exist_ok=True)
    started = source_list._now()
    searcher = Searcher()

    def examine_in(pool):
        def examine(it, rank):
            fn = it["full_name"]
            tag = "%s #%d" % (pool, rank)
            base = {"default_branch": it["default_branch"], "fork": it["fork"], "archived": it["archived"]}
            if fn.lower() in excluded:
                progress(tag + ": F1 excluded (earlier round)")
                return False, ("F1", "in EXCLUDED_PRIOR.json (earlier round)", base)
            if it["fork"]:
                progress(tag + ": F1 fork")
                return False, ("F1", "fork", base)
            sha = remote_head(fn, it["default_branch"])
            if sha is None:
                progress(tag + ": F1 empty")
                return False, ("F1", "empty (no head for the default branch)", base)
            base["commit_sha"] = sha
            fetch_commit(clones, fn, sha)
            tree, docs, hits, ntracked = f2(clones, fn, sha, max_bytes)
            base.update({"tree_sha256": tree, "doc_files_read": len(docs), "tracked_files": ntracked})
            if not hits:
                progress(tag + ": F2 no docs claim (%d prose files)" % len(docs))
                shutil.rmtree(os.path.join(clones, population.repo_dir(fn)))
                return False, ("F2", "no match of DOC_ORDER_RE in %d prose documentation files" % len(docs), base)
            r3 = f3(clones, fn, sha, julia)
            if r3["tree_sha256"] != tree:
                raise Stop("tree sha256 differs between F2 and F3 reads")
            if r3["candidates"] == 0:
                progress(tag + ": F3 no step-map candidate")
                base["f3"] = r3
                base["f2_match_count"] = len(hits)
                shutil.rmtree(os.path.join(clones, population.repo_dir(fn)))
                return False, ("F3", "population.py rules find 0 candidates", base)
            progress(tag + ": included (%d doc matches, %d candidates, %d in scope)"
                     % (len(hits), r3["candidates"], r3["in_scope"]))
            row = {"full_name": fn, "stars": it["stars"], "language": it["language"], "pool": pool,
                   "rank_in_pool": rank, "f2_matches": hits, "f3": r3}
            row.update(base)
            return True, row
        return examine

    pools = []
    for name, langs in source_list.POOLS.items():
        stream = pool_stream([searcher.fetcher(L) for L in langs])
        inc, rej, short = examine_pool(stream, QUOTA[name], examine_in(name))
        pools.append({"pool": name, "languages": langs, "quota": QUOTA[name], "short": short,
                      "examined": len(inc) + len(rej), "included": inc, "rejected": rej})
    counts = {"examined": sum(p["examined"] for p in pools),
              "included": {p["pool"]: len(p["included"]) for p in pools},
              "included_total": sum(len(p["included"]) for p in pools),
              "rejected_by_filter": {f: sum(1 for p in pools for r in p["rejected"] if r["filter"] == f)
                                     for f in ("F1", "F2", "F3")},
              "rejected_by_reason": {},
              "examined_per_pool": {p["pool"]: p["examined"] for p in pools},
              "included_by_language": {}}
    for p in pools:
        for r in p["rejected"]:
            k = "%s: %s" % (r["filter"], r["reason"] if r["filter"] != "F2" else "no match of DOC_ORDER_RE")
            counts["rejected_by_reason"][k] = counts["rejected_by_reason"].get(k, 0) + 1
        for r in p["included"]:
            lang = str(r["language"])
            counts["included_by_language"][lang] = counts["included_by_language"].get(lang, 0) + 1
    doc = {
        "what": "Round 6 sealed fresh sample (benchmark/claims_r6/PREREG_R6_SAMPLE.md): every repository examined "
                "by the rule of benchmark/claims_r6/sample_r6.py, in rank order per pool, with its outcome.",
        "query_time_utc": searcher.first_at,
        "started_at": started,
        "finished_at": source_list._now(),
        "query_version": source_list.QUERY_VERSION,
        "query_template": source_list.QUERY,
        "api": source_list.API,
        "authenticated": False,
        "search_requests": searcher.log,
        "quota": QUOTA,
        "pins": {"sample_r6_py_sha256": file_sha(os.path.abspath(__file__)),
                 "source_list_py_sha256": file_sha(source_list.__file__),
                 "population_py_sha256": file_sha(population.__file__),
                 "population_jl_sha256": file_sha(population.JL_HELPER),
                 "grep_rule_sha256": file_sha(population.GREP_RULE),
                 "excluded_prior_sha256": sha256_bytes(excl_b),
                 "python": "%d.%d" % sys.version_info[:2], "julia": jv,
                 "git": subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip()},
        "patterns": {"DOC_ORDER_RE": DOC_ORDER, "flags": "IGNORECASE|DOTALL", "PROSE_EXTS": list(PROSE_EXTS),
                     "DOC_DIRS": list(DOC_DIRS)},
        "pools": pools,
        "counts": counts,
        "consumption_order": interleave([(p["pool"], [r["full_name"] for r in p["included"]]) for p in pools]),
    }
    data = canonical(doc)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "xb") as f:
        f.write(data)
    return sha256_bytes(data), counts, pools


def verify(path):
    with open(path, "rb") as f:
        data = f.read()
    try:
        doc = json.loads(data)
    except ValueError:
        return False, sha256_bytes(data), "not JSON"
    if canonical(doc) != data:
        return False, sha256_bytes(data), "not canonical (sorted keys, indent 1, ASCII, newline at end)"
    return True, sha256_bytes(data), "canonical"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--out", help="output JSON; must be outside the git repository; never overwritten")
    g.add_argument("--verify", help="recompute the sha256 of a sample file and check its canonical form")
    g.add_argument("--write-excluded", action="store_true", help="write EXCLUDED_PRIOR.json")
    g.add_argument("--f3", nargs=4, metavar=("CLONES", "FULL_NAME", "SHA", "JULIA"), help=argparse.SUPPRESS)
    ap.add_argument("--clones", default=DEFAULT_CLONES)
    ap.add_argument("--julia", default=DEFAULT_JULIA)
    a = ap.parse_args(argv)
    if a.f3:
        f3_worker(*a.f3)
        return 0
    if a.write_excluded:
        doc = excluded_doc()
        with open(EXCLUDED_PRIOR, "wb") as f:
            f.write(canonical(doc))
        print("EXCLUDED_PRIOR.json: %d names from %d files" % (len(doc["names"]), doc["files_scanned"]))
        return 0
    if a.verify:
        ok, h, what = verify(a.verify)
        print(h)
        print(what)
        if os.path.exists(SAMPLE_SHA):
            with open(SAMPLE_SHA) as f:
                pinned = f.read().split()[0]
            same = pinned == h
            print("SAMPLE_R6.sha256: %s" % ("matches" if same else "DIFFERS (pinned %s)" % pinned))
            ok = ok and same
        return 0 if ok else 1
    for label, path in (("--out", a.out), ("--clones", a.clones)):
        if inside_repo(path):
            print("refused: %s %s is inside a git repository; the sample is held outside it" % (label, path),
                  file=sys.stderr)
            return 2
    if os.path.exists(a.out):
        print("refused: %s exists; the sample is written once" % a.out, file=sys.stderr)
        return 2
    t0 = time.monotonic()
    try:
        h, counts, pools = run(a.out, a.clones, a.julia)
    except (Stop, source_list.Stop) as e:
        print("STOPPED, nothing written: %s" % e, file=sys.stderr)
        return 1
    print(h)
    print("included per pool: " + ", ".join("%s %d%s" % (p["pool"], len(p["included"]), " (short)" if p["short"]
                                                         else "") for p in pools))
    print("examined: %d (%s)" % (counts["examined"], ", ".join("%s %d" % kv for kv in
                                                               counts["examined_per_pool"].items())))
    print("rejected per filter: " + ", ".join("%s %d" % kv for kv in counts["rejected_by_filter"].items()))
    print("rejected per reason: " + "; ".join("%s %d" % kv for kv in sorted(counts["rejected_by_reason"].items())))
    print("included by primary language: " + ", ".join("%s %d" % kv for kv in
                                                       sorted(counts["included_by_language"].items())))
    print("runtime: %.0f s" % (time.monotonic() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main())
