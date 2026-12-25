"""Link 7a: Lean reads the text of the generated C file back as the program of link 6, and link 6 holds for what it reads.

    uv run python research/lagrangian-to-code/lean/check_c_reader.py [--write]

For the harmonic oscillator and the quartic one:

1. Writes step.c with `kernel_c.emit`, reads its bytes back from the disk and puts them in a Lean file as `source`.
2. Lean checks `reads_back` (the text reads back as the program) and `text_to_bound` (the statement of link 6, taken
   from the pipeline, for the program that the text reads back as), and prints their axioms. Warnings are errors.
3. Lean checks one theorem for each changed text in MUTANTS: the reader refuses it, or reads another program. These are
   proofs that succeed, so a timeout or a syntax error cannot be mistaken for a rejection.
4. Takes `source` out of the Lean file that was checked, with a decoder of our own and once more from Lean, and compares
   it with the bytes of step.c. Only then compiles that step.c and compares it bit for bit with Python's doubles.

Exit 0 only if all of that holds. `--write` records the run in check_c_reader.json, which tests/test_c_reader.py
compares with the files, without Lean. One Lean process at a time; most of the time is the proof of link 6 itself
(QuarticStep.lean and QuarticRounding.lean).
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

from physverify import kernel_c, lean_backend, pipeline, pipeline_quartic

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
IMPORTED = ("PhysVerify.Kernel", *pipeline.MODULES.split("\nimport "))
# case: (pipeline, spec, the program of link 6, theorems of the pipeline to take along, Lean file with `Link6`)
CASES = {
    "Harmonic": (pipeline, "oscillator.json", "midpointProg", ("link6_energy", "link6"), "Links"),
    "Quartic": (pipeline_quartic, "quartic.json", "quarticProg 18", (pipeline_quartic.ENERGY, "link6"), "LinksQuartic"),
}
FILES = ("CReader", "CReaderProof", "QuarticStep", "QuarticRounding", "Links", "LinksQuartic")
HEADERS = {
    "CReader": "import PhysVerify.Kernel\nimport Mathlib.Data.Rat.Defs\n",
    "CReaderProof": "import Lean\nimport CReader\n",
    **cq.HEADERS,
}
DEPTH = "set_option maxRecDepth 1000000\n"          # for the long lists of characters
SOURCE = "def source : String := "

REFUSED, ANOTHER = "refused by the reader", "read as another program"


# ---------------------------------------------------------------- the text in the Lean file

def literal(text: str) -> str:
    """A Lean string literal: newlines and printable ASCII as they are, the rest as escapes."""
    def one(c: str) -> str:
        if c in '\\"':
            return "\\" + c
        return c if c == "\n" or " " <= c <= "~" else f"\\u{ord(c):04x}"
    return '"' + "".join(map(one, text)) + '"'


def decode(lean: str) -> str:
    """The text of the one `source` in a Lean file. Written apart from `literal`; ValueError for what it does not know."""
    if lean.count(SOURCE + '"') != 1:
        raise ValueError("not exactly one source in the Lean file")
    s, out = lean.split(SOURCE + '"')[1], []
    k = 0
    while s[k] != '"':
        if s[k] != "\\":
            out.append(s[k])
            k += 1
        elif s[k + 1] in '\\"':
            out.append(s[k + 1])
            k += 2
        elif s[k + 1] == "u" and re.fullmatch("[0-9a-f]{4}", s[k + 2:k + 6]):
            out.append(chr(int(s[k + 2:k + 6], 16)))
            k += 6
        else:
            raise ValueError(f"escape {s[k:k + 2]!r}")
    if s[k + 1] != "\n":
        raise ValueError("more than a literal after source")
    return "".join(out)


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
}


# ---------------------------------------------------------------- the Lean files

def derive(case: str):
    module, spec = CASES[case][:2]
    return module.derive(module.load(str(HERE.parent / spec)))


def sizes(K) -> str:
    return f"{K.n} {len(K.params())}"


def theorem_file(case: str, d, text: str) -> str:
    """The module with theorems A (`reads_back`) and B (`text_to_bound`) for this text."""
    module, _, prog, names, links = CASES[case]
    items = {i.name: i for i in module.lean_items(d)}
    link6 = items["link6"].statement
    start = f"Link6 ({prog}) " if " " in prog else f"Link6 {prog} "
    if not link6.startswith(start):
        raise SystemExit(f"NOT CHECKED: link 6 of {case} is not about {prog}")
    read = f"readStep {sizes(d.kernel())} source"
    more = "import QuarticRounding\n" if case == "Quartic" else ""
    return (f"import {pipeline.MODULES}\nimport CReaderProof\n{more}{DEPTH}open {pipeline.OPENS}\n\n"
            f"{(HERE / f'{links}.lean').read_text()}\nnamespace {SPACE}.{case}\n\n"
            + "".join(lean_backend._theorem(n, items[n].statement, items[n].proof) + "\n" for n in names)
            + f"{SOURCE}{literal(text)}\n\n"
            f"theorem reads_back : {read} = some ({prog}) :=\n"
            "  of_lists (text% source) (text% prelude) (by decide +kernel)\n\n"
            f"theorem text_to_bound :\n    (∃ P, {read} = some P) ∧\n"
            f"      ∀ P, {read} = some P → Link6 P {link6.removeprefix(start)} :=\n"
            f"  compose (C := fun P => Link6 P {link6.removeprefix(start)}) reads_back link6\n\n"
            f"end {SPACE}.{case}\n")


def statement(lean: str, name: str) -> str:
    """The statement of a theorem in a generated file, on one line."""
    return " ".join(re.search(rf"^theorem {name} :(.*?) :=\n", lean, re.M | re.S)[1].split())


def mutant_file(case: str, K, text: str) -> str:
    """The module with one theorem for each changed text of this case."""
    prog, out = CASES[case][2], []
    for k, (file, change, expected) in enumerate(MUTANTS.values()):
        if file != case:
            continue
        changed = change(text)
        if changed == text:
            raise SystemExit("NOT CHECKED: a change that changes nothing")
        read = f"readStep {sizes(K)} text{k}"
        says, by = ((f"{read} = none", "of_lists") if expected == REFUSED else
                    (f"∃ P, {read} = some P ∧ P ≠ {prog}", "another"))
        out.append(f"def text{k} : String := {literal(changed)}\n\ntheorem changed{k} : {says} :=\n"
                   f"  {by} (text% text{k}) (text% prelude) (by decide +kernel)\n\n")
    of = "import QuarticStep\n" if case == "Quartic" else "import PhysVerify.MidpointProgram\n"
    names = "open PhysVerify.LagrangianToCode.Quartic\n" if case == "Quartic" else ""
    return (f"import CReaderProof\n{of}{DEPTH}{names}\nnamespace {SPACE}.{case}\n\n"
            + "".join(out) + f"end {SPACE}.{case}\n")


def modules(derived: dict, texts: dict) -> dict[str, str]:
    """Every module that Lean compiles, in order."""
    out = {m: head + (HERE / f"{m}.lean").read_text() for m, head in HEADERS.items()}
    for case, d in derived.items():
        out[case] = theorem_file(case, d, texts[case])
        out[f"{case}Changed"] = mutant_file(case, d.kernel(), texts[case])
    return out


def theorems() -> dict[str, list[str]]:
    """module: its theorems, with their full names."""
    out = {}
    for case in CASES:
        out[case] = [f"{SPACE}.{case}.{t}" for t in ("reads_back", "text_to_bound")]
        out[f"{case}Changed"] = [f"{SPACE}.{case}.changed{k}" for k, m in enumerate(MUTANTS.values()) if m[0] == case]
    return out


# ---------------------------------------------------------------- the bytes

def same_bytes(lean_file: Path, step_c: Path) -> str:
    """The text in the Lean file, if it is the bytes of step.c; otherwise the script ends with an error."""
    try:
        text = decode(lean_file.read_bytes().decode())          # read_text would turn CR LF into LF
    except (ValueError, IndexError) as ex:
        raise SystemExit(f"NOT CHECKED: {lean_file.name}: {ex}") from None
    if text.encode() != step_c.read_bytes():
        raise SystemExit(f"NOT CHECKED: the text in {lean_file.name} is not the text of {step_c.name}")
    return text


def compile_and_test(case: str, K, lean_file: Path, step_c: Path) -> str:
    """Compile the step.c that Lean read, and compare it with Python's doubles."""
    text = same_bytes(lean_file, step_c)
    with tempfile.TemporaryDirectory() as tmp:
        verdict, message = pipeline.c_test(K, text, Path(tmp), CASES[case][0].C_STARTS)
        if verdict != pipeline.TESTED:
            raise SystemExit(f"NOT CHECKED: the C test of {case}: {verdict}: {message}")
        same_bytes(lean_file, Path(tmp) / "step.c")             # the file that cc was given
    return message


def text_hashes(texts: dict) -> dict:
    return {c: {"characters": len(t), "sha256": hashlib.sha256(t.encode()).hexdigest()} for c, t in texts.items()}


def module_hashes(files: dict) -> dict:
    return {m: hashlib.sha256(t.encode()).hexdigest() for m, t in files.items()}


def hashes() -> dict:
    paths = {*cq.closure(), *(LEAN / (m.replace(".", "/") + ".lean") for m in IMPORTED)}
    return {str(p.relative_to(ROOT)): sha256(p) for p in (*sorted(paths), *(HERE / f"{f}.lean" for f in FILES))}


# ---------------------------------------------------------------- the run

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

        derived, texts, step_c = {}, {}, {}
        for case in CASES:
            derived[case] = derive(case)
            step_c[case] = folder / f"{case}-step.c"
            step_c[case].write_bytes(kernel_c.emit(derived[case].kernel()).encode())
            texts[case] = step_c[case].read_bytes().decode()
        files, runs = modules(derived, texts), {}
        for name, text in [*((p, (ROOT / p).read_text()) for p in before), *files.items()]:
            if cq.FORBIDDEN.search(text):
                return refuse(f"{name} has a forbidden word")
        for module, text in files.items():
            run = cq.lean(folder, module, text, env)
            if run["exit"]:
                return refuse(module, run["output"])
            runs[module] = {k: run[k] for k in ("exit", "wall_s", "peak_kb")}

        names = [t for ts in theorems().values() for t in ts]
        ask = "".join(f"import {m}\n" for m in theorems())
        ask += "".join(f"#check @{SPACE}.{c}.{t}\n" for c in CASES for t in ("reads_back", "text_to_bound"))
        ask += "".join(f"#print axioms {t}\n" for t in names)
        ask += "".join(f'#eval IO.FS.writeBinFile "{folder}/{c}.bytes" {SPACE}.{c}.source.toUTF8\n' for c in CASES)
        shown = cq.lean(folder, "Shown", ask, env, False)
        found = dict(re.findall(r"'([\w.]+)' depends on axioms: \[(.*?)\]", shown["output"], re.S))
        axioms = {t: sorted(re.split(r",\s*", ax)) for t, ax in found.items()}
        if shown["exit"] or list(axioms) != names or not all(set(ax) <= cq.AXIOMS for ax in axioms.values()):
            return refuse("the theorems or their axioms are not the expected ones", shown["output"])
        print(shown["output"].split(f"'{names[0]}' depends")[0])
        for case in CASES:
            print(f"{case}: axioms", {t: axioms[f'{SPACE}.{case}.{t}'] for t in ("reads_back", "text_to_bound")})
        for name, (case, _, expected) in MUTANTS.items():
            print(f"  {case}, {name}: {expected}")

        tested = {}
        for case in CASES:
            if (folder / f"{case}.bytes").read_bytes() != step_c[case].read_bytes():
                return refuse(f"Lean's source of {case} is not step.c")
            tested[case] = compile_and_test(case, derived[case].kernel(), folder / f"{case}.lean", step_c[case])
            print(f"{case}: step.c is the text that Lean read ({len(texts[case])} characters); {tested[case]}")
    if before != hashes():
        return refuse("a source changed during the run")
    if a.write:
        compiler = subprocess.run(["cc", "--version"], capture_output=True, text=True, check=True).stdout.split("\n")[0]
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": sha256(Path(__file__)), "texts": text_hashes(texts),
            "modules": module_hashes(files),
            "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": sha256(LEAN / "lake-manifest.json"),
            "command": "lean -j2 -DwarningAsError=true --root=DIR SOURCE -o OLEAN", "runs": runs,
            "wall_s": round(sum(r["wall_s"] for r in runs.values()), 1),
            "peak_kb": max(r["peak_kb"] for r in runs.values()),
            "statements": {c: {t: statement(files[c], t) for t in ("reads_back", "text_to_bound")} for c in CASES},
            "axioms": {t: axioms[t] for c in CASES for t in theorems()[c]},
            "axioms_of_the_changed_texts": sorted({x for ax in axioms.values() for x in ax}),
            "changed_texts": {n: {"file": c, "result": e} for n, (c, _, e) in MUTANTS.items()},
            "c_test": {"compiler": compiler, "flags": pipeline.CFLAGS, "results": tested},
        }, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
