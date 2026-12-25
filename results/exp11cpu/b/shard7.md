The run finished (DONE) and both output files are below.

Note: the first attempt OOM-killed on a 7 GB machine, and the machine rebooted twice during the run; I moved to a larger box and added per-sample checkpoint/resume to `e2e.py`, which is why `log.txt` contains the near-context block twice.

`out/log.txt`:
```
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 7] t=700s nlook=4 n=7668 FULL:0 ISO:0 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:1 | FULL=93.2s ISO_encode=84.0s ISO=1.3s RAND1K=276.6s SR_BOUND@0.5=118.9s SR_CB@0.5=125.5s
[near 15] t=2532s nlook=4 n=7747 FULL:1 TRUE:1 ISO:0 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=87.6s ISO_encode=86.7s TRUE=1128.0s ISO=1.3s RAND1K=277.2s SR_BOUND@0.5=123.0s SR_CB@0.5=128.9s
[near 23] t=3221s nlook=4 n=7555 FULL:1 ISO:1 RAND1K:1 SR_BOUND@0.5:1 SR_CB@0.5:1 | FULL=83.5s ISO_encode=86.5s ISO=1.3s RAND1K=277.4s SR_BOUND@0.5=116.9s SR_CB@0.5=122.7s
[near 31] t=3922s nlook=4 n=7743 FULL:1 ISO:0 RAND1K:0 SR_BOUND@0.5:0 SR_CB@0.5:1 | FULL=84.9s ISO_encode=86.9s ISO=1.2s RAND1K=278.4s SR_BOUND@0.5=121.1s SR_CB@0.5=128.5s
[near 39] t=5725s nlook=4 n=7758 FULL:0 TRUE:0 ISO:0 RAND1K:0 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=85.9s ISO_encode=89.1s TRUE=1097.7s ISO=1.2s RAND1K=278.2s SR_BOUND@0.5=121.0s SR_CB@0.5=129.7s
[near 47] t=6413s nlook=4 n=7596 FULL:0 ISO:0 RAND1K:1 SR_BOUND@0.5:1 SR_CB@0.5:1 | FULL=83.8s ISO_encode=87.2s ISO=1.3s RAND1K=276.1s SR_BOUND@0.5=116.3s SR_CB@0.5=122.8s
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.50 lp=-2.08
   ISO                      acc=0.17 lp=-4.59
   RAND1K                   acc=0.67 lp=-2.40
   SR_BOUND@0.5             acc=0.33 lp=-3.17
   SR_CB@0.5                acc=0.67 lp=-2.18
   TRUE                     acc=0.50 lp=-2.91
   timing FULL                 86.48s/sample
   timing ISO                  1.27s/sample
   timing ISO_encode           86.71s/sample
   timing RAND1K               277.31s/sample
   timing SR_BOUND@0.5         119.52s/sample
   timing SR_CB@0.5            126.36s/sample
   timing TRUE                 1112.85s/sample
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 7] t=700s nlook=4 n=7668 FULL:0 ISO:0 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:1 | FULL=93.2s ISO_encode=84.0s ISO=1.3s RAND1K=276.6s SR_BOUND@0.5=118.9s SR_CB@0.5=125.5s
[near 15] t=2532s nlook=4 n=7747 FULL:1 TRUE:1 ISO:0 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=87.6s ISO_encode=86.7s TRUE=1128.0s ISO=1.3s RAND1K=277.2s SR_BOUND@0.5=123.0s SR_CB@0.5=128.9s
[near 23] t=3221s nlook=4 n=7555 FULL:1 ISO:1 RAND1K:1 SR_BOUND@0.5:1 SR_CB@0.5:1 | FULL=83.5s ISO_encode=86.5s ISO=1.3s RAND1K=277.4s SR_BOUND@0.5=116.9s SR_CB@0.5=122.7s
[near 31] t=3922s nlook=4 n=7743 FULL:1 ISO:0 RAND1K:0 SR_BOUND@0.5:0 SR_CB@0.5:1 | FULL=84.9s ISO_encode=86.9s ISO=1.2s RAND1K=278.4s SR_BOUND@0.5=121.1s SR_CB@0.5=128.5s
[near 39] t=5725s nlook=4 n=7758 FULL:0 TRUE:0 ISO:0 RAND1K:0 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=85.9s ISO_encode=89.1s TRUE=1097.7s ISO=1.2s RAND1K=278.2s SR_BOUND@0.5=121.0s SR_CB@0.5=129.7s
[near 47] t=6413s nlook=4 n=7596 FULL:0 ISO:0 RAND1K:1 SR_BOUND@0.5:1 SR_CB@0.5:1 | FULL=83.8s ISO_encode=87.2s ISO=1.3s RAND1K=276.1s SR_BOUND@0.5=116.3s SR_CB@0.5=122.8s
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.50 lp=-2.08
   ISO                      acc=0.17 lp=-4.59
   RAND1K                   acc=0.67 lp=-2.40
   SR_BOUND@0.5             acc=0.33 lp=-3.17
   SR_CB@0.5                acc=0.67 lp=-2.18
   TRUE                     acc=0.50 lp=-2.91
   timing FULL                 86.48s/sample
   timing ISO                  1.27s/sample
   timing ISO_encode           86.71s/sample
   timing RAND1K               277.31s/sample
   timing SR_BOUND@0.5         119.52s/sample
   timing SR_CB@0.5            126.36s/sample
   timing TRUE                 1112.85s/sample
[clean 7] t=701s nlook=0 n=7625 FULL:1 ISO:0 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=93.9s ISO_encode=88.8s ISO=1.3s RAND1K=274.0s SR_BOUND@0.5=117.7s SR_CB@0.5=124.9s
[clean 15] t=2477s nlook=0 n=7673 FULL:1 TRUE:1 ISO:0 RAND1K:0 SR_BOUND@0.5:0 SR_CB@0.5:1 | FULL=84.6s ISO_encode=85.6s TRUE=1079.3s ISO=1.3s RAND1K=279.7s SR_BOUND@0.5=118.1s SR_CB@0.5=127.3s
[clean 23] t=3170s nlook=0 n=7623 FULL:1 ISO:1 RAND1K:1 SR_BOUND@0.5:1 SR_CB@0.5:1 | FULL=84.0s ISO_encode=88.6s ISO=1.2s RAND1K=277.8s SR_BOUND@0.5=117.5s SR_CB@0.5=124.0s
[clean 31] t=3869s nlook=0 n=7693 FULL:1 ISO:1 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=84.9s ISO_encode=84.2s ISO=1.2s RAND1K=279.0s SR_BOUND@0.5=120.8s SR_CB@0.5=129.0s
--- Qwen/Qwen2.5-1.5B-Instruct clean L=8000 n=4 mean_lookalikes=0.0
   FULL                     acc=1.00 lp=-0.00
   ISO                      acc=0.50 lp=-3.17
   RAND1K                   acc=0.75 lp=-1.93
   SR_BOUND@0.5             acc=0.25 lp=-5.41
   SR_CB@0.5                acc=0.50 lp=-4.38
   TRUE                     acc=1.00 lp=-0.00
   timing FULL                 86.87s/sample
   timing ISO                  1.24s/sample
   timing ISO_encode           86.80s/sample
   timing RAND1K               277.62s/sample
   timing SR_BOUND@0.5         118.52s/sample
   timing SR_CB@0.5            126.29s/sample
   timing TRUE                 1079.30s/sample
DONE
```

`out/e2e.json`:
```
{"Qwen/Qwen2.5-1.5B-Instruct": {"near": {"agg": {"FULL": {"acc": 0.5, "lp": -2.0794873532528677, "n": 6}, "ISO": {"acc": 0.16666666666666666, "lp": -4.585759143034617, "n": 6}, "RAND1K": {"acc": 0.6666666666666666, "lp": -2.4038126866022744, "n": 6}, "SR_BOUND@0.5": {"acc": 0.3333333333333333, "lp": -3.1680430360138416, "n": 6}, "SR_CB@0.5": {"acc": 0.6666666666666666, "lp": -2.1823626589030027, "n": 6}, "TRUE": {"acc": 0.5, "lp": -2.9118720293045044, "n": 2}}, "rows": [{"FULL": [-3.0592005252838135, 0], "nlook": 4, "n": 7668, "seed": 5007, "i": 7, "timing": {"FULL": 93.2323579788208, "ISO_encode": 83.96052646636963, "ISO": 1.2642958164215088, "RAND1K": 276.5903687477112, "SR_BOUND@0.5": 118.85638332366943, "SR_CB@0.5": 125.52243423461914}, "ISO": [-4.300373077392578, 0], "RAND1K": [-1.0011788606643677, 1], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-3.628765821456909, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.2886785864830017, 1]}, {"FULL": [-1.300673007965088, 1], "nlook": 4, "n": 7747, "seed": 5015, "i": 15, "timing": {"FULL": 87.58338522911072, "ISO_encode": 86.66719961166382, "TRUE": 1127.9913265705109, "ISO": 1.3013076782226562, "RAND1K": 277.20809388160706, "SR_BOUND@0.5": 122.9770758152008, "SR_CB@0.5": 128.87642550468445}, "TRUE": [-1.300685167312622, 1], "ISO": [-6.756326675415039, 0], "RAND1K": [-1.0895071029663086, 1], "SR_BOUND@0.5_frac": 0.5000645411126888, "SR_BOUND@0.5": [-5.748568058013916, 0], "SR_CB@0.5_frac": 0.5000645411126888, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-6.075392246246338, 0]}, {"FULL": [-0.10630768537521362, 1], "nlook": 4, "n": 7555, "seed": 5023, "i": 23, "timing": {"FULL": 83.50567436218262, "ISO_encode": 86.47140574455261, "ISO": 1.282958745956421, "RAND1K": 277.39334201812744, "SR_BOUND@0.5": 116.85519003868103, "SR_CB@0.5": 122.6692156791687}, "ISO": [-0.7593706846237183, 1], "RAND1K": [-0.5079883337020874, 1], "SR_BOUND@0.5_frac": 0.500066181336863, "SR_BOUND@0.5": [-0.10555516928434372, 1], "SR_CB@0.5_frac": 0.500066181336863, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.08191002160310745, 1]}, {"FULL": [-0.024675605818629265, 1], "nlook": 4, "n": 7743, "seed": 5031, "i": 31, "timing": {"FULL": 84.93549108505249, "ISO_encode": 86.91598081588745, "ISO": 1.2442142963409424, "RAND1K": 278.3593707084656, "SR_BOUND@0.5": 121.12598323822021, "SR_CB@0.5": 128.51040077209473}, "ISO": [-6.102444648742676, 0], "RAND1K": [-4.165231704711914, 0], "SR_BOUND@0.5_frac": 0.5000645744543458, "SR_BOUND@0.5": [-4.838877201080322, 0], "SR_CB@0.5_frac": 0.5000645744543458, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.05819882079958916, 1]}, {"FULL": [-4.5230865478515625, 0], "nlook": 4, "n": 7758, "seed": 5039, "i": 39, "timing": {"FULL": 85.85565710067749, "ISO_encode": 89.07413792610168, "TRUE": 1097.7131731510162, "ISO": 1.224029302597046, "RAND1K": 278.178829908371, "SR_BOUND@0.5": 120.9684591293335, "SR_CB@0.5": 129.72777342796326}, "TRUE": [-4.523058891296387, 0], "ISO": [-6.641173362731934, 0], "RAND1K": [-6.986756324768066, 0], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-3.978778839111328, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-5.6592254638671875, 0]}, {"FULL": [-3.4629807472229004, 0], "nlook": 4, "n": 7596, "seed": 5047, "i": 47, "timing": {"FULL": 83.79387474060059, "ISO_encode": 87.18092370033264, "ISO": 1.2765519618988037, "RAND1K": 276.126882314682, "SR_BOUND@0.5": 116.31300044059753, "SR_CB@0.5": 122.83836269378662}, "ISO": [-2.954866409301758, 0], "RAND1K": [-0.6722137928009033, 1], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-0.7077131271362305, 1], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.9307708144187927, 1]}], "timing": {"FULL": 86.48440674940746, "ISO": 1.2655596335728962, "ISO_encode": 86.71169571081798, "RAND1K": 277.3094812631607, "SR_BOUND@0.5": 119.51601533095042, "SR_CB@0.5": 126.35743538538615, "TRUE": 1112.8522498607635}}, "clean": {"agg": {"FULL": {"acc": 1.0, "lp": -0.001409825257724151, "n": 4}, "ISO": {"acc": 0.5, "lp": -3.171842757612467, "n": 4}, "RAND1K": {"acc": 0.75, "lp": -1.926584169268608, "n": 4}, "SR_BOUND@0.5": {"acc": 0.25, "lp": -5.407335403637262, "n": 4}, "SR_CB@0.5": {"acc": 0.5, "lp": -4.380740017135395, "n": 4}, "TRUE": {"acc": 1.0, "lp": -0.0024135764688253403, "n": 1}}, "rows": [{"FULL": [-0.0019535997416824102, 1], "nlook": 0, "n": 7625, "seed": 9007, "i": 7, "timing": {"FULL": 93.93029069900513, "ISO_encode": 88.79801535606384, "ISO": 1.2787261009216309, "RAND1K": 274.04735374450684, "SR_BOUND@0.5": 117.68587398529053, "SR_CB@0.5": 124.85053706169128}, "ISO": [-3.548039436340332, 0], "RAND1K": [-0.03931386023759842, 1], "SR_BOUND@0.5_frac": 0.4999344262295082, "SR_BOUND@0.5": [-12.271247863769531, 0], "SR_CB@0.5_frac": 0.4999344262295082, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-12.592353820800781, 0]}, {"FULL": [-0.0024135764688253403, 1], "nlook": 0, "n": 7673, "seed": 9015, "i": 15, "timing": {"FULL": 84.634929895401, "ISO_encode": 85.59722256660461, "TRUE": 1079.2991788387299, "ISO": 1.2579967975616455, "RAND1K": 279.68240666389465, "SR_BOUND@0.5": 118.0525131225586, "SR_CB@0.5": 127.31564283370972}, "TRUE": [-0.0024135764688253403, 1], "ISO": [-8.52876091003418, 0], "RAND1K": [-7.528989791870117, 0], "SR_BOUND@0.5_frac": 0.49993483643946307, "SR_BOUND@0.5": [-7.134355545043945, 0], "SR_CB@0.5_frac": 0.49993483643946307, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-1.1514605283737183, 1]}, {"FULL": [-0.0002503081923350692, 1], "nlook": 0, "n": 7623, "seed": 9023, "i": 23, "timing": {"FULL": 84.03806161880493, "ISO_encode": 88.63743782043457, "ISO": 1.1790804862976074, "RAND1K": 277.77941489219666, "SR_BOUND@0.5": 117.48747038841248, "SR_CB@0.5": 123.9703516960144}, "ISO": [-0.4841266870498657, 1], "RAND1K": [-0.05254202336072922, 1], "SR_BOUND@0.5_frac": 0.5000655909746818, "SR_BOUND@0.5": [-0.0013718727277591825, 1], "SR_CB@0.5_frac": 0.5000655909746818, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.0016899126349017024, 1]}, {"FULL": [-0.0010218166280537844, 1], "nlook": 0, "n": 7693, "seed": 9031, "i": 31, "timing": {"FULL": 84.88716506958008, "ISO_encode": 84.16223478317261, "ISO": 1.2295410633087158, "RAND1K": 278.97934913635254, "SR_BOUND@0.5": 120.84244656562805, "SR_CB@0.5": 129.04251956939697}, "ISO": [-0.1264439970254898, 1], "RAND1K": [-0.08549100160598755, 1], "SR_BOUND@0.5_frac": 0.49993500584947353, "SR_BOUND@0.5": [-2.2223663330078125, 0], "SR_CB@0.5_frac": 0.49993500584947353, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-3.7774558067321777, 0]}], "timing": {"FULL": 86.87261182069778, "ISO": 1.2363361120224, "ISO_encode": 86.79872763156891, "RAND1K": 277.62213110923767, "SR_BOUND@0.5": 118.51707601547241, "SR_CB@0.5": 126.2947627902031, "TRUE": 1079.2991788387299}}}}
```