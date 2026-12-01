"""v0.10 deliverables derived from the cleaned dataset:
  - Sources sheet: 'Manuscript reference' column (Table S1 / S2 mapping)
  - SI_Sensitivity sheet: source-averaged means and cluster bootstrap (C4)
  - SI_Betweenness sheet: betweenness values moved out of the main text
  - Figure S1: PRISMA-style record flow
usage: make_v010_si.py <manuscript.docx> <out.xlsx> <out_figS1.png>"""
import os
import sys
import numpy as np
import pandas as pd
import networkx as nx
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "manuscript_tools"))
sys.path.insert(0, HERE)
import source_refs                      # noqa: E402
import manuscript_numbers_v07 as m      # noqa: E402

SRC = os.path.join(HERE, "..", "Dataset_LatestVersion_cleaned_v07.xlsx")
docx, out_xlsx, out_fig = sys.argv[1:4]

df = pd.read_excel(SRC, "Dataset")
exc = pd.read_excel(SRC, "Excluded")
sub = m.subset(df)
c4 = sub[sub.regime == "C4"]

wb = openpyxl.load_workbook(SRC)

# ---- Table S1/S2: Source ID -> manuscript reference number ---------------
refs, so, mp = source_refs.mapping(docx, SRC)
ws = wb["Sources"]
col = ws.max_column + 1
ws.cell(1, col, "Manuscript reference")
ws.cell(1, col + 1, "Reference note")
for r in range(2, ws.max_row + 1):
    sid = ws.cell(r, 1).value
    n = mp.get(sid)
    kept = ws.cell(r, 5).value or 0
    ws.cell(r, col, f"[{n}]" if n else None)
    note = ("Table S1 (records retained)" if n and kept else
            "Table S2 (all records excluded)" if n else
            "not in the manuscript reference list - entry to be added")
    ws.cell(r, col + 1, note)

# ---- SI_Sensitivity ----------------------------------------------------------
sa = c4.groupby("Source ID")[[m.DE, m.DS, m.DEPS]].mean()
rng = np.random.default_rng(0)
srcs = c4["Source ID"].unique()
groups = {s: c4[c4["Source ID"] == s] for s in srcs}
boot = []
for _ in range(10000):
    x = pd.concat([groups[s] for s in rng.choice(srcs, len(srcs), replace=True)])
    boot.append([x[m.DE].mean(), x[m.DS].mean(), x[m.DEPS].mean(),
                 100 * ((x[m.DS] > 0) & (x[m.DEPS] > 0)).mean()])
lo, hi = np.percentile(boot, [2.5, 97.5], axis=0)
co = 100 * ((c4[m.DS] > 0) & (c4[m.DEPS] > 0)).mean()
loo = c4[~c4["Source ID"].isin(["S080", "S081"])]
lp = loo[(loo[m.DS] > 0) & (loo[m.DEPS] > 0)]
si = wb.create_sheet("SI_Sensitivity")
si.append(["Quantity (C4, integrated subset)", "ΔE%", "Δσ%", "Δε%", "Co-improvement (%)", "Note"])
si.append(["Record-weighted mean (n = %d records)" % len(c4), round(c4[m.DE].mean(), 1),
           round(c4[m.DS].mean(), 1), round(c4[m.DEPS].mean(), 1), round(co, 1), "main text"])
si.append(["Source-averaged mean (%d articles, equal weight)" % len(sa), round(sa[m.DE].mean(), 1),
           round(sa[m.DS].mean(), 1), round(sa[m.DEPS].mean(), 1), None,
           "%d%% of the articles have a negative mean Δε%%" % round(100 * (sa[m.DEPS] < 0).mean())])
si.append(["Cluster bootstrap 95% interval, lower", round(lo[0], 1), round(lo[1], 1), round(lo[2], 1),
           round(lo[3], 1), "10,000 resamples of source articles with replacement, seed 0, percentile interval"])
si.append(["Cluster bootstrap 95% interval, upper", round(hi[0], 1), round(hi[1], 1), round(hi[2], 1),
           round(hi[3], 1), ""])
si.append(["Leave-out: without S080/S081 (Jumahat compression studies)", None, None, None,
           round(100 * len(lp) / len(loo), 1),
           f"{len(lp)} of {len(loo)} records from {lp['Source ID'].nunique()} sources"])
big = c4["Source ID"].value_counts()
si.append(["Largest single source", None, None, None, None, f"{big.index[0]}: {big.iloc[0]} records"])

# ---- SI_Betweenness ------------------------------------------------------------
bt = wb.create_sheet("SI_Betweenness")
bt.append(["Regime", "Matrix label", "Records k", "Nodes N in regime graph",
           "Betweenness k(k-1)/[(N-1)(N-2)]", "Betweenness (NetworkX, weighted, ΔE layer)"])
for reg in ["C1", "C2", "C3", "C4"]:
    g = sub[sub.regime == reg]
    G = nx.Graph()
    for i, row in g.iterrows():
        G.add_edge(row[m.POLY], f"rec{i}", weight=abs(row[m.DE]))
    bc = nx.betweenness_centrality(G, weight="weight")
    N = G.number_of_nodes()
    for p, k in g[m.POLY].value_counts().items():
        bt.append([reg, p, int(k), N, round(k * (k - 1) / ((N - 1) * (N - 2)), 4), round(bc[p], 4)])

for sh in (si, bt):
    for c in sh[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDE6F0")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    sh.freeze_panes = "A2"
wb.save(out_xlsx)

# ---- Figure S1: record flow --------------------------------------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

cat = exc["Exclusion category"].str.replace(r" \(conflicting\)", "", regex=True).value_counts()
names = {"A1 not MMT": "not MMT", "B1 source not verifiable": "source not verifiable",
         "B3 reference not neat matrix": "reference not the neat matrix",
         "A4 duplicate": "duplicates", "B2 co-filler confounded": "co-filler confounded",
         "B4 implausible values": "implausible values"}
fig, ax = plt.subplots(figsize=(7.5, 6.2), dpi=300)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
def box(x, y, w, h, text, fc="#EEF3FA"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08", fc=fc, ec="#1F4E79", lw=1.2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9.5, wrap=True)
def arrow(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#1F4E79", lw=1.2))
n_all = len(df) + len(exc)
box(0.4, 8.3, 5.2, 1.2, f"Records extracted from the literature\nn = {n_all}")
box(0.4, 5.3, 5.2, 1.4, f"Curated dataset\nn = {len(df)} records from {df['Source ID'].nunique()} source articles")
box(0.4, 2.3, 5.2, 1.4, f"Integrated three-property subset\n(ΔE%, Δσ%, Δε% jointly available)\n"
                         f"n = {len(sub)} records from {sub['Source ID'].nunique()} source articles")
box(0.4, 0.2, 5.2, 1.2, "C1 / C2 / C3 / C4 = " + " / ".join(str((sub.regime == r).sum()) for r in ["C1", "C2", "C3", "C4"]))
excl_txt = f"Excluded, n = {len(exc)}\n" + "\n".join(f"{names.get(k, k)}: {v}" for k, v in cat.items())
box(6.3, 6.4, 3.4, 2.9, excl_txt, fc="#FBEFEF")
box(6.3, 3.0, 3.4, 1.9, f"Not all three responses\nreported\nn = {len(df) - len(sub)}", fc="#F4F4F4")
arrow(3.0, 8.3, 3.0, 6.7); arrow(5.6, 8.0, 6.3, 7.8)
arrow(3.0, 5.3, 3.0, 3.7); arrow(5.6, 5.0, 6.3, 4.2)
arrow(3.0, 2.3, 3.0, 1.4)
plt.tight_layout()
fig.savefig(out_fig, dpi=300, facecolor="white")
print("wrote", out_xlsx, "and", out_fig)
