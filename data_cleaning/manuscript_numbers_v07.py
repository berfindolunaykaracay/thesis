"""
Recomputes every number quoted in the manuscript (v0.7) from the cleaned
dataset. Writes manuscript_numbers_v07.txt next to this script.
"""
import os
import numpy as np
import pandas as pd
import networkx as nx

HERE = os.path.dirname(os.path.abspath(__file__))
X = os.path.join(HERE, "..", "Dataset_LatestVersion_cleaned_v07.xlsx")

E, DE, DS, DEPS = ("Polymer matrix elastic modulus (GPa)",
                   "Elastic Modulus improvement (%)", "Strength improvement (%)",
                   "Strain to failure improvement%")
POLY, MOD, DISP, LOAD = ("Polymer matrix name", "Modification (modified/unmodified)",
                         "Dispersion(microcomposite/exfoliated/intercalated/agglomerated)",
                         "MMT weight%")
SIG0, EPS0, TEST, EXPSIM = ("Polymer matrix Strength (MPa)",
                            "Polymer matrix strain to failure (%)", "Test Method",
                            "Experimental/Simulated")

out = []
def w(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    out.append(s)


def regime(e):
    return "C1" if e < 0.1 else "C2" if e < 0.5 else "C3" if e < 1.0 else "C4"


def subset(df):
    for c in [E, DE, DS, DEPS, LOAD, SIG0, EPS0]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    s = df[df[POLY].notna() & df[E].notna() & df[DE].notna() & df[DS].notna()
           & df[DEPS].notna()].copy()
    s["regime"] = s[E].apply(regime)
    s["mod"] = s[MOD].astype(str).str.strip().str.lower()
    return s


def c4_block(sub, tag):
    c4 = sub[sub.regime == "C4"]
    pos = c4[(c4[DS] > 0) & (c4[DEPS] > 0)]
    rem = c4.drop(pos.index)
    w(f"\n--- C4 co-improvement [{tag}] ---")
    w(f"C4 n={len(c4)}  sources={c4['Source ID'].nunique()}")
    w(f"dS>0: {(c4[DS]>0).sum()} ({100*(c4[DS]>0).mean():.1f}%)  "
      f"dEps>0: {(c4[DEPS]>0).sum()} ({100*(c4[DEPS]>0).mean():.1f}%)  "
      f"both: {len(pos)} ({100*len(pos)/len(c4):.1f}%)  sources={pos['Source ID'].nunique()}")
    w(f"all three >0 within subgroup: {(pos[DE]>0).sum()}")
    for nm, g in [("overall C4", c4), ("subgroup", pos), ("remaining", rem)]:
        w(f"  {nm:11s} mean dE={g[DE].mean():+.1f} dS={g[DS].mean():+.1f} "
          f"dEps={g[DEPS].mean():+.1f} | median dE={g[DE].median():+.1f} "
          f"dS={g[DS].median():+.1f} dEps={g[DEPS].median():+.1f}")
    return c4, pos, rem


def main():
    df = pd.read_excel(X, "Dataset")
    exc = pd.read_excel(X, "Excluded")
    srcs = pd.read_excel(X, "Sources")
    sub = subset(df)

    w("=== DATASET ===")
    w(f"full cleaned records: {len(df)}; sources: {df['Source ID'].nunique()}")
    y = srcs[srcs['Records kept'] > 0]['Year']
    w(f"publication years (full): {int(y.min())}-{int(y.max())}; sources w/o year: {y.isna().sum()}")
    ys = df[df['Original row'].isin(sub['Original row'])].groupby('Source ID')['Publication year'].first()
    w(f"publication years (integrated subset): {int(ys.min())}-{int(ys.max())}; w/o year: {ys.isna().sum()}")
    w(f"years <2001 in full: " + str(sorted(srcs[(srcs['Records kept']>0)&(srcs.Year<2001)][['Year']].Year.astype(int).tolist())))
    w(f"integrated subset: {len(sub)} ({100*len(sub)/len(df):.1f}%), sources: {sub['Source ID'].nunique()}")
    w(f"excluded: {len(exc)} records; by category:")
    for k, v in exc['Exclusion category'].value_counts().items():
        w(f"   {k}: {v} (in 3-prop subset: {subset(exc[exc['Exclusion category']==k].copy()).shape[0]})")

    w("\n=== REGIMES (Table 3) ===")
    for r in ["C1", "C2", "C3", "C4"]:
        g = sub[sub.regime == r]
        w(f"{r}: n={len(g)} sources={g['Source ID'].nunique()} matrices={sorted(g[POLY].unique())}")

    w("\n=== Table 4: regime means / positive fractions ===")
    for r in ["C1", "C2", "C3", "C4"]:
        g = sub[sub.regime == r]
        w(f"{r}: mean dE={g[DE].mean():+.1f} dS={g[DS].mean():+.1f} dEps={g[DEPS].mean():+.1f} | "
          f"median dE={g[DE].median():+.1f} dS={g[DS].median():+.1f} dEps={g[DEPS].median():+.1f} | "
          f"pos dE={100*(g[DE]>0).mean():.0f}% dS={100*(g[DS]>0).mean():.0f}% "
          f"dEps={100*(g[DEPS]>0).mean():.0f}% neg dEps={100*(g[DEPS]<0).mean():.0f}% "
          f"all3>0={(g[[DE,DS,DEPS]]>0).all(axis=1).sum()}")

    w("\n=== Table 5: WD/n = mean |response| (modified vs unmodified) ===")
    for r in ["C1", "C2", "C3", "C4"]:
        g = sub[sub.regime == r]
        for lab, col in [("dE", DE), ("dS", DS), ("dEps", DEPS)]:
            m = g[g["mod"] == "modified"][col].abs()
            u = g[g["mod"] == "unmodified"][col].abs()
            w(f"{r} {lab:4s} modified {m.mean():8.1f} (n={len(m)})   unmodified "
              f"{u.mean():8.1f} (n={len(u)})")

    c4, pos, rem = c4_block(sub, "primary")

    w("\n=== Table 7: matrix labels in subgroup ===")
    for p, n in pos[POLY].value_counts().items():
        tot = (c4[POLY] == p).sum()
        w(f"  {p}: {n} of {tot} ({100*n/tot:.1f}%)  sources={pos[pos[POLY]==p]['Source ID'].nunique()}")
    w("  C4 labels with zero subgroup records and n>=10: " + str(
        {p: int(n) for p, n in c4[POLY].value_counts().items() if n >= 10 and p not in pos[POLY].values}))

    w("\n=== Table 8: dispersion in subgroup (and background C4) ===")
    bc = c4[DISP].astype(str).str.strip().value_counts()
    for d, n in pos[DISP].astype(str).str.strip().value_counts().items():
        w(f"  {d}: {n}  (C4 total {bc.get(d,0)}, {100*n/bc.get(d,1):.0f}% of that label)")

    w("\n=== Table 9: subgroup vs remaining ===")
    for nm, g in [("subgroup", pos), ("remaining", rem)]:
        abs_eps = g[g["Strain unit status"].isin(["pct", "frac", "fracV", "src"])][EPS0]
        w(f"  {nm}: median E0={g[E].median():.2f} GPa  median sigma0={g[SIG0].median():.1f} MPa  "
          f"median eps0={abs_eps.median():.2f} % (n={abs_eps.notna().sum()} with verified/converted unit; "
          f"{(~g['Strain unit status'].isin(['pct','frac','fracV','src'])).sum()} excluded as norm/unverified)")

    w("\n=== Table 10: loading ===")
    for nm, g in [("subgroup", pos), ("remaining", rem)]:
        w(f"  {nm}: mean {g[LOAD].mean():.2f} wt% median {g[LOAD].median():.1f} wt% (n={g[LOAD].notna().sum()})")

    w("\n=== PP within C4 ===")
    pp = c4[c4[POLY] == "PP"]
    ppp, ppr = pp[pp.index.isin(pos.index)], pp[~pp.index.isin(pos.index)]
    w(f"PP C4 n={len(pp)} sources={pp['Source ID'].nunique()}; subgroup {len(ppp)} "
      f"(sources {ppp['Source ID'].nunique()}), remaining {len(ppr)} (sources {ppr['Source ID'].nunique()})")
    for nm, g in [("PP subgroup", ppp), ("PP remaining", ppr)]:
        w(f"  {nm}: mean dE={g[DE].mean():+.1f} dS={g[DS].mean():+.1f} dEps={g[DEPS].mean():+.1f}; "
          f"mean E0={g[E].mean():.2f} sigma0={g[SIG0].mean():.1f}; median load={g[LOAD].median():.1f}; "
          f"mod={g['mod'].value_counts().to_dict()}; disp={g[DISP].value_counts().to_dict()}")
        w(f"     sources: {g.groupby('Source ID')['Original row'].apply(lambda s: f'{s.min()}-{s.max()} (n={len(s)})').to_dict()}")

    w("\n=== Test type / experimental status of subgroup ===")
    w("  subgroup test: " + str(pos[TEST].value_counts().to_dict()))
    w("  subgroup exp/sim: " + str(pos[EXPSIM].value_counts().to_dict()))
    w("  simulated rows in subgroup: " + str(pos[pos[EXPSIM] == 'Simulated']['Original row'].tolist()))
    w("  DMA-type rows in subgroup: " + str(pos[pos[TEST].str.contains('DMA|Dynamic', na=False)][['Original row', TEST]].values.tolist()))
    w("  C4 test: " + str(c4[TEST].value_counts().to_dict()))

    w("\n=== CONTROL: experimental tensile only ===")
    ctl = sub[(sub[EXPSIM] == "Experimental") & (sub[TEST].str.strip() == "Tensile Test")]
    w(f"control subset n={len(ctl)} " + str(ctl.regime.value_counts().sort_index().to_dict()))
    for r in ["C3", "C4"]:
        g = ctl[ctl.regime == r]
        w(f"  {r}: mean dE={g[DE].mean():+.1f} dS={g[DS].mean():+.1f} dEps={g[DEPS].mean():+.1f}")
    cc4, cpos, crem = c4_block(ctl, "experimental tensile only")
    cpp = cc4[cc4[POLY] == "PP"]
    w(f"  PP control: n={len(cpp)}, subgroup {cpp.index.isin(cpos.index).sum()}")

    w("\n=== SENSITIVITY: re-including Zare clay/CaCO3/PP rows 5-16 ===")
    zare = exc[exc["Exclusion category"] == "B2 co-filler confounded"].copy()
    sens = pd.concat([sub, subset(zare)])
    s4, spos, srem = c4_block(sens, "with CaCO3 ternary rows")
    spp = s4[s4[POLY] == "PP"]
    sppp = spp[spp.index.isin(spos.index) & spp['Original row'].isin(spos['Original row'])]
    w(f"  PP: n={len(spp)} subgroup={spp['Original row'].isin(spos['Original row']).sum()}")

    w("\n=== BETWEENNESS on the implemented graph ===")
    # graph as implemented in phase2: per regime x property layer, polymer hub
    # connected to one node per record (weight = |response|)
    for r in ["C1", "C2", "C3", "C4"]:
        g = sub[sub.regime == r]
        G = nx.Graph()
        for i, row in g.iterrows():
            G.add_edge(row[POLY], f"rec{i}", weight=abs(row[DE]))
        bc = nx.betweenness_centrality(G, weight="weight")
        N = G.number_of_nodes()
        ok = all(abs(bc[p] - (k * (k - 1) / 2) / ((N - 1) * (N - 2) / 2)) < 1e-9
                 for p, k in g[POLY].value_counts().items())
        top = sorted(((bc[p], p) for p in g[POLY].unique()), reverse=True)[:3]
        w(f"{r}: components={nx.number_connected_components(G)} matrices={g[POLY].nunique()} "
          f"betweenness == k(k-1)/((N-1)(N-2)) for every hub: {ok}; top: "
          + ", ".join(f"{p} {v:.3f}" for v, p in top))


    w("\n=== Table 4 (same quantities for every regime): positive fraction and median ===")
    for r in ["C1", "C2", "C3", "C4"]:
        g = sub[sub.regime == r]
        w(f"{r}: n={len(g)} " + " | ".join(
            f"{lab} pos {100*(g[col]>0).mean():.0f}% median {g[col].median():+.1f}"
            for lab, col in [("dE", DE), ("dS", DS), ("dEps", DEPS)]))

    w("\n=== Table 8 (expanded): all C4 dispersion labels ===")
    lab = c4[DISP].astype(str).str.strip()
    plab = pos[DISP].astype(str).str.strip()
    for d, n in lab.value_counts().items():
        k = (plab == d).sum()
        w(f"  {d}: C4 {n}, subgroup {k} ({100*k/n:.1f}%)")

    w("\n=== Sensitivity: leave out the two Jumahat compression studies (S080, S081) ===")
    lo = c4[~c4["Source ID"].isin(["S080", "S081"])]
    lp = lo[(lo[DS] > 0) & (lo[DEPS] > 0)]
    w(f"  C4 without S080/S081: n={len(lo)} (removed {len(c4)-len(lo)}); subgroup {len(lp)} "
      f"({100*len(lp)/len(lo):.1f}%), sources {lp['Source ID'].nunique()}")

    w("\n=== Sensitivity: source dependence in C4 ===")
    sa = c4.groupby("Source ID")[[DE, DS, DEPS]].mean()
    w(f"  source-averaged means (equal weight, {len(sa)} articles): dE={sa[DE].mean():+.1f} "
      f"dS={sa[DS].mean():+.1f} dEps={sa[DEPS].mean():+.1f}; articles with negative mean dEps: "
      f"{100*(sa[DEPS]<0).mean():.0f}%")
    big = c4["Source ID"].value_counts()
    w(f"  largest single source: {big.index[0]} with {big.iloc[0]} records")
    rng = np.random.default_rng(0)
    srcs = c4["Source ID"].unique()
    groups = {s: c4[c4["Source ID"] == s] for s in srcs}
    boot = []
    for _ in range(10000):
        x = pd.concat([groups[s] for s in rng.choice(srcs, len(srcs), replace=True)])
        boot.append([x[DE].mean(), x[DS].mean(), x[DEPS].mean(),
                     100 * ((x[DS] > 0) & (x[DEPS] > 0)).mean()])
    lo95, hi95 = np.percentile(boot, [2.5, 97.5], axis=0)
    w("  cluster bootstrap over articles (10,000 resamples, seed 0), 95% percentile intervals: "
      + ", ".join(f"{n} [{a:.1f}, {b:.1f}]" for n, a, b in zip(["dE", "dS", "dEps", "co-improvement %"], lo95, hi95)))

    w("\n=== Figure 7 'Other' group in C4 (labels outside the six largest) ===")
    vc = c4[POLY].value_counts()
    w("  " + ", ".join(f"{p} ({n})" for p, n in vc.iloc[6:].items()) + f"; total {vc.iloc[6:].sum()}")

    w("\n=== Exclusion counts for the Methods sentence ===")
    w(f"  extracted {len(df)+len(exc)}, excluded {len(exc)}, kept {len(df)} from {df['Source ID'].nunique()} sources")
    cat = exc["Exclusion category"].str.replace(r" \(conflicting\)", "", regex=True).value_counts()
    w("  " + ", ".join(f"{k}: {v}" for k, v in cat.items()))

    with open(os.path.join(HERE, "manuscript_numbers_v07.txt"), "w") as f:
        f.write("\n".join(out))


if __name__ == "__main__":
    main()
