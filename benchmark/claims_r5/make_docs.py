"""Round 5 stage A (benchmark/ARTIFACT_PREREG.md s15, 15.A3): build the docs-only bundle every writer reads.

For each repository of benchmark/claims_r5/REPOS.md, at its record commit, this writes
benchmark/claims_r5/docs/<owner>__<name>/: the documentation files (code blocks that define code removed) and the
docstrings of the Python and Julia sources (signature line and docstring only, never a body), plus MANIFEST.json.

Usage (from the repository root):
    uv run python benchmark/claims_r5/make_docs.py --clones /tmp/harvest/clones [--repo owner/name ...] [--out DIR]
The clones are DIR/<owner>__<name> (as for benchmark/stepmap/population.py). Files are read with that script's
read_archive (git ls-tree + git cat-file of every tracked file at the commit, rule R1); the tree sha256 it returns
must equal the one in REPOS.md, else the repository is refused (no bundle, reason printed, exit 1). No network.

RULES (applied by code below; nothing is decided at run time)

D1 FILES INCLUDED (and nothing else).
   (a) README*: a file at the repository root whose name starts with README (any case) and whose extension is one of
       README_EXTS.
   (b) DOC FILES: a file with one of DOC_EXTS (.md .rst .txt .tex; .jl.md ends in .md) that has a directory named
       'docs' or 'doc' (any case) on its path, at any depth. .ipynb under the same directories: markdown cells only,
       written as '<path>.md'. CMakeLists.txt is build code and is not a doc file.
   (c) DOCSTRINGS: Python (.py) and Julia (.jl) sources anywhere in the repository (D4). Other languages: none; a
       compiled-only repository gets README + doc files only. MANIFEST.json states this.
D2 EXCLUDED, before anything else: any path with a directory named test, tests or examples, a directory whose
   name starts with 'benchmark', or a hidden directory (name starting with '.', e.g. .github); any path containing
   'test' (any case, anywhere in the path).
D3 STRIP. In every included text (doc files, README, every docstring) a code block is removed, and replaced by the
   line MARKER, when one of its lines matches one of DEF_PATTERNS (after removing an interactive prompt '>>> ',
   '... ', 'julia> ', 'In [n]: '). A block that only calls or imports (e.g. `solve(prob, SSPRK33(); dt=0.1)`) is
   kept: it names the API. DEF_PATTERNS are definitions only (def / class / function / subroutine / struct / type /
   macro / module / program / a name bound to a lambda or anonymous function / a typed C or C++ function or method
   definition); loops and blocks (for, while, do, begin, let, a closing end) are not definitions, so a call-only
   loop such as `for t in domain.evolve(yieldstep=1, finaltime=10):` is kept: it is how many docs name the
   time-stepping API. Blocks are:
     markdown (.md, .txt, README without .rst, notebook cells, Julia docstrings): fenced ``` / ~~~ blocks; indented
       blocks (4 spaces or a tab, after a blank line); interactive sessions (lines from a '>>> ' or 'julia> ' prompt
       to the next blank line);
     reStructuredText (.rst, Python docstrings): the bodies of CODE_DIRECTIVES, literal blocks after a paragraph
       ending in '::', interactive sessions as above, and markdown fences (some docstrings use them);
     LaTeX (.tex): the environments of TEX_CODE_ENVS.
   Documentation directives that pull docstrings in (```@docs``` blocks in markdown; '.. autofunction::' and the
   other AUTODOC_DIRECTIVES in rst) are replaced by the docstrings D4 extracted for the names they list (each as
   '[docstring: <qualified name> (<source path>, line <n>)]', 'signature: <line>', the stripped docstring), and by
   MARKER for a name not found. ```@autodocs``` blocks are replaced by MARKER. Fences tagged math/latex/tex are
   formulas, not code, and are kept. Last, outside blocks (strip_bare): a line matching DEF_PATTERNS that has a body
   (deeper-indented lines after it and/or a closing 'end' at its indentation) is removed with the body; a lone
   definition line (a signature, no body) is kept.
D4 DOCSTRINGS. Python, with `ast` (of the interpreter running this script): the module docstring and the docstring
   of every class and function defined at module level, in a class body, or under if/try/with at those levels (a def
   inside a function body is not read); each written as its qualified name, its signature (`def name(args) ->
   ret:` / `class Name(bases):`, rebuilt with ast.unparse, one line) and the docstring (ast.get_docstring), never the
   body. A file that does not parse is listed in MANIFEST.json under python_unparsed. Julia, by line scan: a string
   ("..." on one line, or a \"\"\" ... \"\"\" block; optionally after @doc and/or raw) at the start of a line and
   followed (after blank lines) by a line that is not a comment, 'end', or another string: the docstring of that
   line. The definition line is cut at its first '=' outside brackets (so a one-line body or a value is not shown).
   Output: one file per source file, '_docstrings/<source path>.md'.
D5 CAP. If the files of a bundle exceed CAP_BYTES in total, files are taken in PRIORITY order (tier, then path)
   and each is kept if it still fits (greedy): tier 0 README; 1 the docs tree's own index / getting-started pages
   (name matches INDEX_NAME, at most INDEX_MAX_DEPTH directories below the docs/doc directory: a page per syntax
   item called index.md deeper down is not the docs index); 2 doc pages whose path matches KEYWORDS; 3 doc pages
   whose headings (not path) match KEYWORDS; 4 docstring files whose source path, a qualified name or one of whose
   docstrings matches KEYWORDS; 5 other doc pages; 6 other docstring files. Every dropped file is recorded.
D7 REDACTION. The public repository's commit hook rejects a short fixed list of names (REDACT, stored as sha256);
   every occurrence in a bundle file (any case, also inside a longer word) is replaced by REDACTED and counted in
   MANIFEST.json (names_redacted, per file). Applied after D3, before D5.
D6 DETERMINISM. No time stamps, no absolute paths, no environment values; every list sorted; the same commit gives
   byte-identical bundles. Text is decoded as UTF-8 (a byte-order mark removed), else Latin-1; line ends are \\n.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.util
import json
import os
import posixpath
import re
import shutil
import socket
import sys
import textwrap
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPOS_MD = ROOT / "benchmark/claims_r5/REPOS.md"
OUT_DEFAULT = ROOT / "benchmark/claims_r5/docs"
POPULATION_PY = ROOT / "benchmark/stepmap/population.py"

MARKER = "[code block removed]"
CAP_BYTES = 400_000
MAX_FILE_BYTES = 2_000_000          # as the grep rule (and read_archive's skip)

README_EXTS = ("", ".md", ".markdown", ".rst", ".txt")
DOC_EXTS = (".md", ".rst", ".txt", ".tex")
NOTEBOOK_EXT = ".ipynb"
SOURCE_EXTS = (".py", ".jl")
DOC_DIRS = ("docs", "doc")
EXCLUDED_DIRS = ("test", "tests", "examples")
NOT_DOC_FILES = ("cmakelists.txt",)

# ---- D3: a code block is removed when ONE of its lines matches ONE of these (re.search, per line). ----
# Each entry: (name, pattern). Patterns are anchored at the line start where the construct must start a line.
# Prose can sit in a block too (an indented list paragraph), so each pattern asks for code syntax, not a bare word.
_KW_NOT_TYPE = r"(?!(?:return|else|elif|if|print|yield|await|assert|raise|not|and|or|in|is|del|global|local|export" \
               r"|using|import|include|const|throw|new|delete|case|goto|end|then|call|from|with|for|while)\b)"
_MACROS = r"(?:@[\w.]+\s+)*"
_C_TYPE = r"(?:void|int|double|float|char|bool|auto|long|unsigned|signed|size_t|Real|std::[\w:<>,]+|\w+_t)"
# (name, pattern, flags)
DEF_PATTERNS = [
    ("python def", r"^\s*(?:async\s+)?def\s+\w+\s*\(", 0),
    ("class (Python)", r"^\s*class\s+\w+\s*(?:\([^()]*\))?\s*:\s*$", 0),
    ("class (C++)", r"^\s*class\s+\w+\s*(?::\s*(?:public|private|protected)\b.*|\{.*|;)?\s*$", 0),
    ("lambda bound to a name", r"^\s*[\w.\[\]'\"]+\s*=\s*lambda\b", 0),
    ("function (Julia, Fortran)", r"^\s*" + _MACROS + r"(?:(?:pure|elemental|recursive|impure|module)\s+)*"
                                  r"(?:(?:real|integer|logical|complex|double\s+precision)(?:\s*\([^)]*\))?\s+)?"
                                  r"function\s*(?:[\w.!]+\s*[({]|\()", re.I),
    ("Julia short-form function", r"^(?!.*\\[A-Za-z])\s*" + _MACROS + r"[\w.!]+(?:\{[^{}]*\})?\((?:[^()]|\([^()]*\))*\)"
                                  r"\s*(?:::\s*[\w{}.,\s]+?)?\s*(?:where\b.*?)?=(?![=>])", 0),
    ("anonymous function bound to a name", r"^\s*(?:const\s+)?[\w.!]+\s*=\s*(?:\([^()]*\)|\w+)\s*->", 0),
    ("struct", r"^\s*" + _MACROS + r"(?:mutable\s+)?struct\s+\w+", 0),
    ("abstract / primitive type", r"^\s*(?:abstract|primitive)\s+type\s+\w+", 0),
    ("Fortran derived type", r"^\s*(?:type|TYPE)\s*(?:,[^:]*)?::\s*\w+\s*$|^\s*(?:type|TYPE)\s+\w+\s*$", 0),
    ("macro", r"^\s*macro\s+\w+\s*\(", 0),
    ("module / program", r"^\s*(?:bare)?(?:module|program|MODULE|PROGRAM)\s+\w+\s*$", 0),
    ("Fortran subroutine / interface", r"^\s*(?:(?:pure|elemental|recursive|impure|module)\s+)*"
                                       r"(?:subroutine\s+\w+\s*(?:\(|&|$)|interface(?:\s+\w+)?\s*$)", re.I),
    ("C/C++ template / namespace / #define", r"^\s*(?:template\s*<|namespace\s+\w+|#\s*define\s+\w+)", 0),
    ("C/C++ function definition (typed)", r"^\s*(?:(?:static|inline|virtual|explicit|constexpr|extern)\s+)*"
                                          + _C_TYPE + r"\b[\s*&]+[\w:~]+\s*\([^;]*\)\s*(?:const\s*)?"
                                          r"(?:override\s*)?\{?\s*$", 0),
    ("C/C++ qualified method definition", r"^\s*~?\w+(?:<[^>]*>)?::~?\w+\s*\([^;]*\)\s*(?:const\s*)?"
                                          r"(?:override\s*)?\{?\s*$", 0),
    ("C/C++ definition opening a brace", r"^\s*" + _KW_NOT_TYPE + r"[\w:<>,*&]+(?:\s+[\w:<>,*&]+)*\s+[*&]?[\w:~]+"
                                         r"\s*\([^;]*\)\s*(?:const\s*)?(?:override\s*)?\{\s*$", 0),
]
DEF_RES = [(n, re.compile(p, f)) for n, p, f in DEF_PATTERNS]
PROMPT = re.compile(r"^\s*(?:>>>\s?|\.\.\.\s?|julia>\s?|In \[\d*\]:\s?)")

CODE_DIRECTIVES = ("code-block", "code", "sourcecode", "ipython", "ipython3", "jupyter-execute", "testcode",
                   "testsetup", "testcleanup", "doctest", "plot", "highlight-code", "prompt")
AUTODOC_DIRECTIVES = ("autofunction", "autoclass", "automodule", "automethod", "autoattribute", "autodata",
                      "autoexception", "autosummary")
TEX_CODE_ENVS = ("lstlisting", "verbatim", "Verbatim", "minted", "BVerbatim", "LVerbatim", "alltt", "comment",
                 "julia", "jllisting", "python", "pycode", "code")
MATH_TAGS = ("math", "latex", "tex")
# D7: strings the public repository may not contain (its commit hook rejects them, case-insensitive, also inside a
# longer word). Given as (first two letters, length, sha256 of the lowercase string) so this file does not spell them.
REDACT = (
    ("jo", 8, "628612b803c647a7de70f0306c6bbc489d8b75e6ffef150b70a1553a5a7abbeb"),
    ("go", 6, "293aabccf28c9d719b024387826e9c0755e72a0ba3a6f9a2feaca7a69902b2c5"),
    ("am", 5, "4183ac4c8fe6969855d033d804ab4f4e8f2c095a06edb1a903626c6d468d9094"),
    ("ha", 5, "f3de01278dc200b875e024c1a3cd50858b6a4e0b1c193fbc306cd5141afa4e74"),
    ("la", 6, "5840695a8050e2d687042ef98fbceca7753e8cf54f016a20c93258df7a693aa1"),
    ("di", 12, "3a87cb66ec8d4dc5165da54f9827cd440decc7f05ff7115fd2ef7f3f05095d95"),
)
REDACTED = "[name removed]"
INDEX_MAX_DEPTH = 2                 # directories between the docs/doc directory and an index page (D5 tier 1)
INDEX_NAME = re.compile(r"(?i)^(index|getting[-_ ]?started|quick[-_ ]?start|introduction|intro|overview|home)$")
KEYWORDS = re.compile(r"(?i)\btime|integrat|stepper|runge|\bodes?\b|solver")


def defining_lines(lines):
    """The (pattern name, line) pairs of a block that define code (D3)."""
    hits = []
    for ln in lines:
        s = PROMPT.sub("", ln, count=1)
        for name, rx in DEF_RES:
            if rx.search(s):
                hits.append((name, ln))
                break
    return hits


def defines(lines):
    return bool(defining_lines(lines))


# ------------------------------------------------------------------------------------------------- text helpers

def decode(b: bytes) -> str:
    if b.startswith(b"\xef\xbb\xbf"):
        b = b[3:]
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError:
        t = b.decode("latin-1")
    return t.replace("\r\n", "\n").replace("\r", "\n")


def indent_of(line: str) -> int:
    return len(line.expandtabs(4)) - len(line.expandtabs(4).lstrip())


def is_blank(line: str) -> bool:
    return not line.strip()


class Stats:
    def __init__(self):
        self.stripped = 0
        self.kept = 0
        self.directives_replaced = 0
        self.directives_marked = 0
        self.redacted = 0
        self.by_rule: dict[str, int] = {}
        self.examples: list[tuple[str, str]] = []      # (rule, matched line): diagnostics only, not written

    def strip(self, hits):
        self.stripped += 1
        rule, line = hits[0]
        self.by_rule[rule] = self.by_rule.get(rule, 0) + 1
        self.examples.append((rule, line))


FENCE_OPEN = re.compile(r"^(\s*)(`{3,}|~{3,})\s*([^`]*)$")


def _fence_end(lines, i, ch, n):
    close = re.compile(r"^\s*" + re.escape(ch) + "{" + str(n) + r",}\s*$")
    j = i + 1
    while j < len(lines) and not close.match(lines[j]):
        j += 1
    return min(j, len(lines) - 1)       # inclusive; an unclosed fence runs to the end


def _session_end(lines, i):
    j = i
    while j + 1 < len(lines) and not is_blank(lines[j + 1]):
        j += 1
    return j


def _code_block(lines, i, j, indent, stats, out):
    body = lines[i:j + 1]
    hits = defining_lines(body)
    if hits:
        stats.strip(hits)
        out.append(" " * indent + MARKER)
    else:
        stats.kept += 1
        out.extend(body)


END_LINE = re.compile(r"^\s*end\b", re.I)


def strip_bare(text: str, stats: Stats) -> str:
    """D3, last step: a definition written outside any block (e.g. plain lines in a docstring) is removed with its
    body when it has one: the following lines indented deeper than it (blank lines allowed), plus a closing 'end'
    line at its own indentation. A definition line with no body (a signature) is kept."""
    lines = text.split("\n")
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        hits = defining_lines([ln]) if ln.strip() != MARKER else []
        if hits:
            ind = indent_of(ln)
            j = i
            while j + 1 < len(lines) and (is_blank(lines[j + 1]) or indent_of(lines[j + 1]) > ind):
                j += 1
            while j > i and is_blank(lines[j]):
                j -= 1
            if j + 1 < len(lines) and indent_of(lines[j + 1]) == ind and END_LINE.match(lines[j + 1]):
                j += 1
            if j > i:
                stats.strip(hits)
                out.append(" " * ind + MARKER)
                i = j + 1
                continue
        out.append(ln)
        i += 1
    return "\n".join(out)


def strip_markdown(text: str, stats: Stats, lookup=None) -> str:
    """D3 for markdown-like text. lookup(names) -> list of lines (the Documenter @docs replacement), or None."""
    lines = text.split("\n")
    out, i, prev_blank = [], 0, True
    while i < len(lines):
        ln = lines[i]
        m = FENCE_OPEN.match(ln)
        if m:
            ind, fence, info = len(m.group(1)), m.group(2), m.group(3).strip()
            j = _fence_end(lines, i, fence[0], len(fence))
            tag = info.split()[0] if info else ""
            if tag == "@docs":
                names = [x.strip() for x in lines[i + 1:j] if x.strip()]
                rep = lookup(names) if lookup else None
                if rep is None:
                    stats.directives_marked += 1
                    out.append(" " * ind + MARKER)
                else:
                    stats.directives_replaced += 1
                    out.extend(rep)
            elif tag == "@autodocs":
                stats.directives_marked += 1
                out.append(" " * ind + MARKER)
            elif tag in MATH_TAGS:
                out.extend(lines[i:j + 1])
            else:
                _code_block(lines, i, j, ind, stats, out)
            i, prev_blank = j + 1, False
            continue
        if re.match(r"^\s*(?:>>>|julia>|In \[\d*\]:)", ln):
            j = _session_end(lines, i)
            _code_block(lines, i, j, indent_of(ln), stats, out)
            i, prev_blank = j + 1, False
            continue
        if prev_blank and not is_blank(ln) and (ln.startswith("    ") or ln.startswith("\t")):
            j = i
            while j + 1 < len(lines) and (is_blank(lines[j + 1]) or indent_of(lines[j + 1]) >= 4):
                j += 1
            while j > i and is_blank(lines[j]):
                j -= 1
            _code_block(lines, i, j, 4, stats, out)
            i, prev_blank = j + 1, False
            continue
        out.append(ln)
        prev_blank = is_blank(ln)
        i += 1
    return strip_bare("\n".join(out), stats)


RST_DIRECTIVE = re.compile(r"^(\s*)\.\.\s+([\w:-]+)::\s*(.*)$")


def _rst_body_end(lines, i, ind):
    j = i
    while j + 1 < len(lines) and (is_blank(lines[j + 1]) or indent_of(lines[j + 1]) > ind):
        j += 1
    while j > i and is_blank(lines[j]):
        j -= 1
    return j


def strip_rst(text: str, stats: Stats, lookup=None) -> str:
    """D3 for reStructuredText (and Python docstrings). lookup(directive, target, current_module) -> lines or None."""
    lines = text.split("\n")
    out, i, current = [], 0, None
    while i < len(lines):
        ln = lines[i]
        m = RST_DIRECTIVE.match(ln)
        if m:
            ind, name, arg = indent_of(ln), m.group(2), m.group(3).strip()
            short = name.split(":")[-1]
            if short in ("currentmodule", "module"):
                current = arg or None
            if short in CODE_DIRECTIVES:
                j = _rst_body_end(lines, i, ind)
                _code_block(lines, i, j, ind, stats, out)
                i = j + 1
                continue
            if short in AUTODOC_DIRECTIVES:
                j = _rst_body_end(lines, i, ind)
                body = [x.strip() for x in lines[i + 1:j + 1]]
                targets = [arg] if arg else []
                if short == "autosummary":
                    targets = [x for x in body if x and not x.startswith(":")]
                rep = []
                for t in targets:
                    got = lookup(short, t, current) if lookup else None
                    if got is None:
                        stats.directives_marked += 1
                        rep.append(" " * ind + MARKER)
                    else:
                        stats.directives_replaced += 1
                        rep.extend(" " * ind + x if x else "" for x in got)
                if not targets:
                    stats.directives_marked += 1
                    rep.append(" " * ind + MARKER)
                out.extend(rep)
                i = j + 1
                continue
        fm = FENCE_OPEN.match(ln)
        if fm:
            j = _fence_end(lines, i, fm.group(2)[0], len(fm.group(2)))
            if (fm.group(3).split() or [""])[0] in MATH_TAGS:
                out.extend(lines[i:j + 1])
            else:
                _code_block(lines, i, j, len(fm.group(1)), stats, out)
            i = j + 1
            continue
        if re.match(r"^\s*(?:>>>|julia>|In \[\d*\]:)", ln):
            j = _session_end(lines, i)
            _code_block(lines, i, j, indent_of(ln), stats, out)
            i = j + 1
            continue
        if ln.rstrip().endswith("::") and not m:
            # literal block: the following more-indented lines (after a blank line)
            ind = indent_of(ln)
            k = i + 1
            while k < len(lines) and is_blank(lines[k]):
                k += 1
            if k > i + 1 and k < len(lines) and indent_of(lines[k]) > ind:
                j = _rst_body_end(lines, k, ind)
                out.extend(lines[i:k])
                _code_block(lines, k, j, indent_of(lines[k]), stats, out)
                i = j + 1
                continue
        out.append(ln)
        i += 1
    return strip_bare("\n".join(out), stats)


TEX_BEGIN = re.compile(r"\\begin\{(" + "|".join(re.escape(e) for e in TEX_CODE_ENVS) + r")\}")


def strip_tex(text: str, stats: Stats) -> str:
    lines = text.split("\n")
    out, i = [], 0
    while i < len(lines):
        m = TEX_BEGIN.search(lines[i])
        if m:
            end = "\\end{" + m.group(1) + "}"
            j = i
            while j < len(lines) and end not in lines[j]:
                j += 1
            j = min(j, len(lines) - 1)
            _code_block(lines, i, j, 0, stats, out)
            i = j + 1
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)


# ------------------------------------------------------------------------------------------------- docstrings (D4)

class Doc:
    """One extracted docstring."""
    __slots__ = ("lang", "path", "line", "qualname", "signature", "text")

    def __init__(self, lang, path, line, qualname, signature, text):
        self.lang, self.path, self.line = lang, path, line
        self.qualname, self.signature, self.text = qualname, signature, text

    def lines(self, stats: Stats):
        body = strip_rst(self.text, stats) if self.lang == "python" else strip_markdown(self.text, stats)
        return ([f"[docstring: {self.qualname} ({self.path}, line {self.line})]", f"signature: {self.signature}", ""]
                + body.split("\n") + [""])


def py_module_name(path: str) -> str:
    stem = path[:-3].replace("/", ".")
    return stem[:-len(".__init__")] if stem.endswith(".__init__") else stem


def _py_sig(node) -> str:
    if isinstance(node, ast.ClassDef):
        bases = [ast.unparse(b) for b in node.bases] + [ast.unparse(k) for k in node.keywords]
        return f"class {node.name}" + (f"({', '.join(bases)})" if bases else "") + ":"
    prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
    ret = f" -> {ast.unparse(node.returns)}" if node.returns is not None else ""
    return f"{prefix} {node.name}({ast.unparse(node.args)}){ret}:"


def python_docstrings(path: str, text: str):
    """-> (list of Doc, parsed ok)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            tree = ast.parse(text, filename=path)
        except (SyntaxError, ValueError):
            return [], False
    mod = py_module_name(path)
    docs = []
    d = ast.get_docstring(tree, clean=True)
    if d:
        docs.append(Doc("python", path, 1, mod, f"module {mod}", d))

    def visit(body, prefix):
        for st in body:
            if isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = f"{prefix}.{st.name}"
                ds = ast.get_docstring(st, clean=True)
                if ds:
                    docs.append(Doc("python", path, st.lineno, q, _py_sig(st), ds))
                if isinstance(st, ast.ClassDef):
                    visit(st.body, q)
            elif isinstance(st, (ast.If, ast.Try, ast.With, ast.AsyncWith)) or type(st).__name__ == "TryStar":
                for field in ("body", "orelse", "finalbody"):
                    visit(getattr(st, field, []) or [], prefix)
                for h in getattr(st, "handlers", []) or []:
                    visit(h.body, prefix)
    visit(tree.body, mod)
    return docs, True


JL_OPEN = re.compile(r'^(\s*)(?:@doc\s+)?(?:raw)?"""(.*)$')
JL_ONE = re.compile(r'^\s*(?:@doc\s+)?(?:raw)?"((?:[^"\\]|\\.)*)"\s*$')
JL_NAME = re.compile(r"^\s*(?:@[\w.]+\s+)*(?:function\s+|macro\s+(?=\w)|(?:mutable\s+)?struct\s+|abstract\s+type\s+"
                     r"|primitive\s+type\s+|const\s+|global\s+)?(?:\(\s*\w+\s*::\s*)?([@\w.!]+)")


def cut_at_assignment(line: str) -> str:
    """D4: the definition line up to its first '=' outside brackets (not ==, =>, <=, >=, !=, ===)."""
    depth, i, n = 0, 0, len(line)
    while i < n:
        c = line[i]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "=" and depth == 0:
            prev = line[i - 1] if i else ""
            nxt = line[i + 1] if i + 1 < n else ""
            if nxt not in "=>" and prev not in "=<>!:+-*/^&|%÷.~":
                return line[:i].rstrip()
        elif c == '"':
            break
        i += 1
    return line.rstrip()


def julia_name(sig: str) -> str | None:
    m = JL_NAME.match(sig)
    if not m:
        return None
    name = m.group(1).split(".")[-1]
    if re.match(r"^\s*(?:@[\w.]+\s+)*macro\s", sig):
        name = "@" + name
    return name or None


def julia_docstrings(path: str, text: str):
    lines = text.split("\n")
    docs, i = [], 0
    while i < len(lines):
        ln = lines[i]
        body, end = None, None
        mo = JL_ONE.match(ln)
        m3 = JL_OPEN.match(ln)
        if m3 and '"""' in m3.group(2):                       # """text""" on one line
            rest = m3.group(2)
            body, end = [rest[:rest.index('"""')]], i
        elif m3:
            j = i + 1
            while j < len(lines) and '"""' not in lines[j]:
                j += 1
            if j >= len(lines):
                break
            last = lines[j][:lines[j].index('"""')]
            content = ([m3.group(2)] if m3.group(2).strip() else []) + lines[i + 1:j] + ([last] if last.strip() else [])
            body = textwrap.dedent("\n".join(content)).split("\n")
            end = j
        elif mo and not ln.lstrip().startswith('""'):
            body, end = [mo.group(1).replace('\\"', '"')], i
        if body is None:
            if ln.count('"""') % 2 == 1:                     # a triple-quoted string that is not a docstring: skip it
                j = i + 1
                while j < len(lines) and '"""' not in lines[j]:
                    j += 1
                i = j + 1
            else:
                i += 1
            continue
        k = end + 1
        while k < len(lines) and is_blank(lines[k]):
            k += 1
        nxt = lines[k] if k < len(lines) else ""
        s = nxt.strip()
        if not s or s.startswith(("#", '"', ")", "]", "}", ",")) or re.match(r"^end\b", s):
            i = end + 1
            continue
        sig = cut_at_assignment(s)
        name = julia_name(sig)
        doc = "\n".join(body).strip("\n")
        if doc.strip():
            docs.append(Doc("julia", path, k + 1, name or sig, sig, doc))
        i = end + 1
    return docs


def render_docstring_file(path: str, lang: str, docs, stats: Stats) -> str:
    head = [f"# Docstrings from {path} ({'Python' if lang == 'python' else 'Julia'}; signature line and "
            f"docstring only, code bodies not shown)", ""]
    out = head
    for d in docs:
        out.extend(d.lines(stats))
    return "\n".join(out).rstrip("\n") + "\n"


# ------------------------------------------------------------------------------------------------- selection

def parts_of(path: str):
    return path.split("/")


def excluded(path: str) -> str | None:
    """D2: the reason a path is excluded, or None."""
    dirs = [p.lower() for p in parts_of(path)[:-1]]
    for d in dirs:
        if d.startswith("."):
            return "hidden directory"
        if d in EXCLUDED_DIRS:
            return f"directory {d}/"
        if d.startswith("benchmark"):
            return "directory benchmark*/"
    if "test" in path.lower():
        return "path contains 'test'"
    return None


def classify(path: str) -> str | None:
    """'readme' | 'doc' | 'notebook' | 'python' | 'julia' | None (D1)."""
    p = parts_of(path)
    name = p[-1]
    low = name.lower()
    ext = os.path.splitext(low)[1]
    if len(p) == 1 and low.startswith("readme") and ext in README_EXTS:
        return "readme"
    in_docs = any(d.lower() in DOC_DIRS for d in p[:-1])
    if in_docs and ext in DOC_EXTS and low not in NOT_DOC_FILES:
        return "doc"
    if in_docs and ext == NOTEBOOK_EXT:
        return "notebook"
    if ext == ".py":
        return "python"
    if ext == ".jl":
        return "julia"
    return None


def notebook_markdown(raw: str) -> str | None:
    try:
        nb = json.loads(raw)
    except ValueError:
        return None
    cells = nb.get("cells") if isinstance(nb, dict) else None
    if cells is None and isinstance(nb, dict):          # nbformat 3
        cells = [c for ws in nb.get("worksheets", []) for c in ws.get("cells", [])]
    out = []
    for c in cells or []:
        if isinstance(c, dict) and c.get("cell_type") == "markdown":
            src = c.get("source", "")
            out.append("".join(src) if isinstance(src, list) else str(src))
    return "\n\n".join(x.rstrip("\n") for x in out)


def headings(text: str, kind: str):
    lines = text.split("\n")
    hs = [ln for ln in lines if re.match(r"^\s{0,3}#{1,6}\s", ln)]
    hs += [ln for ln in lines if re.match(r"^\s*\\(?:sub)*section\*?\{", ln)]
    if kind == "rst":
        for a, b in zip(lines, lines[1:]):
            if a.strip() and re.fullmatch(r"([=\-~^\"'`*+#:.])\1{2,}\s*", b) and len(b.strip()) >= len(a.strip()):
                hs.append(a)
    return hs


def tier_of(kind: str, path: str, text: str, qualnames=(), docstrings=()) -> int:
    """D5 tier. docstrings: the raw docstring texts of a docstring file (the time keywords are applied to them)."""
    if kind == "readme":
        return 0
    if kind in ("doc", "notebook"):
        p = parts_of(path)
        stem = p[-1].split(".")[0]
        first_doc = next(i for i, d in enumerate(p[:-1]) if d.lower() in DOC_DIRS)
        if INDEX_NAME.match(stem) and len(p) - 2 - first_doc <= INDEX_MAX_DEPTH:
            return 1
        if KEYWORDS.search(path):
            return 2
        sub = "rst" if path.lower().endswith(".rst") else "md"
        if any(KEYWORDS.search(h) for h in headings(text, sub)):
            return 3
        return 5
    if (KEYWORDS.search(path) or any(KEYWORDS.search(q) for q in qualnames)
            or any(KEYWORDS.search(t) for t in docstrings)):
        return 4
    return 6


# ------------------------------------------------------------------------------------------------- bundle

def redact(text: str):
    """D7: replace every REDACT string (any case, also inside a word) by REDACTED. -> (text, count)."""
    low = text.lower()
    if len(low) != len(text):          # a case mapping that changes length: compare character by character
        low = "".join(c.lower() if len(c.lower()) == 1 else c for c in text)
    by_prefix = {}
    for pre, n, h in REDACT:
        by_prefix.setdefault(pre, []).append((n, h))
    hits = []
    for pre, items in by_prefix.items():
        i = low.find(pre)
        while i != -1:
            for n, h in items:
                if hashlib.sha256(low[i:i + n].encode("utf-8")).hexdigest() == h:
                    hits.append((i, i + n))
            i = low.find(pre, i + 1)
    if not hits:
        return text, 0
    out, last, count = [], 0, 0
    for a, b in sorted(hits):
        if a < last:
            continue
        out.append(text[last:a])
        out.append(REDACTED)
        last, count = b, count + 1
    out.append(text[last:])
    return "".join(out), count


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def make_lookups(py_docs, jl_docs):
    """The replacements for Documenter @docs blocks and Sphinx autodoc directives (D3), with their own Stats."""
    py_by_q = {}
    for d in py_docs:
        py_by_q.setdefault(d.qualname, []).append(d)
    jl_by_name = {}
    for d in jl_docs:
        jl_by_name.setdefault(d.qualname, []).append(d)

    def entries(ds):
        st = Stats()
        out = []
        for d in sorted(ds, key=lambda d: (d.path, d.line, d.qualname)):
            out.extend(d.lines(st))
        return out

    def jl_lookup(names):
        out, found = [], False
        for raw in names:
            n = re.sub(r"\(.*$", "", raw.strip())
            n = re.sub(r"\{.*$", "", n).split(".")[-1] if not n.startswith("@") else n
            ds = jl_by_name.get(n)
            if ds:
                out.extend(entries(ds))
                found = True
            else:
                out.append(MARKER)
        return out if found else None

    def py_lookup(directive, target, current):
        target = target.strip().split("(")[0].strip()
        if target.startswith("~"):
            target = target[1:]
        tries = [target] + ([f"{current}.{target}"] if current else [])
        for t in tries:
            hits = sorted(q for q in py_by_q if q == t or q.endswith("." + t))
            if hits:
                return entries(py_by_q[hits[0]])
        last = target.split(".")[-1]
        hits = sorted(q for q in py_by_q if q.split(".")[-1] == last)
        if len(hits) == 1:
            return entries(py_by_q[hits[0]])
        return None

    return jl_lookup, py_lookup


def build_bundle(repo: str, commit: str, tree_sha256: str, files: dict[str, bytes], out_dir: Path) -> dict:
    """Write the bundle of one repository (files: path -> bytes of its tracked files) and return its manifest."""
    reasons: dict[str, int] = {}
    readmes, docs, notebooks, pys, jls = [], [], [], [], []
    for path in sorted(files):
        kind = classify(path)
        if kind is None:
            continue
        why = excluded(path)
        if why:
            reasons[why] = reasons.get(why, 0) + 1
            continue
        if len(files[path]) > MAX_FILE_BYTES:
            reasons["larger than 2,000,000 bytes"] = reasons.get("larger than 2,000,000 bytes", 0) + 1
            continue
        {"readme": readmes, "doc": docs, "notebook": notebooks, "python": pys, "julia": jls}[kind].append(path)

    py_docs, jl_docs, unparsed = {}, {}, []
    for p in pys:
        ds, ok = python_docstrings(p, decode(files[p]))
        if not ok:
            unparsed.append(p)
        if ds:
            py_docs[p] = ds
    for p in jls:
        ds = julia_docstrings(p, decode(files[p]))
        if ds:
            jl_docs[p] = ds
    jl_lookup, py_lookup = make_lookups([d for v in py_docs.values() for d in v],
                                        [d for v in jl_docs.values() for d in v])

    candidates = []          # (tier, out path, source path, kind, text, stats)
    for p in readmes + docs + notebooks:
        kind = classify(p)
        raw = decode(files[p])
        st = Stats()
        if kind == "notebook":
            md = notebook_markdown(raw)
            if md is None:
                reasons["notebook not JSON"] = reasons.get("notebook not JSON", 0) + 1
                continue
            text, outp = strip_markdown(md, st, jl_lookup), p + ".md"
        elif p.lower().endswith(".rst"):
            text, outp = strip_rst(raw, st, py_lookup), p
        elif p.lower().endswith(".tex"):
            text, outp = strip_tex(raw, st), p
        else:
            text, outp = strip_markdown(raw, st, jl_lookup), p
        text, st.redacted = redact(text.rstrip("\n") + "\n")
        candidates.append((tier_of(kind, p, text), outp, p, kind, text, st))
    for lang, table in (("python", py_docs), ("julia", jl_docs)):
        for p in sorted(table):
            st = Stats()
            text, st.redacted = redact(render_docstring_file(p, lang, table[p], st))
            outp = "_docstrings/" + p + ".md"
            candidates.append((tier_of(lang, p, text, [d.qualname for d in table[p]], [d.text for d in table[p]]),
                               outp, p, "docstrings-" + lang, text, st))

    candidates.sort(key=lambda c: (c[0], c[1]))
    used, kept, dropped = 0, [], []
    for c in candidates:
        n = len(c[4].encode("utf-8"))
        if used + n <= CAP_BYTES:
            kept.append(c)
            used += n
        else:
            dropped.append({"path": c[1], "source": c[2], "bytes": n, "tier": c[0]})

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    rows = []
    for tier, outp, src, kind, text, st in sorted(kept, key=lambda c: c[1]):
        b = text.encode("utf-8")
        dest = out_dir / outp
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b)
        rows.append({"path": outp, "source": src, "kind": kind, "tier": tier, "sha256": sha256_bytes(b),
                     "bytes": len(b), "stripped_blocks": st.stripped, "stripped_by_rule": dict(sorted(st.by_rule.items())),
                     "kept_code_blocks": st.kept,
                     "directives_replaced": st.directives_replaced, "directives_marked": st.directives_marked,
                     "names_redacted": st.redacted})
    manifest = {
        "repo": repo,
        "commit": commit,
        "tree_sha256": tree_sha256,
        "made_by": "benchmark/claims_r5/make_docs.py",
        "rules": ("Documentation only: README at the root, files under docs/ or doc/ (.md .rst .txt .tex; notebook "
                  "markdown cells), and docstrings of Python and Julia sources (signature line and docstring, no "
                  "bodies). Other languages: no docstrings extracted. Code blocks that define code are replaced by "
                  f"'{MARKER}'. Test, example and benchmark paths are excluded. A few names the repository may not "
                  f"contain are replaced by '{REDACTED}'."),
        "docstring_languages": ["Julia", "Python"],
        "cap_bytes": CAP_BYTES,
        "priority": "tier 0 README, 1 docs index/getting-started pages (at most 2 directories below docs/ or doc/), "
                    "2 pages whose path matches time/integrat/stepper/runge/ode/solver, 3 pages whose headings match "
                    "them, 4 docstring files whose source path, a qualified name or a docstring matches them, 5 other "
                    "pages, 6 other docstring files; then path; greedy fit",
        "files": rows,
        "total_bytes": sum(r["bytes"] for r in rows),
        "dropped_for_cap": dropped,
        "excluded_counts": dict(sorted(reasons.items())),
        "python_unparsed": unparsed,
    }
    (out_dir / "MANIFEST.json").write_text(json.dumps(manifest, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
                                           encoding="utf-8")
    return manifest


# ------------------------------------------------------------------------------------------------- driver

ROW = re.compile(r"^\| (\d+) \| (\S+/\S+) \| ([0-9a-f]{40}) \| ([0-9a-f]{64}) \| \d+ \| \d+ \| (in-scope|compiled-only) \|$")


def repos_table():
    rows = [m.groups() for ln in REPOS_MD.read_text(encoding="utf-8").splitlines() if (m := ROW.match(ln))]
    return [{"repo": r[1], "commit": r[2], "tree_sha256": r[3], "class": r[4]} for r in rows]


def bundle_dir_name(repo: str) -> str:
    return repo.replace("/", "__")


def _population():
    spec = importlib.util.spec_from_file_location("population_r1", POPULATION_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_repo(clones: str, row: dict):
    """-> (files, None) or (None, refusal reason). All tracked files with a D1 extension, via population.read_archive."""
    pop = _population()
    exts = set(README_EXTS) | set(DOC_EXTS) | {NOTEBOOK_EXT} | set(SOURCE_EXTS)
    h, files, _skipped, _n = pop.read_archive(clones, row["repo"], row["commit"], exts, MAX_FILE_BYTES)
    if h != row["tree_sha256"]:
        return None, f"tree sha256 {h} != REPOS.md {row['tree_sha256']}"
    return files, None


def _no_network(*a, **k):
    raise RuntimeError("make_docs.py: network access refused")


DEV_OUT_DEFAULT = ROOT / "benchmark/claims_r5/dev/docs"
DEV_LABEL = ("DEV ONLY: a development bundle for a dry run of the writer driver; this repository is not one of the 26 "
             "of REPOS.md and is not part of the round-5 population")


def build_dev(clones: str, repo: str, commit: str, out_root: Path) -> dict:
    """A dev bundle (same rules) for a repository that is NOT in REPOS.md, at a given commit; MANIFEST.json says
    so in 'dev'. Refuses a population repository (those are built only from their REPOS.md rows)."""
    if repo in {r["repo"] for r in repos_table()}:
        raise SystemExit(f"{repo} is a population repository (REPOS.md); a dev bundle is only for other repositories")
    pop = _population()
    exts = set(README_EXTS) | set(DOC_EXTS) | {NOTEBOOK_EXT} | set(SOURCE_EXTS)
    h, files, _skipped, _n = pop.read_archive(clones, repo, commit, exts, MAX_FILE_BYTES)
    out = out_root / bundle_dir_name(repo)
    man = build_bundle(repo, commit, h, files, out)
    man["dev"] = DEV_LABEL
    (out / "MANIFEST.json").write_text(json.dumps(man, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
                                       encoding="utf-8")
    return man


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clones", required=True)
    ap.add_argument("--repo", action="append")
    ap.add_argument("--out", default=None)
    ap.add_argument("--dev", nargs=2, metavar=("OWNER/NAME", "COMMIT"),
                    help="build a dev bundle for a repository not in REPOS.md (default out: benchmark/claims_r5/dev/docs)")
    a = ap.parse_args(argv)
    socket.socket = _no_network
    socket.create_connection = _no_network
    if a.dev:
        man = build_dev(a.clones, a.dev[0], a.dev[1], Path(a.out or DEV_OUT_DEFAULT))
        print(f"DEV {man['repo']} at {man['commit']}: {man['total_bytes']} bytes, {len(man['files'])} files, "
              f"{sum(f['stripped_blocks'] for f in man['files'])} stripped, {len(man['dropped_for_cap'])} dropped")
        return 0
    a.out = a.out or str(OUT_DEFAULT)
    table = repos_table()
    if len(table) != 26:
        raise SystemExit(f"REPOS.md lists {len(table)} repositories, expected 26")
    if a.repo:
        unknown = set(a.repo) - {r["repo"] for r in table}
        if unknown:
            raise SystemExit(f"not in REPOS.md: {sorted(unknown)}")
        table = [r for r in table if r["repo"] in a.repo]
    refused = 0
    for row in table:
        files, why = read_repo(a.clones, row)
        if files is None:
            print(f"REFUSED {row['repo']}: {why}")
            refused += 1
            continue
        man = build_bundle(row["repo"], row["commit"], row["tree_sha256"], files,
                           Path(a.out) / bundle_dir_name(row["repo"]))
        print(f"{row['repo']}: {man['total_bytes']} bytes, {len(man['files'])} files, "
              f"{sum(f['stripped_blocks'] for f in man['files'])} stripped, "
              f"{len(man['dropped_for_cap'])} dropped for cap")
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())
