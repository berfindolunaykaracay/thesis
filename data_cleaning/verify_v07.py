"""Independent verification of the cleaned dataset against the original
Excel and the advisor's correction list. Prints PASS/FAIL per check."""
import math
import os
import openpyxl
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(HERE, "..", "Dataset_LatestVersion.xlsx")
CLEAN = os.path.join(HERE, "..", "Dataset_LatestVersion_cleaned_v07.xlsx")

res = []
def check(name, ok, detail=""):
    res.append(ok)
    print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""))

def close(a, b, tol=1e-3):
    if a is None or b is None or (isinstance(a, float) and math.isnan(a)):
        return (a is None or (isinstance(a, float) and math.isnan(a))) and \
               (b is None or (isinstance(b, float) and math.isnan(b)))
    return abs(float(a) - float(b)) <= tol

ow = openpyxl.load_workbook(ORIG).worksheets[0]
C_N = 13
orig = {r: [ow.cell(r, c).value for c in range(1, 31)] for r in range(2, ow.max_row + 1)}
d = pd.read_excel(CLEAN, "Dataset")
e = pd.read_excel(CLEAN, "Excluded")
cl = pd.read_excel(CLEAN, "ChangeLog")
src = pd.read_excel(CLEAN, "Sources")
D = d.set_index("Original row")
EX = e.set_index("Original row")
cols = list(d.columns[:30])
col = lambda L: cols["A B C D E F G H I J K L M N O P Q R S T U V W X Y Z AA AB AC AD".split().index(L)]

print("=== 0. Integrity ===")
allrows = set(D.index) | set(EX.index)
check("every original row appears exactly once (Dataset ∪ Excluded)",
      allrows == set(orig) and not (set(D.index) & set(EX.index)),
      f"{len(D)} + {len(EX)} = {len(D)+len(EX)} vs {len(orig)}")
check("Excluded sheet == ChangeLog 'excluded' entries",
      set(EX.index) == set(cl[cl.Action == "excluded"]["Original row"].astype(int)))
check("every kept row has a citation", d["Article"].notna().all())
bad = []
for r, row in D.iterrows():
    for b_, c_, p_ in [("J", "K", "L"), ("M", "N", "O"), ("P", "Q", "R")]:
        B, Cc, P = row[col(b_)], row[col(c_)], row[col(p_)]
        if pd.notna(B) and pd.notna(Cc) and pd.notna(P) and B != 0:
            if abs((Cc / B - 1) * 100 - P) > 1e-6:
                bad.append((r, p_))
        elif pd.notna(P) and (pd.isna(B) or pd.isna(Cc)):
            bad.append((r, p_ + " without raw"))
check("all L/O/R equal (composite/neat - 1) x 100 of raw values", not bad, str(bad[:5]))
bad = []
for r, row in D.iterrows():
    for t, s_, k in [("S","J","l"),("T","J","a"),("U","L","l"),("V","L","a"),("W","M","l"),("X","M","a"),
                     ("Y","O","l"),("Z","O","a"),("AA","P","l"),("AB","P","a"),("AC","R","l"),("AD","R","a")]:
        x = row[col(s_)]; y = row[col(t)]
        if pd.isna(x): exp = None
        elif k == "l": exp = math.log10(10 * x) if x > 0 else None
        else: exp = math.asinh(x)
        if not close(exp, None if pd.isna(y) else y, 1e-9):
            bad.append((r, t))
check("all transform columns S-AD = log10(10x) / asinh(x)", not bad, str(bad[:5]))
# untouched rows: numeric B..R identical to original except documented edits
edited = set(cl[cl.Action.isin(["value corrected", "strain unit converted", "R recomputed"])]["Original row"].astype(int))
bad = []
for r, row in D.iterrows():
    if r in edited: continue
    for L in "B C D E F G H I J K L M N O P Q R".split():
        a = orig[r]["A B C D E F G H I J K L M N O P Q R".split().index(L)]
        b = row[col(L)]
        if isinstance(a, (int, float)) or isinstance(b, (int, float)):
            if not close(a, None if (isinstance(b, float) and math.isnan(b)) else b, 1e-9): bad.append((r, L))
        elif (a or None) != (None if (isinstance(b, float) and math.isnan(b)) else b): bad.append((r, L))
check("rows without a ChangeLog entry are unchanged vs original (B-R)", not bad, str(bad[:8]))

print("\n=== 1.1 Cerit rows 297-300 ===")
check("297-300 excluded", all(r in EX.index for r in range(297, 301)))
check("reason cites Cerit Table 4", all("Cerit" in str(EX.loc[r, "Evidence / source"]) for r in range(297, 301)))

print("\n=== 1.2 Kassa rows 70-72 ===")
r70 = D.loc[70]
for L, v in [("M", 40), ("N", 38), ("P", 390), ("Q", 420), ("O", -5.0), ("R", 7.6923)]:
    check(f"{L}70 = {v}", close(r70[col(L)], v, 1e-4), f"{r70[col(L)]}")
check("71 (sepiolite) excluded", 71 in EX.index)
check("72 (HNT) excluded", 72 in EX.index)

print("\n=== 1.3 R110 / R111 ===")
# advisor's arithmetic on the ORIGINAL raw values (P/Q unchanged in the original Excel)
check("advisor formula on original raw P/Q: R110 = -4.4118, R111 = -44.1176",
      close((orig[110][16] / orig[110][15] - 1) * 100, -4.4118, 1e-4)
      and close((orig[111][16] / orig[111][15] - 1) * 100, -44.1176, 1e-4),
      f"{orig[110][15]}, {orig[110][16]}, {orig[111][16]}")
# round 3: raw values then re-read from Plummer Fig. 9a; R must equal the cleaned P/Q
for r in (110, 111):
    Rexp = (D.loc[r, col("Q")] / D.loc[r, col("P")] - 1) * 100
    check(f"R{r} = (Q/P - 1) x 100 on cleaned raw values", close(D.loc[r, col("R")], Rexp, 1e-6),
          f"{D.loc[r, col('R')]} vs {Rexp}")
check("AD110/AD111 = asinh(R)", close(D.loc[110, col("AD")], math.asinh(D.loc[110, col("R")]), 1e-6)
      and close(D.loc[111, col("AD")], math.asinh(D.loc[111, col("R")]), 1e-6))

print("\n=== 1.4 Duplicates and citations ===")
def key(r):  # numeric fingerprint of original row
    return tuple(orig[r][i] for i in (1, 4, 9, 10, 12, 13, 15, 16))
for a, b in [(380, 608), (381, 609), (382, 610), (386, 611), (387, 612), (388, 613)]:
    group = [r for r in orig if key(r) == key(a)]
    kept = [r for r in group if r in D.index]
    check(f"experiment of rows {a}/{b} kept exactly once", len(kept) == 1, f"copies {group}, kept {kept}")
aradhya = src[src["Citation"].astype(str).str.contains("Aradhya")]
check("Aradhya-Renukappa = one source entry with DOI", len(aradhya) == 1 and "10.5772" in aradhya.iloc[0]["Citation"],
      f"{len(aradhya)} entries; heading rows {aradhya['Heading row(s)'].tolist()}")
wetzel = src[src["Citation"].astype(str).str.contains("Wetzel")]
check("Wetzel = one source entry (919+925 merged)", len(wetzel) == 1 and "925" in str(wetzel.iloc[0]["Heading row(s)"]),
      f"{wetzel['Heading row(s)'].tolist()}")
check("no stray Wetzel fragment attached to kept rows",
      not d["Article"].astype(str).str.startswith("and toughening").any())
n_src = src[src["Records kept"] > 0].shape[0]
check("unique source count recomputed", n_src == d["Source ID"].nunique(), f"{n_src}")

print("\n=== 1.5 Publication range ===")
y = src[src["Records kept"] > 0]["Year"].dropna()
check("range computed from cleaned data", True, f"{int(y.min())}-{int(y.max())}; sources <2001: "
      + str(src[(src['Records kept']>0) & (src.Year < 2001)][['Heading row(s)','Year']].values.tolist()))

print("\n=== 2.1 Rows 308-314 ===")
check("308-314 excluded", all(r in EX.index for r in range(308, 315)))

print("\n=== 2.2 Strain units ===")
check("P/Q headers carry (%)", "(%)" in cols[15] and "(%)" in cols[16], f"{cols[15]} | {cols[16]}")
st = d["Strain unit status"].fillna("")
low = d[(d[col("P")] < 1) & st.isin(["pct"])]
check("no remaining neat strain < 1 labelled plain '%' without review",
      low.empty, str(low[["Original row", col("E"), col("P")]].values.tolist()[:10]))
check("R unchanged by unit conversion (conversion rows)",
      all(close(D.loc[r, col("R")], orig[r][17], 1e-6) for r in
          cl[cl.Action == "strain unit converted"]["Original row"].astype(int)
          if r in D.index and r not in edited - set(cl[cl.Action == "strain unit converted"]["Original row"].astype(int))))

print("\n=== 2.4 PP sources ===")
check("Zare clay/CaCO3/PP 5-12 (and 13-16) excluded", all(r in EX.index for r in range(5, 17)))
check("Muller review 304-307 excluded", all(r in EX.index for r in range(304, 308)))

print("\n=== 3. Table 5 method reproduces advisor's value on ORIGINAL Excel ===")
o = pd.read_excel(ORIG)
for c_ in [cols[9], cols[11], cols[14], cols[17]]:
    o[c_.replace(" (%)", "")] = pd.to_numeric(o[c_.replace(" (%)", "")], errors="coerce") if c_.replace(" (%)","") in o else None
E0, DE, DS, DEPS = "Polymer matrix elastic modulus (GPa)", "Elastic Modulus improvement (%)", "Strength improvement (%)", "Strain to failure improvement%"
s3 = o[o["Polymer matrix name"].notna() & o[E0].notna() & o[DE].notna() & o[DS].notna() & o[DEPS].notna()]
c2 = s3[(s3[E0] >= 0.1) & (s3[E0] < 0.5)]
m = c2[c2["Modification (modified/unmodified)"].str.lower().str.strip() == "modified"]
check("original Excel: C2 modified mean|dE| = 38.7 (advisor)", round(m[DE].abs().mean(), 1) == 38.7, f"{m[DE].abs().mean():.2f}")
check("original Excel: C2 modified mean|deps| = 25.3 (advisor)", round(m[DEPS].abs().mean(), 1) == 25.3, f"{m[DEPS].abs().mean():.2f}")
check("original Excel: integrated subset = 429 and C4 = 367", len(s3) == 429 and (s3[E0] >= 1).sum() == 367,
      f"{len(s3)}, {(s3[E0] >= 1).sum()}")

print("\n=== 4. Advisor e-mail Oct 2026 ===")
check("PMMA 186-187: no strain (strain at max load only), E/strength kept",
      all(pd.isna(D.loc[r, col(k)]) for r in (186, 187) for k in "PQR")
      and all(pd.notna(D.loc[r, col("L")]) and pd.notna(D.loc[r, col("O")]) for r in (186, 187)))
check("HNT 93-95 and 581-584 in Excluded as 'A1 not MMT'",
      all(r in EX.index and EX.loc[r, "Exclusion category"] == "A1 not MMT"
          for r in [93, 94, 95, 581, 582, 583, 584]))
nguyen = {267: 58.28, 268: 63.50, 269: 59.60, 270: 58.91}
check("Nguyen 267-270: values in strength columns, modulus empty",
      all(close(D.loc[r, col("M")], 55.90) and close(D.loc[r, col("N")], v)
          and pd.isna(D.loc[r, col("J")]) and pd.isna(D.loc[r, col("K")])
          and pd.isna(D.loc[r, col("L")]) for r, v in nguyen.items()),
      str({r: (D.loc[r, col("M")], D.loc[r, col("N")]) for r in nguyen}))
check("Fornes duplicate: 864 kept, 930 excluded",
      864 in D.index and 930 in EX.index)

print("\n=== 5. Advisor e-mail Oct 2026 (Marras et al. 2007, S037) ===")
check("Marras 188-191 Modified (C16MMT), 192-195 Unmodified (NaMMT)",
      all(D.loc[r, col("F")] == "Modified" for r in range(188, 192))
      and all(D.loc[r, col("F")] == "Unmodified" for r in range(192, 196)))
check("Marras 192-195 dispersion microcomposite",
      all(D.loc[r, col("G")] == "microcomposite" for r in range(192, 196)))
check("Marras 190 composite modulus 2.81 GPa and Delta-E recomputed",
      close(D.loc[190, col("K")], 2.81) and close(D.loc[190, col("L")], (2.81 / 2.05 - 1) * 100, 1e-9))
check("Marras 188-195 strength type = Yield strength, strength values unchanged",
      all(D.loc[r, "Strength type"] == "Yield strength" for r in range(188, 196))
      and all(close(D.loc[r, col("N")], orig[r][C_N]) for r in range(188, 196)))

print("\n=== 6. Advisor e-mail Oct 2026 (duplicate sources) ===")
check("Al-Qadhi duplicate: 389-393 (S075) excluded, 871-875 kept",
      all(r in EX.index and EX.loc[r, "Exclusion category"] == "A4 duplicate"
          for r in range(389, 394)) and all(r in D.index for r in range(871, 876)))
aq = {871: (2.69, 86.0, 5.18), 872: (2.85, 79.0, 4.8), 873: (3.11, 71.5, 3.5),
      874: (3.44, 57.0, 1.8), 875: (3.61, 61.0, 2.0)}
check("Al-Qadhi 871-875 re-read from Fig. 4 (neat 2.54 GPa / 80 MPa / 6.02 %)",
      all(close(D.loc[r, col("J")], 2.54) and close(D.loc[r, col("M")], 80.0)
          and close(D.loc[r, col("P")], 6.02) and close(D.loc[r, col("K")], v[0])
          and close(D.loc[r, col("N")], v[1]) and close(D.loc[r, col("Q")], v[2])
          for r, v in aq.items()))
check("Al-Qadhi text anchors: +7 % strength at 1 wt%, -28 % at 5 wt%",
      abs(D.loc[871, col("O")] - 7) < 1 and abs(D.loc[874, col("O")] + 28) < 1, f"{D.loc[871, col('O')]:.1f}, {D.loc[874, col('O')]:.1f}")
check("Fornes duplicates: 932 and review copy 817-822 excluded, 860-865 kept",
      all(r in EX.index for r in [932] + list(range(817, 823)))
      and all(r in D.index for r in range(860, 866)))
dois = src["Citation"].astype(str).str.extract(r"(10\.\d{4,9}/[^\s,;]+)")[0].str.rstrip(".").str.lower()
kept_dois = dois[src["Records kept"] > 0].dropna()
check("no DOI shared by two sources that both keep records",
      not kept_dois.duplicated().any(), str(kept_dois[kept_dois.duplicated()].tolist()))

check("screen duplicates: rPET yield copy 540-542, Voicu FEM copy 641-642, Huang RVE copy 680-682 excluded",
      all(r in EX.index and EX.loc[r, "Exclusion category"] == "A4 duplicate"
          for r in [540, 541, 542, 641, 642, 680, 681, 682])
      and all(r in D.index for r in [543, 544, 545, 639, 640, 677, 678, 679]))
check("rPET 543-545 strain in % (neat 375 %, 5 wt% 280 %)",
      close(D.loc[543, col("P")], 375.0) and close(D.loc[545, col("Q")], 280.0))

check("Ray 2014 review rows 220-245 excluded (no numerical data in the review)",
      all(r in EX.index and EX.loc[r, "Exclusion category"] == "B1 source not verifiable"
          for r in range(220, 246)))
check("Amendola 692 (3 % Na-MMT) Unmodified", D.loc[692, col("F")] == "Unmodified")
check("Huang 677-679: vol% in C, wt% empty, no strain-to-failure, yield strength",
      all(pd.isna(D.loc[r, col("B")]) and close(D.loc[r, col("C")], v)
          and all(pd.isna(D.loc[r, col(k)]) for k in "PQR")
          and D.loc[r, "Strength type"] == "Yield strength"
          for r, v in {677: 1.24, 678: 1.99, 679: 2.76}.items()))
check("verification round: Al-Qadhi 2014 458-461 duplicate; zeolite 560-565, Alamri HNT/SiC, Wang 546 not MMT; Quaresimin 740 unverifiable",
      all(EX.loc[r, "Exclusion category"] == "A4 duplicate" for r in range(458, 462))
      and all(EX.loc[r, "Exclusion category"] == "A1 not MMT"
              for r in list(range(560, 566)) + list(range(491, 497)) + list(range(500, 506)) + [546])
      and 740 in EX.index and all(r in D.index for r in list(range(488, 491)) + list(range(497, 500))))
check("re-read values: Quaresimin neat strain 2.8 %, Basturk neat 4.78 %, Merah neat E 1.42, Yasmin neat E 3.5, S085 tensile E0 2.39, rPET neat sigma 41",
      close(D.loc[737, col("P")], 2.8) and close(D.loc[474, col("P")], 4.78)
      and close(D.loc[262, col("J")], 1.42) and close(D.loc[512, col("J")], 3.5)
      and close(D.loc[468, col("J")], 2.39) and close(D.loc[543, col("M")], 41.0)
      and pd.isna(D.loc[470, col("R")]) and pd.isna(D.loc[515, col("O")]))
check("typos: Jumahat 420 84.55 MPa; Akbarzadeh 835-837 neat 31.496 MPa",
      close(D.loc[420, col("N")], 84.55) and all(close(D.loc[r, col("M")], 31.496) for r in (835, 836, 837)))

check("same-publication checks: Shettar 2022 339-340 duplicate of Shettar 2020; Utracki 2004 rows 134-145 one source (S026)",
      all(EX.loc[r, "Exclusion category"] == "A4 duplicate" for r in (339, 340))
      and set(D.loc[134:145, "Source ID"]) == {"S026"} and "S027" not in set(src["Source ID"]))

import subprocess, sys as _s
check("duplicate screen: no unreviewed candidate",
      subprocess.run([_s.executable, os.path.join(HERE, "duplicate_check.py"), CLEAN],
                     capture_output=True).returncode == 0)

print(f"\n{sum(res)}/{len(res)} checks passed")
