"""Merge Capy shard outputs for exp11a and exp11b and compute paired statistics."""
from __future__ import annotations

import json
import math
import os
import re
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
    n01 = n10 = paired = 0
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


def extract_json_from_md(text: str) -> dict:
    # Find fenced code blocks and try parsing JSON containing "near" and "clean"
    blocks = re.findall(r"```(?:json)?\s*\n(.*?)\n```", text, flags=re.DOTALL)
    for b in reversed(blocks):
        b = b.strip()
        if b.startswith("{") and '"near"' in b and '"clean"' in b:
            try:
                return json.loads(b)
            except json.JSONDecodeError:
                pass
    # Fallback: find first '{' to last '}'
    lo = text.find('{"')
    hi = text.rfind("}")
    if lo != -1 and hi != -1 and hi > lo:
        return json.loads(text[lo : hi + 1])
    raise ValueError("Could not extract e2e.json from shard markdown")


def fmt_p(p: float) -> str:
    if p < 1e-3:
        return f"{p:.1e}"
    return f"{p:.3g}"


def merge_arm(arm: str) -> dict:
    arm_dir = os.path.join(ROOT, f"results/exp11cpu/{arm}")
    shards = sorted(
        f for f in os.listdir(arm_dir) if re.match(r"^shard\d+\.md$", f)
    )
    near_rows, clean_rows = [], []
    model_name = None
    for sf in shards:
        txt = open(os.path.join(arm_dir, sf)).read()
        data = extract_json_from_md(txt)
        for m, mdata in data.items():
            model_name = m
            near_rows.extend(mdata["near"]["rows"])
            clean_rows.extend(mdata["clean"]["rows"])
    near_rows.sort(key=lambda r: r.get("i", r.get("seed", 0)))
    clean_rows.sort(key=lambda r: r.get("i", r.get("seed", 0)))
    merged = {"model": model_name, "near": near_rows, "clean": clean_rows}
    out_path = os.path.join(arm_dir, "merged_rows.json")
    with open(out_path, "w") as f:
        json.dump(merged, f, indent=2)
    print(f"[arm {arm}] merged {len(shards)} shards -> near={len(near_rows)}, clean={len(clean_rows)} ({out_path})")
    return merged


def analyze_arm(arm: str, merged: dict) -> dict:
    print(f"\n================ ARM {arm} ({merged['model']}) ================")
    out = {"model": merged["model"], "near": {}, "clean": {}, "timing": {}}
    all_rows = merged["near"] + merged["clean"]
    tkeys = sorted({k for r in all_rows for k in r.get("timing", {})})
    for k in tkeys:
        vals = [r["timing"][k] for r in all_rows if k in r.get("timing", {})]
        out["timing"][k] = sum(vals) / len(vals) if vals else 0.0
    print("Mean CPU time (s/sample):", {k: round(v, 1) for k, v in out["timing"].items()})

    for ctx in ("near", "clean"):
        rows = merged[ctx]
        # Discover method keys in order
        keys = []
        for r in rows:
            for k, v in r.items():
                if isinstance(v, list) and len(v) == 2 and k not in keys:
                    keys.append(k)
        print(f"\n-- {ctx} (n={len(rows)}) --")
        for k in keys:
            vals = [int(r[k][1]) for r in rows if k in r]
            lps = [float(r[k][0]) for r in rows if k in r]
            n = len(vals)
            acc = sum(vals) / n
            lo, hi = wilson(acc, n)
            mc_iso = mcnemar_exact(rows, k, "ISO") if k != "ISO" else None
            mc_full = mcnemar_exact(rows, k, "FULL") if k != "FULL" else None
            out[ctx][k] = {
                "acc": acc,
                "correct": sum(vals),
                "n": n,
                "ci95": [lo, hi],
                "lp": sum(lps) / n,
                "vs_iso": mc_iso,
                "vs_full": mc_full,
            }
            p_iso = fmt_p(mc_iso["p"]) if mc_iso else "-"
            p_full = fmt_p(mc_full["p"]) if mc_full else "-"
            print(
                f"  {k:16s} {acc:.2f} ({sum(vals):2d}/{n:2d}) [{lo:.2f}, {hi:.2f}] "
                f"lp={sum(lps)/n:+.2f} | vs ISO p={p_iso:8s} | vs FULL p={p_full}"
            )
    stats_path = os.path.join(ROOT, f"results/exp11cpu/{arm}/stats.json")
    with open(stats_path, "w") as f:
        json.dump(out, f, indent=2)
    return out


def main():
    for arm in ("a", "b"):
        arm_dir = os.path.join(ROOT, f"results/exp11cpu/{arm}")
        if not os.path.isdir(arm_dir):
            continue
        merged = merge_arm(arm)
        analyze_arm(arm, merged)


if __name__ == "__main__":
    main()
