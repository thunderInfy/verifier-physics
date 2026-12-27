"""Is a wrong or a weaker claim noticed?  python mutants.py [--packages DIR] [--build DIR]  (Lean needed)

For each limiter below the file is written again with C* + 1/1000 and with C* - 1/1000 in place of C*, with a certificate
for the changed claim where one exists and the old one elsewhere. Lean must reject every such file. The errors are
recorded by theorem in mutants.json, with the hash of the changed file.

Then the tool itself runs on limiters for which one theorem in the generated file is replaced by a weaker true one, under
the same name. Lean accepts these files. The answer must still be FOUND, NOT PROVED, because check_definition.py writes
the theorem again from the report.
"""
import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

sys.dont_write_bytecode = True

import limit_tool
from limit_lean import HERE, LEAN, Lean, base_hashes, sha256
from limit_search import read_file, search
from limit_write import Writer, lean_name

SHIFT = Fraction(1, 1000)
LIMITERS = ("minmod", "van Leer", "min(r + 8r^2, 2r, 2)", "jump, not attained", "irrational above 7/8",
            "irrational below 7/8")

# For each weak file: the limiter, the theorem, and what is replaced in it. Each old text occurs once in the theorem.
KEPT = [("(hl : lam ≤ 7 / 8)", "(hl : lam ≤ 3 / 4)"), ("efix hl", "efix (hl.trans (by norm_num))")]
ABOVE = ("efix hl", "efix (lt_trans (by norm_num) hl)")
WEAK = {
    "kept only up to 3/4": ("min(r^2, 1)", "phi_tv_kept", KEPT),
    "fails only above C* + 1/1000": ("min(r^2, 1)", "phi_tv_fails", [
        ("(hl : 47 / 48 < lam)", "(hl : 47 / 48 + 1 / 1000 < lam)"), ABOVE]),
    "fails, with no bound on the data": ("min(r^2, 1)", "phi_tv_fails", [
        (" ∧ (∀ j, nu * |u j| ≤ lam)", ""),
        ("  tv_fails phi_inClass phi_condition_iff efix hl",
         "  let ⟨nu, u, h, _, g⟩ := tv_fails phi_inClass phi_condition_iff efix hl\n  ⟨nu, u, h, g⟩")]),
    "kept only without the entropy fix": ("min(r^2, 1)", "phi_tv_kept", [
        ("(hl : lam ≤ 7 / 8)", "(hf : efix = false) (hl : lam ≤ 7 / 8)")]),
    "iff, only that it is kept": ("minmod", "phi_tv_iff", [
        ("    (∀ (N", "    lam ≤ 7 / 8 → (∀ (N"), (" ↔ lam ≤ 7 / 8", ""), ("  tv_iff", "  (tv_iff"),
        ("efix lam\n", "efix lam).mpr\n")]),
    "iff, only that it fails above": ("minmod", "phi_tv_iff", [
        ("↔", "→"), ("  tv_iff", "  (tv_iff"), ("efix lam\n", "efix lam).mp\n")]),
    "iff, only over the rational numbers": ("minmod", "phi_tv_iff", [
        ("(lam : α)", "(lam : ℚ)"), ("(nu : α) (u : ZMod N → α)", "(nu : ℚ) (u : ZMod N → ℚ)")]),
    "irrational, kept only up to 3/4": ("irrational above 7/8", "phi_tv_kept", KEPT),
    "irrational, fails only above C* + 1/1000": ("irrational above 7/8", "phi_tv_fails", [
        ("(hl : C < lam)", "(hl : C + 1 / 1000 < lam)"), ABOVE]),
    "irrational, iff, only that it is kept": ("irrational below 7/8", "phi_tv_iff", [
        ("    (∀ (N", "    lam ≤ C → (∀ (N"), (" ↔ lam ≤ C", ""), ("  tv_iff", "  (tv_iff"),
        ("efix lam\n", "efix lam).mpr\n")]),
    "irrational, only that a limit exists": ("irrational below 7/8", "limit_exists_unique", [
        (": ∃! C : ℝ,", ": ∃ C : ℝ,"),
        ("pinned_iff.mp hC, fun D hD => root_unique unique (pinned_iff.mpr hD) hC⟩", "pinned_iff.mp hC⟩")]),
}
UNCHANGED = "minmod, unchanged"


def changed(name, shift):
    """The writer and the text of the file that claims C* + shift."""
    writer = Writer(name, lean_name(name), search(read_file((HERE / "examples.json").read_text())[name]), shift)
    return writer, writer.text()


def weakened(text, theorem, changes):
    """The generated file with one theorem replaced."""
    start = text.index(f"theorem {theorem} ")
    end = text.index("\n\n", start) + 1
    part = text[start:end]
    for old, new in changes:
        if part.count(old) != 1:
            raise SystemExit(f"{theorem}: {old!r} occurs {part.count(old)} times")
        part = part.replace(old, new)
    text = text[:start] + part + text[end:]
    if theorem == "limit_exists_unique":  # the later proofs only need that it exists
        text = text.replace("⟨C, hC, -⟩ := limit_exists_unique", "⟨C, hC⟩ := limit_exists_unique")
    return text


class WeakWriter(Writer):
    """The writer, but a limiter with a name in WEAK gets the weaker theorem."""

    def text(self):
        text = super().text()
        return weakened(text, *WEAK[self.name][1:]) if self.name in WEAK else text


def run_weak(out, lean, say=print):
    """The reports of the tool, with nothing changed but the writer. One limiter in the run is left as it is."""
    pieces = read_file((HERE / "examples.json").read_text())
    data = {name: pieces[limiter] for name, (limiter, *_) in WEAK.items()} | {UNCHANGED: pieces["minmod"]}
    limit_tool.Writer = WeakWriter
    try:
        return limit_tool.run(data, out, lean, say)
    finally:
        limit_tool.Writer = Writer


def weak_record(lean):
    out = {}
    for name, r in run_weak(lean.folder / "Weak", lean).items():
        if r.get("lean_exit") != 0 or "definition_check" not in r:
            raise SystemExit(f"{name}: Lean did not accept this file by itself: {r.get('reason')}")
        if (r["status"] == limit_tool.PROVED) != (name == UNCHANGED):
            raise SystemExit(f"{name}: {r['status']}")
        out[name] = {"limiter": WEAK[name][0], "theorem": WEAK[name][1]} if name in WEAK else {"limiter": "minmod"}
        out[name] |= {"file_sha256": r["lean_sha256"], "exit": r["lean_exit"], "status": r["status"],
                      "complaints": r["definition_check"]["complaints"], "seconds": r["lean_seconds"]}
        print(f"{name}: {r['status']}, {r['definition_check']['complaints']}", flush=True)
    return out


def theorem_at(text, line):
    """The theorem that contains this line."""
    names = [m[1] for t in text.splitlines()[:line] if (m := re.match(r"theorem (\w+)", t))]
    return names[-1] if names else "before the first theorem"


def errors(text, output):
    return list(dict.fromkeys(theorem_at(text, int(n)) for n in re.findall(r":(\d+):\d+: error", output)))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--packages", type=Path, default=LEAN / ".lake/packages", help="built Lean packages")
    parser.add_argument("--build", type=Path, default=HERE / ".build", help="folder for compiled modules")
    args = parser.parse_args()
    lean = Lean(args.packages.resolve(), args.build.resolve())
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
    out = {"mutants_py_sha256": sha256(HERE / "mutants.py"), "tool": {n: sha256(HERE / n) for n in limit_tool.SOURCES},
           "lean_modules": base_hashes(), "mutants": record, "weak": weak_record(lean)}
    (HERE / "mutants.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
