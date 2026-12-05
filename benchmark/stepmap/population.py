"""Round 3, s13.2: the population of step maps (benchmark/ARTIFACT_PREREG.md s13.2), enumerated mechanically.

Usage (from the repository root, Python 3.12 as pinned by uv):
    uv run python benchmark/stepmap/population.py --clones DIR --julia BIN --out benchmark/stepmap/population.json
    uv run python benchmark/stepmap/population.py --clones DIR --hash-archives benchmark/stepmap/population_archives.json
The first form writes population.json and population.md (next to it). The second form writes only the input pin
(the tree sha256 of each repository, R1); it is run once, before the population run, and committed with the
script.

What a step map is here (s13.1): Phi_h(t, y; f) -> y_next, called through the repository's own public API with the
right-hand side f supplied by us. This script lists the CANDIDATES: code that may be such a map. Over-inclusion is
intended (the probe rejects or marks UNKNOWN); nothing that matches is dropped: every match is listed, in scope or
excluded with a named reason, and every match that is not public is listed apart with its reason.

RULES (every one is applied by code below; no judgement is made at run time)

R1 INPUTS. (a) benchmark/artifact_harvest/source_list.json (population v2, s1.1): the 30 repositories and their
   record commits. (b) For each repository, the tracked files at that commit, read from a local clone with
   `git ls-tree -r <commit>` and `git cat-file --batch` (every tracked file, as the grep rule's file set says; NOT
   `git archive`, which drops files marked export-ignore in .gitattributes: simpeg/discretize exports 62 of its 221
   tracked files). The TREE SHA256 is the sha256 of the lines "<mode> <sha256 of the file bytes> <path>\n" over
   every tracked file sorted by path (UTF-8 bytes), followed by "<mode> submodule <id> <path>\n" per submodule; it
   must equal the value in benchmark/stepmap/population_archives.json, else the run stops. Submodules are not
   followed; symbolic links are listed under "skipped_files", not read. (c) benchmark/artifact_harvest/grep_rule.json
   (s1.2): its file extensions, its size skip rule and its T pattern are read from the file. (d) The parsers: Python's
   ast of the interpreter running this script (must be 3.12) and Julia's own parser (Meta.parseall) of the Julia
   binary given by --julia (must report "julia version 1.13.4", the sha256-pinned tarball of exec_r2's env.sh), via
   benchmark/stepmap/population_jl.jl. NO NETWORK: before any input is read, socket.socket is replaced by a function
   that raises; git and Julia are local processes that read only the clone and stdin.

R2 REPOSITORIES ADDED BY THE GREP RULE. grep_rule.json (version 1) defines its file set as the tracked files of the
   repositories of source_list.json at their commit_sha, and has no step that adds a repository. Mechanically: the
   script checks that grep_rule.json["files"]["set"] names source_list.json and that the version is 1; the set of
   added repositories is then empty, and the output says so ("repositories_added_by_grep_rule": []).

R3 FILES. Every tracked file whose extension (case-insensitive) is in grep_rule.json's extension list, plus
   .pxd. A file larger than grep_rule.json's 2,000,000 bytes is not read; it is listed under "skipped_files". Text
   is decoded as UTF-8 (a leading byte-order mark removed, as Python's own import does), else Latin-1. Language
   by extension: .py Python; .jl Julia; .pyx/.pxd Cython; .c .h C; .cc .cpp .cxx .c++ .hh .hpp .hxx C++; .cu CUDA;
   .f .for .f77 .f90 .f95 .f03 .f08 Fortran.

R4 DEFINITIONS. Python: every FunctionDef / AsyncFunctionDef in the ast, at module level, in a class body (classes
   nested in classes included), or under if/try/with/for/while at those levels; a def inside a function body is
   NESTED. Julia: every named function definition the parser returns (`function f(...)`, `f(...) = ...`, qualified
   `Base.f(...)`, functors `(x::T)(...)`), at any level outside a function body; inside one it is NESTED. A file
   that does not parse is read by the fallback regexes FALLBACK_PY / FALLBACK_JL (def lines only) and each def
   found that meets NAME is listed as a candidate excluded "source does not parse". Compiled-language and Cython
   files are not parsed: COMPILED_C / COMPILED_FORTRAN / COMPILED_CYTHON find definition lines by regex.

R5 CANDIDATE (Python and Julia) = PUBLIC and NAME and F, where
   NAME: the function name (last component, a trailing '!' removed) matches STEP_NAME or grep_rule.json's T
   pattern; or (Python) an enclosing class name, or (Julia) the type of any argument or the functor type, matches
   STEPPER_TYPE or the T pattern.
   F (calls its f argument, or takes a right-hand side or a problem object holding one): at least one of
     F-argument     the body calls one of the function's own parameters directly, p(...) (self/cls excluded);
     F-object       the body calls p.a....z(...) with p a parameter other than self/cls and z matching RHS_ATTR;
     F-instance     (Python) the body calls self.a....z(...) or cls.a....z(...) with z matching RHS_ATTR;
     F-local        the body calls a bare name matching RHS_ATTR that the body itself binds (assignment, for,
                    with, import, @unpack and destructuring included), or calls q.a....z(...) with z matching
                    RHS_ATTR and q such a locally bound name (e.g. `@unpack prob = integrator.sol; prob.f(...)`);
     F-delegate     the body passes one of its own parameters (self included; implicitly in self.m(...) and
                    p.m(...)) to a call whose callee's simple name (bare name, or last attribute) is the simple name
                    of a definition of the same repository and language that has a usable F item (any kind but
                    F-repository and Python F-global); computed for every definition, NAME or not, and repeated to
                    a fixpoint, so a step that hands its stages to helpers (helper(integrator, ...)) is found
                    (Julia functors have no simple name and are not delegation targets);
     F-global       the body calls a bare name matching RHS_ATTR that is neither a parameter nor bound in the body;
     F-signature    a parameter (self/cls excluded) is named by RHS_PARAM (taken but maybe only passed on).
   PUBLIC (Python): not NESTED; the def name does not start with '_' unless it is a dunder (__x__); no enclosing
   class name starts with '_'; and the module is public (no path component starts with '_', __init__ and
   __main__ excepted) OR the top-level name (function or outermost class) is imported from that module by a public
   module of the same repository (`from <it> import <name>` or `import *`; relative and absolute imports resolved to
   repository files as in R7). PUBLIC (Julia): not NESTED and the last name component (or the functor type) does
   not start with '_'. Whether a Julia name is exported is recorded ("exported"), not required: every top-level
   name of a package is reachable as Package.name.
   A definition with NAME and F that is not PUBLIC is listed under "not_public" with its reason, not dropped.

R6 COMPILED-LANGUAGE CANDIDATES: a definition line found by COMPILED_C or COMPILED_FORTRAN whose name meets NAME's
   function-name part. Call structure is not read (not parsed); each is listed and excluded by rule.

R7 RESOLVING A PYTHON IMPORT to repository files: a relative import from directory D with level k resolves to
   parent^(k-1)(D)/<dotted path>; an absolute import `a.b.c` resolves to every repository file whose path ends with
   a/b/c.<ext> or a/b/c/__init__.py (any directory prefix). Used for re-exports (R5) and for compiled extensions
   (R8, 4th reason).

R8 EXCLUSIONS BY RULE (a candidate keeps every reason that applies; "primary" is the first in this order):
   1. "compiled language": the candidate is in a C, C++, CUDA or Fortran file (R6). Out under s13 as
      preregistered (not executable on this machine); counted, never probed.
   2. "needs network or GPU": the candidate's file imports a module in NETWORK_MODULES or GPU_MODULES (Python: the
      dotted module name or a dotted prefix of it; Julia: the first component of a using/import).
   3. "API cannot take a user f": every F item of the candidate is F-repository: an F-instance call whose
      attribute (chain of length 1) is a method defined, not abstract, in the candidate's class or a repository
      class it inherits from by name (repository-wide, all classes of that simple name), or a Python F-global call
      (a module-level function: replacing it is not an API). Abstract = the body (docstring aside) is only pass,
      `...`, or raise NotImplementedError, or the def is decorated abstractmethod; an abstract target makes the
      item F-override (in scope: subclass and define it).
   4. "arithmetic in a compiled extension": Cython files (.pyx, .pxd; their def/cpdef/cdef definitions are listed
      by COMPILED_CYTHON with NAME); a Python candidate whose body calls a name imported from, or an attribute of an
      alias of, a module that resolves (R7) to a repository source file with a compiled extension's suffix
      (COMPILED_EXT_SUFFIXES) at the same dotted path; a Julia candidate whose body contains ccall or @ccall. Only
      the candidate's own body is read: compiled arithmetic two calls away is not seen here (the probe sees it).
   5. "source does not parse": found by the fallback regexes of R4 (listed so nothing matching is lost).

R9 RECORDED PER CANDIDATE: repo, path, line, qualified name, language, kind, public reason, NAME evidence, F
   evidence (kind, callee text, line), step evidence (parameters matching STEP_PARAM; recorded, not required),
   adapter kind and a call recipe (how to call it with our f, from the first in-scope F item in the order
   argument, object, instance, override, delegate, local, global-julia, signature), the declared contract with the
   line that decides it, the exclusion reasons and the in-scope flag (no exclusion reason).

R10 CONTRACT (state | increment | undeclared), from the docstring only (Python: the def's docstring; Julia: the
   string attached by @doc). Each docstring line, in order, is tested against CONTRACT_STATE and CONTRACT_INCREMENT;
   after a line matching RETURNS_HEADER (numpydoc/Google "Returns"), the first non-empty line within the next 12
   that is not an underline (---) is also tested against RETURNS_STATE / RETURNS_INCREMENT. If only state lines
   match: 'state'; only increment lines: 'increment'; none: 'undeclared'; both: 'undeclared' with the note
   'conflict' and both lines. The deciding line is the first matching one, located in the source file as
   the nearest line at or before the def (Julia) or inside the def (Python) whose stripped text equals it.

R11 DETERMINISM. No time stamps, no absolute paths, no environment values in the output; every list is sorted;
   JSON with sorted keys, indent 1, ASCII only, newline at end. tests/test_stepmap_population.py reruns this script
   on the pinned inputs (when the clones and the Julia binary are present) and compares the bytes.

R12 LIMITS (what is not decided mechanically here, stated so nothing is hidden): (a) NAME is a name test; a step
   map with a name and types outside STEP_NAME / STEPPER_TYPE / T is not found. (b) F reads one body plus the
   delegation fixpoint; a right-hand side reached only through a Julia generic function whose name is not RHS_ATTR
   (user methods added by dispatch), or through Python attributes set elsewhere and called under a non-RHS_ATTR
   name, is not seen. (c) Compiled-language candidates are found by line regexes, not parsed: their count is a
   rule count, not a count of step maps. (d) The contract is 'undeclared' unless the docstring says it in the words
   of the patterns; code is not read for it (the probe's contract check, s13.3, needs the declared value). (e)
   Publicness in Python follows naming and re-export conventions; __all__ is not read.
"""
import argparse
import ast
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import threading
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SOURCE_LIST = os.path.join(ROOT, "benchmark/artifact_harvest/source_list.json")
GREP_RULE = os.path.join(ROOT, "benchmark/artifact_harvest/grep_rule.json")
ARCHIVES = os.path.join(HERE, "population_archives.json")
JL_HELPER = os.path.join(HERE, "population_jl.jl")
PYTHON_VERSION = (3, 12)
JULIA_VERSION = "julia version 1.13.4"

# ---- patterns (fixed before the run; listed in the output) ----
STEP_NAME = (r"(?i)(step|advance|integrat|march|evolve|propagat|timeloop|time_loop|update|solve|runge|kutta|euler"
             r"|heun|midpoint|leapfrog|leap_frog|ssp|ralston|adams|bashforth|bdf|tvd|stepper|forward|perform"
             r"|rk_?\d|^rk$|^rk_|_rk$|_rk_|stage)")
STEPPER_TYPE = (r"(?i)(integrat|stepper|timestep|time_step|runge|kutta|rk_?\d|^rk|ssp|euler|heun|solver|scheme"
                r"|propagat|march|evolv|tableau|butcher|explicit|ode|algorithm|method|cache)")
RHS_ATTR = (r"(?i)^(f|fun|func|function|fcn|fn|rhs|l|ode|odefun|odefunc|right_?hand_?side|explicit_?rhs"
            r"|implicit_?rhs|\w*_rhs\w*|rhs_\w+|\w*rhs|d[uyqx]_?dt|deriv\w*|\w+_deriv\w*|tendenc\w*|\w+_tendenc\w*"
            r"|residual\w*|\w+_residual|operator|\w+_operator|f_?exp\w*|f_?imp\w*|f\d|f_\w+|t_?exp|t_?lim|t_?imp"
            r"|semi_?discret\w*|explicitrhs|implicitrhs)!?$")
RHS_PARAM = (r"(?i)^(f|fun|func|function|fcn|rhs|ode|odefun|odefunc|\w*rhs\w*|right_?hand_?side|d[uyq]_?dt"
             r"|deriv\w*|tendenc\w*|residual\w*|operator|f_?exp\w*|f_?imp\w*|t_?exp|t_?imp|t_?lim)!?$")
STEP_PARAM = r"(?i)^(dt|h|tau|delta_?t|deltat|time_?step|timestep|step_?size|dtime|ht|δt|Δt|dt_\w+)$"
CONTRACT_STATE = (r"(?i)\breturns?\b[^.]*\b(new|next|updated|advanced)\b[^.]*\b(state|solution|values?|vector|field"
                  r"|u|y|q)\b|\breturns?\b[^.]*\b(state|solution)\b[^.]*\bat\b[^.]*(t ?\+ ?(dt|h)|next|new|end)"
                  r"|\b(state|solution|u|y)\b[^.]*\b(updated|overwritten|advanced|modified) in[- ]place\b")
CONTRACT_INCREMENT = (r"(?i)\breturns?\b[^.]*\b(increment|delta|change|update)\b|\bincrement\b[^.]*\breturn"
                      r"|\b(returns?|output)\b[^.]*\b(du|dy|dq)\b")
RETURNS_HEADER = r"^\s*(returns?|return value|yields?)\s*:?\s*$"
RETURNS_STATE = r"(?i)\b(new|next|updated|advanced)\b|\b(u|y|q)_?(new|next|np1|1)\b|\b(u|y)\(t ?\+ ?(dt|h)\)"
RETURNS_INCREMENT = r"(?i)\b(increment|delta|change)\b|\b(du|dy|dq)\b"
NETWORK_MODULES = {"python": ["requests", "urllib.request", "urllib2", "urllib3", "http.client", "httplib",
                              "socket", "zmq", "aiohttp", "httpx", "ftplib", "paramiko", "websocket", "websockets",
                              "boto3", "botocore", "smtplib"],
                   "julia": ["HTTP", "Downloads", "Sockets", "LibCURL"]}
GPU_MODULES = {"python": ["cupy", "pycuda", "pyopencl", "numba.cuda", "torch.cuda", "cuda"],
               "julia": ["CUDA", "AMDGPU", "Metal", "oneAPI", "CUDAKernels", "ROCKernels", "MetalKernels"]}
COMPILED_EXT_SUFFIXES = [".pyx", ".pxd", ".c", ".cc", ".cpp", ".cxx", ".f", ".f90", ".cu"]
FALLBACK_PY = r"^(\s*)(?:async\s+)?def\s+([A-Za-z_]\w*)\s*\("
FALLBACK_PY_CLASS = r"^(\s*)class\s+([A-Za-z_]\w*)"
FALLBACK_JL = r"^\s*(?:@\w+\s+)*(?:function\s+([A-Za-z_][\w.!]*)\s*[({]|([A-Za-z_][\w.!]*)\s*\([^=]*\)\s*(?:where\s.*)?=(?!=))"
COMPILED_C = (r"^\s*(?!(?:if|for|while|switch|return|else|do|case|sizeof|delete|new|throw|using|typedef|define)\b)"
              r"(?:template\s*<[^;]*>\s*)?(?:[A-Za-z_][\w:<>,\s\*&]*?[\s\*&]+|(?=[A-Za-z_]\w*::))"
              r"((?:[A-Za-z_]\w*::)*~?[A-Za-z_]\w*)\s*\([^;]*$")
COMPILED_FORTRAN = (r"(?i)^\s*(?:(?:pure|elemental|recursive|impure|module)\s+)*(?:[\w()*=,\s]+?\s+)?"
                    r"(subroutine|function)\s+([A-Za-z_]\w*)\s*(\(|$)")
COMPILED_CYTHON = r"^(\s*)(?:cpdef|cdef|def)\s+(?:[\w\[\]\*,\s]+?\s+)?([A-Za-z_]\w*)\s*\("

LANG_BY_EXT = {".py": "python", ".jl": "julia", ".pyx": "cython", ".pxd": "cython", ".c": "c", ".h": "c",
               ".cc": "c++", ".cpp": "c++", ".cxx": "c++", ".c++": "c++", ".hh": "c++", ".hpp": "c++",
               ".hxx": "c++", ".cu": "cuda", ".f": "fortran", ".for": "fortran", ".f77": "fortran",
               ".f90": "fortran", ".f95": "fortran", ".f03": "fortran", ".f08": "fortran"}
REASONS = ["compiled language", "needs network or GPU", "API cannot take a user f",
           "arithmetic in a compiled extension", "source does not parse"]
ADAPTER_ORDER = ["argument", "object", "instance", "override", "delegate", "local", "global-julia",
                 "signature"]


def _no_network(*a, **k):
    raise RuntimeError("population.py: network access refused (R1)")


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def repo_dir(full_name):
    return full_name.replace("/", "__")


def read_archive(clones, full_name, commit, exts, max_bytes):
    """Return (tree sha256 (R1), {path: bytes} of files with listed extensions, skipped list, tracked files)."""
    git = ["git", "-C", os.path.join(clones, repo_dir(full_name))]
    out = subprocess.run(git + ["ls-tree", "-r", "-z", "--full-tree", commit], capture_output=True,
                         check=True).stdout
    entries = []
    for rec in out.split(b"\0"):
        if not rec:
            continue
        meta, path = rec.split(b"\t", 1)
        mode, typ, oid = meta.split(b" ")
        entries.append((path.decode("utf-8", "surrogateescape"), mode.decode(), typ.decode(), oid.decode()))
    entries.sort(key=lambda e: e[0].encode("utf-8", "surrogateescape"))
    blobs = [e for e in entries if e[2] == "blob"]
    p = subprocess.Popen(git + ["cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def feed():
        p.stdin.write(b"".join(e[3].encode() + b"\n" for e in blobs))
        p.stdin.close()
    feeder = threading.Thread(target=feed)
    feeder.start()
    man = hashlib.sha256()
    files, skipped = {}, []
    for path, mode, typ, oid in blobs:
        hdr = p.stdout.readline().split()
        if hdr[0].decode() != oid or hdr[1] != b"blob":
            raise SystemExit("git cat-file returned %r for %s" % (hdr, path))
        size = int(hdr[2])
        data = p.stdout.read(size)
        p.stdout.read(1)
        man.update(("%s %s %s\n" % (mode, sha256(data), path)).encode("utf-8", "surrogateescape"))
        ext = os.path.splitext(path)[1].lower()
        if ext not in exts:
            continue
        if mode == "120000":
            skipped.append({"path": path, "bytes": size, "reason": "symbolic link"})
            continue
        if size > max_bytes:
            skipped.append({"path": path, "bytes": size, "reason": "larger than the grep rule's limit"})
            continue
        files[path] = data
    feeder.join()
    if p.wait() != 0:
        raise SystemExit("git cat-file failed for %s" % full_name)
    for path, mode, typ, oid in entries:
        if typ == "commit":
            man.update(("%s submodule %s %s\n" % (mode, oid, path)).encode("utf-8", "surrogateescape"))
    return man.hexdigest(), files, skipped, len(blobs)


def decode(b):
    try:
        return b.decode("utf-8-sig")
    except UnicodeDecodeError:
        return b.decode("latin-1")


def last_name(name):
    return name.split(".")[-1].rstrip("!")


def strip_type(t):
    t = re.sub(r"\{.*\}", "", t or "")
    return t.split(".")[-1].strip()


# ---------------------------------------------------------------- contract (R10)

def contract_of(doc):
    """-> (contract, deciding docstring line text or None, note or None)."""
    if not doc:
        return "undeclared", None, None
    lines = doc.split("\n")
    st, inc = [], []
    for i, ln in enumerate(lines):
        if re.search(CONTRACT_STATE, ln):
            st.append(ln)
        if re.search(CONTRACT_INCREMENT, ln):
            inc.append(ln)
        if re.match(RETURNS_HEADER, ln, re.I):
            for ln2 in lines[i + 1:i + 13]:
                s = ln2.strip()
                if not s or set(s) <= set("-=~"):
                    continue
                if re.search(RETURNS_STATE, ln2):
                    st.append(ln2)
                if re.search(RETURNS_INCREMENT, ln2):
                    inc.append(ln2)
                break
    if st and inc:
        return "undeclared", None, "conflict: state line %r, increment line %r" % (st[0].strip(), inc[0].strip())
    if st:
        return "state", st[0], None
    if inc:
        return "increment", inc[0], None
    return "undeclared", None, None


def locate(src_lines, text, lo, hi, backwards):
    s = text.strip()
    rng = range(hi, lo - 1, -1) if backwards else range(lo, hi + 1)
    for i in rng:
        if 1 <= i <= len(src_lines) and src_lines[i - 1].strip() == s:
            return i
    for i in rng:  # a docstring's first line shares its line with the quotes
        if 1 <= i <= len(src_lines) and s and s in src_lines[i - 1]:
            return i
    return None


# ---------------------------------------------------------------- Python

def py_private_module(path):
    for c in os.path.splitext(path)[0].split("/"):
        if c.startswith("_") and c not in ("__init__", "__main__"):
            return True
    return False


def resolve_import(path, module, level, all_paths_by_suffix, all_paths):
    """Repository paths (any extension) a Python import resolves to (R7); returns list of path stems
    (path without extension, '/__init__' removed)."""
    if level:
        d = os.path.dirname(path).split("/") if os.path.dirname(path) else []
        if level - 1 > len(d):
            return []
        d = d[:len(d) - (level - 1)]
        stem = "/".join(d + (module.split(".") if module else []))
        return [stem] if stem in all_paths else []
    if not module:
        return []
    suf = "/".join(module.split("."))
    return sorted(all_paths_by_suffix.get(suf, []))


def is_abstract(fn):
    for d in fn.decorator_list:
        t = d.attr if isinstance(d, ast.Attribute) else getattr(d, "id", "")
        if t == "abstractmethod":
            return True
    body = fn.body
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) \
            and isinstance(body[0].value.value, str):
        body = body[1:]
    if not body:
        return True
    for s in body:
        if isinstance(s, ast.Pass):
            continue
        if isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and s.value.value is Ellipsis:
            continue
        if isinstance(s, ast.Raise) and s.exc is not None:
            e = s.exc.func if isinstance(s.exc, ast.Call) else s.exc
            if getattr(e, "id", None) == "NotImplementedError":
                continue
        return False
    return True


def attr_chain(node):
    chain = []
    while isinstance(node, ast.Attribute):
        chain.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        return node.id, list(reversed(chain))
    return None, []


def bound_names(fn):
    out = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            out.add(n.id)
        elif isinstance(n, ast.alias):
            out.add((n.asname or n.name).split(".")[0])
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n is not fn:
            out.add(n.name)
    return out


class PyFile:
    def __init__(self, repo, path, text):
        self.repo, self.path, self.text = repo, path, text
        self.lines = text.split("\n")
        self.tree = None
        self.error = None
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                self.tree = ast.parse(text, filename=path)
        except (SyntaxError, ValueError) as e:
            self.error = "%s: %s" % (type(e).__name__, str(e).split("\n")[0])
        self.imports = []  # (module, level, names list or None for `import x`, asname map)

    def walk_imports(self):
        out = []
        if self.tree is None:
            return out
        for n in ast.walk(self.tree):
            if isinstance(n, ast.ImportFrom):
                out.append(("from", n.module or "", n.level, [(a.name, a.asname or a.name) for a in n.names]))
            elif isinstance(n, ast.Import):
                for a in n.names:
                    out.append(("import", a.name, 0, [(a.name, a.asname or a.name.split(".")[0])]))
        return out

    def defs(self):
        """Yield (fn node, enclosing class names list, nested flag)."""
        out = []

        def visit(body, classes, nested):
            for s in body:
                if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    out.append((s, classes, nested))
                    visit(s.body, classes, True)
                elif isinstance(s, ast.ClassDef):
                    visit(s.body, classes + [s.name], nested)
                elif isinstance(s, (ast.If, ast.Try, ast.With, ast.For, ast.While, ast.AsyncWith, ast.AsyncFor)):
                    for fld in ("body", "orelse", "finalbody"):
                        visit(getattr(s, fld, []) or [], classes, nested)
                    for h in getattr(s, "handlers", []) or []:
                        visit(h.body, classes, nested)
                elif hasattr(ast, "TryStar") and isinstance(s, ast.TryStar):
                    visit(s.body, classes, nested)
        if self.tree is not None:
            visit(self.tree.body, [], False)
        return out


def module_imports_text(pf):
    mods = []
    for kind, mod, level, names in pf.walk_imports():
        if level:
            continue
        if kind == "from":
            mods.append(mod)
            mods.extend(mod + "." + n for n, _ in names)
        else:
            mods.extend(n for n, _ in names)
    return mods


def matches_module(mods, listed):
    hits = set()
    for m in mods:
        for l in listed:
            if m == l or m.startswith(l + "."):
                hits.add(l)
    return sorted(hits)


def analyse_python_repo(repo, pyfiles, all_paths, compiled_stems, tpat):
    """-> (candidates, not_public, unparsed_files)"""
    all_stems = set()
    by_suffix = {}
    for p in all_paths:
        stem = os.path.splitext(p)[0]
        if stem.endswith("/__init__"):
            stem = stem[:-len("/__init__")]
        all_stems.add(stem)
        parts = stem.split("/")
        for i in range(len(parts)):
            by_suffix.setdefault("/".join(parts[i:]), set()).add(stem)

    # repository-wide class index: simple name -> list of (methods {name: abstract}, base simple names)
    classes = {}
    for pf in pyfiles:
        if pf.tree is None:
            continue
        for n in ast.walk(pf.tree):
            if isinstance(n, ast.ClassDef):
                meths = {}
                for s in n.body:
                    if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        meths[s.name] = is_abstract(s)
                bases = []
                for b in n.bases:
                    if isinstance(b, ast.Name):
                        bases.append(b.id)
                    elif isinstance(b, ast.Attribute):
                        bases.append(b.attr)
                classes.setdefault(n.name, []).append((meths, bases))

    def method_kind(cls, attr):
        seen, frontier = set(), [cls]
        while frontier:
            nxt = []
            for c in frontier:
                if c in seen:
                    continue
                seen.add(c)
                found = [m[attr] for m, _ in classes.get(c, []) if attr in m]
                if found:
                    return "override" if all(found) else "repository"
                for _, bases in classes.get(c, []):
                    nxt.extend(bases)
            frontier = sorted(set(nxt))
        return None

    # re-exports: (stem, name) imported by a public module
    reexported = set()
    star_from = set()
    for pf in pyfiles:
        if py_private_module(pf.path):
            continue
        for kind, mod, level, names in pf.walk_imports():
            if kind != "from":
                continue
            for stem in resolve_import(pf.path, mod, level, by_suffix, all_stems):
                for n, _ in names:
                    if n == "*":
                        star_from.add(stem)
                    else:
                        reexported.add((stem, n))
                        # `from pkg import _mod` makes module _mod reachable
                        reexported.add((stem + "/" + n, "*"))

    cands, not_public, unparsed, pendings = [], [], [], []
    for pf in pyfiles:
        stem = os.path.splitext(pf.path)[0]
        if stem.endswith("/__init__"):
            stem = stem[:-len("/__init__")]
        if pf.tree is None:
            unparsed.append({"repo": repo, "path": pf.path, "language": "python", "error": pf.error})
            cands.extend(fallback_python(repo, pf, tpat))
            continue
        imports = pf.walk_imports()
        mods = module_imports_text(pf)
        netgpu = matches_module(mods, NETWORK_MODULES["python"] + GPU_MODULES["python"])
        # names bound to compiled-extension modules
        comp_names, comp_aliases = set(), set()
        for kind, mod, level, names in imports:
            if kind == "from":
                stems = resolve_import(pf.path, mod, level, by_suffix, all_stems)
                if any(s in compiled_stems for s in stems):
                    comp_names.update(a for _, a in names)
                for n, a in names:  # from pkg import compiled_mod
                    sub = resolve_import(pf.path, (mod + "." if mod else "") + n, level, by_suffix, all_stems)
                    if any(s in compiled_stems for s in sub):
                        comp_aliases.add(a)
            else:
                for n, a in names:
                    if any(s in compiled_stems for s in resolve_import(pf.path, n, 0, by_suffix, all_stems)):
                        comp_aliases.add(a)
        mod_private = py_private_module(pf.path)
        for fn, cls_chain, nested in pf.defs():
            pendings.append(python_pending(repo, pf, fn, cls_chain, nested, stem, mod_private, reexported,
                                           star_from, method_kind, comp_names, comp_aliases, netgpu, tpat))
    resolve_delegates(pendings)
    finalize(pendings, cands, not_public)
    return cands, not_public, unparsed


def python_pending(repo, pf, fn, cls_chain, nested, stem, mod_private, reexported, star_from, method_kind,
                   comp_names, comp_aliases, netgpu, tpat):
    name = fn.name
    ev_name = []
    if re.search(STEP_NAME, name):
        ev_name.append("name~STEP_NAME")
    if re.search(tpat, name, re.I):
        ev_name.append("name~T")
    for c in cls_chain:
        if re.search(STEPPER_TYPE, c):
            ev_name.append("class %s~STEPPER_TYPE" % c)
        if re.search(tpat, c, re.I):
            ev_name.append("class %s~T" % c)
    a = fn.args
    params = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
    if a.vararg:
        params.append(a.vararg.arg)
    if a.kwarg:
        params.append(a.kwarg.arg)
    is_static = any(getattr(d, "id", None) == "staticmethod" for d in fn.decorator_list)
    selfname = None
    if cls_chain and params and not is_static and params[0] in ("self", "cls"):
        selfname = params[0]
    plain = [p for p in params if p not in ("self", "cls")]
    passable = set(plain) | ({selfname} if selfname else set())
    bound = bound_names(fn) - set(params)
    ev_f, deleg, uses_comp = [], [], []
    for n in ast.walk(fn):
        if not isinstance(n, ast.Call):
            continue
        argnames = set()
        for x in list(n.args) + [k.value for k in n.keywords]:
            if isinstance(x, ast.Starred):
                x = x.value
            r, _ = attr_chain(x) if isinstance(x, ast.Attribute) else (getattr(x, "id", None), [])
            if r is not None:
                argnames.add(r)
        passes = bool(argnames & passable)
        fnode = n.func
        if isinstance(fnode, ast.Name):
            nm = fnode.id
            if nm in comp_names:
                uses_comp.append("%s (line %d)" % (nm, n.lineno))
            if nm in plain:
                ev_f.append(("argument", nm, n.lineno))
                continue
            if re.match(RHS_ATTR, nm):
                ev_f.append(("local" if nm in bound else "global", nm, n.lineno))
            if passes:
                deleg.append((nm, nm, n.lineno))
        elif isinstance(fnode, ast.Attribute):
            root, chain = attr_chain(fnode)
            if root is None:
                continue
            if root in comp_aliases:
                uses_comp.append("%s.%s (line %d)" % (root, ".".join(chain), n.lineno))
            txt = root + "." + ".".join(chain)
            if passes or (root in passable and len(chain) == 1):
                deleg.append((chain[-1], txt, n.lineno))
            if not re.match(RHS_ATTR, chain[-1]):
                continue
            if root == selfname:
                kind = "instance"
                if len(chain) == 1:
                    k = method_kind(cls_chain[-1], chain[0])
                    kind = {"repository": "repository", "override": "override"}.get(k, "instance")
                ev_f.append((kind, txt, n.lineno))
            elif root in plain:
                ev_f.append(("object", txt, n.lineno))
            elif root in bound:
                ev_f.append(("local", txt, n.lineno))
    for p in plain:
        if re.match(RHS_PARAM, p):
            ev_f.append(("signature", p, fn.lineno))
    reason = None
    if nested:
        reason = "nested definition"
    elif name.startswith("_") and not (name.startswith("__") and name.endswith("__")):
        reason = "name starts with '_'"
    elif any(c.startswith("_") for c in cls_chain):
        reason = "class name starts with '_'"
    elif mod_private:
        top = cls_chain[0] if cls_chain else name
        if not ((stem, top) in reexported or stem in star_from or (stem, "*") in reexported):
            reason = "private module, name not imported by a public module"

    def build(ev_f):
        qual = ".".join(cls_chain + [name])
        entry = base_entry(repo, pf.path, fn.lineno, qual, "python",
                           "method" if (cls_chain and selfname) else ("static method" if cls_chain else "function"))
        entry["name_evidence"] = sorted(set(ev_name))
        entry["f_evidence"] = [{"kind": k, "expr": e, "line": ln} for k, e, ln in ev_f]
        entry["step_evidence"] = sorted(p for p in plain if re.match(STEP_PARAM, p))
        con, cline, note = contract_of(ast.get_docstring(fn, clean=True))
        entry["contract"] = con
        entry["contract_line"] = None
        entry["contract_text"] = None
        if cline is not None:
            entry["contract_line"] = locate(pf.lines, cline, fn.lineno, fn.end_lineno or fn.lineno, False)
            entry["contract_text"] = cline.strip()
        entry["contract_note"] = note
        excl = []
        if netgpu:
            excl.append("needs network or GPU")
            entry["network_or_gpu_imports"] = netgpu
        if all(k in ("repository", "global") for k, _, _ in ev_f):
            excl.append("API cannot take a user f")
        if uses_comp:
            excl.append("arithmetic in a compiled extension")
            entry["compiled_calls"] = sorted(set(uses_comp))
        finish_entry(entry, excl, ev_f, cls_chain[-1] if cls_chain else None, selfname)
        if not reason:
            entry["public"] = "re-exported by a public module" if mod_private else "public name in public module"
        return entry

    return {"simple": name, "ev_name": ev_name, "ev_f": ev_f, "deleg": deleg, "reason": reason, "build": build}


def resolve_delegates(pendings):
    """F-delegate (R5): add ('delegate', callee text, line) for each call that passes one of the caller's own
    parameters (self included, also implicitly in self.m(...) / p.m(...)) to a name that is the simple name of a
    definition in the same repository and language having a usable F item; repeated until nothing changes."""
    def usable(evs):
        return any(k in ADAPTER_ORDER for k, _, _ in evs)
    names = {p["simple"] for p in pendings if p["simple"] and usable(p["ev_f"])}
    changed = True
    while changed:
        changed = False
        for p in pendings:
            for callee, expr, line in p["deleg"]:
                item = ("delegate", expr, line)
                if callee in names and item not in p["ev_f"]:
                    p["ev_f"].append(item)
                    changed = True
            if p["simple"] and p["simple"] not in names and usable(p["ev_f"]):
                names.add(p["simple"])
                changed = True


def finalize(pendings, cands, not_public):
    for p in pendings:
        if not p["ev_name"] or not p["ev_f"]:
            continue
        ev_f = sorted(set(p["ev_f"]), key=lambda e: (e[2], e[0], e[1]))
        e = p["build"](ev_f)
        if p["reason"]:
            e["not_public_reason"] = p["reason"]
            not_public.append(e)
        else:
            cands.append(e)


def fallback_python(repo, pf, tpat):
    out = []
    classes = []  # (indent, name)
    for i, ln in enumerate(pf.lines, 1):
        m = re.match(FALLBACK_PY_CLASS, ln)
        if m:
            ind = len(m.group(1))
            classes = [c for c in classes if c[0] < ind] + [(ind, m.group(2))]
            continue
        m = re.match(FALLBACK_PY, ln)
        if not m:
            continue
        ind, name = len(m.group(1)), m.group(2)
        classes = [c for c in classes if c[0] < ind]
        ev = []
        if re.search(STEP_NAME, name):
            ev.append("name~STEP_NAME")
        if re.search(tpat, name, re.I):
            ev.append("name~T")
        for _, c in classes:
            if re.search(STEPPER_TYPE, c):
                ev.append("class %s~STEPPER_TYPE" % c)
            if re.search(tpat, c, re.I):
                ev.append("class %s~T" % c)
        if not ev:
            continue
        e = base_entry(repo, pf.path, i, ".".join([c for _, c in classes] + [name]), "python", "regex def")
        e["name_evidence"] = sorted(set(ev))
        e["public"] = "not determined (source does not parse)"
        set_excluded(e, ["source does not parse"])
        out.append(e)
    return out


# ---------------------------------------------------------------- Julia

def run_julia(julia, frames):
    data = b"".join(b"FILE %s %s %d\n" % (r.encode(), p.encode(), len(b)) + b for r, p, b in frames) + b"END\n"
    env = {"PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "JULIA_DEPOT_PATH": "/nonexistent-depot",
           "JULIA_NUM_THREADS": "1", "JULIA_PKG_OFFLINE": "true"}
    p = subprocess.run([julia, "--startup-file=no", "--history-file=no", "-O0", JL_HELPER], input=data,
                       capture_output=True, env=env)
    if p.returncode != 0:
        raise RuntimeError("population_jl.jl failed: " + p.stderr.decode(errors="replace")[-2000:])
    return [json.loads(l) for l in p.stdout.decode("utf-8").split("\n") if l.strip()]


def analyse_julia_repo(repo, jlfiles, recs, tpat):
    texts = {p: decode(b) for p, b in jlfiles.items()}
    files = {r["path"]: r for r in recs if r["kind"] == "file"}
    exports = set()
    for r in files.values():
        exports.update(e.split(".")[-1] for e in r["exports"])
    cands, not_public, unparsed = [], [], []
    for path, r in sorted(files.items()):
        if r["error"] is not None:
            unparsed.append({"repo": repo, "path": path, "language": "julia",
                             "error": r["error"].split("\\n")[0][:300]})
            cands.extend(fallback_julia(repo, path, texts[path], tpat))
    pendings = []
    for d in recs:
        if d["kind"] != "def":
            continue
        pendings.append(julia_pending(repo, d, files, texts, exports, tpat))
    resolve_delegates(pendings)
    finalize(pendings, cands, not_public)
    return cands, not_public, unparsed


def julia_pending(repo, d, files, texts, exports, tpat):
    path = d["path"]
    name = d["name"]
    ftype = d["functor_type"]
    lname = last_name(name) if ftype is None else strip_type(ftype)
    ev_name = []
    if ftype is None:
        if re.search(STEP_NAME, lname):
            ev_name.append("name~STEP_NAME")
        if re.search(tpat, lname, re.I):
            ev_name.append("name~T")
    for a in d["args"]:
        t = strip_type(a["type"])
        if t and re.search(STEPPER_TYPE, t):
            ev_name.append("type %s~STEPPER_TYPE" % t)
        if t and re.search(tpat, t, re.I):
            ev_name.append("type %s~T" % t)
    params = [a["name"] for a in d["args"] if a["name"]]
    bound = set(d["assigned"]) - set(params)
    ev_f, deleg = [], []
    for c in d["calls"]:
        root, chain = c["root"], c["chain"]
        if root is None:
            continue
        if not chain:
            if root in params:
                ev_f.append(("argument", root, c["line"]))
                continue
            if re.match(RHS_ATTR, root):
                ev_f.append(("local" if root in bound else "global-julia", root, c["line"]))
        elif re.match(RHS_ATTR, chain[-1]):
            if root in params:
                ev_f.append(("object", c["callee"], c["line"]))
            elif root in bound:
                ev_f.append(("local", c["callee"], c["line"]))
        if set(c["argroots"]) & set(params):
            deleg.append((chain[-1] if chain else root, c["callee"], c["line"]))
    for p in params:
        if re.match(RHS_PARAM, p):
            ev_f.append(("signature", p, d["line"]))
    reason = None
    if d["nested"]:
        reason = "nested definition"
    elif lname.startswith("_"):
        reason = "name starts with '_'"

    def build(ev_f):
        e = base_entry(repo, path, d["line"], name, "julia", "functor" if ftype else "function")
        e["exported"] = lname in exports
        e["name_evidence"] = sorted(set(ev_name))
        e["f_evidence"] = [{"kind": k, "expr": x, "line": ln} for k, x, ln in ev_f]
        e["step_evidence"] = sorted(p for p in params if re.match(STEP_PARAM, p))
        e["signature_args"] = ["%s::%s" % (a["name"], a["type"]) if a["type"] else a["name"] for a in d["args"]]
        con, cline, note = contract_of(d["doc"])
        e["contract"] = con
        e["contract_line"] = None
        e["contract_text"] = None
        if cline is not None:
            src_lines = texts[path].split("\n")
            e["contract_line"] = locate(src_lines, cline, max(1, d["line"] - 400), d["line"], True)
            e["contract_text"] = cline.strip()
        e["contract_note"] = note
        mods = [i.lstrip(".") for i in files[path]["imports"]]
        firsts = sorted(set(m.split(".")[0] for m in mods))
        netgpu = sorted(set(firsts) & set(NETWORK_MODULES["julia"] + GPU_MODULES["julia"]))
        excl = []
        if netgpu:
            excl.append("needs network or GPU")
            e["network_or_gpu_imports"] = netgpu
        if d["ccall"]:
            excl.append("arithmetic in a compiled extension")
            e["compiled_calls"] = ["ccall"]
        finish_entry(e, excl, ev_f, None, None)
        if not reason:
            e["public"] = "top-level name" + (" (exported)" if e["exported"] else " (reachable as Package.name)")
        return e

    simple = None if ftype else last_name(name) + ("!" if name.endswith("!") else "")
    return {"simple": simple, "ev_name": ev_name, "ev_f": ev_f, "deleg": deleg, "reason": reason, "build": build}


def fallback_julia(repo, path, text, tpat):
    out = []
    for i, ln in enumerate(text.split("\n"), 1):
        m = re.match(FALLBACK_JL, ln)
        if not m:
            continue
        name = m.group(1) or m.group(2)
        ln_ = last_name(name)
        ev = []
        if re.search(STEP_NAME, ln_):
            ev.append("name~STEP_NAME")
        if re.search(tpat, ln_, re.I):
            ev.append("name~T")
        if not ev:
            continue
        e = base_entry(repo, path, i, name, "julia", "regex def")
        e["name_evidence"] = ev
        e["public"] = "not determined (source does not parse)"
        set_excluded(e, ["source does not parse"])
        out.append(e)
    return out


# ---------------------------------------------------------------- compiled languages

def compiled_defs(repo, path, text, lang, tpat):
    out = []
    pat = {"fortran": COMPILED_FORTRAN, "cython": COMPILED_CYTHON}.get(lang, COMPILED_C)
    for i, ln in enumerate(text.split("\n"), 1):
        s = ln.lstrip()
        if lang == "fortran":
            if s.startswith("!") or (ln[:1] in ("c", "C", "*") and os.path.splitext(path)[1].lower() in
                                     (".f", ".for", ".f77")):
                continue
            if re.match(r"(?i)\s*end\b", ln):
                continue
        elif lang in ("c", "c++", "cuda"):
            if s.startswith(("//", "/*", "*", "#")):
                continue
        elif s.startswith("#"):
            continue
        m = re.match(pat, ln)
        if not m:
            continue
        name = m.group(2) if lang in ("fortran", "cython") else m.group(1)
        short = name.split("::")[-1].lstrip("~")
        ev = []
        if re.search(STEP_NAME, short):
            ev.append("name~STEP_NAME")
        if re.search(tpat, short, re.I):
            ev.append("name~T")
        if not ev:
            continue
        e = base_entry(repo, path, i, name, lang, "regex def")
        e["name_evidence"] = ev
        set_excluded(e, ["arithmetic in a compiled extension"] if lang == "cython" else ["compiled language"])
        out.append(e)
    return out


# ---------------------------------------------------------------- entries

def base_entry(repo, path, line, qual, lang, kind):
    return {"repo": repo, "path": path, "line": line, "qualname": qual, "language": lang, "kind": kind}


def set_excluded(e, excl):
    e["exclusions"] = [r for r in REASONS if r in excl]
    e["primary_exclusion"] = e["exclusions"][0] if e["exclusions"] else None
    e["in_scope"] = not e["exclusions"]
    e.setdefault("contract", "undeclared")
    e.setdefault("adapter_kind", None)
    e.setdefault("call_recipe", None)


def finish_entry(e, excl, ev_f, cls, selfname):
    usable = [x for x in ev_f if x[0] in ADAPTER_ORDER]
    usable.sort(key=lambda x: (ADAPTER_ORDER.index(x[0]), x[2], x[1]))
    q = e["qualname"]
    tgt = ("build a %s instance, call .%s(...)" % (cls, q.split(".")[-1])) if (cls and selfname) else \
        ("call %s(...)" % q)
    if usable:
        k, x, _ = usable[0]
        e["adapter_kind"] = k
        e["call_recipe"] = {
            "argument": "%s with f passed as parameter %s" % (tgt, x),
            "object": "%s with a parameter object whose %s is f" % (tgt, x.split(".", 1)[1] if "." in x else x),
            "instance": "%s after setting %s to f (attribute or constructor argument)" % (tgt, x),
            "override": "subclass %s defining %s as f, then %s" % (cls, x.split(".")[-1], tgt),
            "local": "%s; f reaches the local name %s from a parameter or attribute (resolved by the adapter)"
                     % (tgt, x),
            "delegate": "%s; f reaches %s, a listed definition with F evidence, through a parameter" % (tgt, x),
            "global-julia": "%s with f supplied as a method of the generic function %s for a user type" % (tgt, x),
            "signature": "%s with f passed as parameter %s (only passed on in this body)" % (tgt, x),
        }[k]
    else:
        e["adapter_kind"] = "none"
        e["call_recipe"] = None
    set_excluded(e, excl)


# ---------------------------------------------------------------- main

def load_pins():
    sl_b = open(SOURCE_LIST, "rb").read()
    gr_b = open(GREP_RULE, "rb").read()
    sl, gr = json.loads(sl_b), json.loads(gr_b)
    if gr.get("version") != 1 or "source_list.json" not in gr["files"]["set"]:
        raise SystemExit("grep_rule.json is not version 1 over source_list.json; R2 does not hold")
    repos = []
    for pool in sl["pools"]:
        for r in pool["repos"]:
            repos.append({"full_name": r["full_name"], "commit": r["commit_sha"], "pool": pool["pool"],
                          "primary_language": r["language"]})
    repos.sort(key=lambda r: r["full_name"].lower())
    exts = sorted(set(e.lower() for e in gr["files"]["extensions_case_insensitive"]) | {".pxd"})
    m = re.search(r"larger than (\d+) bytes", gr["files"]["skip"])
    max_bytes = int(m.group(1))
    return sl_b, gr_b, repos, exts, max_bytes, gr["match"]["patterns"]["T"]


def hash_archives(clones, out):
    _, _, repos, exts, max_bytes, _ = load_pins()
    rows = {}
    for r in repos:
        h, _, _, n = read_archive(clones, r["full_name"], r["commit"], exts, max_bytes)
        rows[r["full_name"]] = {"commit": r["commit"], "tree_sha256": h, "tracked_files": n}
        print(r["full_name"], h, n, file=sys.stderr)
    doc = {"what": "tree sha256 (rule R1 of benchmark/stepmap/population.py: sha256 over '<mode> <sha256 of the "
                   "bytes> <path>' of every tracked file at the commit) of each repository of source_list.json, the "
                   "inputs of the population script. Written once, before the population run.",
           "git_version": subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip(),
           "archives": rows}
    with open(out, "w") as f:
        f.write(json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=True) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--clones", required=True)
    ap.add_argument("--julia")
    ap.add_argument("--out")
    ap.add_argument("--hash-archives")
    a = ap.parse_args(argv)
    socket.socket = _no_network
    socket.create_connection = _no_network
    if sys.version_info[:2] != PYTHON_VERSION:
        raise SystemExit("population.py needs Python %d.%d (pinned ast)" % PYTHON_VERSION)
    if a.hash_archives:
        hash_archives(a.clones, a.hash_archives)
        return
    jv = subprocess.run([a.julia, "--version"], capture_output=True, text=True).stdout.strip()
    if jv != JULIA_VERSION:
        raise SystemExit("Julia is %r, pinned %r" % (jv, JULIA_VERSION))
    sl_b, gr_b, repos, exts, max_bytes, tpat = load_pins()
    pins = json.load(open(ARCHIVES))["archives"]
    all_c, all_np, all_unparsed, all_skipped, repo_rows = [], [], [], [], []
    jl_frames, jl_files = [], {}
    py_state = {}
    for r in repos:
        fn = r["full_name"]
        h, files, skipped, n = read_archive(a.clones, fn, r["commit"], exts, max_bytes)
        pin = pins.get(fn)
        if pin is None or pin["commit"] != r["commit"] or pin["tree_sha256"] != h:
            raise SystemExit("tree of %s does not match population_archives.json" % fn)
        for s in skipped:
            s["repo"] = fn
        all_skipped.extend(skipped)
        paths = sorted(files)
        compiled_stems = set()
        nfiles = {}
        for p in paths:
            ext = os.path.splitext(p)[1].lower()
            lang = LANG_BY_EXT[ext]
            nfiles[lang] = nfiles.get(lang, 0) + 1
            if ext in COMPILED_EXT_SUFFIXES:
                compiled_stems.add(os.path.splitext(p)[0])
        pyfiles = []
        for p in paths:
            lang = LANG_BY_EXT[os.path.splitext(p)[1].lower()]
            if lang == "python":
                pyfiles.append(PyFile(fn, p, decode(files[p])))
            elif lang == "julia":
                jl_frames.append((repo_dir(fn), p, files[p]))
                jl_files.setdefault(fn, {})[p] = files[p]
            else:
                all_c.extend(compiled_defs(fn, p, decode(files[p]), lang, tpat))
        c, np_, unp = analyse_python_repo(fn, pyfiles, paths, compiled_stems, tpat)
        all_c.extend(c)
        all_np.extend(np_)
        all_unparsed.extend(unp)
        repo_rows.append({"repo": fn, "commit": r["commit"], "pool": r["pool"],
                          "primary_language": r["primary_language"], "tree_sha256": h,
                          "tracked_files": n, "files_read_by_language": dict(sorted(nfiles.items())),
                          "files_skipped": len(skipped)})
    recs = run_julia(a.julia, jl_frames) if jl_frames else []
    by_repo = {}
    for x in recs:
        by_repo.setdefault(x["repo"], []).append(x)
    for r in repos:
        fn = r["full_name"]
        if fn not in jl_files:
            continue
        c, np_, unp = analyse_julia_repo(fn, jl_files[fn], by_repo.get(repo_dir(fn), []), tpat)
        all_c.extend(c)
        all_np.extend(np_)
        all_unparsed.extend(unp)

    key = lambda e: (e["repo"].lower(), e["path"], e["line"], e["qualname"])
    all_c.sort(key=key)
    all_np.sort(key=key)
    all_unparsed.sort(key=lambda e: (e["repo"].lower(), e["path"]))
    all_skipped.sort(key=lambda e: (e["repo"].lower(), e["path"]))
    for e in all_c:
        e["id"] = "%s:%s:%d:%s" % (e["repo"], e["path"], e["line"], e["qualname"])

    counts = make_counts(repos, all_c, all_np)
    script_b = open(os.path.abspath(__file__), "rb").read()
    doc = {
        "what": "Round 3 population (benchmark/ARTIFACT_PREREG.md s13.2): every step-map candidate found by the "
                "rules in the docstring of benchmark/stepmap/population.py, before any probe touches a listed map.",
        "inputs": {
            "population_py_sha256": sha256(script_b),
            "population_jl_sha256": sha256(open(JL_HELPER, "rb").read()),
            "population_archives_sha256": sha256(open(ARCHIVES, "rb").read()),
            "source_list_sha256": sha256(sl_b),
            "grep_rule_sha256": sha256(gr_b),
            "python": "%d.%d" % sys.version_info[:2],
            "julia": jv,
        },
        "repositories_added_by_grep_rule": [],
        "repositories_added_by_grep_rule_note": "grep_rule.json v1 searches the tracked files of the source_list.json "
                                                "repositories at their commits and names no other repository (R2).",
        "patterns": {"STEP_NAME": STEP_NAME, "STEPPER_TYPE": STEPPER_TYPE, "RHS_ATTR": RHS_ATTR,
                     "RHS_PARAM": RHS_PARAM, "STEP_PARAM": STEP_PARAM, "T (grep_rule.json)": tpat,
                     "CONTRACT_STATE": CONTRACT_STATE, "CONTRACT_INCREMENT": CONTRACT_INCREMENT,
                     "RETURNS_HEADER": RETURNS_HEADER, "RETURNS_STATE": RETURNS_STATE,
                     "RETURNS_INCREMENT": RETURNS_INCREMENT, "NETWORK_MODULES": NETWORK_MODULES,
                     "GPU_MODULES": GPU_MODULES, "COMPILED_EXT_SUFFIXES": COMPILED_EXT_SUFFIXES,
                     "FALLBACK_PY": FALLBACK_PY, "FALLBACK_PY_CLASS": FALLBACK_PY_CLASS, "FALLBACK_JL": FALLBACK_JL,
                     "COMPILED_C": COMPILED_C, "COMPILED_FORTRAN": COMPILED_FORTRAN,
                     "COMPILED_CYTHON": COMPILED_CYTHON},
        "exclusion_reasons": REASONS,
        "repositories": repo_rows,
        "counts": counts,
        "candidates": all_c,
        "not_public": all_np,
        "unparsed_files": all_unparsed,
        "skipped_files": all_skipped,
    }
    text = json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=True) + "\n"
    with open(a.out, "w") as f:
        f.write(text)
    md = os.path.splitext(a.out)[0] + ".md"
    with open(md, "w") as f:
        f.write(render_md(doc, sha256(text.encode())))


def make_counts(repos, cands, not_public):
    def tally(es):
        t = {"candidates": len(es), "in_scope": sum(e["in_scope"] for e in es),
             "excluded_primary": {r: 0 for r in REASONS}, "excluded_any": {r: 0 for r in REASONS},
             "contract_in_scope": {"state": 0, "increment": 0, "undeclared": 0},
             "by_language": {}}
        for e in es:
            if e["primary_exclusion"]:
                t["excluded_primary"][e["primary_exclusion"]] += 1
            for x in e["exclusions"]:
                t["excluded_any"][x] += 1
            if e["in_scope"]:
                t["contract_in_scope"][e["contract"]] += 1
            t["by_language"][e["language"]] = t["by_language"].get(e["language"], 0) + 1
        t["by_language"] = dict(sorted(t["by_language"].items()))
        return t
    out = {"total": tally(cands), "per_repository": {}}
    out["total"]["not_public"] = len(not_public)
    for r in repos:
        fn = r["full_name"]
        t = tally([e for e in cands if e["repo"] == fn])
        t["not_public"] = sum(e["repo"] == fn for e in not_public)
        out["per_repository"][fn] = t
    return out


def render_md(doc, json_sha):
    c = doc["counts"]
    L = ["# Round 3 population (s13.2): summary", "",
         "Generated by `benchmark/stepmap/population.py` together with `population.json` (sha256 %s). The rules are the "
         "script's docstring; the patterns are listed in `population.json` under `patterns`. Repositories added by the "
         "grep rule: none (rule R2)." % json_sha, "",
         "Columns: candidates; in scope; excluded by primary reason (C = compiled language, N = needs network or GPU, "
         "F = API cannot take a user f, X = arithmetic in a compiled extension, P = source does not parse); contract "
         "of the in-scope candidates (state / increment / undeclared); not public (listed apart, not candidates).", "",
         "| repository | candidates | in scope | C | N | F | X | P | state | incr | undecl | not public |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]

    def row(name, t):
        p = t["excluded_primary"]
        k = t["contract_in_scope"]
        return "| %s | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d |" % (
            name, t["candidates"], t["in_scope"], p["compiled language"], p["needs network or GPU"],
            p["API cannot take a user f"], p["arithmetic in a compiled extension"], p["source does not parse"],
            k["state"], k["increment"], k["undeclared"], t["not_public"])
    for fn, t in c["per_repository"].items():
        L.append(row(fn, t))
    L.append(row("**total**", c["total"]))
    L += ["", "Excluded by any reason (a candidate can carry several): " + ", ".join(
        "%s %d" % (k, v) for k, v in c["total"]["excluded_any"].items()) + ".", "",
        "Candidates by language: " + ", ".join("%s %d" % kv for kv in c["total"]["by_language"].items()) + ".", "",
        "Files that did not parse (their defs are listed by the fallback regex, excluded 'source does not parse'): %d."
        % len(doc["unparsed_files"]),
        "Files not read (larger than the grep rule's limit): %d." % len(doc["skipped_files"]), ""]
    return "\n".join(L)


if __name__ == "__main__":
    main()
