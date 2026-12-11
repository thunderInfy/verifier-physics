"""Reader v4, A6 single-method amendment 20261211T230653Z: the S2 toys (S13, S14) run three ways, Julia's which() on
them, and the mutation round of mutate_a6s.py (its 40 mutants, unchanged) on the A6, round-2, S and S2 toys, with
float_specific_yes in EQUIVALENT (the entry's part 3). mutate_a6s.py and run_toys_a6s.py are not edited; the a6s2 set
is added to run_toys_a6.SETS at run time.

    uv run python benchmark/ec_s4/v4/mutate_a6s2.py toys      # out/a6/s/s2/TOYS_A6S2.md, toys_a6s2.json
    uv run python benchmark/ec_s4/v4/mutate_a6s2.py julia     # out/a6/s/s2/JULIA_A6S2.md, julia_a6s2.json
    uv run python benchmark/ec_s4/v4/mutate_a6s2.py mutate    # out/a6/s/A6_MUTATION_S2.md, a6_mutation_s2.json
    uv run python benchmark/ec_s4/v4/mutate_a6s2.py --one READER SET [MODULE_DIR]   (internal: JSON rows)
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_toys_a6s as RT  # noqa: E402

S2SET = "a6s2"
RT.RT6.SETS[S2SET] = HERE / "toys" / S2SET
RT.RT6.TITLE[S2SET] = "A6 single-method amendment toys (entry 20261211T230653Z)"
RT.SSET_SAVED = RT.SSET
OUT2 = HERE / "out" / "a6" / "s" / "s2"

EQUIVALENT = {
    "float_specific_yes": (
        "dispatch_unique.bare_rel, `if t == \"Float64\" and bare in FLOAT_SPECIFIC:`",
        "the line matters only for an argument of reader type Float64: in the scan an argument has a known type only "
        "as a declared parameter of a function reached through a call that was not maybe, so a Float64 one needs an "
        "earlier Float64 argument, which no key provides (states, orientation / normal, equations); and the "
        "evaluation runs only after a scan with no reason, where a float-specific parameter met an unknown argument "
        "(maybe) and refused (entry 20261211T230653Z, part 3)"),
}


def sub(reader, which, module_dir=None):
    import subprocess  # noqa: PLC0415
    import json  # noqa: PLC0415
    cp = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--one", reader, which]
                        + ([str(module_dir)] if module_dir else []), capture_output=True, text=True, check=True)
    return json.loads(cp.stdout.splitlines()[-1])


def main(argv):
    if argv[0] == "--one":
        RT.one(*argv[1:])
        return 0
    if argv[0] == "toys":
        RT.SSET = S2SET
        RT.sub = sub
        return RT.main(OUT2)
    if argv[0] == "julia":
        import julia_a6s as JS  # noqa: PLC0415
        JS.TOYS = HERE / "toys" / S2SET
        return JS.main(OUT2)
    if argv[0] == "mutate":
        import mutate_a6s as MS  # noqa: PLC0415
        MS.SETS = ("a6", "a6r2", RT.SSET_SAVED, S2SET)
        MS.RT.sub = sub
        MS.EQUIVALENT.update(EQUIVALENT)
        MS.OUTS = HERE / "out" / "a6" / "s"
        orig_write = Path.write_text

        def write_text(self, data, *a, **kw):     # the round's records under their own names; round S kept
            name = {"a6_mutation_s.json": "a6_mutation_s2.json", "A6_MUTATION_S.md": "A6_MUTATION_S2.md"}.get(self.name)
            if name:
                self = self.with_name(name)
                data = data.replace("# A6 mutation round, single-method applicability:",
                                    "# A6 mutation round, single-method amendment 20261211T230653Z:", 1)
                data = data.replace("| by A6 toys | by round-2 toys | by S toys |\n|---|---|---|---|---|---|---|",
                                    "| by A6 toys | by round-2 toys | by S toys | by S2 toys |\n"
                                    "|---|---|---|---|---|---|---|---|", 1)
            return orig_write(self, data, *a, **kw)
        Path.write_text = write_text
        return MS.main()
    raise SystemExit("phase: toys | julia | mutate")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
