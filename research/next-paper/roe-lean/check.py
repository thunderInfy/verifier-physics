"""The depth-positivity bound of Roe's scheme in Lean: two sign cases, and the lower bound conditional on all leaves.

    uv run python research/next-paper/roe-lean/check.py write     # the generated files and cells.sha256
    uv run python research/next-paper/roe-lean/check.py build     # compile what changed, in order, timed
    uv run python research/next-paper/roe-lean/check.py measure   # one timed run of every module (add --fresh to start over)
    uv run python research/next-paper/roe-lean/check.py mutants   # changed bytes and changed data: these must fail
    uv run python research/next-paper/roe-lean/check.py estimate  # all leaves, from the recorded times

`--packages DIR` is a `.lake/packages` with a built Mathlib (default: lean/.lake/packages). It is only read. Our own
modules and scratch files go to lean/.lake/build/roe-lean. Nothing in this script is trusted by the theorems except the
copy of the bytes, which `write` makes and tests/test_roe_lean.py compares with the disk.

The modules Left1 ... Right8, one for each shared cell and sign case, are 1.4 MB of generated text and not in git. The
same holds for the two largest and the 22 smallest cells of the other cases (names like Rmp1_3: face, signs, case, cell).
`build` writes them to the scratch directory, and cells.sha256 holds their hashes.
"""
import argparse
import ast
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

import leaves

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEAN = ROOT / "lean"
OUT = LEAN / ".lake/build/roe-lean"
FIXTURES = HERE.parent / "derived-cfl/fixtures"
PROBLEM = FIXTURES / "problem.json"
READER = ROOT / "research/milestone-burgers/SpecReader.lean"
RECORD = HERE / "runs.json"
HEADER = "import Mathlib.Data.Real.Sqrt\n"
HASHES = HERE / "cells.sha256"
WRITTEN = ["SpecReader", "Statement", "RoeProblem", "Failing", "Face", "Checker", "SignCase", "RightCase"]


def tree(text: str, names: list[str]) -> str:
    """The formula as a Lean term. If Python and the reader disagree on a text, `reads` fails."""
    def go(e) -> str:
        match e:
            case ast.Name(id=n):
                return f"(.var {names.index(n)})"
            case ast.Constant(value=int(n)):
                return f"(.num {n})"
            case ast.UnaryOp(op=ast.USub(), operand=x):
                return f"(.neg {go(x)})"
            case ast.BinOp(left=x, op=ast.Pow(), right=ast.Constant(value=int(n))):
                return f"(.pow {go(x)} {n})"
            case ast.BinOp(left=x, op=op, right=y):
                return f"(.{ {'Add': 'add', 'Sub': 'sub', 'Mult': 'mul', 'Div': 'div'}[type(op).__name__]} {go(x)} {go(y)})"
            case ast.Call(func=ast.Name(id="sqrt" | "abs" | "min" as f), args=xs):
                return f"(.{f} {' '.join(map(go, xs))})"
        raise ValueError(f"not in the fragment: {ast.dump(e)}")
    return go(ast.parse(text.strip().replace("^", "**"), mode="eval").body)


def problem_source(raw: bytes, name: str) -> str:
    q = json.loads(raw)
    (g,), (a, b) = q["parameters"], q["state"]
    cell, pair = [a, b, g], [a + "L", b + "L", a + "R", b + "R", g]
    rows = [raw[i:i + 64] for i in range(0, len(raw), 64)]
    return (HERE / "Problem.lean.in").read_text() % {
        "name": name, "count": len(raw),
        "rows": ",\n".join(f"  ({len(r)}, 0x{r.hex()})" for r in rows),
        "f0": tree(q["flux"][0], cell), "f1": tree(q["flux"][1], cell),
        "F0": tree(q["numerical_flux"][0], pair), "F1": tree(q["numerical_flux"][1], pair),
        "speed": tree(q["speed"], cell),
        "pairs": ", ".join("({}, {})".format(*(tree(s, pair) for s in c.split("<"))) for c in q["pair_hypotheses"]),
        "positive": [[a, b].index(n) for n in q["domain"]] + [2],
        "keep": str(q["keep_positive"] == b).lower()}


def lean(packages: Path, path: Path, *args: str) -> dict:
    """One Lean process under /usr/bin/time -v. Modules next to the file come before those of the build."""
    paths = [path.parent, OUT, *sorted(packages.glob("*/.lake/build/lib/lean"))]
    env = os.environ | {"LEAN_PATH": os.pathsep.join(map(str, paths))}
    p = subprocess.run(["/usr/bin/time", "-v", "lean", "-j2", "-DwarningAsError=true", *args, str(path)], cwd=LEAN,
                       env=env, capture_output=True, text=True)
    clock = re.search(r"Elapsed.*: ([\d:.]+)$", p.stderr, re.M)[1]
    wall = 0.0
    for part in clock.split(":"):
        wall = 60 * wall + float(part)
    kb = re.search(r"Maximum resident set size \(kbytes\): (\d+)", p.stderr)[1]
    return {"exit": p.returncode, "wall_s": round(wall, 2), "peak_kb": int(kb),
            "output": p.stdout.replace(str(path), path.name)}


def record(part: str, value) -> None:
    old = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    RECORD.write_text(json.dumps(old | {part: value}, indent=1, ensure_ascii=False) + "\n")


def texts() -> dict[str, str]:
    """Every module in the order of the build."""
    return {name: HEADER + READER.read_text() if name == "SpecReader" else (HERE / f"{name}.lean").read_text()
            for name in WRITTEN} | leaves.sources(FIXTURES.parent)


def singles() -> dict[str, str]:
    """The two largest cells, and the smallest cell of each of the 22 cases that are not proved."""
    out = {}
    for sign, case, k, *_ in [*leaves.LARGEST, *leaves.smallest(FIXTURES.parent)]:
        out |= leaves.single(FIXTURES.parent, sign, case, k)
    return out


def later() -> dict[str, str]:
    """The modules of the conditional theorem, after those of `texts`."""
    folder, one = FIXTURES.parent, singles()
    big = {name: one.pop(name) for name in list(one)[:len(leaves.LARGEST)]}
    own = lambda *names: {name: (HERE / f"{name}.lean").read_text() for name in names}
    return own("Systems") | {"CellsNeg": leaves.negative_source(folder)} | big | own("Links", "Coverage") | {
        "Outer": leaves.outer_source(folder)} | own("LowerBound") | one


def generated() -> dict[Path, str]:
    """The files that `write` makes and git keeps."""
    cells = leaves.sources(FIXTURES.parent)
    hashes = "".join(f"{hashlib.sha256(t.encode()).hexdigest()}  {name}.lean\n" for name, t in [*cells.items(), *singles().items()])
    return {HERE / "RoeProblem.lean": problem_source(PROBLEM.read_bytes(), str(PROBLEM.relative_to(ROOT))),
            HERE / "Cells.lean": cells["Cells"], HERE / "SignCases.lean": cells["SignCases"], HASHES: hashes,
            HERE / "CellsNeg.lean": leaves.negative_source(FIXTURES.parent),
            HERE / "Outer.lean": leaves.outer_source(FIXTURES.parent)}


def build(packages: Path, everything: bool) -> bool:
    """Compile what changed since the last build, and everything that imports it. `--all` compiles every module."""
    done = json.loads(RECORD.read_text()).get("build", {}) if RECORD.exists() and not everything else {}
    modules = texts() | later()
    for name, text in modules.items():
        path = OUT / f"{name}.lean"
        if name in done and path.exists() and path.read_text() == text:
            continue
        path.write_text(text)
        stale = {name}
        for other, its in modules.items():
            if stale & {other, *re.findall(r"^import (\w+)$", its, re.M)}:
                stale.add(other)
                done.pop(other, None)
        record("build", done)
        r = lean(packages, path, "-o", str(OUT / f"{name}.olean"))
        print(name, r["exit"], r["wall_s"], "s", r["peak_kb"], "kB\n" + r["output"], flush=True)
        if r["exit"]:
            return False
        done[name] = r
        record("build", done)
    return True


def measure(packages: Path, fresh: bool) -> bool:
    """One more run, up to three. Also an empty file with the imports of a cell, to see what they cost."""
    runs = [] if fresh else json.loads(RECORD.read_text()).get("measure", [])
    assert len(runs) < 3, "three runs are on record"
    empty = OUT / "Empty.lean"
    empty.write_text("import RightCase\nimport Cells\n")
    run = {}
    for name in [*texts(), "Empty"]:
        r = lean(packages, OUT / f"{name}.lean", "-o", str(OUT / f"{name}.olean"))
        run[name] = {k: r[k] for k in ("exit", "wall_s", "peak_kb")}
        print(name, *run[name].values(), flush=True)
        record("measure", [*runs, run])
    return all(not r["exit"] for r in run.values())


def estimate() -> None:
    """Seconds for all 24 cases, from the median run of each module. Within a kind (root in the target or not) the time of
    the cells of the proved case grows with the leaves or with the multiplier entries, whichever gives more."""
    runs = json.loads(RECORD.read_text())["measure"]
    wall = {name: sorted(r[name]["wall_s"] for r in runs)[len(runs) // 2] for name in runs[0]}
    counts = leaves.counts(FIXTURES.parent)
    result = {}
    for face, (case, file, *_) in leaves.CASES.items():
        own = next(r for r in counts if r[0] == 1 and r[1] == case)
        kind = [r for r in counts if r[4] == own[4]]
        cells = sum(t for name, t in wall.items() if re.fullmatch(face + r"\d", name))
        by_leaves = sum(sum(r[2].values()) for r in kind) / sum(own[2].values())
        by_entries = sum(r[3] for r in kind) / own[3]
        result[face] = {"cells_s": round(cells, 2), "by_leaves": round(by_leaves, 3), "by_entries": round(by_entries, 3),
                        "all_cells_s": round(cells * max(by_leaves, by_entries)), "link_s": wall[file],
                        "all_links_s": round(len(kind) * wall[file])}
    links = {file for _, file, *_ in leaves.CASES.values()}
    result["once_s"] = round(sum(wall[n] for n in [*WRITTEN, "Cells", "SignCases"] if n not in links))
    result["total_s"] = result["once_s"] + sum(result[f][k] for f in leaves.CASES for k in ("all_cells_s", "all_links_s"))
    result["peak_kb"] = max(r["peak_kb"] for run in runs for r in run.values())
    # The same with the largest cell of each kind added, and with that cell alone.
    built, rows = json.loads(RECORD.read_text())["build"], {r[:2]: r[2] for r in leaves.by_cell(FIXTURES.parent)}
    for face, (sign, case, k) in zip(leaves.CASES, leaves.LARGEST):
        own = next(r for r in counts if r[0] == 1 and r[1] == leaves.CASES[face][0])
        kind, (n, entries) = [r for r in counts if r[4] == own[4]], rows[sign, case][k - 1]
        n, name = sum(n.values()), f"{leaves.case_name(sign, case)}_{k}"
        new = {"cell": name, "leaves": n, "entries": entries, "wall_s": built[name]["wall_s"], "peak_kb": built[name]["peak_kb"]}
        for what, base in (("all_cells_s", (sum(own[2].values()), own[3], result[face]["cells_s"])), ("alone_all_cells_s", (0, 0, 0))):
            ratio = max(sum(sum(r[2].values()) for r in kind) / (base[0] + n), sum(r[3] for r in kind) / (base[1] + entries))
            new[what] = round((base[2] + new["wall_s"]) * ratio)
        result[f"{face}_largest"] = new
    fixed = result["total_s"] - sum(result[f]["all_cells_s"] for f in leaves.CASES)
    for what in ("all_cells_s", "alone_all_cells_s"):
        result["total_with_largest_s" if what == "all_cells_s" else "total_largest_alone_s"] = fixed + sum(
            result[f"{f}_largest"][what] for f in leaves.CASES)
    record("estimate", result)
    print(json.dumps(result, indent=1))


# Changed inputs. In the bytes: the first `2*sqrt(...)` under the depth flux becomes `3*sqrt(...)`. In the data of the hard
# case, cell 1: phi at one generator, or the largest multiplier entry of the first leaf with multipliers. A certificate has
# slack, and any phi and multiplier that satisfy the checks are a proof. So two of these changes pass, and that is correct.
FLUX = (b"*(hR - hL))/(2*sqrt(", b"*(hR - hL))/(3*sqrt(")


def cell1(phi=(0, 10), entry=10) -> tuple[str, list[str]]:
    """Cell 1 of the hard case, and the kind of each theorem. `phi=(k, n)`: phi at generator k becomes n/10 of what it is;
    `entry=n` likewise. The generators below the root are worked out from the changed root, so a changed phi reaches the
    leaves."""
    gens, tree = leaves.trees(FIXTURES.parent, leaves.RIGHT)[0]
    gens = [list(v) for v in gens]
    gens[phi[0]][3] = gens[phi[0]][3] * phi[1] // 10
    seen = []

    def go(t):
        if t[0] == "split":
            return *t[:5], go(t[5]), go(t[6])
        if t[0] == "mult" and not seen:
            seen.append(t)
            return t[0], scaled(t[1], entry)
        return t
    text = leaves.module("Right", 1, gens, go(tree)).replace("cell1.root", f"(Cell.root {leaves.cell(gens)})")
    return text, leaves.nodes(gens, tree, "sysR")[1]


def scaled(term: str, tenths: int) -> str:
    """The largest entry of the multipliers, not of the leading factor or the root bounds."""
    head, tail = term.split("[(", 1)
    big = max(re.findall(r"\.c (\d+)\)", tail), key=int)
    return head + "[(" + tail.replace(f".c {big})", f".c {int(big) * tenths // 10})", 1)


def refuted(packages: Path, text: str, failing: list[str], folder: Path = OUT) -> bool:
    """The kernel evaluates the failing checks to `false`. So they do not fail for a limit or an error of another kind."""
    found = {m[1]: (m[2], m[3]) for m in
             re.finditer(r"theorem (n\d+) : Passes (?:sysR|\(Case.mk [^)]*\)\.system) (.*) :=\n  \.leaf (.*) \(by decide \+kernel\)", text)}
    system = re.search(r"theorem n1 : Passes (sysR|\(Case.mk [^)]*\)\.system) ", text)[1]
    path = folder / "Refuted.lean"
    path.write_text(("import RightCase" if system == "sysR" else "import Systems") + "\nnamespace OneStep\n"
                    "open Cone Cone.Poly\n" + "".join("example : check {2} {1} {0} = false := by decide +kernel\n".format(
                        *found[n], system) for n in failing) + "end OneStep\n")
    return lean(packages, path)["exit"] == 0


def swap(text, old, new):
    assert old in text
    return text.replace(old, new, 1)


def mutants(packages: Path) -> bool:
    """The unchanged first cell and the two changes marked as slack must compile. Every other entry must not."""
    raw, name = PROBLEM.read_bytes(), str(PROBLEM.relative_to(ROOT))
    good, bad = problem_source(raw, name), problem_source(swap(raw, *FLUX), name)
    table = lambda text: text[text.index("unpackAll ["):text.index("theorem size")]
    first, kinds = cell1()
    entries = {"cell 1, unchanged": first,
               "phi of cell 1, generator 1, less 10 % (slack)": cell1(phi=(0, 9))[0],
               "phi of cell 1, generator 2, less 10 %": cell1(phi=(1, 9))[0],
               "a multiplier of cell 1, more 10 % (slack)": cell1(entry=11)[0],
               "a multiplier of cell 1, less 10 %": cell1(entry=9)[0],
               "flux coefficient in the bytes only": swap(
                   good, table(good), table(bad)).replace("#print axioms reads", "-- accepted by the reader? equal to p?\n"
                   "#eval ((readProblem bytes).isSome, decide (readProblem bytes = some p))"),
               "flux coefficient in the bytes, formula trees written again": bad}
    path, done, ok = OUT / "Mutant.lean", {}, True
    for what, text in entries.items():
        assert (text == first) == (what == "cell 1, unchanged")
        path.write_text(text)
        r = lean(packages, path)
        row = {"exit": r["exit"], "output": r["output"][:1500]}
        if "cell 1" in what:        # which theorems fail, and what they check
            lines = text.split("\n")
            hit = [int(n) for n in re.findall(r"^Mutant\.lean:(\d+):\d+: error", r["output"], re.M)]
            names = [re.match(r"theorem n(\d+)", lines[n - 2]) for n in hit]
            row["failing"] = [f"n{m[1]} {kinds[int(m[1]) - 1]}" if m else "other" for m in names]
            if hit:
                row["checks_are_false"] = refuted(packages, text, [x.split()[0] for x in row["failing"]])
        done[what] = row
        print(what, row["exit"], row.get("failing", ""), row.get("checks_are_false", ""), row["output"][:700], flush=True)
        ok &= (r["exit"] == 0) == ("unchanged" in what or "slack" in what) and row.get("checks_are_false", True)
        record("mutants", done)
    return ok


# The same for the conditional theorem. One sign in Systems.lean, then the smallest cell of an unproved case, and the links to
# the flux, which are proved for every case at once. For each change: must the cell pass, must the links compile? A cell
# passes if the changed inequality is weaker or not used by its tree. The links compile if a changed constraint still holds.
LEFT = "(smul (873005580288 * sg k.mid) (f 1)), c 0)", "(smul (-873005580288 * sg k.mid) (f 1)), c 0)"
SIGNS = {
    "Rpm1_1": ("the sign of the flux in (R), both speeds negative", False, False,
               "(smul (-1048576 * sg k.nb) (mul (mul (f 4) (f 4)) (f 5))), c 0)",
               "(smul (1048576 * sg k.nb) (mul (mul (f 4) (f 4)) (f 5))), c 0)"),
    "Lpm1_8": ("the sign of the flux in (L), both speeds negative, v2 > 0", False, False, *LEFT),
    "Lmp1_1": ("the same change for v2 < 0, where it gives a weaker inequality", True, False, *LEFT),
    "Lmm0_4": ("a sign in the rational part, one speed of each sign", False, False, "| true => smul (-2) (mul", "| true => smul 2 (mul"),
    "Rpp0_3": ("the larger speed is positive instead of the smaller negative: true, but the tree needs the other", False, True,
               "| true, true, .mixed => [speed s t f (-1) true]", "| true, true, .mixed => [speed s t f 1 true]"),
    "Rmm0_4": ("the smaller speed is negative instead of the larger positive: true, and the tree uses neither", True, True,
               "| false, false, .mixed => [speed s t f 1 true]", "| false, false, .mixed => [speed s t f (-1) true]"),
    "Rpp1_3": ("the smaller speed is negative instead of positive: false, and the tree does not use it", True, False,
               "| _, _, .pos => [", "| true, true, .pos => [speed s t f (-1) false]\n  | _, _, .pos => [")}
# One entry of the outer cells or cuts: (list of cells, cuts).
OUTER = {
    "unchanged": ("cells", "cut"),
    "cell 3, v2 > 0: (2, 5, 8) becomes (2, 5, 9)": ("(cells.set 2 ⟨cell3.v1, (2, 5, 9, cell3.v2.2.2.2), cell3.v3⟩)", "cut"),
    "cell 2, v2 < 0: (0, 3, 4) becomes (0, 3, 5)":
        ("(negCells.set 1 ⟨negCell2.v1, (0, 3, 5, negCell2.v2.2.2.2), negCell2.v3⟩)", "negCut"),
    "a kept cell is claimed to be empty": ("cells", "(.split 2 0 1 1 [1, 0, 1] (.drop 1) (.drop 1))"),
    "phi of cell 3 becomes 0 (coverage does not read phi)": ("(cells.set 2 ⟨cell3.v1, (2, 5, 8, 0), cell3.v3⟩)", "cut")}


def mutants_later(packages: Path) -> bool:
    """Coverage with a changed cell must be refuted. With a changed sign in a system, its small cell and the links to the
    flux must pass or fail as listed in SIGNS, and the failing checks of a cell must be false."""
    folder, done, ok, one = OUT / "mutant", {}, True, singles()
    folder.mkdir(exist_ok=True)
    path = folder / "Mutant.lean"
    for what, (cells, cut) in OUTER.items():
        for value in ("true", "false"):
            path.write_text(f"import Outer\nnamespace OneStep\n"
                            f"example : Cut.check {cells} {cut} start = {value} := by decide +kernel\nend OneStep\n")
            r = lean(packages, path)
            done.setdefault(what, {})[f"is_{value}"] = r["exit"] == 0
        ok &= done[what] == {"is_true": "unchanged" in what or "phi" in what, "is_false": not ("unchanged" in what or "phi" in what)}
        print(what, done[what], flush=True)
        record("mutants_conditional", done)
    for name, (what, cell_passes, links_pass, old, new) in SIGNS.items():
        system = folder / "Systems.lean"
        system.write_text(swap((HERE / "Systems.lean").read_text(), old, new))
        assert (r := lean(packages, system, "-o", str(folder / "Systems.olean")))["exit"] == 0, r["output"]
        path.write_text(one[name])
        r = lean(packages, path)
        lines = one[name].split("\n")
        hit = [int(n) for n in re.findall(r"^Mutant\.lean:(\d+):\d+: error", r["output"], re.M)]
        failing = [re.match(r"theorem (n\d+)", lines[n - 2])[1] for n in hit]
        kinds = [re.match(r"  \.leaf \(\.(\w+)", lines[n - 1])[1] for n in hit]
        done[f"{name}: {what}"] = row = {"exit": r["exit"], "failing": [f"{a} {b}" for a, b in zip(failing, kinds)],
                                         "checks_are_false": bool(hit) and refuted(packages, one[name], failing, folder)}
        ok &= (r["exit"] == 0) == cell_passes and row["checks_are_false"] != cell_passes
        links = folder / "Links.lean"
        links.write_text((HERE / "Links.lean").read_text())
        r = lean(packages, links)
        hit = [int(n) for n in re.findall(r"^Links\.lean:(\d+):\d+: error", r["output"], re.M)]
        above = lambda n: re.findall(r"^theorem (\w+)", "\n".join(links.read_text().split("\n")[:n]), re.M)[-1]
        row |= {"links_exit": r["exit"], "links_failing": sorted({above(n) for n in hit}), "links_output": r["output"][:600]}
        ok &= (r["exit"] == 0) == links_pass and bool(hit) != links_pass
        print(name, what, row, flush=True)
        record("mutants_conditional", done)
    for f in [*folder.glob("Systems.*"), *folder.glob("Links.*")]:      # nothing else must find a changed module
        f.unlink()
    return ok


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("what", choices=["write", "build", "measure", "mutants", "estimate"])
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    ap.add_argument("--all", action="store_true", help="build: also what has not changed")
    ap.add_argument("--fresh", action="store_true", help="measure: drop the recorded runs")
    a = ap.parse_args()
    if a.what == "write":
        for path, text in generated().items():
            path.write_text(text)
        return 0
    if a.what == "estimate":
        estimate()
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    packages = a.packages.resolve()
    ok = build(packages, a.all)
    if a.what == "measure":
        ok = ok and measure(packages, a.fresh)
    if a.what == "mutants":
        ok = ok and mutants(packages) and mutants_later(packages)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
