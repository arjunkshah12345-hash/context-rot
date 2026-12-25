"""exp11 (generalization) stats: accuracy, Wilson 95% CI, exact paired McNemar.

Reads any mix of
  * partial_{near,clean}.json  ({"ctx":..., "rows":[...]})
  * e2e.json                    ({model: {ctx: {"rows":[...]}}})
from the given files, deduplicates rows by (ctx, i) (later files win), and
prints a markdown table plus a LaTeX tabular.

Usage: python3 analysis/exp11_stats.py OUT_PREFIX file1.json [file2.json ...]
"""
from __future__ import annotations

import json
import math
import sys
from math import comb

ORDER = ["FULL", "TRUE", "ISO", "RAND1K", "KONLY", "VONLY",
         "SR_RAND@0.5", "SR_BOUND@0.5", "SR_CB@0.5",
         "ISO_POS", "PAD1K", "RAND250", "RAND4K"]


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - h), min(1.0, c + h)


def mcnemar(a: list[int], b: list[int]) -> float:
    """Exact two-sided McNemar on paired 0/1 lists."""
    n01 = sum(1 for x, y in zip(a, b) if x == 0 and y == 1)
    n10 = sum(1 for x, y in zip(a, b) if x == 1 and y == 0)
    n = n01 + n10
    if n == 0:
        return 1.0
    k = min(n01, n10)
    p = 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, p)


def load(paths):
    rows = {}
    for p in paths:
        d = json.load(open(p))
        if "rows" in d and "ctx" in d:
            for r in d["rows"]:
                rows[(d["ctx"], r["i"])] = r
        else:
            for model, res in d.items():
                for ctx in ("near", "clean"):
                    for r in res.get(ctx, {}).get("rows", []):
                        rows[(ctx, r["i"])] = r
    return rows


def fmt_p(p: float) -> str:
    if p != p:
        return "--"
    return f"{p:.2g}" if p >= 1e-3 else f"{p:.1e}"


def main():
    out, paths = sys.argv[1], sys.argv[2:]
    rows = load(paths)
    md, tex, js = [], [], {}
    for ctx in ("near", "clean"):
        rs = [r for (c, _), r in sorted(rows.items()) if c == ctx]
        if not rs:
            continue
        md.append(f"\n### {ctx} (n={len(rs)} samples)\n")
        md.append("| method | acc | k/n | 95% CI | p vs ISO | p vs FULL | s/sample |")
        md.append("|---|---|---|---|---|---|---|")
        js[ctx] = {}
        for m in ORDER:
            sub = [r for r in rs if m in r]
            if not sub:
                continue
            k = sum(int(r[m][1]) for r in sub)
            n = len(sub)
            lo, hi = wilson(k, n)
            p_iso = mcnemar([int(r[m][1]) for r in sub], [int(r["ISO"][1]) for r in sub]) if m != "ISO" else float("nan")
            p_full = mcnemar([int(r[m][1]) for r in sub], [int(r["FULL"][1]) for r in sub]) if m != "FULL" else float("nan")
            t = [r["timing"][m] for r in sub if m in r.get("timing", {})]
            tm = sum(t) / len(t) if t else float("nan")
            md.append(f"| {m} | {k/n:.2f} | {k}/{n} | [{lo:.2f}, {hi:.2f}] | {fmt_p(p_iso)} | {fmt_p(p_full)} | {tm:.1f} |")
            tex.append((ctx, m, k, n, lo, hi, p_iso, p_full))
            js[ctx][m] = dict(k=k, n=n, acc=k / n, ci=[lo, hi], p_vs_iso=p_iso, p_vs_full=p_full, sec=tm)
        if "ISO_encode" in rs[0].get("timing", {}):
            te = [r["timing"]["ISO_encode"] for r in rs]
            md.append(f"\nISO encode: {sum(te)/len(te):.1f} s/sample")
    open(out + ".md", "w").write("\n".join(md) + "\n")
    json.dump(js, open(out + ".json", "w"), indent=1)
    lines = [r"\begin{tabular}{llrrcc}", r"\toprule",
             r"Ctx & Method & Acc & $k/n$ & $p$ vs ISO & $p$ vs FULL\\", r"\midrule"]
    last = None
    for ctx, m, k, n, lo, hi, pi, pf in tex:
        if last and ctx != last:
            lines.append(r"\midrule")
        last = ctx
        name = m.replace("_", r"\_").replace("@0.5", "@50\\%")
        lines.append(f"{ctx} & {name} & {k/n:.2f} & {k}/{n} & {fmt_p(pi)} & {fmt_p(pf)}\\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    open(out + ".tex", "w").write("\n".join(lines) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
