"""Replay the 405-bit minimum and its separation from a uniform cutoff for compact Burgers verdicts."""

from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-range-422/replay.py"))

PREFIX_PARENT = (
    2160, 4877, 10804754, "b459b22d094b9130ebe2b08095d4eda37292b236ad6db5359f799f2ca4404fc9",
    245195, "1447ab4fc871208fc98efc9f3968baf5f230fd4f848a913c35729571d6a34ca2",
)

PREFIX_NAMES = {
    "Halve": (
        "r405HalveFraction", "r405HalveStep", "r405HalveField", "r405HalveDouble",
        "r405HalveStates", "r405HalveRN", "r405HalveRN4", "r405HalveFace", "r405HalveH",
        "compactDyadic_reduce_step",
    ),
    "Localize": ("r405LocFace", "r405LocExact", "r405LocReduce"),
    "Reduce": ("r405ReduceLocalize", "r405ReduceGap", "compactDyadic_405_reduce"),
    "Geometry": (
        "r405Geom_range", "r405Geom_gap", "r405Geom_near", "r405Geom_mesh", "r405Geom_inside",
        "r405Geom_pos", "compactDyadic_405_geometry",
    ),
    "Motion": (
        "r405MotionSmall", "r405MotionTrial", "r405MotionExterior", "r405MotionFar",
        "compactDyadic_405_motion",
    ),
    "Mesh": (
        "range405Mesh", "r405MeshRatio", "r405MeshEndpoints", "r405MeshBounds",
        "compactDyadic_405_scale", "compactDyadic_405_mesh", "compactDyadic_405_refine",
    ),
    "Normalize": ("r405NormReflect", "r405NormBridge", "compactDyadic_405_normalize"),
    "Data": ("r405DataSmall", "r405DataLimits", "r405DataGuard", "compactDyadic_405_data"),
    "Gap": ("r405GapEndpoint", "compactDyadic_405_gap"),
    "Cost": (
        "r405CostMotion", "compactDyadic_405_signed_cost", "compactDyadic_405_cost",
        "r405CostSquare", "compactDyadic_405_motion_bounds",
    ),
    "Cancel": ("r405CancelStationary", "compactDyadic_405_cancel"),
    "Aligned": (
        "compactDyadic_405_step", "r405AlignedIndex", "compactDyadic_405_aligned",
        "compactDyadic_405_unaligned",
    ),
    "Narrow": (
        "compactDyadic_405_width_bounds", "r405NarrowSquare", "compactDyadic_405_narrow",
    ),
    "Corner": (
        "r405CornerNeighbors", "r405CornerFlux", "r405CornerSizes", "r405CornerGrid",
        "compactDyadic_405_corner",
    ),
    "Band": (
        "range405Bits", "compactDyadic_405_bits_le", "compactDyadic_405_width",
        "compactDyadic_405_band",
    ),
    "Factor": (
        "r405FactorDepth", "r405FactorBound", "r405FactorGrid", "compactDyadic_405_factor",
    ),
    "Side": ("r405SideSquare", "compactDyadic_405_side", "compactDyadic_405_side_limit"),
    "Positive": ("compactDyadic_405_positive",),
    "Cap": ("r405CapBounds", "compactDyadic_405_cap"),
    "Transfer": ("compactDyadic_405_search_mesh", "compactDyadic_405_transfer"),
    "Spread": (
        "r405SpreadOdd", "compactDyadic_405_shift", "r405SpreadMono", "r405SpreadEven",
        "r405SpreadPad", "compactDyadic_405_spread",
    ),
    "Widths": (
        "range405Grid", "compactDyadic_405_widths", "r405WidthsBits",
        "compactDyadic_405_spread_bound",
    ),
    "Lost": (
        "r405LostWidth", "r405LostUnit", "r405LostRound", "r405LostError",
        "compactDyadic_405_lost",
    ),
    "Product": (
        "r405ProductAbs", "compactDyadic_405_coefficient", "r405ProductMesh",
        "r405ProductSquare", "r405ProductEstimate", "compactDyadic_405_product",
        "compactDyadic_405_floor",
    ),
    "Split": ("r405SplitHigh", "compactDyadic_405_split"),
    "Join": ("compactDyadic_405_join",),
    "HighGrid": ("compactDyadic_405_high_grid",),
    "Threshold": (
        "r405ThresholdOuter", "compactDyadic_405_templates", "r405ThresholdCompare",
        "compactDyadic_405_threshold",
    ),
    "Inputs": ("r405InputsEarly", "r405InputsMagnitude", "compactDyadic_405_inputs"),
    "Perturb": ("r405PerturbRound", "r405PerturbTerms", "compactDyadic_405_perturb"),
    "Quotient": (
        "r405QuotientCompare", "compactDyadic_405_quotient", "compactDyadic_405_early_quotient",
        "compactDyadic_405_late_quotient",
    ),
    "Raw": (
        "compactDyadic_405_raw_sum", "compactDyadic_405_raw_flux", "compactDyadic_405_raw_late",
    ),
    "Recovery": (
        "compactDyadic_405_recovery", "r405RecoveryCancel", "compactDyadic_405_recovered",
    ),
    "Sizes": ("r405SizesMesh", "compactDyadic_405_sizes", "compactDyadic_405_residual_size"),
    "Sieve": ("compactDyadic_405_residue", "compactDyadic_405_common_divisor"),
    "Faces": ("compactDyadic_405_faces",),
    "Stages": ("compactDyadic_405_stages",),
    "Trace": ("compactDyadic_405_trace",),
    "High": ("compactDyadic_405_high",),
    "Low": ("compactDyadic_405_low",),
    "Candidate": ("compactDyadic_405_candidate",),
    "State": ("compactDyadic_405_state",),
}

PREFIX_PRIVATE = {
    "r405HalveFraction", "r405HalveStep", "r405HalveField", "r405HalveDouble",
    "r405HalveStates", "r405HalveRN", "r405HalveRN4", "r405HalveFace", "r405HalveH",
    "r405LocFace", "r405LocExact", "r405LocReduce", "r405ReduceLocalize", "r405ReduceGap",
    "r405Geom_range", "r405Geom_gap", "r405Geom_near", "r405Geom_mesh", "r405Geom_inside",
    "r405Geom_pos", "r405MotionSmall", "r405MotionTrial", "r405MotionExterior", "r405MotionFar",
    "r405MeshRatio", "r405MeshEndpoints", "r405MeshBounds", "r405NormReflect", "r405NormBridge",
    "r405DataSmall", "r405DataLimits", "r405DataGuard", "r405GapEndpoint", "r405CostMotion",
    "r405CostSquare", "r405CancelStationary", "r405AlignedIndex", "r405NarrowSquare",
    "r405CornerNeighbors", "r405CornerFlux", "r405CornerSizes", "r405CornerGrid",
    "r405FactorDepth", "r405FactorBound", "r405FactorGrid", "r405SideSquare", "r405CapBounds",
    "r405SpreadOdd", "r405SpreadMono", "r405SpreadEven", "r405SpreadPad", "r405WidthsBits",
    "r405LostWidth", "r405LostUnit", "r405LostRound", "r405LostError", "r405ProductAbs",
    "r405ProductMesh", "r405ProductSquare", "r405ProductEstimate", "r405SplitHigh",
    "r405ThresholdOuter", "r405ThresholdCompare", "r405InputsEarly", "r405InputsMagnitude",
    "r405PerturbRound", "r405PerturbTerms", "r405QuotientCompare", "r405RecoveryCancel",
    "r405SizesMesh",
}

PREFIX_AXIOM_EXCEPTIONS = {
    "range405Mesh": "depends on axioms: [propext]",
    "r405MeshEndpoints": "depends on axioms: [propext]",
    "range405Bits": "does not depend on any axioms",
    "compactDyadic_405_bits_le": "depends on axioms: [propext, Quot.sound]",
    "compactDyadic_405_width": "depends on axioms: [propext, Quot.sound]",
    "r405FactorDepth": "depends on axioms: [propext]",
    "r405SpreadOdd": "depends on axioms: [propext]",
    "r405SpreadEven": "depends on axioms: [propext]",
    "range405Grid": "depends on axioms: [propext]",
    "r405LostUnit": "depends on axioms: [propext]",
    "compactDyadic_405_recovery": "depends on axioms: [propext, Quot.sound]",
    "r405RecoveryCancel": "depends on axioms: [propext, Quot.sound]",
}

# Each source pin covers the leading LF, the whole file and its axiom queries.
PREFIX_PINS = {
    "Halve": (
        10, 0, 7967, "364fc28d9cd3622d342bb82e63ebfa1f12de7efa8b0088e50634320c722eb926",
        1057, "1663bde3d7483e5bb5f397ce6dced8e3574bffc0dac7ad0468ff072dd20807a0",
    ),
    "Localize": (
        3, 0, 6468, "0535f9f3183be6cb206540b8e8d6d8e474398220b68f925543a870b107760faa",
        315, "4fc82937482438fad276edc561990fc90e9fc97056efb3f886c714828174800f",
    ),
    "Reduce": (
        3, 0, 6958, "61ac423daf7949642b1b9754f1e57003966eedecfddc62c636267d603845d8ff",
        316, "e7df8fb7237bbce5ecb7c08fa6c4710d2dc5b694ce3671c615d334ca6eac0b60",
    ),
    "Geometry": (
        7, 0, 9647, "c4691454640329f549e7c151cb1a9e7cbcb2d6f46416bc392afd8bb330243ca5",
        738, "9f90d627b7a5daaaf1e6f5a7703ac0e3e7ab95dff0807446009b4acba1558732",
    ),
    "Motion": (
        5, 0, 9041, "861654282f3a2ce2fa4e06763270ec2d7882109350d363d0c1ddbd2b6050f301",
        532, "9141f9d1a13c8c8eca5cfc2685d3292dfcfecdfdeee78820c72dcb05e1fb10b8",
    ),
    "Mesh": (
        7, 0, 5814, "47d31940e9f8fc804e5f518d4db6cbbe8798fb87e7795b1ceba35b5a7cd8f8ab",
        644, "19c2352149939914e015138fc45208fba3bb01d2cc79be186cd70df23fec5f7f",
    ),
    "Normalize": (
        3, 0, 9082, "fc647cb5d38a65fbcd8e533782b38beb991f9d29c2a55a38138b9bbfdc6d43d6",
        317, "5a5f6a336eca1f6f52847e303b023e5d50b0dbc17565de97967139f4e0a70f31",
    ),
    "Data": (
        4, 0, 7429, "8d3d8ae3b5eb0bb70988b4ea281cc41769639d11a2de052a1446b1f85b2e478d",
        416, "2d24b2e2aed589636d57c39cf8933134f1ebd541345b7a37d318590cbb27cbe4",
    ),
    "Gap": (
        2, 0, 3015, "46363ba7c8535bf7c23b1c308f16f33dcfc9d335a18f9a6709a7213330477aa8",
        204, "fe6815e597af3bc526c5226de0aa2ec1d70df17982eb766f0af00acfba37ac06",
    ),
    "Cost": (
        5, 0, 4343, "19093c3a77832416bde41917f548be02b42db941af947781f25c051c3b0dd75d",
        521, "04c5fb8ffde09224f4708c6190877c929fbde914ff5ad66636b66ae36706a743",
    ),
    "Cancel": (
        2, 0, 2748, "d1399028a9e588cf89ded4654a56f4b666da9fd40d36bb815f6c3235e97b10fe",
        212, "6f4926e8ca8f4eafae2cf8a15c32a8a1f9049bf85adeb2ab2c46b373667bcbfa",
    ),
    "Aligned": (
        4, 0, 3388, "59f5ec771aff479892886f8ba4b6b4ae7c102c90b187e448f501a31e1500deea",
        408, "a0bc3302548e17b918820b1eaa1552c38b253a0ea42470394069b158c3375c20",
    ),
    "Narrow": (
        3, 0, 3343, "cccc0cba0c966fdf73ce6037e793ff9e92c52f627afe8e23171e5b4ed4e1250e",
        313, "597e3f2907c2f5244a46cde4c77881630daba2672bad938d26dc6191c21ac510",
    ),
    "Corner": (
        5, 0, 6131, "043643333875abb23538f1e9c7aec8b76dcfa44d78b6022e6d18fed5c9d39f3a",
        533, "86e2ac378157edd26f8a32a458f4637402b3e18103c83ff60aeb6fb65aed5857",
    ),
    "Band": (
        4, 0, 2889, "590c986080e9f1a0913cf576be6689f675918602c2dad2f2665f03a6be2cead3",
        317, "d82e4899d25b26b87cfed6831e005a3cab05af702461b0e5f59b6cb1d44d686b",
    ),
    "Factor": (
        4, 0, 4389, "681522ba3ecc771a49aebf0574bdaaca9abd6c5ca5b834ac0b79d1c85ede1ca1",
        392, "a7abd267607f8817ac93cacfdc17e8ca4680d201c9dd9392118be12d09f854ae",
    ),
    "Side": (
        3, 0, 3664, "7e38c478ceb2bbcc9c8ccb71375d2e6a32a5b89d3af878a330c4a172752511da",
        307, "2d4edd2200204ba83943be2651f3c731fdf4f41bafd09e8ed30db33b77a771f3",
    ),
    "Positive": (
        1, 0, 2990, "769f3e157a1c64ca4437b036f91a40f055f36593afbe590ab67ff89b8b9e213e",
        101, "f8f2a3de47973f658e336613734eb1935d6f5e5d2944a3dead49b641743a499c",
    ),
    "Cap": (
        2, 0, 2652, "000f22cfb88ef86fdd5590afc65cc2ddf508a1ec7509ca1d5c7fada3fe67830c",
        202, "b7eb19f313f8f4995dfff2bad06f8444c9ed0de26cbf29085ce78015b02ed212",
    ),
    "Transfer": (
        2, 0, 3146, "e38ba26a55ad8f7dac8ebf48a492ee7da6370af2e6a2b23184f8cb911ab60d0a",
        205, "a203c077e4ae804bfed7984e5921cd9f051f756b24f80caffdeb2bb3300b76f4",
    ),
    "Spread": (
        6, 0, 5547, "a991760e5d0477ab26be00860b976ff29b1056a19be7953c1e99143e656214f9",
        563, "8e3a8b4a00dca703aa5586f1346ba28c4189892c9cce9cd8a0145d0cd46d94c1",
    ),
    "Widths": (
        4, 0, 3619, "b90768be9747403fcf1548dbcb07846c5bcdbec5dad7fb1ba0d69cd39db96a47",
        368, "ea0f0fa3221847eb84ce0e720ed18220fef1459b3cac0866dddddb068d86d250",
    ),
    "Lost": (
        5, 0, 5098, "4c86ad53b86a3090bde8d323a7ee210fe86fbb1ec658c385010476d6981e699f",
        490, "768ac15fda2c1199bfdb04fa1397e9ba765a5ce17e59270c5614286d004cf811",
    ),
    "Product": (
        7, 0, 8322, "0253e5ccec21a9abd51aa3cc886d3df4236ffde7f55339d97392e76804862e83",
        739, "8b7341b3d559b66dee9c9bdf0f3c5be23ebdf2db6c83918b61eaaef29cdf9ceb",
    ),
    "Split": (
        2, 0, 3112, "c987531b42270e273cc0c1e52b1c5063ca8500232ce31245b7316aea690def7f",
        204, "bfdf163ab4907376abe83e7119546e3ed5d68092dba594b2d217f88a0f4eaab8",
    ),
    "Join": (
        1, 0, 5328, "f49786470824bfa19600ee06629ed868579ec7ea2f2faddf10ecdee92e049315",
        97, "7cf7e5f215a5aa190e597d4caa8198682e960ffb35f7310b628f68e0d4166723",
    ),
    "HighGrid": (
        1, 0, 2172, "9997fcbfa55a1ed2784813392dbd677b128c756193a12130442651201477826e",
        102, "1ddd54f4a3eb9832df67be7ae7403d421ad67bc3397a72f1491e5344ce3ca964",
    ),
    "Threshold": (
        4, 0, 4976, "e7a3e7be270c60a83755b203743b055520afe71623736635cf6a54927d106b98",
        428, "3f561280f3d5c117dad3cf225c4241229c9900b7541e78abc9c58f0dd642a010",
    ),
    "Inputs": (
        3, 0, 5409, "822b88dfcf3e62ca114d70628a27659a46695e82a95a98490473e9404159eed2",
        319, "1a7e9ca5f41586d3fe16c0c49e1b14acde0ddaa09aea21abcda051fabb673472",
    ),
    "Perturb": (
        3, 0, 4665, "a2a19ba9cb4240c30ec64b0f2c6a30eaba65f24a6893610e246725f90c28176f",
        318, "a359e32a333a4aa23bbe746e99ee90c0e63fbb53f5eb00792d8abe5cfae9c51d",
    ),
    "Quotient": (
        4, 0, 3026, "002919ba10a22e72d0b1b1de6347d948aa1db74f0b06af771f1009d122ef1435",
        426, "5147f8938a67109864aced7ede685bc180fa39b7a1adfccdcaa3d5c192b1b321",
    ),
    "Raw": (
        3, 0, 2074, "75048a50f13548b6ed2209aeb6e81e82c470d6f290e4b48c111a069186fa1d9e",
        302, "266c587dfb2305800031932784f113fd9d9a60bee28b2ac0205aa49373758438",
    ),
    "Recovery": (
        3, 0, 2817, "af926cbf65a5dae9c0ddbd82838bf315a04a45d425b0d26db2e4d9d79772383b",
        278, "8d7cf8ec8d08fb7b890041534b63eec8ff1f81459983fa184caf75cb72568763",
    ),
    "Sizes": (
        3, 0, 6655, "d5a0871294bb3adb033e72859ce0b2efc2cfd577432d537731f9758b2468280b",
        310, "5f7f644eb9aaef547938972a82c7dfa9742ca36cfb42386aacb18b3e45b38470",
    ),
    "Sieve": (
        2, 0, 1836, "1c83c6fcc4cbb9cc69c640b71ce4645a6ff5d1bb32acba7649037d615a233495",
        207, "4f4b6e9a427cc5846a3526383278339c056c02823f39ecb030b1f267ff463285",
    ),
    "Faces": (
        1, 0, 2998, "34841acc3243fbbe2538ea3d1bc40e7dd87fb15fb3c26f04f0280bf984a11d9b",
        98, "2d781e5de26700cb6bc980f22e17e5af121ac1e9b17cde6c101efbfa35f4a13e",
    ),
    "Stages": (
        1, 0, 3268, "9101f6da09258e6ba2fe27e066654a61ac2f2725161d3776f152b0081324f700",
        99, "82b65acc12cab6591a3a950740a14fb3e7d96b2f548bbd9236b8b7373eb7ad08",
    ),
    "Trace": (
        1, 0, 1985, "f5cd220d2e910012459caddb2be1c39f3400e075618f29ffdf2ec3a71ea4bd21",
        98, "0f01cf5ef78863c53a06463ebaed38558f9adb5ed5a73f7d80142f08eab6f437",
    ),
    "High": (
        1, 0, 2164, "c0985ddf6d4a92160b0abccee145e248693dfab32f9ebab0e6bd1f424b1171a8",
        97, "45a1f1d80eb1c265689ea546303700584f0364c25c400155517ffbfcb92afea3",
    ),
    "Low": (
        1, 0, 1976, "76c53b76cd1212b92383dc35352cd1db5bed4760cae5bffa27980a322d8cf2f1",
        96, "df5040ba74cd72aba4fd993ac60c763c3179b4ada8f07fdc39e14bcb2f8295b7",
    ),
    "Candidate": (
        1, 0, 2282, "10f858faec4a88f5c2c769b1fbc5955b24a6b8dee512725983551740759ff29b",
        102, "f24b32d564c9deefb70188b19a6ceb390b6747824be9284ba6886ef149c284b2",
    ),
    "State": (
        1, 0, 2932, "4ce0115b21d7fa16153365ee696b3ef0917b32a78d426de3a76d6be5d4a18092",
        98, "abceb850eaefb86969d59bbec3d6a214f1cb7428681e3ab96b0b0b8e536dbd2d",
    ),
}

PREFIX_GROUP = (
    137, 0, 187365, "56ada7e12743e69be140bc04bd60bd0fad63c97ef06a45ef574254cbd8640a87",
    13889, "57169b550bdfcb54c14afbc36a68a82eceb7deaedd299132ce97df367f550b57",
)

PREFIX_FINAL = (
    2297, 4877, 10992119, "98d5078e26907934836ae04f3366f1da8713db4d87df0ad5250a6519322db7ab",
    259084, "5b07c950765e96dfd98bcad8c336bae7bf19f340be0f3b5cf75abde73ed14c41",
)


def _prefix_stage(prefix, here, parent, key):
    producer = parent["PRODUCER"]
    names = PREFIX_NAMES[key]
    reports = producer["reports"](
        ((f"NumSpec.Edge.{n}", PREFIX_AXIOM_EXCEPTIONS.get(n, producer["STANDARD"]))
         for n in names),
        {f"NumSpec.Edge.{n}" for n in names if n in PREFIX_PRIVATE},
    )
    stage = parent["checked_file"](here, prefix, f"Range405{key}.lean", reports, ())
    parent["check_prefix"](stage, *PREFIX_PINS[key])
    return stage


def append_prefix(prefix, here, parent):
    """Append Halve through State to the complete 422-bit replay pair."""
    check = parent["check_prefix"]
    assemble = parent["assemble"]
    if parent["FINAL_PINS"] != PREFIX_PARENT:
        raise ValueError("Unexpected 422-bit parent pins.")
    check(prefix, *PREFIX_PARENT)
    if tuple(PREFIX_NAMES) != tuple(PREFIX_PINS):
        raise ValueError("Unexpected 405-bit file order.")
    stages = []
    for key in PREFIX_NAMES:
        stage = _prefix_stage(prefix, here, parent, key)
        stages.append(stage)
        prefix = assemble(prefix, stage)
    check(assemble(*stages), *PREFIX_GROUP)
    check(prefix, *PREFIX_FINAL)
    parent["check_declarations"](*prefix)
    return prefix


NAMES = {
    "Pair": ("r405PairEndpoint", "compactDyadic_405_pair"),
    "Zero": ("compactDyadic_405_zero",),
    "Nonzero": ("compactDyadic_405_nonzero",),
    "Interval": (
        "gap405", "divisor405", "accept405", "scan405", "down405", "interval405",
        "visit405", "row405", "chunk405", "r405IntervalScan", "r405IntervalReverse",
        "r405IntervalResidue", "r405IntervalCeiling", "r405IntervalDown",
        "compactDyadic_405_interval",
    ),
    "Residue": ("r405ResidueCast", "compactDyadic_405_residue_hit"),
    "Divisor": ("r405DivisorGap", "r405DivisorEq", "compactDyadic_405_divisor"),
    "Closed": (
        "r405ClosedRows", "r405ClosedChunk", "r405ClosedJoin",
        "r405ClosedBlock0", "r405ClosedBlock16384", "r405ClosedBlock32768",
        "r405ClosedBlock49152", "r405ClosedBlock65536", "r405ClosedBlock81920",
        "r405ClosedBlock98304", "r405ClosedBlock114688", "r405ClosedBlock131072",
        "r405ClosedBlock147456", "r405ClosedBlock163840", "r405ClosedBlock180224",
        "r405ClosedBlock196608", "r405ClosedBlock212992", "r405ClosedBlock229376",
        "r405ClosedBlock245760", "r405ClosedBlock262144", "r405ClosedBlock278528",
        "r405ClosedBlock294912", "r405ClosedBlock311296", "r405ClosedBlock327680",
        "r405ClosedBlock344064", "r405ClosedBlock360448", "r405ClosedBlock376832",
        "r405ClosedBlock393216", "r405ClosedBlock409600", "r405ClosedBlock425984",
        "r405ClosedBlock442368", "r405ClosedBlock458752", "r405ClosedBlock475136",
        "r405ClosedBlock491520", "r405ClosedBlock507904", "r405ClosedBlock524288",
        "r405ClosedBlock540672", "r405ClosedBlock557056", "r405ClosedBlock573440",
        "r405ClosedBlock589824", "r405ClosedBlock606208", "r405ClosedBlock622592",
        "r405ClosedBlock638976", "r405ClosedBlock655360", "r405ClosedBlock671744",
        "r405ClosedBlock688128", "r405ClosedBlock704512", "r405ClosedBlock720896",
        "r405ClosedBlock737280", "r405ClosedBlock753664",
        "compactDyadic_405_rows",
    ),
    "Exhaust": ("compactDyadic_405_exhaust",),
    "Agreement": ("compactDyadic_405_agree",),
    "Separation": ("r405Sep_floor", "compactDyadic_405_separation"),
    "Result": ("compactDyadic_405_through_guard", "compactDyadic_405_distinct"),
}

NEW_NAMES = {
    "TailZero": ("compactDyadic_tail_zero",),
    "GuardSets": (
        "r405CellMax", "r405CellMove", "compactDyadic_agrees_grid133",
        "compactDyadic_406_guard_sets", "compactDyadic_406_guard_minima",
    ),
    "TailAgreement": ("r405TailStrict", "compactDyadic_tail_agree"),
    "TailSets": (
        "compactDyadic_tail_precisions", "compactDyadic_tail_cutoffs", "compactDyadic_tail_minima",
    ),
    "TailExamples": (),
}
NEW_AXIOMS = {
    "compactDyadic_tail_zero": "depends on axioms: [propext, Classical.choice, Quot.sound]",
    "r405CellMax": "depends on axioms: [propext, Classical.choice, Quot.sound]",
    "r405CellMove": "depends on axioms: [propext, Classical.choice, Quot.sound]",
    "compactDyadic_agrees_grid133": "depends on axioms: [propext, Classical.choice, Quot.sound]",
    "compactDyadic_406_guard_sets": "depends on axioms: [propext, Classical.choice, Quot.sound]",
    "compactDyadic_406_guard_minima": "depends on axioms: [propext, Classical.choice, Quot.sound]",
    "r405TailStrict": "depends on axioms: [propext, Classical.choice, Quot.sound]",
    "compactDyadic_tail_agree": "depends on axioms: [propext, Classical.choice, Quot.sound]",
    "compactDyadic_tail_precisions": "depends on axioms: [propext, Classical.choice, Quot.sound]",
    "compactDyadic_tail_cutoffs": "depends on axioms: [propext, Classical.choice, Quot.sound]",
    "compactDyadic_tail_minima": "depends on axioms: [propext, Classical.choice, Quot.sound]",
}

PRIVATE = {
    "r405CellMax", "r405CellMove", "r405TailStrict",
    "r405PairEndpoint", "r405IntervalScan", "r405IntervalReverse", "r405IntervalResidue",
    "r405IntervalCeiling", "r405IntervalDown", "r405ResidueCast", "r405DivisorGap",
    "r405DivisorEq", *NAMES["Closed"][:-1], "r405Sep_floor",
}
NONE = {"gap405", "scan405", "down405", "interval405", "visit405"}
PROP = {"divisor405", "accept405", "row405", "chunk405", "r405IntervalScan",
        "r405ResidueCast", *NAMES["Closed"]}
QUOT = {
    "r405IntervalReverse", "r405IntervalResidue", "r405IntervalCeiling", "r405IntervalDown",
    "compactDyadic_405_interval", "r405DivisorGap", "r405DivisorEq",
}

PINS = {
    "Pair": (
        2, 0, 4700, "46140c6a019a63699096209b1266cc61f27cb81d9cc0c634204153664de2ea5e",
        206, "8f88efbc04cdf1d7a35caac1073f93e93c5ab594d7333172dfc1a36ae8014497",
    ),
    "Zero": (
        1, 0, 1980, "734388c39b3ed3f0d32099059ccb7129f5a33573317d6915bcf66a93fdf26288",
        97, "50bd022ec183d9199a6a55e9df4be407075259bebd4dbd067cf970ab576feaf3",
    ),
    "Nonzero": (
        1, 0, 2706, "6238e988a93f3ced3e6084232fde42e171c126a37a33c4ed82dbb06ff19063de",
        100, "dfab0704358d262d44c3c92ff4b303287d6715cb6dfb3442ae0949ea56a8ed4d",
    ),
    "Interval": (
        15, 0, 7942, "d094691c74acc8a4596a4791d3a47a01e5f1ce2910be8304720465361474555c",
        1017, "cd006553b676af4114dcd622adda9e38b63437c66007e18a779b2ad89a2a436d",
    ),
    "Residue": (
        2, 0, 2660, "ce075741638b74b66a8b858797faa771930b60c8c9281749a65b687e6f24fa97",
        182, "2d983f21502fa3003f27146d8095014573cc9b67c6f22e8728a5e9b1438074a5",
    ),
    "Divisor": (
        3, 0, 2058, "72dfef20b4b6bfb0a602a70d389994fae89a084e0e361447a16106fbfb43b52a",
        277, "b672f1b570e7f960a2b6ec5e7372f01dfeb084f725acf78e4485732347447cb0",
    ),
    "Closed": (
        51, 0, 44229, "af427c1149a7e7ea2eebb65d010d1455b1bd335de670b06eb4ff19920f9a4216",
        4236, "5e6c9143d0d8ec18fac9d3ed239d8e23786450106fe4081c492e841f3c62d6a7",
    ),
    "Exhaust": (
        1, 0, 1114, "187929fd3b5fdb701db60041b94408be98509bb5c27639a67e95731c86e2815d",
        100, "5a44bba26a20517011738969ac1b6497f502c56dc4a2af527b2d65cbcfebbcfd",
    ),
    "Agreement": (
        1, 0, 2608, "82e56820cb066b377384b960a7f600e143a3d8e8e7db8fc24481d67b4e5ee4bf",
        98, "834855c76b1a881d87e687554bd2bb134c1b36c4056f0fb050ce0def9a2dad46",
    ),
    "Separation": (
        2, 0, 2358, "64f90fee3f122884a504945c0a942875dd6ad3a8343cbb08224fc7b8ae20cfd8",
        209, "1ab9e1dd2afa854a6effcf7a7c670573546de5efa51105a2ac222ac213a016f1",
    ),
    "Result": (
        2, 0, 853, "21f99762be03ca416f87fd66c83d2b89cb66a8b5cd1d7f3895dd3ec75586c6d6",
        207, "a918e3fafaefbebc418762309a49ec814307f2fadfce6ac82303510fce35183f",
    ),
    "Examples": (
        0, 0, 1317, "4dda1adc007d0597b1661c478715d862995ca82044141f718274dbb67bededec",
        0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    ),
    "IntervalDefs": (
        9, 0, 2626, "5e883c20b8274a299fe1d66342b7c2a5fc6557142471ad410984dc4c72a4bce4",
        482, "ec89eba2f18d5045bc19f18e1f0cf4fd03ea1e0154ee1f18a2b2396575883f5b",
    ),
    "IntervalProofs": (
        6, 0, 5316, "af7fb72ba63020590e6ddb5b20eed4dd5eb3c84c826ee77d3adf4a9f0459ec10",
        535, "5fa581e993cf7940417f1e78f6b53b796b277ab267e4b85058f018249767145a",
    ),
    "TailZero": (
        1, 0, 2059, "58711ce3093158248e0f3044f92729972050d0bfb805837d9b4f8dc958ac035a",
        98, "0b9c8cb7cb0ef911e6b717dd7f903fb1eaf651860d7c47307731feec2b9d4316",
    ),
    "GuardSets": (
        5, 0, 6918, "8d5e9fa53320df3d7115103cab6c1dfe7350bb869aaa4d3a77f19f174556857e",
        520, "28d6dfa8b886213ebe0feb4da00b7d433a784bbe7305c2407b255946da1b90c9",
    ),
    "TailAgreement": (
        2, 0, 4046, "e3baaa27851d5e06a3205b73c736e6a04b2149f82b68070d4c5704fc14da0788",
        206, "ea7aa9986ddf1864344cd38e5f1bde864459e5fe37cba87afa1002b4c0abd8c8",
    ),
    "TailSets": (
        3, 0, 2827, "9205474bb8bbd79522531747bde49860b42edbdeed811464d3455740562993c4",
        305, "1ef913ca7ab199fdde5af4d4b25e9e21fa52d97620d41ca327bd0ab8edbc0a5f",
    ),
    "TailExamples": (
        0, 0, 2052, "fb6e5e013d87c829881ef036b01485f194d360820904246e91d802ac43edb758",
        0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    ),
}
SUFFIX = (
    208, 0, 148735, "552f074e299a239c9c06d3b582ecf3bb29874d9324ee5664347f18d657d3fbbc",
    15030, "af60759702eee487a966bce718ad60900d467e0bcef20c5c9630e42c8c819f4a",
)

# Source and output offsets from the start of the module, followed by the group pins.
GROUPS = (
    (0, 0, (  # Inherited through Pair
        2299, 4877, 10996819, "4ebb7b46e85e04b7c10dfe345b2e679527640244b71b376d1d2195df7e747cff",
        259290, "d842e687f2493b9adf5c11a0d18bb3bddabe197fe74e78b70820e5347dbb8631",
    )),
    (10996819, PREFIX_FINAL[4] + PINS["Pair"][4], (  # Search through TailBridge
        126, 0, 72151, "6fd3b394b151579f7a4929d2ff44f22e08b64906d692cbebddfa2035282a1442",
        8203, "a714529012e53c7a508a4bf27851c83daeb11038b0cdcf13355bcdb4283458ce",
    )),
    (11042389, 263479, (  # Tail through TailZero
        57, 0, 28640, "1d750da2fcfeb425a8612d68e9490344e8f55b78c5a43cbcf7a40a90ac60522e",
        4112, "8541ae6b5cde5be3546565e7163486d93ba3d56381cd1fd908cfe9d4970a6ed4",
    )),
    (11071029, 267591, (  # Zero through Least
        81, 0, 71627, "dcca20decc7926e39fab2368536648d2723d7405cbd6c44dfdb3a43e5b0f868a",
        6720, "25106b06657f17819fc88a48b560d28f39a4bf60b9db69117a506dd43a8195e0",
    )),
    (11142656, 274311, (  # GuardSets through TailExamples
        10, 0, 15843, "9f23079b1ad559defa26a7a65dae0cf4acdf6550536220e4c57100a17d717bd3",
        1031, "58284bcd11ace69251d74fab98c82d5aadf41125a4854d44810da1718b9a2d8a",
    )),
    (10804754, PREFIX_PARENT[4], (  # Halve through TailExamples
        357, 0, 353745, "e36eed06956f92afc1701e466da1b3fea01501c8d1bbe905ebb6f6477f6b763c",
        30147, "be9613e8e7383f2f2c6eaea0f3c630b13b26b8d63af1171db5d85bcfc506791c",
    )),
)
FINAL_PINS = (
    2517, 4877, 11158499, "84deec3b8da06fdbe462782e3be5226d0ffad4a752366b9a901063eceae81a58",
    275342, "1da797eb2c20e6f75bf2ca65a45ab2438965df67b5f96a935f378ef022feb5b9",
)


def axioms(name, producer):
    if name in NONE:
        return "does not depend on any axioms"
    if name in PROP:
        return "depends on axioms: [propext]"
    if name in QUOT:
        return "depends on axioms: [propext, Quot.sound]"
    return producer["STANDARD"]


def edge_stage(key, prefix, here, parent):
    producer = parent["PRODUCER"]
    if key in NEW_NAMES:
        items = ((n, NEW_AXIOMS[n]) for n in NEW_NAMES[key])
    else:
        items = ((n, axioms(n, producer)) for n in NAMES[key])
    reports = producer["reports"](
        ((f"NumSpec.Edge.{n}", result) for n, result in items),
        {f"NumSpec.Edge.{n}" for n in PRIVATE},
    )
    if key == "Interval":
        # Each original namespace block is a complete checked file.
        defs = parent["checked_file"](here, prefix, "Range405IntervalDefs.lean", reports[:9], ())
        parent["check_prefix"](defs, *PINS["IntervalDefs"])
        proofs = parent["checked_file"](
            here, parent["assemble"](prefix, defs), "Range405IntervalProofs.lean", reports[9:], (),
        )
        parent["check_prefix"](proofs, *PINS["IntervalProofs"])
        part = parent["assemble"](defs, proofs)
    else:
        filename = "RangeTailZero.lean" if key == "TailZero" else f"Range405{key}.lean"
        part = parent["checked_file"](here, prefix, filename, reports, ())
    parent["check_prefix"](part, *PINS[key])
    return part


def append_suffix(prefix, here, parent):
    """The caller checks the incoming prefix and pins the complete replay separately."""
    direct = here / "direct.py"
    if sha256(direct.read_bytes()).hexdigest() != (
        "3796b31bfe3288f523eeb410c3b83cf30180a7e98e249203d11be40ba12fe5f1"
    ):
        raise ValueError("Unexpected Direct driver.")
    append_direct = run_path(str(direct))["append_direct"]
    result = prefix
    for key in NAMES:
        result = parent["assemble"](result, edge_stage(key, result, here, parent))
        if key == "Pair":
            result = append_direct(result, here, parent)
            tail_zero = edge_stage("TailZero", result, here, parent)
            result = parent["assemble"](result, tail_zero)

    # Examples supply their own namespace after the Result queries at top level.
    examples = parent["checked_file"](here, result, "Examples.lean", (), ())
    parent["check_prefix"](examples, *PINS["Examples"])
    result = parent["assemble"](result, examples)
    suffix = tuple(full[len(base):] for base, full in zip(prefix, result, strict=True))
    parent["check_prefix"](suffix, *SUFFIX)
    parent["check_declarations"](*result)
    return result


def append_least(prefix, here, parent):
    """Append the least precision and separation results after the examples."""
    check = parent["check_prefix"]
    check(prefix, 2505, 4877, 11140854,
          "9d9d964be79adf109a02d607b316074102f7d809b7ff7da04da14af51b989922",
          274114, "80f382bcce81c616b4978550abbc7118a0bafef1564c1298f4a1b01b34135ca1")
    producer = parent["PRODUCER"]
    reports = producer["reports"](
        (f"NumSpec.Edge.compactDyadic_405_{name}", producer["STANDARD"])
        for name in ("least", "minima")
    )
    stage = parent["checked_file"](here, prefix, "Range405Least.lean", reports, ())
    check(stage, 2, 0, 1802,
          "a628c7de618388786c5510a5dcb497bb6c294154d60ee8248ee0386f714054ac",
          197, "b492894901cc5c73ebfc7e6791639252128fe4557e930c8f15f3aa3c7c672885")
    result = parent["assemble"](prefix, stage)
    check(result, 2507, 4877, 11142656,
          "12a2349dbb677d23acda044aed7f56eb64c311f4818e8a56498ed539d60a153d",
          274311, "865bf06780e8fdcf9f9e1a67647332d8dbad6b63d1035515fb8734bbf4311833")
    parent["check_declarations"](*result)
    return result


def replay() -> tuple[bytes, bytes]:
    prefix = append_prefix(PARENT["replay"](), HERE, PARENT)
    result = append_suffix(prefix, HERE, PARENT)
    result = append_least(result, HERE, PARENT)
    for key in ("GuardSets", "TailAgreement", "TailSets", "TailExamples"):
        result = PARENT["assemble"](result, edge_stage(key, result, HERE, PARENT))
    source, output = result
    for start, offset, pins in GROUPS:
        group = source[start:start + pins[2]], output[offset:offset + pins[4]]
        PARENT["check_prefix"](group, *pins)
    PARENT["check_prefix"](result, *FINAL_PINS)
    PARENT["check_declarations"](*result)
    return result


if __name__ == "__main__":
    PARENT["verify"](*replay(), timeout=10800, synchronous=True)
