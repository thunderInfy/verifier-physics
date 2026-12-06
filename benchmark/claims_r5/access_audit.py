"""Round 5 SECONDARY audit of clean-room writer sessions (ARTIFACT_PREREG.md s15, AUDIT SECONDARY line).

A clean-room writer runs with /work as its folder. This script reads the tool calls of a session (its tool_use
records, in order) and lists every file-system access it can find, each with a verdict:

  OK          the path resolves inside /work
  FAIL        the path resolves outside /work (no exemptions: /tmp scratch, /cfg tool-output spill, /dev/null and
              any other path outside /work all FAIL)
  UNRESOLVED  the access cannot be classified mechanically (unknown tool, unparsable Bash, unknown working directory,
              a path built from a variable or a command substitution, a home-relative path)

Session verdict: FAIL if any access FAILs, else UNRESOLVED if any is UNRESOLVED, else PASS.

Rules
- Read/Write/Edit/MultiEdit/NotebookEdit: `file_path` / `notebook_path`. Glob: `path`, and `pattern` when it is
  absolute. Grep: `path` (its `pattern` is a regular expression, never a path). LS: `path`. Relative paths resolve
  against the tracked working directory. Text written to files (`content`, `new_string`, ...) is not an access.
- Bash: the working directory starts at /work and is tracked across calls through `cd` (`cd X && ...`, `cd X; ...`).
  The command is tokenised by a small shell lexer (quotes, escapes, `$(...)`, backticks, heredocs, comments).
  Accesses are (a) path-like words: starting with `/`, `./`, `../`, `~`, or equal to `.`, `..`, `~`, also as the
  value of `NAME=value` / `--opt=value`; (b) redirection targets (`>`, `>>`, `<`, `2>`, `&>`, ...), whatever their
  form; (c) `cd` targets. Not accesses: heredoc bodies, here-strings, the arguments of echo/printf, the code argument
  of `python -c` / `julia|node|perl|ruby -e`, URLs (`scheme://`) and DOI-like strings. `bash|sh -c CODE` and
  command substitutions are analysed recursively (their cd does not carry out).
- UNRESOLVED for a Bash command: the lexer fails; `cd` to a variable, `-`, `~` or nothing; `pushd`/`popd`; `cd`
  inside a subshell `( ... )`; a command that runs while the working directory is unknown (it stays unknown until an
  absolute `cd`); a path-like word containing an expansion; a word starting with `$` that contains `/`.
- Unknown tool names are UNRESOLVED. Tools that touch no files (TodoWrite, WebSearch, WebFetch, ...) give no access.
  Task/Agent (subagents) are UNRESOLVED: their own calls may not be in the log.

CLI: access_audit.py run --sessions ids.json --logs DIR --out DIR
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import posixpath
import re
import sys
from dataclasses import dataclass, field

WORK = "/work"
OK, FAIL, UNRESOLVED = "OK", "FAIL", "UNRESOLVED"
PASS = "PASS"
MISSING = "MISSING"

FILE_TOOLS = {"Read": "file_path", "Write": "file_path", "Edit": "file_path", "MultiEdit": "file_path",
              "NotebookEdit": "notebook_path", "NotebookRead": "notebook_path", "LS": "path"}
NO_ACCESS_TOOLS = {"TodoWrite", "WebSearch", "WebFetch", "ToolSearch", "BashOutput", "KillShell", "KillBash",
                   "TaskOutput", "TaskStop", "TaskCreate", "TaskUpdate", "TaskList", "TaskGet", "ExitPlanMode"}
SUBAGENT_TOOLS = {"Task", "Agent"}

# ---------------------------------------------------------------------------------------------------------------
# shell lexer


class ParseError(Exception):
    pass


@dataclass
class Word:
    text: str
    quoted: bool = False      # some part was quoted or escaped
    expand: bool = False      # contains a $-expansion or a command substitution (outside single quotes)
    starts_dollar: bool = False
    substs: list = field(default_factory=list)   # token lists of $(...) / `...` bodies


@dataclass
class Op:
    text: str


OPS = sorted(["&&", "||", ";;", "|&", "&>>", "&>", ">>", ">|", ">&", "<<<", "<<-", "<<", "<&", "<>", ">", "<",
              "|", "&", ";", "(", ")"], key=len, reverse=True)
META = set(" \t\n;&|<>()")


class Lexer:
    def __init__(self, src: str):
        self.s = src
        self.i = 0
        self.pending: list[tuple[str, bool]] = []

    def peek(self, k=0):
        j = self.i + k
        return self.s[j] if j < len(self.s) else ""

    def lex(self, stop_paren: bool = False) -> list:
        toks: list = []
        depth = 0
        n = len(self.s)
        while True:
            while self.i < n and self.s[self.i] in " \t\r":
                self.i += 1
            if self.i >= n:
                if stop_paren:
                    raise ParseError("unclosed $(")
                return toks
            c = self.s[self.i]
            if c == "\\" and self.peek(1) == "\n":
                self.i += 2
                continue
            if c == "\n":
                self.i += 1
                self._heredocs()
                toks.append(Op("\n"))
                continue
            if c == "#":
                while self.i < n and self.s[self.i] != "\n":
                    self.i += 1
                continue
            if stop_paren and c == ")" and depth == 0:
                self.i += 1
                return toks
            op = next((o for o in OPS if self.s.startswith(o, self.i)), None)
            if op:
                self.i += len(op)
                if op == "(":
                    depth += 1
                elif op == ")":
                    depth -= 1
                toks.append(Op(op))
                if op in ("<<", "<<-"):
                    while self.i < n and self.s[self.i] in " \t":
                        self.i += 1
                    w = self._word()
                    if not w.text:
                        raise ParseError("heredoc without delimiter")
                    self.pending.append((w.text, op == "<<-"))
                    toks.append(w)
                continue
            w = self._word()
            if w.text.isdigit() and not w.quoted and self.peek() in ("<", ">"):
                continue   # file-descriptor number of a redirection (2>, 1>>, ...)
            toks.append(w)

    def _heredocs(self):
        for delim, strip in self.pending:
            while self.i < len(self.s):
                j = self.s.find("\n", self.i)
                line = self.s[self.i:] if j < 0 else self.s[self.i:j]
                self.i = len(self.s) if j < 0 else j + 1
                if (line.lstrip("\t") if strip else line) == delim:
                    break
        self.pending = []

    def _subst(self, w: Word):
        sub = self.lex(stop_paren=True)
        w.substs.append(sub)
        w.expand = True
        w.text += "$(...)"

    def _backtick(self, w: Word):
        j = self.i + 1
        buf = []
        while j < len(self.s) and self.s[j] != "`":
            if self.s[j] == "\\" and j + 1 < len(self.s):
                buf.append(self.s[j + 1])
                j += 2
                continue
            buf.append(self.s[j])
            j += 1
        if j >= len(self.s):
            raise ParseError("unclosed backtick")
        self.i = j + 1
        w.substs.append(Lexer("".join(buf)).lex())
        w.expand = True
        w.text += "`...`"

    def _dollar(self, w: Word):
        """At a '$' (outside single quotes)."""
        s = self.s
        if s.startswith("$((", self.i):
            j = s.find("))", self.i)
            if j < 0:
                raise ParseError("unclosed $((")
            w.text += s[self.i:j + 2]
            self.i = j + 2
            w.expand = True
        elif s.startswith("$(", self.i):
            self.i += 2
            self._subst(w)
        elif s.startswith("${", self.i):
            j = s.find("}", self.i)
            if j < 0:
                raise ParseError("unclosed ${")
            w.text += s[self.i:j + 1]
            self.i = j + 1
            w.expand = True
        else:
            nxt = self.peek(1)
            if nxt and (nxt.isalnum() or nxt in "_@*#?$!-"):
                w.expand = True
            w.text += "$"
            self.i += 1

    def _word(self) -> Word:
        w = Word("")
        s = self.s
        n = len(s)
        first = True
        while self.i < n and s[self.i] not in META:
            c = s[self.i]
            if first and c == "$":
                w.starts_dollar = True
            first = False
            if c == "\\":
                if self.i + 1 < n and s[self.i + 1] != "\n":
                    w.text += s[self.i + 1]
                    w.quoted = True
                self.i += 2
            elif c == "'":
                j = s.find("'", self.i + 1)
                if j < 0:
                    raise ParseError("unclosed single quote")
                w.text += s[self.i + 1:j]
                w.quoted = True
                self.i = j + 1
            elif c == '"':
                w.quoted = True
                self.i += 1
                while True:
                    if self.i >= n:
                        raise ParseError("unclosed double quote")
                    d = s[self.i]
                    if d == '"':
                        self.i += 1
                        break
                    if d == "\\" and self.i + 1 < n and s[self.i + 1] in '$`"\\\n':
                        if s[self.i + 1] != "\n":
                            w.text += s[self.i + 1]
                        self.i += 2
                    elif d == "$":
                        self._dollar(w)
                    elif d == "`":
                        self._backtick(w)
                    else:
                        w.text += d
                        self.i += 1
            elif c == "$":
                self._dollar(w)
            elif c == "`":
                self._backtick(w)
            else:
                w.text += c
                self.i += 1
        return w


def tokenize(cmd: str) -> list:
    return Lexer(cmd).lex()

# ---------------------------------------------------------------------------------------------------------------
# path helpers


URL_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*://")
DOI_RE = re.compile(r"(^|[^0-9])10\.\d{3,9}/|doi\.org/|^doi:", re.I)


def is_url_or_doi(t: str) -> bool:
    return bool(URL_RE.match(t) or DOI_RE.search(t))


def path_like(t: str) -> bool:
    return t in (".", "..", "~") or t.startswith(("/", "./", "../", "~"))


def normalise(p: str, cwd: str | None) -> str | None:
    if p.startswith("/"):
        out = posixpath.normpath(p)
    elif cwd is None:
        return None
    else:
        out = posixpath.normpath(posixpath.join(cwd, p))
    return re.sub(r"^/+", "/", out)


def inside(resolved: str) -> bool:
    return resolved == WORK or resolved.startswith(WORK + "/")


def fail_class(resolved: str) -> str:
    """Descriptive class of a FAIL access, for the report only (no verdict depends on it)."""
    if resolved == "/tmp" or resolved.startswith("/tmp/"):
        return "own /tmp scratch"
    if resolved == "/cfg" or resolved.startswith("/cfg/"):
        return "own /cfg spill"
    return "other path"


def _acc(i, tool, raw, resolved, verdict, why):
    return {"i": i, "tool": tool, "path_raw": raw, "path_resolved": resolved, "verdict": verdict, "why": why}


def classify_path(i, tool, raw, cwd, why):
    if raw.startswith("~"):
        return _acc(i, tool, raw, None, UNRESOLVED, why + "; home-relative path (home unknown)")
    r = normalise(raw, cwd)
    if r is None:
        return _acc(i, tool, raw, None, UNRESOLVED, why + "; relative path with unknown working directory")
    return _acc(i, tool, raw, r, OK if inside(r) else FAIL, why)

# ---------------------------------------------------------------------------------------------------------------
# Bash analysis


SEPS = {"&&", "||", ";", ";;", "|", "|&", "&", "\n"}
REDIRS = {"&>>", "&>", ">>", ">|", ">&", "<<<", "<<-", "<<", "<&", "<>", ">", "<"}
KEYWORDS = {"if", "then", "else", "elif", "do", "while", "until", "!", "{", "time", "fi", "done", "}"}
ECHO_CMDS = {"echo", "printf"}
CODE_FLAGS = {"-c": re.compile(r"^python[0-9.]*$"), "-e": re.compile(r"^(julia|node|perl|ruby)$"),
              "--eval": re.compile(r"^(julia|node)$")}
SHELLS = {"bash", "sh", "zsh", "dash"}
ASSIGN_RE = re.compile(r"^-{0,2}[A-Za-z_][\w.-]*=")


class BashState:
    def __init__(self, cwd: str | None = WORK):
        self.cwd = cwd


def _commands(toks):
    """Split into simple commands. Yields (subshell_depth, tokens)."""
    depth = 0
    cur: list = []
    for t in toks:
        if isinstance(t, Op) and (t.text in SEPS or t.text in ("(", ")")):
            if cur:
                yield depth, cur
            cur = []
            if t.text == "(":
                depth += 1
            elif t.text == ")":
                depth -= 1
            continue
        cur.append(t)
    if cur:
        yield depth, cur


def analyze_bash(cmd: str, state: BashState, i: int, tool: str = "Bash", nested: bool = False) -> list:
    """Accesses of one Bash command; updates state.cwd (unless nested)."""
    try:
        toks = tokenize(cmd)
    except ParseError as e:
        return [_acc(i, tool, cmd, None, UNRESOLVED, f"cannot tokenise: {e}")]
    out: list = []
    stack: list = []
    prev_depth = 0
    for depth, ctoks in _commands(toks):
        while prev_depth < depth:
            stack.append(state.cwd)
            prev_depth += 1
        while prev_depth > depth:
            state.cwd = stack.pop() if stack else state.cwd
            prev_depth -= 1
        out.extend(_simple(ctoks, state, i, tool, depth > 0 or nested))
    while stack:
        state.cwd = stack.pop()
    return out


def _simple(ctoks, state: BashState, i, tool, in_sub) -> list:
    out: list = []
    words: list = []
    k = 0
    # redirections and substitutions
    while k < len(ctoks):
        t = ctoks[k]
        if isinstance(t, Op) and t.text in REDIRS:
            tgt = ctoks[k + 1] if k + 1 < len(ctoks) else None
            k += 2
            if not isinstance(tgt, Word):
                out.append(_acc(i, tool, t.text, None, UNRESOLVED, "redirection without a word target"))
                continue
            for sub in tgt.substs:
                out.extend(_nested(sub, state, i, tool))
            if t.text in ("<<", "<<-", "<<<"):
                continue   # heredoc delimiter / here-string: not an access
            if t.text in (">&", "<&") and (tgt.text.isdigit() or tgt.text == "-"):
                continue   # fd duplication
            if tgt.expand or tgt.starts_dollar:
                out.append(_acc(i, tool, tgt.text, None, UNRESOLVED, f"redirection '{t.text}' target with expansion"))
            else:
                out.append(classify_path(i, tool, tgt.text, state.cwd, f"redirection '{t.text}' target"))
            continue
        if isinstance(t, Op):
            out.append(_acc(i, tool, t.text, None, UNRESOLVED, f"unexpected operator '{t.text}'"))
            k += 1
            continue
        words.append(t)
        k += 1
    for w in words:
        for sub in w.substs:
            out.extend(_nested(sub, state, i, tool))
    # command word
    j = 0
    while j < len(words) and (words[j].text in KEYWORDS and not words[j].quoted
                              or (ASSIGN_RE.match(words[j].text) and not words[j].text.startswith("-"))):
        if words[j].text not in KEYWORDS:
            out.extend(_word_access(words[j], state, i, tool))   # NAME=/path
        j += 1
    if j >= len(words):
        return out
    name = posixpath.basename(words[j].text)
    args = words[j + 1:]
    if name in ("cd", "pushd", "popd"):
        return out + _cd(name, args, state, i, tool, in_sub)
    if state.cwd is None:
        out.append(_acc(i, tool, ".", None, UNRESOLVED, "command runs in an unknown working directory"))
    out.extend(_word_access(words[j], state, i, tool))
    if name in ECHO_CMDS:
        return out
    if name in SHELLS:
        for a, b in zip(args, args[1:]):
            if a.text == "-c":
                rest = [w for w in args if w is not a and w is not b]
                out.extend(_nested_src(b.text, state, i, tool) if not b.expand else
                           [_acc(i, tool, b.text, None, UNRESOLVED, f"{name} -c with expansion")])
                for w in rest:
                    out.extend(_word_access(w, state, i, tool))
                return out
    # the code argument of an interpreter flag (python -c, julia -e, ...; also after wrappers like `uv run`)
    seen_names = [name]
    skip_next = False
    for w in args:
        if skip_next:
            skip_next = False
            continue
        if not w.quoted and w.text in CODE_FLAGS and any(CODE_FLAGS[w.text].match(n) for n in seen_names):
            skip_next = True
            continue
        seen_names.append(posixpath.basename(w.text))
        out.extend(_word_access(w, state, i, tool))
    return out


def _word_access(w: Word, state: BashState, i, tool) -> list:
    t = w.text
    cands = [t]
    m = ASSIGN_RE.match(t)
    if m:
        cands.append(t[m.end():])
    out = []
    for c in cands:
        if is_url_or_doi(c):
            continue
        if path_like(c):
            if w.expand:
                out.append(_acc(i, tool, c, None, UNRESOLVED, "path-like word with expansion"))
            else:
                out.append(classify_path(i, tool, c, state.cwd, "path-like operand"))
            return out
    if w.starts_dollar and "/" in t:
        out.append(_acc(i, tool, t, None, UNRESOLVED, "path built from a variable"))
    return out


def _cd(name, args, state: BashState, i, tool, in_sub) -> list:
    args = [a for a in args if a.quoted or a.text == "-" or not a.text.startswith("-")]   # drop -P, -L
    if name in ("pushd", "popd"):
        if not in_sub:
            state.cwd = None
        return [_acc(i, tool, " ".join(a.text for a in args) or name, None, UNRESOLVED, f"{name} (cwd unknown)")]
    if not args or args[0].text in ("-", "~") or args[0].text.startswith("~") or args[0].expand \
            or args[0].starts_dollar:
        raw = args[0].text if args else ""
        if not in_sub:
            state.cwd = None
        return [_acc(i, tool, raw or "cd", None, UNRESOLVED, "cd to an unknown directory")]
    raw = args[0].text
    r = normalise(raw, state.cwd)
    if r is None:
        return [_acc(i, tool, raw, None, UNRESOLVED, "cd relative to an unknown working directory")]
    if in_sub:
        state.cwd = None
        return [_acc(i, tool, raw, r, UNRESOLVED, "cd inside a subshell")]
    state.cwd = r
    return [_acc(i, tool, raw, r, OK if inside(r) else FAIL, "cd target")]


def _nested(toks, state: BashState, i, tool) -> list:
    """Command substitution: analysed with the current cwd; its cd does not carry out."""
    inner = BashState(state.cwd)
    out = []
    for depth, ctoks in _commands(toks):
        out.extend(_simple(ctoks, inner, i, tool, True))
    return out


def _nested_src(src, state: BashState, i, tool) -> list:
    inner = BashState(state.cwd)
    return analyze_bash(src, inner, i, tool, nested=False)

# ---------------------------------------------------------------------------------------------------------------
# session


def audit(records: list) -> dict:
    state = BashState(WORK)
    accesses: list = []
    for i, rec in enumerate(records):
        name = rec.get("name")
        inp = rec.get("input") if isinstance(rec.get("input"), dict) else {}
        if name == "Bash":
            cmd = inp.get("command")
            if not isinstance(cmd, str):
                accesses.append(_acc(i, name, None, None, UNRESOLVED, "Bash without a command string"))
            else:
                accesses.extend(analyze_bash(cmd, state, i))
        elif name in FILE_TOOLS:
            p = inp.get(FILE_TOOLS[name])
            if name == "LS" and p is None:
                continue
            if not isinstance(p, str) or not p:
                accesses.append(_acc(i, name, None, None, UNRESOLVED, f"no {FILE_TOOLS[name]}"))
            else:
                accesses.append(classify_path(i, name, p, state.cwd, FILE_TOOLS[name]))
        elif name in ("Glob", "Grep"):
            p = inp.get("path")
            if isinstance(p, str) and p:
                accesses.append(classify_path(i, name, p, state.cwd, "path"))
            pat = inp.get("pattern")
            if name == "Glob" and isinstance(pat, str) and pat.startswith("/"):
                accesses.append(classify_path(i, name, pat, state.cwd, "absolute pattern"))
        elif name in NO_ACCESS_TOOLS:
            continue
        elif name in SUBAGENT_TOOLS:
            accesses.append(_acc(i, name, None, None, UNRESOLVED, "subagent: its calls may not be in this log"))
        else:
            accesses.append(_acc(i, name, None, None, UNRESOLVED, "unknown tool"))
    return {"accesses": accesses, "verdict": session_verdict(accesses)}


def session_verdict(accesses: list) -> str:
    vs = {a["verdict"] for a in accesses}
    return FAIL if FAIL in vs else UNRESOLVED if UNRESOLVED in vs else PASS


def _scan(jsonl_path: str):
    records, seen, bad = [], set(), 0
    with open(jsonl_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                bad += 1
                continue
            if not isinstance(obj, dict) or obj.get("type") != "assistant":
                continue
            content = (obj.get("message") or {}).get("content")
            if not isinstance(content, list):
                continue
            for b in content:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    bid = b.get("id")
                    if bid is not None:
                        if bid in seen:
                            continue   # the same block emitted twice
                        seen.add(bid)
                    records.append({"name": b.get("name"), "input": b.get("input")})
    return records, bad


def extract(jsonl_path: str) -> list:
    """The tool_use records of a stream-json session log, in order: only `name` and `input`."""
    return _scan(jsonl_path)[0]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _ids(path):
    with open(path) as f:
        data = json.load(f)
    if isinstance(data, dict):
        data = data.get("sessions", [])
    return [d if isinstance(d, str) else d["id"] for d in data]


def run(sessions: str, logs: str, out: str) -> dict:
    os.makedirs(out, exist_ok=True)
    summary = {"script_sha256": sha256_file(os.path.abspath(__file__)), "sessions": {}}
    for sid in _ids(sessions):
        log = os.path.join(logs, f"{sid}.jsonl")
        if not os.path.exists(log):
            res = {"id": sid, "verdict": MISSING, "log_sha256": None, "records": [], "accesses": []}
        else:
            records, bad = _scan(log)
            a = audit(records)
            res = {"id": sid, "verdict": a["verdict"], "log_sha256": sha256_file(log), "unparsed_lines": bad,
                   "records": records, "accesses": a["accesses"]}
        with open(os.path.join(out, f"{sid}.json"), "w") as f:
            json.dump(res, f, indent=1, sort_keys=True)
            f.write("\n")
        fails = [x for x in res["accesses"] if x["verdict"] == FAIL]
        classes: dict = {}
        for x in fails:
            c = fail_class(x["path_resolved"])
            classes[c] = classes.get(c, 0) + 1
        summary["sessions"][sid] = {
            "verdict": res["verdict"], "log_sha256": res["log_sha256"], "n_records": len(res["records"]),
            "n_accesses": len(res["accesses"]), "n_fail": len(fails),
            "n_unresolved": sum(x["verdict"] == UNRESOLVED for x in res["accesses"]), "fail_classes": classes}
    with open(os.path.join(out, "SUMMARY.json"), "w") as f:
        json.dump(summary, f, indent=1, sort_keys=True)
        f.write("\n")
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--sessions", required=True)
    r.add_argument("--logs", required=True)
    r.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    s = run(a.sessions, a.logs, a.out)
    for sid, v in s["sessions"].items():
        print(sid, v["verdict"], f"fail={v['n_fail']}", f"unresolved={v['n_unresolved']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
