"""Direct stages for the range replay. Pass the range-422 driver as parent."""

import re
from types import MappingProxyType

DIRECT_BATCHES = tuple(f"tailClosedFrom{i}" for i in (
    1, 2, 3, 4, 5, 6, 8, 12, 16, 24, 32, 48, 64, 80, 96, 112, 128, 144, 160,
    176, 192, 224, 256, 288, 320, 352, 384,
))
DIRECT_NAMES = MappingProxyType({
    "Search": (
        "B", "bitLength", "mesh", "grid", "spread", "rn", "err", "gcd", "Row", "refine",
        "scaled", "Walk", "through", "atT", "atI", "atM", "atSign", "signs", "atH", "side",
        "atV", "search", "test", "check", "sliceV", "boolWalk", "through_member",
        "earlier_budgets", "probes", "probes_member", "signs_member", "visitWalk", "atV_to_h",
        "atH_to_sign", "atSign_to_m", "atM_to_i", "atI_to_t", "atT_visit", "test_scaled",
        "atT_scaled", "jStart", "offset", "candidate", "Retained", "atV_visit", "atV_member",
        "visit_member", "check_member", "sliceV_member",
    ),
    "Budget": (
        "screen_factors", "row_screens", "budget_limits", "height_limits", "probe_limit",
        "charge_limits", "retained_of_bounds", "scaled_of_bounds",
    ),
    "Enumeration": (
        "search_index", "refined_gcd_le", "search_expansions", "quotient_of_zero",
        "enumeration_cost", "gap_and_radius", "corrected_of_zero",
    ),
    "Refinement": ("common_le_refined", "corrected_of_common"),
    "Bridge": ("corrected_of_original", "round_eq", "err_eq", "corrected_of_low"),
    "Tail": (
        "tailErr", "tailScaled", "tailAt", "tailAccept", "tailCheck", "tailAccept_member",
        "tail_scaled_of_bounds",
    ),
    "TailClosed": (
        "tailClosedOdd", "tailClosedOdd_member", "tailClosedFour", *DIRECT_BATCHES, "tailCheck_closed",
    ),
    "Projection": (
        "visit_if", "visit_join", "visit_rec", "visit_through", "visit_signs", "visit_atT",
        "visit_atI", "visit_atM", "visit_atSign", "visit_atH", "visit_atV", "search_visit_mono",
        "tailAccept_test", "check_closed",
    ),
    "TailEnumeration": ("tail_corrected_of_zero",),
    "TailRefinement": ("tail_corrected_of_common",),
    "TailBridge": ("tail_corrected_of_original", "tail_corrected_of_low"),
})
DIRECT_FILES = MappingProxyType({
    "TailEnumeration": "RangeTailEnumeration.lean",
    "TailRefinement": "RangeTailRefinement.lean",
    "TailBridge": "RangeTailBridge.lean",
})
DIRECT_PRIVATE = frozenset({
    "round_eq", "tailClosedOdd", "tailClosedOdd_member", "tailClosedFour", *DIRECT_BATCHES,
    "visit_if", "visit_join", "visit_rec", "visit_through", "visit_signs", "visit_atT",
    "visit_atI", "visit_atM", "visit_atSign", "visit_atH", "visit_atV",
})
DIRECT_AXIOMS = MappingProxyType({
    **dict.fromkeys((
        "bitLength", "rn", "gcd", "Row", "Walk", "through", "atT", "atI", "atM", "signs",
        "probes", "visitWalk", "visit_if", "visit_rec", "visit_atT",
    ), "does not depend on any axioms"),
    **dict.fromkeys((
        "B", "mesh", "grid", "spread", "err", "refine", "scaled", "atSign", "atH", "side", "atV",
        "search", "test", "check", "sliceV", "boolWalk", "signs_member", "atH_to_sign",
        "test_scaled", "jStart", "offset", "candidate", "Retained", "tailErr", "tailScaled",
        "tailAt", "tailAccept", "tailCheck", "tailClosedOdd", "tailClosedFour", "tailClosedFrom1",
        "tailClosedFrom2", "tailClosedFrom3", "tailClosedFrom4", "tailClosedFrom5",
        "tailClosedFrom6", "tailClosedFrom8", "tailClosedFrom12", "tailClosedFrom16",
        "tailClosedFrom24", "tailClosedFrom32", "tailClosedFrom48", "tailClosedFrom64",
        "tailClosedFrom80", "tailClosedFrom96", "tailClosedFrom112", "tailClosedFrom128",
        "tailClosedFrom144", "tailClosedFrom160", "tailClosedFrom176", "tailClosedFrom192",
        "tailClosedFrom224", "tailClosedFrom256", "tailClosedFrom288", "tailClosedFrom320",
        "tailClosedFrom352", "tailClosedFrom384", "visit_join", "visit_through", "visit_signs",
        "visit_atI", "visit_atM", "visit_atSign", "visit_atH", "visit_atV", "search_visit_mono",
    ), "depends on axioms: [propext]"),
    **dict.fromkeys((
        "through_member", "earlier_budgets", "atV_to_h", "atM_to_i", "atI_to_t", "atT_visit",
        "atT_scaled", "screen_factors", "budget_limits", "search_index", "refined_gcd_le",
        "search_expansions", "quotient_of_zero", "enumeration_cost", "common_le_refined",
        "tailClosedOdd_member", "tailCheck_closed",
    ), "depends on axioms: [propext, Quot.sound]"),
    **dict.fromkeys((
        "probes_member", "atSign_to_m", "atV_visit", "atV_member", "visit_member", "check_member",
        "sliceV_member", "row_screens", "height_limits", "probe_limit", "charge_limits",
        "retained_of_bounds", "scaled_of_bounds", "gap_and_radius", "corrected_of_zero",
        "corrected_of_common", "corrected_of_original", "round_eq", "err_eq", "corrected_of_low",
        "tailAccept_member", "tail_scaled_of_bounds", "tailAccept_test", "check_closed",
        "tail_corrected_of_zero", "tail_corrected_of_common", "tail_corrected_of_original",
        "tail_corrected_of_low",
    ), "depends on axioms: [propext, Classical.choice, Quot.sound]"),
})

DIRECT_PINS = MappingProxyType({
    "Search": (
        49, 0, 20886, "0f2402281a80f384238d5b6f9a0ee88349f6c4cbfd1bd3d6a824e1ee652241dc",
        2564, "2f7d250c969ff481cefd57ee6e4f986d33716e322ffb80009df251965ef724f6",
    ),
    "Budget": (
        8, 0, 9360, "f0414db7ebde95645f19ffedf45e3a34ac0dfbc7568104ffb3ae4c60ac0e38c1",
        625, "cd285f227bdaf45745bf790eb4c4f3fcb09922a9209492f5d45e3128d19c53fa",
    ),
    "Enumeration": (
        7, 0, 7004, "ad9f288788ae55959d7a65ebd5aa380464f8b8be14bdc33a639be08ad9ff9e90",
        499, "703c88fa6d97a44b616cf302c16c64d1496582b5a42819c1bfd03eef63c4f5d0",
    ),
    "Refinement": (
        2, 0, 3433, "934f526316f05bc6a3b81bc382e2209711590953c04653ea1c0148e0e05b0af8",
        156, "bbe51ed5b13b224de676e4f644fe0c3509f1dffe738863fe513c9d5c2a41b66b",
    ),
    "Bridge": (
        4, 0, 4887, "cb6d7160a73f97584985b8654b4a2369d897afa472089c19bbd1ec9192cfcd22",
        345, "931e515697e1d77b1d1bdeddba6783f798bccdb26b79d6fcc2b45aa0327f4af2",
    ),
    "Tail": (
        7, 0, 3174, "947b37cbf65f9432ef778c643dc4061c9277bb19eaae59137ecfba7da0db0d50",
        413, "6d39e336c3a3d377b28646c4b1761baa056d223e58df9d04ead08008a99fa7d2",
    ),
    "TailClosed": (
        31, 0, 7267, "41bae94939173c37a7e571e07770c26d90290365603e4ba1b07215550afc5685",
        2273, "75fd415023ce406a9daa90af2b1134267dd24386f4ccdd264f2aa828598c4d4c",
    ),
    "Projection": (
        14, 0, 5956, "52c78f1559b27ceb0e25890b29a15e305de92058830aa85988285a5fad079d78",
        959, "353a1e0f38d3e79caecb74e0cc018d8f8568ba35d01b389113e27d5b5fb84d0e",
    ),
    "TailEnumeration": (
        1, 0, 2968, "d498c58ca28980d97659fa47df1625225e96a3ecb8d34444ccea1cd5cb036251",
        91, "13e935f9bfe0e19f1508c8c518785349c79ed80aea3aab116dc7f7ab9b6c49f3",
    ),
    "TailRefinement": (
        1, 0, 2485, "4ca1c067c06473a3c12dd0d2c4515df0d9bf11f9a2135a085c760d1bdbfe4c86",
        93, "fe4d695c2a286291e4d00eb0776fb5edf9ff720d0e344a9a77006943c958f50c",
    ),
    "TailBridge": (
        2, 0, 4731, "415e801a818d43698d94432a90703a393bc1493a72d94d81b92562db74487d3f",
        185, "7fea4a56adc04b49403309aee464511335d6fa6d189699ee10dd19e53bac1f9c",
    ),
})


def check_direct_layout(key, module):
    # Check scope transitions independently of the parent's namespace tracking.
    names = DIRECT_NAMES[key]
    events = []
    for line in module.decode().splitlines():
        if m := re.match(r"(private )?(?:def|theorem|structure) (\S+)", line):
            events.append((m[2], bool(m[1])))
        elif re.match(r"\s*(?:#|(?:namespace|end|section|open|variable|set_option|import)\b)", line):
            events.append(line)
    body = [(n, n in DIRECT_PRIVATE) for n in names]
    if key == "Bridge":
        body = ["open NumSpec.Edge", body[0], "end Direct", "namespace Direct",
                "open NumSpec.Edge", *body[1:]]
    if key in ("Tail", "TailBridge"):
        body.insert(0, "open NumSpec.Edge")
    if key == "Projection":
        body.insert(names.index("visit_atT"), "variable {f g : Row → Bool}")
    if key == "Search":
        body.insert(names.index("through"), "variable {α : Type} (w : Walk α)")
    if key in ("Search", "TailClosed"):
        i = body.index(("sliceV", False)) if key == "Search" else 0
        body[i:i] = ["set_option maxHeartbeats 30000000", "set_option maxRecDepth 8192"]
    queries = [f"#print axioms {n}" for n in names]
    if events != ["namespace Direct", *body, "end Direct", "namespace Direct", *queries, "end Direct"]:
        raise ValueError(f"Unexpected Direct declarations, scopes or queries in {key}.")


def direct_stage(here, parent, key):
    source = (here / DIRECT_FILES.get(key, f"Range405{key}.lean")).read_bytes().decode()
    producer = parent["PRODUCER"]
    reports = producer["reports"](
        ((f"Direct.{n}", DIRECT_AXIOMS[n]) for n in DIRECT_NAMES[key]),
        {f"Direct.{n}" for n in DIRECT_PRIVATE},
    )
    local = tuple((name.removeprefix("Direct."), line) for name, line in reports)
    stage = parent["FAMILY"]["stage"]
    pair = parent["assemble"](stage(source + "\nnamespace Direct", local, ()),
                              stage("end Direct\n", (), ()))
    check_direct_layout(key, pair[0])
    parent["check_prefix"](pair, *DIRECT_PINS[key])
    return pair


def append_direct(prefix, here, parent):
    parts = [direct_stage(here, parent, key) for key in DIRECT_NAMES]
    suffix = parent["assemble"](*parts)
    parent["check_prefix"](
        suffix, 126, 0, 72151, "6fd3b394b151579f7a4929d2ff44f22e08b64906d692cbebddfa2035282a1442",
        8203, "a714529012e53c7a508a4bf27851c83daeb11038b0cdcf13355bcdb4283458ce",
    )
    result = parent["assemble"](prefix, suffix)
    parent["check_declarations"](*result)
    return result
