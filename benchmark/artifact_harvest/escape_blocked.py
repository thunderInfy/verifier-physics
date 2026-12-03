"""Store third-party text that a repository word filter blocks, with JSON \\u escapes (benchmark/ARTIFACT_PREREG.md,
section 12, 2026-12-03 PIN extraction).

Some source text copied verbatim into our extraction records (identifiers, comments, literals) contains a substring
that the repository's word filter blocks (case-insensitive substring match). This tool rewrites such occurrences
inside JSON string VALUES so that one character of each occurrence is written as a JSON \\u escape. The parsed value
is unchanged; only the stored bytes differ.

The word list is read at run time from the file given with --words (one word per line; blank lines and lines
starting with "#" ignored). No word of it is stored here, in the tests or in any output.

Rules:
- Only fields holding text copied verbatim from pinned third-party source may be escaped:
    regions[i].artifacts[j].entries[k].text
    regions[i].artifacts[j].entries[k].factors[m]
    regions[i].artifacts[j].attached_text[k].text
  (the same paths under any enclosing object). A blocked substring anywhere else (a file path, via_name.name, any
  key, or a prose field not covered by the next rule) makes the tool refuse with exit status 1, writing nothing.
- name_in_code is a prose field (2026-12-03 AMEND, third): it is a label that no checker or agreement script reads,
  and a collector may write two source names joined into one string that occurs nowhere in the source. It is escaped
  and verified by the prose rules below, never as verbatim text.
- Prose fields (2026-12-03 AMEND, section 12): any other string value (`note`, `remarks`, `why`, ...) may be escaped
  only where it quotes an identifier that is also escaped in a verbatim-source field of the same record, tied to the
  same source line(s). The tie:
    * identifier: around each blocked occurrence, the occurrence extended left and right over identifier characters
      [A-Za-z0-9_]; the prose identifier must equal, case and all, such an identifier in the verbatim field.
    * same source line: the verbatim field must lie inside the prose field's scope, the innermost of entries[k],
      artifacts[j], regions[i] (or the whole record) that encloses the prose field. So an artifact's `remarks` (or name_in_code) rides
      only on that artifact's own entries / attached_text (its file:lines), a region's `note` only on
      verbatim fields of that region's artifacts. A prose field in a region or artifact with no such verbatim field
      refuses, even when the same identifier is escaped elsewhere in the record (another line).
  Fields named file, path, files or name (via_name.name) are never prose: they still refuse.
- Prose with no in-scope tie (2026-12-03 AMEND, second): an identifier of a prose field that has no tie above may
  be escaped only if the escape map cites a source line holding that exact identifier: the lowest line number, over
  the files the record names (every string under a key `file`; on equal line numbers the file named first), on which
  the identifier occurs as a whole identifier (not inside a longer run of [A-Za-z0-9_]). Choosing the citation needs
  the source tree (--clone DIR when escaping); with no such line, the tool refuses.
- An identifier (in any field, verbatim or prose, tied or not) that IS a blocked word, case-insensitively, i.e. is
  no longer than the blocked word it contains, refuses: such fields are decided by hand (2026-12-03 AMEND, second;
  the tool before it escaped them in verbatim fields and tied prose).
- One character of each occurrence (the middle one) is escaped; if the stored token still contains a blocked
  substring, every character of the remaining occurrences is escaped; if it still does, the tool refuses.
  Afterwards the whole stored text is checked to hold no blocked substring, and its parse must equal the original's.
- Everything else in the file is kept byte for byte: only the affected string tokens are rewritten.
- The escape map <file>.escapes.json lists each escaped verbatim field under `occurrences` as {json_path, file, line}
  (`lines` [a, b] for attached_text, which is verified within the line range), and each escaped
  prose field under `prose_occurrences` as {json_path, rides_on: [json_path of each verbatim field it ties to],
  cited_source: [{file, line, start, end} for each untied identifier; start:end its span in the decoded value]}
  (either key omitted when empty), with the sha256 of the original file bytes and of the stored bytes. It never
  holds the decoded text.

--verify --clone DIR: reads <file> and <file>.escapes.json, checks the stored sha256, re-parses, and asserts that
each escaped verbatim string, decoded, occurs verbatim in DIR/<file> starting on its recorded line (entry text and
factors) or within its line range (attached_text). Each prose occurrence is re-checked against the tie
above (its rides_on fields must be listed verbatim occurrences inside its scope, holding the same identifiers), and
each cited_source is checked against DIR: the span is a whole identifier of the decoded value, the file is one the
record names, and the identifier occurs as a whole identifier on the cited line. With --words it also checks that
the map lists exactly the fields that hold a blocked substring, recomputes every prose entry (tie and citation)
exactly, and refuses identifiers equal to a blocked word. Prints the number of escaped verbatim fields per source
file.

Usage:
  uv run python benchmark/artifact_harvest/escape_blocked.py --words WORDS [--clone DIR] FILE.json [--out STORED.json]
  uv run python benchmark/artifact_harvest/escape_blocked.py --verify --clone DIR [--words WORDS] FILE.json
Without --out the file is rewritten in place. The map goes next to the stored file.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from json.decoder import scanstring
from pathlib import Path

WS = " \t\n\r"


class Refused(Exception):
    pass


def read_words(path: Path) -> list[str]:
    words = [w.strip().lower() for w in path.read_text().splitlines()]
    words = [w for w in words if w and not w.startswith("#")]
    if not words:
        raise Refused(f"{path}: empty word list")
    return words


def hits(s: str, words: list[str]) -> list[tuple[int, int]]:
    """(start, end) of every case-insensitive occurrence of every word in s."""
    low = s.lower()
    out = []
    for w in words:
        i = low.find(w)
        while i >= 0:
            out.append((i, i + len(w)))
            i = low.find(w, i + 1)
    return sorted(out)


# ------------------------------------------------------------ a JSON scanner that keeps token spans

def _ws(s: str, i: int) -> int:
    while i < len(s) and s[i] in WS:
        i += 1
    return i


def scan(s: str) -> tuple[list, list]:
    """(string values as (path, start, end, value), keys as (path, key)) of a JSON text; spans include quotes."""
    values, keys = [], []
    dec = json.JSONDecoder()

    def value(i: int, path: tuple) -> int:
        i = _ws(s, i)
        c = s[i]
        if c == "{":
            i = _ws(s, i + 1)
            if s[i] == "}":
                return i + 1
            while True:
                if s[i] != '"':
                    raise ValueError(f"expected a key at {i}")
                key, i = scanstring(s, i + 1)
                keys.append((path, key))
                i = _ws(s, i)
                if s[i] != ":":
                    raise ValueError(f"expected ':' at {i}")
                i = _ws(s, value(i + 1, path + (key,)))
                if s[i] == "}":
                    return i + 1
                if s[i] != ",":
                    raise ValueError(f"expected ',' at {i}")
                i = _ws(s, i + 1)
        if c == "[":
            i = _ws(s, i + 1)
            if s[i] == "]":
                return i + 1
            n = 0
            while True:
                i = _ws(s, value(i, path + (n,)))
                n += 1
                if s[i] == "]":
                    return i + 1
                if s[i] != ",":
                    raise ValueError(f"expected ',' at {i}")
                i += 1
        if c == '"':
            v, j = scanstring(s, i + 1)
            values.append((path, i, j, v))
            return j
        _, j = dec.raw_decode(s, i)
        return j

    end = _ws(s, value(0, ()))
    if end != len(s):
        raise ValueError("trailing data")
    return values, keys


def path_str(path: tuple) -> str:
    out = "$"
    for p in path:
        out += f"[{p}]" if isinstance(p, int) else f".{p}"
    return out


def get(obj, path: tuple):
    for p in path:
        obj = obj[p]
    return obj


def allowed(path: tuple) -> str | None:
    """The kind of verbatim-source field at path, or None if it is not one (name_in_code is prose: AMEND, third)."""
    n = len(path)
    if n >= 3 and path[-1] == "text" and isinstance(path[-2], int) and path[-3] == "entries":
        return "entry_text"
    if (n >= 4 and isinstance(path[-1], int) and path[-2] == "factors" and isinstance(path[-3], int)
            and path[-4] == "entries"):
        return "factor"
    if n >= 3 and path[-1] == "text" and isinstance(path[-2], int) and path[-3] == "attached_text":
        return "attached_text"
    return None


IDENT_CHARS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_")
NEVER_PROSE = frozenset({"file", "files", "path", "paths", "name"})
SCOPES = ("entries", "artifacts", "regions")


def prose_field(path: tuple) -> bool:
    """A string value that may be escaped under the prose tie: not verbatim, not a file path or via_name.name."""
    keys = [p for p in path if isinstance(p, str)]
    return allowed(path) is None and bool(keys) and keys[-1] not in NEVER_PROSE


def scope(path: tuple) -> tuple:
    """Path of the innermost entries[k], artifacts[j] or regions[i] enclosing path; () for the whole record."""
    for n in range(len(path) - 1, 0, -1):
        if isinstance(path[n], int) and path[n - 1] in SCOPES:
            return path[:n + 1]
    return ()


def ident_spans(s: str, words: list[str]) -> list[tuple[int, int]]:
    """For each blocked occurrence in s, the (start, end) of the occurrence extended over identifier characters on
    both sides."""
    out = []
    for a, b in hits(s, words):
        while a > 0 and s[a - 1] in IDENT_CHARS:
            a -= 1
        while b < len(s) and s[b] in IDENT_CHARS:
            b += 1
        out.append((a, b))
    return out


def idents(s: str, words: list[str]) -> list[str]:
    """For each blocked occurrence in s, the occurrence extended over identifier characters on both sides."""
    return [s[a:b] for a, b in ident_spans(s, words)]


def check_not_a_word(jp: str, s: str, words: list[str]) -> None:
    """Refuse a field holding an identifier that IS a blocked word (case-insensitive): decided by hand
    (2026-12-03 AMEND, second)."""
    if any(i.lower() in words for i in idents(s, words)):
        raise Refused(f"{jp} holds an identifier equal to a blocked word; such fields are decided by hand")


def tie_parts(path: tuple, v: str, verbatim: list[tuple[tuple, str]],
              words: list[str]) -> tuple[list[tuple], list[tuple[int, int]]]:
    """(verbatim fields, inside the prose field's scope, that the tied identifiers of the prose value v ride on, in
    record order; spans of the identifiers that have no such tie)."""
    sc = scope(path)
    inside = [(p, vv) for p, vv in verbatim if p[:len(sc)] == sc]
    riders, untied = set(), []
    for a, b in ident_spans(v, words):
        found = {p for p, vv in inside if v[a:b] in idents(vv, words)}
        if found:
            riders |= found
        else:
            untied.append((a, b))
    return [p for p, _ in inside if p in riders], untied


def named_files(obj) -> list[str]:
    """The source files the record names (every string under a key `file`), in order of first appearance."""
    out: list[str] = []

    def walk(o):
        if isinstance(o, dict):
            for k, x in o.items():
                if k == "file" and isinstance(x, str):
                    if x not in out:
                        out.append(x)
                else:
                    walk(x)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(obj)
    return out


def ident_on_line(line: str, ident: str) -> bool:
    """ident occurs in line as a whole identifier (not inside a longer run of identifier characters)."""
    i = line.find(ident)
    while i >= 0:
        j = i + len(ident)
        if (i == 0 or line[i - 1] not in IDENT_CHARS) and (j == len(line) or line[j] not in IDENT_CHARS):
            return True
        i = line.find(ident, i + 1)
    return False


def cite(obj, ident: str, clone: Path) -> dict:
    """{file, line}: the lowest line, over the files the record names (ties: the file named first), holding ident
    as a whole identifier."""
    best = None
    for n, f in enumerate(named_files(obj)):
        try:
            lines = _source(clone, f).split("\n")
        except Refused:
            continue
        ln = next((k for k, t in enumerate(lines, 1) if ident_on_line(t, ident)), None)
        if ln is not None and (best is None or (ln, n) < best[0]):
            best = ((ln, n), {"file": f, "line": ln})
    if best is None:
        raise Refused("a prose identifier has no in-scope tie and occurs in no source file the record names")
    return best[1]


def prose_entry(obj, path: tuple, v: str, verbatim: list[tuple[tuple, str]], words: list[str],
                clone: Path | None) -> dict:
    """The escape-map entry of a prose field: rides_on for identifiers tied to verbatim fields of its scope,
    cited_source ({file, line, start, end}; start:end the identifier's span in the decoded value) for the others."""
    jp = path_str(path)
    if not prose_field(path):
        raise Refused(f"{jp} holds a blocked substring and is not a verbatim-source field or a prose field")
    check_not_a_word(jp, v, words)
    riders, untied = tie_parts(path, v, verbatim, words)
    entry: dict = {"json_path": jp}
    if riders:
        entry["rides_on"] = [path_str(p) for p in riders]
    if untied:
        if clone is None:
            raise Refused(f"{jp} quotes an identifier with no tie to an escaped verbatim field within "
                          f"{path_str(scope(path))}; citing a source line needs --clone")
        entry["cited_source"] = [{**cite(obj, v[a:b], clone), "start": a, "end": b} for a, b in untied]
    return entry


def location(obj, path: tuple, kind: str) -> dict:
    """{file, line} or {file, lines} of the source text a field was copied from."""
    holder = get(obj, path[:-2] if kind == "factor" else path[:-1])
    if kind in ("entry_text", "factor"):
        return {"file": holder["file"], "line": holder["line"]}
    return {"file": holder["file"], "lines": list(holder["lines"])}


def encode(v: str, escape: set[int]) -> str:
    out = ['"']
    for k, ch in enumerate(v):
        if k in escape:
            out.append("".join(f"\\u{u:04x}" for u in _utf16(ch)))
        else:
            out.append(json.dumps(ch, ensure_ascii=False)[1:-1])
    out.append('"')
    return "".join(out)


def _utf16(ch: str) -> list[int]:
    b = ch.encode("utf-16-be")
    return [int.from_bytes(b[i:i + 2], "big") for i in range(0, len(b), 2)]


def escape_token(v: str, words: list[str]) -> str:
    occ = hits(v, words)
    tok = encode(v, {(a + b - 1) // 2 for a, b in occ})
    if hits(tok, words):
        tok = encode(v, {k for a, b in occ for k in range(a, b)})
    if hits(tok, words):
        raise Refused("could not escape a field so that no blocked substring remains")
    return tok


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def escape_text(text: str, words: list[str], clone: Path | None = None) -> tuple[str, list[dict], list[dict]]:
    """(stored text, verbatim occurrences, prose occurrences). Refuses on a blocked substring outside the verbatim
    fields unless it is a prose field tied to them or citing a source line (module docstring)."""
    obj = json.loads(text)
    values, keys = scan(text)
    for path, key in keys:
        if hits(key, words):
            raise Refused(f"a key under {path_str(path)} holds a blocked substring; keys are never escaped")
    verbatim = [(path, v) for path, _, _, v in values if allowed(path) and hits(v, words)]
    edits, occurrences, prose = [], [], []
    for path, start, end, v in values:
        if not hits(v, words):
            continue
        kind = allowed(path)
        if kind is not None:
            check_not_a_word(path_str(path), v, words)
            occurrences.append({"json_path": path_str(path), **location(obj, path, kind)})
        else:
            prose.append(prose_entry(obj, path, v, verbatim, words, clone))
        edits.append((start, end, escape_token(v, words)))
    out, last = [], 0
    for start, end, tok in edits:
        out += [text[last:start], tok]
        last = end
    stored = "".join(out) + text[last:]
    if hits(stored, words):
        raise Refused("the stored text still holds a blocked substring")
    if json.loads(stored) != obj:
        raise Refused("internal error: the parsed value changed")
    return stored, occurrences, prose


def map_path(stored: Path) -> Path:
    return stored.with_name(stored.name + ".escapes.json")


def run_escape(src: Path, words: list[str], out: Path | None, clone: Path | None = None) -> int:
    raw = src.read_bytes()
    stored, occ, prose = escape_text(raw.decode("utf-8"), words, clone)
    dest = out or src
    dest.write_bytes(stored.encode("utf-8"))
    m = {"what": "JSON \\u escapes of text a repository word filter blocks (escape_blocked.py); decoded text "
                 "not stored here", "file": dest.name, "original_sha256": sha(raw),
         "stored_sha256": sha(stored.encode("utf-8")), "escaped_fields": len(occ), "occurrences": occ}
    if prose:
        m["escaped_prose_fields"] = len(prose)
        m["prose_occurrences"] = prose
    map_path(dest).write_text(json.dumps(m, indent=1) + "\n")
    cited = sum(1 for p in prose if "cited_source" in p)
    print(f"{dest.name}: {len(occ)} verbatim and {len(prose)} prose field(s) escaped ({cited} citing a source "
          f"line); map {map_path(dest).name}")
    return 0


# ------------------------------------------------------------ verify

def _source(clone: Path, file: str) -> str:
    p = clone / file
    if not p.is_file() and file.startswith("src/"):
        p = clone / file[4:]
    if not p.is_file():
        raise Refused(f"source file not found in the clone: {file}")
    return p.read_bytes().decode("utf-8", errors="surrogateescape")


def _line_starts(src: str) -> list[int]:
    starts = [0]
    for i, ch in enumerate(src):
        if ch == "\n":
            starts.append(i + 1)
    starts.append(len(src) + 1)
    return starts


def found_at(src: str, text: str, occ: dict) -> bool:
    st = _line_starts(src)
    if "line" in occ:
        ln = occ["line"]
        if not 1 <= ln < len(st):
            return False
        lo, hi = st[ln - 1], st[ln]
        i = src.find(text, lo)
        return 0 <= i < hi
    a, b = occ["lines"]
    if not 1 <= a <= b < len(st):
        return False
    return text in src[st[a - 1]:st[b] - 1]


def run_verify(stored_path: Path, clone: Path, words: list[str] | None) -> int:
    raw = stored_path.read_bytes()
    m = json.loads(map_path(stored_path).read_text())
    if sha(raw) != m["stored_sha256"]:
        raise Refused("stored file sha256 differs from the escape map")
    obj = json.loads(raw)
    per_file: Counter = Counter()
    paths = set()
    for occ in m["occurrences"]:
        jp = occ["json_path"]
        path = _parse_path(jp)
        kind = allowed(path)
        if kind is None:
            raise Refused(f"{jp}: not a verbatim-source field")
        if location(obj, path, kind) != {k: v for k, v in occ.items() if k != "json_path"}:
            raise Refused(f"{jp}: recorded location differs from the record")
        if words is not None:
            check_not_a_word(jp, get(obj, path), words)
        if not found_at(_source(clone, occ["file"]), get(obj, path), occ):
            raise Refused(f"{jp}: decoded text not found at {occ['file']}:{occ.get('line', occ.get('lines'))}")
        per_file[occ["file"]] += 1
        paths.add(jp)
    verbatim_paths = set(paths)
    values, _ = scan(raw.decode("utf-8"))
    verbatim = [(p, v) for p, _, _, v in values if path_str(p) in verbatim_paths]
    prose = m.get("prose_occurrences", [])
    if m.get("escaped_prose_fields", 0) != len(prose):
        raise Refused("escaped_prose_fields differs from the number of prose occurrences")
    files = named_files(obj)
    for po in prose:
        jp = po["json_path"]
        path = _parse_path(jp)
        if not prose_field(path) or not isinstance(get(obj, path), str):
            raise Refused(f"{jp}: not a prose string field")
        v = get(obj, path)
        sc = scope(path)
        riders, cited = po.get("rides_on", []), po.get("cited_source", [])
        if set(po) - {"json_path", "rides_on", "cited_source"} or not (riders or cited) \
                or ("rides_on" in po and not riders) or ("cited_source" in po and not cited):
            raise Refused(f"{jp}: a prose occurrence needs a non-empty rides_on or cited_source")
        if any(r not in verbatim_paths or _parse_path(r)[:len(sc)] != sc for r in riders):
            raise Refused(f"{jp}: rides_on must name escaped verbatim fields within {path_str(sc)}")
        for c in cited:
            a, b = c["start"], c["end"]
            ok = (set(c) == {"file", "line", "start", "end"} and c["file"] in files and 0 <= a < b <= len(v)
                  and all(ch in IDENT_CHARS for ch in v[a:b]) and (a == 0 or v[a - 1] not in IDENT_CHARS)
                  and (b == len(v) or v[b] not in IDENT_CHARS))
            if not ok:
                raise Refused(f"{jp}: cited_source must give an identifier span of the value and a file the "
                              "record names")
            lines = _source(clone, c["file"]).split("\n")
            if not (1 <= c["line"] <= len(lines) and ident_on_line(lines[c["line"] - 1], v[a:b])):
                raise Refused(f"{jp}: the cited identifier is not at {c['file']}:{c['line']}")
        if words is not None and prose_entry(obj, path, v, verbatim, words, clone) != po:
            raise Refused(f"{jp}: the prose tie or citation does not hold")
        paths.add(jp)
    if words is not None:
        want = {path_str(p) for p, _, _, v in values if hits(v, words)}
        if want != paths:
            raise Refused(f"escape map lists {len(paths)} field(s), the record has {len(want)} with a blocked "
                          "substring")
    for f, n in sorted(per_file.items()):
        print(f"{f}: {n}")
    print(f"verified {sum(per_file.values())} escaped field(s) in {len(per_file)} source file(s)")
    if prose:
        n_cited = sum(1 for p in prose if "cited_source" in p)
        print(f"{len(prose) - n_cited} prose field(s) tied to them, {n_cited} citing a source line")
    return 0


def _parse_path(jp: str) -> tuple:
    if not jp.startswith("$"):
        raise Refused(f"bad json_path {jp!r}")
    out, i = [], 1
    while i < len(jp):
        if jp[i] == "[":
            j = jp.index("]", i)
            out.append(int(jp[i + 1:j]))
            i = j + 1
        elif jp[i] == ".":
            j = i + 1
            while j < len(jp) and jp[j] not in ".[":
                j += 1
            out.append(jp[i + 1:j])
            i = j
        else:
            raise Refused(f"bad json_path {jp!r}")
    return tuple(out)


def main(argv: list[str]) -> int:
    args = list(argv)
    opts = {}
    for flag in ("--words", "--out", "--clone"):
        if flag in args:
            i = args.index(flag)
            opts[flag] = Path(args[i + 1])
            del args[i:i + 2]
    verify = "--verify" in args
    if verify:
        args.remove("--verify")
    if len(args) != 1 or (verify and "--clone" not in opts) or (not verify and "--words" not in opts):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        words = read_words(opts["--words"]) if "--words" in opts else None
        if verify:
            return run_verify(Path(args[0]), opts["--clone"], words)
        return run_escape(Path(args[0]), words, opts.get("--out"), opts.get("--clone"))
    except Refused as e:
        print(f"refused: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
