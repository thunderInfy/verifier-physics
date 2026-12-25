"""Link 7a: Lean reads the text of the generated C file back as the program of link 6, and link 6 holds for what it reads.

    uv run python research/lagrangian-to-code/lean/check_c_reader.py [--write]

For the harmonic oscillator, the quartic one and a sextic one:

1. Writes step.c and Chain.lean with the `write` of the pipeline. Everything about the unchanged text is the pipeline's:
   the theorems `reads_back` and `text_to_bound`, the literal, the decoder and the comparison of bytes.
2. Lean compiles that Chain.lean. The axioms are the ones it prints. Warnings are errors.
3. Lean checks one theorem for each changed text in MUTANTS, and for each other number of the first temporary in BASES:
   the reader refuses it, or reads another program. These are proofs that succeed, so a timeout or a syntax error cannot
   be mistaken for a rejection.
4. Takes `source` out of the Chain.lean that was checked, with the decoder and once more from Lean, and compares it with
   the bytes of step.c. Only then compiles that text and compares it bit for bit with Python's doubles.

Exit 0 only if all of that holds. `--write` records the run in check_c_reader.json, which tests/test_c_reader.py
compares with the files, without Lean. One Lean process at a time.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from physverify import pipeline, pipeline_family, pipeline_quartic
from physverify.pipeline import literal

HERE = Path(__file__).resolve().parent
RECORD = HERE / "check_c_reader.json"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cq = _load("check_quartic_run", HERE / "check_quartic.py")
ROOT, LEAN, sha256, refuse = cq.ROOT, cq.LEAN, cq.sha256, cq.refuse

SPACE = "PhysVerify.LagrangianToCode.CReader"
IMPORTED = tuple(pipeline.MODULES.split("\nimport "))
CASES = {"Harmonic": (pipeline, "oscillator.json"), "Quartic": (pipeline_quartic, "quartic.json"),
         "Sextic": (pipeline_family, "sextic.json")}
# where the program of link 6 is defined, if that is not the top level
NAMESPACES = {"Quartic": " PhysVerify.LagrangianToCode.Quartic"}
THEOREMS = ("reads_back", "text_to_bound")

REFUSED, ANOTHER = "refused by the reader", "read as another program"


# ---------------------------------------------------------------- the changed texts

def swap(text: str, a: str, b: str) -> str:
    """Exchange `a` and `b` everywhere."""
    return text.replace(a, "\0").replace(b, a).replace("\0", b)


def edit(old: str, new: str, count: int = 1, last: bool = False):
    """Change one occurrence (the first or the last) of `old`, which must occur `count` times."""
    def change(text: str) -> str:
        if text.count(old) != count:
            raise ValueError(f"{old!r} occurs {text.count(old)} times, not {count}")
        k = text.rindex(old) if last else text.index(old)
        return text[:k] + new + text[k + len(old):]
    return change


def before_end(new: str):
    return lambda text: text.removesuffix("}\n") + new + "}\n"


def lines(change):
    """A change to the list of lines, each with its newline."""
    def on_text(text: str) -> str:
        rows = text.splitlines(keepends=True)
        return "".join(change(rows))
    return on_text


SIGNATURE = "static inline void step(double *restrict z, const double *restrict par) {\n"
INCLUDE = "#include <math.h>\n"
HEAD = "one statement per assignment.\n"
PRODUCT = "(((4.0 / 1.0) * par[0]) * kp_ipow(par[1], 2))"

# name: (case, the change, what the reader must do). Every change starts from the real file.
MUTANTS = {
    # another order or grouping of the same operations
    "((a * b) * c) regrouped to (a * (b * c))": (
        "Harmonic", edit(PRODUCT, "((4.0 / 1.0) * (par[0] * kp_ipow(par[1], 2)))"), ANOTHER),
    "parentheses dropped, a * b * c": ("Harmonic", edit(PRODUCT, "((4.0 / 1.0) * par[0] * kp_ipow(par[1], 2))"), REFUSED),
    "(a + (b * c)) regrouped to ((a + b) * c)": (
        "Quartic", edit("t_y = (z[0] + (par[0] * t_m))", "t_y = ((z[0] + par[0]) * t_m)", 18), ANOTHER),
    "parentheses of a sum dropped": ("Quartic", edit("((z[0] + t_y) * ", "(z[0] + t_y * ", 18), REFUSED),
    "((a + b) + c) added at the end": ("Harmonic", edit("z[0] = t_qn;", "z[0] = ((t_qn + z[1]) + z[1]);"), ANOTHER),
    "a + b + c added at the end": ("Harmonic", edit("z[0] = t_qn;", "z[0] = (t_qn + z[1] + z[1]);"), REFUSED),
    # the statements
    "two assignments swapped": ("Harmonic", lines(lambda r: [*r[:-4], r[-3], r[-4], *r[-2:]]), ANOTHER),
    "final writes to z[0] and z[1] swapped": ("Quartic", lines(lambda r: [*r[:-3], r[-2], r[-3], r[-1]]), ANOTHER),
    "z[0] and z[1] exchanged": ("Harmonic", lambda t: swap(t, "z[0]", "z[1]"), ANOTHER),
    "par[0] and par[1] exchanged": ("Harmonic", lambda t: swap(t, "par[0]", "par[1]"), ANOTHER),
    "one iteration fewer": ("Quartic", lines(lambda r: [*r[:-5], *r[-3:]]), ANOTHER),
    "one iteration more": ("Quartic", lines(lambda r: [*r[:-3], *r[-5:]]), ANOTHER),
    "an extra z[0] = z[0]": ("Harmonic", before_end("    z[0] = z[0];\n"), ANOTHER),
    "a statement missing": ("Harmonic", edit("    z[0] = t_qn;\n", ""), ANOTHER),
    "an assignment to par[0]": ("Harmonic", before_end("    par[0] = z[0];\n"), REFUSED),
    "+= for =": ("Harmonic", edit("z[0] = t_qn", "z[0] += t_qn"), REFUSED),
    "a loop": ("Harmonic", before_end("    for (int i = 0; i < 2; i++) z[0] = t_qn;\n"), REFUSED),
    # operators and constants
    "a constant off by one in its last digit": ("Quartic", edit("(1.0 / 4.0)", "(1.0 / 5.0)", 18, last=True), ANOTHER),
    "the sign of a constant": ("Harmonic", edit("t_qn = (((((4.0", "t_qn = (((((-4.0"), ANOTHER),
    "- to +": ("Harmonic", edit("t_qn = (((((4.0 / 1.0) - ", "t_qn = (((((4.0 / 1.0) + "), ANOTHER),
    "a negation": ("Harmonic", edit("z[0] = t_qn;", "z[0] = (-t_qn);"), ANOTHER),
    "* to /": ("Harmonic", edit("* z[0]) + ", "/ z[0]) + "), ANOTHER),
    "an exponent": ("Harmonic", edit("kp_ipow(par[0], 2)", "kp_ipow(par[0], 3)", 4), ANOTHER),
    "a negative exponent": ("Harmonic", edit("kp_ipow(par[0], 2)", "kp_ipow(par[0], -2)", 4), REFUSED),
    "a literal 0.5": ("Quartic", edit("(1.0 / 2.0)", "0.5", 36), REFUSED),
    "a literal 1e-3": ("Harmonic", edit("(4.0 / 1.0)", "1e-3", 6), REFUSED),
    "a literal with the suffix f": ("Harmonic", edit("(4.0 / 1.0)", "(4.0f / 1.0f)", 6), REFUSED),
    "a literal not in lowest terms": ("Quartic", edit("(1.0 / 2.0)", "(2.0 / 4.0)", 36), REFUSED),
    "a leading zero": ("Harmonic", edit("(4.0 / 1.0)", "(04.0 / 1.0)", 6), REFUSED),
    "-0.0": ("Harmonic", edit("(4.0 / 1.0)", "(-0.0 / 1.0)", 6), REFUSED),
    "a denominator 0": ("Harmonic", edit("(4.0 / 1.0)", "(1.0 / 0.0)", 6), REFUSED),
    "a numerator 2^53": ("Harmonic", edit("(4.0 / 1.0)", "(9007199254740992.0 / 1.0)", 6), REFUSED),
    "an integer division (1 / 2)": ("Quartic", edit("(1.0 / 2.0)", "(1 / 2)", 36), REFUSED),
    # types, calls, preprocessor, prelude
    "float for double in the declaration": ("Harmonic", edit("double t_qn;", "float t_qn;"), REFUSED),
    "float for double everywhere": ("Harmonic", lambda t: t.replace("double", "float"), REFUSED),
    "a cast": ("Harmonic", edit("z[0] = t_qn;", "z[0] = (float)t_qn;"), REFUSED),
    "a call to sin": ("Harmonic", edit("kp_ipow(par[0], 2)", "sin(par[0])", 4), REFUSED),
    "a call to sqrt": ("Harmonic", edit("kp_ipow(par[0], 2)", "sqrt(par[0])", 4), REFUSED),
    "?:": ("Harmonic", edit("z[0] = t_qn;", "z[0] = (z[1] ? t_qn : t_qn);"), REFUSED),
    "a #pragma before step": ("Harmonic", edit(INCLUDE, INCLUDE + "#pragma STDC FP_CONTRACT ON\n"), REFUSED),
    "a #pragma in step": ("Harmonic", edit(SIGNATURE, SIGNATURE + "#pragma STDC FP_CONTRACT ON\n"), REFUSED),
    "a #define": ("Harmonic", edit(INCLUDE, INCLUDE + "#define t_qn z[1]\n"), REFUSED),
    "r = x * r in kp_ipow": ("Harmonic", edit("r = r * x", "r = x * r"), REFUSED),
    "r = r + x in kp_ipow": ("Harmonic", edit("r = r * x", "r = r + x"), REFUSED),
    "a second function": ("Harmonic", edit(SIGNATURE, "static inline void f(void) {\n}\n\n" + SIGNATURE), REFUSED),
    # names and indices
    "a temporary read before it is assigned": ("Quartic", lines(lambda r: [*r[:-39], r[-38], r[-39], *r[-37:]]), REFUSED),
    "a temporary read in its own first assignment": (
        "Harmonic", edit("* z[0]) + ", "* t_qn) + "), REFUSED),
    "an undeclared temporary": ("Harmonic", edit("    double t_qn;\n", ""), REFUSED),
    "a temporary declared twice": ("Harmonic", edit("double t_qn;", "double t_qn, t_qn;"), REFUSED),
    "a declared temporary never assigned": ("Harmonic", edit("double t_qn;", "double t_qn, t_x;"), REFUSED),
    "a second declaration": ("Harmonic", edit("    double t_qn;\n", "    double t_qn;\n    double t_x;\n"), REFUSED),
    "z[2] with n = 2": ("Harmonic", edit("* z[0]) + ", "* z[2]) + "), REFUSED),
    "a write to z[2]": ("Harmonic", edit("z[0] = t_qn;", "z[2] = t_qn;"), REFUSED),
    "par[2] with m = 2": ("Harmonic", edit("kp_ipow(par[0], 2)", "kp_ipow(par[2], 2)", 4), REFUSED),
    # comments, the end, characters
    "a statement after the last brace": ("Harmonic", lambda t: t + "double x;\n", REFUSED),
    "one more newline at the end": ("Harmonic", lambda t: t + "\n", REFUSED),
    "no newline at the end": ("Harmonic", lambda t: t[:-1], REFUSED),
    "a second comment holding a statement": ("Harmonic", before_end("    /* z[0] = z[1]; */\n"), REFUSED),
    "a statement commented out": ("Harmonic", edit("    z[0] = t_qn;\n", "    /* z[0] = t_qn; */\n"), REFUSED),
    "the header closed early": ("Harmonic", edit(HEAD, HEAD[:-1] + " */ double x; /*\n"), REFUSED),
    "??/ at the end of a comment line": ("Harmonic", edit(HEAD, HEAD[:-1] + " ??/\n"), REFUSED),
    "a backslash at the end of a comment line": ("Harmonic", edit(HEAD, HEAD[:-1] + " \\\n"), REFUSED),
    "a non-ASCII character in the comment": ("Harmonic", edit(HEAD, HEAD[:-1] + " \u00e9\n"), REFUSED),
    "a tab for the spaces of a line": ("Harmonic", edit("    z[0] = t_qn;", "\tz[0] = t_qn;"), REFUSED),
    "a carriage return at the end of a line": ("Harmonic", edit("z[0] = t_qn;\n", "z[0] = t_qn;\r\n"), REFUSED),
    # the sextic
    "sextic: a constant off by one in its last digit": (
        "Sextic", lambda t: edit("(1.0 / 2.0)", "(1.0 / 3.0)", t.count("(1.0 / 2.0)"), last=True)(t), ANOTHER),
    "sextic: final writes to z[0] and z[1] swapped": ("Sextic", lines(lambda r: [*r[:-3], r[-2], r[-3], r[-1]]), ANOTHER),
    "sextic: one iteration fewer": ("Sextic", lines(lambda r: [*r[:-5], *r[-3:]]), ANOTHER),
}

# name: (case, how far the number of the first temporary is moved from the program's, what the reader must do).
BASES = {
    "the first temporary on the last parameter": (
        "Harmonic", lambda n, m, base: n + m - 1, REFUSED),
    "the first temporary on z[0]": ("Quartic", lambda n, m, base: 0, REFUSED),
    "sextic: the first temporary on z[0]": ("Sextic", lambda n, m, base: 0, REFUSED),
    "sextic: the first temporary on z[1]": ("Sextic", lambda n, m, base: 1, REFUSED),
    "sextic: the first temporary on par[0]": ("Sextic", lambda n, m, base: n + m - 1, REFUSED),
    "one more than the program's": ("Quartic", lambda n, m, base: base + 1, ANOTHER),
    "sextic: allowed, but the first free number and not the program's": (
        "Sextic", lambda n, m, base: n + m, ANOTHER),
    "sextic: one more than the program's": ("Sextic", lambda n, m, base: base + 1, ANOTHER),
}


# ---------------------------------------------------------------- the Lean files

def derive(case: str):
    module, spec = CASES[case]
    return module.derive(module.load(str(HERE.parent / spec)))


def write(case: str, d, folder: Path) -> tuple[Path, Path]:
    """(Chain.lean, step.c), as the command writes them."""
    module = CASES[case][0]
    module.write(d, module.lean_items(d), folder)
    return folder / "Chain.lean", folder / "step.c"


def item(case: str, d, name: str) -> str:
    """The statement of an item of the pipeline."""
    return next(i.statement for i in CASES[case][0].lean_items(d) if i.name == name)


def changed(case: str) -> dict[str, tuple[str, object, str]]:
    """theorem: (what is changed, the change of the text or of the number, what the reader must do)."""
    texts = {f"changed{k}": (name, *m[1:]) for k, (name, m) in enumerate(MUTANTS.items()) if m[0] == case}
    return texts | {f"base{k}": (name, *m[1:]) for k, (name, m) in enumerate(BASES.items()) if m[0] == case}


def mutant_file(case: str, d, text: str) -> str:
    """A module on top of the case's Chain.lean, with one theorem for each change of this case."""
    prog, sizes, out = pipeline.link6_parts(CASES[case][0].lean_items(d))[0], pipeline.reader_arguments(d.kernel()), []
    for name, (what, change, expected) in changed(case).items():
        if name.startswith("base"):
            n, m, base = sizes
            args, source, new = (n, m, change(n, m, base)), "source", None
            same = args == sizes
        else:
            args, source, new = sizes, f"{name}_text", change(text)
            same = new == text
            out.append(f"def {source} : String := {literal(new)}\n\n")
        if same:
            raise SystemExit(f"NOT CHECKED: {what}: a change that changes nothing")
        read = "readStep {} {} {} ".format(*args) + source
        says, by = ((f"{read} = none", "read_text") if expected == REFUSED else
                    (f"∃ P, {read} = some P ∧ P ≠ {prog}", "read_another"))
        out.append(f"theorem {name} : {says} := by\n  {by} {source}\n#print axioms {name}\n\n")
    opens = f"open {pipeline.OPENS}{NAMESPACES.get(case, '')}\nopen {SPACE} (readStep prelude of_lists another)"
    return f"import {case}\n{opens}\n\n" + "".join(out)


def modules(derived: dict, folder: Path) -> dict[str, str]:
    """Every module that Lean compiles, in order. Writes the files of the pipeline in a folder for each case."""
    out = {}
    for case, d in derived.items():
        chain, step_c = write(case, d, folder / f"{case}.files")
        out[case] = chain.read_bytes().decode()
        out[f"{case}Changed"] = mutant_file(case, d, step_c.read_bytes().decode())
    return out


def theorems(case: str, d) -> dict[str, list[str]]:
    """module: its theorems."""
    return {case: [i.name for i in CASES[case][0].lean_items(d)], f"{case}Changed": list(changed(case))}


# ---------------------------------------------------------------- the bytes

def compile_and_test(case: str, K, chain: Path, step_c: Path, checked: str) -> str:
    """Compile the text that Lean read, if it is still step.c, and compare the runs with Python's doubles."""
    try:
        text = pipeline.same_text(chain, step_c, checked)
        module = CASES[case][0]
        starts = module.starts(derive(case)) if module is pipeline_family else module.C_STARTS
        with tempfile.TemporaryDirectory() as tmp:
            verdict, message = pipeline.c_test(K, text, Path(tmp), starts)
    except pipeline.NotTheText as why:
        raise SystemExit(f"NOT CHECKED: {why}") from None
    if verdict != pipeline.TESTED:
        raise SystemExit(f"NOT CHECKED: the C test of {case}: {verdict}: {message}")
    return message


def changes() -> dict:
    return {what: {"case": c, "result": result} for c in CASES for what, _, result in changed(c).values()}


def text_hashes(texts: dict) -> dict:
    return {c: {"characters": len(t), "sha256": hashlib.sha256(t.encode()).hexdigest()} for c, t in texts.items()}


def module_hashes(files: dict) -> dict:
    return {m: hashlib.sha256(t.encode()).hexdigest() for m, t in files.items()}


def hashes() -> dict:
    paths = {*cq.closure(), *(LEAN / (m.replace(".", "/") + ".lean") for m in IMPORTED)}
    ours = (*pipeline.READER, HERE / "QuarticStep.lean", HERE / "QuarticRounding.lean", pipeline.LINKS_LEAN,
            HERE / "LinksQuartic.lean", *(HERE / f"{m}.lean" for m in pipeline_family.FILES))
    return {str(p.relative_to(ROOT)): sha256(p) for p in (*sorted(paths), *dict.fromkeys(ours))}


# ---------------------------------------------------------------- the run

# The proofs that the pipeline writes serve every input, so on one input some `simp` arguments are not used. The style
# linters are off for that reason. Every other warning is an error, `sorry` too.
OPTIONS = ("-j2", "-DwarningAsError=true", "-Dlinter.all=false")


def lean(folder: Path, module: str, text: str, env: dict) -> dict:
    """Compile one module in `folder`."""
    path, stats = folder / f"{module}.lean", folder / "stats"
    path.write_text(text)
    cmd = ["/usr/bin/time", "-f", "%e %M", "-o", str(stats), "lean", *OPTIONS, f"--root={folder}", str(path),
           "-o", str(folder / f"{module}.olean")]
    done = subprocess.run(cmd, cwd=LEAN, env=env, capture_output=True, text=True, timeout=cq.roe.LIMIT_S)
    seconds, peak = stats.read_text().split("\n")[-2].split()
    print(f"{module}: exit {done.returncode}, {seconds} s, {int(peak) / 1024 ** 2:.2f} GB peak", flush=True)
    if int(peak) > cq.roe.LIMIT_KB:
        raise SystemExit("over the memory limit")
    return {"exit": done.returncode, "wall_s": float(seconds), "peak_kb": int(peak),
            "output": (done.stdout + done.stderr).replace(f"{folder}/", "")}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="record the run in check_c_reader.json")
    a = ap.parse_args()
    before = hashes()
    built = subprocess.run(["lake", "build", *IMPORTED], cwd=LEAN, capture_output=True, text=True)
    if built.returncode:
        return refuse("lake build", built.stdout + built.stderr)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        libs = [tmp, str(LEAN / ".lake/build/lib/lean"),
                *map(str, sorted((LEAN / ".lake/packages").resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}

        derived = {case: derive(case) for case in CASES}
        files, runs, axioms, tested = modules(derived, folder), {}, {}, {}
        texts = {c: (folder / f"{c}.files/step.c").read_bytes().decode() for c in CASES}
        for name, text in [*((p, (ROOT / p).read_text()) for p in before), *files.items()]:
            if cq.FORBIDDEN.search(text):
                return refuse(f"{name} has a forbidden word")
        for case, d in derived.items():
            for module, names in theorems(case, d).items():
                more = f'#eval IO.FS.writeBinFile "{folder}/{case}.bytes" source.toUTF8\n' if module != case else ""
                run = lean(folder, module, files[module] + more, env)
                found = dict(re.findall(r"'([\w.]+)' depends on axioms: \[(.*?)\]", run["output"], re.S))
                found |= dict.fromkeys(re.findall(r"'([\w.]+)' does not depend on any axioms", run["output"]), "")
                axioms[module] = {t: sorted(filter(None, re.split(r",\s*", ax))) for t, ax in found.items()}
                if run["exit"] or set(found) != set(names):
                    return refuse(module, run["output"])
                if not all(set(ax) <= cq.AXIOMS for ax in axioms[module].values()):
                    return refuse(f"{module}: other axioms", run["output"])
                runs[module] = {k: run[k] for k in ("exit", "wall_s", "peak_kb")}
            for name in THEOREMS:
                print(f"{case}, {name}, axioms {axioms[case][name]}:\n  {item(case, d, name)}")
            for what, _, expected in changed(case).values():
                print(f"  {case}, {what}: {expected}")
            chain, step_c = folder / f"{case}.files/Chain.lean", folder / f"{case}.files/step.c"
            if (folder / f"{case}.bytes").read_bytes() != step_c.read_bytes():
                return refuse(f"Lean's source of {case} is not step.c")
            tested[case] = compile_and_test(case, d.kernel(), chain, step_c, files[case])
            print(f"{case}: step.c is the text that Lean read ({len(texts[case])} characters); {tested[case]}", flush=True)
    if before != hashes():
        return refuse("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": sha256(Path(__file__)), "texts": text_hashes(texts),
            "modules": module_hashes(files),
            "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": sha256(LEAN / "lake-manifest.json"),
            "command": f"lean {' '.join(OPTIONS)} --root=DIR SOURCE -o OLEAN", "runs": runs,
            "wall_s": round(sum(r["wall_s"] for r in runs.values()), 1),
            "peak_kb": max(r["peak_kb"] for r in runs.values()),
            "statements": {c: {t: item(c, d, t) for t in THEOREMS} for c, d in derived.items()},
            "axioms": {c: {t: axioms[c][t] for t in THEOREMS} for c in CASES},
            "axioms_of_the_rest": sorted({x for of in axioms.values() for ax in of.values() for x in ax}),
            "changed": changes(), "c_test": {"compiler": pipeline.compiler(), "results": tested},
        }, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
