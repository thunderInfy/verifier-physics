"""J0b's fixture packages: round-2 seed fluxes (EC by construction, review_r2/r2_seeds.py and r2c_seeds3d.py, printed
by review_r2/r2_printer.py with its default style), one per new system and call form, and one perturbed copy whose
gravity term is halved on the same line (the reader reads the EC one, Julia runs the perturbed one).

    uv run python tests/fixtures/j0b/make_fixtures.py      # rewrites the directories next to this file
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
R2 = HERE.parents[2] / "benchmark" / "ec_s4" / "review_r2"
sys.path.insert(0, str(R2))
import r2_printer as P  # noqa: E402
import r2_seeds as S  # noqa: E402
import r2c_seeds3d as S3  # noqa: E402

FIX = {"euler2d_o": S.all_seeds()["chandrashekar2d_o"], "euler2d_n": S.all_seeds()["ranocha2d_n"],
       "euler3d_o": S3.all_seeds()["ranocha3d_o"], "euler3d_n": S3.all_seeds()["chandrashekar3d_n"],
       "swe1d_o": S.all_seeds()["swe1d_o"], "swe2d_n": S.all_seeds()["swe2d_n"],
       "burgers_n": S.all_seeds()["burgers_n"]}
WRAPPER = 'module ToyPkg\nusing StaticArrays\ninclude("case.jl")\ninclude("helpers.jl")\nend\n'


def write(name, case):
    d = HERE / name / "src"
    d.mkdir(parents=True, exist_ok=True)
    for f, t in case["files"].items():
        (d / f).write_text(t)
    (d / "ToyPkg.jl").write_text(WRAPPER)
    key = {"path": "src/case.jl", "name": "flux_case", "system": case["system"], "direction": None,
           "reading": "PRIMARY", "claim": "reals"}
    (HERE / name / "KEY.json").write_text(json.dumps({"key": key}, indent=1) + "\n")


def main():
    for name, seed in FIX.items():
        write(name, P.print_case(seed))
    bad = P.print_case(S.all_seeds()["swe2d_n"])
    t = bad["files"]["case.jl"]
    assert t.count("p_avg = 0.5 * equations.gravity") == 1
    bad["files"]["case.jl"] = t.replace("p_avg = 0.5 * equations.gravity", "p_avg = 0.25 * equations.gravity")
    write("swe2d_n_mismatch", bad)


if __name__ == "__main__":
    main()
