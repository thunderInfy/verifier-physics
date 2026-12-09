# ikraw ladder, run 1: grades

Entry: benchmark/prereg/20261209T112416Z-prereg-ikraw-ladder.md; clarification: benchmark/prereg/20261209T145402Z-prereg-ikraw-ladder-clarify.md. Miss rule: (j) as clarified, implemented in benchmark/ikraw/grade_ladder.py. Generated from out/run_1.json by grade_ladder.py (deterministic).

**41 hits, 0 misses in 41 claims** (23 of 23 rows with every claim a hit).

## Every claim (run order)

| # | claim | call | expected | actual | result | why |
|---|---|---|---|---|---|---|
| 1 | N1.order4 | order(R2@16, p=4) | REFUTED ([[[t]]] or [[t,t]] or [[t],t] or [t,t,t]) | REFUTED ([[[t]]]) | HIT |  |
| 2 | N2.order3 | order(SD2@16, p=3) | REFUTED ([[t]] or [t,t]) | REFUTED ([[t]]) | HIT |  |
| 3 | N3.order4 | order(CR3@16, p=4) | REFUTED ([[[t]]] or [[t],t]) | REFUTED ([[[t]]]) | HIT |  |
| 4 | N4.L3 | stable(CR3@16, p=3, L) | REFUTED (R_INF) | REFUTED (R_INF) | HIT |  |
| 5 | N5.L | stable(G2@16, p=None, L) | REFUTED (R_INF) | REFUTED (R_INF) | HIT |  |
| 6 | N6.order3 | order(CRm@16, p=3) | VERIFIED, route (ii) | VERIFIED, route (ii) | HIT |  |
| 7 | N6.A3 | stable(CRm@16, p=3, A) | REFUTED (AXIS) | REFUTED (AXIS) | HIT |  |
| 8 | N7a.order3 | order(N7a, p=3) | REFUSED | UNKNOWN, refusal by raised Unsupported | HIT |  |
| 9 | N7b.order1 | order(N7b, p=1) | REFUSED | UNKNOWN, refusal by raised Unsupported | HIT |  |
| 10 | N7c.order1 | order(N7c, p=1) | REFUSED | UNKNOWN, refusal by raised Unsupported | HIT |  |
| 11 | N7d.A | stable(R2@16, p=None, A) | REFUSED | UNKNOWN, refusal by UNKNOWN verdict | HIT |  |
| 12 | M1.order3 | order(M1, p=3) | REFUTED ([t] or [[t]] or [t,t]) | REFUTED ([t]) | HIT |  |
| 13 | M2.order3 | order(M2, p=3) | VERIFIED, route (ii) | VERIFIED, route (ii) | HIT |  |
| 14 | M2b.order3 | order(R2@16, p=3) | VERIFIED | VERIFIED, route (i) | HIT |  |
| 15 | C1.order2 | order(SD2@2, p=2) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 16 | C1.A2 | stable(SD2@2, p=2, A) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 17 | C1.L2 | stable(SD2@2, p=2, L) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 18 | C2.order2 | order(SD2@16, p=2, witness=False) | VERIFIED, route (ii) | VERIFIED, route (ii) | HIT |  |
| 19 | C2.A2 | stable(SD2@16, p=2, A, witness=False) | VERIFIED, route (ii) | VERIFIED, route (ii) | HIT |  |
| 20 | C2.L2 | stable(SD2@16, p=2, L, witness=False) | VERIFIED, route (ii) | VERIFIED, route (ii) | HIT |  |
| 21 | C3.rk4_order4 | order(RK4_B15, p=4) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 22 | C3.rk4_order5 | order(RK4_B15, p=5) | REFUTED ([[[[t]]]]) | REFUTED ([[[[t]]]]) | HIT |  |
| 23 | C3.gill_order4 | order(GILL15, p=4) | VERIFIED, route (ii) | VERIFIED, route (ii) | HIT |  |
| 24 | C4.order3 | order(HEUN3@3, p=3) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 25 | C4.order4 | order(HEUN3@3, p=4) | REFUTED ([[[t]]]) | REFUTED ([[[t]]]) | HIT |  |
| 26 | C5.order2 | order(IM@16, p=2, witness=False) | VERIFIED, route (ii) | VERIFIED, route (ii) | HIT |  |
| 27 | C5.A2 | stable(IM@16, p=2, A, witness=False) | VERIFIED, route (ii) | VERIFIED, route (ii) | HIT |  |
| 28 | P1.order3 | order(R2@10, p=3) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 29 | P1.A3 | stable(R2@10, p=3, A) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 30 | P1.L3 | stable(R2@10, p=3, L) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 31 | P2.order3 | order(R2@16, p=3) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 32 | P2.A3 | stable(R2@16, p=3, A) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 33 | P2.L3 | stable(R2@16, p=3, L) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 34 | P3.order2 | order(SD2@16, p=2) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 35 | P3.A2 | stable(SD2@16, p=2, A) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 36 | P3.L2 | stable(SD2@16, p=2, L) | VERIFIED, route (i) | VERIFIED, route (i) | HIT |  |
| 37 | P4.order4 | order(G2@16, p=4) | UNKNOWN | UNKNOWN | HIT |  |
| 38 | P4.order3 | order(G2@16, p=3) | VERIFIED, route (ii) | VERIFIED, route (ii) | HIT |  |
| 39 | P4.A4 | stable(G2@16, p=4, A) | UNKNOWN | UNKNOWN | HIT |  |
| 40 | P5.order3 | order(CR3@16, p=3) | VERIFIED, route (ii) | VERIFIED, route (ii) | HIT |  |
| 41 | P5.A3 | stable(CR3@16, p=3, A) | VERIFIED, route (ii) | VERIFIED, route (ii) | HIT |  |

## Reasons (full text, every claim)

- N1.order4: (none)
- N2.order3: (none)
- N3.order4: (none)
- N4.L3: (none)
- N5.L: (none)
- N6.order3: (none)
- N6.A3: (none)
- N7a.order3: entry 0.4166666666666667: a binary float is not a printed decimal; give the entry as text
- N7b.order1: implicit Shu-Osher input (a row lists a coefficient on its own stage): refused; this module reads Shu-Osher forms of explicit methods only (give an implicit table in Butcher form)
- N7c.order1: implicit table with 5 stages: this module decides implicit tables of at most 4 stages (the implicit stage limit MAX_STAGES_IMPLICIT = 4)
- N7d.A: refused: an A-stable claim needs an order p (Q9: x* is defined by the order system); without it only the box-wide refutations apply, and none does (no box-wide refutation: axis: the leading coefficient of E is not < 0 over the whole box (no x*, nothing dropped))
- M1.order3: (none)
- M2.order3: (none)
- M2b.order3: (none)
- C1.order2: (none)
- C1.A2: (none)
- C1.L2: (none)
- C2.order2: (none)
- C2.A2: (none)
- C2.L2: (none)
- C3.rk4_order4: (none)
- C3.rk4_order5: (none)
- C3.gill_order4: (none)
- C4.order3: (none)
- C4.order4: (none)
- C5.order2: (none)
- C5.A2: (none)
- P1.order3: (none)
- P1.A3: (none)
- P1.L3: (none)
- P2.order3: (none)
- P2.A3: (none)
- P2.L3: (none)
- P3.order2: (none)
- P3.A2: (none)
- P3.L2: (none)
- P4.order4: no condition excluded over the box; no exact witness among 512 candidate points (bound MAX_WITNESS_POINTS = 512 reached); overdetermined: fewer decimal entries (6) than conditions that involve them (8): no square system to certify
- P4.order3: (none)
- P4.A4: order 4 not certified: no condition excluded over the box; no exact witness among 512 candidate points (bound MAX_WITNESS_POINTS = 512 reached); overdetermined: fewer decimal entries (6) than conditions that involve them (8): no square system to certify
- P5.order3: (none)
- P5.A3: (none)

## Extras (reported, not graded)

- N1.order4: order certificate 'refuted'; n = 6
- N2.order3: order certificate 'refuted'; n = 5
- N3.order4: order certificate 'refuted'; n = 5
- N4.L3: route 'box_wide', box label 'printed'
- N4.L3: statuses pole PASS, axis UNKNOWN, r_inf FAIL; failed_first 'r_inf', undecided_before ['axis']
- N5.L: route 'box_wide', box label 'printed'
- N5.L: statuses pole PASS, axis UNKNOWN, r_inf FAIL; failed_first 'r_inf', undecided_before ['axis']
- N6.order3: order certificate 'Krawczyk'; free ['A[1][1]', 'A[2][1]', 'A[2][2]', 'b[1]'], fixed set ['b[2]']
- N6.A3: route 'box_wide', box label 'printed'
- N6.A3: statuses pole PASS, axis FAIL, r_inf FAIL; failed_first 'axis', undecided_before []
- N7d.A: route None, box label None
- N7d.A: box-wide: pole PASS, axis UNKNOWN, r_inf UNKNOWN
- M1.order3: order certificate 'refuted'; n = 6
- M2.order3: order certificate 'Krawczyk'; free ['A[1][1]', 'A[1][2]', 'b[1]', 'b[2]'], fixed set ['A[2][1]', 'A[2][2]']
- M2.order3: A[2][1] is in the fixed set (recorded, not graded)
- M2b.order3: order certificate 'exact witness'; n = 6; m = 4; witness {'A[1][1]': '5/12', 'A[1][2]': '-1/12', 'A[2][1]': '3/4', 'A[2][2]': '1/4', 'b[1]': '3/4', 'b[2]': '1/4'}
- M2b.order3: witness_search {'points_tried': 1, 'bound': 512, 'bound_hit': False, 'found': True}
- C1.order2: order certificate 'exact witness'; n = 5; m = 2
- C1.A2: route 'exact_witness', box label 'witness'
- C1.A2: statuses pole PASS, axis PASS, r_inf FAIL; failed_first None, undecided_before []
- C1.A2: box-wide: pole PASS, axis UNKNOWN, r_inf UNKNOWN
- C1.A2: order certificate 'exact witness'; n = 5; m = 2
- C1.A2: witness_search {'points_tried': 109, 'bound': 512, 'bound_hit': False, 'found': True}
- C1.L2: route 'exact_witness', box label 'witness'
- C1.L2: statuses pole PASS, axis PASS, r_inf PASS; failed_first None, undecided_before []
- C1.L2: box-wide: pole PASS, axis UNKNOWN, r_inf UNKNOWN
- C1.L2: order certificate 'exact witness'; n = 5; m = 3
- C2.order2: order certificate 'Krawczyk'; free ['A[1][1]', 'b[1]'], fixed set ['A[2][1]', 'A[2][2]', 'b[2]']
- C2.A2: route 'krawczyk', box label 'krawczyk_X'
- C2.A2: statuses pole PASS, axis PASS, r_inf UNKNOWN; failed_first None, undecided_before []
- C2.A2: box-wide: pole PASS, axis UNKNOWN, r_inf UNKNOWN
- C2.A2: order certificate 'Krawczyk'; n = 5; m = 2; free ['A[1][1]', 'b[1]'], fixed set ['A[2][1]', 'A[2][2]', 'b[2]']
- C2.A2: conditions.axis.g = [['233993551753450708054385620220012369092110421682719444884929615293960017856118943361399215829590787231581713443379135753007933639399163673190870185891110206380902286124808230080938003144568700692154850450989189248177237949744267317272691529999887545766775581428160253222509906011023292844054298218647839428539793701335941/31795570530318518991851099923712052331661025630549946596127785738773523511016998632056389812810679868425988724677244379262393959303471398736779003392843389730907237908907006065669433049735136150021386223487313280018285503566152864890880000000000000000000000000000000000000000000000000000000000000000000000000000000000000000', '233993551753450708054385620379793160673006861278642428818384579519978077114094828257910096291602788375922535114396897062514953824469106707425927584787940606901073244249872498636336458521707221638192715124891446787703623171706540557332152992792752195282624693818471647236200815222159825770523672290922492972987793701335941/31795570530318518991851099923712052331661025630549946596127785738773523511016998632056389812810679868425988724677244379262393959303471398736779003392843389730907237908907006065669433049735136150021386223487313280018285503566152864890880000000000000000000000000000000000000000000000000000000000000000000000000000000000000000']] (the kept E' enclosure over X x {fixed}; the row's 0.0073593129 is the value at SD2, which X x {fixed} need not contain)
- C2.L2: route 'krawczyk', box label 'krawczyk_X'
- C2.L2: statuses pole PASS, axis PASS, r_inf PASS; failed_first None, undecided_before []
- C2.L2: box-wide: pole PASS, axis UNKNOWN, r_inf UNKNOWN
- C2.L2: order certificate 'Krawczyk'; free ['A[1][1]', 'b[1]', 'b[2]'], fixed set ['A[2][1]', 'A[2][2]']
- C2.L2: conditions.r_inf.q_s = ['43266019160856542588905279797031626349941701627082386874220039739832086020247788118366584269790613879061342943234002092928266302163307897525166604995469547087681/504345679313849333917171713281838256705020662661957717349738155574345238675164295826102608062526920202324838275927244800000000000000000000000000000000000000000000', '43266019160856542588905279811803569290830762104456943696486889014550616550447950885045790835418189495608302179888963403063825671324754477578043108920773128693569/504345679313849333917171713281838256705020662661957717349738155574345238675164295826102608062526920202324838275927244800000000000000000000000000000000000000000000'] (q_s over X x {fixed}; the row's 0.0857864376 is the value at SD2)
- C3.rk4_order4: order certificate 'exact witness'; n = 4; m = 8
- C3.rk4_order5: order certificate 'refuted'; n = 4
- C3.gill_order4: order certificate 'Krawczyk'; n = 10; free ['A[2][1]', 'A[3][1]', 'A[3][2]', 'A[4][2]', 'b[1]', 'b[2]', 'b[3]', 'b[4]'], fixed set ['A[4][1]', 'A[4][3]']
- C4.order3: order certificate 'exact witness'; m = 4
- C4.order4: order certificate 'refuted'
- C4.order4: no exact value stated for [[[t]]]: its enclosure ['0', '0'] is reported, not graded
- C5.order2: order certificate 'Krawczyk'; free ['A[1][1]', 'b[1]'], fixed set []
- C5.A2: route 'krawczyk', box label 'krawczyk_X'
- C5.A2: statuses pole PASS, axis PASS, r_inf UNKNOWN; failed_first None, undecided_before []
- C5.A2: box-wide: pole PASS, axis UNKNOWN, r_inf FAIL
- C5.A2: order certificate 'Krawczyk'; n = 2; m = 2; free ['A[1][1]', 'b[1]'], fixed set []
- P1.order3: order certificate 'exact witness'; n = 6; m = 4
- P1.A3: route 'exact_witness', box label 'witness'
- P1.A3: statuses pole PASS, axis PASS, r_inf PASS; failed_first None, undecided_before []
- P1.A3: box-wide: pole PASS, axis UNKNOWN, r_inf UNKNOWN
- P1.A3: order certificate 'exact witness'; n = 6; m = 4; witness {'A[1][1]': '5/12', 'A[1][2]': '-1/12', 'A[2][1]': '3/4', 'A[2][2]': '1/4', 'b[1]': '3/4', 'b[2]': '1/4'}
- P1.A3: witness_search {'points_tried': 1, 'bound': 512, 'bound_hit': False, 'found': True}
- P1.L3: route 'exact_witness', box label 'witness'
- P1.L3: statuses pole PASS, axis PASS, r_inf PASS; failed_first None, undecided_before []
- P1.L3: box-wide: pole PASS, axis UNKNOWN, r_inf UNKNOWN
- P1.L3: order certificate 'exact witness'; n = 6; m = 5
- P2.order3: order certificate 'exact witness'; n = 6; m = 4
- P2.A3: route 'exact_witness', box label 'witness'
- P2.A3: statuses pole PASS, axis PASS, r_inf PASS; failed_first None, undecided_before []
- P2.A3: box-wide: pole PASS, axis UNKNOWN, r_inf UNKNOWN
- P2.A3: order certificate 'exact witness'; n = 6; m = 4; witness {'A[1][1]': '5/12', 'A[1][2]': '-1/12', 'A[2][1]': '3/4', 'A[2][2]': '1/4', 'b[1]': '3/4', 'b[2]': '1/4'}
- P2.A3: witness_search {'points_tried': 1, 'bound': 512, 'bound_hit': False, 'found': True}
- P2.L3: route 'exact_witness', box label 'witness'
- P2.L3: statuses pole PASS, axis PASS, r_inf PASS; failed_first None, undecided_before []
- P2.L3: box-wide: pole PASS, axis UNKNOWN, r_inf UNKNOWN
- P2.L3: order certificate 'exact witness'; n = 6; m = 5
- P3.order2: order certificate 'exact witness'; n = 5; m = 2
- P3.A2: route 'exact_witness', box label 'witness'
- P3.A2: statuses pole PASS, axis PASS, r_inf PASS; failed_first None, undecided_before []
- P3.A2: box-wide: pole PASS, axis UNKNOWN, r_inf UNKNOWN
- P3.A2: order certificate 'exact witness'; n = 5; m = 2
- P3.A2: witness_search {'points_tried': 6, 'bound': 512, 'bound_hit': False, 'found': True}
- P3.L2: route 'exact_witness', box label 'witness'
- P3.L2: statuses pole PASS, axis PASS, r_inf PASS; failed_first None, undecided_before []
- P3.L2: box-wide: pole PASS, axis UNKNOWN, r_inf UNKNOWN
- P3.L2: order certificate 'exact witness'; n = 5; m = 3
- P4.order3: order certificate 'Krawczyk'; free ['A[1][1]', 'A[1][2]', 'A[2][1]', 'b[1]'], fixed set ['A[2][2]', 'b[2]']
- P4.A4: route None, box label None
- P4.A4: box-wide: pole PASS, axis UNKNOWN, r_inf FAIL
- P4.A4: witness_search {'points_tried': 512, 'bound': 512, 'bound_hit': True, 'found': False}
- P5.order3: order certificate 'Krawczyk'; free ['A[1][1]', 'A[2][2]', 'b[1]', 'b[2]'], fixed set ['A[2][1]']
- P5.A3: route 'krawczyk', box label 'krawczyk_X'
- P5.A3: statuses pole PASS, axis PASS, r_inf UNKNOWN; failed_first None, undecided_before []
- P5.A3: box-wide: pole PASS, axis UNKNOWN, r_inf FAIL
- P5.A3: order certificate 'Krawczyk'; n = 5; m = 4; free ['A[1][1]', 'A[2][2]', 'b[1]', 'b[2]'], fixed set ['A[2][1]']
- P5.A3: witness_search {'points_tried': 512, 'bound': 512, 'bound_hit': True, 'found': False}
- P5.A3: conditions.axis.g = [['174229769235618023993777473736374864975360712967954150676325752394344467340276000253723196324715809296514579776717503413021369662883235521878529567212881848244503706549710050469305358693801813981817660756368961303080140422808264983005594570718824543223929339928257547603014875866200103599940521576397257416441579465013809035205547435964732567/970323807687943084468112180289064097035553760697935381961907523766281845428985553956799005517904048719054831685706920753857237527571758994652679546900738212002784360013031190968915803519749028015789374496072792969308029283635036160000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000', '174229769235618023993777474168196547678117521023062666567846721147797461357510519916942732259790416423380201631112615425837404950444591779434458192174554910549638122274924894515220195103825159992821174106982400874031556265057616207287101738105740099791370679409195114258520624727699356876148202104091066095731843732865139427105707435964732567/970323807687943084468112180289064097035553760697935381961907523766281845428985553956799005517904048719054831685706920753857237527571758994652679546900738212002784360013031190968915803519749028015789374496072792969308029283635036160000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000']] (the kept E' enclosure over X x {fixed}; the row's 0.1795583782 is the value at CR3)
