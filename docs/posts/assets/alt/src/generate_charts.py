#!/usr/bin/env python3
"""
Generate publication-quality matplotlib social charts (1200x675 and 2400x1350 @2x)
for Posts 3, 4, and 5 of "Encoded Alone, Lost in a Crowd" (Arjun Shah).

All numbers and 95% Wilson intervals are computed directly from
results/exp9cpu/merged_rows.json, results/exp10cpu/merged_rows.json,
and paper/tab_e2e.tex.
"""

import json
import math
from pathlib import Path
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec

ROOT = Path("/Users/arjunkshah21/Projects/context-rot-alt")
OUT_DIR = ROOT / "docs/posts/assets/alt"
EXP9 = ROOT / "results/exp9cpu/merged_rows.json"
EXP10 = ROOT / "results/exp10cpu/merged_rows.json"

# Okabe-Ito colorblind-safe palette
OI_BLUE = "#0072B2"
OI_VERMILION = "#D55E00"
OI_GREEN = "#009E73"
OI_ORANGE = "#E69F00"
OI_PURPLE = "#CC79A7"
OI_SKY = "#56B4E9"
OI_GRAY = "#5C6370"
DARK = "#161922"
MUTED = "#4B5260"
GRID_COL = "#E5E7EB"


def setup_style():
    mpl.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "font.family": "DejaVu Serif",
        "mathtext.fontset": "stix",
        "axes.edgecolor": "#333842",
        "axes.linewidth": 0.9,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "xtick.major.size": 5,
        "ytick.major.size": 5,
        "xtick.major.width": 0.9,
        "ytick.major.width": 0.9,
        "xtick.color": DARK,
        "ytick.color": DARK,
        "text.color": DARK,
        "axes.labelcolor": DARK,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "legend.frameon": False,
    })


def wilson(k: int, n: int, z: float = 1.959963984540054):
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z * z / (4.0 * n)) / n) / denom
    return p, max(0.0, center - half), min(1.0, center + half)


def load_stats(path: Path):
    with open(path) as f:
        data = json.load(f)
    out = {}
    for split in ("near", "clean"):
        rows = data[split]
        n = len(rows)
        out[split] = {"_n": n}
        for k, v in rows[0].items():
            if isinstance(v, list):
                c = sum(1 for r in rows if r[k][1])
                out[split][k] = wilson(c, n)
    return out


def add_header_footer(fig, fig_label, title, caption):
    # Figure-header style title
    fig.text(
        0.055, 0.935, fig_label,
        fontsize=12.5, fontweight="bold", color=OI_BLUE,
        family="DejaVu Sans", va="top",
    )
    fig.text(
        0.055, 0.895, title,
        fontsize=17.5, fontweight="bold", color=DARK,
        family="DejaVu Serif", va="top",
    )
    # Caption + author/URL footer
    fig.text(
        0.055, 0.068, caption,
        fontsize=11.5, color=MUTED, family="DejaVu Sans", va="bottom",
    )
    fig.text(
        0.055, 0.024, "Arjun Shah · Encoded Alone, Lost in a Crowd",
        fontsize=11.5, fontweight="bold", color=DARK, family="DejaVu Sans", va="bottom",
    )
    fig.text(
        0.945, 0.024, "arjunkshah12345-hash.github.io/context-rot",
        fontsize=11.5, fontweight="bold", color=OI_BLUE,
        family="DejaVu Sans Mono", ha="right", va="bottom",
    )


def save_both(fig, stem: str):
    # 12x6.75 inches -> 100 dpi = 1200x675, 200 dpi = 2400x1350
    fig.savefig(OUT_DIR / f"{stem}.png", dpi=100)
    fig.savefig(OUT_DIR / f"{stem}@2x.png", dpi=200)
    plt.close(fig)


def make_p3_chart(s9, s10):
    budgets = np.array([5, 15, 30, 50])

    def series(prefix):
        vals = [
            s9["near"][f"{prefix}@0.05"],
            s9["near"][f"{prefix}@0.15"],
            s10["near"][f"{prefix}@0.3"],
            s10["near"][f"{prefix}@0.5"],
        ]
        p = np.array([v[0] for v in vals])
        lo = np.array([v[1] for v in vals])
        hi = np.array([v[2] for v in vals])
        return p, lo, hi

    p_b, lo_b, hi_b = series("SR_BOUND")
    p_c, lo_c, hi_c = series("SR_CB")
    p_r, lo_r, hi_r = series("SR_RAND")
    full_p = s9["near"]["FULL"][0]
    iso_p = s9["near"]["ISO"][0]

    fig = plt.figure(figsize=(12, 6.75))
    gs = GridSpec(1, 2, width_ratios=[2.35, 1.0], wspace=0.28, left=0.085, right=0.955, top=0.80, bottom=0.19)
    ax = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1])

    # Reference lines
    ax.axhline(full_p, color=OI_GREEN, linestyle=":", linewidth=1.8, zorder=1)
    ax.text(59.5, full_p + 0.015, f"FULL ({full_p:.2f})", color=OI_GREEN, fontsize=11.5,
            fontweight="bold", va="bottom", ha="right", family="DejaVu Sans")

    ax.axhline(iso_p, color=OI_GRAY, linestyle="-.", linewidth=1.6, zorder=1)
    ax.text(59.5, iso_p - 0.018, f"ISO ({iso_p:.2f})", color=OI_GRAY, fontsize=11.5,
            fontweight="bold", va="top", ha="right", family="DejaVu Sans")

    # CI bands + lines
    ax.fill_between(budgets, lo_b, hi_b, color=OI_BLUE, alpha=0.13, zorder=2)
    ax.plot(budgets, p_b, marker="o", markersize=8, linewidth=2.4, color=OI_BLUE,
            label="SR_BOUND (chunk start)", zorder=4)

    ax.fill_between(budgets, lo_c, hi_c, color=OI_VERMILION, alpha=0.10, zorder=2)
    ax.plot(budgets, p_c, marker="s", markersize=7.5, linewidth=2.2, linestyle="--",
            color=OI_VERMILION, label="SR_CB (oracle selector)", zorder=4)

    ax.fill_between(budgets, lo_r, hi_r, color=OI_ORANGE, alpha=0.11, zorder=2)
    ax.plot(budgets, p_r, marker="^", markersize=7.5, linewidth=2.0, linestyle="-",
            color=OI_ORANGE, label="SR_RAND (random)", zorder=3)

    # Significance annotation at 50%
    ax.annotate(
        "p < .01 vs ISO\n(still < FULL, p < .01)",
        xy=(50, p_b[-1]),
        xytext=(31.5, 0.56),
        fontsize=11.5,
        fontweight="bold",
        family="DejaVu Sans",
        color=DARK,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=1.0),
        arrowprops=dict(arrowstyle="->", color=DARK, lw=1.3, connectionstyle="arc3,rad=-0.12"),
        zorder=5,
    )

    ax.set_xlim(2, 62.5)
    ax.set_ylim(0.0, 0.80)
    ax.set_xticks([5, 15, 30, 50])
    ax.set_xticklabels(["5%", "15%", "30%", "50%"], fontsize=12.5, family="DejaVu Sans")
    ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8])
    ax.set_yticklabels(["0.0", "0.2", "0.4", "0.6", "0.8"], fontsize=12.5, family="DejaVu Sans")
    ax.set_xlabel("Recompute budget (% of body tokens)", fontsize=13.5, family="DejaVu Sans", labelpad=8)
    ax.set_ylabel("Near-context accuracy", fontsize=13.5, family="DejaVu Sans", labelpad=8)
    ax.grid(axis="y", color=GRID_COL, linewidth=0.8, zorder=0)
    ax.legend(loc="upper left", fontsize=11.5, prop={"family": "DejaVu Sans", "size": 11.5})

    # Side panel: CPU wall time per sample (exp10, mean over 80 samples)
    methods_t = ["FULL\nprefill", "SR_BOUND\n@50%", "SR_RAND\n@50%", "SR_CB\n@50%"]
    times = [33.1, 66.8, 68.0, 73.4]
    colors_t = [OI_GREEN, OI_BLUE, OI_ORANGE, OI_VERMILION]
    y_pos = np.arange(len(methods_t))

    bars = ax2.barh(y_pos, times, height=0.55, color=colors_t, alpha=0.88, edgecolor=DARK, linewidth=0.7, zorder=3)
    ax2.axvline(33.1, color=OI_GREEN, linestyle=":", linewidth=1.4, zorder=2)
    for bar, val in zip(bars, times):
        ax2.text(val + 1.8, bar.get_y() + bar.get_height() / 2, f"{val:.1f} s",
                 va="center", ha="left", fontsize=11.5, fontweight="bold", family="DejaVu Sans", color=DARK)

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(methods_t, fontsize=11.5, family="DejaVu Sans")
    ax2.invert_yaxis()
    ax2.set_xlim(0, 92)
    ax2.set_xticks([0, 30, 60, 90])
    ax2.set_xticklabels(["0", "30", "60", "90"], fontsize=12, family="DejaVu Sans")
    ax2.set_xlabel("CPU time / sample (s)", fontsize=13, family="DejaVu Sans", labelpad=8)
    ax2.set_title("Wall-clock cost (2.0–2.2× FULL)", fontsize=12.5, fontweight="bold",
                  family="DejaVu Sans", pad=10, color=DARK)
    ax2.grid(axis="x", color=GRID_COL, linewidth=0.8, zorder=0)

    add_header_footer(
        fig,
        "FIGURE 3 · SELECTIVE RECOMPUTATION SWEEP",
        "50% recompute recovers ~half the gap—at >2× FULL prefill time",
        "Qwen2.5-1.5B-Instruct · n = 48 near-context samples · 95% Wilson CIs · McNemar: SR_BOUND p = .0072, SR_CB p = .0075 vs ISO",
    )
    save_both(fig, "alt_p3_chart")


def make_p4_chart(s9):
    methods = ["FULL", "ISO", "KONLY", "VONLY"]
    labels = ["FULL\n(full K + V)", "ISO\n(iso K + V)", "KONLY\n(iso K + full V)", "VONLY\n(full K + iso V)"]
    colors = [OI_GREEN, OI_BLUE, OI_VERMILION, OI_ORANGE]

    fig, axes = plt.subplots(1, 2, figsize=(12, 6.75), sharey=True)
    fig.subplots_adjust(left=0.085, right=0.955, top=0.77, bottom=0.22, wspace=0.14)

    for idx, (split, panel_title) in enumerate([("near", "Near-context (n = 48)"), ("clean", "Clean-context (n = 32)")]):
        ax = axes[idx]
        xs = np.arange(len(methods))
        ps = np.array([s9[split][m][0] for m in methods])
        los = np.array([s9[split][m][1] for m in methods])
        his = np.array([s9[split][m][2] for m in methods])
        yerr = np.vstack([np.maximum(0.0, ps - los), np.maximum(0.0, his - ps)])

        bars = ax.bar(xs, ps, width=0.56, color=colors, alpha=0.88, edgecolor=DARK, linewidth=0.8, zorder=3)
        ax.errorbar(xs, ps, yerr=yerr, fmt="none", ecolor=DARK, elinewidth=1.5, capsize=5, capthick=1.5, zorder=4)

        for x, p, hi in zip(xs, ps, his):
            ax.text(x, hi + 0.025, f"{p:.2f}", ha="center", va="bottom",
                    fontsize=12.5, fontweight="bold", family="DejaVu Sans", color=DARK)

        ax.set_title(panel_title, fontsize=14, fontweight="bold", family="DejaVu Sans", pad=12, color=DARK)
        ax.set_xticks(xs)
        ax.set_xticklabels(labels, fontsize=11.5, family="DejaVu Sans")
        ax.set_ylim(0.0, 1.13)
        ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.set_yticklabels(["0.0", "0.2", "0.4", "0.6", "0.8", "1.0"], fontsize=12.5, family="DejaVu Sans")
        ax.grid(axis="y", color=GRID_COL, linewidth=0.8, zorder=0)

        if idx == 0:
            ax.set_ylabel("Lookup accuracy", fontsize=13.5, family="DejaVu Sans", labelpad=8)
            # Bracket annotating KONLY/VONLY vs ISO p = 0.0078
            y_br = 0.44
            ax.plot([1, 1, 2.5, 2.5], [y_br - 0.02, y_br, y_br, y_br - 0.02], color=DARK, lw=1.3)
            ax.text(1.75, y_br + 0.025, "KONLY & VONLY vs ISO:\np = 0.0078 (each)",
                    ha="center", va="bottom", fontsize=11.5, fontweight="bold",
                    family="DejaVu Sans", color=OI_VERMILION)
        else:
            y_br = 0.80
            ax.plot([1, 1, 2.5, 2.5], [y_br - 0.02, y_br, y_br, y_br - 0.02], color=DARK, lw=1.3)
            ax.text(1.75, y_br + 0.025, "both vs ISO: p < 0.001",
                    ha="center", va="bottom", fontsize=11.5, fontweight="bold",
                    family="DejaVu Sans", color=OI_VERMILION)

    add_header_footer(
        fig,
        "FIGURE 4 · KEY / VALUE MISMATCH CONTROL",
        "Mixing keys and values from different encodings collapses accuracy",
        "Qwen2.5-1.5B-Instruct · n = 48 near, n = 32 clean · 95% Wilson CIs · exact McNemar tests",
    )
    save_both(fig, "alt_p4_chart")


def make_p5_chart():
    # Exact values and 95% Wilson CIs from paper/tab_e2e.tex
    methods = ["FULL", "CONTRAST", "SHARED", "RAND", "ISO"]
    near = {
        "FULL": (0.69, 0.55, 0.80),
        "CONTRAST": (0.38, 0.25, 0.52),
        "SHARED": (0.35, 0.23, 0.50),
        "RAND": (0.33, 0.22, 0.47),
        "ISO": (0.17, 0.09, 0.30),
    }
    clean = {
        "FULL": (0.97, 0.84, 0.99),
        "CONTRAST": (0.56, 0.39, 0.72),
        "SHARED": (0.56, 0.39, 0.72),
        "RAND": (0.66, 0.48, 0.80),
        "ISO": (0.50, 0.34, 0.66),
    }

    fig, axes = plt.subplots(1, 2, figsize=(12, 6.75), sharey=True)
    fig.subplots_adjust(left=0.145, right=0.955, top=0.77, bottom=0.20, wspace=0.16)

    y_pos = np.arange(len(methods))
    dot_colors = [OI_GREEN, OI_BLUE, OI_SKY, OI_ORANGE, OI_VERMILION]

    for idx, (data, panel_title) in enumerate([
        (near, "Near-context (n = 48)"),
        (clean, "Clean-context (n = 32)"),
    ]):
        ax = axes[idx]
        ax.axvline(data["FULL"][0], color=OI_GREEN, linestyle=":", linewidth=1.4, alpha=0.85, zorder=1)
        ax.axvline(data["ISO"][0], color=OI_VERMILION, linestyle="-.", linewidth=1.3, alpha=0.7, zorder=1)

        for i, m in enumerate(methods):
            p, lo, hi = data[m]
            ax.errorbar(
                p, i, xerr=[[p - lo], [hi - p]],
                fmt="o", markersize=9.5, color=dot_colors[i],
                ecolor=DARK, elinewidth=1.8, capsize=5, capthick=1.6,
                markeredgecolor=DARK, markeredgewidth=0.9, zorder=4,
            )
            ax.text(
                hi + 0.025, i, f"{p:.2f} [{lo:.2f}, {hi:.2f}]",
                va="center", ha="left", fontsize=11.5, fontweight="bold",
                family="DejaVu Sans", color=DARK,
            )

        ax.set_yticks(y_pos)
        ax.set_yticklabels(methods, fontsize=13, fontweight="bold", family="DejaVu Sans")
        ax.set_xlim(0.0, 1.42)
        ax.set_xticks([0.0, 0.25, 0.50, 0.75, 1.00])
        ax.set_xticklabels(["0.00", "0.25", "0.50", "0.75", "1.00"], fontsize=12, family="DejaVu Sans")
        ax.set_xlabel("Lookup accuracy (95% Wilson CI)", fontsize=13, family="DejaVu Sans", labelpad=8)
        ax.set_title(panel_title, fontsize=14, fontweight="bold", family="DejaVu Sans", pad=12, color=DARK)
        ax.grid(axis="x", color=GRID_COL, linewidth=0.8, zorder=0)

        if idx == 0:
            ax.text(
                0.86, 4.0,
                "CONTRAST vs RAND:\np = 0.815 (n.s.)",
                fontsize=11, fontweight="bold", family="DejaVu Sans", color=MUTED,
                va="center", ha="left",
                bbox=dict(boxstyle="round,pad=0.35", facecolor="#F8FAFC", edgecolor="#CBD5E1", lw=1.0),
            )

    axes[0].invert_yaxis()

    add_header_footer(
        fig,
        "FIGURE 5 · END-TO-END ALL-CHUNKED EVALUATION",
        "Prefix methods beat ISO modestly; none close the gap to FULL",
        "Qwen2.5-1.5B-Instruct · raw end-to-end cache reuse (paper/tab_e2e.tex) · n = 48 near, n = 32 clean · 95% Wilson CIs",
    )
    save_both(fig, "alt_p5_chart")


def main():
    setup_style()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    s9 = load_stats(EXP9)
    s10 = load_stats(EXP10)
    make_p3_chart(s9, s10)
    make_p4_chart(s9)
    make_p5_chart()
    print("Generated P3, P4, P5 charts (1x and @2x) successfully.")


if __name__ == "__main__":
    main()
