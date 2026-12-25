The experiment finished (`DONE` in the log). Two notes on how it ran: the pasted base64 was corrupted at a few spots, so I decoded and repaired the script (verified it parses); and the machine's ~6.6 GB memory cap killed the job twice, so I switched the CPU model to bfloat16, lowered the encode batch token budget, and added per-sample JSON checkpointing to resume without losing work. The log therefore contains a couple of duplicate header lines from restarted attempts.

`out/log.txt`:

```
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 6] t=2857s nlook=4 n=7677 FULL=1 TRUE=1 ISO=0 RAND1K=1 SR_BOUND@0.5=0 SR_CB@0.5=1 | FULL=110.4s ISO_encode=84.9s TRUE=1879.2s ISO=1.4s RAND1K=369.1s SR_BOUND@0.5=192.9s SR_CB@0.5=219.5s
[near 14] t=4022s nlook=4 n=7718 FULL=0 ISO=0 RAND1K=0 SR_BOUND@0.5=0 SR_CB@0.5=0 | FULL=119.0s ISO_encode=86.1s ISO=1.3s RAND1K=411.7s SR_BOUND@0.5=234.6s SR_CB@0.5=311.8s
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 6] t=2074s nlook=4 n=7677 FULL=1 TRUE=1 ISO=0 RAND1K=1 SR_BOUND@0.5=0 SR_CB@0.5=1 | FULL=143.5s ISO_encode=84.8s TRUE=1121.6s ISO=1.3s RAND1K=335.9s SR_BOUND@0.5=177.2s SR_CB@0.5=210.0s
[near 14] t=3152s nlook=4 n=7718 FULL=0 ISO=0 RAND1K=0 SR_BOUND@0.5=0 SR_CB@0.5=0 | FULL=123.1s ISO_encode=93.7s ISO=1.2s RAND1K=389.4s SR_BOUND@0.5=219.8s SR_CB@0.5=250.6s
[near 22] t=4412s nlook=4 n=7673 FULL=0 ISO=0 RAND1K=0 SR_BOUND@0.5=0 SR_CB@0.5=0 | FULL=177.0s ISO_encode=114.1s ISO=6.5s RAND1K=393.9s SR_BOUND@0.5=276.4s SR_CB@0.5=291.9s
[near 30] t=6710s nlook=4 n=7481 FULL=0 TRUE=0 ISO=0 RAND1K=1 SR_BOUND@0.5=0 SR_CB@0.5=0 | FULL=163.3s ISO_encode=98.2s TRUE=1125.9s ISO=5.8s RAND1K=381.5s SR_BOUND@0.5=253.1s SR_CB@0.5=269.9s
[near 38] t=7942s nlook=4 n=7439 FULL=1 ISO=0 RAND1K=0 SR_BOUND@0.5=1 SR_CB@0.5=0 | FULL=173.3s ISO_encode=113.9s ISO=8.2s RAND1K=432.6s SR_BOUND@0.5=247.7s SR_CB@0.5=256.2s
[near 46] t=9200s nlook=4 n=7692 FULL=1 ISO=0 RAND1K=0 SR_BOUND@0.5=0 SR_CB@0.5=0 | FULL=172.6s ISO_encode=109.5s ISO=6.4s RAND1K=432.2s SR_BOUND@0.5=263.7s SR_CB@0.5=273.4s
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.50 lp=-2.48
   TRUE                     acc=0.50 lp=-3.90
   ISO                      acc=0.00 lp=-5.21
   RAND1K                   acc=0.33 lp=-3.64
   SR_BOUND@0.5             acc=0.17 lp=-3.64
   SR_CB@0.5                acc=0.17 lp=-4.57
   timing FULL                 158.78s/sample
   timing ISO                  4.89s/sample
   timing ISO_encode           102.38s/sample
   timing RAND1K               394.26s/sample
   timing SR_BOUND@0.5         239.64s/sample
   timing SR_CB@0.5            258.66s/sample
   timing TRUE                 1123.77s/sample
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   timing FULL                 158.78s/sample
   timing ISO                  4.89s/sample
   timing ISO_encode           102.38s/sample
   timing RAND1K               394.26s/sample
   timing SR_BOUND@0.5         239.64s/sample
   timing SR_CB@0.5            258.66s/sample
   timing TRUE                 1123.77s/sample
[clean 6] t=1684s nlook=0 n=7716 FULL=0 TRUE=0 ISO=0 RAND1K=0 SR_BOUND@0.5=0 SR_CB@0.5=0 | FULL=110.8s ISO_encode=69.2s TRUE=878.9s ISO=1.5s RAND1K=251.9s SR_BOUND@0.5=181.5s SR_CB@0.5=190.1s
[clean 14] t=2466s nlook=0 n=7675 FULL=0 ISO=0 RAND1K=0 SR_BOUND@0.5=0 SR_CB@0.5=0 | FULL=91.2s ISO_encode=62.4s ISO=1.6s RAND1K=227.4s SR_BOUND@0.5=190.1s SR_CB@0.5=208.7s
[clean 22] t=3237s nlook=0 n=7607 FULL=1 ISO=0 RAND1K=0 SR_BOUND@0.5=0 SR_CB@0.5=0 | FULL=106.3s ISO_encode=66.6s ISO=1.5s RAND1K=243.3s SR_BOUND@0.5=176.4s SR_CB@0.5=176.0s
[clean 30] t=4999s nlook=0 n=7892 FULL=0 TRUE=0 ISO=0 RAND1K=0 SR_BOUND@0.5=0 SR_CB@0.5=1 | FULL=94.6s ISO_encode=66.9s TRUE=932.3s ISO=1.4s RAND1K=265.4s SR_BOUND@0.5=185.8s SR_CB@0.5=215.1s
--- Qwen/Qwen2.5-1.5B-Instruct clean L=8000 n=4 mean_lookalikes=0.0
   FULL                     acc=0.25 lp=-3.47
   TRUE                     acc=0.00 lp=-1.40
   ISO                      acc=0.00 lp=-4.17
   RAND1K                   acc=0.00 lp=-5.82
   SR_BOUND@0.5             acc=0.00 lp=-4.95
   SR_CB@0.5                acc=0.25 lp=-2.57
   timing FULL                 100.71s/sample
   timing ISO                  1.48s/sample
   timing ISO_encode           66.27s/sample
   timing RAND1K               247.01s/sample
   timing SR_BOUND@0.5         183.45s/sample
   timing SR_CB@0.5            197.50s/sample
   timing TRUE                 905.58s/sample
DONE
```

`out/e2e.json`:

```
{"Qwen/Qwen2.5-1.5B-Instruct": {"near": {"agg": {}, "rows": [{"FULL": [-0.08242961764335632, 1], "nlook": 4, "n": 7677, "seed": 5006, "i": 6, "timing": {"FULL": 143.4648220539093, "ISO_encode": 84.76134729385376, "TRUE": 1121.6274483203888, "ISO": 1.3038663864135742, "RAND1K": 335.9440965652466, "SR_BOUND@0.5": 177.18838763237, "SR_CB@0.5": 210.04529213905334}, "TRUE": [-0.05853287875652313, 1], "ISO": [-2.986598014831543, 0], "RAND1K": [-0.25282421708106995, 1], "SR_BOUND@0.5_frac": 0.49993487039208023, "SR_BOUND@0.5": [-2.3435444831848145, 0], "SR_CB@0.5_frac": 0.49993487039208023, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.04312802478671074, 1]}, {"FULL": [-2.5124034881591797, 0], "nlook": 4, "n": 7718, "seed": 5014, "i": 14, "timing": {"FULL": 123.08855295181274, "ISO_encode": 93.69899082183838, "ISO": 1.2097620964050293, "RAND1K": 389.40163493156433, "SR_BOUND@0.5": 219.76960730552673, "SR_CB@0.5": 250.55538296699524}, "ISO": [-6.6268134117126465, 0], "RAND1K": [-4.572775363922119, 0], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-6.487697601318359, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-7.527353286743164, 0]}, {"FULL": [-3.6120879650115967, 0], "nlook": 4, "n": 7673, "seed": 5022, "i": 22, "timing": {"FULL": 176.99306082725525, "ISO_encode": 114.13930702209473, "ISO": 6.479636907577515, "RAND1K": 393.8643834590912, "SR_BOUND@0.5": 276.40608072280884, "SR_CB@0.5": 291.8683063983917}, "ISO": [-5.224078178405762, 0], "RAND1K": [-3.8622403144836426, 0], "SR_BOUND@0.5_frac": 0.49993483643946307, "SR_BOUND@0.5": [-2.3768765926361084, 0], "SR_CB@0.5_frac": 0.49993483643946307, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-3.6957406997680664, 0]}, {"FULL": [-8.076730728149414, 0], "nlook": 4, "n": 7481, "seed": 5030, "i": 30, "timing": {"FULL": 163.2624068260193, "ISO_encode": 98.20083498954773, "TRUE": 1125.9123721122742, "ISO": 5.813884973526001, "RAND1K": 381.52599477767944, "SR_BOUND@0.5": 253.07388734817505, "SR_CB@0.5": 269.89599227905273}, "TRUE": [-7.749911308288574, 0], "ISO": [-6.3311991691589355, 0], "RAND1K": [-0.7704435586929321, 1], "SR_BOUND@0.5_frac": 0.49993316401550597, "SR_BOUND@0.5": [-7.332118988037109, 0], "SR_CB@0.5_frac": 0.49993316401550597, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-7.711207389831543, 0]}, {"FULL": [-0.2595638334751129, 1], "nlook": 4, "n": 7439, "seed": 5038, "i": 38, "timing": {"FULL": 173.2726538181305, "ISO_encode": 113.92202544212341, "ISO": 8.151665210723877, "RAND1K": 432.60777163505554, "SR_BOUND@0.5": 247.66809248924255, "SR_CB@0.5": 256.17790055274963}, "ISO": [-7.619056224822998, 0], "RAND1K": [-10.052016258239746, 0], "SR_BOUND@0.5_frac": 0.5000672133351257, "SR_BOUND@0.5": [-1.7379558086395264, 1], "SR_CB@0.5_frac": 0.5000672133351257, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-6.309841156005859, 0]}, {"FULL": [-0.3612547814846039, 1], "nlook": 4, "n": 7692, "seed": 5046, "i": 46, "timing": {"FULL": 172.6151442527771, "ISO_encode": 109.52922868728638, "ISO": 6.36674690246582, "RAND1K": 432.2067663669586, "SR_BOUND@0.5": 263.7416751384735, "SR_CB@0.5": 273.42641258239746}, "ISO": [-2.444575786590576, 0], "RAND1K": [-2.310861349105835, 0], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-1.5462405681610107, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-2.1470375061035156, 0]}], "timing": {"FULL": 158.78277345498404, "ISO": 4.887593746185303, "ISO_encode": 102.37528904279073, "RAND1K": 394.25844128926593, "SR_BOUND@0.5": 239.64128843943277, "SR_CB@0.5": 258.6615478197734, "TRUE": 1123.7699102163315}}, "clean": {"agg": {"FULL": {"acc": 0.25, "lp": -3.472021218010923, "n": 4}, "TRUE": {"acc": 0.0, "lp": -1.4011406302452087, "n": 2}, "ISO": {"acc": 0.0, "lp": -4.166584849357605, "n": 4}, "RAND1K": {"acc": 0.0, "lp": -5.822217583656311, "n": 4}, "SR_BOUND@0.5": {"acc": 0.0, "lp": -4.951648592948914, "n": 4}, "SR_CB@0.5": {"acc": 0.25, "lp": -2.5717912390828133, "n": 4}}, "rows": [{"FULL": [-1.0051167011260986, 0], "nlook": 0, "n": 7716, "seed": 9006, "i": 6, "timing": {"FULL": 110.79972100257874, "ISO_encode": 69.1669545173645, "TRUE": 878.8639042377472, "ISO": 1.4505836963653564, "RAND1K": 251.90497708320618, "SR_BOUND@0.5": 181.49717235565186, "SR_CB@0.5": 190.1398470401764}, "TRUE": [-1.0843864679336548, 0], "ISO": [-6.678135871887207, 0], "RAND1K": [-6.132798671722412, 0], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-3.1293890476226807, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-2.3603549003601074, 0]}, {"FULL": [-11.266069412231445, 0], "nlook": 0, "n": 7675, "seed": 9014, "i": 14, "timing": {"FULL": 91.21437287330627, "ISO_encode": 62.37163829803467, "ISO": 1.5988235473632812, "RAND1K": 227.42962861061096, "SR_BOUND@0.5": 190.1147322654724, "SR_CB@0.5": 208.74058842658997}, "ISO": [-3.3541557788848877, 0], "RAND1K": [-4.764928817749023, 0], "SR_BOUND@0.5_frac": 0.5000651465798046, "SR_BOUND@0.5": [-2.672358751296997, 0], "SR_CB@0.5_frac": 0.5000651465798046, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-5.212921142578125, 0]}, {"FULL": [-0.0001811817055568099, 1], "nlook": 0, "n": 7607, "seed": 9022, "i": 22, "timing": {"FULL": 106.26642322540283, "ISO_encode": 66.63060665130615, "ISO": 1.509993076324463, "RAND1K": 243.32106590270996, "SR_BOUND@0.5": 176.40055775642395, "SR_CB@0.5": 175.99654626846313}, "ISO": [-2.3132970333099365, 0], "RAND1K": [-4.66646671295166, 0], "SR_BOUND@0.5_frac": 0.5000657289338767, "SR_BOUND@0.5": [-5.236381530761719, 0], "SR_CB@0.5_frac": 0.5000657289338767, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-2.6034107208251953, 0]}, {"FULL": [-1.6167175769805908, 0], "nlook": 0, "n": 7892, "seed": 9030, "i": 30, "timing": {"FULL": 94.56870460510254, "ISO_encode": 66.91460013389587, "TRUE": 932.2907311916351, "ISO": 1.3658556938171387, "RAND1K": 265.38587641716003, "SR_BOUND@0.5": 185.7861406803131, "SR_CB@0.5": 215.12461948394775}, "TRUE": [-1.7178947925567627, 0], "ISO": [-4.320750713348389, 0], "RAND1K": [-7.724676132202148, 0], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-8.768465042114258, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.11047819256782532, 1]}], "timing": {"FULL": 100.7123054265976, "ISO": 1.4813140034675598, "ISO_encode": 66.2709499001503, "RAND1K": 247.01038700342178, "SR_BOUND@0.5": 183.44965076446533, "SR_CB@0.5": 197.5004003047943, "TRUE": 905.5773177146912}}}}
```