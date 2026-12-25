The run finished with `DONE`.

Two notes on how it got there: my first transcription of the base64 payload introduced copy errors, so I repaired the decoded `e2e.py` (syntax plus a few broken identifiers) before running — the built-in self-check then passed cleanly. The original 2-CPU/8 GB machine OOM-killed the float32 1.5B model twice, so I moved the workspace to a bigger machine, where it completed end to end.

`out/log.txt`:

```
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[selfcheck-nopad seg 82] K=7.63e-06 Kref=3.19e+02
[selfcheck-nopad seg 5] K=1.28e-05 Kref=3.19e+02
[selfcheck seg 246 off 7717] rel max err K=0.0000 V=0.0000
[selfcheck seg 82 off 2564] rel max err K=0.0000 V=0.0000
[selfcheck seg 5 off 121] rel max err K=0.0000 V=0.0000
[selfcheck S=ALL recompute] rel max err K=3.3259e-06 V=1.1651e-05 lp_full=-2.0728 lp_rc=-2.0728 dlp=0.0000
[selfcheck S=ALL] PASS (oracle note: SR_CB uses FULL vs ISO layer-1 deviation = SR_CB_ORACLE)
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[selfcheck-nopad seg 82] K=7.63e-06 Kref=3.19e+02
[selfcheck-nopad seg 5] K=1.28e-05 Kref=3.19e+02
[selfcheck seg 246 off 7717] rel max err K=0.0000 V=0.0000
[selfcheck seg 82 off 2564] rel max err K=0.0000 V=0.0000
[selfcheck seg 5 off 121] rel max err K=0.0000 V=0.0000
[selfcheck S=ALL recompute] rel max err K=3.3259e-06 V=1.1651e-05 lp_full=-2.0728 lp_rc=-2.0728 dlp=0.0000
[selfcheck S=ALL] PASS (oracle note: SR_CB uses FULL vs ISO layer-1 deviation = SR_CB_ORACLE)
[near 0] t=1767s nlook=4 n=7652 FULL=1 TRUE=1 ISO=0 RAND1K=0 SR_BOUND@0.5=0 SR_CB@0.5=1 | FULL=99.5s ISO_encode=80.0s TRUE=1042.8s ISO=2.6s RAND1K=245.9s SR_BOUND@0.5=147.9s SR_CB@0.5=148.7s
[near 8] t=2455s nlook=4 n=7631 FULL=1 ISO=0 RAND1K=0 SR_BOUND@0.5=0 SR_CB@0.5=1 | FULL=80.3s ISO_encode=65.2s ISO=1.0s RAND1K=227.2s SR_BOUND@0.5=151.5s SR_CB@0.5=162.9s
[near 16] t=3248s nlook=4 n=7747 FULL=0 ISO=0 RAND1K=0 SR_BOUND@0.5=0 SR_CB@0.5=0 | FULL=92.4s ISO_encode=70.0s ISO=1.1s RAND1K=243.8s SR_BOUND@0.5=168.1s SR_CB@0.5=217.1s
[near 24] t=5025s nlook=4 n=7585 FULL=0 TRUE=0 ISO=1 RAND1K=1 SR_BOUND@0.5=1 SR_CB@0.5=0 | FULL=107.4s ISO_encode=68.0s TRUE=994.5s ISO=1.1s RAND1K=241.9s SR_BOUND@0.5=167.6s SR_CB@0.5=196.0s
[near 32] t=5835s nlook=4 n=7620 FULL=1 ISO=0 RAND1K=0 SR_BOUND@0.5=1 SR_CB@0.5=1 | FULL=107.0s ISO_encode=73.3s ISO=1.2s RAND1K=248.3s SR_BOUND@0.5=169.8s SR_CB@0.5=210.1s
[near 40] t=6594s nlook=4 n=7715 FULL=0 ISO=0 RAND1K=0 SR_BOUND@0.5=0 SR_CB@0.5=1 | FULL=93.7s ISO_encode=74.5s ISO=1.2s RAND1K=244.8s SR_BOUND@0.5=157.3s SR_CB@0.5=187.1s
--- Qwen/Qwen2.5-1.5B-Instruct near Lj=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.50 lp=-0.90
   TRUE                     acc=0.50 lp=-1.19
   ISO                      acc=0.17 lp=-4.15
   RAND1K                   acc=0.17 lp=-3.51
   SR_BOUND@0.5             acc=0.33 lp=-4.27
   SR_CB@0.5                acc=0.67 lp=-1.73
   timing FULL                 96.70s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           71.83s/sample
   timing RAND1K               241.98s/sample
   timing SR_BOUND@0.5         160.37s/sample
   timing SR_CB@0.5            186.98s/sample
   timing TRUE                 1018.67s/sample
[clean 0] t=8360s nlook=0 n=7584 FULL=1 TRUE=1 ISO=1 RAND1K=0 SR_BOUND@0.5=1 SR_CB@0.5=1 | FULL=101.3s ISO_encode=74.1s TRUE=1027.4s ISO=1.5s RAND1K=235.9s SR_BOUND@0.5=172.4s SR_CB@0.5=152.9s
[clean 8] t=9002s nlook=0 n=7629 FULL=0 ISO=0 RAND1K=0 SR_BOUND@0.5=0 SR_CB@0.5=0 | FULL=78.1s ISO_encode=71.6s ISO=1.1s RAND1K=233.6s SR_BOUND@0.5=128.6s SR_CB@0.5=129.5s
[clean 16] t=9597s nlook=0 n=7641 FULL=0 ISO=1 RAND1K=1 SR_BOUND@0.5=0 SR_CB@0.5=0 | FULL=74.8s ISO_encode=64.3s ISO=0.8s RAND1K=214.9s SR_BOUND@0.5=119.8s SR_CB@0.5=120.3s
[clean 24] t=10818s nlook=0 n=7786 FULL=1 TRUE=1 ISO=1 RAND1K=1 SR_BOUND@0.5=0 SR_CB@0.5=0 | FULL=75.6s ISO_encode=56.5s TRUE=723.4s ISO=0.7s RAND1K=161.5s SR_BOUND@0.5=99.0s SR_CB@0.5=104.6s
--- Qwen/Qwen2.5-1.5B-Instruct clean Lj=8000 n=4 mean_lookalikes=0.0
   FULL                     acc=0.50 lp=-2.35
   TRUE                     acc=1.00 lp=-0.39
   ISO                      acc=0.75 lp=-3.17
   RAND1K                   acc=0.50 lp=-2.59
   SR_BOUND@0.5             acc=0.25 lp=-3.98
   SR_CB@0.5                acc=0.25 lp=-3.74
   timing FULL                 82.45s/sample
   timing ISO                  1.02s/sample
   timing ISO_encode           66.61s/sample
   timing RAND1K               211.48s/sample
   timing SR_BOUND@0.5         129.93s/sample
   timing SR_CB@0.5            126.80s/sample
   timing TRUE                 875.42s/sample
DONE
```

`out/e2e.json`:

```json
{"Qwen/Qwen2.5-1.5B-Instruct": {"near": {"agg": {"FULL": {"acc": 0.5, "lp": -0.8980554798617959, "n": 6}, "TRUE": {"acc": 0.5, "lp": -1.1876342259347439, "n": 2}, "ISO": {"acc": 0.16666666666666666, "lp": -4.1494176387786865, "n": 6}, "RAND1K": {"acc": 0.16666666666666666, "lp": -3.5103198687235513, "n": 6}, "SR_BOUND@0.5": {"acc": 0.3333333333333333, "lp": -4.267165754611294, "n": 6}, "SR_CB@0.5": {"acc": 0.6666666666666666, "lp": -1.7339278164630134, "n": 6}}, "rows": [{"FULL": [-0.029984943568706512, 1], "nlook": 4, "n": 7652, "seed": 5000, "i": 0, "timing": {"FULL": 99.48353791236877, "ISO_encode": 79.96295833587646, "TRUE": 1042.8023648262024, "ISO": 2.558182716369629, "RAND1K": 245.8875856399536, "SR_BOUND@0.5": 147.88196802139282, "SR_CB@0.5": 148.70591807365417}, "TRUE": [-0.029984943568706512, 1], "ISO": [-4.677020072937012, 0], "RAND1K": [-1.4436612129211426, 0], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-5.949004173278809, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.0626220852136612, 1]}, {"FULL": [-0.01192087959498167, 1], "nlook": 4, "n": 7631, "seed": 5008, "i": 8, "timing": {"FULL": 80.258953332901, "ISO_encode": 65.16672658920288, "ISO": 0.9928288459777832, "RAND1K": 227.20158576965332, "SR_BOUND@0.5": 151.51300835609436, "SR_CB@0.5": 162.87216234207153}, "ISO": [-3.571345567703247, 0], "RAND1K": [-6.200318336486816, 0], "SR_BOUND@0.5_frac": 0.5000655222120298, "SR_BOUND@0.5": [-4.287418365478516, 0], "SR_CB@0.5_frac": 0.5000655222120298, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.08123178035020828, 1]}, {"FULL": [-1.9138343334197998, 0], "nlook": 4, "n": 7747, "seed": 5016, "i": 16, "timing": {"FULL": 92.43230676651001, "ISO_encode": 70.00114488601685, "ISO": 1.1411879062652588, "RAND1K": 243.7852439880371, "SR_BOUND@0.5": 168.1469602584839, "SR_CB@0.5": 217.11633324623108}, "ISO": [-3.600806951522827, 0], "RAND1K": [-5.879372596740723, 0], "SR_BOUND@0.5_frac": 0.5000645411126888, "SR_BOUND@0.5": [-7.820939540863037, 0], "SR_CB@0.5_frac": 0.5000645411126888, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-5.926917552947998, 0]}, {"FULL": [-2.345294952392578, 0], "nlook": 4, "n": 7585, "seed": 5024, "i": 24, "timing": {"FULL": 107.35839223861694, "ISO_encode": 68.02135634422302, "TRUE": 994.5353751182556, "ISO": 1.132704496383667, "RAND1K": 241.92477321624756, "SR_BOUND@0.5": 167.5520281791687, "SR_CB@0.5": 195.9645528793335}, "TRUE": [-2.3452835083007812, 0], "ISO": [-0.8979811668395996, 1], "RAND1K": [-0.2906970977783203, 1], "SR_BOUND@0.5_frac": 0.4999340804218853, "SR_BOUND@0.5": [-1.4711142778396606, 1], "SR_CB@0.5_frac": 0.4999340804218853, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-3.267536163330078, 0]}, {"FULL": [-0.002083870582282543, 1], "nlook": 4, "n": 7620, "seed": 5032, "i": 32, "timing": {"FULL": 107.03076934814453, "ISO_encode": 73.29579567909241, "ISO": 1.2474613189697266, "RAND1K": 248.3492488861084, "SR_BOUND@0.5": 169.7895565032959, "SR_CB@0.5": 210.10861039161682}, "ISO": [-5.112888336181641, 0], "RAND1K": [-5.2021403312683105, 0], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-0.003460373729467392, 1], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.004684189334511757, 1]}, {"FULL": [-1.0852138996124268, 0], "nlook": 4, "n": 7715, "seed": 5040, "i": 40, "timing": {"FULL": 93.65102505683899, "ISO_encode": 74.52234649658203, "ISO": 1.16609525680542, "RAND1K": 244.75467586517334, "SR_BOUND@0.5": 157.34461545944214, "SR_CB@0.5": 187.10442233085632}, "ISO": [-7.036463737487793, 0], "RAND1K": [-2.045729637145996, 0], "SR_BOUND@0.5_frac": 0.5000648088139987, "SR_BOUND@0.5": [-6.0710577964782715, 0], "SR_CB@0.5_frac": 0.5000648088139987, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-1.0605751276016235, 1]}], "timing": {"FULL": 96.70249744256337, "ISO": 1.3730767567952473, "ISO_encode": 71.8283880551656, "RAND1K": 241.9838522275289, "SR_BOUND@0.5": 160.3713561296463, "SR_CB@0.5": 186.97866654396057, "TRUE": 1018.668869972229}}, "clean": {"agg": {"FULL": {"acc": 0.5, "lp": -2.3505651424638927, "n": 4}, "TRUE": {"acc": 1.0, "lp": -0.3896743496879935, "n": 2}, "ISO": {"acc": 0.75, "lp": -3.1662037931382656, "n": 4}, "RAND1K": {"acc": 0.5, "lp": -2.5860474556684494, "n": 4}, "SR_BOUND@0.5": {"acc": 0.25, "lp": -3.979074701666832, "n": 4}, "SR_CB@0.5": {"acc": 0.25, "lp": -3.735145181417465, "n": 4}}, "rows": [{"FULL": [-0.020439473912119865, 1], "nlook": 0, "n": 7584, "seed": 9000, "i": 0, "timing": {"FULL": 101.34307312965393, "ISO_encode": 74.05167770385742, "TRUE": 1027.4432847499847, "ISO": 1.4834775924682617, "RAND1K": 235.88158631324768, "SR_BOUND@0.5": 172.42360520362854, "SR_CB@0.5": 152.882390499115}, "TRUE": [-0.020439473912119865, 1], "ISO": [-0.1323753446340561, 1], "RAND1K": [-2.326918363571167, 0], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-0.5207390189170837, 1], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.5109511613845825, 1]}, {"FULL": [-6.430828094482422, 0], "nlook": 0, "n": 7629, "seed": 9008, "i": 8, "timing": {"FULL": 78.0818521976471, "ISO_encode": 71.60176110267639, "ISO": 1.123842716217041, "RAND1K": 233.57039546966553, "SR_BOUND@0.5": 128.5586440563202, "SR_CB@0.5": 129.47463941574097}, "ISO": [-9.423768043518066, 0], "RAND1K": [-6.267725467681885, 0], "SR_BOUND@0.5_frac": 0.4999344606108271, "SR_BOUND@0.5": [-8.465520858764648, 0], "SR_CB@0.5_frac": 0.4999344606108271, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-10.160517692565918, 0]}, {"FULL": [-2.1920793056488037, 0], "nlook": 0, "n": 7641, "seed": 9016, "i": 16, "timing": {"FULL": 74.78301429748535, "ISO_encode": 64.27206945419312, "ISO": 0.8274405002593994, "RAND1K": 214.93560004234314, "SR_BOUND@0.5": 119.77401399612427, "SR_CB@0.5": 120.27807450294495}, "ISO": [-1.330018162727356, 1], "RAND1K": [-0.7045717835426331, 1], "SR_BOUND@0.5_frac": 0.49993456353880383, "SR_BOUND@0.5": [-4.6555023193359375, 0], "SR_CB@0.5_frac": 0.49993456353880383, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-1.7505192756652832, 0]}, {"FULL": [-0.7589136958122253, 1], "nlook": 0, "n": 7786, "seed": 9024, "i": 24, "timing": {"FULL": 75.60588240623474, "ISO_encode": 56.51657676696777, "TRUE": 723.400741815567, "ISO": 0.6603577136993408, "RAND1K": 161.52751874923706, "SR_BOUND@0.5": 98.97464799880981, "SR_CB@0.5": 104.57291793823242}, "TRUE": [-0.7589092254638672, 1], "ISO": [-1.778653621673584, 1], "RAND1K": [-1.0449742078781128, 1], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-2.274536609649658, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-2.518592596054077, 0]}], "timing": {"FULL": 82.45345550775528, "ISO": 1.0237796306610107, "ISO_encode": 66.61052125692368, "RAND1K": 211.47877514362335, "SR_BOUND@0.5": 129.9327278137207, "SR_CB@0.5": 126.80200558900833, "TRUE": 875.4220132827759}}}}
```