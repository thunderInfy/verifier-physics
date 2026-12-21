namespace NumSpec.Edge

private def r405ClosedRows (lo hi : Nat) : Prop :=
  ∀ j : Nat, lo ≤ j → j < hi → row405 5444518 (61449 + 2*j) = true

private theorem r405ClosedChunk (start count : Nat) (ok : chunk405 5444518 start count = true) :
    r405ClosedRows start (start + count) := by
  induction count with
  | zero =>
    intro j lo hi
    exact False.elim (Nat.not_lt_of_ge lo hi)
  | succ count ih =>
    change (row405 5444518 (61449 + 2*(start + count)) && chunk405 5444518 start count) = true at ok
    obtain ⟨last, prev⟩ := Bool.and_eq_true_iff.mp ok
    intro j lo hi
    rcases Nat.eq_or_lt_of_le (Nat.le_of_lt_succ hi) with rfl | lt
    · exact last
    · exact ih prev j lo lt

private theorem r405ClosedJoin {lo hi : Nat} (mid : Nat)
    (left : r405ClosedRows lo mid) (right : r405ClosedRows mid hi) : r405ClosedRows lo hi := by
  intro j lower upper
  exact if h : j < mid then left j lower h else right j (Nat.le_of_not_lt h) upper

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock0 : r405ClosedRows 0 16384 :=
  r405ClosedJoin 8192
    (r405ClosedJoin 4096
      (r405ClosedJoin 2048
        (r405ClosedChunk 0 2048 (by decide +kernel))
        (r405ClosedChunk 2048 2048 (by decide +kernel)))
      (r405ClosedJoin 6144
        (r405ClosedChunk 4096 2048 (by decide +kernel))
        (r405ClosedChunk 6144 2048 (by decide +kernel))))
    (r405ClosedJoin 12288
      (r405ClosedJoin 10240
        (r405ClosedChunk 8192 2048 (by decide +kernel))
        (r405ClosedChunk 10240 2048 (by decide +kernel)))
      (r405ClosedJoin 14336
        (r405ClosedChunk 12288 2048 (by decide +kernel))
        (r405ClosedChunk 14336 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock16384 : r405ClosedRows 16384 32768 :=
  r405ClosedJoin 24576
    (r405ClosedJoin 20480
      (r405ClosedJoin 18432
        (r405ClosedChunk 16384 2048 (by decide +kernel))
        (r405ClosedChunk 18432 2048 (by decide +kernel)))
      (r405ClosedJoin 22528
        (r405ClosedChunk 20480 2048 (by decide +kernel))
        (r405ClosedChunk 22528 2048 (by decide +kernel))))
    (r405ClosedJoin 28672
      (r405ClosedJoin 26624
        (r405ClosedChunk 24576 2048 (by decide +kernel))
        (r405ClosedChunk 26624 2048 (by decide +kernel)))
      (r405ClosedJoin 30720
        (r405ClosedChunk 28672 2048 (by decide +kernel))
        (r405ClosedChunk 30720 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock32768 : r405ClosedRows 32768 49152 :=
  r405ClosedJoin 40960
    (r405ClosedJoin 36864
      (r405ClosedJoin 34816
        (r405ClosedChunk 32768 2048 (by decide +kernel))
        (r405ClosedChunk 34816 2048 (by decide +kernel)))
      (r405ClosedJoin 38912
        (r405ClosedChunk 36864 2048 (by decide +kernel))
        (r405ClosedChunk 38912 2048 (by decide +kernel))))
    (r405ClosedJoin 45056
      (r405ClosedJoin 43008
        (r405ClosedChunk 40960 2048 (by decide +kernel))
        (r405ClosedChunk 43008 2048 (by decide +kernel)))
      (r405ClosedJoin 47104
        (r405ClosedChunk 45056 2048 (by decide +kernel))
        (r405ClosedChunk 47104 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock49152 : r405ClosedRows 49152 65536 :=
  r405ClosedJoin 57344
    (r405ClosedJoin 53248
      (r405ClosedJoin 51200
        (r405ClosedChunk 49152 2048 (by decide +kernel))
        (r405ClosedChunk 51200 2048 (by decide +kernel)))
      (r405ClosedJoin 55296
        (r405ClosedChunk 53248 2048 (by decide +kernel))
        (r405ClosedChunk 55296 2048 (by decide +kernel))))
    (r405ClosedJoin 61440
      (r405ClosedJoin 59392
        (r405ClosedChunk 57344 2048 (by decide +kernel))
        (r405ClosedChunk 59392 2048 (by decide +kernel)))
      (r405ClosedJoin 63488
        (r405ClosedChunk 61440 2048 (by decide +kernel))
        (r405ClosedChunk 63488 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock65536 : r405ClosedRows 65536 81920 :=
  r405ClosedJoin 73728
    (r405ClosedJoin 69632
      (r405ClosedJoin 67584
        (r405ClosedChunk 65536 2048 (by decide +kernel))
        (r405ClosedChunk 67584 2048 (by decide +kernel)))
      (r405ClosedJoin 71680
        (r405ClosedChunk 69632 2048 (by decide +kernel))
        (r405ClosedChunk 71680 2048 (by decide +kernel))))
    (r405ClosedJoin 77824
      (r405ClosedJoin 75776
        (r405ClosedChunk 73728 2048 (by decide +kernel))
        (r405ClosedChunk 75776 2048 (by decide +kernel)))
      (r405ClosedJoin 79872
        (r405ClosedChunk 77824 2048 (by decide +kernel))
        (r405ClosedChunk 79872 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock81920 : r405ClosedRows 81920 98304 :=
  r405ClosedJoin 90112
    (r405ClosedJoin 86016
      (r405ClosedJoin 83968
        (r405ClosedChunk 81920 2048 (by decide +kernel))
        (r405ClosedChunk 83968 2048 (by decide +kernel)))
      (r405ClosedJoin 88064
        (r405ClosedChunk 86016 2048 (by decide +kernel))
        (r405ClosedChunk 88064 2048 (by decide +kernel))))
    (r405ClosedJoin 94208
      (r405ClosedJoin 92160
        (r405ClosedChunk 90112 2048 (by decide +kernel))
        (r405ClosedChunk 92160 2048 (by decide +kernel)))
      (r405ClosedJoin 96256
        (r405ClosedChunk 94208 2048 (by decide +kernel))
        (r405ClosedChunk 96256 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock98304 : r405ClosedRows 98304 114688 :=
  r405ClosedJoin 106496
    (r405ClosedJoin 102400
      (r405ClosedJoin 100352
        (r405ClosedChunk 98304 2048 (by decide +kernel))
        (r405ClosedChunk 100352 2048 (by decide +kernel)))
      (r405ClosedJoin 104448
        (r405ClosedChunk 102400 2048 (by decide +kernel))
        (r405ClosedChunk 104448 2048 (by decide +kernel))))
    (r405ClosedJoin 110592
      (r405ClosedJoin 108544
        (r405ClosedChunk 106496 2048 (by decide +kernel))
        (r405ClosedChunk 108544 2048 (by decide +kernel)))
      (r405ClosedJoin 112640
        (r405ClosedChunk 110592 2048 (by decide +kernel))
        (r405ClosedChunk 112640 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock114688 : r405ClosedRows 114688 131072 :=
  r405ClosedJoin 122880
    (r405ClosedJoin 118784
      (r405ClosedJoin 116736
        (r405ClosedChunk 114688 2048 (by decide +kernel))
        (r405ClosedChunk 116736 2048 (by decide +kernel)))
      (r405ClosedJoin 120832
        (r405ClosedChunk 118784 2048 (by decide +kernel))
        (r405ClosedChunk 120832 2048 (by decide +kernel))))
    (r405ClosedJoin 126976
      (r405ClosedJoin 124928
        (r405ClosedChunk 122880 2048 (by decide +kernel))
        (r405ClosedChunk 124928 2048 (by decide +kernel)))
      (r405ClosedJoin 129024
        (r405ClosedChunk 126976 2048 (by decide +kernel))
        (r405ClosedChunk 129024 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock131072 : r405ClosedRows 131072 147456 :=
  r405ClosedJoin 139264
    (r405ClosedJoin 135168
      (r405ClosedJoin 133120
        (r405ClosedChunk 131072 2048 (by decide +kernel))
        (r405ClosedChunk 133120 2048 (by decide +kernel)))
      (r405ClosedJoin 137216
        (r405ClosedChunk 135168 2048 (by decide +kernel))
        (r405ClosedChunk 137216 2048 (by decide +kernel))))
    (r405ClosedJoin 143360
      (r405ClosedJoin 141312
        (r405ClosedChunk 139264 2048 (by decide +kernel))
        (r405ClosedChunk 141312 2048 (by decide +kernel)))
      (r405ClosedJoin 145408
        (r405ClosedChunk 143360 2048 (by decide +kernel))
        (r405ClosedChunk 145408 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock147456 : r405ClosedRows 147456 163840 :=
  r405ClosedJoin 155648
    (r405ClosedJoin 151552
      (r405ClosedJoin 149504
        (r405ClosedChunk 147456 2048 (by decide +kernel))
        (r405ClosedChunk 149504 2048 (by decide +kernel)))
      (r405ClosedJoin 153600
        (r405ClosedChunk 151552 2048 (by decide +kernel))
        (r405ClosedChunk 153600 2048 (by decide +kernel))))
    (r405ClosedJoin 159744
      (r405ClosedJoin 157696
        (r405ClosedChunk 155648 2048 (by decide +kernel))
        (r405ClosedChunk 157696 2048 (by decide +kernel)))
      (r405ClosedJoin 161792
        (r405ClosedChunk 159744 2048 (by decide +kernel))
        (r405ClosedChunk 161792 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock163840 : r405ClosedRows 163840 180224 :=
  r405ClosedJoin 172032
    (r405ClosedJoin 167936
      (r405ClosedJoin 165888
        (r405ClosedChunk 163840 2048 (by decide +kernel))
        (r405ClosedChunk 165888 2048 (by decide +kernel)))
      (r405ClosedJoin 169984
        (r405ClosedChunk 167936 2048 (by decide +kernel))
        (r405ClosedChunk 169984 2048 (by decide +kernel))))
    (r405ClosedJoin 176128
      (r405ClosedJoin 174080
        (r405ClosedChunk 172032 2048 (by decide +kernel))
        (r405ClosedChunk 174080 2048 (by decide +kernel)))
      (r405ClosedJoin 178176
        (r405ClosedChunk 176128 2048 (by decide +kernel))
        (r405ClosedChunk 178176 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock180224 : r405ClosedRows 180224 196608 :=
  r405ClosedJoin 188416
    (r405ClosedJoin 184320
      (r405ClosedJoin 182272
        (r405ClosedChunk 180224 2048 (by decide +kernel))
        (r405ClosedChunk 182272 2048 (by decide +kernel)))
      (r405ClosedJoin 186368
        (r405ClosedChunk 184320 2048 (by decide +kernel))
        (r405ClosedChunk 186368 2048 (by decide +kernel))))
    (r405ClosedJoin 192512
      (r405ClosedJoin 190464
        (r405ClosedChunk 188416 2048 (by decide +kernel))
        (r405ClosedChunk 190464 2048 (by decide +kernel)))
      (r405ClosedJoin 194560
        (r405ClosedChunk 192512 2048 (by decide +kernel))
        (r405ClosedChunk 194560 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock196608 : r405ClosedRows 196608 212992 :=
  r405ClosedJoin 204800
    (r405ClosedJoin 200704
      (r405ClosedJoin 198656
        (r405ClosedChunk 196608 2048 (by decide +kernel))
        (r405ClosedChunk 198656 2048 (by decide +kernel)))
      (r405ClosedJoin 202752
        (r405ClosedChunk 200704 2048 (by decide +kernel))
        (r405ClosedChunk 202752 2048 (by decide +kernel))))
    (r405ClosedJoin 208896
      (r405ClosedJoin 206848
        (r405ClosedChunk 204800 2048 (by decide +kernel))
        (r405ClosedChunk 206848 2048 (by decide +kernel)))
      (r405ClosedJoin 210944
        (r405ClosedChunk 208896 2048 (by decide +kernel))
        (r405ClosedChunk 210944 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock212992 : r405ClosedRows 212992 229376 :=
  r405ClosedJoin 221184
    (r405ClosedJoin 217088
      (r405ClosedJoin 215040
        (r405ClosedChunk 212992 2048 (by decide +kernel))
        (r405ClosedChunk 215040 2048 (by decide +kernel)))
      (r405ClosedJoin 219136
        (r405ClosedChunk 217088 2048 (by decide +kernel))
        (r405ClosedChunk 219136 2048 (by decide +kernel))))
    (r405ClosedJoin 225280
      (r405ClosedJoin 223232
        (r405ClosedChunk 221184 2048 (by decide +kernel))
        (r405ClosedChunk 223232 2048 (by decide +kernel)))
      (r405ClosedJoin 227328
        (r405ClosedChunk 225280 2048 (by decide +kernel))
        (r405ClosedChunk 227328 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock229376 : r405ClosedRows 229376 245760 :=
  r405ClosedJoin 237568
    (r405ClosedJoin 233472
      (r405ClosedJoin 231424
        (r405ClosedChunk 229376 2048 (by decide +kernel))
        (r405ClosedChunk 231424 2048 (by decide +kernel)))
      (r405ClosedJoin 235520
        (r405ClosedChunk 233472 2048 (by decide +kernel))
        (r405ClosedChunk 235520 2048 (by decide +kernel))))
    (r405ClosedJoin 241664
      (r405ClosedJoin 239616
        (r405ClosedChunk 237568 2048 (by decide +kernel))
        (r405ClosedChunk 239616 2048 (by decide +kernel)))
      (r405ClosedJoin 243712
        (r405ClosedChunk 241664 2048 (by decide +kernel))
        (r405ClosedChunk 243712 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock245760 : r405ClosedRows 245760 262144 :=
  r405ClosedJoin 253952
    (r405ClosedJoin 249856
      (r405ClosedJoin 247808
        (r405ClosedChunk 245760 2048 (by decide +kernel))
        (r405ClosedChunk 247808 2048 (by decide +kernel)))
      (r405ClosedJoin 251904
        (r405ClosedChunk 249856 2048 (by decide +kernel))
        (r405ClosedChunk 251904 2048 (by decide +kernel))))
    (r405ClosedJoin 258048
      (r405ClosedJoin 256000
        (r405ClosedChunk 253952 2048 (by decide +kernel))
        (r405ClosedChunk 256000 2048 (by decide +kernel)))
      (r405ClosedJoin 260096
        (r405ClosedChunk 258048 2048 (by decide +kernel))
        (r405ClosedChunk 260096 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock262144 : r405ClosedRows 262144 278528 :=
  r405ClosedJoin 270336
    (r405ClosedJoin 266240
      (r405ClosedJoin 264192
        (r405ClosedChunk 262144 2048 (by decide +kernel))
        (r405ClosedChunk 264192 2048 (by decide +kernel)))
      (r405ClosedJoin 268288
        (r405ClosedChunk 266240 2048 (by decide +kernel))
        (r405ClosedChunk 268288 2048 (by decide +kernel))))
    (r405ClosedJoin 274432
      (r405ClosedJoin 272384
        (r405ClosedChunk 270336 2048 (by decide +kernel))
        (r405ClosedChunk 272384 2048 (by decide +kernel)))
      (r405ClosedJoin 276480
        (r405ClosedChunk 274432 2048 (by decide +kernel))
        (r405ClosedChunk 276480 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock278528 : r405ClosedRows 278528 294912 :=
  r405ClosedJoin 286720
    (r405ClosedJoin 282624
      (r405ClosedJoin 280576
        (r405ClosedChunk 278528 2048 (by decide +kernel))
        (r405ClosedChunk 280576 2048 (by decide +kernel)))
      (r405ClosedJoin 284672
        (r405ClosedChunk 282624 2048 (by decide +kernel))
        (r405ClosedChunk 284672 2048 (by decide +kernel))))
    (r405ClosedJoin 290816
      (r405ClosedJoin 288768
        (r405ClosedChunk 286720 2048 (by decide +kernel))
        (r405ClosedChunk 288768 2048 (by decide +kernel)))
      (r405ClosedJoin 292864
        (r405ClosedChunk 290816 2048 (by decide +kernel))
        (r405ClosedChunk 292864 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock294912 : r405ClosedRows 294912 311296 :=
  r405ClosedJoin 303104
    (r405ClosedJoin 299008
      (r405ClosedJoin 296960
        (r405ClosedChunk 294912 2048 (by decide +kernel))
        (r405ClosedChunk 296960 2048 (by decide +kernel)))
      (r405ClosedJoin 301056
        (r405ClosedChunk 299008 2048 (by decide +kernel))
        (r405ClosedChunk 301056 2048 (by decide +kernel))))
    (r405ClosedJoin 307200
      (r405ClosedJoin 305152
        (r405ClosedChunk 303104 2048 (by decide +kernel))
        (r405ClosedChunk 305152 2048 (by decide +kernel)))
      (r405ClosedJoin 309248
        (r405ClosedChunk 307200 2048 (by decide +kernel))
        (r405ClosedChunk 309248 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock311296 : r405ClosedRows 311296 327680 :=
  r405ClosedJoin 319488
    (r405ClosedJoin 315392
      (r405ClosedJoin 313344
        (r405ClosedChunk 311296 2048 (by decide +kernel))
        (r405ClosedChunk 313344 2048 (by decide +kernel)))
      (r405ClosedJoin 317440
        (r405ClosedChunk 315392 2048 (by decide +kernel))
        (r405ClosedChunk 317440 2048 (by decide +kernel))))
    (r405ClosedJoin 323584
      (r405ClosedJoin 321536
        (r405ClosedChunk 319488 2048 (by decide +kernel))
        (r405ClosedChunk 321536 2048 (by decide +kernel)))
      (r405ClosedJoin 325632
        (r405ClosedChunk 323584 2048 (by decide +kernel))
        (r405ClosedChunk 325632 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock327680 : r405ClosedRows 327680 344064 :=
  r405ClosedJoin 335872
    (r405ClosedJoin 331776
      (r405ClosedJoin 329728
        (r405ClosedChunk 327680 2048 (by decide +kernel))
        (r405ClosedChunk 329728 2048 (by decide +kernel)))
      (r405ClosedJoin 333824
        (r405ClosedChunk 331776 2048 (by decide +kernel))
        (r405ClosedChunk 333824 2048 (by decide +kernel))))
    (r405ClosedJoin 339968
      (r405ClosedJoin 337920
        (r405ClosedChunk 335872 2048 (by decide +kernel))
        (r405ClosedChunk 337920 2048 (by decide +kernel)))
      (r405ClosedJoin 342016
        (r405ClosedChunk 339968 2048 (by decide +kernel))
        (r405ClosedChunk 342016 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock344064 : r405ClosedRows 344064 360448 :=
  r405ClosedJoin 352256
    (r405ClosedJoin 348160
      (r405ClosedJoin 346112
        (r405ClosedChunk 344064 2048 (by decide +kernel))
        (r405ClosedChunk 346112 2048 (by decide +kernel)))
      (r405ClosedJoin 350208
        (r405ClosedChunk 348160 2048 (by decide +kernel))
        (r405ClosedChunk 350208 2048 (by decide +kernel))))
    (r405ClosedJoin 356352
      (r405ClosedJoin 354304
        (r405ClosedChunk 352256 2048 (by decide +kernel))
        (r405ClosedChunk 354304 2048 (by decide +kernel)))
      (r405ClosedJoin 358400
        (r405ClosedChunk 356352 2048 (by decide +kernel))
        (r405ClosedChunk 358400 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock360448 : r405ClosedRows 360448 376832 :=
  r405ClosedJoin 368640
    (r405ClosedJoin 364544
      (r405ClosedJoin 362496
        (r405ClosedChunk 360448 2048 (by decide +kernel))
        (r405ClosedChunk 362496 2048 (by decide +kernel)))
      (r405ClosedJoin 366592
        (r405ClosedChunk 364544 2048 (by decide +kernel))
        (r405ClosedChunk 366592 2048 (by decide +kernel))))
    (r405ClosedJoin 372736
      (r405ClosedJoin 370688
        (r405ClosedChunk 368640 2048 (by decide +kernel))
        (r405ClosedChunk 370688 2048 (by decide +kernel)))
      (r405ClosedJoin 374784
        (r405ClosedChunk 372736 2048 (by decide +kernel))
        (r405ClosedChunk 374784 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock376832 : r405ClosedRows 376832 393216 :=
  r405ClosedJoin 385024
    (r405ClosedJoin 380928
      (r405ClosedJoin 378880
        (r405ClosedChunk 376832 2048 (by decide +kernel))
        (r405ClosedChunk 378880 2048 (by decide +kernel)))
      (r405ClosedJoin 382976
        (r405ClosedChunk 380928 2048 (by decide +kernel))
        (r405ClosedChunk 382976 2048 (by decide +kernel))))
    (r405ClosedJoin 389120
      (r405ClosedJoin 387072
        (r405ClosedChunk 385024 2048 (by decide +kernel))
        (r405ClosedChunk 387072 2048 (by decide +kernel)))
      (r405ClosedJoin 391168
        (r405ClosedChunk 389120 2048 (by decide +kernel))
        (r405ClosedChunk 391168 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock393216 : r405ClosedRows 393216 409600 :=
  r405ClosedJoin 401408
    (r405ClosedJoin 397312
      (r405ClosedJoin 395264
        (r405ClosedChunk 393216 2048 (by decide +kernel))
        (r405ClosedChunk 395264 2048 (by decide +kernel)))
      (r405ClosedJoin 399360
        (r405ClosedChunk 397312 2048 (by decide +kernel))
        (r405ClosedChunk 399360 2048 (by decide +kernel))))
    (r405ClosedJoin 405504
      (r405ClosedJoin 403456
        (r405ClosedChunk 401408 2048 (by decide +kernel))
        (r405ClosedChunk 403456 2048 (by decide +kernel)))
      (r405ClosedJoin 407552
        (r405ClosedChunk 405504 2048 (by decide +kernel))
        (r405ClosedChunk 407552 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock409600 : r405ClosedRows 409600 425984 :=
  r405ClosedJoin 417792
    (r405ClosedJoin 413696
      (r405ClosedJoin 411648
        (r405ClosedChunk 409600 2048 (by decide +kernel))
        (r405ClosedChunk 411648 2048 (by decide +kernel)))
      (r405ClosedJoin 415744
        (r405ClosedChunk 413696 2048 (by decide +kernel))
        (r405ClosedChunk 415744 2048 (by decide +kernel))))
    (r405ClosedJoin 421888
      (r405ClosedJoin 419840
        (r405ClosedChunk 417792 2048 (by decide +kernel))
        (r405ClosedChunk 419840 2048 (by decide +kernel)))
      (r405ClosedJoin 423936
        (r405ClosedChunk 421888 2048 (by decide +kernel))
        (r405ClosedChunk 423936 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock425984 : r405ClosedRows 425984 442368 :=
  r405ClosedJoin 434176
    (r405ClosedJoin 430080
      (r405ClosedJoin 428032
        (r405ClosedChunk 425984 2048 (by decide +kernel))
        (r405ClosedChunk 428032 2048 (by decide +kernel)))
      (r405ClosedJoin 432128
        (r405ClosedChunk 430080 2048 (by decide +kernel))
        (r405ClosedChunk 432128 2048 (by decide +kernel))))
    (r405ClosedJoin 438272
      (r405ClosedJoin 436224
        (r405ClosedChunk 434176 2048 (by decide +kernel))
        (r405ClosedChunk 436224 2048 (by decide +kernel)))
      (r405ClosedJoin 440320
        (r405ClosedChunk 438272 2048 (by decide +kernel))
        (r405ClosedChunk 440320 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock442368 : r405ClosedRows 442368 458752 :=
  r405ClosedJoin 450560
    (r405ClosedJoin 446464
      (r405ClosedJoin 444416
        (r405ClosedChunk 442368 2048 (by decide +kernel))
        (r405ClosedChunk 444416 2048 (by decide +kernel)))
      (r405ClosedJoin 448512
        (r405ClosedChunk 446464 2048 (by decide +kernel))
        (r405ClosedChunk 448512 2048 (by decide +kernel))))
    (r405ClosedJoin 454656
      (r405ClosedJoin 452608
        (r405ClosedChunk 450560 2048 (by decide +kernel))
        (r405ClosedChunk 452608 2048 (by decide +kernel)))
      (r405ClosedJoin 456704
        (r405ClosedChunk 454656 2048 (by decide +kernel))
        (r405ClosedChunk 456704 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock458752 : r405ClosedRows 458752 475136 :=
  r405ClosedJoin 466944
    (r405ClosedJoin 462848
      (r405ClosedJoin 460800
        (r405ClosedChunk 458752 2048 (by decide +kernel))
        (r405ClosedChunk 460800 2048 (by decide +kernel)))
      (r405ClosedJoin 464896
        (r405ClosedChunk 462848 2048 (by decide +kernel))
        (r405ClosedChunk 464896 2048 (by decide +kernel))))
    (r405ClosedJoin 471040
      (r405ClosedJoin 468992
        (r405ClosedChunk 466944 2048 (by decide +kernel))
        (r405ClosedChunk 468992 2048 (by decide +kernel)))
      (r405ClosedJoin 473088
        (r405ClosedChunk 471040 2048 (by decide +kernel))
        (r405ClosedChunk 473088 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock475136 : r405ClosedRows 475136 491520 :=
  r405ClosedJoin 483328
    (r405ClosedJoin 479232
      (r405ClosedJoin 477184
        (r405ClosedChunk 475136 2048 (by decide +kernel))
        (r405ClosedChunk 477184 2048 (by decide +kernel)))
      (r405ClosedJoin 481280
        (r405ClosedChunk 479232 2048 (by decide +kernel))
        (r405ClosedChunk 481280 2048 (by decide +kernel))))
    (r405ClosedJoin 487424
      (r405ClosedJoin 485376
        (r405ClosedChunk 483328 2048 (by decide +kernel))
        (r405ClosedChunk 485376 2048 (by decide +kernel)))
      (r405ClosedJoin 489472
        (r405ClosedChunk 487424 2048 (by decide +kernel))
        (r405ClosedChunk 489472 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock491520 : r405ClosedRows 491520 507904 :=
  r405ClosedJoin 499712
    (r405ClosedJoin 495616
      (r405ClosedJoin 493568
        (r405ClosedChunk 491520 2048 (by decide +kernel))
        (r405ClosedChunk 493568 2048 (by decide +kernel)))
      (r405ClosedJoin 497664
        (r405ClosedChunk 495616 2048 (by decide +kernel))
        (r405ClosedChunk 497664 2048 (by decide +kernel))))
    (r405ClosedJoin 503808
      (r405ClosedJoin 501760
        (r405ClosedChunk 499712 2048 (by decide +kernel))
        (r405ClosedChunk 501760 2048 (by decide +kernel)))
      (r405ClosedJoin 505856
        (r405ClosedChunk 503808 2048 (by decide +kernel))
        (r405ClosedChunk 505856 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock507904 : r405ClosedRows 507904 524288 :=
  r405ClosedJoin 516096
    (r405ClosedJoin 512000
      (r405ClosedJoin 509952
        (r405ClosedChunk 507904 2048 (by decide +kernel))
        (r405ClosedChunk 509952 2048 (by decide +kernel)))
      (r405ClosedJoin 514048
        (r405ClosedChunk 512000 2048 (by decide +kernel))
        (r405ClosedChunk 514048 2048 (by decide +kernel))))
    (r405ClosedJoin 520192
      (r405ClosedJoin 518144
        (r405ClosedChunk 516096 2048 (by decide +kernel))
        (r405ClosedChunk 518144 2048 (by decide +kernel)))
      (r405ClosedJoin 522240
        (r405ClosedChunk 520192 2048 (by decide +kernel))
        (r405ClosedChunk 522240 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock524288 : r405ClosedRows 524288 540672 :=
  r405ClosedJoin 532480
    (r405ClosedJoin 528384
      (r405ClosedJoin 526336
        (r405ClosedChunk 524288 2048 (by decide +kernel))
        (r405ClosedChunk 526336 2048 (by decide +kernel)))
      (r405ClosedJoin 530432
        (r405ClosedChunk 528384 2048 (by decide +kernel))
        (r405ClosedChunk 530432 2048 (by decide +kernel))))
    (r405ClosedJoin 536576
      (r405ClosedJoin 534528
        (r405ClosedChunk 532480 2048 (by decide +kernel))
        (r405ClosedChunk 534528 2048 (by decide +kernel)))
      (r405ClosedJoin 538624
        (r405ClosedChunk 536576 2048 (by decide +kernel))
        (r405ClosedChunk 538624 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock540672 : r405ClosedRows 540672 557056 :=
  r405ClosedJoin 548864
    (r405ClosedJoin 544768
      (r405ClosedJoin 542720
        (r405ClosedChunk 540672 2048 (by decide +kernel))
        (r405ClosedChunk 542720 2048 (by decide +kernel)))
      (r405ClosedJoin 546816
        (r405ClosedChunk 544768 2048 (by decide +kernel))
        (r405ClosedChunk 546816 2048 (by decide +kernel))))
    (r405ClosedJoin 552960
      (r405ClosedJoin 550912
        (r405ClosedChunk 548864 2048 (by decide +kernel))
        (r405ClosedChunk 550912 2048 (by decide +kernel)))
      (r405ClosedJoin 555008
        (r405ClosedChunk 552960 2048 (by decide +kernel))
        (r405ClosedChunk 555008 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock557056 : r405ClosedRows 557056 573440 :=
  r405ClosedJoin 565248
    (r405ClosedJoin 561152
      (r405ClosedJoin 559104
        (r405ClosedChunk 557056 2048 (by decide +kernel))
        (r405ClosedChunk 559104 2048 (by decide +kernel)))
      (r405ClosedJoin 563200
        (r405ClosedChunk 561152 2048 (by decide +kernel))
        (r405ClosedChunk 563200 2048 (by decide +kernel))))
    (r405ClosedJoin 569344
      (r405ClosedJoin 567296
        (r405ClosedChunk 565248 2048 (by decide +kernel))
        (r405ClosedChunk 567296 2048 (by decide +kernel)))
      (r405ClosedJoin 571392
        (r405ClosedChunk 569344 2048 (by decide +kernel))
        (r405ClosedChunk 571392 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock573440 : r405ClosedRows 573440 589824 :=
  r405ClosedJoin 581632
    (r405ClosedJoin 577536
      (r405ClosedJoin 575488
        (r405ClosedChunk 573440 2048 (by decide +kernel))
        (r405ClosedChunk 575488 2048 (by decide +kernel)))
      (r405ClosedJoin 579584
        (r405ClosedChunk 577536 2048 (by decide +kernel))
        (r405ClosedChunk 579584 2048 (by decide +kernel))))
    (r405ClosedJoin 585728
      (r405ClosedJoin 583680
        (r405ClosedChunk 581632 2048 (by decide +kernel))
        (r405ClosedChunk 583680 2048 (by decide +kernel)))
      (r405ClosedJoin 587776
        (r405ClosedChunk 585728 2048 (by decide +kernel))
        (r405ClosedChunk 587776 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock589824 : r405ClosedRows 589824 606208 :=
  r405ClosedJoin 598016
    (r405ClosedJoin 593920
      (r405ClosedJoin 591872
        (r405ClosedChunk 589824 2048 (by decide +kernel))
        (r405ClosedChunk 591872 2048 (by decide +kernel)))
      (r405ClosedJoin 595968
        (r405ClosedChunk 593920 2048 (by decide +kernel))
        (r405ClosedChunk 595968 2048 (by decide +kernel))))
    (r405ClosedJoin 602112
      (r405ClosedJoin 600064
        (r405ClosedChunk 598016 2048 (by decide +kernel))
        (r405ClosedChunk 600064 2048 (by decide +kernel)))
      (r405ClosedJoin 604160
        (r405ClosedChunk 602112 2048 (by decide +kernel))
        (r405ClosedChunk 604160 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock606208 : r405ClosedRows 606208 622592 :=
  r405ClosedJoin 614400
    (r405ClosedJoin 610304
      (r405ClosedJoin 608256
        (r405ClosedChunk 606208 2048 (by decide +kernel))
        (r405ClosedChunk 608256 2048 (by decide +kernel)))
      (r405ClosedJoin 612352
        (r405ClosedChunk 610304 2048 (by decide +kernel))
        (r405ClosedChunk 612352 2048 (by decide +kernel))))
    (r405ClosedJoin 618496
      (r405ClosedJoin 616448
        (r405ClosedChunk 614400 2048 (by decide +kernel))
        (r405ClosedChunk 616448 2048 (by decide +kernel)))
      (r405ClosedJoin 620544
        (r405ClosedChunk 618496 2048 (by decide +kernel))
        (r405ClosedChunk 620544 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock622592 : r405ClosedRows 622592 638976 :=
  r405ClosedJoin 630784
    (r405ClosedJoin 626688
      (r405ClosedJoin 624640
        (r405ClosedChunk 622592 2048 (by decide +kernel))
        (r405ClosedChunk 624640 2048 (by decide +kernel)))
      (r405ClosedJoin 628736
        (r405ClosedChunk 626688 2048 (by decide +kernel))
        (r405ClosedChunk 628736 2048 (by decide +kernel))))
    (r405ClosedJoin 634880
      (r405ClosedJoin 632832
        (r405ClosedChunk 630784 2048 (by decide +kernel))
        (r405ClosedChunk 632832 2048 (by decide +kernel)))
      (r405ClosedJoin 636928
        (r405ClosedChunk 634880 2048 (by decide +kernel))
        (r405ClosedChunk 636928 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock638976 : r405ClosedRows 638976 655360 :=
  r405ClosedJoin 647168
    (r405ClosedJoin 643072
      (r405ClosedJoin 641024
        (r405ClosedChunk 638976 2048 (by decide +kernel))
        (r405ClosedChunk 641024 2048 (by decide +kernel)))
      (r405ClosedJoin 645120
        (r405ClosedChunk 643072 2048 (by decide +kernel))
        (r405ClosedChunk 645120 2048 (by decide +kernel))))
    (r405ClosedJoin 651264
      (r405ClosedJoin 649216
        (r405ClosedChunk 647168 2048 (by decide +kernel))
        (r405ClosedChunk 649216 2048 (by decide +kernel)))
      (r405ClosedJoin 653312
        (r405ClosedChunk 651264 2048 (by decide +kernel))
        (r405ClosedChunk 653312 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock655360 : r405ClosedRows 655360 671744 :=
  r405ClosedJoin 663552
    (r405ClosedJoin 659456
      (r405ClosedJoin 657408
        (r405ClosedChunk 655360 2048 (by decide +kernel))
        (r405ClosedChunk 657408 2048 (by decide +kernel)))
      (r405ClosedJoin 661504
        (r405ClosedChunk 659456 2048 (by decide +kernel))
        (r405ClosedChunk 661504 2048 (by decide +kernel))))
    (r405ClosedJoin 667648
      (r405ClosedJoin 665600
        (r405ClosedChunk 663552 2048 (by decide +kernel))
        (r405ClosedChunk 665600 2048 (by decide +kernel)))
      (r405ClosedJoin 669696
        (r405ClosedChunk 667648 2048 (by decide +kernel))
        (r405ClosedChunk 669696 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock671744 : r405ClosedRows 671744 688128 :=
  r405ClosedJoin 679936
    (r405ClosedJoin 675840
      (r405ClosedJoin 673792
        (r405ClosedChunk 671744 2048 (by decide +kernel))
        (r405ClosedChunk 673792 2048 (by decide +kernel)))
      (r405ClosedJoin 677888
        (r405ClosedChunk 675840 2048 (by decide +kernel))
        (r405ClosedChunk 677888 2048 (by decide +kernel))))
    (r405ClosedJoin 684032
      (r405ClosedJoin 681984
        (r405ClosedChunk 679936 2048 (by decide +kernel))
        (r405ClosedChunk 681984 2048 (by decide +kernel)))
      (r405ClosedJoin 686080
        (r405ClosedChunk 684032 2048 (by decide +kernel))
        (r405ClosedChunk 686080 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock688128 : r405ClosedRows 688128 704512 :=
  r405ClosedJoin 696320
    (r405ClosedJoin 692224
      (r405ClosedJoin 690176
        (r405ClosedChunk 688128 2048 (by decide +kernel))
        (r405ClosedChunk 690176 2048 (by decide +kernel)))
      (r405ClosedJoin 694272
        (r405ClosedChunk 692224 2048 (by decide +kernel))
        (r405ClosedChunk 694272 2048 (by decide +kernel))))
    (r405ClosedJoin 700416
      (r405ClosedJoin 698368
        (r405ClosedChunk 696320 2048 (by decide +kernel))
        (r405ClosedChunk 698368 2048 (by decide +kernel)))
      (r405ClosedJoin 702464
        (r405ClosedChunk 700416 2048 (by decide +kernel))
        (r405ClosedChunk 702464 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock704512 : r405ClosedRows 704512 720896 :=
  r405ClosedJoin 712704
    (r405ClosedJoin 708608
      (r405ClosedJoin 706560
        (r405ClosedChunk 704512 2048 (by decide +kernel))
        (r405ClosedChunk 706560 2048 (by decide +kernel)))
      (r405ClosedJoin 710656
        (r405ClosedChunk 708608 2048 (by decide +kernel))
        (r405ClosedChunk 710656 2048 (by decide +kernel))))
    (r405ClosedJoin 716800
      (r405ClosedJoin 714752
        (r405ClosedChunk 712704 2048 (by decide +kernel))
        (r405ClosedChunk 714752 2048 (by decide +kernel)))
      (r405ClosedJoin 718848
        (r405ClosedChunk 716800 2048 (by decide +kernel))
        (r405ClosedChunk 718848 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock720896 : r405ClosedRows 720896 737280 :=
  r405ClosedJoin 729088
    (r405ClosedJoin 724992
      (r405ClosedJoin 722944
        (r405ClosedChunk 720896 2048 (by decide +kernel))
        (r405ClosedChunk 722944 2048 (by decide +kernel)))
      (r405ClosedJoin 727040
        (r405ClosedChunk 724992 2048 (by decide +kernel))
        (r405ClosedChunk 727040 2048 (by decide +kernel))))
    (r405ClosedJoin 733184
      (r405ClosedJoin 731136
        (r405ClosedChunk 729088 2048 (by decide +kernel))
        (r405ClosedChunk 731136 2048 (by decide +kernel)))
      (r405ClosedJoin 735232
        (r405ClosedChunk 733184 2048 (by decide +kernel))
        (r405ClosedChunk 735232 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock737280 : r405ClosedRows 737280 753664 :=
  r405ClosedJoin 745472
    (r405ClosedJoin 741376
      (r405ClosedJoin 739328
        (r405ClosedChunk 737280 2048 (by decide +kernel))
        (r405ClosedChunk 739328 2048 (by decide +kernel)))
      (r405ClosedJoin 743424
        (r405ClosedChunk 741376 2048 (by decide +kernel))
        (r405ClosedChunk 743424 2048 (by decide +kernel))))
    (r405ClosedJoin 749568
      (r405ClosedJoin 747520
        (r405ClosedChunk 745472 2048 (by decide +kernel))
        (r405ClosedChunk 747520 2048 (by decide +kernel)))
      (r405ClosedJoin 751616
        (r405ClosedChunk 749568 2048 (by decide +kernel))
        (r405ClosedChunk 751616 2048 (by decide +kernel))))

set_option maxRecDepth 16384 in
set_option maxHeartbeats 4000000 in
private theorem r405ClosedBlock753664 : r405ClosedRows 753664 769276 :=
  r405ClosedJoin 761856
    (r405ClosedJoin 757760
      (r405ClosedJoin 755712
        (r405ClosedChunk 753664 2048 (by decide +kernel))
        (r405ClosedChunk 755712 2048 (by decide +kernel)))
      (r405ClosedJoin 759808
        (r405ClosedChunk 757760 2048 (by decide +kernel))
        (r405ClosedChunk 759808 2048 (by decide +kernel))))
    (r405ClosedJoin 765952
      (r405ClosedJoin 763904
        (r405ClosedChunk 761856 2048 (by decide +kernel))
        (r405ClosedChunk 763904 2048 (by decide +kernel)))
      (r405ClosedJoin 768000
        (r405ClosedChunk 765952 2048 (by decide +kernel))
        (r405ClosedChunk 768000 1276 (by decide +kernel))))

theorem compactDyadic_405_rows {j : Nat} (hj : j < 769276) :
    row405 5444518 (61449 + 2*j) = true := by
  have rows : r405ClosedRows 0 769276 :=
    r405ClosedJoin 376832
      (r405ClosedJoin 180224
        (r405ClosedJoin 81920
          (r405ClosedJoin 32768
            (r405ClosedJoin 16384 r405ClosedBlock0 r405ClosedBlock16384)
            (r405ClosedJoin 49152
              (r405ClosedBlock32768)
              (r405ClosedJoin 65536 r405ClosedBlock49152 r405ClosedBlock65536)))
          (r405ClosedJoin 131072
            (r405ClosedJoin 98304
              (r405ClosedBlock81920)
              (r405ClosedJoin 114688 r405ClosedBlock98304 r405ClosedBlock114688))
            (r405ClosedJoin 147456
              (r405ClosedBlock131072)
              (r405ClosedJoin 163840 r405ClosedBlock147456 r405ClosedBlock163840))))
        (r405ClosedJoin 278528
          (r405ClosedJoin 229376
            (r405ClosedJoin 196608
              (r405ClosedBlock180224)
              (r405ClosedJoin 212992 r405ClosedBlock196608 r405ClosedBlock212992))
            (r405ClosedJoin 245760
              (r405ClosedBlock229376)
              (r405ClosedJoin 262144 r405ClosedBlock245760 r405ClosedBlock262144)))
          (r405ClosedJoin 327680
            (r405ClosedJoin 294912
              (r405ClosedBlock278528)
              (r405ClosedJoin 311296 r405ClosedBlock294912 r405ClosedBlock311296))
            (r405ClosedJoin 344064
              (r405ClosedBlock327680)
              (r405ClosedJoin 360448 r405ClosedBlock344064 r405ClosedBlock360448)))))
      (r405ClosedJoin 573440
        (r405ClosedJoin 475136
          (r405ClosedJoin 425984
            (r405ClosedJoin 393216
              (r405ClosedBlock376832)
              (r405ClosedJoin 409600 r405ClosedBlock393216 r405ClosedBlock409600))
            (r405ClosedJoin 442368
              (r405ClosedBlock425984)
              (r405ClosedJoin 458752 r405ClosedBlock442368 r405ClosedBlock458752)))
          (r405ClosedJoin 524288
            (r405ClosedJoin 491520
              (r405ClosedBlock475136)
              (r405ClosedJoin 507904 r405ClosedBlock491520 r405ClosedBlock507904))
            (r405ClosedJoin 540672
              (r405ClosedBlock524288)
              (r405ClosedJoin 557056 r405ClosedBlock540672 r405ClosedBlock557056))))
        (r405ClosedJoin 671744
          (r405ClosedJoin 622592
            (r405ClosedJoin 589824
              (r405ClosedBlock573440)
              (r405ClosedJoin 606208 r405ClosedBlock589824 r405ClosedBlock606208))
            (r405ClosedJoin 638976
              (r405ClosedBlock622592)
              (r405ClosedJoin 655360 r405ClosedBlock638976 r405ClosedBlock655360)))
          (r405ClosedJoin 720896
            (r405ClosedJoin 688128
              (r405ClosedBlock671744)
              (r405ClosedJoin 704512 r405ClosedBlock688128 r405ClosedBlock704512))
            (r405ClosedJoin 737280
              (r405ClosedBlock720896)
              (r405ClosedJoin 753664 r405ClosedBlock737280 r405ClosedBlock753664)))))
  exact rows j (Nat.zero_le j) hj

end NumSpec.Edge
