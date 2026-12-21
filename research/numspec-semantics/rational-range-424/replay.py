"""Replay the compact dyadic verdict agreement from 424 bits and both precision minima."""

import re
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
        "compactDyadic_422_localize",
    ),
    "Error": (
        "r424ErrorBound", "compactDyadic_422_error", "compactDyadic_422_reflect",
        "compactDyadic_423_error", "compactDyadic_423_reflect", "compactDyadic_424_error",
        "compactDyadic_424_reflect",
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


# These fragments use top-level declarations in a single namespace per block.
DECLARATION = re.compile(
    r"(private )?(?:noncomputable )?(?:theorem|def|abbrev|structure|inductive) (\S+)"
)


def check_declarations(module, expected):
    namespace = ""
    declarations = {}
    queries = []
    for line in module.decode("utf-8").splitlines():
        if line.startswith("namespace "):
            namespace = line.split()[1] + "."
        elif line.startswith("end NumSpec"):
            namespace = ""
        elif match := DECLARATION.match(line):
            name = namespace + match[2]
            if name in declarations:
                raise ValueError(f"Duplicate declaration {name}.")
            declarations[name] = bool(match[1])
        elif line.startswith("#print axioms "):
            name = line.split()[2]
            if not name.startswith("NumSpec."):
                name = namespace + name
            if name not in declarations:
                raise ValueError(f"Missing declaration before query for {name}.")
            queries.append(name)

    reports = re.findall(
        rb"^'(_private\._stdin\.0\.)?([^']+)' (?:depends on axioms:|does not depend on any axioms)",
        expected, re.MULTILINE,
    )
    if len(queries) != len(set(queries)):
        raise ValueError("Duplicate axiom query.")
    for name, (private, reported) in zip(queries, reports, strict=True):
        if name.encode() != reported or declarations[name] != bool(private):
            raise ValueError(f"Inconsistent axiom report for {name}.")


def check_fragment(source, reports):
    blocks = re.findall(r"^(?:namespace |end ).*$", source, re.MULTILINE)
    if blocks != ["namespace NumSpec.Edge", "end NumSpec.Edge"]:
        raise ValueError("Unexpected range namespace.")
    names = [f"NumSpec.Edge.{m[2]}" for line in source.splitlines()
             if (m := DECLARATION.match(line))]
    if names != [name for name, _ in reports]:
        raise ValueError("Range declaration order differs from the axiom queries.")


def checked_file(here, prefix, name, reports, cases):
    source = (here / name).read_bytes().decode("utf-8")
    check_fragment(source, reports)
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
        7, 0, 9188,
        "609153a097b303e3b51e637bf23db756c2f59ed3cc27967c044d1fdcd76377f0",
        706, "1d7be32b888db83be0ff5c8fd543d1fba85e10a90f70a187f343971515ba4f6d",
    ),
    "Error": (
        7, 0, 3857,
        "729d9f0ad527f14bdd4dc89a49c8664347815b07453e4409bd8d28cfb3553a8e",
        701, "ccac2b3e10143a23e869b02a1de56975779fb94912ea99d8c5e6aca0bff32086",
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
        1843, 4855, 10473643,
        "be410befeba36d59e0c356b0f1db77e38dc1c5c1e2eb83dcdd28150dbf1ba0fc",
        214949, "60494f746d8894e296c92053ad7daeb20f8b955cb49850ec76f9d42367f17c8b",
    ),
    "Error": (
        1850, 4855, 10477500,
        "6081053f41eb5e971c9093ee0f516c1eff6fdb17a63ea03bed91046677252a02",
        215650, "3cc03945ac5fd21c8c43b44c0703217411fe62803cd447ea540a6ff73759e5f9",
    ),
    "Bridge": (
        1852, 4855, 10482879,
        "947d55b484c22db806a352173fe93ff24e30c624fad23a5d05f9d8c439310381",
        215845, "0a63a25959f8e3c5cc753a2a3b004c54ca56865d38f2d51dd3a2669ce4385505",
    ),
    "Normalize": (
        1855, 4855, 10489171,
        "232d986778abbc5d4e559171322c4b13f9339a88eba58321a819e78c469662f8",
        216157, "8f0fc9ee3d295d6e46ad347783bf291dbe37412ced63985de815a46bc419c9f2",
    ),
    "Data": (
        1862, 4855, 10498508,
        "f285e30588cb84e164ebfcc9f0e4d25ecc79e337af90e93cb6cad3316394c079",
        216824, "7c61e574d0a9bcae6da1e85cdef81426d23e57d7ce345ce02a9588ab69d44c98",
    ),
    "Size": (
        1871, 4855, 10508969,
        "4600e03050e3cd5b5ab408b6e5064b7edf16dfb9182a2d1ad95c137844c6599f",
        217742, "dca802c6f964fbc666e2285fd01c4221e39728514d5d9f83f2842df263cf7900",
    ),
    "Reduction": (
        1875, 4855, 10513854,
        "5e18c6fa009cba8ec41ad8e6244fa6695bc340a37bbee76fa0c1009f9e1dab77",
        218166, "2e28fd67e5c6798303ceb1811050082153ce7c35e117a76df9dc8af69da2c3e7",
    ),
    "Caps": (
        1878, 4855, 10518429,
        "d32b8c6fe0b92af3b14ff0cea2c0ad31e2704839698abe5fb5fbabb82a0ef1b1",
        218482, "12fb009b3ec80334a9eca8d3d29509157d30f84dc2227317b22406db95a36e9b",
    ),
    "Parity": (
        1883, 4855, 10521523,
        "944f5188a9f0d190cb01bd0a0c4fd8814aa7a3aab38befd30a6f7db8be99367c",
        218996, "5707c5423c262de1d0a3e9cff04a627d003f06fbf60fbb6b14435eff699eed78",
    ),
    "Sieve": (
        1888, 4855, 10525035,
        "44a6202ba8d1660e73f0ebd811d2e2dd5cd14421f999c39da04da40a710e4ac3",
        219390, "c0ba22a31cf9f14a7dbcc51742c080340f8c57044dee1225378739408d040636",
    ),
    "Rows": (
        1924, 4855, 10537885,
        "916da7a81f1ae2c58f79843b122e83d3e4298f3137187b16c6b55920db64e61a",
        222186, "1ccb678ce22a0f0a423a8f28d3069d6fc3377d39844db3855f583ccd6d4b9f1d",
    ),
    "Integer": (
        1925, 4855, 10540497,
        "fc338bf059c295369b67c4628bff1783cda1b1d6cc389d05e81e8a5945f9aa7b",
        222286, "041ce81a58c348f0ee109e24b2747ae8e9c478afcd15e61bdaccbfe9e9997b28",
    ),
    "Pair": (
        1929, 4855, 10547807,
        "48e0f62c74fcda06ba14c7f8f98559d5b9f9c22cee0cb2dbd15a1a44f34e0b65",
        222680, "84f846b9571ab62375091c409e69587e9db7a2d4a9ae07f6f47d2ec0e69c6099",
    ),
    "Round": (
        1935, 4855, 10551026,
        "923df5580e3786fe1aa6d6ebf600bf02bef42248ab31864789d930bce56d2a80",
        223187, "92fe58627332f40c2600c8c2d3594fc1a16f050dd67dc9660f43903a7a9e4cc1",
    ),
    "Cover": (
        1938, 4855, 10552967,
        "94577775963f8afbf8ce1f22307631bdc542d34162fdfc8c9c691c355f2d415a",
        223462, "c1e5bd43e57f9ce378c9a0ed5b92285409b4eb323a8afb0eaf3d37f04de47e46",
    ),
    "Band": (
        1944, 4855, 10556554,
        "f9b19af0b598a49a1a901b5c227ec1cb3cb083530ecede63724e35800cf687db",
        223986, "67dc09b55b0a82a579787fade94acfd1b596c7f8ce346b517a36b77e54d0759f",
    ),
    "Trace": (
        1953, 4855, 10560880,
        "ebb88b06fa63faf1908398396087f1caaade2208c4a9153bc00337bbf935bd19",
        224583, "61569d9382da67c1824d3cbe588d01904b9e7ea9ca268bfc09604287e3cdad4a",
    ),
    "Flux": (
        1955, 4855, 10565406,
        "e8e2b5c1d95c30ba63cb9d5975465d5470f89883337c0ff1346c63dab3c1f00e",
        224788, "e903b39b245df9ba6e2859672070ea1b2a0ca16032676e92dfd379a1dfddca30",
    ),
    "Bounds": (
        1960, 4855, 10572548,
        "9357aa9f1511d0757c49de4ec2d6a26b21e176378bb9aeddcb99ba42dfc677d9",
        225311, "0bf46689d5d84441312cc6e6360817918cbbedc102a3059855afaacf6462a923",
    ),
    "Residues": (
        1962, 4855, 10574260,
        "c13411afcecbe63014a508a88059374ff948325b3085eaeb8c123d1019561c15",
        225485, "8349e4de934957ded4bf57cd7a564bebaf59a045c54e4662db142077e74fcaf0",
    ),
    "Table": (
        1990, 4856, 10598652,
        "fa7367a2e98ce29024e861ca03b2191ccb65170d50fc907ede2ee401605fa419",
        227950, "6651755ff7d233774573b6e8fa0bf63f265f8d118cabc337c0ca3cf44f3f0f7f",
    ),
    "Tail": (
        1996, 4856, 10602202,
        "c71fa5753273d2b2ce1d2fa95b435e3f9eee348b9a7b0069323ebe46485e1cc4",
        228475, "a91d953f6da2b20b45ababdfa4346ee7544923ac4f68ce4e9a8ca01ca3d2ecae",
    ),
    "Endpoint": (
        1999, 4856, 10608455,
        "8eb29a1fc1a00878b861da92600ce9c8ec2c2464e42df00657ff9a300269e6e3",
        228798, "2e04f9c1bbe84148d68b74f085600577a76a9a75efbe2590b837c500299b54c6",
    ),
    "Agreement": (
        2003, 4856, 10611858,
        "d5ec5be42588753c762ea908b8560bd8559cb5d87e92a3af93101f0bbd4aefc2",
        229209, "e1f3df8fab7df4ca384d7ae2b2427f2eb16cbfcbfd1113c3ac0f7d3ead3f8cf7",
    ),
    "Grid": (
        2005, 4865, 10623931,
        "9144db25894694fcc6a676ea00de4e96e634b29358d32820ac9ccd6be0275b49",
        229456, "018a73442a0a0015415c7a63f0c270f661ca89a2fb0fa9c9fed2ac8dda46cebe",
    ),
    "First": (
        2011, 4865, 10628486,
        "d492566bb9731515f9f53ef8c6dedb1f4dc18bede7ffb61d17ff1f9a9c2b2049",
        230053, "c2ea11ffa50131bd36df4475cc8cf3a8b174e2a4105518c052e38ec7037d9db5",
    ),
    "Minima": (
        2015, 4868, 10635806,
        "f510d75197b0627c950a4bedf3c615e39c2bba14a2fe75725a797e598f5d5ef9",
        230452, "4bdf4847b6db6290c821dd8b6c95b10f70a92c0132eb6cc2ee80bd3624e29fa6",
    ),
    "Corollaries": (
        2019, 4877, 10651405,
        "bfd3ac824d698812b2b7b60c153bf3f1c35aab2964c92eed4bcc459f37088fa4",
        230912, "653919e81b99e3c36ec152856dfa5d1cfc52ea604fecd4c315523beb91a076f9",
    ),
    "Intervals": (
        2023, 4877, 10654569,
        "89a55c8aca5ad482d91db77024e253f9d05685c3cc233ad91c3b6d7d28059666",
        231328, "96e0007e7418d7558e84cc0f4c2fcca63551fd1893291cba9a3b0d9606479623",
    ),
    "Contact": (
        2029, 4877, 10659028,
        "e6d78f4ee51ca897d9c4325ba6b6963495c8100ed676bdc3802299302f32a277",
        231883, "9d809e022fa07f8c6f27994b4d88d1c75ad34427b988299313de11890e228ff6",
    ),
    "Next": (
        2035, 4877, 10663071,
        "8e7a424007b595fa968257a9f00e909935d4ef79cc7d8613abd7d8c28ffaa79d",
        232488, "88788cf9273293b8a0b32af94f9aab84010e6871dca52c19bf2a20633951596e",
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
    check_declarations(*result)
    check_prefix(result, *FINAL_PINS)
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=10800)
