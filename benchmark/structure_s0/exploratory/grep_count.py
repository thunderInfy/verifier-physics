"""EXPLORATORY: phrase count of structure-preservation wording in the repositories we already harvested.

Status: EXPLORATORY. No preregistration exists for a structure-preservation claim class. This script only
sizes such a class: it counts phrases. It evaluates no claim, reads no table for correctness and records
no verdict. Its output must not be used later to pick claims in a way that looks at verdicts.

Repositories: the 26 of benchmark/claims_r5/REPOS.md (round 5), each at the upstream record id listed
there. Every repository of IMEX stage 2 (benchmark/imex_s2/frozen_keys.json, including the 15 keys that are
out of stage 2, 14 of them compiled-language) is one of those 26, so the union is the 26. Each clone lives in
CLONES/<owner>__<repo> (blob-less clone, detached at the recorded id; benchmark/structure_s0/exploratory
gives the clone recipe in GREP_COUNT.md). A clone whose HEAD is not the recorded id is skipped and listed.

Files: `git ls-files` of the clone (so .git and untracked build output never count), then
- source extensions only (SOURCE_EXT);
- a path with a segment in VENDOR_SEGMENTS (vendored code, build output, test-data folders) is dropped;
- files over MAX_BYTES are dropped (data blobs);
- a path with a segment in DOC_SEGMENTS is section "docs" (also counts DOC_EXT files there), else "code".
  Tables of the main report are section "code" only; docs are a separate table.
- code hits are flagged is_test / is_example (TEST_SEGMENTS / EXAMPLE_SEGMENTS) but still counted; the
  top-20 list of attached hits leaves both out.

Patterns (case-insensitive, one line at a time, each counted on its own; a line can hit several, e.g.
"entropy conservative" hits entropy_conservative, entropy and conservative). The boundary is "no letter or
digit" on the left, so `flux_entropy_conservative` and `SSPRK33` match; `_ \\s -` and nothing (CamelCase)
separate the words of multi-word patterns.

Code family of the enclosing file, from the lower-cased path, first rule that matches (FAMILY_RULES):
partitioned_rk_nystrom_symplectic, additive_imex_ark, single_rk_table, flux_fv_dg_spatial, other.

Context of a hit: comment, docstring (Python / Julia triple-quoted blocks) or code (identifiers and
ordinary strings), from a small per-language lexer (comment markers per language; not a full parser).

Attached: the hit names a method or flux if (a) it is on a definition line (function / struct / class /
subroutine / const / short-form Julia method; a trailing comment on such a line counts too), or (b) it is
in a comment or docstring block that touches a definition: the block ends on the line before the
definition (one blank line allowed outside Julia), or (not Julia) the block starts right after a
definition header, the lines in between being at most 6 non-blank code lines of the header (Python header
ending in ':', C in '{' or ')'). Otherwise the hit is prose. `attached_to` is the defined name. Python
triple-quoted strings opened mid-line are also counted as docstring blocks (approximation).

Usage: uv run python benchmark/structure_s0/exploratory/grep_count.py [--clones DIR]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REPOS_MD = ROOT / "benchmark" / "claims_r5" / "REPOS.md"
IMEX_KEYS = ROOT / "benchmark" / "imex_s2" / "frozen_keys.json"
DEFAULT_CLONES = Path("/home/quetictech/office-persist/structure_grep_clones")
OUT_JSON = HERE / "GREP_COUNT.json"
OUT_MD = HERE / "GREP_COUNT.md"

MAX_BYTES = 2_000_000
LEFT = r"(?<![a-z0-9])"
SEP = r"[\s_-]*"

# (id, group, regex). Order = specificity, used to rank the attached hits.
PATTERNS = [
    ("symplectic", "symplectic", LEFT + r"symplectic"),
    ("quadratic_invariant", "quadratic invariant", LEFT + r"quadratic" + SEP + r"invariant"),
    ("entropy_conservative", "entropy", LEFT + r"entropy" + SEP + r"conserv"),
    ("entropy_stable", "entropy", LEFT + r"entropy" + SEP + r"stab"),
    ("energy_preserving", "energy", LEFT + r"energy" + SEP + r"preserv"),
    ("energy_conserving", "energy", LEFT + r"energy" + SEP + r"conserv"),
    ("positivity_preserving", "positivity", LEFT + r"positivity" + SEP + r"preserv"),
    ("strong_stability", "ssp", LEFT + r"strong" + SEP + r"stability"),
    ("mass_conserving", "conservation", LEFT + r"mass" + SEP + r"conserv"),
    ("ssp", "ssp", LEFT + r"ssp"),
    ("conserves", "conservation", LEFT + r"conserves(?![a-z0-9])"),
    ("conservative", "conservation", LEFT + r"conservative(?![a-z0-9])"),
    ("conservation", "conservation", LEFT + r"conservation(?![a-z0-9])"),
    ("positivity", "positivity", LEFT + r"positivity(?![a-z0-9])"),
    ("entropy", "entropy", LEFT + r"entropy(?![a-z0-9])"),
]
PATTERN_IDS = [p[0] for p in PATTERNS]
COMPILED = [(pid, re.compile(rx, re.IGNORECASE)) for pid, _, rx in PATTERNS]
# cheap line filter: every pattern contains one of these stems
PREFILTER = re.compile(r"symplectic|quadratic|entropy|energy|positivity|strong|conserv|ssp", re.IGNORECASE)

LANG_BY_EXT = {
    ".py": "python", ".pyx": "python", ".pxd": "python",
    ".jl": "julia",
    ".c": "c", ".cc": "c", ".cpp": "c", ".cxx": "c", ".C": "c", ".h": "c", ".hh": "c", ".hpp": "c",
    ".hxx": "c", ".H": "c", ".cu": "c", ".cuh": "c",
    ".f90": "fortran", ".F90": "fortran", ".f95": "fortran", ".f03": "fortran", ".f08": "fortran",
    ".fpp": "fortran",
    ".f": "fortran_fixed", ".F": "fortran_fixed", ".for": "fortran_fixed", ".f77": "fortran_fixed",
}
SOURCE_EXT = set(LANG_BY_EXT)
DOC_EXT = {".md": "text", ".rst": "text", ".tex": "text", ".txt": "text"}
DOC_SEGMENTS = {"doc", "docs", "documentation"}
VENDOR_SEGMENTS = {
    "vendor", "vendored", "third_party", "thirdparty", "3rdparty", "external", "externals", "extern",
    "deps", "contrib", "node_modules", "site-packages", "build", "_build", "dist",
    "data", "testdata", "test_data", "gold",
}
TEST_SEGMENTS = {"test", "tests", "testing", "unit_tests", "unittests"}
EXAMPLE_SEGMENTS = {"example", "examples", "tutorial", "tutorials", "demo", "demos"}

FAMILY_RULES = [
    ("partitioned_rk_nystrom_symplectic",
     r"symplectic|partitioned|nystr|verlet|leapfrog|(?<![a-z])sprk|(?<![a-z])prk(?![a-z])"),
    ("additive_imex_ark",
     r"imex|additive|(?<![a-z])ark(?![a-z]{3})|(?<![a-z])ars(?![a-z])|multirate|splitting"),
    ("single_rk_table",
     r"runge|kutta|tableau|butcher|(?<![a-z])(ssp|ls|low_storage|erk|dirk|sdirk)?rk(?![a-z]{2})"
     r"|ssprk|lsrk|time_?integrat|timeint|time_?step|ode_?solver|(?<![a-z])ode(?![a-z])"),
    ("flux_fv_dg_spatial",
     r"flux|riemann|(?<![a-z])fv|finite_?volume|(?<![a-z])dg(?!e)|galerkin|discretis|discretiz"
     r"|spatial|limiter|reconstruct|weno|muscl|equations|upwind|advect"),
]
FAMILY_RX = [(fam, re.compile(rx)) for fam, rx in FAMILY_RULES]
FAMILIES = [f for f, _ in FAMILY_RULES] + ["other"]

DEF_RX = {
    "python": re.compile(r"^\s*(?:async\s+)?(?:def|class)\s+([A-Za-z_]\w*)"),
    "julia": re.compile(
        r"^\s*(?:@\w+\s+)*(?:function|(?:mutable\s+)?struct|abstract\s+type|macro|const)\s+"
        r"(?:\(\w+::)?([A-Za-z_][\w.!]*)"
        r"|^\s*(?:@\w+\s+)*([A-Za-z_][\w.!]*)(?:\{[^}]*\})?\([^=]*\)\s*(?:where\b.*)?=(?!=)"),
    "c": re.compile(
        r"^\s*(?:class|struct|namespace)\s+([A-Za-z_]\w*)"
        r"|^(?!\s*(?:if|for|while|switch|return|else|case|do|sizeof|delete|new)\b)"
        r"\s*(?:template\s*<[^>]*>\s*)?(?:[\w:<>,*&]+\s+)+[*&]*([A-Za-z_][\w:~]*)\s*\([^;]*$"),
    "fortran": re.compile(
        r"^\s*(?:(?:pure|elemental|recursive|impure|module)\s+)*"
        r"(?:(?:real|integer|logical|complex|double\s+precision|type\([^)]*\))[^!]*?\s+)?"
        r"(?:subroutine|function|module|program|type(?!\s*\())\s*(?:,[^:]*::)?\s*(?:::)?\s*([A-Za-z_]\w*)",
        re.IGNORECASE),
}
DEF_RX["fortran_fixed"] = DEF_RX["fortran"]


def parse_repos() -> list[tuple[str, str]]:
    rows = []
    for line in REPOS_MD.read_text().splitlines():
        m = re.match(r"\|\s*\d+\s*\|\s*([^|]+?)\s*\|\s*([0-9a-f]{40})\s*\|", line)
        if m:
            rows.append((m.group(1), m.group(2)))
    return rows


def imex_membership() -> dict[str, dict]:
    keys = json.loads(IMEX_KEYS.read_text())["keys"]
    out: dict[str, dict] = {}
    for k in keys:
        e = out.setdefault(k["repo"], {"keys": 0, "in_stage2": 0, "out": 0, "compiled_out": 0})
        e["keys"] += 1
        if k["in_stage2"]:
            e["in_stage2"] += 1
        else:
            e["out"] += 1
            if k["language"] == "compiled":
                e["compiled_out"] += 1
    return out


def family_of(path: str) -> str:
    low = path.lower()
    for fam, rx in FAMILY_RX:
        if rx.search(low):
            return fam
    return "other"


def line_contexts(lines: list[str], lang: str) -> list[tuple[str, int]]:
    """Per line: (state, col). state 'comment'/'docstring' means the whole line is inside such a block;
    state 'code' with col >= 0 means a comment starts at col; col == -1 means no comment on the line."""
    out: list[tuple[str, int]] = []
    if lang == "text":
        return [("prose", -1)] * len(lines)
    in_block: str | None = None  # 'comment' or 'docstring'
    block_end = ""
    for raw in lines:
        if in_block:
            out.append((in_block, -1))
            if block_end in raw:
                in_block = None
            continue
        line = raw
        stripped = line.lstrip()
        if lang == "fortran_fixed" and line[:1] in ("c", "C", "*", "!"):
            out.append(("comment", -1))
            continue
        if lang in ("python", "julia"):
            q = None
            for tq in ('"""', "'''") if lang == "python" else ('"""',):
                if stripped.startswith(tq) or re.match(r"^[rRbBuU]{0,2}" + tq, stripped) or \
                        (lang == "julia" and re.match(r"^(@doc\s+)?(raw)?" + tq, stripped)):
                    q = tq
                    break
            if q is not None:
                rest = stripped[stripped.index(q) + 3:]
                out.append(("docstring", -1))
                if q not in rest:
                    in_block, block_end = "docstring", q
                continue
            if lang == "julia" and stripped.startswith("#="):
                out.append(("comment", -1))
                if "=#" not in stripped[2:]:
                    in_block, block_end = "comment", "=#"
                continue
        if lang == "c" and stripped.startswith("/*"):
            out.append(("comment", -1))
            if "*/" not in stripped[2:]:
                in_block, block_end = "comment", "*/"
            continue
        marker = {"python": "#", "julia": "#", "c": "//", "fortran": "!", "fortran_fixed": "!"}[lang]
        col = _comment_col(line, marker, lang)
        if lang == "c" and col < 0:
            bc = _comment_col(line, "/*", lang)
            if bc >= 0:
                col = bc
                if "*/" not in line[bc + 2:]:
                    in_block, block_end = "comment", "*/"
        if lang == "python" and col < 0:
            # a docstring opened mid-line (e.g. `x = """`) continues a string block: treat as code string
            for tq in ('"""', "'''"):
                if line.count(tq) % 2 == 1:
                    in_block, block_end = "docstring", tq
                    break
        if lang == "julia" and col < 0 and line.count('"""') % 2 == 1:
            in_block, block_end = "docstring", '"""'
        out.append(("comment", -1) if col == len(line) - len(stripped) and col >= 0 else ("code", col))
    return out


def _comment_col(line: str, marker: str, lang: str) -> int:
    """Column of the first comment marker outside a simple '...' or "..." string; -1 if none."""
    quote = None
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if quote:
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                quote = None
        elif ch == '"' or (ch == "'" and (lang != "julia" or _julia_char(line, i))):
            quote = ch
        elif line.startswith(marker, i):
            return i
        i += 1
    return -1


def _julia_char(line: str, i: int) -> bool:
    # In Julia `'` is also the adjoint operator (A'); it opens a char literal only as 'x' or '\x...'.
    return (i + 2 < len(line) and line[i + 2] == "'") or (i + 1 < len(line) and line[i + 1] == "\\")


def definitions(lines: list[str], lang: str, ctx: list[tuple[str, int]]) -> dict[int, str]:
    rx = DEF_RX.get(lang)
    defs: dict[int, str] = {}
    if rx is None:
        return defs
    for i, line in enumerate(lines):
        if ctx[i][0] != "code":
            continue
        code = line if ctx[i][1] < 0 else line[:ctx[i][1]]
        m = rx.match(code)
        if m:
            name = next((g for g in m.groups() if g), None)
            if name and name.lower() not in {"if", "for", "while", "end", "return", "else"}:
                defs[i] = name
    return defs


def attach(i: int, kind: str, lang: str, lines: list[str], ctx, defs: dict[int, str]) -> str | None:
    if kind == "code" or kind == "trailing":
        return defs.get(i)
    # the contiguous block of the same kind around line i
    lo = i
    while lo - 1 >= 0 and ctx[lo - 1][0] == kind:
        lo -= 1
    hi = i
    while hi + 1 < len(ctx) and ctx[hi + 1][0] == kind:
        hi += 1
    # block just before a definition (Julia docstrings, comments); one blank line allowed, not for Julia
    if hi + 1 in defs:
        return defs[hi + 1]
    if lang != "julia" and hi + 2 in defs and hi + 1 < len(lines) and not lines[hi + 1].strip():
        return defs[hi + 2]
    if lang == "julia":
        return None
    # block just after a definition header: the lines between are the header's continuation (code lines,
    # none blank), and the header ends there (Python ':', C '{' or ')', Fortran anything)
    for j in range(lo - 1, max(lo - 7, -1), -1):
        if j in defs:
            last = lines[lo - 1].rstrip()
            if lang == "python" and not last.endswith(":"):
                return None
            if lang == "c" and not (last.endswith("{") or last.endswith(")")):
                return None
            return defs[j]
        if ctx[j][0] != "code" or not lines[j].strip():
            return None
    return None


def scan_file(text: str, lang: str):
    lines = text.splitlines()
    ctx = line_contexts(lines, lang)
    defs = definitions(lines, lang, ctx)
    for i, line in enumerate(lines):
        if not PREFILTER.search(line):
            continue
        state, col = ctx[i]
        for pid, rx in COMPILED:
            for m in rx.finditer(line):
                if state in ("comment", "docstring", "prose"):
                    kind = state
                elif col >= 0 and m.start() >= col:
                    kind = "trailing"
                else:
                    kind = "code"
                name = attach(i, kind, lang, lines, ctx, defs) if lang != "text" else None
                yield {
                    "line": i + 1,
                    "pattern": pid,
                    "context": "comment" if kind == "trailing" else kind,
                    "attached": name is not None,
                    "attached_to": name,
                }


def classify_path(path: str) -> tuple[str | None, str | None]:
    """(section, lang) or (None, None) if excluded."""
    parts = path.split("/")
    segs = {p.lower() for p in parts[:-1]}
    if segs & VENDOR_SEGMENTS:
        return None, None
    ext = Path(path).suffix
    is_doc = bool(segs & DOC_SEGMENTS)
    if ext in LANG_BY_EXT:
        return ("docs" if is_doc else "code"), LANG_BY_EXT[ext]
    if is_doc and ext.lower() in DOC_EXT:
        return "docs", "text"
    return None, None


def scan_repo(clone: Path):
    files = subprocess.run(["git", "-C", str(clone), "ls-files", "-z"], capture_output=True, check=True,
                           text=True).stdout.split("\0")
    stats = Counter()
    hits = []
    for rel in files:
        if not rel:
            continue
        section, lang = classify_path(rel)
        if section is None:
            stats["files_excluded"] += 1
            continue
        p = clone / rel
        if not p.is_file() or p.is_symlink():
            stats["files_missing_or_link"] += 1
            continue
        if p.stat().st_size > MAX_BYTES:
            stats["files_too_big"] += 1
            continue
        stats[f"files_{section}"] += 1
        text = p.read_text(errors="replace")
        fam = family_of(rel)
        segs = {s.lower() for s in rel.split("/")[:-1]}
        is_test = bool(segs & TEST_SEGMENTS)
        is_example = bool(segs & EXAMPLE_SEGMENTS)
        for h in scan_file(text, lang):
            hits.append({"path": rel, "section": section, "family": fam, "is_test": is_test,
                         "is_example": is_example, **h})
    return dict(stats), hits


HIT_COLUMNS = ("repo", "path", "line", "pattern", "section", "family", "is_test", "is_example", "context",
               "attached", "attached_to")


def head_of(clone: Path) -> str | None:
    r = subprocess.run(["git", "-C", str(clone), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def top_attached(hits: list[dict], n: int = 20, per_repo: int = 3) -> list[dict]:
    rank = {p: i for i, p in enumerate(PATTERN_IDS)}
    cand = [h for h in hits if h["section"] == "code" and h["attached"] and not h["is_test"]
            and not h["is_example"]]
    cand.sort(key=lambda h: (rank[h["pattern"]], h["repo"].lower(), h["path"], h["line"]))
    seen, per, out = set(), Counter(), []
    for h in cand:
        k = (h["repo"], h["path"], h["attached_to"])
        if k in seen or per[h["repo"]] >= per_repo:
            continue
        seen.add(k)
        per[h["repo"]] += 1
        out.append(h)
        if len(out) == n:
            break
    return out


def build(clones: Path) -> dict:
    t0 = time.time()
    imex = imex_membership()
    repos_out = {}
    hits: list[dict] = []
    for repo, commit in parse_repos():
        clone = clones / repo.replace("/", "__")
        entry = {"record_commit": commit, "sets": ["round5"] + (["imex_s2"] if repo in imex else []),
                 "imex_s2_keys": imex.get(repo)}
        head = head_of(clone) if (clone / ".git").exists() else None
        entry["clone_head"] = head
        if head != commit:
            entry["status"] = "SKIPPED"
            entry["skip_reason"] = "no clone" if head is None else "clone HEAD is not the recorded id"
            repos_out[repo] = entry
            continue
        stats, rh = scan_repo(clone)
        for h in rh:
            h["repo"] = repo
        entry.update(status="SCANNED", **stats)
        entry["hits_code"] = sum(1 for h in rh if h["section"] == "code")
        entry["hits_docs"] = sum(1 for h in rh if h["section"] == "docs")
        repos_out[repo] = entry
        hits.extend(rh)
    hits.sort(key=lambda h: (h["repo"].lower(), h["path"], h["line"], PATTERN_IDS.index(h["pattern"])))
    hits = [{k: h[k] for k in HIT_COLUMNS} for h in hits]

    code = [h for h in hits if h["section"] == "code"]
    docs = [h for h in hits if h["section"] == "docs"]
    repo_x_pattern = {r: {p: 0 for p in PATTERN_IDS} for r in repos_out}
    docs_repo_x_pattern = {r: {p: 0 for p in PATTERN_IDS} for r in repos_out}
    pattern_x_family = {p: {f: 0 for f in FAMILIES} for p in PATTERN_IDS}
    pattern_attached = {p: 0 for p in PATTERN_IDS}
    pattern_context = {p: {c: 0 for c in ("code", "comment", "docstring")} for p in PATTERN_IDS}
    for h in code:
        repo_x_pattern[h["repo"]][h["pattern"]] += 1
        pattern_x_family[h["pattern"]][h["family"]] += 1
        pattern_attached[h["pattern"]] += h["attached"]
        pattern_context[h["pattern"]][h["context"]] += 1
    for h in docs:
        docs_repo_x_pattern[h["repo"]][h["pattern"]] += 1
    totals = {
        "hits": len(hits), "hits_code": len(code), "hits_docs": len(docs),
        "hits_code_attached": sum(h["attached"] for h in code),
        "hits_code_tests": sum(h["is_test"] for h in code),
        "hits_code_examples": sum(h["is_example"] for h in code),
        "by_pattern_code": {p: sum(repo_x_pattern[r][p] for r in repo_x_pattern) for p in PATTERN_IDS},
        "by_pattern_docs": {p: sum(docs_repo_x_pattern[r][p] for r in docs_repo_x_pattern) for p in PATTERN_IDS},
        "repos": len(repos_out),
        "repos_scanned": sum(1 for e in repos_out.values() if e["status"] == "SCANNED"),
        "repos_skipped": sorted(r for r, e in repos_out.items() if e["status"] != "SCANNED"),
    }
    return {
        "status": "EXPLORATORY",
        "what": ("EXPLORATORY phrase count of structure-preservation wording (symplectic, quadratic invariants, "
                 "conservation, entropy-conservative/-stable, energy preserving, positivity, SSP) in the repositories "
                 "already harvested for round 5 and IMEX stage 2. Counts phrases only; no claim is evaluated and no "
                 "verdict is read. Rules in the docstring of grep_count.py."),
        "rules": {
            "patterns": {pid: rx for pid, _, rx in PATTERNS},
            "pattern_groups": {pid: g for pid, g, _ in PATTERNS},
            "case_insensitive": True,
            "source_ext": sorted(SOURCE_EXT),
            "doc_ext_in_doc_dirs": sorted(DOC_EXT),
            "doc_segments": sorted(DOC_SEGMENTS),
            "excluded_segments": sorted(VENDOR_SEGMENTS),
            "test_segments": sorted(TEST_SEGMENTS),
            "max_bytes": MAX_BYTES,
            "family_rules": dict(FAMILY_RULES),
            "top_attached": "section code, attached, not in test or example folders; sorted by pattern order then repo, path, line; one per "
                            "(repo, path, name); at most 3 per repo; first 20",
        },
        "repos": repos_out,
        "totals": totals,
        "repo_x_pattern_code": repo_x_pattern,
        "repo_x_pattern_docs": docs_repo_x_pattern,
        "pattern_x_family_code": pattern_x_family,
        "pattern_attached_code": pattern_attached,
        "pattern_context_code": pattern_context,
        "top_attached": top_attached(hits),
        "runtime_seconds": round(time.time() - t0, 1),
        "hits_columns": list(HIT_COLUMNS),
        "hits_rows": [[h[c] for c in HIT_COLUMNS] for h in hits],
    }


def short(p: str) -> str:
    return {"quadratic_invariant": "quad_inv", "entropy_conservative": "ent_cons", "entropy_stable": "ent_stab",
            "energy_preserving": "en_pres", "energy_conserving": "en_cons", "positivity_preserving": "pos_pres",
            "strong_stability": "strong_stab", "mass_conserving": "mass_cons", "conservative": "conservative",
            "conservation": "conservation", "positivity": "positivity", "symplectic": "symplectic",
            "conserves": "conserves", "ssp": "ssp", "entropy": "entropy"}[p]


def render_md(d: dict) -> str:
    t = d["totals"]
    L = ["# EXPLORATORY: structure-preservation phrase count (grep)", "",
         "Status: **EXPLORATORY**. Generated by `benchmark/structure_s0/exploratory/grep_count.py` (do not edit by "
         "hand); all hits are in `GREP_COUNT.json`. A phrase count to size a possible structure-preservation claim "
         "class. No preregistration exists. No claim was evaluated, no table was read for correctness, and this "
         "count must not be used to choose claims in a way that looks at verdicts.", "",
         "Rules (full text in the script docstring): tracked files only (`git ls-files`), source extensions, "
         "vendored / build / test-data folders and files over 2 MB dropped; `doc/`, `docs/` counted separately. "
         "Patterns are case-insensitive with a no-letter-or-digit left boundary, counted separately, so one line can "
         "hit several (\"entropy conservative\" counts for ent_cons, entropy and conservative). `ssp` is a prefix "
         "and so also counts identifiers like SSPRK33. Code family is a path heuristic; `attached` means the hit is "
         "on a definition line or in a comment / docstring block touching one.", "",
         f"Totals: {t['hits']} hits, {t['hits_code']} in code ({t['hits_code_attached']} attached to a named "
         f"definition, {t['hits_code_tests']} in test folders, {t['hits_code_examples']} in example folders), {t['hits_docs']} in docs. "
         f"{t['repos_scanned']} of {t['repos']} repositories scanned. Runtime {d['runtime_seconds']} s.", ""]
    pats = PATTERN_IDS
    L += ["## Repository x pattern (code)", "",
          "| repository | " + " | ".join(short(p) for p in pats) + " | total |",
          "|---|" + "---:|" * (len(pats) + 1)]
    for r, row in d["repo_x_pattern_code"].items():
        L.append(f"| {r} | " + " | ".join(str(row[p]) for p in pats) + f" | {sum(row.values())} |")
    tot = t["by_pattern_code"]
    L.append("| **total** | " + " | ".join(str(tot[p]) for p in pats) + f" | {sum(tot.values())} |")
    L += ["", "## Pattern x code family (code)", "",
          "| pattern | " + " | ".join(FAMILIES) + " | total | attached | in comment | in docstring | in code |",
          "|---|" + "---:|" * (len(FAMILIES) + 5)]
    for p in pats:
        row = d["pattern_x_family_code"][p]
        c = d["pattern_context_code"][p]
        L.append(f"| {p} | " + " | ".join(str(row[f]) for f in FAMILIES) +
                 f" | {sum(row.values())} | {d['pattern_attached_code'][p]} | {c['comment']} | {c['docstring']} "
                 f"| {c['code']} |")
    fam_tot = {f: sum(d["pattern_x_family_code"][p][f] for p in pats) for f in FAMILIES}
    L.append("| **total** | " + " | ".join(str(fam_tot[f]) for f in FAMILIES) +
             f" | {sum(fam_tot.values())} | {t['hits_code_attached']} | | | |")
    L += ["", "## Top 20 hits attached to a named method or flux (code)", "",
          "Library code only (no test or example folders). Ranking: pattern order (most specific first), then repository, path, line; one per (repo, path, name), "
          "at most 3 per repository.", "",
          "| # | repository | path:line | pattern | context | family | name |", "|---:|---|---|---|---|---|---|"]
    for i, h in enumerate(d["top_attached"], 1):
        L.append(f"| {i} | {h['repo']} | `{h['path']}:{h['line']}` | {h['pattern']} | {h['context']} | "
                 f"{h['family']} | `{h['attached_to']}` |")
    L += ["", "## Docs (separate): repository x pattern", "",
          "| repository | " + " | ".join(short(p) for p in pats) + " | total |",
          "|---|" + "---:|" * (len(pats) + 1)]
    for r, row in d["repo_x_pattern_docs"].items():
        if sum(row.values()):
            L.append(f"| {r} | " + " | ".join(str(row[p]) for p in pats) + f" | {sum(row.values())} |")
    dt = t["by_pattern_docs"]
    L.append("| **total** | " + " | ".join(str(dt[p]) for p in pats) + f" | {sum(dt.values())} |")
    L += ["", "## Repositories", "",
          "Each clone: `git clone --filter=blob:none --no-checkout`, then detached checkout of the upstream record "
          "id (round-5 REPOS.md), under `office-persist/structure_grep_clones/<owner>__<repo>`. 'sets' says which "
          "harvest the repository comes from (every IMEX stage 2 repository is also a round-5 one).", "",
          "| repository | upstream record id | sets | status | code files | docs files | hits code | hits docs |",
          "|---|---|---|---|---:|---:|---:|---:|"]
    for r, e in d["repos"].items():
        st = e["status"] if e["status"] == "SCANNED" else f"SKIPPED ({e['skip_reason']})"
        L.append(f"| {r} | `{e['record_commit']}` | {', '.join(e['sets'])} | {st} | {e.get('files_code', 0)} | "
                 f"{e.get('files_docs', 0)} | {e.get('hits_code', 0)} | {e.get('hits_docs', 0)} |")
    if t["repos_skipped"]:
        L += ["", "Skipped: " + ", ".join(t["repos_skipped"]) + "."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--clones", type=Path, default=DEFAULT_CLONES)
    a = ap.parse_args(argv)
    d = build(a.clones)
    rows = d.pop("hits_rows")
    body = json.dumps(d, indent=1)[:-2]
    body += ',\n "hits_rows": [\n' + ",\n".join("  " + json.dumps(r) for r in rows) + "\n ]\n}\n"
    json.loads(body)
    OUT_JSON.write_text(body)
    d["hits_rows"] = rows
    OUT_MD.write_text(render_md(d))
    t = d["totals"]
    print(f"{t['hits']} hits ({t['hits_code']} code, {t['hits_docs']} docs); scanned {t['repos_scanned']}/"
          f"{t['repos']}; skipped {t['repos_skipped']}; {d['runtime_seconds']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
