"""Parse every experiment log into one tidy CSV and draw the paper figures.
Usage: python3 analysis/analyze.py   (from ~/Projects/context-rot; missing results are skipped)"""
import csv, os, re, glob
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

ROOT = os.path.expanduser("~/Projects/context-rot")
OUT = os.path.join(ROOT, "analysis")
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]  # fixed categorical order
INK, MUTED, GRID = "#1a1a19", "#6b6a64", "#e4e2dc"
SHORT = {"Qwen/Qwen2.5-1.5B-Instruct": "Qwen2.5-1.5B", "Qwen/Qwen2.5-3B-Instruct": "Qwen2.5-3B",
         "ibm-granite/granite-3.3-2b-instruct": "Granite-3.3-2B"}
MODEL_ORDER = ["Qwen2.5-1.5B", "Qwen2.5-3B", "Granite-3.3-2B"]

plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
                     "legend.frameon": False, "savefig.bbox": "tight", "savefig.dpi": 200})

rows = []  # exp, model, kind, L, cond, scope, mode, acc, lp


def add(**r):
    rows.append(r)


def logs(exp):
    return sorted(glob.glob(os.path.join(ROOT, "results", exp + "*", "log.txt")))


# exp2: "[near L=8000 n=32 ...] gap=..  long:acc=1.00,lp=-0.048  W:acc=..."
for f in logs("exp2"):
    if os.path.basename(os.path.dirname(f)) == "exp2":
        continue  # superseded by exp2a/b
    m = None
    for ln in open(f):
        h = re.match(r"=== (\S+)", ln)
        if h:
            m = SHORT.get(h.group(1), h.group(1)); continue
        h = re.match(r"\[(\w+) L=(\d+)", ln)
        if h and m:
            for c, a, lp in re.findall(r"(\S+):acc=([\d.]+),lp=(-?[\d.]+)", ln):
                add(exp="exp2", model=m, kind=h.group(1), L=int(h.group(2)), cond=c, scope="", mode="",
                    acc=float(a), lp=float(lp))

# exp3: "[near LT=30000 ...]" then "   S=   500 raw_block:0.22/-4.92  raw_tgt:..."
for f in logs("exp3"):
    m = kind = L = None
    for ln in open(f):
        h = re.match(r"=== (\S+)", ln)
        if h:
            m = SHORT.get(h.group(1), h.group(1)); continue
        h = re.match(r"\[(\w+) LT=(\d+) t=", ln)
        if h:
            kind, L = h.group(1), int(h.group(2)); continue
        h = re.match(r"\s+S=\s*(\d+) (.*)", ln)
        if h and m and kind:
            for mode, scope, a, lp in re.findall(r"(\w+)_(block|tgt):([\d.]+)/(-?[\d.]+)", h.group(2)):
                add(exp="exp3", model=m, kind=kind, L=L, cond=f"S{h.group(1)}", scope=scope, mode=mode,
                    acc=float(a), lp=float(lp))

# exp4-7: "[near LT=8000 t=..] long acc=.." then "   COND scope raw:0.81/-0.85  own:..."
for exp in ["exp4", "exp5", "exp6", "exp7"]:
    for f in logs(exp):
        m = kind = L = None
        for ln in open(f):
            h = re.match(r"=== (\S+)", ln)
            if h:
                m = SHORT.get(h.group(1), h.group(1)); continue
            h = re.match(r"\[(\w+) LT=(\d+) t=\d+s\] long acc=([\d.]+) lp=(-?[\d.]+)", ln)
            if h:
                kind, L = h.group(1), int(h.group(2))
                add(exp=exp, model=m, kind=kind, L=L, cond="LONG", scope="", mode="",
                    acc=float(h.group(3)), lp=float(h.group(4)))
                continue
            h = re.match(r"\s+(\S+)\s+(block|tgt)\s+(.*)", ln)
            if h and m and kind:
                for mode, a, lp in re.findall(r"(\w+):([\d.]+)/(-?[\d.]+)", h.group(3)):
                    add(exp=exp, model=m, kind=kind, L=L, cond=h.group(1), scope=h.group(2), mode=mode,
                        acc=float(a), lp=float(lp))

KEYS = ["exp", "model", "kind", "L", "cond", "scope", "mode", "acc", "lp"]
with open(os.path.join(OUT, "all_results.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, KEYS); w.writeheader(); w.writerows(rows)
print(f"{len(rows)} rows -> analysis/all_results.csv")


def get(**q):
    for r in rows:
        if all(r[k] == v for k, v in q.items()):
            return r["acc"]
    return None


def models_in(exp):
    seen = {r["model"] for r in rows if r["exp"] == exp}
    return [m for m in MODEL_ORDER if m in seen]


def wilson_ci(p, n, z=1.96):
    """95% Wilson score interval for a binomial proportion."""
    if n is None or n <= 0 or p is None:
        return (None, None)
    den = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / den
    half = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / den
    return (max(0.0, center - half), min(1.0, center + half))


# Per-condition evaluation counts from results/*/log.txt and JSON `n` fields.
N_BY_EXP = {"exp2": 32, "exp3": 32, "exp4": 48, "exp5": 48, "exp6": 48, "exp7": 48}


def yerr_wilson(p, n):
    lo, hi = wilson_ci(p, n)
    if lo is None:
        return None
    return [[p - lo], [hi - p]]


def grouped_bars(ax, groups, series, values, labels, colors=None, n=None):
    ns = len(series); width = 0.8 / ns
    for j, s in enumerate(series):
        xs = [i + (j - (ns - 1) / 2) * width for i in range(len(groups))]
        ys = [values.get((g, s)) for g in groups]
        plot_x, plot_y, yerr = [], [], [[], []]
        for x, y in zip(xs, ys):
            if y is None:
                continue
            plot_x.append(x); plot_y.append(y)
            if n:
                lo, hi = wilson_ci(y, n)
                yerr[0].append(max(0.0, y - lo)); yerr[1].append(max(0.0, hi - y))
        kwargs = dict(color=(colors or SERIES)[j], label=labels[j],
                      error_kw=dict(ecolor=INK, lw=0.8, capsize=2))
        if n and plot_y:
            ax.bar(plot_x, plot_y, width * 0.92, yerr=yerr, **kwargs)
        else:
            ax.bar(plot_x, plot_y, width * 0.92, color=(colors or SERIES)[j], label=labels[j])
    ax.set_xticks(range(len(groups))); ax.set_ylim(0, 1.05); ax.set_ylabel("accuracy")


# Fig 1 (exp2): where the damage lives — write vs read, keys vs values (near task, L=30000)
ms = models_in("exp2")
if ms:
    conds = [("long", "full long context"), ("R", "read short (long-written KV)"),
             ("A", "written w/ other same-length prefix"), ("W", "written w/o prefix"),
             ("W_K", "…keys only"), ("W_V", "…values only")]
    n1 = N_BY_EXP["exp2"]
    fig, axes = plt.subplots(1, len(ms), figsize=(3.2 * len(ms), 2.8), sharey=True, squeeze=False)
    for ax, m in zip(axes[0], ms):
        Lmax = max(r["L"] for r in rows if r["exp"] == "exp2" and r["model"] == m and r["kind"] == "near")
        vals = [get(exp="exp2", model=m, kind="near", L=Lmax, cond=c) for c, _ in conds]
        ys = [v or 0 for v in vals]
        yerr = [[], []]
        for y in ys:
            lo, hi = wilson_ci(y, n1)
            yerr[0].append(max(0.0, y - lo)); yerr[1].append(max(0.0, hi - y))
        ax.bar(range(len(conds)), ys, 0.7,
               color=[SERIES[0], SERIES[0], SERIES[0], SERIES[1], SERIES[1], SERIES[1]],
               yerr=yerr, error_kw=dict(ecolor=INK, lw=0.8, capsize=2))
        ax.set_xticks(range(len(conds))); ax.set_xticklabels([c for c, _ in conds], rotation=0)
        ax.set_title(f"{m}  (L={Lmax // 1000}k)", color=INK); ax.set_ylim(0, 1.05)
    axes[0][0].set_ylabel("accuracy")
    fig.text(0.5, -0.08, "  ·  ".join(f"{c}: {d}" for c, d in conds) + f"  ·  95% Wilson CI (n={n1})",
             ha="center", color=MUTED, fontsize=7)
    fig.savefig(os.path.join(OUT, "fig1_decomposition.pdf")); fig.savefig(os.path.join(OUT, "fig1_decomposition.png"))
    plt.close(fig)

# Fig 2 (exp3): accuracy vs source-prefix length, raw vs mean-shift (near task, LT=30000, target-line scope)
ms = models_in("exp3")
if ms:
    n3 = N_BY_EXP["exp3"]
    fig, axes = plt.subplots(1, len(ms), figsize=(3.2 * len(ms), 2.6), sharey=True, squeeze=False)
    for ax, m in zip(axes[0], ms):
        for j, (mode, lab) in enumerate([("raw", "raw transplant"), ("shift", "+ offline mean shift")]):
            pts = sorted((int(r["cond"][1:]), r["acc"]) for r in rows if r["exp"] == "exp3" and r["model"] == m
                         and r["kind"] == "near" and r["L"] == 30000 and r["scope"] == "tgt" and r["mode"] == mode)
            if pts:
                xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                yerr = [[], []]
                for y in ys:
                    lo, hi = wilson_ci(y, n3)
                    yerr[0].append(max(0.0, y - lo)); yerr[1].append(max(0.0, hi - y))
                ax.errorbar(xs, ys, yerr=yerr, fmt="-o", color=SERIES[j], lw=2, ms=4, label=lab,
                            ecolor=SERIES[j], elinewidth=0.8, capsize=2)
        ax.set_xscale("symlog", linthresh=500); ax.set_xticks([0, 500, 2000, 8000, 16000])
        ax.set_xticklabels(["0", "500", "2k", "8k", "16k"]); ax.set_title(m, color=INK)
        ax.set_xlabel("source prefix tokens")
        ax.set_ylim(0, 1.05)
    axes[0][0].set_ylabel("accuracy"); axes[0][-1].legend(loc="lower right")
    fig.savefig(os.path.join(OUT, "fig2_source_length.pdf")); fig.savefig(os.path.join(OUT, "fig2_source_length.png"))
    plt.close(fig)

# Fig 3 (exp5): which prefix rescues the transplant?  (near, block scope, best of raw/own per cond shown as raw & own)
ms = models_in("exp5")
if ms:
    conds = [("S0", "none"), ("ANC", "wiki"), ("ANCR", "records\nunrelated"),
             ("SAME", "records\ncompeting")]
    fig, axes = plt.subplots(2, len(ms), figsize=(3.2 * len(ms), 4.6), sharey=True, squeeze=False)
    for col, m in enumerate(ms):
        for row, L in enumerate([8000, 30000]):
            ax = axes[row][col]
            vals = {(c, mo): get(exp="exp5", model=m, kind="near", L=L, cond=c, scope="tgt", mode=mo)
                    for c, _ in conds for mo in ["raw", "own"]}
            grouped_bars(ax, [c for c, _ in conds], ["raw", "own"], vals, ["raw", "+ calibrated shift"],
                         n=N_BY_EXP["exp5"])
            ax.set_xticklabels([d for _, d in conds], fontsize=7)
            lg = get(exp="exp5", model=m, kind="near", L=L, cond="LONG")
            if lg is not None:
                ax.axhline(lg, color=MUTED, ls="--", lw=1); ax.text(-0.45, lg + 0.02, "full context", color=MUTED, fontsize=7, ha="left", va="bottom")
            ax.set_title(f"{m}  {L // 1000}k", color=INK)
    axes[0][0].legend(loc="center left", fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_prefix_type.pdf")); fig.savefig(os.path.join(OUT, "fig3_prefix_type.png"))
    plt.close(fig)

# Fig 4 (exp6): dose-response — fraction of competing-name lines in a 2k-token records prefix,
# plus a side panel: competitors sharing only the first name, only the last name, or both kinds (p=1)
ms = models_in("exp6")
if ms:
    dose = [("P0", 0), ("P02", .02), ("P10", .1), ("P30", .3), ("P100", 1)]
    fig, axes = plt.subplots(1, 4, figsize=(9.5, 3.0), sharey=True, gridspec_kw={"width_ratios": [3, 1.3, 3, 1.3]})
    for k, L in enumerate([8000, 30000]):
        ax, bx = axes[2 * k], axes[2 * k + 1]
        for j, m in enumerate(ms):
            for mode, ls, lab in [("own", "-", " + shift"), ("raw", ":", " raw")]:
                pts = [(p, get(exp="exp6", model=m, kind="near", L=L, cond=c, scope="tgt", mode=mode)) for c, p in dose]
                pts = [(p, a) for p, a in pts if a is not None]
                if pts:
                    xs, ys = [p for p, _ in pts], [a for _, a in pts]
                    yerr = [[], []]
                    for y in ys:
                        lo, hi = wilson_ci(y, N_BY_EXP["exp6"])
                        yerr[0].append(max(0.0, y - lo)); yerr[1].append(max(0.0, hi - y))
                    ax.errorbar(xs, ys, yerr=yerr, fmt=ls + ("o" if mode == "own" else ""),
                                color=SERIES[MODEL_ORDER.index(m)], lw=2 if mode == "own" else 1.2, ms=4,
                                label=m + lab, ecolor=SERIES[MODEL_ORDER.index(m)], elinewidth=0.7, capsize=2)
        ax.set_xscale("symlog", linthresh=0.02); ax.set_xticks([0, .02, .1, .3, 1])
        ax.set_xticklabels(["0", ".02", ".1", ".3", "1"]); ax.set_ylim(0, 1.05)
        ax.set_xlabel("fraction of competing-name lines", fontsize=8); ax.set_title(f"{L // 1000}k: dose", color=INK)
        vals = {(c, m): get(exp="exp6", model=m, kind="near", L=L, cond=c, scope="tgt", mode="own")
                for c in ["FIRST", "LAST", "P100"] for m in ms}
        grouped_bars(bx, ["FIRST", "LAST", "P100"], ms, {(c, m): v for (c, m), v in vals.items()}, ms,
                     [SERIES[MODEL_ORDER.index(m)] for m in ms], n=N_BY_EXP["exp6"])
        bx.set_xticklabels(["first\nonly", "last\nonly", "both"], fontsize=7); bx.set_ylabel("")
        bx.set_title(f"{L // 1000}k: which name", color=INK)
    axes[0].set_ylabel("accuracy (target-line transplant)"); axes[0].legend(fontsize=6, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_dose.pdf")); fig.savefig(os.path.join(OUT, "fig4_dose.png"))
    plt.close(fig)

# Markdown summary tables for the paper (exp5-7, target-line scope)
with open(os.path.join(OUT, "tables.md"), "w") as fh:
    for exp in ["exp4", "exp5", "exp6", "exp7"]:
        sub = [r for r in rows if r["exp"] == exp and r["scope"] in ("tgt", "block")]
        if not sub:
            continue
        modes = sorted({r["mode"] for r in sub}, key=["raw", "own", "xkind", "xLT", "loo"].index)
        for scope in ["tgt", "block"]:
            fh.write(f"\n### {exp} — scope={scope} (acc; columns = correction mode)\n\n")
            fh.write("| model | kind | L | full | cond | " + " | ".join(modes) + " |\n")
            fh.write("|---|---|---|---|---|" + "---|" * len(modes) + "\n")
            keys = []
            for r in sub:
                k = (r["model"], r["kind"], r["L"], r["cond"])
                if r["scope"] == scope and k not in keys:
                    keys.append(k)
            for m, kind, L, c in keys:
                lg = get(exp=exp, model=m, kind=kind, L=L, cond="LONG")
                cells = [get(exp=exp, model=m, kind=kind, L=L, cond=c, scope=scope, mode=mo) for mo in modes]
                fh.write(f"| {m} | {kind} | {L} | {lg if lg is not None else ''} | {c} | "
                         + " | ".join("" if v is None else f"{v:.2f}" for v in cells) + " |\n")
print("figures + tables.md written to analysis/")

# LaTeX table for paper: exp4 shift transfer (tgt scope)
sub = [r for r in rows if r["exp"] == "exp4" and r["scope"] == "tgt"]
if sub:
    modes = ["raw", "own", "xLT", "xkind", "loo"]
    lines = ["\\begin{tabular}{llrl" + "c" * len(modes) + "}\\toprule",
             "model & filler & $L$ & src & " + " & ".join(modes) + "\\\\\\midrule"]
    keys = []
    for r in sub:
        k = (r["model"], r["kind"], r["L"], r["cond"])
        if k not in keys:
            keys.append(k)
    keys.sort(key=lambda k: (MODEL_ORDER.index(k[0]), k[1], k[2]))
    for m, kind, L, c in keys:
        vals = [get(exp="exp4", model=m, kind=kind, L=L, cond=c, scope="tgt", mode=mo) for mo in modes]
        lines.append(f"{m} & {kind} & {L // 1000}k & {c} & " + " & ".join("--" if v is None else f"{v:.2f}" for v in vals) + "\\\\")
    lines.append("\\bottomrule\\end{tabular}")
    open(os.path.join(ROOT, "paper", "tab_transfer.tex"), "w").write("\n".join(lines) + "\n")
    print("paper/tab_transfer.tex written")

# Fig 5 (exp6b + exp7a): practical contrast prefix — target-aware (P100) vs query-agnostic (ALL), by prefix length
def get67(**q):
    for e in ("exp6", "exp7"):
        v = get(exp=e, **q)
        if v is not None:
            return v
    return None


ms = [m for m in MODEL_ORDER if any(r["model"] == m and r["exp"] in ("exp6", "exp7") and r["cond"].startswith("ALL") for r in rows)]
if ms:
    lens = [("@250", 250), ("@500", 500), ("", 2000)]
    fig, axes = plt.subplots(1, 2, figsize=(7, 3.3), sharey=True)
    for ax, L in zip(axes, [8000, 30000]):
        for j, m in enumerate(ms):
            for fam, ls in [("P100", "-"), ("ALL", "--")]:
                pts = [(n, get67(model=m, kind="near", L=L, cond=fam + suf, scope="block", mode="own")) for suf, n in lens]
                pts = [(n, a) for n, a in pts if a is not None]
                if pts:
                    xs, ys = [n for n, _ in pts], [a for _, a in pts]
                    yerr = [[], []]
                    for y in ys:
                        lo, hi = wilson_ci(y, N_BY_EXP["exp7"])
                        yerr[0].append(max(0.0, y - lo)); yerr[1].append(max(0.0, hi - y))
                    ax.errorbar(xs, ys, yerr=yerr, fmt=ls + "o", color=SERIES[MODEL_ORDER.index(m)], lw=2, ms=4,
                                label=f"{m} · {'target-aware' if fam == 'P100' else 'query-agnostic'}",
                                ecolor=SERIES[MODEL_ORDER.index(m)], elinewidth=0.7, capsize=2)
            s0 = get67(model=m, kind="near", L=L, cond="S0", scope="block", mode="own")
            if s0 is not None:
                ax.scatter([150], [s0], color=SERIES[MODEL_ORDER.index(m)], marker="x", s=30)
        ax.set_xscale("log"); ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator()); ax.set_xticks([150, 250, 500, 2000]); ax.set_xticklabels(["none", "250", "500", "2k"])
        ax.set_xlabel("contrast-prefix tokens"); ax.set_title(f"{L // 1000}k context", color=INK); ax.set_ylim(0, 1.05)
    axes[0].set_ylabel("accuracy (block transplant + shift)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, fontsize=6.5, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.02))
    fig.subplots_adjust(bottom=0.33)
    fig.savefig(os.path.join(OUT, "fig5_contrast_prefix.pdf")); fig.savefig(os.path.join(OUT, "fig5_contrast_prefix.png"))
    plt.close(fig)
    print("fig5 written")
