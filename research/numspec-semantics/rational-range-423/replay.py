"""Replay the compact dyadic verdict agreement at 423 bits and both precision minima."""

from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-range-424/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_prefix = PARENT["check_prefix"]
check_declarations = PARENT["check_declarations"]
checked_file = PARENT["checked_file"]
verify = PARENT["verify"]

PARENT_PINS = (
    2035, 4877, 10663071,
    "8e7a424007b595fa968257a9f00e909935d4ef79cc7d8613abd7d8c28ffaa79d",
    232488, "88788cf9273293b8a0b32af94f9aab84010e6871dca52c19bf2a20633951596e",
)

NAMES = {
    "Aligned": (
        "compactDyadic_422_aligned", "compactDyadic_423_aligned",
    ),
    "Geometry": (
        "r423Geom_guard", "r423Geom_range", "r423Geom_near", "r423Geom_speed",
        "r423Geom_mesh", "r423Geom_inside", "r423Geom_pos", "r423Geom_common",
        "compactDyadic_423_geometry", "compactDyadic_422_geometry",
    ),
    "Motion": (
        "r423MotionSmall", "r423MotionTrial", "r423MotionExterior", "r423MotionFar",
        "r423MotionCommon", "compactDyadic_423_motion", "compactDyadic_422_motion",
    ),
    "Normalize": (
        "r423NormBridge", "r423NormCommon", "compactDyadic_423_normalize",
        "compactDyadic_422_normalize",
    ),
    "Finite": (
        "range423Mesh", "range423State", "r423FiniteAll", "r423FiniteEndpoints", "r423FiniteAtI",
        "r423FiniteAtM", "r423FiniteAtV", "r423FiniteAtH", "r423FiniteAtJ", "range423Clear",
        "compactDyadic_423_clear",
    ),
    "Mesh": (
        "range422Mesh", "r423MeshBound", "r423MeshBand", "r422MeshBand", "r423MeshScale",
        "compactDyadic_423_scale", "compactDyadic_422_scale", "r423MeshGrid",
        "compactDyadic_423_mesh", "compactDyadic_422_mesh", "r423MeshLimits",
        "compactDyadic_423_limits", "compactDyadic_422_limits",
    ),
    "Data": (
        "r423DataSmall", "r423DataGuard", "r423DataCoords", "compactDyadic_423_data",
        "compactDyadic_422_data",
    ),
    "Cost": (
        "r423CostMotion", "compactDyadic_422_cost", "compactDyadic_423_cost",
    ),
    "Cancel": (
        "r423CancelBounds", "r423CancelZero", "r423CancelFive", "r423CancelMesh",
        "r423CancelCore", "compactDyadic_423_cancel", "compactDyadic_422_cancel",
    ),
    "Relative": (
        "r423RelTiny", "r423RelBound", "compactDyadic_423_relative",
        "compactDyadic_422_relative",
    ),
    "Faces": (
        "r423Faces_exact", "r423Faces_far", "r423Faces_round", "r423Faces_small",
        "r423Faces_range", "r423Faces_difference", "r423FacesBound",
        "compactDyadic_423_faces", "compactDyadic_422_faces",
    ),
    "Gap": (
        "r423GapGrid", "r423GapEndpoint", "r423GapCompare", "r423GapBound",
        "compactDyadic_423_gap", "compactDyadic_422_gap",
    ),
    "Positive": (
        "r423PositiveMesh", "r423PositiveCore", "compactDyadic_422_positive",
        "compactDyadic_423_positive",
    ),
    "Caps": (
        "r423CapsGap", "r423CapsSquare", "compactDyadic_423_caps",
    ),
    "Coverage": (
        "r423CoverageAll", "r423CoverageDiv", "compactDyadic_423_coverage",
    ),
    "Reject": (
        "compactDyadic_423_reject",
    ),
    "Agreement": (
        "compactDyadic_423_agree_iff", "compactDyadic_423_through_range",
        "compactDyadic_423_range_iff", "compactDyadic_423_range_least",
    ),
}

HELPERS = (
    "edge423Tie", "edge423Miss", "edge423Moving", "edge423Test", "edge423States",
)

NO_AXIOMS = {
    "range423Mesh", "range422Mesh", "r423FiniteAll",
}
PROP_QUOT = {
    "r423CoverageAll", "edge423States",
}


def axioms(name):
    if name in NO_AXIOMS:
        return "does not depend on any axioms"
    if name in PROP_QUOT:
        return "depends on axioms: [propext, Quot.sound]"
    return PRODUCER["STANDARD"]


EXAMPLES = """namespace NumSpec.Edge


example : compactDyadicAgrees 423 first428E :=
  compactDyadic_423_agree_iff.mpr (by decide +kernel)

example : compactDyadicAgrees 424 first428E :=
  compactDyadic_423_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 512 first428E :=
  compactDyadic_423_through_range (by decide) (by decide +kernel)

example : IsLeast (compactDyadicPrecisions (first428E + 3/2^109)) 423 ∧
    IsLeast (compactDyadicCutoffs (first428E + 3/2^109)) 423 :=
  compactDyadic_423_range_least (by decide +kernel) (by decide +kernel)

example : ¬ compactDyadicAgrees 422 (first428E + 3/2^109) :=
  mt (compactDyadic_423_range_iff (c := (first428E + 3/2^109)) (p := 422) (by decide +kernel)
    (by decide +kernel) (by decide)).mp (by decide)

example : compactDyadicAgrees 423 (first428E + 3/2^109) :=
  (compactDyadic_423_range_iff (c := (first428E + 3/2^109)) (p := 423) (by decide +kernel)
    (by decide +kernel) (by decide)).mpr (by decide)

example : compactDyadicAgrees 424 (first428E + 3/2^109) :=
  (compactDyadic_423_range_iff (c := (first428E + 3/2^109)) (p := 424) (by decide +kernel)
    (by decide +kernel) (by decide)).mpr (by decide)

example : compactDyadicAgrees 512 (first428E + 3/2^109) :=
  (compactDyadic_423_range_iff (c := (first428E + 3/2^109)) (p := 512) (by decide +kernel)
    (by decide +kernel) (by decide)).mpr (by decide)

example : IsLeast (compactDyadicPrecisions (first428E + 6/2^109 - 1/2^215)) 423 ∧
    IsLeast (compactDyadicCutoffs (first428E + 6/2^109 - 1/2^215)) 423 :=
  compactDyadic_423_range_least (by decide +kernel) (by decide +kernel)

example : ¬ compactDyadicAgrees 422 (first428E + 6/2^109 - 1/2^215) :=
  mt (compactDyadic_423_range_iff (c := (first428E + 6/2^109 - 1/2^215)) (p := 422) (by decide +kernel)
    (by decide +kernel) (by decide)).mp (by decide)

example : compactDyadicAgrees 423 (first428E + 6/2^109 - 1/2^215) :=
  (compactDyadic_423_range_iff (c := (first428E + 6/2^109 - 1/2^215)) (p := 423) (by decide +kernel)
    (by decide +kernel) (by decide)).mpr (by decide)

example : compactDyadicAgrees 424 (first428E + 6/2^109 - 1/2^215) :=
  (compactDyadic_423_range_iff (c := (first428E + 6/2^109 - 1/2^215)) (p := 424) (by decide +kernel)
    (by decide +kernel) (by decide)).mpr (by decide)

example : compactDyadicAgrees 512 (first428E + 6/2^109 - 1/2^215) :=
  (compactDyadic_423_range_iff (c := (first428E + 6/2^109 - 1/2^215)) (p := 512) (by decide +kernel)
    (by decide +kernel) (by decide)).mpr (by decide)

example : ¬ compactDyadicAgrees 422 (first428E + 6/2^109) :=
  fun h => (by decide : ¬ (423 : ℕ) ≤ 422) (compactDyadic_three_lower (by decide) (by decide +kernel) h)

example : ¬ compactDyadicAgrees 423 (first428E + 6/2^109) :=
  mt (compactDyadic_423_agree_iff (c := (first428E + 6/2^109))).mp (by decide +kernel)

example : compactDyadicAgrees 424 (first428E + 6/2^109) :=
  compactDyadic_424_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 512 (first428E + 6/2^109) :=
  compactDyadic_424_through_range (by decide) (by decide +kernel)

example : ¬ compactDyadicAgrees 422 (first428E + 7/2^109) :=
  fun h => (by decide : ¬ (423 : ℕ) ≤ 422) (compactDyadic_three_lower (by decide) (by decide +kernel) h)

example : ¬ compactDyadicAgrees 423 (first428E + 7/2^109) :=
  mt (compactDyadic_423_agree_iff (c := (first428E + 7/2^109))).mp (by decide +kernel)

example : compactDyadicAgrees 424 (first428E + 7/2^109) :=
  compactDyadic_424_through_range (by decide) (by decide +kernel)

example : compactDyadicAgrees 512 (first428E + 7/2^109) :=
  compactDyadic_424_through_range (by decide) (by decide +kernel)

end NumSpec.Edge

namespace NumSpec.Edge

-- Concrete controls for joint replay. The upper center attains the guard.
private def edge423Tie : Witness :=
  let j : ℚ := (4 * 2^106 + 4) / 5
  let x : ℚ := -(2^106 + 2)
  ⟨4/2^109, (x/2^106, j-1, 3-j), ((x+5)/2^106, j+1, 3-j)⟩

private def edge423Miss (d : ℚ) : Witness :=
  let s : ℚ := first428Lower
  let x : ℚ := -(5 * 2^106 + 16) / 3
  ⟨d * first428Step, (x/2^106/d, s/d, (4-s)/d),
    ((x+10)/2^106/d, (s+2)/d, (4-s)/d)⟩

private def edge423Moving : Witness :=
  let j : ℚ := (4 * 2^106 + 4) / 5
  ⟨4/2^109, (1-j, j-1, -1/2), (2-j, j, -1/2)⟩

private def edge423Test (w : Witness) (c g : ℚ) (hit : Bool) : Bool :=
  let claim : Claim := ⟨Paper.localFlux,c⟩
  decide (0 < w.lam ∧ ordered w.u w.v ∧ inBox w.lam c w.u ∧ inBox w.lam c w.v ∧
    w.lam * |w.v.2.1| = c ∧
    H claim.flux w.lam w.v - H claim.flux w.lam w.u = g/2^323 ∧
    HRounded 423 claim.flux w.lam w.v - HRounded 423 claim.flux w.lam w.u = 0 ∧
    check claim w = hit ∧ checkRounded 423 claim w = false)

private theorem edge423States {z : Triple ℚ} (a b d : ℕ)
    (ha : z.1.num.natAbs < 10^32 ∧ z.1.den < 10^32 ∧ z.1.den = 2^a)
    (hb : z.2.1.num.natAbs < 10^32 ∧ z.2.1.den < 10^32 ∧ z.2.1.den = 2^b)
    (hd : z.2.2.num.natAbs < 10^32 ∧ z.2.2.den < 10^32 ∧ z.2.2.den = 2^d) :
    CompactDyadicStates z := by
  have fields : ∀ q ∈ [z.1, z.2.1, z.2.2], MarginState q := by
    simp
    exact ⟨⟨ha.1, ha.2.1, a, ha.2.2⟩, ⟨hb.1, hb.2.1, b, hb.2.2⟩,
      ⟨hd.1, hd.2.1, d, hd.2.2⟩⟩
  exact ⟨fun q h => ⟨(fields q h).1, (fields q h).2.1⟩, fun q h => (fields q h).2.2⟩

section
set_option maxHeartbeats 2000000

example : CompactDyadicWitness edge423Tie ∧
    edge423Test edge423Tie (first428E + 5/2^109) 20 false = true := by
  refine ⟨⟨⟨?_, ?_, 107, ?_⟩, edge423States 105 0 0 ?_ ?_ ?_,
    edge423States 106 0 0 ?_ ?_ ?_⟩, ?_⟩
  all_goals decide +kernel

example : CompactDyadicWitness (edge423Miss 1) ∧
    edge423Test (edge423Miss 1) (first428E + 6/2^109) (-20) true = true := by
  refine ⟨⟨⟨?_, ?_, 109, ?_⟩, edge423States 102 0 0 ?_ ?_ ?_,
    edge423States 105 0 0 ?_ ?_ ?_⟩, ?_⟩
  all_goals decide +kernel

example : CompactDyadicWitness (edge423Miss 2) ∧
    edge423Test (edge423Miss 2) (first428E + 6/2^109) (-10) true = true := by
  refine ⟨⟨⟨?_, ?_, 108, ?_⟩, edge423States 103 1 1 ?_ ?_ ?_,
    edge423States 106 1 1 ?_ ?_ ?_⟩, ?_⟩
  all_goals decide +kernel

example : CompactDyadicWitness edge423Moving ∧
    edge423Test edge423Moving (first428E + 1/2^109) 0 false = true := by
  refine ⟨⟨⟨?_, ?_, 107, ?_⟩, edge423States 0 0 1 ?_ ?_ ?_,
    edge423States 0 0 1 ?_ ?_ ?_⟩, ?_⟩
  all_goals decide +kernel

end
end NumSpec.Edge
"""


def fragment(key, prefix):
    name = f"Range423{key}.lean"
    reports = PRODUCER["reports"](
        ((f"NumSpec.Edge.{n}", axioms(n)) for n in NAMES[key]),
        {f"NumSpec.Edge.{n}" for n in NAMES[key] if n.startswith(("r423", "r422"))},
    )
    suffix = checked_file(HERE, prefix, name, reports, ())
    if key == "Agreement":
        helpers = PRODUCER["reports"](
            ((f"NumSpec.Edge.{n}", axioms(n)) for n in HELPERS),
            {f"NumSpec.Edge.{n}" for n in HELPERS},
        )
        suffix = assemble(suffix, FAMILY["stage"](EXAMPLES, helpers, ()))
    return suffix


PINS = {
    "Aligned": (
        2, 0, 1381,
        "4d31fcfec7d9990f1948bc81dc1cb1b847ced84c80f8275a23e9bfd2f7674a9a",
        200, "5846acefac5c62c1409066c81a536056932c43fc82605963c5262974079d4def",
    ),
    "Geometry": (
        10, 0, 10981,
        "4c9cf019d57bb0439d0961c1b2c7db14948c84518e85f2961313b4abaafddf55",
        1056, "174a8f93276ee43a7f5eccd36f962f3ad9d27c841acaaeff3faa0fa13e857fd6",
    ),
    "Motion": (
        7, 0, 11045,
        "bdf25cb1877ce325366d9d0f0229d529ca81ada4cf8b09164bbf7208534e1786",
        740, "740483563e90247cd2b290c9989c5c10fbbdd8861efa96d5a571d514379dcd54",
    ),
    "Normalize": (
        4, 0, 13737,
        "e624398945917c6dad809023b8d75baa589f6550970bff01e67f8a4136abb194",
        418, "1908ebae70932b9fc6ae04c389c548f3a65c6cad727b77ea4a5c8310a500e42f",
    ),
    "Finite": (
        11, 0, 3124,
        "905e8e7a8735dc8992ce6a65e714c0a0b5350b52c56eec18694903c7a4659531",
        1051, "ec6ec54d1f5357b18af39a1ed1219eb9b6301796344174061b3a82e31fcc26bd",
    ),
    "Mesh": (
        13, 0, 7507,
        "b2b8537470c57fac1af7e8878ab999ebc6041b7641653eb66e0df4760d2ef187",
        1280, "0ad4a8cb414d9ba4ff8a82db5ba9a9896a5f2c8956edd5c95cb6de67516640ef",
    ),
    "Data": (
        5, 0, 10723,
        "927a0f4bc34645c8798af4af2a83cd08e1a68b21c322d9cfbd0c7a7340787846",
        513, "092c9f8f8703037bb5879f73f8c0a7ea8a546ad3359ad9091703b6606fbfb763",
    ),
    "Cost": (
        3, 0, 3402,
        "b25754a8128edaea6ab7610ae2470dc160a916dd8fb993a081d067b71a0bad69",
        301, "6fa8e43989606e5b3c99f018b0c9a1abfd66967a89ff146aeacc05ae6820d746",
    ),
    "Cancel": (
        7, 0, 8846,
        "d6478dbdaf8205c4ba3a3147c4311013af9b2c161e400dbd88b4cb2214c2889d",
        735, "23ba697297bb75324e5d107d92a9e0263303ae4a7ca77880d196c2c3c23d6233",
    ),
    "Relative": (
        4, 0, 3967,
        "c39fd7e6001a93f770d4bc046462de31186ea293d49022c93316daaf8d0d85c6",
        411, "53c762b4f3f3b6b321efae96a3f01ae0c097b741ed0df70e2cba26fe59ba7917",
    ),
    "Faces": (
        9, 0, 8838,
        "55e01e31071e38c530e5bb86c22b45340460f51353baf0a0619bde7a4bc89631",
        954, "c3ad302ac044b16ca4a937213f3fa8c17ac833b63ca8d11e96fd7b55cd7f963c",
    ),
    "Gap": (
        6, 0, 7886,
        "9c69d902f36f5a2eb17d3f238b5994e6739730da90ae58495ce96513fe37a86b",
        616, "868025713cd15c2d5d85cd973cc1c0470bc91ef4e51346ff772cc416c6b8616e",
    ),
    "Positive": (
        4, 0, 5547,
        "a46b47baed4b1bf9daa038d2d16e8ddb53977844c57657189547568d0dbac689",
        420, "c6744ad0785112440b57ddbfbb2b0822ac67c0f2b4e30cf0a7ac8c69d7307b16",
    ),
    "Caps": (
        3, 0, 3954,
        "a49ddcb5ee396be8890c11585314b440cdbea01b3696bf55884d0af483238271",
        308, "83c292520ae0e54cb2a2692e940b1f024a1cd8bfc22f4c2b8388ac970a2b56d9",
    ),
    "Coverage": (
        3, 0, 3781,
        "1e5de04db31397643010e65afc952e1cf7290cb5fd13dd599d6be7ca99dc4d6e",
        299, "2ee71d8f4d43b85c079c6b44365ddbc375946489c372ac1fb88dae171580a3fd",
    ),
    "Reject": (
        1, 0, 2117,
        "fd6db3be42ae5dc661c1aa0bfa73d8059a9e757b041193cd4376fdad6b5caf12",
        99, "bc0216e0cafbe6e16ae4c0fe73078105663b6a7c699f897972b0f92d72d868f3",
    ),
    "Agreement": (
        9, 0, 9360,
        "40e19b18b559f2dbd206f97b25548f570f6129b175b3695d0e2807b4bcb030b0",
        919, "a41e76bc9edec589f39a57bff64dd487b54dd66556704f93bf2d725534f203db",
    ),
}

PREFIXES = {
    "Aligned": (
        2037, 4877, 10664452,
        "a8f6b45e0dee9cd3b6deeb4dc17924dbf9e13c7a8e8d17e5c99a11f373a810e1",
        232688, "6f617732889766870792250bbf0cebf4f9ef026ab0eee91fb048b83775294001",
    ),
    "Geometry": (
        2047, 4877, 10675433,
        "5432326cb944f740c16c409cd5dd27789fc90215755497423c191a3bf6a3bcfc",
        233744, "6a0a79321fed7fd44ce42fe8bcf58ba6b5c4b8f045e65c002c390280219b339d",
    ),
    "Motion": (
        2054, 4877, 10686478,
        "a088fb6c1c9d2dd59f845d760500adfc770d830a0ced88ef5166dea3f4a9dd22",
        234484, "d4c99be2062d7256bbc3710b85cdba345017ef33b6a9d4fee89e16de339e788e",
    ),
    "Normalize": (
        2058, 4877, 10700215,
        "677b3df6bdf1d8d048e08c7c89be590723e5b59387eff5ef1482bd9c11b5dc49",
        234902, "65eed3cff81d7dd54204f9e59d142363bf38208aa77977396b6fc6cb4590d198",
    ),
    "Finite": (
        2069, 4877, 10703339,
        "f6d4f33c958508cbebb8cad5ce5b437bf83173445f375189a483826b205146ce",
        235953, "9ffa7d2231152c07ead4d87c376ff888f7da2bfe688ae6ab7f6911ac2a60326d",
    ),
    "Mesh": (
        2082, 4877, 10710846,
        "1948257151acd5a6701a98fa6dbdf7a3de71610d771a8f210a7adbfee9735d68",
        237233, "7e213fab7368f2a8652038fed0b4a3f7391ff0db17aff20651ed869ec264c6d1",
    ),
    "Data": (
        2087, 4877, 10721569,
        "56671c721a398d2234ca9c9bd216063811fc9e0b54529def1bd97b67c503350d",
        237746, "911b137928a90800343ff582e776d4d41e2c9295119145c6109009d002e5b8b3",
    ),
    "Cost": (
        2090, 4877, 10724971,
        "ee70a2b928bc88319ab467c9e17d455eedeaaccf92342b4b2419e0b60877253e",
        238047, "d6fa7553bbd4f48e5c9e6109d3c7e13fc6bef48d9e49483104edcda59161620c",
    ),
    "Cancel": (
        2097, 4877, 10733817,
        "388a1f8e87581b00d79ea160e6de387d714f4b712fbe2b978086b1ab505f5062",
        238782, "4a36bedb55d705ac638ce382ccaa22c4ec7b150af021a725db06c00309847a1f",
    ),
    "Relative": (
        2101, 4877, 10737784,
        "e716b0eae9c43e89680df576be97e4155c94d9c94f239c6a7fbb7884e248d24e",
        239193, "bbdcd95cdecb079df08cb6199cba0fa44a4cfbf74de75923ef8222f16d08dca2",
    ),
    "Faces": (
        2110, 4877, 10746622,
        "af6137e7776b0609172c1acd3f60ca9f0e53f1e993214d9b9a2d78eaa25c2843",
        240147, "987bd085b544969ffab0fbe4345069ce48b9fe78f23666364b43c969a4f3d4ae",
    ),
    "Gap": (
        2116, 4877, 10754508,
        "e6dd797430de7c84fd3291c6dfb41d449fb0caba89e75ddc12bfc162b9de62b7",
        240763, "395030cca461f3881eafc4a883abd662841fd9f90466f248a9646630378edb34",
    ),
    "Positive": (
        2120, 4877, 10760055,
        "47fb9963330a510173d97c964a0d3f35423c1e704afbee97dab87117edab6026",
        241183, "873c0df46a58760587aa6e7bef22707a179de0c6cc7a0b572a9f19588d240dd6",
    ),
    "Caps": (
        2123, 4877, 10764009,
        "04967b510596d87ccb612c71f359f944a8b15c158ee19335cc7d7fafa92512b2",
        241491, "716e8ed6ec175896ef131f63233e21459f7f3b81b6ee0f8b8e971e58a8ca29e7",
    ),
    "Coverage": (
        2126, 4877, 10767790,
        "26512e3ffb48be1503f155297ed55f6fa3494561f20b315600eda460c93c1641",
        241790, "2c83523869d71b4652243a8082a8d1b877938c390fe8977ab5c3071b6ce6210b",
    ),
    "Reject": (
        2127, 4877, 10769907,
        "6545b939143847b0582a9d159b7a7f1b98a1411207095a10f095beb823ac269a",
        241889, "c3bccd35536382f1c103db014edc448f31ce0a8cbbc6a6da1e3e6277df80a2d9",
    ),
    "Agreement": (
        2136, 4877, 10779267,
        "16466652ba40ce65ef4bc83367668631f3debcdb994426d3d47a67d5bf58a74e",
        242808, "9d43e7dd4281e1a48063327995908882c597c5754998bf220d4a49f13cdc5337",
    ),
}
FINAL_PINS = PREFIXES["Agreement"]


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
