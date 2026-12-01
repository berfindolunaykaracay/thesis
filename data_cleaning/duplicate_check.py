"""
Systematic duplicate screen of the cleaned dataset (advisor e-mail, Oct 2026:
"check records from the same publication and duplicate DOIs systematically").

Source level
  S1  same DOI (DOI from the citation, else from DOI_SUPPLEMENT = Zotero item)
  S2  near-identical title (normalised, ratio >= 0.85)
  S3  same first-author surname and year
Record level (retained records only, across DIFFERENT sources)
  R1  same loading and >= 2 identical nanocomposite values (E, sigma, eps)
  R2  same loading and >= 2 identical relative changes (dE%, dS%, dEps%),
      catches copies whose raw values were re-scaled (e.g. review tables)
  R3  identical neat-matrix triple (E0, sigma0, eps0) for the same matrix
      (shared reference specimen -> same laboratory / same experiment?)
Within source
  R4  two records identical in every numeric field

Each hit is a CANDIDATE: it is checked against the source PDFs before any
record is excluded. Known, already-reviewed groups are listed in REVIEWED so
the screen reports only what is new; the screen fails (exit code 1) when an
unreviewed candidate appears.

usage: duplicate_check.py [cleaned.xlsx] [report.xlsx]
"""
import difflib
import itertools
import os
import re
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "Dataset_LatestVersion_cleaned_v07.xlsx")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "duplicate_check_report.xlsx")

# DOIs of sources whose citation text has none (Zotero library, title match)
DOI_SUPPLEMENT = {
    "S001": "10.1002/pc.27924", "S002": "10.1016/j.clay.2016.12.033",
    "S003": "10.1002/mame.202000595", "S004": "10.1016/j.polymer.2005.05.006",
    "S005": "10.3390/polym12030601", "S006": "10.1007/s10853-015-8873-8",
    "S007": "10.1590/1980-5373-MR-2015-0375", "S008": "10.1016/j.jcis.2016.09.080",
    "S009": "10.1016/j.clay.2017.03.043", "S010": "10.1177/0095244319865573",
    "S011": "10.1016/j.eurpolymj.2006.11.028", "S012": "10.1016/j.compositesa.2011.07.007",
    "S013": "10.1177/0967391119877040", "S014": "10.1002/adfm.201605378",
    "S015": "10.1016/j.compscitech.2015.07.014", "S016": "10.1016/j.compositesb.2015.11.043",
    "S017": "10.1016/j.jmrt.2020.08.097", "S018": "10.1038/s41598-022-06465-4",
    "S019": "10.1016/j.conbuildmat.2020.118536", "S020": "10.1021/ma061445w",
    "S021": "10.1080/09276440.2016.1166742", "S023": "10.1002/polb.10088",
    "S024": "10.1002/app.25740", "S030": "10.1002/app.29066",
    "S033": "10.1088/2053-1591/aad60c", "S143": "10.1021/la047709u",
    "S146": "10.1016/s0266-3538(03)00060-5", "S148": "10.1016/j.engfracmech.2006.05.018",
}

# candidate groups already checked against the sources: key -> verdict
REVIEWED = {
    "recs:S085-S089": "not a duplicate: one coincident pair (3 wt%, 58 MPa / 2.0 %); "
                      "different neat epoxy, other loadings differ",
    "neat:S072-S130": "not a duplicate: two reviews quoting the same Toyota nylon 6 "
                      "reference; different loadings (no common formulation)",
    "neat:S132-S133": "not a duplicate: same group and neat epoxy, different loadings "
                      "(1/3/5 vs 2/4 wt%)",
    "neat:S139-S149-S150": "same HMW nylon 6 matrix (Paul group); the only common "
                           "formulations (rows 930, 932) already excluded",
    "rows:693-694": "not a duplicate: 3 % MMT-A1100 and 3 % MMT-A1120 both 2.3 GPa "
                    "(Amendola 2012, Table 1)",
    "group:S038-S072": "not a duplicate: two Okada & Usuki reviews quoting Toyota nylon 6 "
                       "data at different loadings (4.2 vs 1.5/3.9/6.8 wt%); no common "
                       "formulation, none in the three-property subset",
    "group:S139-S149": "same HMW nylon 6 matrix (Paul group); common formulations "
                       "(930, 932) already excluded, other clays differ",
    "group:S139-S150": "same HMW nylon 6 matrix (Paul group); different organoclays, "
                       "no common formulation",
    "group:S149-S150": "same HMW nylon 6 matrix (Paul group); different clays, no "
                       "common values",
    "group:S143-S147": "false match: different authors named Wang K (epoxy 2005 vs "
                       "PP modelling 2013)",
    "rows:512-513": "not a duplicate: Nanomer I.28E and Cloisite 30B both 3.67 GPa "
                    "at 1 wt% (Yasmin 2006, Fig. 7, overlapping points)",
    "rows:775-780": "not a duplicate: different design-of-experiment runs (12, 17) "
                    "with equal results (Stojsic 2022, Table 3)",
    "title:S026-S027": "same book (Utracki 2004), different figures/tables, no common data",
    "title:S026-S028": "same book (Utracki 2004), different figures/tables, no common data",
    "title:S027-S028": "same book (Utracki 2004), different figures/tables, no common data",
    "author:S013-S019": "false match (citation starts with the title); different articles",
    "author:S066-S067": "different articles (Shettar 2020): different matrices/values",
    "author:S080-S081": "different articles (Jumahat 2012): different epoxy systems/values",
    "author:S149-S150": "different articles (Fornes 2004, Polymer vs Macromolecules): "
                        "different clays, no common values",
}

N = {"wt": "MMT weight%", "mat": "Polymer matrix name",
     "E0": "Polymer matrix elastic modulus (GPa)", "E": "Nanocomposite Elastic Modulus (GPa)",
     "dE": "Elastic Modulus improvement (%)",
     "S0": "Polymer matrix Strength (MPa)", "S": "Nanocomposite Strength (MPa)",
     "dS": "Strength improvement (%)",
     "e0": "Polymer matrix strain to failure (%)", "e": "Nanocomposite strain to failure (%)",
     "de": "Strain to failure improvement%"}


def doi_of(sid, cit):
    m = re.search(r"10\.\d{4,9}/[^\s,;]+", str(cit))
    d = m.group(0).rstrip(".") if m else DOI_SUPPLEMENT.get(sid)
    return d.lower() if d else None


def title_of(cit):
    c = str(cit).replace("\n", " ")
    m = re.search(r"[“\"](.+?)[,.]?[”\"]", c)
    t = m.group(1) if m else c
    return re.sub(r"[^a-z0-9]", "", t.lower())


def first_author(cit):
    c = str(cit).strip()
    m = re.match(r"(?:[A-Z]\.[\s-]*)+(?:[A-Z]\.\s*)*([A-ZÀ-Þ][\w'’-]+)", c)      # "M. Al-Qadhi"
    if not m:
        m = re.match(r"([A-ZÀ-Þ][\w'’-]+)[\s,]", c)                              # "Fornes T," / "Wang K"
    return m.group(1).lower() if m else None


def r(x, k=2):
    return None if pd.isna(x) else round(float(x), k)


def main():
    d = pd.read_excel(SRC, "Dataset")
    s = pd.read_excel(SRC, "Sources")
    s["doi"] = [doi_of(a, b) for a, b in zip(s["Source ID"], s["Citation"])]
    s["title"] = s["Citation"].map(title_of)
    s["author"] = s["Citation"].map(first_author)
    live = s[s["Records kept"] > 0].reset_index(drop=True)
    hits = []  # (check, key, sources, detail)

    # ---- source level -----------------------------------------------------
    for doi, g in live.dropna(subset=["doi"]).groupby("doi"):
        if len(g) > 1:
            hits.append(("S1 same DOI", "doi:" + doi, ",".join(g["Source ID"]), doi))
    for i, j in itertools.combinations(range(len(live)), 2):
        a, b = live.iloc[i], live.iloc[j]
        ta, tb = a["title"][:120], b["title"][:120]
        if len(ta) > 15 and len(tb) > 15:
            q = difflib.SequenceMatcher(None, ta, tb).ratio()
            if q >= 0.85:
                hits.append(("S2 similar title", f"title:{a['Source ID']}-{b['Source ID']}",
                             f"{a['Source ID']},{b['Source ID']}", f"ratio {q:.2f}"))
        if a["author"] and a["author"] == b["author"] and a["Year"] == b["Year"]:
            hits.append(("S3 same first author + year", f"author:{a['Source ID']}-{b['Source ID']}",
                         f"{a['Source ID']},{b['Source ID']}", f"{a['author']} {a['Year']}"))

    # same first author, any year, sharing a neat-matrix value (within 1 %)
    neat = d.groupby("Source ID")[[N["E0"], N["S0"]]].agg(lambda x: set(x.dropna().round(3)))
    auth = dict(zip(live["Source ID"], live["author"]))
    ids = sorted(i for i in neat.index if auth.get(i))
    for a, b in itertools.combinations(ids, 2):
        if auth[a] != auth[b]:
            continue
        near = [f"{c}: {x} ~ {y}" for c in (N["E0"], N["S0"]) for x in neat.loc[a, c]
                for y in neat.loc[b, c] if abs(x - y) <= 0.01 * max(abs(x), abs(y))]
        if near:
            hits.append(("S4 same first author + shared neat value", f"group:{a}-{b}",
                         f"{a},{b}", f"{auth[a]}: " + "; ".join(near[:3])))

    # ---- record level -----------------------------------------------------
    recs = d.to_dict("records")
    for a, b in itertools.combinations(recs, 2):
        same_src = a["Source ID"] == b["Source ID"]
        if r(a[N["wt"]], 1) != r(b[N["wt"]], 1):
            continue
        vals = lambda x, ks, k: [r(x[N[c]], k) for c in ks]
        if same_src:
            fa = [r(a[N[c]], 4) for c in ("E0", "E", "S0", "S", "e0", "e")]
            fb = [r(b[N[c]], 4) for c in ("E0", "E", "S0", "S", "e0", "e")]
            if fa == fb and any(v is not None for v in fa):
                hits.append(("R4 identical records within source",
                             f"rows:{a['Original row']}-{b['Original row']}", a["Source ID"],
                             f"rows {a['Original row']} = {b['Original row']}"))
            continue
        for chk, ks, k in (("R1 same loading + >=2 equal composite values", ("E", "S", "e"), 2),
                           ("R2 same loading + >=2 equal relative changes", ("dE", "dS", "de"), 1)):
            same = [c for c, x, y in zip(ks, vals(a, ks, k), vals(b, ks, k)) if x is not None and x == y]
            if len(same) >= 2:
                pair = sorted([a["Source ID"], b["Source ID"]])
                hits.append((chk, f"recs:{pair[0]}-{pair[1]}", ",".join(pair),
                             f"rows {a['Original row']} & {b['Original row']}: equal {'/'.join(same)}"))
    base = d.dropna(subset=[N["E0"], N["S0"]])
    for key, g in base.groupby([base[N["mat"]].str.lower(), base[N["E0"]].round(3),
                                base[N["S0"]].round(2), base[N["e0"]].round(2).fillna(-1)]):
        if g["Source ID"].nunique() > 1:
            srcs = sorted(g["Source ID"].unique())
            hits.append(("R3 same neat-matrix triple", "neat:" + "-".join(srcs), ",".join(srcs),
                         f"{key[0]} E0={key[1]} S0={key[2]} e0={key[3]}"))

    rep = pd.DataFrame(hits, columns=["Check", "Key", "Sources", "Detail"])
    # one line per (check, key); collect record details
    rep = rep.groupby(["Check", "Key", "Sources"], as_index=False)["Detail"].agg(
        lambda x: "; ".join(sorted(set(x)))[:600])
    rep["Status"] = rep["Key"].map(lambda k: REVIEWED.get(k, "NEW - to be checked against the source"))
    cites = dict(zip(s["Source ID"], s["Citation"].astype(str).str.replace("\n", " ").str[:140]))
    rep["Citations"] = rep["Sources"].map(lambda x: " || ".join(f"{i}: {cites[i]}" for i in x.split(",")))
    rep.to_excel(OUT, index=False)
    new = rep[rep["Status"].str.startswith("NEW")]
    print(f"sources: {len(s)} ({len(live)} with retained records); DOI known for "
          f"{live['doi'].notna().sum()} of {len(live)}")
    print(rep.groupby("Check").size().to_string())
    print(f"{len(rep)} candidate groups, {len(new)} not yet reviewed -> {OUT}")
    return 1 if len(new) else 0


if __name__ == "__main__":
    sys.exit(main())
