Job is alive and progressing (3 of 5 clean samples in, ~2 min per sample, so ~4–6 more minutes).

`ps aux | grep e2e.py`:
- `2468 /bin/bash -lc cd ~/exp && ... python3 e2e.py > run.out 2>&1`
- `2482 ... python3 e2e.py` — 302% CPU, 8.9 GB RSS, running since 22:59

`tail -20 ~/exp/run.out` (last lines, minus the ~88 KB tokenizer warning that precedes them):

```
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=0
[selfcheck-nopad seg 69] K=1.14e-05 Kref=3.19e+02
[selfcheck-nopad seg 5] K=9.06e-06 Kref=3.19e+02
[selfcheck seg 207 off 6501] rel max err K=0.0000 V=0.0000
[selfcheck seg 69 off 2171] rel max err K=0.0000 V=0.0000
[selfcheck seg 5 off 120] rel max err K=0.0000 V=0.0000
[selfcheck S=ALL recompute] rel max err K=2.8755e-06 V=9.6969e-06 lp_full=-0.2565 lp_rc=-0.2565 dlp=0.0000
[selfcheck S=ALL] PASS (oracle note: SR_CB uses FULL vs ISO layer-1 deviation = SR_CB_ORACLE)
[near 0] t=190s nlook=4 n=6497 FULL:0 ISO:0 | FULL=97.1s ISO_encode=91.9s ISO=0.8s
[near 1] t=397s nlook=4 n=6324 FULL:1 ISO:1 | FULL=101.6s ISO_encode=104.4s ISO=0.9s
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=2 mean_lookalikes=4.0
   FULL                     acc=0.50 lp=-1.71
   ISO                      acc=0.50 lp=-1.45
   timing FULL                 99.38s/sample
   timing ISO                  0.89s/sample
   timing ISO_encode           98.15s/sample
[clean 0] t=596s nlook=0 n=6289 FULL:1 ISO:1 | FULL:103.5s ISO_encode=94.8s ISO=1.2s
[clean 1] t=793s nlook=0 n=6370 FULL:1 ISO:1 | FULL:99.3s ISO_encode=96.1s ISO=1.1s
```

`~/exp/out/log.txt` right now (1184 bytes, verbatim):

```
=== Qwen/Qwen2.5-1.5B-Instruct task=prose layers=28 H=24 K_CHUNK=12 TRUE_EVERY=0
[selfcheck-nopad seg 69] K=1.14e-05 Kref=3.19e+02
[selfcheck-nopad seg 5] K=9.06e-06 Kref=3.19e+02
[selfcheck seg 207 off 6501] rel max err K=0.0000 V=0.0000
[selfcheck seg 69 off 2171] rel max err K=0.0000 V=0.0000
[selfcheck seg 5 off 120] rel max err K=0.0000 V=0.0000
[selfcheck S=ALL recompute] rel max err K=2.8755e-06 V=9.6969e-06 lp_full=-0.2565 lp_rc=-0.2565 dlp=0.0000
[selfcheck S=ALL] PASS (oracle note: SR_CB uses FULL vs ISO layer-1 deviation = SR_CB_ORACLE)
[near 0] t=190s nlook=4 n=6497 FULL:0 ISO:0 | FULL:97.1s ISO_encode=91.9s ISO=0.8s
[near 1] t=397s nlook=4 n=6324 FULL:1 ISO:1 | FULL:101.6s ISO_encode=104.4s ISO=0.9s
--- Qwen/Qwen2.5-1.5B-Instruct near L=8000 n=2 mean_lookalikes=4.0
   FULL                     acc=0.50 lp=-1.71
   ISO                      acc=0.50 lp=-1.45
   timing FULL                 99.38s/sample
   timing ISO                  0.89s/sample
   timing ISO_encode           98.15s/sample
[clean 0] t=596s nlook=0 n=6289 FULL:1 ISO:1 | FULL:103.5s ISO_encode=94.8s ISO=1.2s
[clean 1] t=793s nlook=0 n=6370 FULL:1 ISO:1 | FULL:99.3s ISO_encode=96.1s ISO=1.1s
```

No traceback, no DONE yet. I'm continuing to wait for the run to finish and will report the full log and `out/e2e.json` then.