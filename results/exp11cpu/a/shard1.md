I couldn't get this experiment to complete: the cloud machine is being reset every ~15–27 minutes, while one sample of this CPU job takes ~40 minutes.

What happened:

- Reconstructed `e2e.py` from the base64 (the inline copy was mangled in transit, so I rebuilt it in pieces, verified it compiles, and it ran fine).
- `pip` in this image is PEP-668 managed, so installs needed `--user --break-system-packages`. torch 2.16.0+cpu and transformers 5.2.0 installed.
- The medium machine (8 GB) was OOM-killed loading the 2B model in fp32, so I replaced it with an `ultra` machine (8 CPU, 32 GB) and ran your exact env (`DEV=cpu OUT=~/exp/out MODELS=ibm-granite/granite-3.3-2b-instruct TASK=directory N_EVAL=48 N_CLEAN=32 L=8000 METHODS=ISO,RAND1K,KONLY,VONLY,SR_RAND,SR_BOUND,SR_CB BUDGETS=0.5 TRUE_EVERY=3 SHARD=1 NSHARD=8`).
- The first run produced one full sample and then died with the machine: `[near 1] t=2415s nlook=4 n=9947 FULL:1 ISO:1 RAND1K:1 KONLY:0 VONLY:0 SR_RAND@0.5:1 SR_BOUND@0.5:1 SR_CB@0.5:1 | FULL=203.3s ISO_encode=158.1s ISO=3.2s RAND1K=457.3s KONLY=5.8s VONLY=4.7s SR_RAND@0.5=599.7s SR_BOUND@0.5=476.2s SR_CB@0.5=506.2s`. That is ~40 min for 1 of 10 samples (6 near + 4 clean), so ~7 hours total.
- Uptime resets observed: boot 00:26 → reset 01:58, 01:58 → 02:23, 02:24 → 02:44, 02:44 → 02:59, 02:59 → 03:26, 03:26 → 03:53. Each reset kills the Python process mid-sample, so no sample ever finishes after the first one. I added per-sample resume (`out/rows_*.json`) so completed samples survive a restart, but no window has been long enough to finish another sample.
- Because the job never reached `DONE`, `out/e2e.json` was never written; `out/log.txt` currently holds only repeated header lines from the restarts.

Current `out/log.txt` (verbatim, all that exists):

```
=== ibm-granite/granite-3.3-2b-instruct task=directory layers=40 H=54 K_CHUNK=40 TRUE_EVERY=3
=== ibm-granite/granite-3.3-2b-instruct task=directory layers=40 H=54 K_CHUNK=40 TRUE_EVERY=3
=== ibm-granite/granite-3.3-2b-instruct task=directory layers=40 H=54 K_CHUNK=40 TRUE_EVERY=3
=== ibm-granite/granite-3.3-2b-instruct task=directory layers=40 H=54 K_CHUNK=40 TRUE_EVERY=3
```

`out/e2e.json` does not exist.

To get a finished result, one of these needs to change: a machine that stays up long enough (~7 h continuous for this shard), a GPU (the same config there would be minutes), or a reduced config (fewer samples or shorter context) that fits inside a ~25-minute window. Tell me which and I'll run it.