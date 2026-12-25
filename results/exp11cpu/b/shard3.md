Experiment finished (DONE reached). Brief context: the 8 GB CPU machine OOM-killed the original fp32 run (peak 6.9 GB) and the machine rebooted every ~10–25 min, so I ran the model in bfloat16 on CPU with per-sample/per-batch checkpoint-resume so it could survive restarts. The final log and JSON are complete below.

```
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] t=381s nlook=4 n=7661 FULL:1 TRUE:1 ISO:0 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=12.7s ISO_encode=1.2s TRUE=3.2s ISO=1.6s RAND1K=3.4s SR_BOUND@0.5=173.2s SR_CB@0.5=185.7s
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] t=149s nlook=4 n=7707 FULL:1 ISO:0 RAND1K:1 SR_BOUND@0.5:1 SR_CB@0.5:1 | FULL=10.8s ISO_encode=1.0s ISO=1.5s RAND1K=3.2s SR_BOUND@0.5=2.8s SR_CB@0.5=129.4s
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] t=648s nlook=4 n=7606 FULL:0 ISO:0 RAND1K:0 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=12.3s ISO_encode=2.3s ISO=1.8s RAND1K=303.9s SR_BOUND@0.5=165.3s SR_CB@0.5=162.5s
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] t=297s nlook=4 n=7679 FULL:1 TRUE:1 ISO:1 RAND1K:0 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=13.6s ISO_encode=1.9s TRUE=3.5s ISO=1.2s RAND1K=5.2s SR_BOUND@0.5=73.5s SR_CB@0.5=198.1s
[near 35] t=1103s nlook=4 n=7597 FULL:0 ISO:1 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=101.2s ISO_encode=83.3s ISO=1.3s RAND1K=315.6s SR_BOUND@0.5=140.6s SR_CB@0.5=163.7s
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] restored from checkpoint
[near 35] restored from checkpoint
[near 43] t=809s nlook=4 n=7785 FULL:1 ISO:1 RAND1K:1 SR_BOUND@0.5:1 SR_CB@0.5:1 | FULL=119.2s ISO_encode=76.4s ISO=0.9s RAND1K=275.6s SR_BOUND@0.5=144.6s SR_CB@0.5=192.5s
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.67 lp=-1.39
   TRUE                     acc=1.00 lp=-0.25
   ISO                      acc=0.50 lp=-2.45
   RAND1K                   acc=0.67 lp=-2.47
   SR_BOUND@0.5             acc=0.33 lp=-4.35
   SR_CB@0.5                acc=0.33 lp=-2.93
   timing FULL                 44.99s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           27.69s/sample
   timing RAND1K               151.15s/sample
   timing SR_BOUND@0.5         116.67s/sample
   timing SR_CB@0.5            171.97s/sample
   timing TRUE                 3.38s/sample
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] restored from checkpoint
[near 35] restored from checkpoint
[near 43] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.67 lp=-1.39
   TRUE                     acc=1.00 lp=-0.25
   ISO                      acc=0.50 lp=-2.45
   RAND1K                   acc=0.67 lp=-2.47
   SR_BOUND@0.5             acc=0.33 lp=-4.35
   SR_CB@0.5                acc=0.33 lp=-2.93
   timing FULL                 44.99s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           27.69s/sample
   timing RAND1K               151.15s/sample
   timing SR_BOUND@0.5         116.67s/sample
   timing SR_CB@0.5            171.97s/sample
   timing TRUE                 3.38s/sample
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] restored from checkpoint
[near 35] restored from checkpoint
[near 43] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.67 lp=-1.39
   TRUE                     acc=1.00 lp=-0.25
   ISO                      acc=0.50 lp=-2.45
   RAND1K                   acc=0.67 lp=-2.47
   SR_BOUND@0.5             acc=0.33 lp=-4.35
   SR_CB@0.5                acc=0.33 lp=-2.93
   timing FULL                 44.99s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           27.69s/sample
   timing RAND1K               151.15s/sample
   timing SR_BOUND@0.5         116.67s/sample
   timing SR_CB@0.5            171.97s/sample
   timing TRUE                 3.38s/sample
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] restored from checkpoint
[near 35] restored from checkpoint
[near 43] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.67 lp=-1.39
   TRUE                     acc=1.00 lp=-0.25
   ISO                      acc=0.50 lp=-2.45
   RAND1K                   acc=0.67 lp=-2.47
   SR_BOUND@0.5             acc=0.33 lp=-4.35
   SR_CB@0.5                acc=0.33 lp=-2.93
   timing FULL                 44.99s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           27.69s/sample
   timing RAND1K               151.15s/sample
   timing SR_BOUND@0.5         116.67s/sample
   timing SR_CB@0.5            171.97s/sample
   timing TRUE                 3.38s/sample
[clean 3] t=317s nlook=0 n=7700 FULL:1 TRUE:1 ISO:1 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=28.5s ISO_encode=1.4s TRUE=5.2s ISO=1.2s RAND1K=4.2s SR_BOUND@0.5=82.3s SR_CB@0.5=194.0s
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] restored from checkpoint
[near 35] restored from checkpoint
[near 43] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.67 lp=-1.39
   TRUE                     acc=1.00 lp=-0.25
   ISO                      acc=0.50 lp=-2.45
   RAND1K                   acc=0.67 lp=-2.47
   SR_BOUND@0.5             acc=0.33 lp=-4.35
   SR_CB@0.5                acc=0.33 lp=-2.93
   timing FULL                 44.99s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           27.69s/sample
   timing RAND1K               151.15s/sample
   timing SR_BOUND@0.5         116.67s/sample
   timing SR_CB@0.5            171.97s/sample
   timing TRUE                 3.38s/sample
[clean 3] restored from checkpoint
[clean 11] t=158s nlook=0 n=7664 FULL:1 ISO:1 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:0 | FULL=17.6s ISO_encode=1.2s ISO=1.9s RAND1K=3.4s SR_BOUND@0.5=3.5s SR_CB@0.5=130.9s
[clean 19] t=921s nlook=0 n=7619 FULL:1 ISO:1 RAND1K:0 SR_BOUND@0.5:1 SR_CB@0.5:0 | FULL=104.7s ISO_encode=94.6s ISO=1.0s RAND1K=320.2s SR_BOUND@0.5=108.6s SR_CB@0.5=133.6s
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] restored from checkpoint
[near 35] restored from checkpoint
[near 43] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.67 lp=-1.39
   TRUE                     acc=1.00 lp=-0.25
   ISO                      acc=0.50 lp=-2.45
   RAND1K                   acc=0.67 lp=-2.47
   SR_BOUND@0.5             acc=0.33 lp=-4.35
   SR_CB@0.5                acc=0.33 lp=-2.93
   timing FULL                 44.99s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           27.69s/sample
   timing RAND1K               151.15s/sample
   timing SR_BOUND@0.5         116.67s/sample
   timing SR_CB@0.5            171.97s/sample
   timing TRUE                 3.38s/sample
[clean 3] restored from checkpoint
[clean 11] restored from checkpoint
[clean 19] restored from checkpoint
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] restored from checkpoint
[near 35] restored from checkpoint
[near 43] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.67 lp=-1.39
   TRUE                     acc=1.00 lp=-0.25
   ISO                      acc=0.50 lp=-2.45
   RAND1K                   acc=0.67 lp=-2.47
   SR_BOUND@0.5             acc=0.33 lp=-4.35
   SR_CB@0.5                acc=0.33 lp=-2.93
   timing FULL                 44.99s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           27.69s/sample
   timing RAND1K               151.15s/sample
   timing SR_BOUND@0.5         116.67s/sample
   timing SR_CB@0.5            171.97s/sample
   timing TRUE                 3.38s/sample
[clean 3] restored from checkpoint
[clean 11] restored from checkpoint
[clean 19] restored from checkpoint
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] restored from checkpoint
[near 35] restored from checkpoint
[near 43] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.67 lp=-1.39
   TRUE                     acc=1.00 lp=-0.25
   ISO                      acc=0.50 lp=-2.45
   RAND1K                   acc=0.67 lp=-2.47
   SR_BOUND@0.5             acc=0.33 lp=-4.35
   SR_CB@0.5                acc=0.33 lp=-2.93
   timing FULL                 44.99s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           27.69s/sample
   timing RAND1K               151.15s/sample
   timing SR_BOUND@0.5         116.67s/sample
   timing SR_CB@0.5            171.97s/sample
   timing TRUE                 3.38s/sample
[clean 3] restored from checkpoint
[clean 11] restored from checkpoint
[clean 19] restored from checkpoint
[clean 27] t=364s nlook=0 n=7587 FULL:1 TRUE:1 ISO:1 RAND1K:1 SR_BOUND@0.5:0 SR_CB@0.5:1 | FULL=26.9s ISO_encode=1.6s TRUE=3.6s ISO=1.3s RAND1K=3.6s SR_BOUND@0.5=133.2s SR_CB@0.5=193.4s
--- Qwen/Qwen2.5-1.5B-Instruct clean L=8000 n=4 mean_lookalikes=0.0
   FULL                     acc=1.00 lp=-0.01
   TRUE                     acc=1.00 lp=-0.01
   ISO                      acc=1.00 lp=-0.26
   RAND1K                   acc=0.75 lp=-1.61
   SR_BOUND@0.5             acc=0.25 lp=-3.00
   SR_CB@0.5                acc=0.25 lp=-2.24
   timing FULL                 44.42s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           24.71s/sample
   timing RAND1K               82.85s/sample
   timing SR_BOUND@0.5         81.90s/sample
   timing SR_CB@0.5            162.98s/sample
   timing TRUE                 4.39s/sample
DONE
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] restored from checkpoint
[near 35] restored from checkpoint
[near 43] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.67 lp=-1.39
   TRUE                     acc=1.00 lp=-0.25
   ISO                      acc=0.50 lp=-2.45
   RAND1K                   acc=0.67 lp=-2.47
   SR_BOUND@0.5             acc=0.33 lp=-4.35
   SR_CB@0.5                acc=0.33 lp=-2.93
   timing FULL                 44.99s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           27.69s/sample
   timing RAND1K               151.15s/sample
   timing SR_BOUND@0.5         116.67s/sample
   timing SR_CB@0.5            171.97s/sample
   timing TRUE                 3.38s/sample
[clean 3] restored from checkpoint
[clean 11] restored from checkpoint
[clean 19] restored from checkpoint
[clean 27] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct clean L=8000 n=4 mean_lookalikes=0.0
   FULL                     acc=1.00 lp=-0.01
   TRUE                     acc=1.00 lp=-0.01
   ISO                      acc=1.00 lp=-0.26
   RAND1K                   acc=0.75 lp=-1.61
   SR_BOUND@0.5             acc=0.25 lp=-3.00
   SR_CB@0.5                acc=0.25 lp=-2.24
   timing FULL                 44.42s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           24.71s/sample
   timing RAND1K               82.85s/sample
   timing SR_BOUND@0.5         81.90s/sample
   timing SR_CB@0.5            162.98s/sample
   timing TRUE                 4.39s/sample
DONE
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] restored from checkpoint
[near 35] restored from checkpoint
[near 43] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.67 lp=-1.39
   TRUE                     acc=1.00 lp=-0.25
   ISO                      acc=0.50 lp=-2.45
   RAND1K                   acc=0.67 lp=-2.47
   SR_BOUND@0.5             acc=0.33 lp=-4.35
   SR_CB@0.5                acc=0.33 lp=-2.93
   timing FULL                 44.99s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           27.69s/sample
   timing RAND1K               151.15s/sample
   timing SR_BOUND@0.5         116.67s/sample
   timing SR_CB@0.5            171.97s/sample
   timing TRUE                 3.38s/sample
[clean 3] restored from checkpoint
[clean 11] restored from checkpoint
[clean 19] restored from checkpoint
[clean 27] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct clean L=8000 n=4 mean_lookalikes=0.0
   FULL                     acc=1.00 lp=-0.01
   TRUE                     acc=1.00 lp=-0.01
   ISO                      acc=1.00 lp=-0.26
   RAND1K                   acc=0.75 lp=-1.61
   SR_BOUND@0.5             acc=0.25 lp=-3.00
   SR_CB@0.5                acc=0.25 lp=-2.24
   timing FULL                 44.42s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           24.71s/sample
   timing RAND1K               82.85s/sample
   timing SR_BOUND@0.5         81.90s/sample
   timing SR_CB@0.5            162.98s/sample
   timing TRUE                 4.39s/sample
DONE
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] restored from checkpoint
[near 35] restored from checkpoint
[near 43] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.67 lp=-1.39
   TRUE                     acc=1.00 lp=-0.25
   ISO                      acc=0.50 lp=-2.45
   RAND1K                   acc=0.67 lp=-2.47
   SR_BOUND@0.5             acc=0.33 lp=-4.35
   SR_CB@0.5                acc=0.33 lp=-2.93
   timing FULL                 44.99s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           27.69s/sample
   timing RAND1K               151.15s/sample
   timing SR_BOUND@0.5         116.67s/sample
   timing SR_CB@0.5            171.97s/sample
   timing TRUE                 3.38s/sample
[clean 3] restored from checkpoint
[clean 11] restored from checkpoint
[clean 19] restored from checkpoint
[clean 27] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct clean L=8000 n=4 mean_lookalikes=0.0
   FULL                     acc=1.00 lp=-0.01
   TRUE                     acc=1.00 lp=-0.01
   ISO                      acc=1.00 lp=-0.26
   RAND1K                   acc=0.75 lp=-1.61
   SR_BOUND@0.5             acc=0.25 lp=-3.00
   SR_CB@0.5                acc=0.25 lp=-2.24
   timing FULL                 44.42s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           24.71s/sample
   timing RAND1K               82.85s/sample
   timing SR_BOUND@0.5         81.90s/sample
   timing SR_CB@0.5            162.98s/sample
   timing TRUE                 4.39s/sample
DONE
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] restored from checkpoint
[near 35] restored from checkpoint
[near 43] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.67 lp=-1.39
   TRUE                     acc=1.00 lp=-0.25
   ISO                      acc=0.50 lp=-2.45
   RAND1K                   acc=0.67 lp=-2.47
   SR_BOUND@0.5             acc=0.33 lp=-4.35
   SR_CB@0.5                acc=0.33 lp=-2.93
   timing FULL                 44.99s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           27.69s/sample
   timing RAND1K               151.15s/sample
   timing SR_BOUND@0.5         116.67s/sample
   timing SR_CB@0.5            171.97s/sample
   timing TRUE                 3.38s/sample
[clean 3] restored from checkpoint
[clean 11] restored from checkpoint
[clean 19] restored from checkpoint
[clean 27] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct clean L=8000 n=4 mean_lookalikes=0.0
   FULL                     acc=1.00 lp=-0.01
   TRUE                     acc=1.00 lp=-0.01
   ISO                      acc=1.00 lp=-0.26
   RAND1K                   acc=0.75 lp=-1.61
   SR_BOUND@0.5             acc=0.25 lp=-3.00
   SR_CB@0.5                acc=0.25 lp=-2.24
   timing FULL                 44.42s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           24.71s/sample
   timing RAND1K               82.85s/sample
   timing SR_BOUND@0.5         81.90s/sample
   timing SR_CB@0.5            162.98s/sample
   timing TRUE                 4.39s/sample
DONE
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=3
[near 3] restored from checkpoint
[near 11] restored from checkpoint
[near 19] restored from checkpoint
[near 27] restored from checkpoint
[near 35] restored from checkpoint
[near 43] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=6 mean_lookalikes=4.0
   FULL                     acc=0.67 lp=-1.39
   TRUE                     acc=1.00 lp=-0.25
   ISO                      acc=0.50 lp=-2.45
   RAND1K                   acc=0.67 lp=-2.47
   SR_BOUND@0.5             acc=0.33 lp=-4.35
   SR_CB@0.5                acc=0.33 lp=-2.93
   timing FULL                 44.99s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           27.69s/sample
   timing RAND1K               151.15s/sample
   timing SR_BOUND@0.5         116.67s/sample
   timing SR_CB@0.5            171.97s/sample
   timing TRUE                 3.38s/sample
[clean 3] restored from checkpoint
[clean 11] restored from checkpoint
[clean 19] restored from checkpoint
[clean 27] restored from checkpoint
--- Qwen/Qwen2.5-1.5B-Instruct clean L=8000 n=4 mean_lookalikes=0.0
   FULL                     acc=1.00 lp=-0.01
   TRUE                     acc=1.00 lp=-0.01
   ISO                      acc=1.00 lp=-0.26
   RAND1K                   acc=0.75 lp=-1.61
   SR_BOUND@0.5             acc=0.25 lp=-3.00
   SR_CB@0.5                acc=0.25 lp=-2.24
   timing FULL                 44.42s/sample
   timing ISO                  1.37s/sample
   timing ISO_encode           24.71s/sample
   timing RAND1K               82.85s/sample
   timing SR_BOUND@0.5         81.90s/sample
   timing SR_CB@0.5            162.98s/sample
   timing TRUE                 4.39s/sample
DONE
```

```json
{"Qwen/Qwen2.5-1.5B-Instruct": {"near": {"agg": {"FULL": {"acc": 0.6666666666666666, "lp": -1.3850251336892445, "n": 6}, "TRUE": {"acc": 1.0, "lp": -0.2529757097363472, "n": 2}, "ISO": {"acc": 0.5, "lp": -2.448606237769127, "n": 6}, "RAND1K": {"acc": 0.6666666666666666, "lp": -2.4689791053533554, "n": 6}, "SR_BOUND@0.5": {"acc": 0.3333333333333333, "lp": -4.352753706276417, "n": 6}, "SR_CB@0.5": {"acc": 0.3333333333333333, "lp": -2.930241648107767, "n": 6}}, "rows": [{"FULL": [-0.05113227665424347, 1], "nlook": 4, "n": 7661, "seed": 5003, "i": 3, "timing": {"FULL": 12.745845794677734, "ISO_encode": 1.1996443271636963, "TRUE": 3.2346370220184326, "ISO": 1.5780680179595947, "RAND1K": 3.4355742931365967, "SR_BOUND@0.5": 173.23564910888672, "SR_CB@0.5": 185.65545296669006}, "TRUE": [-0.07170473039150238, 1], "ISO": [-1.7337647676467896, 0], "RAND1K": [-0.19356437027454376, 1], "SR_BOUND@0.5_frac": 0.49993473436888136, "SR_BOUND@0.5": [-2.670363426208496, 0], "SR_CB@0.5_frac": 0.49993473436888136, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-1.487369179725647, 0]}, {"FULL": [-0.03091868758201599, 1], "nlook": 4, "n": 7707, "seed": 5011, "i": 11, "timing": {"FULL": 10.815179347991943, "ISO_encode": 1.0051417350769043, "ISO": 1.4504544734954834, "RAND1K": 3.164581060409546, "SR_BOUND@0.5": 2.772753953933716, "SR_CB@0.5": 129.41923189163208}, "ISO": [-3.3382225036621094, 0], "RAND1K": [-0.3976994752883911, 1], "SR_BOUND@0.5_frac": 0.5000648760866745, "SR_BOUND@0.5": [-0.10506193339824677, 1], "SR_CB@0.5_frac": 0.5000648760866745, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.7007603049278259, 1]}, {"FULL": [-2.4016876220703125, 0], "nlook": 4, "n": 7606, "seed": 5019, "i": 19, "timing": {"FULL": 12.334237575531006, "ISO_encode": 2.347778558731079, "ISO": 1.771141767501831, "RAND1K": 303.8785192966461, "SR_BOUND@0.5": 165.31446623802185, "SR_CB@0.5": 162.53783440589905}, "ISO": [-7.226995944976807, 0], "RAND1K": [-4.947973728179932, 0], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-6.32749080657959, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-5.838789939880371, 0]}, {"FULL": [-0.1586335152387619, 1], "nlook": 4, "n": 7679, "seed": 5027, "i": 27, "timing": {"FULL": 13.600499391555786, "ISO_encode": 1.8535270690917969, "TRUE": 3.5306270122528076, "ISO": 1.1989822387695312, "RAND1K": 5.203593730926514, "SR_BOUND@0.5": 73.5119149684906, "SR_CB@0.5": 198.06770014762878}, "TRUE": [-0.434246689081192, 1], "ISO": [-1.4545930624008179, 1], "RAND1K": [-8.054585456848145, 0], "SR_BOUND@0.5_frac": 0.5000651126448756, "SR_BOUND@0.5": [-10.794878005981445, 0], "SR_CB@0.5_frac": 0.5000651126448756, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-5.36839485168457, 0]}, {"FULL": [-5.198827266693115, 0], "nlook": 4, "n": 7597, "seed": 5035, "i": 35, "timing": {"FULL": 101.24803018569946, "ISO_encode": 83.31663680076599, "ISO": 1.2575840950012207, "RAND1K": 315.57745003700256, "SR_BOUND@0.5": 140.55384945869446, "SR_CB@0.5": 163.6740596294403}, "ISO": [-0.592941164970398, 1], "RAND1K": [-0.09920044243335724, 1], "SR_BOUND@0.5_frac": 0.49993418454653155, "SR_BOUND@0.5": [-4.707500457763672, 0], "SR_CB@0.5_frac": 0.49993418454653155, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-4.084768772125244, 0]}, {"FULL": [-0.46895143389701843, 1], "nlook": 4, "n": 7785, "seed": 5043, "i": 43, "timing": {"FULL": 119.20938849449158, "ISO_encode": 76.41741299629211, "ISO": 0.9419867992401123, "RAND1K": 275.6163103580475, "SR_BOUND@0.5": 144.63012218475342, "SR_CB@0.5": 192.46795916557312}, "ISO": [-0.34511998295783997, 1], "RAND1K": [-1.1208511590957642, 1], "SR_BOUND@0.5_frac": 0.49993577392421323, "SR_BOUND@0.5": [-1.5112276077270508, 1], "SR_CB@0.5_frac": 0.49993577392421323, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.10136684030294418, 1]}], "timing": {"FULL": 44.992196798324585, "ISO": 1.3663695653279622, "ISO_encode": 27.69002358118693, "RAND1K": 151.14600479602814, "SR_BOUND@0.5": 116.66979265213013, "SR_CB@0.5": 171.97037303447723, "TRUE": 3.38263201713562}}, "clean": {"agg": {"FULL": {"acc": 1.0, "lp": -0.005357642483431846, "n": 4}, "TRUE": {"acc": 1.0, "lp": -0.006182745564728975, "n": 2}, "ISO": {"acc": 1.0, "lp": -0.2607564777135849, "n": 4}, "RAND1K": {"acc": 0.75, "lp": -1.606710122898221, "n": 4}, "SR_BOUND@0.5": {"acc": 0.25, "lp": -2.9981504678726196, "n": 4}, "SR_CB@0.5": {"acc": 0.25, "lp": -2.238537975586951, "n": 4}}, "rows": [{"FULL": [-0.004082085099071264, 1], "nlook": 0, "n": 7700, "seed": 9003, "i": 3, "timing": {"FULL": 28.463310480117798, "ISO_encode": 1.4301633834838867, "TRUE": 5.184293508529663, "ISO": 1.2062571048736572, "RAND1K": 4.163850784301758, "SR_BOUND@0.5": 82.33248519897461, "SR_CB@0.5": 194.03374886512756}, "TRUE": [-0.0032943999394774437, 1], "ISO": [-0.25271302461624146, 1], "RAND1K": [-0.10221712291240692, 1], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-4.97435188293457, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-5.2614336013793945, 0]}, {"FULL": [-0.004521622322499752, 1], "nlook": 0, "n": 7664, "seed": 9011, "i": 11, "timing": {"FULL": 17.61171841621399, "ISO_encode": 1.2054593563079834, "ISO": 1.8851161003112793, "RAND1K": 3.3943581581115723, "SR_BOUND@0.5": 3.4851574897766113, "SR_CB@0.5": 130.85026025772095}, "ISO": [-0.20812366902828217, 1], "RAND1K": [-0.09945549815893173, 1], "SR_BOUND@0.5_frac": 0.5, "SR_BOUND@0.5": [-2.288001298904419, 0], "SR_CB@0.5_frac": 0.5, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-2.210850954055786, 0]}, {"FULL": [-0.0029257608111947775, 1], "nlook": 0, "n": 7619, "seed": 9019, "i": 19, "timing": {"FULL": 104.68204689025879, "ISO_encode": 94.60652923583984, "ISO": 1.031686782836914, "RAND1K": 320.1951856613159, "SR_BOUND@0.5": 108.61505317687988, "SR_CB@0.5": 133.62972593307495}, "ISO": [-0.5745115280151367, 1], "RAND1K": [-5.801581859588623, 0], "SR_BOUND@0.5_frac": 0.5000656254101589, "SR_BOUND@0.5": [-0.5859835147857666, 1], "SR_CB@0.5_frac": 0.5000656254101589, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-1.4675266742706299, 0]}, {"FULL": [-0.00990110170096159, 1], "nlook": 0, "n": 7587, "seed": 9027, "i": 27, "timing": {"FULL": 26.911876678466797, "ISO_encode": 1.5911517143249512, "TRUE": 3.5885891914367676, "ISO": 1.3493340015411377, "RAND1K": 3.637474775314331, "SR_BOUND@0.5": 133.18429398536682, "SR_CB@0.5": 193.40624237060547}, "TRUE": [-0.009071091189980507, 1], "ISO": [-0.00767768919467926, 1], "RAND1K": [-0.42358601093292236, 1], "SR_BOUND@0.5_frac": 0.5000659022011336, "SR_BOUND@0.5": [-4.144265174865723, 0], "SR_CB@0.5_frac": 0.5000659022011336, "SR_CB@0.5_selector": "SR_CB_ORACLE", "SR_CB@0.5": [-0.014340672641992569, 1]}], "timing": {"FULL": 44.41723811626434, "ISO": 1.368098497390747, "ISO_encode": 24.708325922489166, "RAND1K": 82.8477173447609, "SR_BOUND@0.5": 81.90424746274948, "SR_CB@0.5": 162.97999435663223, "TRUE": 4.386441349983215}}}}
```