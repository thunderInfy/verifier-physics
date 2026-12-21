"""Direct stages for the range replay. Pass the range-422 driver as parent."""

import re

DIRECT_BATCHES = tuple(f"closedFrom{i}" for i in (
    1, 2, 3, 4, 5, 6, 8, 12, 16, 24, 32, 48, 64, 80, 96, 112, 128, 144, 160,
    176, 192, 224, 256, 288, 320, 352, 384,
))
DIRECT_NAMES = {
    "Search": (
        "B", "bitLength", "mesh", "grid", "spread", "rn", "err", "gcd", "Row", "refine",
        "scaled", "Walk", "through", "atT", "atI", "atM", "atSign", "signs", "atH", "side",
        "atV", "search", "test", "check", "sliceV", "boolWalk", "through_member",
        "earlier_budgets", "probes", "probes_member", "signs_member", "atV_to_h",
        "atH_to_sign", "atSign_to_m", "atM_to_i", "atI_to_t", "atT_scaled", "jStart",
        "offset", "candidate", "Retained", "atV_member", "check_member", "sliceV_member",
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
    "DirectClosed": ("closedOdd", "closedOdd_member", "closedFour", *DIRECT_BATCHES, "check_closed"),
}
DIRECT_PRIVATE = {"round_eq", "closedOdd", "closedOdd_member", "closedFour", *DIRECT_BATCHES}
DIRECT_NONE = {
    "bitLength", "rn", "gcd", "Row", "Walk", "through", "atT", "atI", "atM", "signs", "probes",
}
DIRECT_PROP = {
    "B", "mesh", "grid", "spread", "err", "refine", "scaled", "atSign", "atH", "side", "atV",
    "search", "test", "check", "sliceV", "boolWalk", "signs_member", "atH_to_sign", "jStart",
    "offset", "candidate", "Retained", "closedOdd", "closedFour", *DIRECT_BATCHES,
}
DIRECT_QUOT = {
    "through_member", "earlier_budgets", "atV_to_h", "atM_to_i", "atI_to_t", "atT_scaled",
    "screen_factors", "budget_limits", "search_index", "refined_gcd_le", "search_expansions",
    "quotient_of_zero", "enumeration_cost", "common_le_refined", "closedOdd_member", "check_closed",
}

DIRECT_PINS = {
    "Search": (
        44, 0, 18813, "0b482725af46e2bdee5ff0afad61399447ec8436acfa23164943e103effededb",
        2246, "2f6b9b421df4019a7add397eab9624eaa102e636ff6a29f381691d4696701f93",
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
    "DirectClosed": (
        31, 0, 6649, "11271c7f6cc2e7299e632772a4b4957e243f6053af74def0c84cc301f96ae421",
        2149, "d88bafd841501f8dc811ff9482d2c34c40563460d15730b4f7e7bce4be5ed159",
    ),
}


def direct_axioms(name, producer):
    if name in DIRECT_NONE:
        return "does not depend on any axioms"
    if name in DIRECT_PROP:
        return "depends on axioms: [propext]"
    if name in DIRECT_QUOT:
        return "depends on axioms: [propext, Quot.sound]"
    return producer["STANDARD"]


def check_direct_layout(key, module):
    # Check scope transitions independently of the parent's namespace tracking.
    names = DIRECT_NAMES[key]
    events = []
    for line in module.decode().splitlines():
        if m := re.match(r"(private )?(?:def|theorem|structure) (\S+)", line):
            events.append((m[2], bool(m[1])))
        elif re.match(r"\s*(?:#|(?:namespace|end|section|open|set_option)\b)", line):
            events.append(line)
    body = [(n, n in DIRECT_PRIVATE) for n in names]
    if key == "Bridge":
        body = ["open NumSpec.Edge", body[0], "end Direct", "namespace Direct",
                "open NumSpec.Edge", *body[1:]]
    if key in ("Search", "DirectClosed"):
        i = names.index("sliceV") if key == "Search" else 0
        body[i:i] = ["set_option maxHeartbeats 30000000", "set_option maxRecDepth 8192"]
    queries = [f"#print axioms {n}" for n in names]
    if events != ["namespace Direct", *body, "end Direct", "namespace Direct", *queries, "end Direct"]:
        raise ValueError(f"Unexpected Direct declarations, scopes or queries in {key}.")


def direct_stage(here, parent, key):
    source = (here / f"Range405{key}.lean").read_bytes().decode()
    producer = parent["PRODUCER"]
    reports = producer["reports"](
        ((f"Direct.{n}", direct_axioms(n, producer)) for n in DIRECT_NAMES[key]),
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
        suffix, 96, 0, 50146, "bcb3ca038e17f1c77decd9655080f78fad43f88b564cdc7c0b6b5527ede66f64",
        6020, "3c0e62b8c91eab47950f1f09515072da70e8c304e4190f7aec126798e8b1d848",
    )
    result = parent["assemble"](prefix, suffix)
    parent["check_declarations"](*result)
    return result
