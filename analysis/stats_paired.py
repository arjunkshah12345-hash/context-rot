"""Paired significance tests for the paper.

End-to-end: exact McNemar (binomial on discordant pairs) and Wilcoxon
signed-rank on per-sample log-prob differences, using
results/exp8cpu/merged_rows.json (same samples per method).

Earlier transplant experiments only store aggregate accuracies, so those
comparisons remain unpaired Fisher exact tests (conservative relative to
paired McNemar).

Usage: python3 analysis/stats_paired.py
"""
from __future__ import annotations

import json
import math
import os
from math import comb

ROOT = os.path.expanduser("~/Projects/context-rot")


def wilson(p: float, n: int, z: float = 1.96) -> tuple[float, float]:
    if n <= 0:
        return (0.0, 1.0)
    den = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, center - half), min(1.0, center + half))


def mcnemar_exact(rows, key_a: str, key_b: str) -> dict:
    """Exact two-sided McNemar: Binomial(n01+n10, 0.5) on discordant pairs."""
    n01 = n10 = 0  # a wrong b correct; a correct b wrong
    paired = 0
    for r in rows:
        if key_a not in r or key_b not in r:
            continue
        ca, cb = int(r[key_a][1]), int(r[key_b][1])
        paired += 1
        if ca == 0 and cb == 1:
            n01 += 1
        elif ca == 1 and cb == 0:
            n10 += 1
    n = n01 + n10
    if n == 0:
        p = 1.0
    else:
        k = min(n01, n10)
        p = min(1.0, 2.0 * sum(comb(n, i) for i in range(0, k + 1)) / (2**n))
    return {"n_paired": paired, "b_only": n01, "a_only": n10, "n_discordant": n, "p": p}


def wilcoxon_lp(rows, key_a: str, key_b: str) -> dict:
    from scipy.stats import wilcoxon

    diffs = []
    for r in rows:
        if key_a not in r or key_b not in r:
            continue
        diffs.append(float(r[key_a][0]) - float(r[key_b][0]))
    nz = [d for d in diffs if d != 0.0]
    out = {
        "n_paired": len(diffs),
        "mean_diff": (sum(diffs) / len(diffs)) if diffs else float("nan"),
        "n_nonzero": len(nz),
    }
    if len(nz) < 1:
        out.update(stat=None, p=1.0)
        return out
    stat, p = wilcoxon(nz)
    out.update(stat=float(stat), p=float(p))
    return out


def fmt_p(p: float) -> str:
    if p < 1e-8:
        return f"{p:.1e}"
    if p < 1e-3:
        return f"{p:.1e}"
    return f"{p:.3g}"


def main():
    path = os.path.join(ROOT, "results", "exp8cpu", "merged_rows.json")
    data = json.load(open(path))
    near, clean = data["near"], data["clean"]

    comps_near = [
        ("CONTRAST vs ISO", "CONTRAST_CHUNK_raw", "ISO_CHUNK_raw"),
        ("CONTRAST vs RAND", "CONTRAST_CHUNK_raw", "RAND_CHUNK_raw"),
        ("RAND vs ISO", "RAND_CHUNK_raw", "ISO_CHUNK_raw"),
        ("SHARED vs ISO", "SHARED_CHUNK_raw", "ISO_CHUNK_raw"),
        ("FULL vs ISO", "FULL", "ISO_CHUNK_raw"),
        ("FULL vs RAND", "FULL", "RAND_CHUNK_raw"),
    ]
    comps_clean = [
        ("FULL vs ISO", "FULL", "ISO_CHUNK_raw"),
    ]

    print("=== End-to-end McNemar (exact) + Wilcoxon on log-prob ===")
    results = {"near": {}, "clean": {}, "wilson": {}, "note": (
        "Earlier transplant experiments lack per-sample rows; "
        "reported Fisher exact tests there are unpaired and conservative."
    )}
    for ctx, rows, comps in [("near", near, comps_near), ("clean", clean, comps_clean)]:
        print(f"\n-- {ctx} (n={len(rows)}) --")
        for name, a, b in comps:
            m = mcnemar_exact(rows, a, b)
            w = wilcoxon_lp(rows, a, b)
            results[ctx][name] = {"mcnemar": m, "wilcoxon": w}
            print(
                f"{name}: McNemar p={fmt_p(m['p'])} "
                f"(discordant {m['n_discordant']}: {a.split('_')[0]}-only={m['a_only']}, "
                f"{b.split('_')[0]}-only={m['b_only']}); "
                f"Wilcoxon p={fmt_p(w['p'])}, mean Δlp={w['mean_diff']:+.3f}"
            )

    # Wilson intervals for e2e table cells
    methods = [
        ("FULL", "FULL", None),
        ("TRUE", "TRUE_CHUNK_raw", None),
        ("ISO", "ISO_CHUNK_raw", "ISO_CHUNK_shift"),
        ("SHARED", "SHARED_CHUNK_raw", "SHARED_CHUNK_shift"),
        ("CONTRAST", "CONTRAST_CHUNK_raw", "CONTRAST_CHUNK_shift"),
        ("RAND", "RAND_CHUNK_raw", "RAND_CHUNK_shift"),
    ]
    print("\n=== Wilson 95% CIs for e2e accuracies ===")
    for ctx, rows in [("near", near), ("clean", clean)]:
        results["wilson"][ctx] = {}
        for label, raw_k, shift_k in methods:
            cell = {}
            for tag, key in [("raw", raw_k), ("shift", shift_k)]:
                if key is None:
                    continue
                vals = [int(r[key][1]) for r in rows if key in r]
                if not vals:
                    continue
                n = len(vals)
                p = sum(vals) / n
                lo, hi = wilson(p, n)
                cell[tag] = {"p": p, "n": n, "lo": lo, "hi": hi}
                print(f"{ctx} {label} {tag}: {p:.2f} [{lo:.2f}, {hi:.2f}] (n={n})")
            results["wilson"][ctx][label] = cell

    out = os.path.join(ROOT, "analysis", "stats_paired.json")
    with open(out, "w") as fh:
        json.dump(results, fh, indent=2)
    print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
