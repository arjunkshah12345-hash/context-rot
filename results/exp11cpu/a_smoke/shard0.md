Status check at ~28 min in — the job is still on its first sample and healthy:

```
user  2492  ... /bin/bash -lc cd ~/exp && ... python3 e2e.py > run.out 2>&1
user  2506 634% CPU  54.6% mem  18.0 GB RSS  python3 e2e.py
```

`run.out` tail shows the self-checks passed; no `DONE`, no traceback:

```
=== ibm-granite/granite-3.3-2b-instruct task=directory layers=40 H=54 K_CHUNK=40 TRUE_EVERY=0
[selfcheck-nopad seg 232] K=6.68e-05 Kref=3.79e+01
[selfcheck-nopad seg 5]  K=2.10e-05 Kref=3.79e+01
[selfcheck seg 696 off 9870] rel max err K=0.0000 V=0.0000
[selfcheck seg 232 off 3246] rel max err K=0.0000 V=0.0000
[selfcheck seg 5  off 67]   rel max err K=0.0000 V=0.0000
[selfcheck S=ALL recompute] rel max err K=1.3677e-05 V=3.7698e-05 lp_full=-0.0020 lp_rc=-0.0020 dlp=0.0000
[selfcheck S=ALL] PASS (oracle note: SR_CB uses FULL vs ISO layer-1 deviation = SR_CB_ORACLE)
```

`~/exp/out/log.txt` is exactly those same 7 lines (568 bytes, last written 23:20); `out/e2e.json` does not exist yet. Continuing to wait for `DONE`.