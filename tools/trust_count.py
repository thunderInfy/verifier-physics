"""Usage: python3 tools/trust_count.py [REPO_ROOT] [--missing]

The Size table of docs/TRUST.md, recounted by the rule that file states: lines that are not blank, not a comment
and not part of a docstring, attributed to the top-level function or class they sit in (a method the table lists
by itself, `Class.method`, is counted apart from its class); module-level statements are the file's "(module
level)" row. Files under a `vendor/` directory (upstream code we pin, not ours) are not counted. The target and the T/U of
each function are read from the table of docs/TRUST.md: this script
counts, it classifies nothing. It also says how many top-level names of the package are not in the table and how
many names of the table are not in the code (--missing lists them). A development script: nothing imports it."""
import ast, io, re, sys, tokenize
from collections import defaultdict
from pathlib import Path

root = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), Path(__file__).resolve().parent.parent))
pkg = root / "physverify"
text = (root / "docs" / "TRUST.md").read_text()
table = text[text.index("\n## The table\n"):text.index("\n## Imports that break the rule today\n")]
cls = {}
for line in table.splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 5 or not cells[0].startswith("`") or cells[3] not in ("T", "U"):
        continue
    f = cells[0].strip("`")
    for name in re.findall(r"`([^`]+)`|(\(module level\))", cells[1]):
        cls[(f, name[0] or name[1])] = (cells[2], cells[3])

rows, missing, files = defaultdict(lambda: [0, 0, 0]), [], 0
seen = set()
for path in sorted(pkg.rglob("*.py")):
    rel = str(path.relative_to(pkg))
    if "vendor" in path.relative_to(pkg).parts:     # upstream code, pinned by sha256: "Trusted outside the package"
        continue
    src = path.read_text()
    tree = ast.parse(src)
    files += 1
    skip = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body \
                and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant) \
                and isinstance(node.body[0].value.value, str):
            skip |= set(range(node.body[0].lineno, node.body[0].end_lineno + 1))
    code = set()
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type in (tokenize.COMMENT, tokenize.NL, tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT,
                        tokenize.ENDMARKER, tokenize.ENCODING):
            continue
        code |= set(range(tok.start[0], tok.end[0] + 1))
    code -= skip
    owner = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            first = min([node.lineno] + [d.lineno for d in node.decorator_list])
            for ln in range(first, node.end_lineno + 1):
                owner[ln] = node.name
            if isinstance(node, ast.ClassDef):
                for sub in node.body:
                    if isinstance(sub, ast.FunctionDef) and (rel, f"{node.name}.{sub.name}") in cls:
                        for ln in range(sub.lineno, sub.end_lineno + 1):
                            owner[ln] = f"{node.name}.{sub.name}"
    per = defaultdict(int)
    for ln in code:
        per[owner.get(ln, "(module level)")] += 1
    names = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    names |= {k[1] for k in cls if k[0] == rel and "." in k[1]} | {"(module level)"}
    for name in sorted(names):
        n = per.get(name, 0)
        key = (rel, name)
        seen.add(key)
        if key not in cls:
            missing.append((rel, name, n))
            continue
        target, tu = cls[key]
        r = rows[target]
        if name != "(module level)":
            r[0] += 1
        r[1 if tu == "T" else 2] += n

stale = sorted(k for k in cls if k not in seen)
order = ["kernel", "domain", "io", "utils", "services", "cli"]
tot = [sum(rows[t][i] for t in order) for i in range(3)]
print(f"{files} files, {tot[0]:,} top-level functions and classes, {tot[1] + tot[2]:,} lines")
print("| target | functions | lines T | lines U |\n|---|---|---|---|")
for t in order:
    print(f"| {t} | {rows[t][0]} | {rows[t][1]:,} | {rows[t][2]:,} |")
print(f"| total | {tot[0]:,} | {tot[1]:,} | {tot[2]:,} |")
print(f"trusted share {100 * tot[1] / (tot[1] + tot[2]):.1f}%")
k = rows["kernel"][1] + rows["kernel"][2]
print(f"kernel/ would hold {k:,} lines ({round(100 * k / (tot[1] + tot[2]))}%)")
print("not in the table:", len(missing), "lines", sum(m[2] for m in missing))
print("in the table, not in the code:", len(stale))
if "--missing" in sys.argv:
    for m in missing:
        print("  missing", m)
    for s in stale:
        print("  stale", s)
