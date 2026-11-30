"""Usage: python3 -I tools/session_scan.py LOG [LOG ...] [--repo ROOT] [--show-ids v1 [v2 v3]] [--max-lines N]

What a work session named and saw of the outside sets (`benchmark/outside`, `outside_v2`, `outside_v3`,
`outside_v4`; here v1 to v4), read from the session's log. The lines of section 11 of
`benchmark/READING_POLICY_PREREG.md` were made this way. The logs are NOT in this repository and will not be:
only someone who holds them can re-make those lines with this tool.

A log is a JSON-lines file. A line may be an object with `message.content`, a list of blocks. A block with
`type: "tool_use"` is a call the session made (`name`, `input`, `id`); a block with `type: "tool_result"` is what
the session saw in answer (`tool_use_id`, `content`).

Output:
- first line: the size of each set (items, sources) and how many source ids of set 4 also occur in an earlier set
  (an overlap would make a hit ambiguous). Item ids are the `id` keys of `benchmark/<set>/items.jsonl` under ROOT
  (default: this checkout); a source id is the part of an item id before the first `:`.
- per log: the number of tool calls, and every path under an outside-set directory that a call NAMES (in the keys
  `command`, `file_path`, `path`, `pattern`, `glob` of its input; not in text the call writes, such as the content
  of a written file), with the count and the first log line.
- per log and per set: how many calls and how many results contain an item id of the set, or else (no item id of
  that set in the block) a source id, with the log line numbers. For a hit in a result: the line and name of the
  call it answers and the first 300 characters of that call's input.

What it never prints: an item id or a source id of set 4, in any mode (`--show-ids v4` is refused), and no text of
the items of set 4. For set 4 there are counts and line numbers only. Every piece of the output that comes from a
log (a path, a call's input, a log's file name) has the ids of set 4 replaced by `<id:v4>` before it is cut to
length, and a call's input is withheld whole if it holds five consecutive words of an item of set 4 (or a whole
shorter value of 12 characters or more). By default no id of any set is printed (`<id:v1>` and so on);
`--show-ids v3` lists the ids found for that set and leaves them unmasked, except an id that also contains an id
of set 4.

What it cannot see is said at the end of every run: a paraphrase, item text quoted without its id, and anything a
program run by the session read without printing it. A path is found only if it is written with the set's
directory name (`benchmark/outside...` or `outside_vN...`); a session that changed into `benchmark/outside` and
named files from there is not caught by the path scan. Ids are matched as substrings, so a short id can match
inside an unrelated word: a count is an upper bound on sightings of the id, to be checked at the line numbers.

Standard library only. A development script: nothing imports it but its test."""
import argparse
import json
import re
import sys
from pathlib import Path

SETS = {"v1": "outside", "v2": "outside_v2", "v3": "outside_v3", "v4": "outside_v4"}
SEALED = "v4"
NAMING_KEYS = ("command", "file_path", "path", "pattern", "glob")
PATH = re.compile(r"(?:benchmark/outside(?:_v[234])?|outside_v[234])(?![\w.\-])(?:/[\w.\-*/{}?\[\]]*)?")
EXCERPT = 300
SHINGLE = 5
SHORT_VALUE = 12


def load_ids(root):
    """{set: (item ids, source ids)}; a set without an items file is empty."""
    out = {}
    for tag, d in SETS.items():
        items, sources = set(), set()
        p = root / "benchmark" / d / "items.jsonl"
        if p.is_file():
            for line in p.read_text(encoding="utf-8").splitlines():
                try:
                    i = json.loads(line).get("id")
                except (ValueError, AttributeError):
                    continue
                if isinstance(i, str) and i:
                    items.add(i)
                    sources.add(i.split(":")[0])
        out[tag] = (items, sources - {""})
    return out


def words(s):
    return re.findall(r"\w+", s.lower())


def sealed_text(root):
    """Word shingles and short whole values of the items of the sealed set, to keep its text out of the output."""
    shingles, short = set(), set()

    def walk(v, key=None):
        if isinstance(v, dict):
            for k, x in v.items():
                walk(x, k)
        elif isinstance(v, list):
            for x in v:
                walk(x, key)
        elif isinstance(v, str) and key != "id":
            w = words(v)
            if len(w) >= SHINGLE:
                shingles.update(tuple(w[i:i + SHINGLE]) for i in range(len(w) - SHINGLE + 1))
            elif len(v.strip()) >= SHORT_VALUE:
                short.add(v.strip())

    p = root / "benchmark" / SETS[SEALED] / "items.jsonl"
    if p.is_file():
        for line in p.read_text(encoding="utf-8").splitlines():
            try:
                walk(json.loads(line))
            except ValueError:
                continue
    return shingles, short


def holds_sealed_text(s, shingles, short):
    if any(v in s for v in short):
        return True
    w = words(s)
    return any(tuple(w[i:i + SHINGLE]) in shingles for i in range(len(w) - SHINGLE + 1))


def make_mask(ids, show):
    """Replace every id of a set that is not shown by <id:set>; the sealed set first, so that an id of a shown set
    that contains one of its ids is masked too."""
    table = []
    for tag in [SEALED] + [t for t in SETS if t != SEALED and t not in show]:
        for i in sorted(ids[tag][0] | ids[tag][1], key=len, reverse=True):
            table.append((i, "<id:%s>" % tag))

    def mask(s):
        for i, label in table:
            if i in s:
                s = s.replace(i, label)
        return s
    return mask


def blocks(path):
    """(line number, block) for every tool_use and tool_result block; lines that are not JSON are skipped."""
    with open(path, encoding="utf-8", errors="replace") as f:
        for n, line in enumerate(f, 1):
            try:
                o = json.loads(line)
            except ValueError:
                continue
            msg = o.get("message") if isinstance(o, dict) else None
            content = msg.get("content") if isinstance(msg, dict) else None
            if not isinstance(content, list):
                continue
            for b in content:
                if isinstance(b, dict) and b.get("type") in ("tool_use", "tool_result"):
                    yield n, b


def lines_text(ns, cap):
    ns = sorted(set(ns))
    more = " (+%d more)" % (len(ns) - cap) if len(ns) > cap else ""
    return ", ".join(str(n) for n in ns[:cap]) + more


def scan(path, ids, mask, sealed, show, cap, out):
    n_calls = 0
    named = {}
    calls = {}
    hits = {tag: {"call_item": [], "call_source": [], "result_item": [], "result_source": []} for tag in SETS}
    answered = {tag: [] for tag in SETS}
    found = {tag: set() for tag in SETS}
    for n, b in blocks(path):
        if b["type"] == "tool_use":
            n_calls += 1
            inp = b.get("input") if isinstance(b.get("input"), dict) else {}
            calls[b.get("id")] = (n, str(b.get("name")), inp)
            naming = " ".join(str(inp.get(k) or "") for k in NAMING_KEYS)
            for m in PATH.findall(naming):
                named.setdefault(m.rstrip("/.") or m, []).append(n)
            s = json.dumps(b.get("input"), ensure_ascii=False)
            kind = "call"
        else:
            s = json.dumps(b.get("content"), ensure_ascii=False)
            kind = "result"
        for tag, (items, sources) in ids.items():
            got = {i for i in items if i in s}
            key = "_item"
            if not got:
                got = {x for x in sources if x in s}
                key = "_source"
            if not got:
                continue
            hits[tag][kind + key].append(n)
            found[tag] |= got
            if kind == "result":
                answered[tag].append((n, b.get("tool_use_id")))

    out("== %s: %d tool calls" % (mask(Path(path).name), n_calls))
    out("   paths under an outside-set directory named by a call: %d" % len(named))
    for p in sorted(named):
        out("      %s  %d, first at line %d" % (mask(p), len(named[p]), named[p][0]))
    for tag in SETS:
        h = hits[tag]
        if not any(h.values()):
            out("   %s: no id in any call or result" % tag)
            continue
        out("   %s:" % tag)
        for key, label in (("call_item", "calls with an item id"), ("call_source", "calls with a source id only"),
                           ("result_item", "results with an item id"),
                           ("result_source", "results with a source id only")):
            if h[key]:
                out("      %s: %d, at lines %s" % (label, len(h[key]), lines_text(h[key], cap)))
        for n, use_id in answered[tag][:cap]:
            call = calls.get(use_id)
            if call is None:
                out("      result at line %d answers a call that is not in this log" % n)
                continue
            raw = json.dumps(call[2], ensure_ascii=False)
            if holds_sealed_text(raw, *sealed):
                shown = "(input withheld: it holds text of set 4)"
            else:
                shown = mask(raw)[:EXCERPT]
            out("      result at line %d answers the call at line %d, %s: %s" % (n, call[0], mask(call[1]), shown))
        if len(answered[tag]) > cap:
            out("      (+%d more results)" % (len(answered[tag]) - cap))
        if tag in show:
            sealed_ids = ids[SEALED][0] | ids[SEALED][1]
            ok = sorted(i for i in found[tag] if not any(x in i for x in sealed_ids))
            out("      ids found: %s" % (", ".join(ok) or "none"))
            if len(ok) < len(found[tag]):
                out("      (%d more not shown: they contain an id of set 4)" % (len(found[tag]) - len(ok)))


def main(argv=None):
    ap = argparse.ArgumentParser(description="What a session named and saw of the outside sets, from its log.")
    ap.add_argument("logs", nargs="+", metavar="LOG")
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parent.parent), metavar="ROOT")
    ap.add_argument("--show-ids", nargs="+", default=[], metavar="SET",
                    help="print the ids found for these sets (v1 v2 v3; never v4)")
    ap.add_argument("--max-lines", type=int, default=12, metavar="N",
                    help="line numbers and answered calls printed per row (default 12)")
    args = ap.parse_args(argv)
    if SEALED in args.show_ids or SETS[SEALED] in args.show_ids:
        print("refused: the ids of set 4 are never printed (--show-ids takes v1, v2, v3)", file=sys.stderr)
        return 2
    bad = [s for s in args.show_ids if s not in SETS]
    if bad:
        print("refused: --show-ids takes v1, v2, v3; got %s" % " ".join(bad), file=sys.stderr)
        return 2

    root = Path(args.repo)
    ids = load_ids(root)
    sealed = sealed_text(root)
    mask = make_mask(ids, set(args.show_ids))
    earlier = set().union(*(ids[t][1] for t in SETS if t != SEALED))
    print("set sizes (items, sources): %s | source ids of set 4 that also occur in an earlier set: %d" % (
        ", ".join("%s (%d, %d)" % (t, len(ids[t][0]), len(ids[t][1])) for t in SETS),
        len(ids[SEALED][1] & earlier)))
    missing = [t for t in SETS if not ids[t][0]]
    if missing:
        print("no item ids read for: %s (nothing can be found for a set without ids)" % ", ".join(missing))
    status = 0
    for path in args.logs:
        try:
            scan(path, ids, mask, sealed, set(args.show_ids), max(args.max_lines, 0), print)
        except OSError as ex:
            print("== %s: cannot be read (%s)" % (mask(Path(path).name), type(ex).__name__))
            status = 1
    print("Not visible to this scan: a paraphrase of an item; item text quoted without its id; anything a program "
          "run by the session read without printing it. Ids are matched as substrings; a path is found only where "
          "a call writes the set's directory name.")
    return status


if __name__ == "__main__":
    sys.exit(main())
