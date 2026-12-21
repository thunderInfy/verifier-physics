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
        "r424LocFace", "r424LocExact", "r424LocReduce", "range424Guard",
        "compactDyadic_424_localize", "compactDyadic_423_localize",
    ),
    "Error": (
        "r424ErrorBound", "compactDyadic_423_error", "compactDyadic_423_reflect",
        "compactDyadic_424_error", "compactDyadic_424_reflect",
    ),
    "Bridge": (
        "compactDyadic_424_box", "compactDyadic_424_bridge",
    ),
    "Normalize": (
        "r424NormSign", "r424NormFlip", "compactDyadic_424_normalize",
    ),
    "Data": (
        "range424Mesh", "r424DataBand", "compactDyadic_424_scale", "compactDyadic_424_mesh",
        "r424DataOffset", "r424DataCost", "compactDyadic_424_data",
    ),
    "Size": (
        "r424SizeCaps", "r424SizeGap", "r424SizeRoom", "r424SizeA", "r424SizeProduct",
        "r424SizeLimit", "r424SizeCancel", "r424SizeW", "compactDyadic_424_size",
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
        "range424Point", "r424PairPoint", "compactDyadic_424_pair_guard",
        "compactDyadic_424_pair",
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
    "Tail": (
        "r424TailChoice", "r424TailKeys", "r424TailChecked", "r424TailSigned", "r424TailLookup",
        "compactDyadic_424_tail_table",
    ),
    "Endpoint": (
        "r424Endpoint_width", "r424Endpoint_faces", "compactDyadic_424_endpoint",
    ),
    "Agreement": (
        "r424Agree_scaled", "compactDyadic_424_427_guard", "compactDyadic_424_guard",
        "compactDyadic_424_426_agree",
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
    "Contact": (
        "range424Next", "r424ContactA", "r424ContactN", "r424ContactGap", "r424ContactCoord",
        "compactDyadic_424_contact",
    ),
    "Next": (
        "compactDyadic_424_through_next", "compactDyadic_424_next_iff",
        "compactDyadic_424_next_least", "FirstRange424.next_lower", "First427.next_lower",
        "First428.range424_next_lower",
    ),
}

NO_AXIOMS = {
    "range424Mesh", "r424SieveAll", "r424RowsEntry", "range424Round", "r424TableChoice",
    "r424TableGroup", "r424TableUnit", "r424TableRows", "r424TailChoice", "r424TailKeys",
    "r424ContactA", "r424ContactN",
}
PROP = {
    "r424SievePass", "range424Clear", "r424RowsCover", "r424RowsCheck", "r424RowsBatch",
    *(f"r424RowsBatch{i:02}" for i in range(1, 30)), "r424RowsData", "range424Rows",
    "range424Error", "range424Band", "compactDyadic_424_fixed", "range424Sum",
    "range424Face", "range424Far", "range424Diff", "range424Corr", "range424Out",
    "range424Exact", "range424Safe", "r424TableMargin",
}
PROP_QUOT = {
    "r424SizeCancel", "r424SieveAt", "r424Round_square", "range424Cover", "range424Residues",
    "r424TableSafe", "r424TableCheck", "r424TableCheckGroup", "r424TableBatch",
    *(f"r424TableBatch{i:02}" for i in range(1, 13)), "r424TableData", "r424TableGroups",
    "r424TableKeys", "r424TableSigned", "r424TailChecked", "r424TailSigned",
    "r424TailLookup", "r424IntervalCases",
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
NEXT_INDEX = T+8070558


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
    for i in (T, T+1, T+2, U, *range(NEXT_INDEX-4, NEXT_INDEX+1)):
        divisors = [k for k in range(3, 103) if i % k == 0]
        coords = [(k, F(i, 32*k)) for k in divisors if PARENT["fits"](F(i, 32*k), 32)]
        if NEXT_INDEX-4 <= i <= NEXT_INDEX:
            if [k for k, _ in coords] != ([51, 102] if i == NEXT_INDEX else []):
                raise ValueError("Unexpected boundary contact steps.")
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
    origin = 480*((NEXT_INDEX+479)//480)
    for offsets in ((0, 0, 0, 0, 0), (96, 0, 192, 160, 288), (0, 192, 288, 160, 384)):
        indices = [origin+j for j in offsets]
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


BOUNDARIES = """namespace NumSpec.Edge

example : compactDyadicAgrees 424 range424Guard :=
  compactDyadic_424_guard le_rfl le_rfl

example : IsLeast (compactDyadicPrecisions range424Guard) 424 ∧
    IsLeast (compactDyadicCutoffs range424Guard) 424 :=
  compactDyadic_424_next_least (by decide +kernel) (by decide +kernel)

example : range424Guard < range424Next - 1/2^114 ∧
    range424Next - 1/2^114 < range424Next ∧
    range424Next = (↑(96*(first428Lower+1027001)+8070558 : ℕ) : ℚ)/2^114 ∧
    ¬ range424Next < range424Next := by decide +kernel

example : compactDyadicAgrees 512 (range424Next - 1/2^114) :=
  compactDyadic_424_through_next (by decide) (by decide +kernel)

example : IsLeast (compactDyadicPrecisions (range424Next - 1/2^114)) 424 ∧
    IsLeast (compactDyadicCutoffs (range424Next - 1/2^114)) 424 :=
  compactDyadic_424_next_least (by decide +kernel) (by decide +kernel)

example {a m n : ℕ} (ha : FirstRange424 424 a) (hm : First427 m) (hn : First428 n) :
    96*(first428Lower+1027001)+8070558 ≤ a ∧
    96*(first428Lower+1027001)+8070560 ≤ 16*m ∧
    96*(first428Lower+1027001)+8070624 ≤ 96*n := by
  refine ⟨ha.next_lower le_rfl, ?_, ?_⟩
  · exact le_trans (by decide +kernel) (Nat.mul_le_mul_left 16 hm.next_lower)
  · exact le_trans (by decide +kernel) (Nat.mul_le_mul_left 96 hn.range424_next_lower)

end NumSpec.Edge
"""


def checked_file(here, prefix, name, reports, cases):
    source = (here / name).read_bytes().decode("utf-8")
    suffix = FAMILY["stage"](source, reports, cases)
    result = assemble(prefix, suffix)
    driver = dict(HERE=here, REPORTS=reports, CASES=cases, replay=lambda: result)
    if checked_stage(driver, name, *prefix) != suffix:
        raise ValueError(f"Inconsistent range stage for {name}.")
    return suffix


def fragment(key, prefix):
    name = f"Range424{key}.lean"
    reports = PRODUCER["reports"](
        ((f"NumSpec.Edge.{n}", axioms(n)) for n in NAMES[key]),
        {f"NumSpec.Edge.{n}" for n in NAMES[key] if n.startswith("r424")},
    )
    suffix = checked_file(HERE, prefix, name, reports, CASES.get(key, ()))
    if key == "Next":
        suffix = assemble(suffix, FAMILY["stage"](BOUNDARIES, (), ()))
    return suffix


PINS = {
    "Geometry": (
        10, 0, 12400,
        "0985d2a8aa7daa8098d7a0dfac816a54d09c8304e9eb18f905e723774fe041eb",
        1049, "6f38a6ae7c82f90df21624eee704582966cac6b9b8b8975d003d8fd3f8db7ee6",
    ),
    "Motion": (
        11, 0, 12890,
        "d41d0a9ea9f474a443a14175a87dc4949d1218d9f6d14a50f9128bf989c25a9a",
        1180, "21294e3400b8488ff3b71a93c4705a5ab2f16e41e16bd30089847415f08e96fe",
    ),
    "Localize": (
        6, 0, 8350,
        "ccf7a36718f22c131aad2b73bde9fc5c61b14c0abd4ef60ee351b7052e6a0cd4",
        605, "b69f920c846be9d79201539ecf51a544e5b0e68b6f5344c1ec7a9b53c40e2a2c",
    ),
    "Error": (
        5, 0, 3240,
        "3ef51f473b94a160b11b8f7e61156481bdaebdba983246d61dbf8276db78b610",
        503, "5bf1477cc2257ca89189f508a17407a95104c666c46f7a4b42f760cbbb99bf0e",
    ),
    "Bridge": (
        2, 0, 5379,
        "663717b564d52f22cc9e1d248e9e1f01e1e113d10fc5cde619b57353fceb176b",
        195, "5d77d6447ae0eac2b8c0275d697a241880be22fc408993aa4765c30236fc2a25",
    ),
    "Normalize": (
        3, 0, 6292,
        "577cf1738262adc7b13e5b3b2f46f5d24cedaa83c8f6b136ba9149c1ec61969f",
        312, "eeec98e8ee50929fb3ac0ced048aa66ff28b50b290710e3ce09d8eb0244958ac",
    ),
    "Data": (
        7, 0, 9337,
        "eca780c5b39ea0f02b92a6e8c812d91849f1c6003d9ba51c3ec48a713c885633",
        667, "47b1cce8eda268fe8b8f6adc7f59e0d7625a9cd3c160217822f5f31193eea66a",
    ),
    "Size": (
        9, 0, 10461,
        "f53dbeee1635bc50a5a8cbe42d0e6b6ebd2113b80b993025ef41751312ff3515",
        918, "66e93de090b9d61082628219442ede76c4e1cfbd8001651e623d9dda14318037",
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
        "e296c1892c539cafe2ba6c798218dafdb6895f27528fccc61b3105ebf4bf338a",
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
        "6f0784ce32ea65aa81b6901a5a560c684cba65a8497f97cc21d370738cf2f7a1",
        100, "b736cc7aa0f0ff8465b2cf0afce32ddec0e0a2be8c653fb455b565670a1e3c84",
    ),
    "Pair": (
        4, 0, 7310,
        "cc17f5037ce7a4c3628fabb6db41dded330c0e47b5259897a883746630fc79c0",
        394, "ef5a1bcd7afdbfe34fcd5cfdf65d5411f97c7442cc583916d5f2f2127602e798",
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
    "Tail": (
        6, 0, 3550,
        "cf67cb9041c58f4ae8c3416773f1322873a3aa4bc12f558e72e71209b545b1c5",
        525, "717aff80c4e1d506479eca9fafd65772a577f1b0c8c21c241b0c2d05bfd9923d",
    ),
    "Endpoint": (
        3, 0, 6253,
        "1a60583813fff60666007ceb681b22a29050f58cbbc02cfbc8abf784fc474521",
        323, "83de61b5586f9696d763c2e59bc4e82c48b629288a486899d18fef62adef4caf",
    ),
    "Agreement": (
        4, 0, 3403,
        "b57ab9805f93fa114710c9293d642b039d375b8a472b30463b830466d38de01f",
        411, "490e833d1de6c6597bc81840a8b3580aa6e01139e97930e19c095684f9d27930",
    ),
    "Grid": (
        2, 9, 12073,
        "787e5fe82333e87b4bf02fb2b1af67f309e38a8b7755130273c112682a640deb",
        247, "49ae4dc1c330e1a750bed479036e1a606acadebf523bc4353da2562c2480e0cc",
    ),
    "First": (
        6, 0, 4555,
        "1380d54eee8b9c4fba9307c7199059ce1910cc85446b5460dfe5bdbc3135e708",
        597, "f2035b0740b3c5e7e4bf7604f1f82c0b7822adc8493d79d1e404fe8c40887c2a",
    ),
    "Minima": (
        4, 3, 7320,
        "4dd39a1fc60ba610c52a0b6f00f7007a821d2839ba551df576d97c8b18af46e2",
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
    "Contact": (
        6, 0, 4459,
        "907eb016e84e78cba4be3bb5fd9b730134527e32ce759dbfacfcbfaf790cb73c",
        555, "be59ab5730e990f3eea0c8cd4fe8439c82c3585c29404cb4da426663cfafcce2",
    ),
    "Next": (
        6, 0, 4043,
        "00821fa36aaa316e3b1071529e4842b448117fe892c273e95a880a79dfc63c2f",
        605, "74cfc378a0688bd2f1dfef90eb6a3dcd89f0c472683322048f5d7e4f8e60e234",
    ),
}

PREFIXES = {
    "Geometry": (
        1825, 4855, 10451565,
        "a1889c4d2c5d62f62995ca567ef6e7ef5e821c5da5ab677e6a0ea87396468fa2",
        213063, "503b47336dd3fc8a36cf937bc146951f074c0c400e5b7b4af32a62471dd24fda",
    ),
    "Motion": (
        1836, 4855, 10464455,
        "ca1f12c78d375f4a0c86794af1c0b2f8f4e1804cf87827a678f1e00dbd497a25",
        214243, "ab01fd7454d7d3ad38192d9633f117f21d1036154735be47b354153d3f7145f9",
    ),
    "Localize": (
        1842, 4855, 10472805,
        "61acf8c5abfbd959ea8abf96727e5625174647e927d146ccde3d0223d3e64a08",
        214848, "0e2fa286f789f1c96808d56d96d9197d676585baab42e6fa3ae9efce95de8c37",
    ),
    "Error": (
        1847, 4855, 10476045,
        "9d47cc3aa23045a3b49fd25a8250d71a7038be74cf6e6640d06e72cd975ee2ba",
        215351, "043d6dedb84f84868a7dfebb8e310c8a54d6944e5cb0307a6dde5438b31a5762",
    ),
    "Bridge": (
        1849, 4855, 10481424,
        "88add963c36d83eac1b96015d05ef69d2f5f167fc74eb17ec1d442365ccd19aa",
        215546, "744c4916713e9d99f9f55e6ed0efc7eb15f9c53e1d97f39e52a4f22ed49abe54",
    ),
    "Normalize": (
        1852, 4855, 10487716,
        "1cd39655eb6b87b2eadb5337ae78738c9add9b18bdd710506ad1021dcf23317e",
        215858, "d021651f52f5e5feb45adf42d658217c667b6e60fb2757d16eff76565b42766e",
    ),
    "Data": (
        1859, 4855, 10497053,
        "0b9ace4aae3ad32b32f55b3b88ef6ad593b0da8c9472c8c4c48fc0e26b76d0f4",
        216525, "f68af22476fd1ea9deb18b68d08f20d721e11c3e854a44f0805b0924b7a69b8f",
    ),
    "Size": (
        1868, 4855, 10507514,
        "a016d77dc802b88d22377661d12c594c069d2ef67c23dd8f5853b7237f694ded",
        217443, "1af5ed673ff35d90345786b1ab29aa774e542a3b13b299a0c3942de34cb10e82",
    ),
    "Reduction": (
        1872, 4855, 10512399,
        "8fde1b50e834a3f060c48ce089118602724aa6f542adc7b2ebd292f0666f5b07",
        217867, "e028096d23e3ada4aa543dd7ffb8cfc25ae818478906306366b408bfc3789f83",
    ),
    "Caps": (
        1875, 4855, 10516974,
        "d0127aeaa8f288e6e29ba29d462e4fe3345878ca4c4671427ed7dc1eae1cf335",
        218183, "a9aa1ee668fbd26bc4a71a01fbe590677c790bf8cb401e52c7066edf766bf41b",
    ),
    "Parity": (
        1880, 4855, 10520068,
        "792acec173bbba7f8fafdad4950018f3ff28122043399abaaea6a54d75393dc1",
        218697, "8a3f8cd570096146e9a535620067476d74c72560aeb2e1245b236c44d25c3cba",
    ),
    "Sieve": (
        1885, 4855, 10523580,
        "15f4029ae2c486e772370529d24852d8e304415fcdbb4241f94e7127ae0e58e9",
        219091, "56442f35e35ff50e009c3a9fc5f8584931d499045f5d470affd3576cc5d86fdc",
    ),
    "Rows": (
        1921, 4855, 10536430,
        "5e68b775c5c5e867bcc7de4e6984027d30e1a1b02be6cd85d27adf070555fad5",
        221887, "4562be8b4cc77bffafe1ec1275694702d4a3ada0db5ed4a9d9f28279b75b30a8",
    ),
    "Integer": (
        1922, 4855, 10539042,
        "559af0c56f5ae2969ffa51b6a533405efebc3c0a788aaf6fa44ce2d6d5c8b207",
        221987, "2da15023d9f98262c10338ead82c7d6ab4554dac41043eb71c0f263411d760c3",
    ),
    "Pair": (
        1926, 4855, 10546352,
        "a4b1f380dd6851254e00c7b14cad0ba7b00eef227e68a90124ed83b80d45a0d5",
        222381, "c1321ab78382a7884286b57fa52da555be6c6580a1301569fab953b9ccd5700f",
    ),
    "Round": (
        1932, 4855, 10549571,
        "a13c15688a1fa62a6dcb89022ca2c4ef5a5b50b2567edfb885fcbb508b11a3ed",
        222888, "2b4bdec9306ba0b71a195d66c3123de784cd6b549dda0331d7bbecb9b699c174",
    ),
    "Cover": (
        1935, 4855, 10551512,
        "c2af68d40daa088f983b2caedacc78e36d13f91b2fe1623d8b1493495c61d314",
        223163, "5fbff0635cb3567f004c22eb2121efb81558099bd2155777773211cdcb62035a",
    ),
    "Band": (
        1941, 4855, 10555099,
        "535cf58480512b91806a4cfeac04b806673a3732dfa40aee14463be1ae085120",
        223687, "e30094e43309cae2dd07b4340e6df72baa1da6169ced340d7eb0c7a8c7aa5802",
    ),
    "Trace": (
        1950, 4855, 10559425,
        "ad7c022aa7501638566dc16a86ee4808c3f95b0df806e95b3989b338ff25bc7a",
        224284, "f33db2fa66ef328d07a9224673ececbaefe3ae9e59b7c0bb450db20a98482346",
    ),
    "Flux": (
        1952, 4855, 10563951,
        "d1dea2301595d6911fcbe344351e51b1e55b6221fbf38ae34783b2875ef13d93",
        224489, "340d59c7361bdd855ae6db8d5b1538d863ddfa4de443d3f5074b3a463bab97e0",
    ),
    "Bounds": (
        1957, 4855, 10571093,
        "6325edb26065e71dc3328c17503bc897ecc49696756279890758409105a84c81",
        225012, "4f2bce3b2a7773b2987c080e5e03ebfed5ef4f8e4a55bfdb7540a4f25310114d",
    ),
    "Residues": (
        1959, 4855, 10572805,
        "5c39eac54a55c8dada3c37255fd34294d0c0effec829771be7a83665918b8368",
        225186, "c712dd11a3cdad683d370c8608667c69eb400f5124bf540ca5e5fe38298748a5",
    ),
    "Table": (
        1987, 4856, 10597197,
        "489cba29a116535ba40266051ebf6fe410f52d09c75811ed1523f48432fd0f07",
        227651, "21ca64a95fff949bbcea45a8569c2351a7bd4ec250c0d4a56679169b552799f7",
    ),
    "Tail": (
        1993, 4856, 10600747,
        "0447c66972e05d1a515ea49b03f389c8bc3ab582ebb489e63fe706795a2cc477",
        228176, "71843958fb4b42aef3944c6abfbc5b7de03906948d966bd414518292b5c082fb",
    ),
    "Endpoint": (
        1996, 4856, 10607000,
        "60e936c3c6a32bcc9bc99db753cd20038fe151af9fa3dc41330e92dab8160151",
        228499, "6d264f7e03cb2742d0f6c65f1caf4737cfe33fe767563ed1c3e04e2cf7c86384",
    ),
    "Agreement": (
        2000, 4856, 10610403,
        "8302b366c6f404e320630d788bcba6dd33d999b7e55d6c464dd58dd7fb8279aa",
        228910, "4758bab366f1310c3198844be2f0173e8ecb7b049cf182ed8db2efaf6ce24945",
    ),
    "Grid": (
        2002, 4865, 10622476,
        "489fd19d06474a482da1bcab96dec557126da8ae3ef810279078b602f462cf41",
        229157, "9281a1cb40c9ea9d649bc7199b9a1d705cba90d6531164fb8abfaa1edb0014a4",
    ),
    "First": (
        2008, 4865, 10627031,
        "a8a0dc315d1e42d45224ae6377c472869845877439a61dd5872cdbdf541e5f01",
        229754, "20a60d346d0a2e4fb1e2666e1ec963ec64d8575e0d7508ee2f07630c6d4680eb",
    ),
    "Minima": (
        2012, 4868, 10634351,
        "1876b8a880781009828b796cb235038c4d3b24ad2c7fb89547b0844b38f19b31",
        230153, "095032ef443742e130fa78aec6fa06a549e10cd2b3c2d1906674ab6bef3af44f",
    ),
    "Corollaries": (
        2016, 4877, 10649950,
        "b65e9c2815d62ec3b30cd309a463b7b78bf8c9c20a818534b6b18bbb8d00b906",
        230613, "439cac9bd11f9359eaf1349a2eb45c5d8d7333ba5eb9e2a4110fcf987d847b7f",
    ),
    "Intervals": (
        2020, 4877, 10653114,
        "c7eb3ed9a80d755510bac712975ea2b9ac0cf155879a8adaffad1acafc9d786a",
        231029, "0fefa1bf56131eb9a34aca6dda03c98affa9cecb69b507b4c4bb3b11e7ce19c0",
    ),
    "Contact": (
        2026, 4877, 10657573,
        "dac0985adcf0d2cb1eed99232d45b0caac56157d1ac1e5fdc39a7506f936c591",
        231584, "f73d22da0080036f5df74935d5d3d2e2963051c42f9d0ac7e9c6470040ddb8f1",
    ),
    "Next": (
        2032, 4877, 10661616,
        "ea84ed4c96f183770f98699b7a0e55e2a42e32cf84e3704cd8ca81a246ed0727",
        232189, "e39d26f6be434c20805b91db44e774c42ebdfeff18fc6a300f51ec27f9637e7e",
    ),
}
FINAL_PINS = PREFIXES["Next"]


def append(prefix, key):
    suffix = fragment(key, prefix)
    check_prefix(suffix, *PINS[key])
    result = assemble(prefix, suffix)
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
