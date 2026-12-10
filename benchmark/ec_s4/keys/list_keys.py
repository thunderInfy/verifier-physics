"""Stage 4 (entropy-conservative two-point fluxes), M7 step 1: list the keys. Listing only; no body read; no verdict.

Implements step 1 of section M7 of benchmark/prereg/20261210T024834Z-ec-s4-prereg-m-n.md (M1-M3 decide what a key
is). It emits, for each candidate definition, the file, line, name, the method signature and the attached
docstring / header comment verbatim, and nothing from inside any function body. It does not run harvested code
and does not look up helpers used inside the fluxes. It grades nothing and predicts nothing.

No-bodies rule. Each source file is read into memory so that docstrings and signatures can be located, but the
only source text written out is (a) docstrings / header comments and (b) signatures. A Julia signature is the
`function name(args...)` text up to the closing parenthesis of the argument list plus a trailing `where ...` /
`::T` (continued over lines only while a bracket is open or the line ends in `,`, `where` or `::`); for the
one-line form `name(args) = ...` it is the left-hand side up to, not including, the top-level `=`; for an
argument-less stub `function name end` it is that line. A Fortran signature is the routine header line with its
`&` continuation lines; Python: the `def` header up to its `:`; C/C++: the declarator up to its closing `)`.
`tests/test_ec_s4_keys.py` checks that no signature runs past that point.

Repositories: the 26 of benchmark/claims_r5/REPOS.md (round 5), each at the upstream record id listed there
(REPOS below), as clones under CLONES/<owner>__<repo> (office-persist/structure_grep_clones; the clone recipe
is in benchmark/structure_s0/exploratory/GREP_COUNT.md). A clone whose HEAD is not the recorded id is skipped
and listed, as in benchmark/structure_s0/exploratory/grep_count.py. Starting set of candidate locations: the
exploratory phrase count GREP_COUNT.json; it is not the definition of a key, and this script rescans every
file with the M2 phrases below.

Files: `git ls-files`, minus paths with a segment in VENDOR_SEGMENTS and files over MAX_BYTES (as in
grep_count.py). Source files (SOURCE_LANG) under a segment in TEST/EXAMPLE/DOC segments, documentation files
(.md .rst .txt .tex) anywhere, are prose-only: their hits are counted, never keys (M1).

Phrases (M2), case-insensitive, words separated by spaces or a hyphen (a docstring is searched with its lines
joined, so a phrase broken over two lines counts; prose is searched line by line):
- EC: "entropy conservative", "entropy conserving", "entropy-conservative" (also "entropy-conserving").
- ES: "entropy stable" / "entropy-stable".
- energy: "energy conservative" / "energy preserving" / "energy conserving", not preceded by "kinetic". It maps
  to EC only for shallow water (M2, M3); for any other system it is energy-unmapped.
- recorded on a key, never key-making (M2): KEP "kinetic energy preserving", PEP "pressure equilibrium
  preserving", "positivity preserving".
- unmapped, counted only: "entropy conservation", "entropy stability", "entropy consistent", "energy
  conservation", "energy stable" / "energy stability".

Attachment. Julia: a triple-quoted block (also `@doc raw` + three quotes) that starts a line documents the definition on
the next line; a block of `#` comment lines ending on the line directly above an undocumented method definition
(M1 counts attached comments) documents that method. Fortran: a block of `!` comment lines directly above a SUBROUTINE / FUNCTION header (any leading
attribute words such as PURE or a PPURE macro allowed). Python: the docstring that is the first statement of a
def / class, or a `#` block directly above it. C/C++: a comment block ending on the line before a definition
(one blank line allowed).

Citation text (M1: citations are prose). Inside an attached docstring, citation text is (a) a list item (`- `,
`* `, `+ `, `1. `) together with its more-indented continuation lines, when the item contains a year 19xx/20xx,
"doi", "arxiv" or "http"; (b) a line that starts with "Reference" / "References" / "Ref." and the lines after
it up to the next blank line; (c) a Markdown "References" section up to the next heading. Phrases in citation
text are recorded on the key as `citation_phrases` but never make a key or decide its phrase class.

What a key is (M1). A key is one (two-point flux method, equation system) pair. A definition is a two-point
flux method if its signature takes two states: Julia, the first two positional parameters are named u_ll and
u_rr (or u_l/u_r, u_left/u_right); for an argument-less stub, the docstring's own signature line does. Fortran /
Python / C: the argument list contains such a pair (U_LL/U_RR, U_L/U_R, or URef with U, case-insensitive). A key
exists if the statement text (docstring minus citation text) of the method's own docstring, or of a docstring
that names the method, has an EC, ES or energy phrase. Under multiple dispatch each method is its own key.
"Names the method": a Julia docstring's leading indented signature lines (`    name(args...)`) name every method
in the repository's library code with that function name whose equations-type annotation is the same text as
the one in the docstring line (an untyped `equations` there names every method of that name). A bare name in
prose (e.g. "[`flux_ranocha`](@ref)") names a generic function, not a method, and makes no key. A docstring
attached to a struct does not name the struct's call methods (listed with the non-key definitions).

Phrase class of a key: EC if its statement text has an EC phrase; else energy->EC if it has an energy phrase and
the system is shallow water; else ES-only if it has an ES phrase; else energy-unmapped.

System (M3). From the signature's type annotation (the parameter whose type name contains "Equation"); if the
signature is untyped, from the docstring statement text (SYSTEM_TEXT); else `undetermined`. Mapped names:
euler1d/2d/3d, swe1d/2d, burgers, advection, mhd, other:<name>, undetermined; `swe` when the text says shallow
water without a dimension.

Status (M2, M3). In stage 4 iff phrase class EC or energy->EC and system in IN_SYSTEMS and no out reason. Out
reasons, all recorded, the first in this order is `out_reason`:
  system undetermined; MHD / nonconservative system; nonconservative pair or bathymetry (a signature parameter
  named nonconservative / noncons, or statement text matching NONCONS_TEXT: "nonconservative", "non-conservative",
  "conservative (symmetric) part", "bottom topography", "bathymetry"); other system; system dimension not stated;
  ES only; energy phrase unmapped.
Direction (from the signature only): `integer orientation` (a parameter typed Integer / Int), `normal vector`
(typed AbstractVector), `orientation or normal (untyped)` (an untyped parameter whose name contains orientation
or normal), else `none`.

Prose hits (M1) are counted per repository and phrase class: in docs / tests / examples, unattached comments,
code strings. Hits inside an attached docstring that made no key, and citation-text hits, are counted
separately.

Usage: uv run python benchmark/ec_s4/keys/list_keys.py [--clones DIR]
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
ROOT = HERE.parents[2]
REPOS_MD = ROOT / "benchmark" / "claims_r5" / "REPOS.md"
DEFAULT_CLONES = Path("/home/quetictech/office-persist/structure_grep_clones")
OUT_JSON = HERE / "KEYS.json"
OUT_MD = HERE / "KEYS.md"
PREREG = "benchmark/prereg/20261210T024834Z-ec-s4-prereg-m-n.md"

# Recorded ids checked (round-5 REPOS.md); the script re-reads REPOS.md and fails if it disagrees.
REPOS = {
    "CliMA/ClimaTimeSteppers.jl": "70702b2133e965d9c78f4d082e8b16a039b4efe1",
    "code-saturne/code_saturne": "70ed2f2418912c97fafdd633f78a7ee79e07c8f6",
    "conservation-laws/ryujin": "56dcc48411bab4bf94d79dbec5307f090b4db9b8",
    "cselab/aphros": "d8d3976e2f48805097cab223bdb022eafa8c6534",
    "devsim/devsim": "438ccb280aec7308522cc0e4b01de3c3033bd78b",
    "FiniteVolumeTransportPhenomena/JFVTool.jl": "47232945e569a440c14bc6dd7d169c1eaf47d0fc",
    "flexi-framework/flexi": "2e65f4a7e217ae852916396cbe8987e7074959fe",
    "fppimenta/rheoTool": "81f3e8cf6079e84afd04c5d847389c338404b268",
    "GeoscienceAustralia/anuga_core": "2eb1c9b8731cb3a9999128c81de49762d22be3e0",
    "gimli-org/pyGIMLi": "70fbea8fa9422657524123203b232416d6af2627",
    "idaholab/moose": "3ecc5d2d590b53bdb3087a2c599fed762e918e66",
    "INSIGNEO/openBF": "fae58658e060640fb523141e47001e1522b88b0b",
    "ITHACA-FV/ITHACA-FV": "7b9017799d2a54c49e8845366683e91b5b6e04e8",
    "jacobwilliams/Fortran-Astrodynamics-Toolkit": "a6da9b0d2f340fd17c45e3c2497152872c84f3a4",
    "mberto79/XCALibre.jl": "e22f1a32f6fcf8812041c7fd0b5d740a855e6c45",
    "mdolab/adflow": "ecc311b5b698833c2fe5b2a8de4a98bad271f35c",
    "SciML/FiniteVolumeMethod.jl": "c763fd3f7d1ada547265ed1484e128c2537cd6de",
    "SciML/RootedTrees.jl": "0242c75c60cfa055015d81006060893b8a78bde9",
    "simpeg/discretize": "73504b213d47551c89d1b42e6feea37626fa9f2b",
    "simpeg/simpeg": "fcfe6c4d207416d6cb58ffa03825129a04a008fc",
    "sintefmath/Jutul.jl": "4bb89d804d4f4cde0bcef24edc603de455e00c11",
    "stfc/PSyclone": "6fc6b04ab4cf0a369b549797c406b2debf94efa9",
    "trixi-framework/Trixi.jl": "bf8b8f74d37311527e0cd5a83a212543689bb077",
    "usnistgov/fipy": "5a5ac4b187c06173235ab15ead3c9440d6f20ee2",
    "vavrines/Kinetic.jl": "b60b2ee05333409d0ec62c9d26d12ddcaa6ef1aa",
    "WIAS-PDELib/VoronoiFVM.jl": "d70822b02c9a66b37a8cd6551d7a95e79db3f71f",
}

MAX_BYTES = 2_000_000
SOURCE_LANG = {
    ".jl": "julia", ".py": "python", ".pyx": "python",
    ".c": "c", ".cc": "c", ".cpp": "c", ".cxx": "c", ".C": "c", ".h": "c", ".hh": "c", ".hpp": "c", ".hxx": "c",
    ".H": "c", ".cu": "c", ".cuh": "c",
    ".f90": "fortran", ".F90": "fortran", ".f95": "fortran", ".f03": "fortran", ".f08": "fortran", ".fpp": "fortran",
    ".f": "fortran", ".F": "fortran", ".for": "fortran", ".f77": "fortran",
}
DOC_EXT = {".md", ".rst", ".txt", ".tex"}
VENDOR_SEGMENTS = {
    "vendor", "vendored", "third_party", "thirdparty", "3rdparty", "external", "externals", "extern",
    "deps", "contrib", "node_modules", "site-packages", "build", "_build", "dist",
    "data", "testdata", "test_data", "gold",
}
PROSE_SEGMENTS = {"doc", "docs", "documentation", "test", "tests", "testing", "unit_tests", "unittests",
                  "example", "examples", "tutorial", "tutorials", "demo", "demos"}

SEP = r"[ \t]*-?[ \t]*"
W = r"(?<![A-Za-z0-9])"
PHRASES = [  # (class, key-making, regex)
    ("EC", True, W + r"entropy" + SEP + r"conserv(?:ative|ing)(?![A-Za-z])"),
    ("ES", True, W + r"entropy" + SEP + r"stable(?![A-Za-z])"),
    ("KEP", False, W + r"kinetic" + SEP + r"energy" + SEP + r"preserv(?:ing|ation)(?![A-Za-z])"),
    ("energy", True, r"(?<!kinetic )(?<!kinetic-)" + W + r"energy" + SEP
     + r"(?:conservative|conserving|preserving)(?![A-Za-z])"),
    ("PEP", False, W + r"pressure" + SEP + r"equilibrium" + SEP + r"preserv(?:ing|ation)(?![A-Za-z])"),
    ("positivity", False, W + r"positivity" + SEP + r"preserv(?:ing|ation)(?![A-Za-z])"),
    ("unmapped", False, W + r"(?:entropy" + SEP + r"(?:conservation|stability|consistent)|energy" + SEP
     + r"(?:conservation|stable|stability))(?![A-Za-z])"),
]
PHRASE_RX = [(c, km, re.compile(rx, re.IGNORECASE)) for c, km, rx in PHRASES]
PREFILTER = re.compile(r"entropy|energy|positivity", re.IGNORECASE)
COUNT_CLASSES = ["EC", "ES", "energy", "KEP", "PEP", "positivity", "unmapped"]

IN_SYSTEMS = ["euler1d", "euler2d", "euler3d", "swe1d", "swe2d", "burgers", "advection"]
OUT_ORDER = ["system undetermined", "MHD / nonconservative system", "nonconservative pair or bathymetry",
             "other system", "system dimension not stated", "ES only", "energy phrase unmapped"]
NONCONS_TEXT = re.compile(r"non-?conservative|conservative\s+\(symmetric\)\s+part|bottom\s+topography|bathymetry",
                          re.IGNORECASE)
# untyped signature: system from the docstring statement text, first match wins
SYSTEM_TEXT = [
    (re.compile(r"\bMHD\b|magnetohydro", re.I), "mhd"),
    (re.compile(r"shallow[\s-]+water", re.I), "swe"),
    (re.compile(r"compressible\s+Euler|Euler\s+equations", re.I), "euler"),
    (re.compile(r"\bBurgers", re.I), "burgers"),
    (re.compile(r"linear\s+(?:scalar\s+)?advection", re.I), "advection"),
]
TYPE_SYSTEM = [  # (regex on the annotation type name, mapped)
    (re.compile(r"^CompressibleEulerEquations([123])D$"), "euler{0}d"),
    (re.compile(r"^ShallowWaterEquations([12])D$"), "swe{0}d"),
    (re.compile(r"^InviscidBurgersEquation1D$"), "burgers"),
    (re.compile(r"^LinearScalarAdvectionEquation[123]D$"), "advection"),
    (re.compile(r"Mhd|MHD"), "mhd"),
]
LEFT_RIGHT = [("u_ll", "u_rr"), ("u_l", "u_r"), ("u_left", "u_right")]


# --------------------------------------------------------------------------- repositories and files

def parse_repos() -> list[tuple[str, str]]:
    rows = []
    for line in REPOS_MD.read_text().splitlines():
        m = re.match(r"\|\s*\d+\s*\|\s*([^|]+?)\s*\|\s*([0-9a-f]{40})\s*\|", line)
        if m:
            rows.append((m.group(1), m.group(2)))
    if dict(rows) != REPOS:
        raise SystemExit("REPOS.md repositories / recorded ids differ from REPOS in list_keys.py")
    return rows


def head_of(clone: Path) -> str | None:
    if not (clone / ".git").exists():
        return None
    r = subprocess.run(["git", "-C", str(clone), "rev-parse", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def classify(rel: str) -> tuple[str | None, str | None]:
    """(role, lang): role 'lib' (keys possible) or 'prose'; (None, None) if excluded."""
    parts = rel.split("/")
    segs = {p.lower() for p in parts[:-1]}
    if segs & VENDOR_SEGMENTS:
        return None, None
    ext = Path(rel).suffix
    if ext in SOURCE_LANG:
        return ("prose" if segs & PROSE_SEGMENTS else "lib"), SOURCE_LANG[ext]
    if ext.lower() in DOC_EXT:
        return "prose", "text"
    return None, None


# --------------------------------------------------------------------------- phrases and citations

def find_phrases(text: str) -> list[tuple[str, bool, str]]:
    """(class, key_making, matched text), in text order."""
    out = []
    for cls, km, rx in PHRASE_RX:
        for m in rx.finditer(text):
            out.append((m.start(), cls, km, re.sub(r"\s+", " ", m.group(0))))
    out.sort()
    return [(c, km, t) for _, c, km, t in out]


CITE_MARK = re.compile(r"(?<!\d)(19|20)\d\d(?!\d)|doi|arxiv|https?:", re.IGNORECASE)
ITEM = re.compile(r"^(\s*)(?:[-*+]|\d+\.)\s+")
REF_LINE = re.compile(r"^\s*(?:references?\b|ref\.)", re.IGNORECASE)
REF_HEAD = re.compile(r"^\s*#+\s*references?\b", re.IGNORECASE)
HEADING = re.compile(r"^\s*#+\s")


def citation_mask(lines: list[str]) -> list[bool]:
    """True for each docstring line that is citation text (rules in the module docstring)."""
    n = len(lines)
    mask = [False] * n
    i = 0
    while i < n:
        line = lines[i]
        if REF_HEAD.match(line):
            j = i
            while j < n and (j == i or not HEADING.match(lines[j])):
                mask[j] = True
                j += 1
            i = j
            continue
        if REF_LINE.match(line):
            j = i
            while j < n and lines[j].strip():
                mask[j] = True
                j += 1
            i = j
            continue
        m = ITEM.match(line)
        if m:
            ind = len(m.group(1))
            j = i + 1
            while j < n and lines[j].strip() and not ITEM.match(lines[j]) and \
                    len(lines[j]) - len(lines[j].lstrip()) > ind:
                j += 1
            if any(CITE_MARK.search(lines[k]) for k in range(i, j)):
                for k in range(i, j):
                    mask[k] = True
            i = j
            continue
        i += 1
    return mask


# --------------------------------------------------------------------------- Julia

JL_DOC_OPEN = re.compile(r'^\s*(?:@doc\s+)?(?:raw)?"""')
JL_PREFIX = re.compile(r"^\s*(?:@\w+\s+)*")
JL_FUNC = re.compile(r"^\s*(?:@\w+\s+)*function\s+")
JL_STUB = re.compile(r"^\s*(?:@\w+\s+)*function\s+([A-Za-z_][\w!.]*)\s+end\s*$")
JL_STRUCT = re.compile(r"^\s*(?:@\w+\s+)*(?:mutable\s+struct|struct|abstract\s+type|const|macro|module)\b")
JL_NAME = re.compile(r"^\s*(?:@\w+\s+)*(?:function\s+)?(\([^)]*\)|[A-Za-z_][\w!.]*)\s*(?:\{[^()]*?\})?\s*\(")


def julia_docblocks(lines: list[str]):
    """(start, end) 0-based inclusive ranges of triple-quoted blocks that start a line."""
    i, n = 0, len(lines)
    while i < n:
        m = JL_DOC_OPEN.match(lines[i])
        if m:
            if '"""' in lines[i][m.end():]:
                yield i, i
                i += 1
                continue
            j = i + 1
            while j < n and '"""' not in lines[j]:
                j += 1
            yield i, min(j, n - 1)
            i = j + 1
            continue
        i += 1


def julia_doc_text(lines: list[str], a: int, b: int) -> list[str]:
    """Inner lines of a docstring block, verbatim (opening/closing quote marks removed)."""
    block = lines[a:b + 1]
    first = JL_DOC_OPEN.sub("", block[0], count=1)
    if a == b:
        return [first.split('"""')[0]]
    inner = ([first] if first.strip() else []) + block[1:-1]
    last = block[-1].split('"""')[0]
    if last.strip():
        inner.append(last)
    return inner


def julia_signature(lines: list[str], i: int) -> tuple[str, int, str]:
    """Signature starting at line i; returns (text, last line index, form) with form 'function', 'short',
    'stub' or 'other'. Emits nothing past the signature (module docstring)."""
    first = lines[i]
    if JL_STUB.match(first):
        return first.strip(), i, "stub"
    if JL_STRUCT.match(first):
        return first.strip(), i, "other"
    is_func = bool(JL_FUNC.match(first))
    out: list[str] = []
    depth = 0
    opened = False
    j = i
    while j < len(lines):
        line = lines[j]
        buf: list[str] = []
        k = 0
        in_str = False
        closed_here = False
        while k < len(line):
            ch = line[k]
            if in_str:
                buf.append(ch)
                if ch == "\\" and k + 1 < len(line):
                    buf.append(line[k + 1])
                    k += 2
                    continue
                if ch == '"':
                    in_str = False
                k += 1
                continue
            if ch == '"':
                in_str = True
            elif ch == "#":
                break
            elif ch in "([{":
                depth += 1
                opened = opened or ch == "("
            elif ch in ")]}":
                depth -= 1
                if depth == 0 and ch == ")":
                    closed_here = True
            elif ch == "=" and depth == 0 and opened and not is_func:
                prev = line[k - 1] if k else ""
                nxt = line[k + 1] if k + 1 < len(line) else ""
                if nxt not in "=>" and prev not in "=!<>:":
                    lhs = "".join(buf).rstrip()
                    if not re.search(r"\)\s*(?:where\b.*|::[^=]*)?$", lhs):
                        return "", j, "other"  # an assignment such as f(x)[1] = ..., not a method
                    out.append(lhs)
                    return "\n".join(out).strip(), j, "short"
            elif depth == 0 and opened and closed_here and is_func:
                # function form: after the argument list only `where ...` or `::T` may follow on this line
                rest = line[k:]
                if not re.match(r"\s*(?:where\b|::|\(|\{)", rest):  # `(f::T)(args)`: receiver, then args
                    break
            buf.append(ch)
            k += 1
        text = "".join(buf).rstrip()
        out.append(text)
        if not opened and not is_func:
            return "\n".join(out).strip(), j, "other"
        if opened and depth == 0 and not re.search(r"(?:,|\bwhere|::)\s*$", text):
            return "\n".join(out).strip(), j, "function" if is_func else "other"
        j += 1
    return "\n".join(out).strip(), j, "other"


def split_params(sig: str) -> tuple[str | None, list[str]]:
    """(function name, positional parameter texts) of a Julia signature; ([], None) if none."""
    one = re.sub(r"\s+", " ", sig)
    m = JL_STUB.match(one)
    if m:
        return m.group(1), []
    m = JL_NAME.match(one)
    if not m:
        return None, []
    name = m.group(1)
    start = m.end() - 1
    depth = 0
    args, cur = [], []
    for ch in one[start:]:
        if ch in "([{":
            depth += 1
            if depth == 1:
                continue
        elif ch in ")]}":
            depth -= 1
            if depth == 0:
                break
        if depth == 1 and ch in ",;":
            args.append("".join(cur).strip())
            cur = []
            if ch == ";":
                break  # keyword arguments follow
            continue
        cur.append(ch)
    if cur and "".join(cur).strip():
        args.append("".join(cur).strip())
    return name, [a for a in args if a]


def param_name_type(p: str) -> tuple[str, str | None]:
    p = p.split("=")[0].strip()
    if "::" in p:
        n, t = p.split("::", 1)
        return n.strip(), t.strip()
    return p, None


def is_two_point(params: list[str]) -> bool:
    names = [param_name_type(p)[0].lower() for p in params[:2]]
    return len(names) == 2 and tuple(names) in LEFT_RIGHT


def equations_type(params: list[str]) -> str | None:
    found = None
    for p in params:
        _, t = param_name_type(p)
        if t and re.search(r"Equation", t):
            found = t
    return found


def direction_of(params: list[str]) -> str:
    for p in params:
        n, t = param_name_type(p)
        if t and re.fullmatch(r"(?:Integer|Int|Int64)", t):
            return "integer orientation"
        if t and re.match(r"AbstractVector|SVector|Vector", t):
            return "normal vector"
    for p in params:
        n, t = param_name_type(p)
        if t is None and re.search(r"orientation|normal", n, re.I):
            return "orientation or normal (untyped)"
    return "none"


def doc_header_sigs(doc: list[str]) -> list[str]:
    """The docstring's leading indented signature lines (`    name(args...)`), each joined over continuations."""
    sigs: list[str] = []
    i = 0
    while i < len(doc) and not doc[i].strip():
        i += 1
    while i < len(doc) and doc[i].startswith("    ") and doc[i].strip():
        cur = doc[i].strip()
        depth = cur.count("(") - cur.count(")")
        i += 1
        while depth > 0 and i < len(doc) and doc[i].strip():
            cur += " " + doc[i].strip()
            depth = cur.count("(") - cur.count(")")
            i += 1
        sigs.append(cur)
        while i < len(doc) and not doc[i].strip():
            i += 1
    return sigs


# --------------------------------------------------------------------------- Fortran / Python / C

F_HEAD = re.compile(r"^\s*(?:[A-Za-z_]\w*\s+)*?(?:subroutine|function)\s+([A-Za-z_]\w*)\s*(\([^)]*\)?)?",
                    re.IGNORECASE)
F_END = re.compile(r"^\s*end\b", re.IGNORECASE)


def fortran_signature(lines: list[str], i: int) -> tuple[str, int]:
    out = [lines[i].split("!")[0].rstrip()]
    j = i
    while out[-1].rstrip().endswith("&") and j + 1 < len(lines):
        j += 1
        out.append(lines[j].split("!")[0].rstrip())
    return "\n".join(s.strip() for s in out), j


def fortran_units(lines: list[str]):
    """(def line, doc start, doc end, signature, last sig line) for routines with a `!` block directly above."""
    for i, line in enumerate(lines):
        if F_END.match(line) or line.lstrip().startswith("!"):
            continue
        m = F_HEAD.match(line)
        if not m:
            continue
        j = i - 1
        while j >= 0 and lines[j].lstrip().startswith("!"):
            j -= 1
        sig, last = fortran_signature(lines, i)
        yield i, m.group(1), (j + 1, i - 1) if j + 1 <= i - 1 else None, sig, last


def strip_comment_marks(block: list[str], lang: str) -> list[str]:
    out = []
    for l in block:
        s = l.strip()
        if lang == "fortran":
            s = re.sub(r"^!+>?\s?", "", s)
        elif lang == "python":
            s = re.sub(r"^#+\s?", "", s)
        else:
            s = re.sub(r"^(?:/\*+!?|\*+/?|//+!?<?)\s?", "", s)
            s = re.sub(r"\*+/\s*$", "", s)
        out.append(s)
    return out


def args_of(sig: str) -> list[str]:
    m = re.search(r"\((.*)\)", sig.replace("&", " ").replace("\n", " "), re.S)
    if not m:
        return []
    return [a.strip() for a in m.group(1).split(",") if a.strip()]


def compiled_two_point(args: list[str]) -> bool:
    names = [re.split(r"[\s*&]+", a.split("=")[0].strip())[-1].lower() for a in args]
    pairs = [("u_ll", "u_rr"), ("u_l", "u_r"), ("uref", "u"), ("u_left", "u_right"), ("ul", "ur")]
    return any(a in names and b in names for a, b in pairs)


PY_DEF = re.compile(r"^(\s*)(?:async\s+)?def\s+([A-Za-z_]\w*)\s*\(")
C_DEF = re.compile(r"^(?!\s*(?:if|for|while|switch|return|else|case|do|sizeof|delete|new)\b)"
                   r"\s*(?:template\s*<[^>]*>\s*)?(?:[\w:<>,*&]+\s+)+[*&]*([A-Za-z_][\w:~]*)\s*\(")


def python_units(lines: list[str]):
    for i, line in enumerate(lines):
        m = PY_DEF.match(line)
        if not m:
            continue
        j = i
        depth = 0
        sig = []
        while j < len(lines):
            sig.append(lines[j].rstrip())
            depth += lines[j].count("(") - lines[j].count(")")
            if depth <= 0 and lines[j].rstrip().endswith(":"):
                break
            j += 1
        doc = None
        k = j + 1
        if k < len(lines) and re.match(r'^\s*[rRuU]?("""|\'\'\')', lines[k]):
            q = '"""' if '"""' in lines[k] else "'''"
            e = k
            if lines[k].count(q) < 2:
                e = k + 1
                while e < len(lines) and q not in lines[e]:
                    e += 1
            doc = (k, min(e, len(lines) - 1))
        else:
            a = i - 1
            while a >= 0 and lines[a].lstrip().startswith("#"):
                a -= 1
            if a + 1 <= i - 1:
                doc = (a + 1, i - 1)
        yield i, m.group(2), doc, "\n".join(s.strip() for s in sig), j


def c_units(lines: list[str]):
    for i, line in enumerate(lines):
        m = C_DEF.match(line)
        if not m or line.rstrip().endswith(";"):
            continue
        j, depth, sig = i, 0, []
        while j < len(lines):
            text = lines[j].split("{")[0].rstrip()
            sig.append(text)
            depth += text.count("(") - text.count(")")
            if depth <= 0 or "{" in lines[j]:
                break
            j += 1
        e = i - 1
        if e >= 0 and not lines[e].strip():
            e -= 1
        a = e
        if a >= 0 and lines[a].rstrip().endswith("*/"):
            while a >= 0 and "/*" not in lines[a]:
                a -= 1
        else:
            while a >= 0 and lines[a].lstrip().startswith("//"):
                a -= 1
            a += 1
        doc = (max(a, 0), e) if 0 <= a <= e and (lines[e].lstrip().startswith(("//", "*")) or
                                                 lines[e].rstrip().endswith("*/")) else None
        yield i, m.group(1), doc, "\n".join(s.strip() for s in sig), j


# --------------------------------------------------------------------------- per file

def scan_file(text: str, lang: str):
    """Returns (units, covered_lines): units are documented definitions, each with name, line, signature,
    params, form, doc (verbatim inner lines), doc_range; covered_lines = docstring lines of all units."""
    lines = text.splitlines()
    units = []
    if lang == "julia":
        for a, b in julia_docblocks(lines):
            if b + 1 >= len(lines) or not lines[b + 1].strip():
                continue
            sig, last, form = julia_signature(lines, b + 1)
            name, params = split_params(sig) if form != "other" else (None, [])
            if form == "other":
                m = re.match(r"^\s*(?:@\w+\s+)*(?:mutable\s+struct|struct|abstract\s+type|const|macro|module)?\s*"
                             r"([A-Za-z_][\w!.]*)", sig)
                name = m.group(1) if m else (sig.split() or ["?"])[0]
            units.append({"line": b + 2, "name": name, "signature": sig, "params": params, "form": form,
                          "doc": julia_doc_text(lines, a, b), "doc_range": (a, b), "lang": lang})
        # `#` comment block ending on the line directly above a method definition (M1: attached comment)
        documented = {u["line"] for u in units}
        for i, line in enumerate(lines):
            if not line.lstrip().startswith("#") or line.lstrip().startswith("#=") or i + 1 >= len(lines):
                continue
            nxt = lines[i + 1]
            if nxt.lstrip().startswith("#") or (i + 2) in documented:
                continue
            if not (JL_FUNC.match(nxt) or re.match(r"^\s*(?:@\w+\s+)*(?:\([^)]*\)|[A-Za-z_][\w!.]*)\s*"
                                                   r"(?:\{[^()]*\})?\s*\(", nxt)):
                continue
            sig, last, form = julia_signature(lines, i + 1)
            if form not in ("function", "short", "stub"):
                continue
            a = i
            while a - 1 >= 0 and lines[a - 1].lstrip().startswith("#") and not lines[a - 1].lstrip().startswith("#="):
                a -= 1
            name, params = split_params(sig)
            units.append({"line": i + 2, "name": name, "signature": sig, "params": params, "form": form,
                          "doc": strip_comment_marks(lines[a:i + 1], "python"), "doc_range": (a, i), "lang": lang})
    else:
        gen = {"fortran": fortran_units, "python": python_units, "c": c_units}[lang](lines)
        for i, name, doc, sig, last in gen:
            if doc is None:
                continue
            a, b = doc
            raw = lines[a:b + 1]
            inner = (strip_comment_marks(raw, lang) if lang != "python" or raw[0].lstrip().startswith("#")
                     else [re.sub(r'^\s*[rRuU]?("""|\'\'\')|("""|\'\'\')\s*$', "", l) for l in raw])
            units.append({"line": i + 1, "name": name, "signature": sig, "params": args_of(sig), "form": "routine",
                          "doc": inner, "doc_range": (a, b), "lang": lang})
    covered = set()
    for u in units:
        covered.update(range(u["doc_range"][0], u["doc_range"][1] + 1))
    return units, covered, lines


def julia_method_index(lines: list[str]) -> list[dict]:
    """Every Julia method definition line in a file (signature only), for "names the method"."""
    out = []
    for i, line in enumerate(lines):
        if not (JL_FUNC.match(line) or re.match(r"^\s*(?:@\w+\s+)*[A-Za-z_][\w!.]*\s*(?:\{[^()]*\})?\s*\(", line)):
            continue
        if JL_STUB.match(line):
            continue
        sig, last, form = julia_signature(lines, i)
        if form not in ("function", "short"):
            continue
        name, params = split_params(sig)
        if name:
            out.append({"line": i + 1, "name": name, "signature": sig, "params": params})
    return out


# --------------------------------------------------------------------------- keys

def split_doc(doc: list[str]) -> tuple[str, str, list[str]]:
    mask = citation_mask(doc)
    statement = " ".join(l.strip() for l, c in zip(doc, mask) if not c)
    citation_lines = [l for l, c in zip(doc, mask) if c]
    return statement, " ".join(l.strip() for l in citation_lines), citation_lines


def system_of(params: list[str], statement: str, lang: str) -> tuple[str | None, str, str]:
    """(system as named in the source, mapped, from)"""
    t = equations_type(params) if lang == "julia" else None
    if t:
        base = re.sub(r"\{.*\}$", "", t).split(".")[-1]
        for rx, mapped in TYPE_SYSTEM:
            m = rx.search(base)
            if m:
                return t, mapped.format(*m.groups()), "signature"
        return t, f"other:{base}", "signature"
    for rx, mapped in SYSTEM_TEXT:
        m = rx.search(statement)
        if m:
            dim = re.search(r"\b([123])[- ]?D\b|\b(one|two|three)[- ]dimensional", statement, re.I)
            d = None
            if dim:
                d = dim.group(1) or {"one": "1", "two": "2", "three": "3"}[dim.group(2).lower()]
            if mapped in ("euler", "swe"):
                return m.group(0), (mapped + d + "d") if d else mapped, "docstring"
            return m.group(0), mapped, "docstring"
    return None, "undetermined", "none"


def make_key(repo: str, rel: str, unit: dict, doc_unit: dict, named: bool) -> dict | None:
    statement, citation, citation_lines = split_doc(doc_unit["doc"])
    st_ph = find_phrases(statement)
    if not any(km for _, km, _ in st_ph):
        return None
    params = unit["params"]
    if unit["form"] == "stub":
        hdr = doc_header_sigs(doc_unit["doc"])
        hp = split_params(hdr[0])[1] if hdr else []
        two = is_two_point(hp)
        params_for_sys = hp
    elif unit["lang"] == "julia":
        two = is_two_point(params)
        params_for_sys = params
    else:
        two = compiled_two_point(params)
        params_for_sys = []
    if not two:
        return None
    src_sys, mapped, sys_from = system_of(params_for_sys, statement, unit["lang"])
    classes = [c for c, _, _ in st_ph]
    swe = mapped.startswith("swe")
    if "EC" in classes:
        pclass = "EC"
    elif "energy" in classes and swe:
        pclass = "energy->EC"
    elif "ES" in classes:
        pclass = "ES-only"
    else:
        pclass = "energy-unmapped"
    reasons = []
    if mapped == "undetermined":
        reasons.append("system undetermined")
    if mapped == "mhd":
        reasons.append("MHD / nonconservative system")
    nc_param = any(re.search(r"noncons", param_name_type(p)[0], re.I) for p in params_for_sys)
    nc_text = NONCONS_TEXT.findall(statement)
    if nc_param or nc_text:
        reasons.append("nonconservative pair or bathymetry")
    if mapped.startswith("other:"):
        reasons.append("other system")
    if mapped in ("swe", "euler"):
        reasons.append("system dimension not stated")
    if pclass == "ES-only":
        reasons.append("ES only")
    if pclass == "energy-unmapped":
        reasons.append("energy phrase unmapped")
    reasons = [r for r in OUT_ORDER if r in reasons]
    status = "in" if not reasons and mapped in IN_SYSTEMS and pclass in ("EC", "energy->EC") else "out"
    notes = []
    if unit["form"] == "stub":
        notes.append("generic function stub with no method in this repository at the recorded commit; "
                     "two-point and system read from the docstring's signature line and text")
    if named:
        notes.append(f"docstring is the one at line {doc_unit['doc_range'][0] + 1}, which names this method "
                     f"in its signature line")
    nc_evidence = sorted(set(re.sub(r"\s+", " ", t) for t in nc_text))
    return {
        "key_id": f"{repo}:{rel}:{unit['line']}",
        "repo": repo, "path": rel, "line": unit["line"], "language": unit["lang"],
        "name": unit["name"], "signature": unit["signature"],
        "system_source": src_sys, "system": mapped, "system_from": sys_from,
        "direction": direction_of(params_for_sys) if unit["lang"] == "julia" else "none",
        "phrases": [t for _, km, t in st_ph],
        "phrase_classes": sorted(set(classes), key=COUNT_CLASSES.index),
        "phrase_class": pclass,
        "citation_phrases": [t for _, _, t in find_phrases(citation)],
        "status": status,
        "out_reason": reasons[0] if status == "out" else None,
        "out_reasons": reasons if status == "out" else [],
        "nonconservative_evidence": nc_evidence + (["signature parameter"] if nc_param else []),
        "doc_line": doc_unit["doc_range"][0] + 1,
        "doc_source": "names this method" if named else "own docstring",
        "docstring": "\n".join(doc_unit["doc"]),
        "citation_text": "\n".join(citation_lines) or None,
        "notes": notes,
    }


def scan_repo(repo: str, clone: Path):
    files = subprocess.run(["git", "-C", str(clone), "ls-files", "-z"], capture_output=True, check=True,
                           text=True).stdout.split("\0")
    files = sorted(f for f in files if f)
    keys: list[dict] = []
    nonkeys: list[dict] = []
    prose = Counter()
    attached_nonkey = Counter()
    citation = Counter()
    lib_units: list[tuple[str, dict]] = []
    method_index: list[tuple[str, dict]] = []
    stats = Counter()
    file_lines: dict[str, list[str]] = {}
    covered_by: dict[str, set] = {}
    for rel in files:
        role, lang = classify(rel)
        if role is None:
            stats["files_excluded"] += 1
            continue
        p = clone / rel
        if not p.is_file() or p.is_symlink() or p.stat().st_size > MAX_BYTES:
            stats["files_skipped"] += 1
            continue
        stats[f"files_{role}"] += 1
        text = p.read_text(errors="replace")
        if role == "prose" or lang == "text":
            for line in text.splitlines():
                if PREFILTER.search(line):
                    for c, _, _ in find_phrases(line):
                        prose[c] += 1
            continue
        units, covered, lines = scan_file(text, lang)
        file_lines[rel] = lines
        covered_by[rel] = covered
        for u in units:
            lib_units.append((rel, u))
        if lang == "julia" and re.search(r"\bfunction\b|\)\s*=", text):
            for m in julia_method_index(lines):
                method_index.append((rel, m))
        for i, line in enumerate(lines):
            if i in covered or not PREFILTER.search(line):
                continue
            for c, _, _ in find_phrases(line):
                prose[c] += 1
    # keys from own docstrings and from docstrings naming methods
    seen: set[str] = set()
    for rel, u in lib_units:
        statement, cit, _ = split_doc(u["doc"])
        st_ph = find_phrases(statement)
        for c, _, _ in find_phrases(cit):
            citation[c] += 1
        k = make_key(repo, rel, u, u, named=False)
        made = []
        if k:
            made.append(k)
        if u["lang"] == "julia" and any(km for _, km, _ in st_ph):
            for hs in doc_header_sigs(u["doc"]):
                hname, hparams = split_params(hs)
                if not hname:
                    continue
                htype = equations_type(hparams)
                for mrel, m in method_index:
                    if m["name"] != hname or (mrel == rel and m["line"] == u["line"]):
                        continue
                    if htype is not None and (equations_type(m["params"]) or "").replace(" ", "") != \
                            htype.replace(" ", ""):
                        continue
                    mu = {"line": m["line"], "name": m["name"], "signature": m["signature"],
                          "params": m["params"], "form": "function", "lang": "julia"}
                    nk = make_key(repo, mrel, mu, u, named=True)
                    if nk:
                        made.append(nk)
        for kk in made:
            if kk["key_id"] not in seen:
                seen.add(kk["key_id"])
                keys.append(kk)
        if made:
            continue
        if st_ph:
            for c, _, _ in st_ph:
                attached_nonkey[c] += 1
            km = any(x for _, x, _ in st_ph)
            if u["form"] == "stub":
                hdr = doc_header_sigs(u["doc"])
                two = is_two_point(split_params(hdr[0])[1] if hdr else [])
            elif u["lang"] == "julia":
                two = is_two_point(u["params"])
            else:
                two = compiled_two_point(u["params"])
            only = ", ".join(sorted(set(c for c, _, _ in st_ph), key=COUNT_CLASSES.index))
            if not two and km:
                reason = "not a two-point flux method"
            elif not two:
                reason = f"not a two-point flux method; no EC/ES/energy phrase (only {only})"
            else:
                reason = f"two-point flux; no EC/ES/energy phrase (only {only})"
            nonkeys.append({"repo": repo, "path": rel, "line": u["line"], "name": u["name"],
                            "why_not_key": reason,
                            "phrases": [t for _, _, t in st_ph]})
    keys.sort(key=lambda k: (k["path"], k["line"]))
    nonkeys.sort(key=lambda k: (k["path"], k["line"]))
    return dict(stats), keys, nonkeys, prose, attached_nonkey, citation


def build(clones: Path) -> dict:
    repos_out = {}
    keys: list[dict] = []
    nonkeys: list[dict] = []
    prose_tab, nonkey_tab, cite_tab = {}, {}, {}
    for repo, commit in parse_repos():
        clone = clones / repo.replace("/", "__")
        head = head_of(clone)
        entry = {"record_commit": commit, "clone_head": head}
        if head != commit:
            entry["status"] = "SKIPPED"
            entry["skip_reason"] = "no clone" if head is None else "clone HEAD is not the recorded id"
            repos_out[repo] = entry
            continue
        stats, rk, rn, prose, ank, cit = scan_repo(repo, clone)
        entry.update(status="SCANNED", keys=len(rk), **stats)
        repos_out[repo] = entry
        keys += rk
        nonkeys += rn
        prose_tab[repo] = {c: prose.get(c, 0) for c in COUNT_CLASSES}
        nonkey_tab[repo] = {c: ank.get(c, 0) for c in COUNT_CLASSES}
        cite_tab[repo] = {c: cit.get(c, 0) for c in COUNT_CLASSES}
    keys.sort(key=lambda k: (k["repo"].lower(), k["path"], k["line"]))
    out_by_reason = Counter(k["out_reason"] for k in keys if k["status"] == "out")
    in_by_system = Counter(k["system"] for k in keys if k["status"] == "in")
    swe_bathy = sum(1 for k in keys if k["system"].startswith("swe")
                    and "nonconservative pair or bathymetry" in k["out_reasons"])
    return {
        "what": ("Stage 4 M7 step 1: listing only; no body read; no verdict. One object per key (two-point flux "
                 "method, equation system), with signature, system, direction, phrases and the docstring verbatim. "
                 "Rules: module docstring of benchmark/ec_s4/keys/list_keys.py; prereg " + PREREG + " section M."),
        "prereg": PREREG,
        "counts": {
            "keys": len(keys),
            "in": sum(1 for k in keys if k["status"] == "in"),
            "out": sum(1 for k in keys if k["status"] == "out"),
            "out_by_reason": {r: out_by_reason.get(r, 0) for r in OUT_ORDER},
            "in_by_system": {s: in_by_system.get(s, 0) for s in IN_SYSTEMS},
            "swe_removed_bathymetry_or_nonconservative_pair": swe_bathy,
            "attached_non_key_definitions": len(nonkeys),
        },
        "repos": repos_out,
        "repos_skipped": sorted(r for r, e in repos_out.items() if e["status"] != "SCANNED"),
        "prose_hits": prose_tab,
        "attached_non_key_hits": nonkey_tab,
        "citation_hits": cite_tab,
        "count_classes": COUNT_CLASSES,
        "keys": keys,
        "attached_non_key_definitions": nonkeys,
    }


# --------------------------------------------------------------------------- KEYS.md

def md_cell(s) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


def render_md(d: dict) -> str:
    c = d["counts"]
    L = ["# Stage 4 keys: M7 step 1: listing only; no body read; no verdict", "",
         "Generated by `benchmark/ec_s4/keys/list_keys.py` (do not edit by hand); the full records, with each "
         "docstring verbatim, are in `KEYS.json`. Rules: the script's module docstring and section M of `"
         + d["prereg"] + "`. Only signatures and docstrings / header comments were read; no flux body was "
         "opened or printed, nothing was run, and no key is graded or predicted here.", "",
         f"Keys: **{c['keys']}** ({c['in']} in stage 4, {c['out']} out).", "",
         "## Counts", "", "| status / reason | keys |", "|---|---:|", f"| in | {c['in']} |"]
    for r in OUT_ORDER:
        L.append(f"| out: {r} | {c['out_by_reason'][r]} |")
    L.append(f"| **total** | {c['keys']} |")
    L += ["", "In stage 4, by system:", "", "| system | keys |", "|---|---:|"]
    for s in IN_SYSTEMS:
        L.append(f"| {s} | {c['in_by_system'][s]} |")
    L += ["", f"Shallow-water keys removed for bathymetry / nonconservative pair (counted only; M3 says the number "
          f"is predicted in M7 step 2): **{c['swe_removed_bathymetry_or_nonconservative_pair']}**.", "",
          "## Keys", "",
          "| key_id | name | system (source) | system | direction | phrases | class | status | reason |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k in d["keys"]:
        L.append(f"| `{k['key_id']}` | `{k['name']}` | {md_cell(k['system_source'] or '-')} | {k['system']} | "
                 f"{k['direction']} | {md_cell('; '.join(k['phrases']))} | {k['phrase_class']} | {k['status']} | "
                 f"{k['out_reason'] or ''} |")
    L += ["", "## Documented definitions with a phrase that are not keys", "",
          "Phrase in the statement text of an attached docstring, but no key (rules in the script docstring).", "",
          "| location | name | why not a key | phrases |", "|---|---|---|---|"]
    for n in d["attached_non_key_definitions"]:
        L.append(f"| `{n['repo']}:{n['path']}:{n['line']}` | `{md_cell(n['name'])}` | {n['why_not_key']} | "
                 f"{md_cell('; '.join(n['phrases']))} |")
    for title, tab in (("Prose hits (not keys): repository x phrase class", "prose_hits"),
                       ("Hits in attached docstrings that made no key: repository x phrase class",
                        "attached_non_key_hits"),
                       ("Hits in citation text of attached docstrings: repository x phrase class", "citation_hits")):
        L += ["", "## " + title, "", "| repository | " + " | ".join(COUNT_CLASSES) + " | total |",
              "|---|" + "---:|" * (len(COUNT_CLASSES) + 1)]
        tot = Counter()
        for r, row in d[tab].items():
            if sum(row.values()):
                L.append(f"| {r} | " + " | ".join(str(row[x]) for x in COUNT_CLASSES) + f" | {sum(row.values())} |")
            tot.update(row)
        L.append("| **total** | " + " | ".join(str(tot[x]) for x in COUNT_CLASSES) + f" | {sum(tot.values())} |")
    L += ["", "## Repositories", "", "| repository | record id | status | keys |", "|---|---|---|---:|"]
    for r, e in d["repos"].items():
        st = e["status"] if e["status"] == "SCANNED" else f"SKIPPED ({e['skip_reason']})"
        L.append(f"| {r} | `{e['record_commit']}` | {st} | {e.get('keys', 0)} |")
    if d["repos_skipped"]:
        L += ["", "Skipped: " + ", ".join(d["repos_skipped"]) + "."]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--clones", type=Path, default=DEFAULT_CLONES)
    a = ap.parse_args(argv)
    d = build(a.clones)
    OUT_JSON.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    OUT_MD.write_text(render_md(d))
    c = d["counts"]
    print(f"{c['keys']} keys ({c['in']} in, {c['out']} out); skipped {d['repos_skipped']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
