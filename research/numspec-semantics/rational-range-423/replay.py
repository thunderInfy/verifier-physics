"""Replay the compact dyadic verdict agreement at 423 bits and both precision minima."""

from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-range-424/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_prefix = PARENT["check_prefix"]
verify = PARENT["verify"]

PARENT_PINS = (
    2032, 4877, 10661616,
    "ea84ed4c96f183770f98699b7a0e55e2a42e32cf84e3704cd8ca81a246ed0727",
    232189, "e39d26f6be434c20805b91db44e774c42ebdfeff18fc6a300f51ec27f9637e7e",
)

NAMES = {
    "Aligned": (
        "compactDyadic_423_aligned",
    ),
    "Geometry": (
        "r423Geom_range", "r423Geom_near", "r423Geom_speed", "r423Geom_mesh", "r423Geom_inside",
        "r423Geom_pos", "compactDyadic_423_geometry",
    ),
    "Motion": (
        "r423MotionSmall", "r423MotionTrial", "r423MotionExterior", "r423MotionGrid",
        "r423MotionFar", "compactDyadic_423_motion",
    ),
    "Normalize": (
        "r423NormBounds", "r423NormBridge", "compactDyadic_423_normalize",
    ),
    "Finite": (
        "range423Mesh", "range423State", "r423FiniteAll", "r423FiniteEndpoints", "r423FiniteAtI",
        "r423FiniteAtM", "r423FiniteAtV", "r423FiniteAtH", "r423FiniteAtJ", "range423Clear",
        "compactDyadic_423_clear",
    ),
    "Mesh": (
        "r423MeshBand", "compactDyadic_423_scale", "compactDyadic_423_mesh",
        "compactDyadic_423_limits",
    ),
    "Data": (
        "r423DataSmall", "r423DataGuard", "compactDyadic_423_data",
    ),
    "Cost": (
        "r423CostMotion", "compactDyadic_423_cost",
    ),
    "Cancel": (
        "r423CancelBounds", "r423CancelZero", "r423CancelFive", "r423CancelMesh",
        "compactDyadic_423_cancel",
    ),
    "Relative": (
        "compactDyadic_423_relative",
    ),
    "Faces": (
        "r423Faces_exact", "r423Faces_far", "r423Faces_round", "r423Faces_small",
        "r423Faces_range", "r423Faces_difference", "compactDyadic_423_faces",
    ),
    "Gap": (
        "r423GapGrid", "r423GapEndpoint", "r423GapCompare", "compactDyadic_423_gap",
    ),
    "Positive": (
        "r423PositiveMesh", "compactDyadic_423_positive",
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
    "range423Mesh", "r423FiniteAll",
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
        {f"NumSpec.Edge.{n}" for n in NAMES[key] if n.startswith("r423")},
    )
    suffix = PARENT["checked_file"](HERE, prefix, name, reports, ())
    if key == "Agreement":
        helpers = PRODUCER["reports"](
            ((f"NumSpec.Edge.{n}", axioms(n)) for n in HELPERS),
            {f"NumSpec.Edge.{n}" for n in HELPERS},
        )
        suffix = assemble(suffix, FAMILY["stage"](EXAMPLES, helpers, ()))
    return suffix


PINS = {
    "Aligned": (
        1, 0, 903,
        "28f200b820695fb66142f3f9e72a15215ba51e784af590c8bebdc2fe7abc98c1",
        100, "0a110f8f776a8559f8bdbc807800bc1a2f08bcdbdcb9b969332709b8551045c6",
    ),
    "Geometry": (
        7, 0, 8682,
        "f19c3c64c9588252fdfab35842236c460f9efddc43a177a5350197b22902492b",
        740, "874bb734ac464691bf6c2e3953b24223814744d3636ce7a48891565f70596d3d",
    ),
    "Motion": (
        6, 0, 9704,
        "c9127780bcd4210e81c528d1301dff36e558b47df3c186f105cbadd43bc868c9",
        639, "1040b3a87f8893935b55d0729985e29ecb83c5113288af9ffcc5bad6de1acd8b",
    ),
    "Normalize": (
        3, 0, 10764,
        "fd6916bae08bbf4841b9acce2e9e5dae03100345a2cf4054bdbc19a81be6f29f",
        316, "94930befd0a9306d1c86fb5ef0464f9abff7c9d8981833103a3fb1bd6925859b",
    ),
    "Finite": (
        11, 0, 3124,
        "905e8e7a8735dc8992ce6a65e714c0a0b5350b52c56eec18694903c7a4659531",
        1051, "ec6ec54d1f5357b18af39a1ed1219eb9b6301796344174061b3a82e31fcc26bd",
    ),
    "Mesh": (
        4, 0, 4180,
        "4a1e066a48bad5f1e5018e73e3bc810953809ecd66b452ee622c3690dcb2fa3a",
        399, "7edc94d266860c617930602cbcf11fe31e0f8871a7db75907f391288326882e6",
    ),
    "Data": (
        3, 0, 6243,
        "0f1644a7e1e4ebf08f9a07f27d7aec2b256f39ffd620d488183a2b39b672df4e",
        309, "654d21e4cb6d8d28abfe9b782816288cce46b96acabe50b7c1d8278e8f0ecc58",
    ),
    "Cost": (
        2, 0, 2719,
        "efd61d19f160d35c766dea9bd888a89ce92d2d251c095bee0ece6bf6540e1c9f",
        204, "c5918adcf43e4b2fc8b7b61cd0d1945dec28ba3fb23175c6cae1451bfb08f6b8",
    ),
    "Cancel": (
        5, 0, 6864,
        "3f43ca4cd33da9d81623c841dcb648e4b3f4c142d36da45db78d5f53d48a7861",
        529, "da73dfc8091a20a84ae8fce9eb35946cf39efb443c1480aeed88f259b8bad3a8",
    ),
    "Relative": (
        1, 0, 2833,
        "999fc52169177d85954712c987fc7bee90ef24c2df6da02b508469e8a8a44359",
        101, "9533be1bf5941f6ad0c43e8716e734f00d67078c70c59b376b593efd28b8033b",
    ),
    "Faces": (
        7, 0, 7363,
        "3a4ace892496572da2ced13e3e1f68f07bedbed49b9382e028aa2b059674622c",
        749, "d9d3aa901b1719c3b14c1694bc6ee4dd2ffe65ab253317a08bb1977db0a46690",
    ),
    "Gap": (
        4, 0, 5116,
        "083920591cd46f3d14da432ffe58f7a991353b39ea12e7b0162d4a2e8ea18006",
        415, "2f575c68c45bb63886cb9227e57aef86a9f233b8b4227976b87d5758026c423d",
    ),
    "Positive": (
        2, 0, 2789,
        "d1ea254fcc3c37250e6df6371ccf840d5d567ab822ee9b8dc85012f31a0a30db",
        210, "8ed9f600dd4571976c0346bf5c28fab05d5d542e09c67568742315193ef1fb78",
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
        2033, 4877, 10662519,
        "694f1be0f9808c80b8a0e9562d84b5a407c5cafb8830a7f1bc215df42c062793",
        232289, "bf42e0f818b490fabc136a3bc009b5da50b3b1a5c5fca0b75061529a1d15f859",
    ),
    "Geometry": (
        2040, 4877, 10671201,
        "6f3e3fb0b89b0b9b17c05c58ca04077792f473be2f148138b94ee40cbd6c6c06",
        233029, "7b1f1e504653f4b1acc1b57cd63d918c519696dd73efa6f0c107c598d6373b99",
    ),
    "Motion": (
        2046, 4877, 10680905,
        "12a7634790c940640311fa46875c44e25d82c35bc9ec8d38f8a7c9aa64919e18",
        233668, "e337f5580bc3aa28b4f117035920044c9685c74ca6fdb35f5157b22d7eb20994",
    ),
    "Normalize": (
        2049, 4877, 10691669,
        "a2967f805c707ddf22a4794d8ba5fb766a93168a0423da520027ea6ae9e2cecc",
        233984, "e4b880ea39e639c2d1025490edb0dc3832929e4277a67da1d9cb6f2cc552a9c2",
    ),
    "Finite": (
        2060, 4877, 10694793,
        "e65242504f06581b6e8ed0b5b5ff8e59e02e2ed3120901b4321d7ffb047e04bd",
        235035, "a8966a542887c14fca1f401fbead893d0912ccd097e23bd3d15eb8bafe3bd279",
    ),
    "Mesh": (
        2064, 4877, 10698973,
        "cc5296d013a25fba2c71e82acec7dd375dd1205f4fb2c38ee3ba878579da733c",
        235434, "14b130ecf5f4dd47bbd9cccf034103c7233b5fe0e6e4c0fdae3d131f96b6f983",
    ),
    "Data": (
        2067, 4877, 10705216,
        "f5fa199938a453f94393927c3a3353c9284f9a699e6b012e7971fbd8d951981a",
        235743, "5d53eae5037e215a55af812c29c025940586bd75673f9b6b51cc7e408926647c",
    ),
    "Cost": (
        2069, 4877, 10707935,
        "93a52bcb238be45c329087be4e7b7ea9ebaae06b5b0e1b9beae71efb94b4fbd7",
        235947, "fc8d6b8ba0e133e21b898c8d41a66bcda4cad0996ab8f86b2350354578fb4d69",
    ),
    "Cancel": (
        2074, 4877, 10714799,
        "ded1911dc93e516ac252a5454f84a582ae85566ca423db1f8c8f5287f0fb4747",
        236476, "f3afca3294b8cd8e3047d16b5a33188115aa89b61d54096e4f4dea5ec8fc1b11",
    ),
    "Relative": (
        2075, 4877, 10717632,
        "2e36407a71d6e24144ada464859da0324bf2a200d7901aed4108353d30a6d595",
        236577, "9dccafe95ffd2a0db0aac4ed8988603647102eba32c69b42874136c5395a971d",
    ),
    "Faces": (
        2082, 4877, 10724995,
        "f75ad4da7d138925aa934d8853866fee3ec1536142709e9124664f8ca2e9a8f2",
        237326, "394ca16c4529ef743eb868ad8506fdde6592a701594d844163c5da09fb330389",
    ),
    "Gap": (
        2086, 4877, 10730111,
        "0d41209ed4fac19c20798dcfe23313c549c692d902ae3538a3ecddd18b76c08d",
        237741, "e56fa4f632ceec8532387359aa838623b29a23fbe606585122fddeb121fdd3a6",
    ),
    "Positive": (
        2088, 4877, 10732900,
        "4f451d9a532af92a9f70f0eed8fe42c1f6133480f1807f66710da811d15031b5",
        237951, "74c83c867fffaf6cb657df21d86de3d8ebc46845c5ea424dfe744668b5c9ecbe",
    ),
    "Caps": (
        2091, 4877, 10736854,
        "20b0b3b6db30342b4929f310c4eeac6c038a5c9c004ceb965e69baee07a895b3",
        238259, "ba39ba7a6aa6c1c64894de5456cfbe38524d5feec247bdb93e0f6d5c0a06ea2d",
    ),
    "Coverage": (
        2094, 4877, 10740635,
        "52a0b6225e2d84ac6b90f32c0a6cb6353fa6cb8848cb643f7023c6ae5ad90f98",
        238558, "4c225c5dabeb4152d489c446ee35986ab6bac240f156ae62e6322c408832bcd6",
    ),
    "Reject": (
        2095, 4877, 10742752,
        "2fce7100eb7ce45fab7da1d246218c4f24ebb64c1989de6c63d91fbbd5bf0288",
        238657, "6f6d78fd509a1c4335befcafad4a7fdbc3eac07b426aca796ca020bac814d260",
    ),
    "Agreement": (
        2104, 4877, 10752112,
        "53801a09b58aee3f395ca5caec086edcc5bcc5a7aa3c542165051aad41069a66",
        239576, "13b66d4ccdd50be9c3adef899bef1917df30e2bc8ced4474bdbb7ed4074f8316",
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
    check_prefix(result, *FINAL_PINS)
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
