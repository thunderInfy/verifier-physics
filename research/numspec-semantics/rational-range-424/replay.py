"""Replay the compact dyadic verdict agreement from 424 bits and both precision minima."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-paired-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PARENT_PINS = (
    1815, 4855, 10439165,
    "e2e760eec05c2cfad44a68a4497cec941fadcc0279a5afe2f00e294c65b1dd03",
    212014, "5cd211c779e5c1adc9aac8cb2f3fa8c96b9bf3c789b9288125e68b4d93b8ad62",
)

NAMES = {
    "Geometry": (
        "r424Geom_range", "r424Geom_gap", "r424Geom_near", "compactDyadic_424_sign",
        "r424Geom_speed", "r424Geom_mesh", "r424Geom_inside", "r424Geom_bounds", "r424Geom_pos",
        "compactDyadic_424_centers",
    ),
    "Motion": (
        "r424MotionBudget", "r424MotionSplit", "r424MotionInside", "r424MotionLocal",
        "r424MotionSmall", "r424MotionTrial", "r424MotionExterior", "r424MotionGrid",
        "r424MotionUnit", "r424MotionFar", "compactDyadic_424_motion",
    ),
    "Localize": (
        "r424LocFace", "r424LocExact", "r424LocLarge", "compactDyadic_424_localize",
    ),
    "Error": (
        "r424ErrorBound", "compactDyadic_424_error", "compactDyadic_424_reflect",
    ),
    "Bridge": (
        "compactDyadic_424_box", "compactDyadic_424_bridge",
    ),
    "Normalize": (
        "r424NormSign", "r424NormFlip", "compactDyadic_424_normalize",
    ),
    "Data": (
        "range424Mesh", "r424DataBand", "compactDyadic_424_scale", "compactDyadic_424_mesh",
        "compactDyadic_424_data",
    ),
    "Size": (
        "r424SizeCaps", "r424SizeGap", "r424SizeRoom", "r424SizeA", "r424SizeLimit",
        "r424SizeCancel", "r424SizeW", "compactDyadic_424_size",
    ),
    "Reduction": (
        "r424RedSmall", "r424RedResidues", "r424RedEliminate", "compactDyadic_424_reduction",
    ),
    "Caps": (
        "r424Cap_denominator", "r424Cap_height", "compactDyadic_424_caps",
    ),
    "Parity": (
        "r424ParityCoprime", "r424ParityDvd", "compactDyadic_424_tie", "r424ParityNum",
        "compactDyadic_424_odd",
    ),
    "Sieve": (
        "r424SieveAll", "r424SieveAt", "r424SievePass", "range424Clear",
        "compactDyadic_424_sieve",
    ),
    "Rows": (
        "r424RowsEntry", "r424RowsCover", "r424RowsCheck", "r424RowsBatch",
        *(f"r424RowsBatch{i:02}" for i in range(1, 30)), "r424RowsData", "range424Rows",
        "compactDyadic_424_rows",
    ),
    "Integer": (
        "compactDyadic_424_integer",
    ),
    "Pair": (
        "range424Point", "r424PairPoint", "compactDyadic_424_pair",
    ),
    "Round": (
        "range424Round", "range424Error", "compactDyadic_424_round",
        "compactDyadic_424_translate", "r424Round_square", "compactDyadic_424_period",
    ),
    "Cover": (
        "range424Cover", "r424Cover_grid", "compactDyadic_424_cover",
    ),
    "Band": (
        "range424Band", "compactDyadic_424_pad", "compactDyadic_424_fixed", "r424Band_scaled",
        "compactDyadic_424_band", "compactDyadic_424_exact",
    ),
    "Trace": (
        "range424Sum", "range424Face", "range424Far", "range424Diff", "range424Corr",
        "range424Out", "range424Exact", "compactDyadic_424_trace", "compactDyadic_424_candidate",
    ),
    "Flux": (
        "r424Flux_bounds", "compactDyadic_424_flux",
    ),
    "Bounds": (
        "compactDyadic_424_window", "r424Bounds_mul", "r424Bounds_product", "r424Bounds_pad",
        "compactDyadic_424_bounds",
    ),
    "Residues": (
        "range424Residues", "compactDyadic_424_residues",
    ),
    "Table": (
        "range424Safe", "r424TableMargin", "r424TableSafe", "r424TableChoice", "r424TableCheck",
        "r424TableGroup", "r424TableCheckGroup", "r424TableBatch", "r424TableUnit",
        *(f"r424TableBatch{i:02}" for i in range(1, 13)), "r424TableData", "r424TableGroups",
        "r424TableKeys", "r424TableRows", "r424TableSigned", "r424TableLookup",
        "compactDyadic_424_table",
    ),
    "Endpoint": (
        "r424Endpoint_width", "r424Endpoint_faces", "compactDyadic_424_endpoint",
    ),
    "Agreement": (
        "r424Agree_scaled", "compactDyadic_424_426_agree",
    ),
    "Grid": (
        "r424GridStep", "compactDyadic_424_grid",
    ),
    "First": (
        "FirstRange424", "r424FirstMono", "r424FirstScale", "compactDyadic_424_first_iff",
        "FirstRange424.witness", "FirstRange424.agree_iff",
    ),
    "Minima": (
        "range424Least", "range424Cutoff", "r424MinClassify", "compactDyadic_424_minima",
    ),
    "Corollaries": (
        "compactDyadic_424_through_range", "compactDyadic_first_range424",
        "compactDyadic_424_range_iff", "compactDyadic_424_range_least",
    ),
    "Intervals": (
        "compactDyadic_424_adjacent_iff", "r424IntervalCases", "r424IntervalCompress",
        "compactDyadic_424_different_iff",
    ),
}

NO_AXIOMS = {
    "range424Mesh", "r424SieveAll", "r424RowsEntry", "range424Round", "r424TableChoice",
    "r424TableGroup", "r424TableUnit", "r424TableRows",
}
PROP = {
    "r424SievePass", "range424Clear", "r424RowsCover", "r424RowsCheck", "r424RowsBatch",
    *(f"r424RowsBatch{i:02}" for i in range(1, 30)), "r424RowsData", "range424Rows",
    "range424Error", "range424Band", "compactDyadic_424_fixed", "range424Sum", "range424Face",
    "range424Far", "range424Diff", "range424Corr", "range424Out", "range424Exact",
    "range424Safe", "r424TableMargin",
}
PROP_QUOT = {
    "r424SizeCancel", "r424SieveAt", "r424Round_square", "range424Cover", "range424Residues",
    "r424TableSafe", "r424TableCheck", "r424TableCheckGroup", "r424TableBatch",
    *(f"r424TableBatch{i:02}" for i in range(1, 13)), "r424TableData", "r424TableGroups",
    "r424TableKeys", "r424TableSigned", "r424IntervalCases",
}


def axioms(name):
    if name in NO_AXIOMS:
        return "does not depend on any axioms"
    if name in PROP:
        return "depends on axioms: [propext]"
    if name in PROP_QUOT:
        return "depends on axioms: [propext, Quot.sound]"
    return PRODUCER["STANDARD"]


MOVING = PARENT["PARENT"]
B, R, S = PARENT["B"], PARENT["R"], PARENT["S"]
GRID = 2**114
T = 96*(S+1027001)
U = 96*(S+25087150853441)


def endpoints(name, pair, p, at, gap, rounded, flip=False):
    if flip:
        pair = tuple(PARENT["reflect"](z) for z in reversed(pair))
    if max(map(abs, pair[0]+pair[1]))*R != at:
        raise ValueError("Unexpected admission guard.")
    values = []
    for precision in (None, p):
        x, y = (trace[-1] for trace in MOVING["traces"](pair, precision))
        values.append((x, y, (y-x)*2**323))
    if [g for _, _, g in values] != [gap, rounded]:
        raise ValueError("Unexpected scaled gap.")
    cs = [at-PARENT["CELL"], at]
    tests = []
    for op, check, (x, y, g) in zip(
        ("H", f"HRounded {p}"), ("check", f"checkRounded {p}"), values, strict=True
    ):
        answers = [c >= at and g < 0 for c in cs]
        tests.append(f"ends ({op} f w.lam) = ({x}, {y}, {g})")
        tests.append(f"(cs.map fun c => {check} ⟨f,c⟩ w) = {str(answers).lower()}")
    witness = "⟨v.lam, rev v.v, rev v.u⟩" if flip else "v"
    reflection = "  let rev := fun z : Triple ℚ => (-z.2.2,-z.2.1,-z.1)\n" if flip else ""
    return (
        f"let v := {name}\n" + reflection + f"  let w : Witness := {witness}\n"
        "  let f := Paper.localFlux\n"
        "  let ends := fun h : Triple ℚ → ℚ => (h w.u, h w.v, (h w.v - h w.u)*2^323)\n"
        f"  let cs : List ℚ := [{cs[0]}, {cs[1]}]\n"
        "  decide (" + " ∧\n    ".join(tests) + ")", "true",
    )


def witnesses():
    x = -F(5*B+16, 3)
    pair = ((x/B, F(S), F(4-S)), ((x+10)/B, F(S+2), F(4-S)))
    yield endpoints("tExC", pair, 423, R*(S+2), -20, 0)
    for p in range(424, 428):
        # At 427 the verdict agrees even though the numerical gap has changed.
        for flip in (False, True):
            yield endpoints("movingLow", MOVING["PAIRS"][0], p, F(U, GRID), -3,
                            0 if p < 427 else -4, flip)


def contact():
    # A single boundary coordinate, independent of the update and comparison.
    for i in (T, T+1, T+2, U):
        divisors = [k for k in range(3, 103) if i % k == 0]
        coords = [(k, F(i, 32*k)) for k in divisors if PARENT["fits"](F(i, 32*k), 32)]
        expected = ", ".join(f"({k}, {x})" for k, x in coords)
        yield (
            f"let i : ℕ := {i}\n  let ks := (List.range 100).map (· + 3)\n"
            "  let ds := ks.filter fun k => i % k == 0\n"
            "  let xs := ks.map fun k => (k, (i : ℚ)/(32*k))\n"
            "  let ok := xs.filter fun (_, x) => decide (x.num.natAbs < 10^32 ∧\n"
            "    x.den < 10^32 ∧ x.den = 2^x.den.log2)\n"
            f"  decide (first428E + 1027001*first428Step = ({T} : ℚ)/2^114 ∧\n"
            f"    movingLowB = ({U} : ℚ)/2^114 ∧ ds = {divisors} ∧ ok = [{expected}])", "true",
        )


def signed():
    # Synthetic gaps and near-coordinate residues for k = 3, e = -1 at 424 bits.
    def error(x):
        y = x*x
        for width, factor in ((2, 1), (2, 1), (8, -1), (32, 3)):
            y = width*round(F(factor*y, width))
        return -3*x*x-y

    inputs = [(-3, 1, 0), (0, 1, 31), (-3, 7, 4), (3, 4, 7), (1, 0, 0)]
    rows = []
    for g, x, y in inputs:
        z = g+error(y)-error(x)
        rows.append((-g, z, g < 0, z < 0))
    return (
        f"let xs : List (Triple ℤ) := {inputs}\n"
        "  let err := range424Error 3 (-1) 2 2 8 32\n"
        "  let rows := xs.map fun (g,x,y) =>\n"
        "    let z := g + err y - err x\n"
        "    (-g, z, decide (g < 0), decide (z < 0))\n"
        f"  decide (rows = {str(rows).lower()})", "true",
    )


def minima():
    # Hypothetical first failures on the common grid. Compare with direct suffix tests.
    for offsets in ((0, 0, 0, 0, 0), (96, 0, 192, 160, 288), (0, 192, 288, 160, 384)):
        indices = [T+j for j in offsets]
        a, b, d, m, n = indices
        if m % 16 or n % 96 or m > n:
            raise ValueError("Invalid hypothetical grid indices.")
        args = f"{a} {b} {d} {m//16} {n//96}"
        probes = sorted({2*i+j for i in indices for j in (-1, 0, 1)})
        results = []
        for t in probes:
            good = [t < 2*i for i in indices] + [True]
            cuts = [all(good[j:]) for j in range(6)]
            results.append((424+good.index(True), 424+cuts.index(True)))
        yield (
            f"let ts : List ℕ := {probes}\n"
            "  let rows := ts.map fun t =>\n    let c := (t : ℚ)/2^115\n"
            f"    (range424Least {args} c, range424Cutoff {args} c)\n"
            f"  decide (rows = {results})", "true",
        )


CASES = {"Table": (signed(),), "Grid": tuple(contact()), "Minima": tuple(minima()),
         "Corollaries": tuple(witnesses())}


def fragment(key):
    name = f"Range424{key}.lean"
    reports = PRODUCER["reports"](
        ((f"NumSpec.Edge.{n}", axioms(n)) for n in NAMES[key]),
        {f"NumSpec.Edge.{n}" for n in NAMES[key] if n.startswith("r424")},
    )
    cases = CASES.get(key, ())
    source = (HERE / name).read_bytes().decode("utf-8")
    return name, reports, cases, FAMILY["stage"](source, reports, cases)


PINS = {
    "Geometry": (
        10, 0, 12315,
        "423a9fb1fa0fcb2a9c68292aea24ccb78f46c733ead58e6a6ecc46e3d68b0cd3",
        1049, "6f38a6ae7c82f90df21624eee704582966cac6b9b8b8975d003d8fd3f8db7ee6",
    ),
    "Motion": (
        11, 0, 12890,
        "f0d39c8eb25e6b543b7476c4e74602c6631de840160d51729af303734272e4c3",
        1180, "21294e3400b8488ff3b71a93c4705a5ab2f16e41e16bd30089847415f08e96fe",
    ),
    "Localize": (
        4, 0, 6505,
        "c935da33e397711a282f20e99dd25d80900ab5bc5ecb22cd0c38804de5eed9b8",
        415, "cbb685e46fcae7b3d22a247d437f3312fb0e88e5932546e4f5ddf1537e39485b",
    ),
    "Error": (
        3, 0, 2623,
        "ebf646f078e699a03aa248a6a2b61201c899e1df33f77c98af94d973c45e2a3b",
        305, "23a6e9c28c9e6be70e1aec8073a6334b42f200c8d6510e49787a78dc0d8ab14c",
    ),
    "Bridge": (
        2, 0, 5442,
        "ed9448379a02fea523e7cbac23260b5fbb2eb22aa62769b9be05af8521a62d2c",
        195, "5d77d6447ae0eac2b8c0275d697a241880be22fc408993aa4765c30236fc2a25",
    ),
    "Normalize": (
        3, 0, 6379,
        "220656cf4a5b78d21443de2e90c36676f8da40b4fe255bccbe07d93ae6f483f6",
        312, "eeec98e8ee50929fb3ac0ced048aa66ff28b50b290710e3ce09d8eb0244958ac",
    ),
    "Data": (
        5, 0, 7849,
        "7091379b5755bc2782c038cd64b92d74efc36ceff2fad80102b19f71c89d1d36",
        455, "aa61c9ea33fc9458a0e8662d3d41e6daba1baa8835e7c555c30da02c77ea2009",
    ),
    "Size": (
        8, 0, 9969,
        "c486d27ba1be409a1f9f1fe222b816e70e2b3fb9ab2c649eb530a13ae4a329de",
        810, "0bc91df224f5d365f217bc1b8c441a8599d45c08f499ecefb56a4b0a74d83f2c",
    ),
    "Reduction": (
        4, 0, 4885,
        "d77e93d3d2058fb16b812385c999bff12d2b9e8fa38a9aea10ba89ab76008683",
        424, "e9629291ca6d4f0035475e305663f418f82eb507cf49200a39a60f3ac7670958",
    ),
    "Caps": (
        3, 0, 4575,
        "7449e92b8533395d30e1f299a9b78fd058e523548699da917423a94458b9ff34",
        316, "7e7f9e9610376a409ff2fc38a751d7a9f458b2ee2117dfdaacf254190e015a84",
    ),
    "Parity": (
        5, 0, 3094,
        "eb6300bfc0f3de59b61eca252b63ffc8581c8759c0351e3085e97f77951f8737",
        514, "208c5b2ff1d91c0a5962625e725f5c6d99d8adb800b20d0d8dc8245f28b00442",
    ),
    "Sieve": (
        5, 0, 3512,
        "fbc6574139341eaf8843ab40d9d3e5657ad3fee6b442a2c7ecc1ae334060d5bb",
        394, "aa637d5887bf6458b97a2c54fb19a5ce4955a544e57c2a2f49c136a56ee9d8a5",
    ),
    "Rows": (
        36, 0, 12850,
        "583308ce96656564a300b6abc9975c59fe16875b38aeb18a05abd5378b21ae53",
        2796, "0ea11057e34ed834f199d3fde7306faa8fbb8accb89d92b56b52ba1e94acf3f5",
    ),
    "Integer": (
        1, 0, 2612,
        "a968643a58b75651530f6f6ead13a63e5b0fe78d4e1eb3ecda0b9cae9f14b742",
        100, "b736cc7aa0f0ff8465b2cf0afce32ddec0e0a2be8c653fb455b565670a1e3c84",
    ),
    "Pair": (
        3, 0, 6341,
        "b96a5b1d07ec59bff204a625bfdb4616295183cfd5d2c4471a05167ef4ddd83d",
        291, "b66a6cae653c839f50122b44b99b0f5a787399523bd726838db41d7f4ab9cd5a",
    ),
    "Round": (
        6, 0, 3219,
        "6e3516a827891fe6a04e9514816f863e903f174abce1273ef8415963babb75d2",
        507, "c163a8f91848562a7a06d5747d2602b307faa09933453c070bd1dc94cebfc01d",
    ),
    "Cover": (
        3, 0, 1941,
        "67f340a7539e9f6d1b7924c5806f737682f2b5a91015bdbe8cc9d3acf489c600",
        275, "561e018e42b88779c680617b9dfd42b7a2addd8d0eeb54971cbe199b8cf58790",
    ),
    "Band": (
        6, 0, 3587,
        "63aaeeb71351794fe3fe71b27baf6dec2448b72c61afbe3242be93591a4f24e8",
        524, "15d4590b42841c5e260b95c3ba8ec882b890b6a3b3afc4c67448be53cf1a8df6",
    ),
    "Trace": (
        9, 0, 4326,
        "ccb86229a37bea6ea6256b63fbd50ef93d43ffe529066d836cb5fba1c8e8fd87",
        597, "1207ee553682081d722a44168687a26c24b4d40fa4f9e47701856a3e2604e785",
    ),
    "Flux": (
        2, 0, 4526,
        "9c3154903c92885681e05bbc3c7b9ca14a40adf7453233314e983011e88ecd65",
        205, "1d47ef6e1d6cc8fe6682046fcc10fb28ed5a77700fd49769eb39f4afbcb11def",
    ),
    "Bounds": (
        5, 0, 7142,
        "1f1d821b7e04ef05ddea41cd9b7f28320aeb68e15921e0eff7272ddac0a3a6e0",
        523, "7da09f2f59e310350406f29b3ee61cedfbde90c79fa961b57bcaa74beb088ac6",
    ),
    "Residues": (
        2, 0, 1712,
        "dfb3404208c375e549505c4d91a515545605ab635dcf3368532c38e898a9083d",
        174, "8ef38e330b268ef8c699d2ef4362b804aa17a6825e50900b4e74d7e92afcd6ad",
    ),
    "Table": (
        28, 1, 24392,
        "3d3778b3b8531b1ab059627983393162b3cd8e9dd361bebc95379b5f0b89005e",
        2465, "b1834510ab6b2f84a35ea6043b139926acb188c21ee37653d9456950bb7102c6",
    ),
    "Endpoint": (
        3, 0, 6253,
        "1a60583813fff60666007ceb681b22a29050f58cbbc02cfbc8abf784fc474521",
        323, "83de61b5586f9696d763c2e59bc4e82c48b629288a486899d18fef62adef4caf",
    ),
    "Agreement": (
        2, 0, 2552,
        "042798e0e8c634455f75c16f0924b8e93fe1916a913e107e2985a0b131634077",
        211, "4b4bdbba5cc2b9c7ebbd04623272383c338feec65d08c2bba2264fe0e4cdc9a0",
    ),
    "Grid": (
        2, 4, 9469,
        "6ec9b09e79124ab8f21d14c220b14238ab11cb793b883ff0c6a3fdcd6bba952e",
        222, "0b80238b7df2fab84b480a11453335f9feb32dadc44f8a6ee15f57ef517ae66e",
    ),
    "First": (
        6, 0, 4555,
        "1380d54eee8b9c4fba9307c7199059ce1910cc85446b5460dfe5bdbc3135e708",
        597, "f2035b0740b3c5e7e4bf7604f1f82c0b7822adc8493d79d1e404fe8c40887c2a",
    ),
    "Minima": (
        4, 3, 7320,
        "d6c2a8a231e070e4caa7d00ca5d20953175c6d94bb34b2fd5cc7135883bea70f",
        399, "357008978426caa6fa498a1b7ff7bcabadbbd9e80b6a9b2a102f8441a451df27",
    ),
    "Corollaries": (
        4, 9, 15599,
        "8a0967495b4fd418d41659ce0c68522d68c618ee8bafc0774f00753636697318",
        460, "492c231bcd6e6ddced97b692b096faa9a1b20a1aea92168a969ace91abec8cac",
    ),
    "Intervals": (
        4, 0, 3164,
        "823ce98f02eb986a8b5425b06ffc28a135747992d7b8a26bfb58115f8046a92a",
        416, "ae4f263b3d5ea2f7d524325a8a545f6a633ffdd37eabdcbebc34b351ef0bd2ad",
    ),
}

PREFIXES = {
    "Geometry": (
        1825, 4855, 10451480,
        "3103bd2942e7e2b0edfcc8140be103d282242949e013abea1d230a28d9dc1cec",
        213063, "503b47336dd3fc8a36cf937bc146951f074c0c400e5b7b4af32a62471dd24fda",
    ),
    "Motion": (
        1836, 4855, 10464370,
        "89241de7385594d497610c9796ead16b5f3899b604a632433fc9778b56a7ae9d",
        214243, "ab01fd7454d7d3ad38192d9633f117f21d1036154735be47b354153d3f7145f9",
    ),
    "Localize": (
        1840, 4855, 10470875,
        "85889ca5540c333eacb3ba10c3c233758180a354d20d420c5c1b5f807fd323fa",
        214658, "2c0291306f6356189b368e9fc809d6bf90cb0f429ed741e38f70b7d6a1c4f53e",
    ),
    "Error": (
        1843, 4855, 10473498,
        "5abaadf9aafd82a59b8908953de6d29027d1c14783033469f828a6a39ead0888",
        214963, "b954de36cb87493fd698ccdb46b752931e3fc0e2bde589b50fa47e1d4ae0f9f5",
    ),
    "Bridge": (
        1845, 4855, 10478940,
        "d0b68edb10dd1fcb827daa86aa7c24b9b8f6044d1d7ea9df814127ce81de3d7b",
        215158, "a3fa475a4139137b0859e6f9afe57862f4eb4927cf25a9ba5b2ac6c864760f62",
    ),
    "Normalize": (
        1848, 4855, 10485319,
        "e486f3e52a4d47d3c74b9a949fe3b6edf14159467534ffb376d71c772549d9a3",
        215470, "3fb664a1f1594ac9f38706f79ce3819c3fa504283fd5c8036cc8619d90a0d5de",
    ),
    "Data": (
        1853, 4855, 10493168,
        "df55759c817068e98bd5d1b9021a7cdcfef340c353e56ee537cf6b8149d5a4ae",
        215925, "a3b6f7fc09fc8d99f3216934289c2152a08361413bc20aa22e776ec82081db71",
    ),
    "Size": (
        1861, 4855, 10503137,
        "729358ddebb77f72c62c378ef92b44b4262da6ff7c24bba536e511c760dd1c8b",
        216735, "b2744a3d0d905ffc51020b682160659ceb602ed5205e12fb742d8d9963ce5c73",
    ),
    "Reduction": (
        1865, 4855, 10508022,
        "3d8614d5fa4fdfb35fbc9c12bf30e072f758b0db119e40155499ab98a2dd860e",
        217159, "4ecb03e4a8e2fefe2dded2c68f3fa60fbca4c4772a79dacc2665d9f678958b22",
    ),
    "Caps": (
        1868, 4855, 10512597,
        "3f80a22c4063dcacad53532db6b619f5bb5362f7702a47e5c3d072ed314f7489",
        217475, "1c88aa2731fc47b6c7e23dbcb2bb6629c04bc1275eb32233e7537b7f705050d4",
    ),
    "Parity": (
        1873, 4855, 10515691,
        "d8971356f22131b2312cc6312dd1541f92231150668c30d34f755e208bede4fd",
        217989, "67e35ea1a4d1ded7f59ca97949e07c177149538d22afc14577a0317efe18d2b7",
    ),
    "Sieve": (
        1878, 4855, 10519203,
        "c183214c3d5f547d6ac48c0bd0abd9f08b155871e6f4a14f8e6fac33b256223c",
        218383, "369f3f36f984224142d3f94aa143e8fb28c4b4716ff4c8f2f364b564c6f97f94",
    ),
    "Rows": (
        1914, 4855, 10532053,
        "aa2dca3d959b02b9909d2498fd95f9b16eae5f6d0aa34145a7417b6a0e3f04db",
        221179, "f2c3edc19d1ec99ab3a0d848b38da9710c9ef848557415bd9a7583e2fbf0d881",
    ),
    "Integer": (
        1915, 4855, 10534665,
        "d6c18c4c91c22419cd693627689dc1921e8cffb0070e9a386308a22f2ebe7f78",
        221279, "e5d1ec68a0ebeb8f43734b0a4849563e3765c798bd62f26a013321884a250276",
    ),
    "Pair": (
        1918, 4855, 10541006,
        "28defa5910143417d06c6b0df2e21b58b55b1c7601a886ddd1ed8ce462f8d741",
        221570, "43015b3efc4987290c1de6d4c34808486e751a4da58b6e463f3b4a976210cece",
    ),
    "Round": (
        1924, 4855, 10544225,
        "25a529296336063c8089170dc60c983dd3c16c1f9de0f6741a565a7ce358cf29",
        222077, "0e1a63bda205684e9df07b5282fd48763a93ee6ba33ed7c43601bf84eeba0e79",
    ),
    "Cover": (
        1927, 4855, 10546166,
        "02ffde101664bcc887738ae50e43806741173272158a543a1c80306b21d72fce",
        222352, "acfca0c9c618f28a1cf37afca7b476f6cd42db0cb708718f582241a9139c5445",
    ),
    "Band": (
        1933, 4855, 10549753,
        "be4664ffa6dde4db65881ca180aca56ba15bc768e25ac313eb77002c49f06c8f",
        222876, "eebc387dfca6cb36246357c06f5295decb89cebbe5ba96cc217b83a7d2b38b90",
    ),
    "Trace": (
        1942, 4855, 10554079,
        "765174ec887ff39aa95e6dc9c1b765c87d010c0cec60ce795ef829e2f3eaa4c3",
        223473, "a96bb49ee40dad25d600f7498002eda913510302cec86d7cccf72a316a0ec152",
    ),
    "Flux": (
        1944, 4855, 10558605,
        "2980a353d1872ec9344b821668e6df080c2b7f4966ee8cf4d1c172855a4d401d",
        223678, "444a654ea59c65a433e8160eb387b83bc8f04a4a81f12585910bce2526cbb9a4",
    ),
    "Bounds": (
        1949, 4855, 10565747,
        "2d5975ae25a0dc3099239fc6e6da47b7244b02c186fe4b9f7a441b57d8b42ec3",
        224201, "cf374db2c4978fb9e3adef2497a9976ec4d8ebfbf3c390fd9b8fc627f666e8f1",
    ),
    "Residues": (
        1951, 4855, 10567459,
        "88c8afb9ed73da60390da1e6a81099d14b014cc4b445d16a7286034fdae28ff2",
        224375, "1b2e54a52e2e1327326a181be456f754635ecc71fff3628544aa0543cc79d886",
    ),
    "Table": (
        1979, 4856, 10591851,
        "4de7865ded3061b699c72cb7a9fc5b625566754da30610328624e299c66cfe5c",
        226840, "6fd8ed738645aebef2eb7c5e106084e41a99c805355fe70b41d325daf415dd66",
    ),
    "Endpoint": (
        1982, 4856, 10598104,
        "8086853fe221fdd0460a01281726cf1e0a307caaf3576db102aa56c2db8997e5",
        227163, "ca15ad03a6c0968185dfbc62755f374ddfb1856d3e6b62d877fc2820a8f8be4f",
    ),
    "Agreement": (
        1984, 4856, 10600656,
        "795d5fc93d802686faa95af68a7891af53319e31c28792aed67a60111f0b1d79",
        227374, "f4e6fb0b452f16e5567b07324444d60a7f6bcc85b5891b0c6c4882a079b9e4e6",
    ),
    "Grid": (
        1986, 4860, 10610125,
        "0e0fbf3bb7625571d03e6e6599b3a700f78892dec667e491d79083813070f8b1",
        227596, "ad5ac1603c254cf3faf8a6769d016dcabe3183b42ab9bcbd070efe772ff3c07b",
    ),
    "First": (
        1992, 4860, 10614680,
        "e186663593a5bb2b73fc8f961b3b075cdffb6e54b0f21fb5c1953633796486dd",
        228193, "3f0029a12fad54b1c68c4b78a503a9a36ec91a8c2d0a93a1f3a04489b6949d9f",
    ),
    "Minima": (
        1996, 4863, 10622000,
        "d4b55d967d8a6d58ad0bf66916eda4a3747d332d626d4d93be89269ed7950d15",
        228592, "94f0203d1e7b0dfb97aa2dd0fe687eb9badf0f245b9e3e29a416a26306548ed3",
    ),
    "Corollaries": (
        2000, 4872, 10637599,
        "11ea475b14a123dbea6e8badb42a263d3d8342ffac13e7411a771d5c7f5bd62c",
        229052, "d9aadf403a294997f95bae1083d0a995273cab5af6c981dac06a85a68b82b349",
    ),
    "Intervals": (
        2004, 4872, 10640763,
        "71f471fff498e3eeb457e50e741a9733682833bf8c7647dc8a8fff38f0719aa9",
        229468, "85ecf35de380dcceff3e544a8159409469d1e68d261812e9a24beb79a431b0a4",
    ),
}
FINAL_PINS = PREFIXES["Intervals"]


def append(prefix, key):
    name, reports, cases, suffix = fragment(key)
    check_prefix(suffix, *PINS[key])
    result = assemble(prefix, suffix)
    driver = dict(HERE=HERE, REPORTS=reports, CASES=cases, replay=lambda: result)
    if checked_stage(driver, name, *prefix) != suffix:
        raise ValueError(f"Inconsistent range stage for {name}.")
    check_prefix(result, *PREFIXES[key])
    return result


def replay() -> tuple[bytes, bytes]:
    result = PARENT["replay"]()
    check_prefix(result, *PARENT_PINS)
    for key in NAMES:
        result = append(result, key)
    check_prefix(result, *FINAL_PINS)
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
