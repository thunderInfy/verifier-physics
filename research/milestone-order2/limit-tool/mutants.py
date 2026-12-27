"""Does Lean reject a wrong limit?  python mutants.py  (after limit_tool.py on examples.json; Lean needed)

For each limiter below the file is written again with C* + 1/1000 and with C* - 1/1000 in place of C*, with a certificate
for the changed claim where one exists and the old one elsewhere. Lean must reject every such file. The errors are
recorded by theorem in mutants.json, with the hash of the changed file.
"""
import json
import re
import sys
from fractions import Fraction

sys.dont_write_bytecode = True

from limit_lean import HERE, Lean, base_hashes, sha256
from limit_search import read_file, search
from limit_write import Writer, lean_name

SHIFT = Fraction(1, 1000)
LIMITERS = ("minmod", "van Leer", "min(r + 8r^2, 2r, 2)", "jump, not attained", "irrational above 7/8",
            "irrational below 7/8")


def changed(name, shift):
    """The writer and the text of the file that claims C* + shift."""
    writer = Writer(name, lean_name(name), search(read_file((HERE / "examples.json").read_text())[name]), shift)
    return writer, writer.text()


def theorem_at(text, line):
    """The theorem that contains this line."""
    names = [m[1] for t in text.splitlines()[:line] if (m := re.match(r"theorem (\w+)", t))]
    return names[-1] if names else "before the first theorem"


def errors(text, output):
    return list(dict.fromkeys(theorem_at(text, int(n)) for n in re.findall(r":(\d+):\d+: error", output)))


def main():
    lean = Lean()
    lean.prepare()
    folder, record = lean.folder / "Mutants", {}
    folder.mkdir(exist_ok=True)
    for name in LIMITERS:
        for shift in (SHIFT, -SHIFT):
            writer, text = changed(name, shift)
            path = folder / f"{writer.ident}_{'up' if shift > 0 else 'down'}.lean"
            path.write_text(text)
            code, out, took = lean.run(path)
            where = errors(text, out)
            if not code or not where:
                raise SystemExit(f"{name}, {shift}: Lean did not reject this file (exit {code})\n{out[-3000:]}")
            record[f"{name}, C* {'+' if shift > 0 else '-'} {abs(shift)}"] = {
                "file_sha256": sha256(path), "exit": code, "errors_in": where, "seconds": round(took, 1)}
            print(f"{name}, {shift}: rejected in {where}, {took:.0f} s", flush=True)
    out = {"mutants_py_sha256": sha256(HERE / "mutants.py"), "lean_modules": base_hashes(), "mutants": record}
    (HERE / "mutants.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
