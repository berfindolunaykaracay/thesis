"""
Manuscript figures for Berfin_MMT_manuscript_draft_v0_2
(Regime-Aware Graph-Based Analysis of Mechanical Property Trade-Offs
 in Polymer/Clay Nanocomposites).

Implements the highlighted "Figure Plan for Final Manuscript" (7 items),
regenerated directly from the final cleaned dataset
(Dataset_LatestVersion.xlsx, post PMA unit correction), per the advisor's
drafting note on page 1.

Figure plan item -> file
  1. workflow schematic            fig1_workflow
  2. sample counts across C1-C4    fig2_regime_sample_counts     (in-text Figure 1)
  3. regime-wise distributions     fig3_regime_distributions     (in-text Figure 2)
  4. modified vs unmodified WD/n   fig4_wd_modified_vs_unmodified
  5. PMA-grafted MMT in soft C1    fig5_pma_soft_matrix          (in-text Figure 3)
  6. C4 dsigma-deps scatter        fig6_c4_toughness_scatter     (in-text Figure 4)
  7. regime graph motifs           fig7_graph_motifs             (in-text Figure 5)

Q1-journal style: Arial, single-column (~90 mm) / double-column (~180 mm)
sizing, panel letters, no in-figure titles or notes (caption carries them).
Each figure is written as 600-dpi PNG and vector PDF.
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
# FINAL DECISION (user + advisor, 2026-07-10): ALL figures are generated from
# the final cleaned dataset (post PMA unit correction). The manuscript text was
# updated to match (C1=13, C2=13, C3=36, C4=367; subgroup 56/367 = 15.3%).
# Do NOT point any figure at the old backups or DATASET 1.xlsx.
# v0.7 (2026-09): cleaned dataset per advisor correction list; see
# data_cleaning/clean_dataset_v07.py and the Excluded/ChangeLog sheets.
DATASET = os.path.join(HERE, "..", "Dataset_LatestVersion_cleaned_v07.xlsx")

COL_E = "Polymer matrix elastic modulus (GPa)"
COL_DE = "Elastic Modulus improvement (%)"
COL_DS = "Strength improvement (%)"
COL_DEPS = "Strain to failure improvement%"
COL_POLY = "Polymer matrix name"
COL_MOD = "Modification (modified/unmodified)"
COL_DISP = "Dispersion(microcomposite/exfoliated/intercalated/agglomerated)"
COL_LOAD = "MMT weight%"
COL_COMP_E = "Nanocomposite Elastic Modulus (GPa)"
COL_MAT_EPS = "Polymer matrix strain to failure (%)"
COL_COMP_EPS = "Nanocomposite strain to failure (%)"

REGIMES = ["C1", "C2", "C3", "C4"]
REGIME_LABEL = {
    "C1": "C1 soft\n(<0.1 GPa)",
    "C2": "C2 semi-soft\n(0.1–0.5 GPa)",
    "C3": "C3 intermediate\n(0.5–1.0 GPa)",
    "C4": "C4 rigid\n(≥1.0 GPa)",
}
# consistent property hues across all figures (Okabe-Ito, CVD-safe,
# validated with the dataviz palette checker)
PROP_COLOR = {"dE": "#0072B2", "dS": "#E69F00", "dEps": "#009E73"}
PROP_LABEL = {"dE": "ΔE%", "dS": "Δσ%", "dEps": "Δε%"}
PROP_COL = {"dE": COL_DE, "dS": COL_DS, "dEps": COL_DEPS}
FAMILY_COLORS = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9"]

# Journal of Materials Science (Springer) figure style:
# Arial/Helvetica; Springer artwork widths 84 mm (3.31 in, single column),
# 129 mm (5.08 in) and 174 mm (6.85 in, full width); panel identifiers as
# BOLD LOWERCASE letters without parentheses (a, b, c); bold axis labels;
# no in-figure titles or notes (those belong in the caption).
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 8,
    "axes.titlesize": 9,
    "axes.titleweight": "bold",
    "axes.labelsize": 8.5,
    "axes.labelweight": "bold",
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7,
    "axes.linewidth": 0.8,
    "xtick.major.width": 0.8,
    "ytick.major.width": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": "#e3e3e0",
    "grid.linewidth": 0.5,
    "figure.facecolor": "white",
    "savefig.facecolor": "white",
})


def savefig(fig, name):
    # Fixed canvas (no bbox cropping): the saved file's physical size is
    # exactly the Springer artwork width set in figsize, so it can be
    # placed in the manuscript at 100% scale without resizing.
    fig.savefig(os.path.join(HERE, f"{name}.png"), dpi=600)
    fig.savefig(os.path.join(HERE, f"{name}.pdf"))
    plt.close(fig)
    print(f"wrote {name}.png / .pdf")


def load(path=DATASET):
    df = pd.read_excel(path, sheet_name="Dataset")
    for c in [COL_E, COL_DE, COL_DS, COL_DEPS, COL_LOAD, COL_COMP_E,
              COL_MAT_EPS, COL_COMP_EPS]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    sub = df[df[COL_POLY].notna() & df[COL_E].notna() & df[COL_DE].notna()
             & df[COL_DS].notna() & df[COL_DEPS].notna()].copy()

    def regime(e):
        if e < 0.1:
            return "C1"
        if e < 0.5:
            return "C2"
        if e < 1.0:
            return "C3"
        return "C4"

    sub["regime"] = sub[COL_E].apply(regime)
    sub["mod"] = sub[COL_MOD].astype(str).str.lower().str.strip()
    return df, sub


# ----------------------------------------------------------------- fig 1
def fig1_workflow(df, sub):
    counts = sub["regime"].value_counts()
    years = df["Publication year"].dropna()
    steps = [
        ("Curated literature dataset",
         f"{len(df)} polymer/MMT records from {df['Source ID'].nunique()} "
         f"sources ({int(years.min())}–{int(years.max())});\n"
         "neat-matrix and nanocomposite properties"),
        ("Integrated three-property subset",
         f"n = {len(sub)} records ({sub['Source ID'].nunique()} sources) with "
         f"ΔE%, Δσ%, Δε% jointly\navailable "
         f"({100 * len(sub) / len(df):.1f}% of the curated dataset)"),
        ("Stiffness-regime assignment",
         "neat-matrix modulus → C1 soft (n={}) · C2 semi-soft (n={})\n"
         "· C3 intermediate (n={}) · C4 rigid (n={})".format(
             counts["C1"], counts["C2"], counts["C3"], counts["C4"])),
        ("Matrix–record graph",
         "per regime and property layer: matrix nodes linked to\n"
         "record nodes; edge weight = |Δ%|, sign stored"),
        ("Graph and group summaries",
         "weighted degree per record (WD/n = mean |Δ%|);\n"
         "record counts and signed means per matrix label"),
        ("Regime-aware response patterns",
         "stiffness–ductility trade-off in C3/C4 · C4 strength–strain\n"
         "co-improvement subgroup (Δσ% > 0 and Δε% > 0)"),
    ]
    fig, ax = plt.subplots(figsize=(5.0787, 6.4), layout="constrained")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    n = len(steps)
    box_h = 0.115
    gap = (1 - n * box_h) / (n + 1)
    y = 1 - gap - box_h
    for i, (title, body) in enumerate(steps):
        box = FancyBboxPatch((0.06, y), 0.88, box_h,
                             boxstyle="round,pad=0.012",
                             linewidth=1.0, edgecolor="#0072B2",
                             facecolor="#eef4fa")
        ax.add_patch(box)
        ax.text(0.5, y + box_h - 0.016, title, ha="center", va="top",
                fontsize=8.5, fontweight="bold", color="#1a3a5c")
        ax.text(0.5, y + box_h - 0.05, body, ha="center", va="top",
                fontsize=7, color="#333333", linespacing=1.35)
        if i < n - 1:
            ax.add_patch(FancyArrowPatch((0.5, y - 0.004),
                                         (0.5, y - gap + 0.006),
                                         arrowstyle="-|>", mutation_scale=13,
                                         linewidth=1.1, color="#1a3a5c"))
        y -= box_h + gap
    savefig(fig, "fig1_workflow")


# ----------------------------------------------------------------- fig 2
def fig2_counts(sub):
    counts = [int((sub["regime"] == r).sum()) for r in REGIMES]
    fig, ax = plt.subplots(figsize=(3.3071, 2.6), layout="constrained")
    colors = ["#9db8cc", "#9db8cc", "#4d88ad", "#0072B2"]
    bars = ax.bar([REGIME_LABEL[r] for r in REGIMES], counts, color=colors,
                  width=0.62, edgecolor="white")
    for b, c in zip(bars, counts):
        ax.text(b.get_x() + b.get_width() / 2, c + 7, str(c), ha="center",
                va="bottom", fontsize=8.5, fontweight="bold", color="#222")
    ax.text(1.0, counts[0] + 60, "exploratory (low n, ≤ 3 sources)", ha="center",
            fontsize=7, color="#555", style="italic")
    ax.annotate("", xy=(-0.35, counts[0] + 45), xytext=(2.35, counts[0] + 45),
                arrowprops=dict(arrowstyle="-", color="#888", lw=0.8))
    ax.set_ylabel("Records in integrated subset")
    ax.set_ylim(0, max(counts) * 1.13)
    ax.set_axisbelow(True)
    ax.grid(axis="x", visible=False)
    ax.tick_params(axis="x", labelsize=7)
    savefig(fig, "fig2_regime_sample_counts")


# ----------------------------------------------------------------- fig 3
def fig3_distributions(sub):
    fig, axes = plt.subplots(1, 3, figsize=(6.8504, 2.6), sharex=True, layout="constrained")
    rng = np.random.default_rng(11)
    panel = "abc"
    for k, (ax, prop) in enumerate(zip(axes, ["dE", "dS", "dEps"])):
        col, color = PROP_COL[prop], PROP_COLOR[prop]
        data = [sub.loc[sub["regime"] == r, col].values for r in REGIMES]
        bp = ax.boxplot(data, positions=range(4), widths=0.5, showfliers=False,
                        patch_artist=True,
                        medianprops=dict(color="black", lw=1.4),
                        boxprops=dict(facecolor=color, alpha=0.28,
                                      edgecolor=color, lw=1.2),
                        whiskerprops=dict(color=color, lw=1.1),
                        capprops=dict(color=color, lw=1.1))
        for i, vals in enumerate(data):
            x = rng.normal(i, 0.075, size=len(vals))
            ax.scatter(x, vals, s=5, color=color, alpha=0.45,
                       edgecolors="none", zorder=3)
        ax.axhline(0, color="#666", lw=0.8, zorder=1)
        ax.set_yscale("symlog", linthresh=100)
        ax.set_yticks([-100, -50, 0, 50, 100, 1000, 5000])
        ax.set_yticklabels(["−100", "−50", "0", "50", "100",
                            "1000", "5000"])
        ax.set_xticks(range(4))
        ax.set_xticklabels([f"{r}\n(n={(sub['regime'] == r).sum()})"
                            for r in REGIMES], fontsize=7)
        ax.set_title(f"{panel[k]}   {PROP_LABEL[prop]}", loc="left",
                     fontweight="bold")
        ax.set_axisbelow(True)
    axes[0].set_ylabel("Relative change (%)")
    savefig(fig, "fig3_regime_distributions")


# ----------------------------------------------------------------- fig 4
def fig4_wd(sub):
    fig, axes = plt.subplots(1, 3, figsize=(6.8504, 2.55), sharey=True, layout="constrained")
    x = np.arange(4)
    w = 0.36
    panel = "abc"
    for k, (ax, prop) in enumerate(zip(axes, ["dE", "dS", "dEps"])):
        col = PROP_COL[prop]
        mod_v, unmod_v = [], []
        for r in REGIMES:
            g = sub[sub["regime"] == r]
            mod_v.append(g.loc[g["mod"] == "modified", col].abs().mean())
            unmod_v.append(g.loc[g["mod"] == "unmodified", col].abs().mean())
        b1 = ax.bar(x - w / 2, mod_v, w, color="#0072B2", label="modified")
        b2 = ax.bar(x + w / 2, unmod_v, w, color="#bdbdb8",
                    label="unmodified")
        for bars in (b1, b2):
            for b in bars:
                v = b.get_height()
                if not np.isfinite(v):
                    continue
                ax.text(b.get_x() + b.get_width() / 2, v * 1.12,
                        f"{v:.0f}" if v >= 10 else f"{v:.1f}", ha="center",
                        va="bottom", fontsize=6, color="#333")
        ax.set_yscale("log")
        ax.set_ylim(1, 4000)
        ax.set_xticks(x)
        ax.set_xticklabels(REGIMES)
        ax.set_title(f"{panel[k]}   {PROP_LABEL[prop]}", loc="left",
                     fontweight="bold")
        ax.set_axisbelow(True)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Mean absolute response per record (%)")
    axes[0].legend(frameon=False, loc="upper right")
    savefig(fig, "fig4_wd_modified_vs_unmodified")


# ----------------------------------------------------------------- fig 5
def fig5_pma(df):
    pma = df[df[COL_POLY] == "PMA"].sort_values(COL_LOAD)
    neat_E = pma[COL_E].iloc[0]
    neat_eps = pma[COL_MAT_EPS].iloc[0]
    x = np.concatenate([[0], pma[COL_LOAD].values])
    E = np.concatenate([[neat_E], pma[COL_COMP_E].values])
    eps = np.concatenate([[neat_eps], pma[COL_COMP_EPS].values])

    fig, axes = plt.subplots(1, 2, figsize=(5.0787, 2.35), layout="constrained")
    ax = axes[0]
    ax.plot(x, E, "-o", color="#0072B2", lw=1.4, ms=4.5,
            markeredgecolor="white", markeredgewidth=0.6)
    ax.set_ylabel("Elastic modulus (GPa)")
    ax.set_yscale("log")
    ax.set_title("a", loc="left", fontweight="bold")
    ax.annotate(f"neat PMA\n{neat_E:.3f} GPa", xy=(0, neat_E),
                xytext=(0.4, neat_E * 2.9), fontsize=7, color="#333",
                va="bottom")
    ax.annotate(f"×{E[-1] / neat_E:.0f} at {x[-1]:.1f} wt.%",
                xy=(x[-1], E[-1]), xytext=(x[-1] - 10.5, E[-1]),
                fontsize=7, color="#0072B2", fontweight="bold", va="center")
    ax = axes[1]
    ax.plot(x, eps, "-s", color="#D55E00", lw=1.4, ms=4.5,
            markeredgecolor="white", markeredgewidth=0.6)
    ax.set_ylabel("Strain to failure (%)")
    ax.set_yscale("log")
    ax.set_title("b", loc="left", fontweight="bold")
    ax.annotate(f"neat PMA {eps[0]:.0f}%", xy=(x[0], eps[0]),
                xytext=(0.3, eps[0] * 0.5), fontsize=7, color="#333",
                va="top")
    ax.annotate(f"−{100 * (1 - eps[-1] / eps[0]):.0f}%",
                xy=(x[-1], eps[-1]), xytext=(x[-1] - 6.2, eps[-1] * 1.1),
                fontsize=7, color="#D55E00", fontweight="bold")
    for ax in axes:
        ax.set_xlabel("MMT content (wt.%)")
        ax.set_axisbelow(True)
    savefig(fig, "fig5_pma_soft_matrix")


# ----------------------------------------------------------------- fig 6
def fig6_c4_scatter(sub):
    # manuscript section 3.5 selection: C4 regime (>= 1.0 GPa) within the
    # integrated subset; all 367 samples carry strength and strain values
    c4 = sub[sub["regime"] == "C4"].copy()
    pos = c4[(c4[COL_DS] > 0) & (c4[COL_DEPS] > 0)]
    rem = c4.drop(pos.index)
    fam_top = pos[COL_POLY].value_counts().head(6).index.tolist()
    fam_color = dict(zip(fam_top, FAMILY_COLORS))

    fig, ax = plt.subplots(figsize=(5.0787, 4.0), layout="constrained")
    ax.add_patch(Rectangle((0, 0), 400, 400, facecolor="#009E73",
                           alpha=0.07, zorder=0))
    ax.scatter(rem[COL_DS], rem[COL_DEPS], s=9, c="#c9c9c4", alpha=0.6,
               edgecolors="none", label="remaining C4", zorder=2)
    for f in fam_top:
        s = pos[pos[COL_POLY] == f]
        for mod_state, marker in [("modified", "o"), ("unmodified", "s")]:
            s2 = s[s["mod"] == mod_state]
            if len(s2) == 0:
                continue
            lbl = f if mod_state == "modified" else f"{f} (unmod.)"
            ax.scatter(s2[COL_DS], s2[COL_DEPS], s=30, c=[fam_color[f]],
                       marker=marker, edgecolors="black", linewidths=0.5,
                       label=lbl, zorder=3)
    other = pos[~pos[COL_POLY].isin(fam_top)]
    if len(other):
        ax.scatter(other[COL_DS], other[COL_DEPS], s=26, c="#444",
                   marker="x", linewidths=1.0, label="other positive",
                   zorder=3)
    ax.axhline(0, color="#555", lw=0.7)
    ax.axvline(0, color="#555", lw=0.7)
    ax.set_xlim(-110, 245)
    ax.set_ylim(-115, 215)
    ax.set_xlabel("Δσ (%)")
    ax.set_ylabel("Δε (%)")
    ax.text(0.985, 0.975,
            "strength–strain co-improvement\n(Δσ > 0 and "
            "Δε > 0)",
            transform=ax.transAxes, ha="right", va="top", fontsize=7.5,
            color="#00614a", fontweight="bold")
    ax.text(0.02, 0.975,
            f"C4 n = {len(c4)}\nsubgroup n = {len(pos)} "
            f"({100 * len(pos) / len(c4):.1f}%)",
            transform=ax.transAxes, va="top", fontsize=7.5,
            bbox=dict(facecolor="white", edgecolor="#d5d5d0", alpha=0.95))
    ax.legend(fontsize=6.5, loc="lower right", framealpha=0.95, ncol=2,
              handletextpad=0.3, columnspacing=0.9)
    ax.set_axisbelow(True)
    savefig(fig, "fig6_c4_toughness_scatter")


# ----------------------------------------------------------------- fig 7
def fig7_graph_motifs(sub):
    fig, axes = plt.subplots(2, 2, figsize=(6.8504, 5.8), layout="constrained")
    panel = "abcd"
    for k, (ax, r) in enumerate(zip(axes.flat, REGIMES)):
        g = sub[sub["regime"] == r]
        fams = g[COL_POLY].value_counts()
        top = fams.head(6)
        n_other = int(fams.iloc[6:].sum())
        names = list(top.index) + (["Other"] if n_other else [])
        sizes = list(top.values) + ([n_other] if n_other else [])

        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
        ypos = np.linspace(0.88, 0.12, len(names))
        prop_y = {"dE": 0.75, "dS": 0.5, "dEps": 0.25}
        for prop, py in prop_y.items():
            for name, fy in zip(names, ypos):
                gg = g if name == "Other" else g[g[COL_POLY] == name]
                if name == "Other":
                    gg = g[~g[COL_POLY].isin(top.index)]
                m = gg[PROP_COL[prop]].mean()
                lw = 0.5 + 2.4 * min(abs(m), 400) / 400
                ax.plot([0.30, 0.72], [fy, py], color=PROP_COLOR[prop],
                        lw=lw, alpha=0.75,
                        linestyle="-" if m >= 0 else (0, (4, 2.2)), zorder=1)
        for name, fy, sz in zip(names, ypos, sizes):
            ax.scatter([0.30], [fy], s=55 + 210 * sz / max(sizes),
                       color="#3a5f7d", zorder=3, edgecolors="white",
                       linewidths=0.8)
            ax.text(0.26, fy, f"{name} ({sz})", ha="right", va="center",
                    fontsize=7)
        for prop, py in prop_y.items():
            ax.scatter([0.72], [py], s=230, color=PROP_COLOR[prop], zorder=3,
                       edgecolors="white", linewidths=0.9)
            ax.text(0.76, py, PROP_LABEL[prop], ha="left", va="center",
                    fontsize=8, fontweight="bold", color=PROP_COLOR[prop])
        note = " — exploratory" if r in ("C1", "C2", "C3") else ""
        ax.set_title(f"{panel[k]}   {REGIME_LABEL[r].replace(chr(10), ' ')} "
                     f"· n = {len(g)}{note}", fontsize=8, loc="left",
                     fontweight="bold")
    handles = [
        Line2D([], [], color="#555", lw=1.6, label="solid: mean change > 0"),
        Line2D([], [], color="#555", lw=1.6, linestyle=(0, (4, 2.2)),
               label="dashed: mean change < 0"),
        Line2D([], [], color="none", marker="o", markerfacecolor="#3a5f7d",
               markersize=7, label="node size ~ record count"),
        Line2D([], [], color="#555", lw=2.4,
               label="edge width ~ mean |response|"),
    ]
    fig.legend(handles=handles, loc="outside lower center", ncol=4,
               fontsize=7, frameon=False)
    savefig(fig, "fig7_graph_motifs")


def main():
    df, sub = load(DATASET)
    fig1_workflow(df, sub)
    fig2_counts(sub)
    fig3_distributions(sub)
    fig4_wd(sub)
    fig5_pma(df)
    fig6_c4_scatter(sub)
    fig7_graph_motifs(sub)


if __name__ == "__main__":
    main()