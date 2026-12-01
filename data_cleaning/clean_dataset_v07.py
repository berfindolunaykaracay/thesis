"""
Dataset cleaning for manuscript v0.7 (advisor correction list, Sept 2026).

Input : Dataset_LatestVersion.xlsx            (left untouched)
Output: Dataset_LatestVersion_cleaned_v07.xlsx
        sheets: Dataset   - records retained for analysis (original columns
                            A-AD + provenance columns)
                Excluded  - removed records with reason and evidence
                ChangeLog - every edit/exclusion keyed by original row
                Sources   - unique sources after merging, with years
                Unresolved- items that could not be verified offline

Row numbers everywhere are ORIGINAL Excel row numbers (header = row 1).
"""
import math
import os
import re
from collections import OrderedDict

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
SRC = os.path.join(ROOT, "Dataset_LatestVersion.xlsx")
OUT = os.path.join(ROOT, "Dataset_LatestVersion_cleaned_v07.xlsx")

# column indices (1-based) in the original sheet
C = {k: i for i, k in enumerate(
    "A B C D E F G H I J K L M N O P Q R S T U V W X Y Z AA AB AC AD".split(), 1)}

def rng(a, b):
    return list(range(a, b + 1))

# ---------------------------------------------------------------- exclusions
# (rows, category, reason, evidence)
EXCLUDE = [
    (rng(297, 300), "A1 not MMT",
     "10-40% values are organic epoxide-modifier contents, not MMT loadings; "
     "records do not belong to a polymer/MMT dataset (advisor item 1.1).",
     "Cerit et al. 2016, Int. J. Polym. Sci., Table 4, doi:10.1155/2016/4968365"),
    ([71], "A1 not MMT",
     "Sepiolite-filled PCL, not MMT (advisor item 1.2).",
     "Kassa et al. 2020, Polym. Polym. Compos., Table 3, doi:10.1177/0967391119877040"),
    ([72], "A1 not MMT",
     "Halloysite (HNT)-filled PCL, not MMT (advisor item 1.2).",
     "Kassa et al. 2020, Polym. Polym. Compos., Table 3"),
    (rng(608, 613), "A4 duplicate",
     "Exact repeat of rows 380-382 and 386-388 (same Aradhya & Renukappa "
     "chapter entered twice) (advisor item 1.4).",
     "Aradhya & Renukappa 2020, IntechOpen, doi:10.5772/intechopen.88236"),
    (rng(380, 382), "A4 duplicate",
     "Numerically identical to rows 360-362 (Rashmi, Renukappa et al. 2011, "
     "same research group). The earlier journal article is kept as the "
     "primary source; the 2020 book-chapter copy is removed so the same "
     "experiment is not counted twice.",
     "Rashmi et al. 2011, Mater. Des. 32:4528; Aradhya & Renukappa 2020"),
    (rng(308, 311), "B1 source not verifiable",
     "Recorded as PLA/tensile, but the cited article is an epoxy/nanoclay "
     "study. No PLA source table/figure could be identified; per advisor "
     "item 2.1 an unverifiable record is not used in the final analysis.",
     "Cited: Fakhreddini-Najafabadi et al. 2021, JMRT 15:5375, "
     "doi:10.1016/j.jmrt.2021.10.129"),
    (rng(312, 314), "B1 source not verifiable",
     "Recorded as PCL/tensile, but the cited article is an epoxy study "
     "(DMA, flexure, shape memory). No PCL source identified (advisor item 2.1).",
     "Cited: Mat Yazik et al. 2020, Polym. Bull. 77:5913, "
     "doi:10.1007/s00289-019-03049-7"),
    (rng(304, 307), "B1 source not verifiable",
     "PP values attributed to a review (Muller et al. 2017). The review full "
     "text (PMC5408166) contains no PP tensile strength or elongation data "
     "matching these rows, so the records cannot be linked to an original "
     "publication (advisor item 2.4). Same 1/3/5/7 wt% rounded pattern as "
     "rows 308-314.",
     "Muller et al. 2017, Nanomaterials 7:74, doi:10.3390/nano7040074"),
    (rng(23, 26), "B1 source not verifiable",
     "Rows are labelled Epoxy but the source heading is Plummer et al. 2005, "
     "a polyurethane study (the same article also heads rows 110-111 as PU). "
     "Source-polymer mismatch; no epoxy source identified.",
     "Plummer et al. 2005, Polymer"),
    (rng(5, 16), "B2 co-filler confounded",
     "Clay/CaCO3/PP ternary system. The experimental data originate from a "
     "response-surface design in which CaCO3 content also varies (e.g. four "
     "different moduli at a constant 2 wt% clay), while the reference is "
     "neat PP. The relative changes therefore include the CaCO3 effect and "
     "cannot be attributed to MMT (advisor item 2.4). In addition, the "
     "recorded strength and strain values have no source: Zare & Rhee 2017 "
     "(Table 2) gives only E, K, G and Poisson ratio, and the original "
     "experimental study (Zare, Garmabi & Sharif 2011, J. Appl. Polym. Sci. "
     "122:3188, Tables III-IV) reports no strain at break and strength ratios "
     "of 0.86-1.00 (the records show increases). Excluded; not usable as a "
     "sensitivity case.",
     "Zare & Rhee 2017, Appl. Clay Sci. 137:176; original data: Zare, "
     "Garmabi & Sharif 2011, J. Appl. Polym. Sci. 122:3188"),
    (rng(919, 928), "A1 not MMT",
     "The cited Wetzel et al. (2006) study concerns TiO2 and Al2O3 "
     "nanoparticles in epoxy, not MMT. The split citation (rows 919/925) "
     "was merged into one source before exclusion (advisor item 1.4).",
     "Wetzel et al. 2006, Eng. Fract. Mech. 73:2375, "
     "doi:10.1016/j.engfracmech.2006.05.018"),
    (rng(153, 155), "A1 not MMT",
     "Polystyrene-sepiolite system; sepiolite is not MMT (same rule as "
     "advisor item 1.2 for Kassa row 71).",
     "Rehman et al. 2022 (title: Polystyrene-Sepiolite Clay Nanocomposites)"),
    (rng(61, 63), "A1 not MMT",
     "Hybrid halloysite/organo-bentonite filler system; the MMT contribution "
     "cannot be isolated (same rule as advisor item 1.2). The neat NR "
     "modulus (5.5 'GPa') is also physically implausible for natural rubber, "
     "so the regime assignment was wrong as well.",
     "Abhisha et al. 2020, J. Elastomers Plast. 52:432"),
    (rng(576, 580), "B3 reference not neat matrix",
     "The 'neat matrix' values (E = 97 GPa, strength = 756 MPa) describe a "
     "Ti6Al4V/carbon-fibre/epoxy laminate, not a neat polymer; the "
     "neat-matrix stiffness regime cannot be assigned.",
     "Jamsheed et al. 2025, Polym. Compos."),
    (rng(824, 825), "B3 reference not neat matrix",
     "Glass-fibre/UP laminate (reference E = 9.6 GPa, flexural strength "
     "192 MPa), not a neat UP matrix.",
     "'Effect of Nanoclay on Quasi Static Perforation of Thin Polymer "
     "Composites Laminates' (bibliographic data incomplete)"),
    (rng(406, 410), "B4 implausible values",
     "Neat epoxy modulus recorded as 100 GPa and composite values of "
     "10-185 GPa; physically implausible and not recoverable without the "
     "source table.",
     "Lam & Lau 2009, J. Thermoplast. Compos. Mater. 22:213"),
    (rng(202, 205), "B4 implausible values",
     "Neat chitosan modulus 9.74 GPa with strength 2.94 MPa and strain 55% "
     "is internally inconsistent (probable MPa/GPa unit error); the "
     "stiffness regime (C1 vs C4) cannot be assigned reliably.",
     "'Fabrication and Mechanical Properties of Chitosan-Montmorillonite' "
     "(bibliographic data incomplete)"),
    (rng(162, 167), "A4 duplicate (conflicting)",
     "Same article as rows 473-478 (Basturk & Erbas 2018) extracted a second "
     "time with different numbers. Rows 473-478 (full citation, values to "
     "three decimals, part of a larger tensile+flexural extraction) are "
     "retained (confirmed against the article text: 1 wt% clay/epoxy "
     "2865.68 MPa and 71.8 MPa = row 474); this set is removed.",
     "Basturk & Erbas 2018, Mater. Res. Express 5:095302"),
    (rng(353, 356), "A4 duplicate",
     "Exact numeric repeat of rows 443-446 (Jeyakumar et al.); the fuller "
     "extraction at 443-454 is retained. Dispersion labels differ between "
     "the two copies (see Unresolved).",
     "Jeyakumar et al., Int. J. Adv. Manuf. Technol."),
    ([201], "A4 duplicate",
     "Identical in every field to row 200 within the same source.",
     "Zanetti et al. 2002, Chem. Mater. 14:189"),
    (rng(252, 256), "B1 source not verifiable",
     "Recorded as PMMA, but the cited book chapter contains no PMMA tensile "
     "data; its only tensile plots (Figs. 5.5-5.6, after Neeraja et al. "
     "2016) concern Kevlar/S-glass/polyester fabric hybrid composites and "
     "give no strain-to-failure. Checked in the Zotero PDF.",
     "Saikia 2019/2020, in Two-Dimensional Nanostructures for Biomedical "
     "Technology, Ch. 5"),
    (rng(289, 293), "A1 not MMT",
     "Review Table rows for single-, double- and multi-walled carbon "
     "nanotubes in epoxy (Domun et al. 2015, CNT table), not clay. Checked "
     "in the Zotero PDF.", "Domun et al. 2015, Nanoscale 7:10294, CNT table"),
    ([296], "A1 not MMT",
     "Silica nanoparticle entry of the review (Nanopox/sol-gel silica), not "
     "clay.", "Domun et al. 2015, silica table (entry 37/40)"),
    (rng(537, 539), "A1 not MMT",
     "Polyethylene filled with multi-walled carbon nanotubes (second system "
     "of the article); E +60% at 5 wt% CNT matches the rows.",
     "Zicans et al. 2015, ZAMM 95:1165, Section 4"),
    ([847], "A1 not MMT",
     "Nylon 6 with 5 wt% glass fibre (E 3.26 GPa, 72.6 MPa, 14%), not MMT.",
     "Cho & Paul 2001, Polymer 42:1083, Table 4"),
    ([849], "B3 reference not neat matrix",
     "Literature values quoted in a comparison table (N6/clay MW 15,000 vs "
     "neat N6 MW 20,000): secondary data with a molecular-weight-mismatched "
     "reference.", "Cho & Paul 2001, comparison table p. 1091"),
    (rng(319, 335), "A1 not MMT",
     "Zhang et al. 2016 contains no MMT: the fillers are CTBN rubber (R), "
     "nanosilica (S) and halloysite (H); the rows are 5R/10R/10S5R/10S10R/"
     "10H5R/10H10R with three hardeners. Checked in the Zotero PDF (Table 3).",
     "Zhang et al. 2016, Compos. Part A 80:82, Table 3"),
    (rng(383, 385), "A1 not MMT",
     "Epoxy-TiO2 series of the chapter (2/5/7 wt% TiO2), not MMT.",
     "Aradhya & Renukappa 2020, Table 2"),
    (rng(301, 303), "B1 source not verifiable",
     "The cited chapter is a general overview of nanofiller types; it "
     "contains no HDPE tensile data (checked in the Zotero PDF).",
     "Dantas de Oliveira & Beatrice 2019, IntechOpen"),
    (rng(336, 338), "B1 source not verifiable",
     "The cited review deals with gas-barrier properties; it contains no "
     "PA6 modulus/strength/strain data (checked in the Zotero PDF).",
     "Wolf et al. 2018, J. Membr. Sci. 556"),
    ([651], "A4 duplicate",
     "Identical in every field to row 650 within the same source.",
     "Manias et al. 2001, Chem. Mater. 13:3516"),
    # --- round 3: open items checked against the Zotero PDFs -----------
    (rng(647, 650) + [652], "B1 source not verifiable",
     "The recorded values (E 0.6 -> 0.5-1.5 GPa, strain 80 -> 40-70, "
     "3/6/9 wt%) do not appear in the cited review. Its only tensile data "
     "(Fig. 7, adapted from ref. 12) differ (neat E ~0.66 GPa, strain at "
     "break ~740 %, loadings in vol%).",
     "Manias et al. 2001, Chem. Mater. 13:3516, Fig. 7 (Zotero PDF)"),
    (rng(246, 251), "B1 source not verifiable",
     "The cited review contains no PP tensile data (only PBSA tensile "
     "properties, Fig. 6); the recorded PP values cannot be traced.",
     "Ray 2014, Macromol. Chem. Phys. (Zotero PDF)"),
    (rng(794, 799), "B3 reference not neat matrix",
     "Foam study: nanocomposite foams of different relative density "
     "(PMMA 0.52-0.56, HDPE 0.95). No neat PMMA foam was tested (the 2.8 GPa "
     "reference is solid PMMA while strength/strain are foam values); the "
     "neat HDPE foam did not fail (Fig. 3b).",
     "Jo & Naguib 2007, J. Phys. Conf. Ser. 61:861, Figs. 3-4"),
    (rng(443, 454), "B3 reference not neat matrix",
     "Glass-fibre-reinforced epoxy laminates: the reference (E 7.1 GPa, "
     "270 MPa) is unfilled glass/epoxy, not neat epoxy. The article has no "
     "XRD/TEM, so the dispersion labels are also unsupported.",
     "Jeyakumar et al. 2017, Int. J. Adv. Manuf. Technol. 93:527"),
    ([827], "A4 duplicate",
     "Same 1 wt% experimental values as row 826 (Table 1), entered a second "
     "time with the label 'Simulated'.",
     "Chinnapandi et al. 2024, J. Phys. Conf. Ser. 2817:012020, Table 1"),
    # --- round 5: advisor e-mail, Oct 2026 -------------------------------
    (rng(93, 95), "A1 not MMT",
     "Halloysite nanotube (HNT) model study, not MMT (advisor e-mail, Oct "
     "2026: HNT records moved out of the MMT dataset).",
     "Zare et al. 2022, Sci. Rep., title: 'Development of a model for "
     "modulus of polymer halloysite nanotube nanocomposites' (Zotero PDF)"),
    (rng(581, 584), "A1 not MMT",
     "Epoxy/halloysite nanotube (HNT) nanocomposites, not MMT (advisor "
     "e-mail, Oct 2026).",
     "Ravichandran et al. 2019, SN Appl. Sci. 1, doi:10.1007/s42452-019-0323-9 "
     "(Zotero PDF)"),
    ([930], "A4 duplicate",
     "Same experiment as row 864: the (HE)2M1R1-WY series of Fornes, Hunter "
     "& Paul 2004 (Table 3) repeats the HMW nylon 6 data of Fornes et al. "
     "2001 (Table 3; same Capron B135WP matrix and (HE)2M1R1 organoclay; "
     "identical E 3.92 GPa, yield strength 84.9 MPa, elongation 119 %). The "
     "2004 paper cites the 2001 study as ref. [3]. The earlier primary record "
     "(864) is kept (advisor e-mail, Oct 2026).",
     "Fornes et al. 2001, Polymer 42:9929, Table 3; Fornes, Hunter & Paul "
     "2004, Polymer 45:2321, Table 3 (Zotero PDFs)"),
    # --- round 6: advisor e-mail, Oct 2026 (duplicate sources) -----------
    (rng(389, 393), "A4 duplicate",
     "Same article as rows 871-875 (Al-Qadhi, Merah & Gasem 2013, same DOI, "
     "1/2/3.5/5/10 wt%). The article contains a single experimental series "
     "whose values are given only in Fig. 4; the two entries are two "
     "readings of the same figure (this one has a 2 wt% fracture strain of "
     "0.2 %, while Fig. 4b shows ~4.8 %). Rows 871-875, re-read from Fig. 4, "
     "are kept (advisor e-mail, Oct 2026).",
     "Al-Qadhi et al. 2013, J. Mater. Sci. 48:3798, Fig. 4, "
     "doi:10.1007/s10853-013-7180-5 (Zotero PDF)"),
    ([932], "A4 duplicate",
     "Same experiment as row 865: the 7.2 wt% (HE)2M1R1-WY record of Fornes, "
     "Hunter & Paul 2004 (Table 3) repeats the HMW nylon 6 data of Fornes et "
     "al. 2001 (Table 3; identical E 5.70 GPa, yield strength 97.6 MPa, "
     "elongation 4 vs 4.1 %). Companion of the excluded row 930; the earlier "
     "primary record (865) is kept (advisor e-mail, Oct 2026: systematic "
     "duplicate check).",
     "Fornes et al. 2001, Polymer 42:9929, Table 3; Fornes, Hunter & Paul "
     "2004, Polymer 45:2321, Table 3 (Zotero PDFs)"),
    (rng(817, 822), "A4 duplicate",
     "Secondary copy of Fornes et al. 2001 (Table 3, LMW/MMW/HMW nylon 6 with "
     "3.1-7.2 wt% organoclay) quoted in the Sinha Ray & Okamoto review: "
     "modulus and strength identical to rows 860-865. The primary records "
     "(860-865) are kept (advisor e-mail, Oct 2026: systematic duplicate "
     "check).",
     "Sinha Ray & Okamoto 2003, Prog. Polym. Sci. 28:1539; Fornes et al. "
     "2001, Polymer 42:9929, Table 3"),
    # --- systematic duplicate screen (duplicate_check.py), Oct 2026 --------
    (rng(540, 542), "A4 duplicate",
     "Same rPET/MMT specimens (1/2/5 wt%) as rows 543-545, entered a second "
     "time (neither entry matched Fig. 1). One record per formulation is "
     "kept: rows 543-545, re-read from Fig. 1.",
     "Merijs Meri et al. 2014, Compos. Struct. 111:453, Fig. 1 and text "
     "(Zotero PDF)"),
    (rng(641, 642), "A4 duplicate",
     "Labelled FEM (COMSOL) but the values are the measured Screw 3 moduli "
     "of Table 3 (1451 and 2298 MPa), i.e. identical to rows 639-640; the "
     "simulated values are given only graphically. Experimental records "
     "kept (same rule as row 827).",
     "Voicu et al. 2024, Nanomaterials 14:1403, Table 3 (Zotero PDF)"),
    (rng(680, 682), "A4 duplicate",
     "RVE model predictions for the same three formulations as the measured "
     "rows 677-679 (Table 1; 1.24/1.99/2.76 vol%); the source reports one "
     "experiment per formulation, so the simulated copies are removed and "
     "the experimental records kept (one record per formulation).",
     "Uhrig/Huang et al. 2015, Table 1 and Figs. 7-9 (Zotero PDF)"),
    (rng(220, 245), "B1 source not verifiable",
     "The cited review contains no numerical mechanical data: its Tables 1-4 "
     "list processing routes, qualitative properties/applications and "
     "suppliers, and its only tensile data (Fig. 6) concern PBSA. The "
     "records also assign one neat-matrix triple to unrelated matrices "
     "(e.g. E0 1.00 GPa, 32.7 MPa, 600 % for PA6, PA6/PP, epoxy, PS and "
     "PLA/PP; 600 % is impossible for epoxy), so they cannot be linked to an "
     "original publication. Same reason as rows 246-251 of this source "
     "(found by the systematic duplicate screen, Oct 2026).",
     "Ray 2014, Macromol. Chem. Phys., doi:10.1002/macp.201400069 (Zotero PDF)"),
    # --- full verification round (Oct 2026): findings of the 2026-10-07 audit,
    # re-checked against the source PDFs ---------------------------------
    (rng(339, 340), "A4 duplicate",
     "The dry/unaged tensile strengths (54.2 -> 56.7 MPa at 2 wt%, 57.4 MPa "
     "at 4 wt%) are those of the authors' earlier study (ref. [15] = Shettar "
     "et al. 2020, rows 350-352: maximum 57.4 MPa at 4 wt%, +6 %); same "
     "experiment, counted once (rows 350-352 kept). The recorded values had "
     "the 2 and 4 wt% entries interchanged.",
     "Shettar et al. 2022, Int. J. Automot. Mech. Eng. 19(1), text and ref. "
     "[15]; Shettar et al. 2020 (Zotero PDFs)"),
    (rng(458, 461), "A4 duplicate",
     "The unexposed (before-immersion) properties are those of the authors' "
     "earlier study (text: 'discussed in a previous study [22]' = Al-Qadhi "
     "et al. 2013, rows 871-875); Fig. 9 shows the same 80 -> 86/79/57/61 "
     "MPa as that study. The recorded values (60 -> 58-55 MPa, 6 -> 7.5-9 %) "
     "match neither. Same experiment, counted once (rows 871-875 kept).",
     "Al-Qadhi et al. 2014, Polym. Compos. 35:318, Figs. 9-11 and ref. [22] "
     "(Zotero PDF)"),
    (rng(560, 565), "A1 not MMT",
     "PA6/nano-zeolite composites (2.5/5/7.5 wt% zeolite); the article "
     "contains no MMT (same rule as the HNT rows, advisor e-mail Oct 2026).",
     "Mohsenzadeh 2021, Proc. IMechE C, doi:10.1177/09544062211005798 "
     "(Zotero PDF)"),
    (rng(491, 496) + rng(500, 505), "A1 not MMT",
     "Halloysite nanotube (HNT) and nano-SiC series of Table 5 (+1/3/5 % HNT "
     "and n-SiC, before and after water immersion). Only the nanoclay rows "
     "488-490 and 497-499 are MMT and are kept.",
     "Alamri & Low 2012, Mater. Des. 42:214, Table 5 (Zotero PDF)"),
    ([546], "A1 not MMT",
     "Finite-element model of a polyimide matrix with functionalized silica "
     "particles (5 vol%), not MMT.",
     "Wang et al., 'Finite element modeling for particle-reinforced polymer "
     "composites', Table 1 (Zotero PDF)"),
    ([740], "B1 source not verifiable",
     "The non-sonicated series of Fig. 10 has data points only at 0, 3 and "
     "5 wt%; there is no 1 wt% non-sonicated value for this record.",
     "Quaresimin et al. 2012, Eng. Fract. Mech. 81:80, Fig. 10 (Zotero PDF)"),
]

# ------------------------------------------------------------- value fixes
# row -> {col: new value}, note
FIXES = {
    70: ({"M": 40.0, "N": 38.0, "P": 390.0, "Q": 420.0},
         "Kassa PCL/MMT: strength and strain-to-failure corrected to the "
         "source values (were modulus in MPa and wrong strain); "
         "O70 = -5.0000, R70 = +7.6923 (advisor item 1.2).",
         "Kassa et al. 2020, Table 3"),
    110: ({"J": None, "K": None, "L": None, "M": 52.0, "N": 68.0,
           "P": 48.0, "Q": 55.0},
          "Advisor item 1.3 (R110 = -33.3333 was a calculation error). The "
          "raw values were then re-read from Fig. 9a (25 C, strain in mm/mm): "
          "neat ~52 MPa / ~48 %, 1 wt% ~68 MPa / ~55 %, consistent with the "
          "text (elongation at break increased at 1 wt%). The modulus change "
          "(+18 %) is not in the article, which states that E hardly varies "
          "with MMT below Tg; modulus removed. Label Simulated -> "
          "Experimental.", "Plummer et al. 2005, Polymer 46:6543, Fig. 9a"),
    111: ({"J": None, "K": None, "L": None, "M": 52.0, "N": 57.0,
           "P": 48.0, "Q": 15.0},
          "Advisor item 1.3 (R111 = -33.3333 was a calculation error). Raw "
          "values re-read from Fig. 9a: 2 wt% ~57 MPa / ~15 % (brittle, as "
          "stated in the text). Modulus change (+61 %) not supported by the "
          "article; removed. Label Simulated -> Experimental.",
          "Plummer et al. 2005, Polymer 46:6543, Fig. 9a"),
}
# Ozsoy et al.: modulus and strength columns were swapped and the values
# were rough; replaced by values read from the article's figures (nanoclay
# series), which reproduce the text (+24% modulus, -60% elongation at 10 wt%).
for r, (Ek, sk, ek) in {210: (3.09, 71.5, 3.8), 211: (3.20, 59.5, 3.1),
                        212: (3.47, 49.5, 2.35)}.items():
    FIXES[r] = ({"J": 2.80, "K": Ek, "M": 79.0, "N": sk, "P": 5.85, "Q": ek},
                "Modulus and strength columns were swapped and approximate; "
                "values re-read from Figs. 1-3 (nanoclay series, +/- reading "
                "error), consistent with the text (+24 % modulus, -60 % "
                "elongation at 10 wt%).",
                "Ozsoy et al. 2015, Strojniski Vestnik 61(10):601, Figs. 1-3")
FIXES[909] = ({"I": "Tensile Test", "M": 21.0, "N": 30.0, "P": 3.7, "Q": 3.2},
              "Test is uniaxial tension (not DMA). Strength and strain at "
              "failure re-read from the stress-strain curves: neat ~21 MPa / "
              "~3.7 %, 5 wt% ~30 MPa / ~3.2 %. Previous entry (3 -> 4 %) had "
              "the wrong direction.", "Luo & Daniel 2003, CST 63:1607, Fig. 3")
FIXES[910] = ({"I": "Tensile Test", "M": None, "N": None, "O": None,
               "P": None, "Q": None, "R": None},
              "Test is uniaxial tension (not DMA). The neat Ciba epoxy curve "
              "runs beyond the plotted range (>0.5 %, >16.5 MPa), so its "
              "failure point is not reported; previous entry had neat and "
              "nanocomposite values interchanged. Strength/strain removed; "
              "modulus kept.", "Luo & Daniel 2003, Fig. 4")
for r, (p0, q0) in {860: (232, 12), 861: (232, 2.4), 862: (269, 81),
                    863: (269, 2.5), 864: (304, 119), 865: (304, 4.1)}.items():
    FIXES[r] = ({"P": float(p0), "Q": float(q0)},
                "Strain at YIELD had been entered instead of elongation at "
                "break; replaced by elongation at break (0.51 cm/min; neat HMW "
                "value 304 % per erratum).",
                "Fornes et al. 2001, Polymer 42:9929, Table 3 + erratum Polymer 43:2121")
for r in rng(698, 702):
    FIXES[r] = ({"P": None, "Q": None, "R": None},
                "Room-temperature PP specimens did not fail: the tabulated "
                "strain (~1.02-1.04 mm/mm) is the end-of-test strain. No "
                "strain-to-failure is available; Delta-eps removed.",
                "Bayar, Delale & Liaw, Table 1 ('Failure or End of Test Strain')")
for r, (p0, q0) in {832: (12.504, 4.908), 833: (12.504, 3.681),
                    834: (12.504, 2.636), 835: (5.522, 5.952),
                    836: (5.522, 3.745), 837: (5.522, 2.312),
                    838: (125.0, 3.2931)}.items():
    FIXES[r] = ({"P": p0, "Q": q0},
                "Elongation had been divided by 100 and rounded; exact table "
                "values in % entered.",
                "Akbarzadeh et al. 2024, Polym. Eng. Sci., Table 4")
for r, (Ek, sk) in {876: (3.15, 77.0), 877: (3.70, 80.0), 878: (3.90, 86.0),
                    879: (3.35, 79.0), 880: (2.95, 73.0)}.items():
    FIXES[r] = ({"J": 2.45, "K": Ek, "M": 70.0, "N": sk, "P": None,
                 "Q": None, "R": None},
                "Strength and modulus re-read from Fig. 9a (neat strength "
                "~70 MPa, not 30). The article reports no elongation at "
                "break, so the recorded strains (1.5 -> 2.5-3.5 %) have no "
                "source; Delta-eps removed.",
                "Jia et al. 2015, RSC Adv. 5:44853, Fig. 9a")
FIXES[186] = ({"P": None, "Q": None, "R": None},
              "Table IV gives only stress and strain at MAXIMUM LOAD; strain "
              "at break is not reported, so the value cannot be confirmed as "
              "strain to failure. Delta-eps removed; the record leaves the "
              "three-property analysis (advisor e-mail, Oct 2026). E and "
              "strength kept.",
              "Lee & Jang 1996, J. Appl. Polym. Sci. 61:1117, Table IV")
FIXES[187] = ({"K": 4.89, "P": None, "Q": None, "R": None},
              "Composite modulus 4.84 -> 4.89 GPa (JMM20). Table IV gives only "
              "strain at maximum load, not at break: Delta-eps removed; the "
              "record leaves the three-property analysis (advisor e-mail, "
              "Oct 2026).",
              "Lee & Jang 1996, J. Appl. Polym. Sci. 61:1117, Table IV")
for r, sk in {267: 58.28, 268: 63.50, 269: 59.60, 270: 58.91}.items():
    FIXES[r] = ({"J": None, "K": None, "L": None, "M": 55.90, "N": sk},
                "Values are TENSILE STRENGTH (MPa), not modulus (GPa): moved "
                "from the modulus columns to the strength columns. The "
                "article reports no modulus (advisor e-mail, Oct 2026).",
                "Nguyen et al. 2020, Table 1 (neat 55.90 MPa; Zotero PDF)")
FIXES[845] = ({"B": 3.16, "C": 1.58},
              "Actual mineral content of the 95/05 organoclay composite is "
              "3.16 wt% (table footnote), not 5.",
              "Cho & Paul 2001, Table 3 footnote e")
for r in (110, 111):
    FIXES[r][0]["H"] = "Experimental"
for r in rng(149, 152):
    FIXES[r] = ({"F": "Unmodified"},
                "The clay-content series of Table III uses Cloisite Na+ "
                "(unmodified MMT) without compatibiliser; the text attributes "
                "the flat strength to the unmodified clay.",
                "Tarapow et al. 2009, J. Appl. Polym. Sci. 111:768, Table III")
for r in rng(526, 529):
    FIXES[r] = ({"P": None, "Q": None, "R": None},
                "The article reports no strain at break: all stress-strain "
                "curves run to the end of the plotted range (0.15). The "
                "recorded 15 -> 12 % is the axis limit; Delta-eps removed. "
                "Strength = wet yield stress (Table 3), kept.",
                "Zairi et al. 2011, Acta Mater. 59:3851, Table 3 and Fig. 3")
for r, (Ek, sk) in {633: (1.14, 89.0), 634: (1.27, 97.1), 635: (1.41, 103.6)}.items():
    FIXES[r] = ({"J": 0.93, "K": Ek, "N": sk, "P": None, "Q": None, "R": None},
                "Flexural modulus/strength re-read from Fig. 5 (neat 0.93 GPa; "
                "the entries were shifted by one loading). The neat PA6 "
                "specimen did not fail (Fig. 4; only the clay-filled specimens "
                "broke), so Delta-eps is not available and was removed.",
                "Gabr & Uzawa 2018, J. Thermoplast. Compos. Mater. 31(4), Figs. 4-5")
FIXES[823] = ({"P": 1.9, "Q": 3.1},
              "Normalised strain (1.0 -> 1.632) replaced by the tabulated "
              "distortion at break in % (1.9 -> 3.1); Delta-eps unchanged. "
              "Primary study: Sinha Ray, Yamada, Okamoto & Ueda 2003 (ref. 386 "
              "of the review).",
              "Sinha Ray & Okamoto 2003, Prog. Polym. Sci. 28:1539, Table 17")
for r in rng(534, 536):
    FIXES[r] = ({"E": "Plasticized starch"},
                "Matrix 'PS' is plasticized starch (potato starch/glycerol), "
                "not polystyrene.", "Zicans et al. 2015, Section 2.1")

# --- advisor e-mail (Çağıl Hoca, Oct 2026): Marras et al. 2007 (S037) ------
# Table 1: 1/3/5/9 % C16MMT = organo-modified nanocomposites (rows 188-191);
# 1/3/5/9 % NaMMT = unmodified clay, reported as microcomposites (192-195).
MARRAS_EV = "Marras et al. 2007, Eur. Polym. J. 43:2191, Table 1 and Figs. 4-5"
for r in rng(188, 191):
    FIXES[r] = ({"F": "Modified"},
                "C16MMT (hexadecylamine-modified MMT) series of Table 1: "
                "modification label Unmodified -> Modified (advisor e-mail, "
                "Oct 2026).", MARRAS_EV)
FIXES[190][0]["K"] = 2.81
FIXES[190] = (FIXES[190][0], FIXES[190][1] + " Composite modulus at 5 % "
              "C16MMT 2.82 -> 2.81 GPa (Table 1); dependent values "
              "recalculated.", MARRAS_EV)
for r in rng(192, 195):
    FIXES[r] = ({"F": "Unmodified", "G": "microcomposite"},
                "NaMMT (unmodified sodium MMT) series, reported in Table 1 as "
                "'Microcomposite PLLA' (TEM: aggregated, non-dispersed clay): "
                "modification Modified -> Unmodified, dispersion -> "
                "microcomposite (advisor e-mail, Oct 2026).", MARRAS_EV)
# --- advisor e-mail (Oct 2026): Al-Qadhi et al. 2013 (S141) ------------------
# Values exist only in Fig. 4 (no table). Re-read from Fig. 4 (pixel
# calibration on the axis frame); anchored to the text values (E 2.54 ->
# 3.61 GPa at 10 %, fracture strain 6.02 -> 5.18 % at 1 %, strength +7 % at
# 1 % and -28 % at 5 %).
ALQADHI_EV = "Al-Qadhi et al. 2013, J. Mater. Sci. 48:3798, Fig. 4 and text"
for r, (Ek, sk, ek) in {871: (2.69, 86.0, 5.18), 872: (2.85, 79.0, 4.8),
                        873: (3.11, 71.5, 3.5), 874: (3.44, 57.0, 1.8),
                        875: (3.61, 61.0, 2.0)}.items():
    FIXES[r] = ({"J": 2.54, "K": Ek, "M": 80.0, "N": sk, "P": 6.02, "Q": ek},
                "Re-read from Fig. 4 (single experimental series of the "
                "article; +/- reading error): neat strength 80 MPa (not 85), "
                "consistent with the text (+7 % strength at 1 wt%, -28 % at "
                "5 wt%, E 2.54 -> 3.61 GPa, strain 6.02 -> 5.18 % at 1 wt%) "
                "(advisor e-mail, Oct 2026).", ALQADHI_EV)

# --- full verification round (Oct 2026): 2026-10-07 audit findings re-checked
# against the source PDFs; values re-read from the cited tables/figures ------
for r, (Ek, sk) in {27: (1.24, 77.0), 28: (1.415, 63.0), 29: (1.34, 67.0),
                    30: (1.35, 63.0), 31: (1.32, 62.0)}.items():
    FIXES[r] = ({"J": 1.26, "K": Ek, "M": 74.2, "N": sk, "P": None, "Q": None,
                 "R": None},
                "Recorded values did not match the article (neat flexural "
                "strength 112.5 vs ~74 MPa, modulus 3.0 vs ~1.26 GPa). Flexural "
                "modulus and strength re-read from Figs. 3a-b (MMT series). "
                "The overlapping stress-strain curves of Fig. 3c cannot be "
                "assigned to individual loadings, so Delta-eps is removed.",
                "Encalada-Alayola et al. 2020, Polymers 12:601, Fig. 3 (Zotero PDF)")
for r, (sk, ek) in {32: (22.5, 55.0), 33: (23.1, 29.5), 34: (30.8, 10.6),
                    35: (25.2, 6.4), 36: (23.0, 4.6)}.items():
    FIXES[r] = ({"M": 19.0, "N": sk, "P": 124.8, "Q": ek},
                "Neat PLA tensile strength is ~19 MPa (Fig. 3a), not 63; "
                "composite strengths re-read from Fig. 3a (previously only P/M5 "
                "had a value). Elongation at break from Table 2 (P/M7 6.4 %, "
                "P/M9 4.6 %; previously 64 and 46).",
                "Arjmandi et al. 2015, J. Mater. Sci. 50:3118, Fig. 3a and Table 2 (Zotero PDF)")
for r, ek in {81: 1.15, 82: 0.75, 83: 0.63}.items():
    FIXES[r] = ({"P": 1.35, "Q": ek},
                "Strain at break re-read from the stress-strain curves of Fig. 2 "
                "(neat ~1.35 %, 3/5/7 wt% ~1.15/0.75/0.63 %); the recorded 2.25 "
                "-> 2.2/1.8/1.5 % do not match. Strength (Table 2) unchanged.",
                "Heydari-Meybodi et al. 2015, Compos. Sci. Technol. 117:379, Fig. 2 (Zotero PDF)")
for r, (Ek, sk, ek) in {260: (1.15, 34.0, 3.6), 261: (1.20, 43.8, 4.8),
                        262: (1.43, 52.6, 5.0), 263: (1.36, 40.0, 4.3)}.items():
    FIXES[r] = ({"J": 1.42, "K": Ek, "M": 30.0, "N": sk, "P": 3.0, "Q": ek},
                "Re-read from Fig. 8 (I.30E series): neat tensile modulus 1.42 "
                "GPa (not 1.1); composite modulus, strength and fracture strain "
                "corrected (text: +75 % strength and +67 % strain at 3 wt%).",
                "Merah & Mohamed 2019, J. Nanomater., Fig. 8 (Zotero PDF)")
for r, Ek in {467: 2.85, 468: 2.84, 469: 2.87, 470: 2.90, 471: 2.92, 472: 2.94}.items():
    vals = {"J": 2.39, "K": Ek}
    sk_ek = {468: (62.5, 3.55), 469: (41.0, 2.35)}.get(r)
    if sk_ek:
        vals.update({"M": 54.0, "N": sk_ek[0], "P": 4.2, "Q": sk_ek[1]})
    else:
        vals.update({"M": None, "N": None, "O": None, "P": None, "Q": None, "R": None})
    FIXES[r] = (vals,
                "The recorded modulus was the DMA storage modulus E' at 40 C "
                "(Table 1: 1909, 2260, ... MPa), not the tensile modulus: tensile "
                "E re-read from Fig. 6 (neat 2.39 GPa; text: +19 % at 1 phr). "
                "Strength/strain from the stress-strain curves of Fig. 4 (neat "
                "54 MPa / 4.2 %, 1 phr 62.5 MPa / 3.55 %, 2 phr 41 MPa / 2.35 %); "
                "the 3-5 phr curves cannot be told apart and no 0.5 phr curve "
                "is shown, so Delta-sigma and Delta-eps are removed for those "
                "rows. Loadings are in phr.",
                "Bindu Sharmila et al. 2014, Appl. Clay Sci. 102:220, Table 1 and Figs. 4, 6 (Zotero PDF)")
for r, (Ek, sk, ek) in {473: (2.455, 69.0, 4.10), 474: (2.866, 71.8, 3.65),
                        475: (2.650, 68.7, 3.80), 476: (2.660, 68.8, 4.18),
                        477: (2.300, 59.3, 4.27), 478: (2.650, 62.3, 3.84)}.items():
    FIXES[r] = ({"J": 2.754, "K": Ek, "M": 71.48, "N": sk, "P": 4.78, "Q": ek},
                "Composite values and neat strain (5.11 %) did not match Fig. 5; "
                "re-read from Figs. 5a-c (dark bars = unmodified clay, light "
                "bars = modified clay), consistent with the text (1 wt% "
                "unmodified: 2865.68 MPa and 71.8 MPa).",
                "Basturk & Erbas 2018, Mater. Res. Express 5:095302, Fig. 5 (Zotero PDF)")
YASMIN_E = {512: 3.67, 514: 3.82, 516: 3.93, 518: 4.10, 520: 4.22, 522: 4.30,   # Nanomer I.28E
            513: 3.67, 515: 3.87, 517: 4.05, 519: 4.40, 521: 4.70, 523: 5.00}   # Cloisite 30B
for r, Ek in YASMIN_E.items():
    FIXES[r] = ({"J": 3.5, "K": Ek, "M": None, "N": None, "O": None, "P": None,
                 "Q": None, "R": None},
                "Modulus re-read from Fig. 7 (neat 3.5 GPa, not 2.75; "
                "intercalated rows = Nanomer I.28E, exfoliated rows = Cloisite "
                "30B). Composite strength and strain did not match the stress-"
                "strain curves of Fig. 6 (composites fail at ~0.8-1.2 % and "
                "~25-40 MPa; recorded 1.0-2.4 % and 40-62 MPa) and the "
                "overlapping curves cannot be assigned per loading, so "
                "Delta-sigma and Delta-eps are removed.",
                "Yasmin et al. 2006, Compos. Sci. Technol. 66:2415, Figs. 6-7 (Zotero PDF)")
for r, (Ek, sk, ek) in {543: (2.63, 52.5, 352.0), 544: (2.76, 50.0, 338.0),
                        545: (2.89, 33.0, 280.0)}.items():
    FIXES[r] = ({"J": 2.45, "K": Ek, "M": 41.0, "N": sk, "P": 375.0, "Q": ek},
                "Re-read from Fig. 1: ultimate tensile strength sigma_b 41 -> "
                "52.5/50/33 MPa (text: +27 % at 1 wt%), ultimate deformation "
                "375 -> 352/338/280 % (text: 375 -> 280 %; previously entered "
                "/100), modulus 2.45 -> 2.63/2.76/2.89 GPa (text: +18 % at 5 wt%).",
                "Merijs Meri et al. 2014, Compos. Struct. 111:453, Fig. 1 (Zotero PDF)")
for r, (Ek, sk, ek) in {737: (3.390, 68.3, 3.17), 738: (3.490, 60.6, 2.58),
                        739: (3.475, 54.2, 2.08), 741: (3.395, 56.3, 2.17),
                        742: (3.450, 57.8, 2.10)}.items():
    FIXES[r] = ({"J": 3.34, "K": Ek, "M": 72.0, "N": sk, "P": 2.8, "Q": ek},
                "Neat strain to failure is 2.8 % (Fig. 10a), not 7.0 %; all "
                "values re-read from Fig. 10 (rows 737-739 sonicated 1/3/5 wt%, "
                "rows 741-742 non-sonicated 3/5 wt%).",
                "Quaresimin et al. 2012, Eng. Fract. Mech. 81:80, Fig. 10 (Zotero PDF)")
FIXES[420] = ({"N": 84.55}, "Flexural strength at 3 wt% 84.85 -> 84.55 MPa "
              "(transposed digits).", "Jumahat et al., Table 1 (Zotero PDF)")
for r in (835, 836, 837):
    vals, note, ev = FIXES[r]          # keep the earlier strain correction
    vals["M"] = 31.496
    FIXES[r] = (vals, note + " Neat PLA/PBAT 70/30 strength 31.469 -> 31.496 "
                "MPa (transposed digits).", ev)

# --- found during the duplicate screen (Oct 2026) ------------------------------
FIXES[692] = ({"F": "Unmodified"},
              "3 % Na-MMT (unmodified sodium MMT) of Table 1; modification "
              "label Modified -> Unmodified (row 689, 1 % Na-MMT, is already "
              "Unmodified).",
              "Amendola 2012, Open Macromol. J. 6:33, Table 1 (Zotero PDF)")
HUANG_EV = "Uhrig/Huang et al. 2015, Table 1 (Zotero PDF)"
for r, v in {677: 1.24, 678: 1.99, 679: 2.76}.items():
    FIXES[r] = ({"B": None, "C": v, "P": None, "Q": None, "R": None},
                "Table 1 gives the clay content in vol% (1.24/1.99/2.76) and "
                "no densities, so wt% cannot be derived: value moved to the "
                "vol% column, wt% left empty. The tabulated strain is the "
                "YIELD strain, not strain to failure: Delta-eps removed (the "
                "record leaves the three-property analysis). Strength = "
                "yield stress (see 'Strength type').", HUANG_EV)

# strength definition stated explicitly where the advisor asked for it
STRENGTH_TYPE = {r: "Yield strength" for r in rng(188, 195)}
STRENGTH_TYPE_NOTE = ("Strength values are the YIELD strength of Table 1 (the "
                      "table also lists strength at break); values unchanged, "
                      "strength type stated in the 'Strength type' column "
                      "(advisor e-mail, Oct 2026).")
STRENGTH_TYPE_SRC = {r: (STRENGTH_TYPE_NOTE, MARRAS_EV) for r in STRENGTH_TYPE}
for r in rng(677, 679):
    STRENGTH_TYPE[r] = "Yield strength"
    STRENGTH_TYPE_SRC[r] = ("Strength values are the yield stress of Table 1 "
                            "(no strength at break reported); stated in the "
                            "'Strength type' column.", HUANG_EV)

# citation fragments that were mis-assigned: blank so the rows inherit the
# preceding (correct) source heading
CITATION_FRAGMENTS = {
    933: "Stray fragment of the Wetzel citation; rows 933-936 are PA6 records "
         "of the preceding Fornes et al. 2004 (Polymer 45:2321) entry.",
    940: "Stray fragment of the Wetzel citation; rows 940-943 are PA6 records "
         "of the preceding Fornes et al. 2004 (Macromolecules 37:1793) entry.",
}
# canonical citation text for merged / incomplete headings
CANONICAL = {
    380: "R. Aradhya and N. M. Renukappa, “Mechanical and Tribological "
         "Properties of Epoxy Nano Composites for High Voltage Applications,” "
         "in Nanorods and Nanocomposites, IntechOpen, 2020. "
         "doi: 10.5772/intechopen.88236.",
    919: "B. Wetzel, P. Rosso, F. Haupert, and K. Friedrich, “Epoxy "
         "nanocomposites – fracture and toughening mechanisms,” Eng. "
         "Fract. Mech., vol. 73, pp. 2375–2398, 2006.",
}
CANONICAL.update({
    871: "M. Al-Qadhi, N. Merah, and Z. M. Gasem, “Mechanical properties and "
         "water uptake of epoxy-clay nanocomposites containing different clay "
         "loadings,” J. Mater. Sci., vol. 48, pp. 3798–3804, 2013. "
         "doi: 10.1007/s10853-013-7180-5.",
    180: "A. S. Merzah, E. Fakhry, T. Allami, N. Y. Yuhana, and A. Alamiery, "
         "“Enhancement of the Properties of Hybridizing Epoxy and Nanoclay for "
         "Mechanical, Industrial, and Biomedical Applications,” Polymers, "
         "vol. 14, 526, 2022. doi: 10.3390/polym14030526.",
    202: "Q. Shou et al., “Fabrication and mechanical properties of "
         "chitosan-montmorillonite nano-composite,” Key Eng. Mater., "
         "vol. 512–515, pp. 1746–1750, 2012. "
         "doi: 10.4028/www.scientific.net/KEM.512-515.1746.",
    698: "S. Bayar, F. Delale, and B. M. Liaw, “Effect of Temperature on "
         "Mechanical Properties of Nanoclay Reinforced Polymeric "
         "Nanocomposites – Part I: Experimental Results,” City College of New "
         "York, report for US Army TARDEC, DTIC ADA560178, 2012.",
    810: "B. Gupta, M.-F. Lacrampe, and P. Krawczak, “Polyamide-6/Clay "
         "Nanocomposites: A Critical Review,” Polym. Polym. Compos., vol. 14, "
         "no. 1, pp. 13–38, 2006.",
    659: "A. Nordin, R. Baosheng, J. Noda, and K. Goda, “Effect of nanoclay "
         "loading on mechanical properties of nanocomposites,” in Proc. 17th "
         "Int. Conf. Composite Materials (ICCM-17), Edinburgh, UK, 2009.",
    824: "Esfahani et al., “Effect of Nanoclay on Quasi Static Perforation of "
         "Thin Polymer Composites Laminates,” Polym. Polym. Compos., vol. 20, "
         "no. 8, pp. 737–748, 2012.",
})
# headings that refer to the same article -> merge to one source id
SAME_SOURCE = {608: 380, 925: 919, 110: 23, 473: 162, 443: 353}
# headings that cite different figures/tables of ONE publication: counted as
# one source, merged after the Source IDs are assigned so that existing IDs
# stay stable (Utracki 2004, Vol. 1: Figure 57 / Table 30 / Figure 47)
SAME_PUBLICATION = {137: 134, 141: 134}

# publication years that the citation text does not state (or states wrongly)
YEAR_OVERRIDE = {
    380: (2020, "row 608 citation"),
    871: (2013, "J. Mater. Sci. 48:3798 (2013); data are from this paper, "
               "not the 2015 J. Appl. Polym. Sci. article cited before"),
    180: (2022, "Polymers 14:526"),
    202: (2012, "Key Eng. Mater. 512-515"),
    698: (2012, "DTIC ADA560178 (PDF dated 2012)"),
    810: (2006, "Polym. Polym. Compos. 14(1)"),
    824: (2012, "Polym. Polym. Compos. 20(8)"),
    659: (2009, "ICCM-17, Edinburgh 2009 (manuscript ref. [93]; PDF dated 2009)"),
    734: (2001, "Liu et al., Polymer 42:8235 (2001) - verify"),
    760: (2003, "Daniel et al., Exp. Mech. 43:348 (2003) - verify"),
    845: (2001, "Cho & Paul, Polymer 42:1083 (2001) - verify"),
    860: (2001, "Fornes et al., Polymer 42:9929 (2001) - verify"),
    919: (2006, "Eng. Fract. Mech. 2006"),
}
# Oriakhi, Chem. Br. 34:59-62: volume 34 is the 1998 volume (the citation
# heading said 1995)
ORIAKHI_EV = "Oriakhi, Chemistry in Britain 34 (1998) 59-62"
YEAR_OVERRIDE[198] = (1998, ORIAKHI_EV)

# ------------------------------------------------ strain-to-failure units
# Per-source unit status for columns P/Q (key = source heading row).
#  pct  : values are % as recorded
#  frac : values are fractions (mm/mm); the % reading is physically
#         impossible for this matrix/test (e.g. epoxy breaking at 0.02 %,
#         PP at 0.3 %), converted x100.  Not re-read from the source.
#  norm : values normalised to the neat matrix (neat = 1.0); Delta-eps% is
#         valid but P/Q are not absolute strains
#  fracV: fractions, confirmed against the source table (Zotero PDF), x100
#  src  : value re-entered from the source in % (see FIXES)
#  unv  : unit could not be decided without the source; left unchanged
STRAIN_UNIT = {
    540: ("fracV", "text: ultimate deformation 375 % (neat) -> 280 % (5 wt%)"),
    871: ("fracV", "J. Mater. Sci. 2013 text: fracture strain 6.02 % (neat) -> 5.18 % (1 wt%)"),
    826: ("fracV", "Table 1: epsilon_x 0.0153 (neat) as mm/mm"),
    830: ("fracV", "Table 2: same epoxy/MMT values as row 826 source, mm/mm"),
    876: ("frac", "epoxy 0.015 % impossible"),
    892: ("fracV", "Tables 3-4: strain at break in % (glassy neat 7.8 %, rubbery neat 12.9 %)"),
    698: ("fracV", "Table 3: EPON 828 failure strain 0.032 mm/mm"),
    149: ("fracV", "Table III: neat PP eb 30.8 %"),
    647: ("frac", "PP 0.8 % impossible"),
    743: ("fracV", "Table 2: neat PP Eb 108.6 %"),
    301: ("frac", "HDPE 0.35 % impossible"),
    526: ("frac", "PA6 0.15 % impossible"),
    854: ("fracV", "Table VI: neat nylon 6 22.672 %"),
    633: ("frac", "PA6 0.08 % impossible"),
    336: ("frac", "PA6 0.071 % impossible"),
    815: ("norm", "neat value = 1.0 for every record"),
    110: ("unv", "PU 0.68: 0.68 % or 68 % (read from Fig. 9a; curve assignment unclear)"),
    534: ("fracV", "Zicans 2015 text: strain at break 68 -> 25 %"),
    662: ("norm", "Figs. 3 and 8 give elongation in %; recorded 1.0/0.8/0.6/0.4 are normalised values"),
    794: ("unv", "HDPE/PMMA foams 0.045/0.7"),
    845: ("fracV", "Tables 4-5: neat nylon 6 40 % at 5.08 cm/min"),
    866: ("fracV", "Table 2: neat N6 154 %"),
    929: ("fracV", "Table 3: neat HMW nylon 6 304 %"),
    937: ("fracV", "Table 2: neat HMW nylon 6 304 %"),
    32: ("fracV", "Table 2: neat PLA 124.8 %"),
}
# within-source overrides (by row) for mixed sources
STRAIN_ROW = {}
for r in rng(810, 814):
    STRAIN_ROW[r] = "norm"      # P = 1.0 rows normalised; P = 6.7 row set below
STRAIN_ROW_NOTE = {}

# items that could not be settled offline: (rows, issue, what is needed)
UNRESOLVED = [
    ("308-311, 312-314, 304-307, 23-26, 252-256, 301-303, 336-338, "
     "647-650, 652, 246-251", "True source of these records not identified "
     "(cited articles checked in Zotero: no such data); excluded.",
     "Only if the original publication is found."),
    ("876-880", "Jia et al. 2015 gives no elongation; if strain data exist "
     "elsewhere (e.g. SI), they could be added.", "-"),
    ("27-36, 81-83, 110-111, 149-152, 210-212, 260-263, 467-478, 512-523, 543-545, 633-635, 737-742, 871-875, 909", "Values read from figures "
     "(approximate).", "-"),
    ("845-848 vs 929-943", "Paul-group papers report elongation at two "
     "crosshead speeds; 845-848 use 5.08 cm/min, 860-865/929-943 use 0.51 "
     "cm/min (consistent within each source).", "-"),
    ("188", "Marras: 62 +/- 4 -> 66 +/- 9 % (within scatter).",
     "Kept; noted that the strain gain is within scatter."),
]

# ======================================================================
def num(x):
    try:
        v = float(x)
        return None if math.isnan(v) else v
    except (TypeError, ValueError):
        return None


def pct(a, b):
    a, b = num(a), num(b)
    if a in (None, 0) or b is None:
        return None
    return (b / a - 1) * 100


def lg(x):
    return math.log10(10 * x) if x is not None and x > 0 else None


def ash(x):
    return math.asinh(x) if x is not None else None


def recompute(rec):
    J, K, M, N, P, Q = (num(rec[k]) for k in "J K M N P Q".split())
    if J is not None and K is not None:
        rec["L"] = pct(J, K)
    if M is not None and N is not None:
        rec["O"] = pct(M, N)
    if P is not None and Q is not None:
        rec["R"] = pct(P, Q)
    L, O, R = num(rec["L"]), num(rec["O"]), num(rec["R"])
    rec["S"], rec["T"] = lg(J), ash(J)
    rec["U"], rec["V"] = lg(L), ash(L)
    rec["W"], rec["X"] = lg(M), ash(M)
    rec["Y"], rec["Z"] = lg(O), ash(O)
    rec["AA"], rec["AB"] = lg(P), ash(P)
    rec["AC"], rec["AD"] = lg(R), ash(R)


def year_of(text):
    t = re.sub(r"pp\.\s*[\d–\-]+|\d{3,4}\s*[–\-]\s*\d{3,4}", " ", text)
    ys = [int(y) for y in re.findall(r"(?<!\d)(19[5-9]\d|20[0-2]\d)(?!\d)", t)]
    return max(ys) if ys else None


def main():
    wb = openpyxl.load_workbook(SRC)
    ws = wb.worksheets[0]
    header = [ws.cell(1, c).value for c in range(1, 31)]
    recs = OrderedDict()
    for r in range(2, ws.max_row + 1):
        recs[r] = {k: ws.cell(r, i).value for k, i in C.items()}

    log = []  # (orig row, action, detail, evidence)

    # --- citation fragments / canonical text -------------------------
    for r, note in CITATION_FRAGMENTS.items():
        log.append((r, "citation fixed", note, "row layout"))
        recs[r]["A"] = None
    for r, text in CANONICAL.items():
        recs[r]["A"] = text
        log.append((r, "citation normalised", "Heading replaced with the "
                    "complete citation (checked against the Zotero entry/PDF).",
                    text))
    recs[198]["A"] = recs[198]["A"].replace("Chem Br 1995", "Chem Br 1998")
    log.append((198, "citation corrected", "Publication year 1995 -> 1998 "
                "(Chemistry in Britain vol. 34 is the 1998 volume); applies to "
                "both records of this source (rows 198-199).", ORIAKHI_EV))

    # --- assign source heading row to each record ---------------------
    cur = None
    for r, rec in recs.items():
        if rec["A"]:
            cur = r
        rec["_head"] = cur
    for r, rec in recs.items():
        rec["_src"] = SAME_SOURCE.get(rec["_head"], rec["_head"])
        # carry citation to every row (rows can no longer rely on position)
        rec["A"] = recs[rec["_head"]]["A"] if rec["_head"] != r else rec["A"]
    heads = {r: recs[r]["A"] for r in recs if recs[r]["_head"] == r}

    # --- value fixes ---------------------------------------------------
    for r, (vals, note, ev) in FIXES.items():
        before = {k: recs[r][k] for k in list(vals) + ["L", "O", "R"]}
        recs[r].update(vals)
        recompute(recs[r])
        after = {k: recs[r][k] for k in before}
        detail = "; ".join(f"{k}: {fmt(before[k])} -> {fmt(after[k])}"
                           for k in before if fmt(before[k]) != fmt(after[k]))
        log.append((r, "value corrected", f"{note} [{detail}]", ev))

    # --- strain units --------------------------------------------------
    for r, rec in recs.items():
        status, why = STRAIN_UNIT.get(rec["_head"], ("pct", ""))
        if r in STRAIN_ROW:
            status = STRAIN_ROW[r] if num(rec["P"]) == 1.0 else "pct"
            why = ("neat value = 1.0 (normalised)" if status == "norm"
                   else "neat value 6.7 (absolute %)")
        if r in FIXES and ("P" in FIXES[r][0] or "Q" in FIXES[r][0]):
            status, why = "src", "value entered from source table/figure (%)"
        if num(rec["P"]) is None and num(rec["Q"]) is None:
            status, why = "", ""
        if status in ("frac", "fracV"):
            old = (rec["P"], rec["Q"])
            for k in "PQ":
                if num(rec[k]) is not None:
                    rec[k] = num(rec[k]) * 100
            log.append((r, "strain unit converted",
                        f"fraction -> %: P {fmt(old[0])} -> {fmt(rec['P'])}, "
                        f"Q {fmt(old[1])} -> {fmt(rec['Q'])}; R unchanged. "
                        f"Basis: {why}.", "verified in source PDF (Zotero)"
                        if status == "fracV" else "plausibility; source not re-read"))
        rec["_unit"] = status
        rec["_unitnote"] = why

    # --- recompute all derived/transform columns ------------------------
    for r, rec in recs.items():
        oldR = num(rec["R"])
        recompute(rec)
        if r not in FIXES and oldR is not None and num(rec["R"]) is not None \
                and abs(oldR - num(rec["R"])) > 1e-6:
            log.append((r, "R recomputed", f"{oldR} -> {rec['R']}", "raw P/Q"))
    for r in STRENGTH_TYPE:
        log.append((r, "strength type noted") + STRENGTH_TYPE_SRC[r])
    log.append(("all", "transforms recomputed",
                "Columns S-AD recomputed for every row with Log10 = "
                "log10(10x) (x > 0) and arcsinh = asinh(x). Stale values "
                "found e.g. in PMA rows 17-22 (S, AA not updated after the "
                "PMA unit fix) and rows 163, 185.", "formula check"))

    # --- exclusions ----------------------------------------------------
    excluded = {}
    for rows, cat, reason, ev in EXCLUDE:
        for r in rows:
            excluded[r] = (cat, reason, ev)
            log.append((r, "excluded", f"[{cat}] {reason}", ev))

    # --- write workbook ------------------------------------------------
    out = openpyxl.Workbook()
    extra = ["Original row", "Source ID", "Publication year",
             "Strain unit status", "Strain unit note", "Strength type"]
    hdr = list(header)
    hdr[C["P"] - 1] = "Polymer matrix strain to failure (%)"
    hdr[C["Q"] - 1] = "Nanocomposite strain to failure (%)"

    src_ids, years = {}, {}
    for h, text in heads.items():
        s = SAME_SOURCE.get(h, h)
        if s not in src_ids:
            src_ids[s] = f"S{len(src_ids) + 1:03d}"
        y = YEAR_OVERRIDE.get(s, YEAR_OVERRIDE.get(h, (None, "")))[0] \
            or year_of(heads[s] or "") or year_of(text or "")
        years[s] = y
    for rec in recs.values():
        rec["_src"] = SAME_PUBLICATION.get(rec["_src"], rec["_src"])
    log.append((134, "sources merged", "Rows 134-145 cite Figure 57, Table 30 and "
                "Figure 47 of the same book (Utracki 2004, Vol. 1); counted as one "
                "source (S026; IDs S027/S028 retired).", "citation headings"))

    def row_values(r, rec):
        vals = [rec[k] for k in C]
        return vals + [r, src_ids[rec["_src"]], years[rec["_src"]],
                       rec["_unit"], rec["_unitnote"], STRENGTH_TYPE.get(r)]

    ds = out.active
    ds.title = "Dataset"
    ds.append(hdr + extra)
    ex = out.create_sheet("Excluded")
    ex.append(hdr + extra + ["Exclusion category", "Reason", "Evidence / source"])
    for r, rec in recs.items():
        if r in excluded:
            ex.append(row_values(r, rec) + list(excluded[r]))
        else:
            ds.append(row_values(r, rec))

    cl = out.create_sheet("ChangeLog")
    cl.append(["Original row", "Action", "Detail", "Evidence / source"])
    for item in sorted(log, key=lambda x: (x[0] == "all", x[0] if x[0] != "all" else 0)):
        cl.append(list(item))

    so = out.create_sheet("Sources")
    so.append(["Source ID", "Heading row(s)", "Citation", "Year",
               "Records kept", "Records excluded"])
    for s, sid in src_ids.items():
        if s in SAME_PUBLICATION:
            continue
        hrows = [h for h in heads if SAME_PUBLICATION.get(SAME_SOURCE.get(h, h), SAME_SOURCE.get(h, h)) == s]
        kept = sum(1 for r, rec in recs.items() if rec["_src"] == s and r not in excluded)
        exc = sum(1 for r, rec in recs.items() if rec["_src"] == s and r in excluded)
        so.append([sid, ", ".join(map(str, hrows)), heads[s], years[s], kept, exc])

    un = out.create_sheet("Unresolved")
    un.append(["Original row(s)", "Issue", "Action needed", "Status"])
    for item in UNRESOLVED:
        act = item[2]
        status = ("Decision pending" if "decision pending" in act
                  else "Kept (note only)" if act.startswith("Kept")
                  else "Note only (no action)" if act == "-"
                  else "Open (not done)")
        un.append(list(item) + [status])

    for sh in out.worksheets:
        for c in sh[1]:
            c.font = Font(bold=True)
            c.fill = PatternFill("solid", fgColor="DDE6F0")
            c.alignment = Alignment(wrap_text=True, vertical="top")
        sh.freeze_panes = "A2"
    out.save(OUT)
    print(f"wrote {OUT}")
    print(f"kept {ds.max_row - 1}, excluded {ex.max_row - 1}, "
          f"sources kept {sum(1 for r in so.iter_rows(min_row=2, values_only=True) if r[4])}")


def fmt(v):
    v2 = num(v)
    return "None" if v is None else (f"{v2:.4f}" if v2 is not None else str(v))


if __name__ == "__main__":
    main()
