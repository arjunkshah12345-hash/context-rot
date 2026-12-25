Experiment finished — `out/log.txt` ends with `DONE` and `out/e2e.json` was written.

Three things I had to change to get it to complete on this box (flagging since they affect how to read the log):

- **Dtype:** fp32 OOM-killed at model load + 8k context on this 2-CPU/8 GB machine (silent SIGKILL, no traceback), so the run uses `DTYPE=bf16` on CPU (the CPU has `avx512_bf16`).
- **Restart/resume:** this cloud machine is torn down whenever no foreground command is running, so the script was run in ~55-minute foreground windows with a per-sample checkpoint (`out/ckpt.jsonl`). That is why `log.txt` repeats `resumed from checkpoint` lines and re-prints the `near` aggregate block.
- **Small source fixes:** the pasted base64 lost one character on decode, and the decoded source had a few malformed spots (`torch.topk(budget, score)`, a broken `pool = [...]` comprehension, `lp.argoax`, `agg[k][acc]`, the `head` slice `:H`, missing `]` in the two `torch.cat`s, a mangled `else:` line); all were repaired so the script compiles and the built-in self-check passes. `pip` needed `--user --break-system-packages`.

```
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 5] t=936s nlook=4 n=7655 FULL:0 ISO:0 RAND1K:0 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=139.7s ISO_encode=92.8s ISO=1.4s RAND1K=352.4s SR_BOUND@0.5=156.6s SR_CB@0.5=193.0s
[near 13] t=1951s nlook=4 n=7618 FULL:1 ISO:1 RAND1K:0 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=131.2s ISO_encode=88.3s ISO=1.2s RAND1K=424.9s SR_BOUND@0.5=183.9s SR_CB@0.5=185.5s
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 5] resumed from checkpoint
[near 13] resumed from checkpoint
[near 21] t=2789s nlook=4 n=7684 FULL:0 TRUE:0 ISO:1 RAND1K:0 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=162.0s ISO_encode=107.9s TRUE=1705.9s ISO=1.4s RAND1K=381.7s SR_BOUND@0.5=208.2s SR_CB@0.5=221.7s
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 5] resumed from checkpoint
[near 13] resumed from checkpoint
[near 21] resumed from checkpoint
[near 29] t=993s nlook=4 n=7658 FULL:1 ISO:0 RAND1K:0 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=154.8s ISO_encode=96.1s ISO=1.4s RAND1K=371.3s SR_BOUND@0.5=154.5s SR_CB@0.5=215.0s
[near 37] t=2013s nlook=4 n=7610 FULL:1 ISO:1 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:1 | FULL=127.9s ISO_encode=99.5s ISO=1.5s RAND1K=411.9s SR_BOUND@0.5=179.3s SR_CB@0.5=199.2s
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 5] resumed from checkpoint
[near 13] resumed from checkpoint
[near 21] resumed from checkpoint
[near 29] resumed from checkpoint
[near 37] resumed from checkpoint
[near 45] t=2728s nlook=4 n=7726 FULL:0 TRUE:0 ISO:1 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=145.0s ISO_encode=96.2s TRUE=1736.1s ISO=1.2s RAND1K=364.7s SR_BOUND@0.5=187.4s SR_CB@0.5=197.1s
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.50 lp=-3.31
   ISO                      acc=0.67 lp=-2.79
   RAND1K                   acc=0.33 lp=-2.50
   SR_BOUND@0.5             acc=0.00 lp=-5.46
   SR_CB@0.5                acc=0.17 lp=-4.18
   TRUE                     acc=0.00 lp=-5.68
   timing FULL                 143.43s/sample
   timing ISO                  1.34s/sample
   timing ISO_encode           96.81s/sample
   timing RAND1K               384.50s/sample
   timing SR_BOUND@0.5         178.34s/sample
   timing SR_CB@0.5            201.93s/sample
   timing TRUE                 1721.00s/sample
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 5] resumed from checkpoint
[near 13] resumed from checkpoint
[near 21] resumed from checkpoint
[near 29] resumed from checkpoint
[near 37] resumed from checkpoint
[near 45] resumed from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.50 lp=-3.31
   ISO                      acc=0.67 lp=-2.79
   RAND1K                   acc=0.33 lp=-2.50
   SR_BOUND@0.5             acc=0.00 lp=-5.46
   SR_CB@0.5                acc=0.17 lp=-4.18
   TRUE                     acc=0.00 lp=-5.68
   timing FULL                 143.43s/sample
   timing ISO                  1.34s/sample
   timing ISO_encode           96.81s/sample
   timing RAND1K               384.50s/sample
   timing SR_BOUND@0.5         178.34s/sample
   timing SR_CB@0.5            201.93s/sample
   timing TRUE                 1721.00s/sample
[clean 5] t=957s nlook=0 n=7833 FULL:1 ISO:0 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:1 | FULL=140.3s ISO_encode=100.1s ISO=1.2s RAND1K=369.8s SR_BOUND@0.5=147.6s SR_CB@0.5=198.3s
[clean 13] t=1846s nlook=0 n=7632 FULL:0 ISO:0 RAND1K:0 SR_BOUND@0.5:1 SR_CB@0.5:0 | FULL=114.1s ISO_encode=86.7s ISO=0.9s RAND1K=343.3s SR_BOUND@0.5=157.0s SR_CB@0.5=186.4s
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 5] resumed from checkpoint
[near 13] resumed from checkpoint
[near 21] resumed from checkpoint
[near 29] resumed from checkpoint
[near 37] resumed from checkpoint
[near 45] resumed from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.50 lp=-3.31
   ISO                      acc=0.67 lp=-2.79
   RAND1K                   acc=0.33 lp=-2.50
   SR_BOUND@0.5             acc=0.00 lp=-5.46
   SR_CB@0.5                acc=0.17 lp=-4.18
   TRUE                     acc=0.00 lp=-5.68
   timing FULL                 143.43s/sample
   timing ISO                  1.34s/sample
   timing ISO_encode           96.81s/sample
   timing RAND1K               384.50s/sample
   timing SR_BOUND@0.5         178.34s/sample
   timing SR_CB@0.5            201.93s/sample
   timing TRUE                 1721.00s/sample
[clean 5] resumed from checkpoint
[clean 13] resumed from checkpoint
[clean 21] t=2945s nlook=0 n=7707 FULL:0 TRUE:0 ISO:0 RAND1K:0 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=146.1s ISO_encode=112.5s TRUE=1886.9s ISO=1.1s RAND1K=370.8s SR_BOUND@0.5=200.6s SR_CB@0.5=226.9s
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 5] resumed from checkpoint
[near 13] resumed from checkpoint
[near 21] resumed from checkpoint
[near 29] resumed from checkpoint
[near 37] resumed from checkpoint
[near 45] resumed from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.50 lp=-3.31
   ISO                      acc=0.67 lp=-2.79
   RAND1K                   acc=0.33 lp=-2.50
   SR_BOUND@0.5             acc=0.00 lp=-5.46
   SR_CB@0.5                acc=0.17 lp=-4.18
   TRUE                     acc=0.00 lp=-5.68
   timing FULL                 143.43s/sample
   timing ISO                  1.34s/sample
   timing ISO_encode           96.81s/sample
   timing RAND1K               384.50s/sample
   timing SR_BOUND@0.5         178.34s/sample
   timing SR_CB@0.5            201.93s/sample
   timing TRUE                 1721.00s/sample
[clean 5] resumed from checkpoint
[clean 13] resumed from checkpoint
[clean 21] resumed from checkpoint
[clean 29] t=960s nlook=0 n=7668 FULL:1 ISO:0 RAND1K:1 SR_BOUND@0.5:1 SR_CB@0.5:0 | FULL=126.8s ISO_encode=102.9s ISO=1.1s RAND1K=370.6s SR_BOUND@0.5=141.1s SR_CB@0.5=217.4s
--- Qwen/Qwen2.5-1.5B-Instruct clean L=8000 n=4 mean_lookalikes=0.0
   FULL                     acc=0.50 lp=-1.12
   ISO                      acc=0.00 lp=-2.92
   RAND1K                   acc=0.50 lp=-1.90
   SR_BOUND@0.5             acc=0.50 lp=-3.68
   SR_CB@0.5                acc=0.25 lp=-7.67
   TRUE                     acc=0.00 lp=-2.03
   timing FULL                 131.84s/sample
   timing ISO                  1.07s/sample
   timing ISO_encode           100.55s/sample
   timing RAND1K               363.62s/sample
   timing SR_BOUND@0.5         161.60s/sample
   timing SR_CB@0.5            207.23s/sample
   timing TRUE                 1886.90s/sample
DONE
```

```
{"Qwen/Qwen2.5-1.5B-Instruct": {"near": {"agg": {"FULL": {"acc": 0.5, "lp": -3.31185519695282, "n": 6}, "ISO": {"acc": 0.6666666666666666, "lp": -2.7916454365476966, "n": 6}, "RAND1K": {"acc": 0.3333333333333333, "lp": -2.4953724055861435, "n": 6}, "SR_BOUND@0.5": {"acc": 0.0, "lp": -5.458970427513123, "n": 6}, "SR_CB@0.5": {"acc": 0.16666666666666666, "lp": -4.175112562874953, "n": 6}, "TRUE": {"acc": 0.0, "lp": -5.678968667984009, "n": 2}}, "rows": [{"FULL": [-7.452282428741455, 0], "nlook": 4, "n": 7655, "seed": 5005, "i": 5, "timing": {"FULL": 139.6846616268158, "ISO_encode": 92.84522128105164, "ISO": 1.4118285179138184, "RAND1K": 352.3712763786316, "SR_BOUND@0.5": 156.64124608039856, "SR_CB@0.5": 193.0488338470459}, "ISO": [-9.441617965698242, 0], "RAND1K": [-6.849780082702637, 0], "SR_BOUND@0.5_frac": 0.5000653167864141, "SR_BOUND@0.5": [-11.643807411193848, 0], "SR_CB@0.5_frac": 0.5000653167864141, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-8.030600547790527, 0]}, {"FULL": [-0.1396542191505432, 1], "nlook": 4, "n": 7618, "seed": 5013, "i": 13, "timing": {"FULL": 131.17252945899963, "ISO_encode": 88.34044432640076, "ISO": 1.224266529083252, "RAND1K": 424.94445157051086, "SR_BOUND@0.5": 183.9272813796997, "SR_CB@0.5": 185.5075807571411}, "ISO": [-1.4584296941757202, 1], "RAND1K": [-3.504978656768799, 0], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-5.286474227905273, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-5.496859073638916, 0]}, {"FULL": [-6.96187162399292, 0], "nlook": 4, "n": 7684, "seed": 5021, "i": 21, "timing": {"FULL": 161.96883010864258, "ISO_encode": 107.86283159255981, "TRUE": 1705.8873717784882, "ISO": 1.3500521183013916, "RAND1K": 381.70407462120056, "SR_BOUND@0.5": 208.19883251190186, "SR_CB@0.5": 221.74060368537903}, "TRUE": [-7.001840114593506, 0], "ISO": [-1.6723065376281738, 1], "RAND1K": [-2.03989315032959, 0], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-4.500432968139648, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-3.428379535675049, 0]}, {"FULL": [-0.14190632104873657, 1], "nlook": 4, "n": 7658, "seed": 5029, "i": 29, "timing": {"FULL": 154.8340175151825, "ISO_encode": 96.1446521282196, "ISO": 1.3923821449279785, "RAND1K": 371.2997839450836, "SR_BOUND@0.5": 154.5426528453827, "SR_CB@0.5": 214.9641194343567}, "ISO": [-2.1367554664611816, 0], "RAND1K": [-2.375011920928955, 0], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-2.3656580448150635, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-2.542762279510498, 0]}, {"FULL": [-0.784281849861145, 1], "nlook": 4, "n": 7610, "seed": 5037, "i": 37, "timing": {"FULL": 127.86143279075623, "ISO_encode": 99.50487732887268, "ISO": 1.452355146408081, "RAND1K": 411.9400794506073, "SR_BOUND@0.5": 179.28894996643066, "SR_CB@0.5": 199.24515795707703}, "ISO": [-0.00215798057615757, 1], "RAND1K": [-0.010098790749907494, 1], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-4.861040115356445, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.031452640891075134, 1]}, {"FULL": [-4.391134738922119, 0], "nlook": 4, "n": 7726, "seed": 5045, "i": 45, "timing": {"FULL": 145.0403184890747, "ISO_encode": 96.18011593818665, "TRUE": 1736.1050770282745, "ISO": 1.2028789520263672, "RAND1K": 364.7426495552063, "SR_BOUND@0.5": 187.41142392158508, "SR_CB@0.5": 197.05847835540771}, "TRUE": [-4.356097221374512, 0], "ISO": [-2.038604974746704, 1], "RAND1K": [-0.19247183203697205, 1], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-4.096409797668457, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-5.520621299743652, 0]}], "timing": {"FULL": 143.42696499824524, "ISO": 1.3389605681101482, "ISO_encode": 96.81302376588185, "RAND1K": 384.5003859202067, "SR_BOUND@0.5": 178.33506445089975, "SR_CB@0.5": 201.92746233940125, "TRUE": 1720.9962244033813}}, "clean": {"agg": {"FULL": {"acc": 0.5, "lp": -1.1155695712659508, "n": 4}, "ISO": {"acc": 0.0, "lp": -2.9170101284980774, "n": 4}, "RAND1K": {"acc": 0.5, "lp": -1.9038211479783058, "n": 4}, "SR_BOUND@0.5": {"acc": 0.5, "lp": -3.6784617947414517, "n": 4}, "SR_CB@0.5": {"acc": 0.25, "lp": -7.666315883398056, "n": 4}, "TRUE": {"acc": 0.0, "lp": -2.0325465202331543, "n": 1}}, "rows": [{"FULL": [-0.007804141379892826, 1], "nlook": 0, "n": 7833, "seed": 9005, "i": 5, "timing": {"FULL": 140.29058146476746, "ISO_encode": 100.13042736053467, "ISO": 1.2122228145599365, "RAND1K": 369.7795162200928, "SR_BOUND@0.5": 147.6404049396515, "SR_CB@0.5": 198.266752243042}, "ISO": [-3.4909615516662598, 0], "RAND1K": [-0.5021618604660034, 1], "SR_BOUND@0.5_frac": 0.4999361674964892, "SR_BOUND@0.5": [-6.543996810913086, 0], "SR_CB@0.5_frac": 0.4999361674964892, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.6131995916366577, 1]}, {"FULL": [-2.362980365753174, 0], "nlook": 0, "n": 7632, "seed": 9013, "i": 13, "timing": {"FULL": 114.0941174030304, "ISO_encode": 86.66323041915894, "ISO": 0.9103107452392578, "RAND1K": 343.29067277908325, "SR_BOUND@0.5": 157.0350365638733, "SR_CB@0.5": 186.3784556388855}, "ISO": [-2.9064536094665527, 0], "RAND1K": [-2.6017422676086426, 0], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-0.05656743794679642, 1], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-8.885931968688965, 0]}, {"FULL": [-2.0780997276306152, 0], "nlook": 0, "n": 7707, "seed": 9021, "i": 21, "timing": {"FULL": 146.11948013305664, "ISO_encode": 112.47906684875488, "TRUE": 1886.896064043045, "ISO": 1.0726728439331055, "RAND1K": 370.8092074394226, "SR_BOUND@0.5": 200.5805435180664, "SR_CB@0.5": 226.85831236839294}, "TRUE": [-2.0325465202331543, 0], "ISO": [-3.886040687561035, 0], "RAND1K": [-4.4802398681640625, 0], "SR_BOUND@0.5_frac": 0.5000648760866745, "SR_BOUND@0.5": [-8.073773384094238, 0], "SR_CB@0.5_frac": 0.5000648760866745, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-7.656948089599609, 0]}, {"FULL": [-0.013394050300121307, 1], "nlook": 0, "n": 7668, "seed": 9029, "i": 29, "timing": {"FULL": 126.84851336479187, "ISO_encode": 102.93685913085938, "ISO": 1.0754413604736328, "RAND1K": 370.5995862483978, "SR_BOUND@0.5": 141.14115166664124, "SR_CB@0.5": 217.43111276626587}, "ISO": [-1.384584665298462, 0], "RAND1K": [-0.03114059567451477, 1], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-0.039509546011686325, 1], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-13.509183883666992, 0]}], "timing": {"FULL": 131.8381730914116, "ISO": 1.0676619410514832, "ISO_encode": 100.55239593982697, "RAND1K": 363.6197456717491, "SR_BOUND@0.5": 161.5992841720581, "SR_CB@0.5": 207.23365825414658, "TRUE": 1886.896064043045}}}}
```

Bottom line: in this 2-CPU bf16 run the `near` (lookalike) split does not show a repair win — FULL 0.50 acc, ISO 0.67, RAND1K 0.33, SR_CB@0.5 0.17, TRUE 0.00 over 6 samples — and on `clean`, FULL/RAND1K/SR_BOUND are 0.50 with ISO/TRUE at 0.00 over 4 samples. Shard-sized samples (n=6 and n=4), so treat these as directional; an fp32 run on a ≥16 GB machine would be needed to match the configured setting exactly.